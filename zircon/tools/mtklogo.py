"""MediaTek logo.bin tool for the zircon bootsplash.

MediaTek logo partition layout:
  0x000  512-byte header: u32 magic 0x58881688, u32 data_size, char name[32] "LOGO", ...
  0x200  data (data_size bytes):
           u32 count, u32 data_size, u32 offset[count]   (offsets from data start)
           zlib-compressed raw frames, back to back
Frame 0 is the boot logo. Raw frames are W*H pixels, 4 bytes (32bpp) or 2 (RGB565).

Commands:
  blobs   PNG OUTDIR             build the payloads the flashable zip carries
  patch   STOCK PNG OUT [--format F]   replace frame 0 on a PC (same result as the zip)
  info    IMG                    print the image table
  fake    OUT FORMAT             write a synthetic stock logo (for testing only)
"""
import struct
import sys
import zlib

from PIL import Image

W, H = 1220, 2712
MAGIC = 0x58881688
# payload name -> (bytes per pixel, alpha byte position, alpha value)
FORMATS = {
    '32_a3ff': (4, 3, 0xFF),   # B,G,R,A  (or R,G,B,A: same, the art has R == B)
    '32_a0ff': (4, 0, 0xFF),   # A,B,G,R  (or A,R,G,B)
    '16': (2, None, None),     # RGB565 little-endian
}


def raw_frame(png, fmt):
    im = Image.open(png).convert('RGB')
    assert im.size == (W, H), f'{png} is {im.size}, need {(W, H)}'
    bpp, apos, aval = FORMATS[fmt]
    r, g, b = im.split()
    if bpp == 2:
        px = im.tobytes()
        out = bytearray(W * H * 2)
        for i in range(W * H):
            R, G, B = px[3 * i], px[3 * i + 1], px[3 * i + 2]
            struct.pack_into('<H', out, 2 * i, (R >> 3) << 11 | (G >> 2) << 5 | (B >> 3))
        return bytes(out)
    a = Image.new('L', im.size, aval)
    bands = [b, g, r]
    bands.insert(apos, a)
    return Image.merge('RGBA', bands).tobytes()


def parse(img):
    magic, size = struct.unpack_from('<II', img, 0)
    assert magic == MAGIC, 'not a MediaTek logo image (bad magic)'
    assert img[8:12] == b'LOGO', 'header name is not LOGO'
    data = img[512:512 + size]
    assert len(data) == size, 'image is truncated'
    count, size2 = struct.unpack_from('<II', data, 0)
    assert 0 < count < 1024, f'bad image count {count}'
    offs = list(struct.unpack_from(f'<{count}I', data, 8))
    assert offs[0] == 8 + 4 * count and offs == sorted(offs) and offs[-1] < size
    return size, count, offs, data


def frame_info(blob):
    raw = zlib.decompress(blob)
    return len(raw), raw[:4]


def pick_format(nbytes, first4):
    """Same rule as the installer script."""
    if nbytes == W * H * 2:
        return '16'
    if nbytes != W * H * 4:
        return None
    if first4[3] == 0xFF and first4[0] != 0xFF:
        return '32_a3ff'
    if first4[0] == 0xFF and first4[3] != 0xFF:
        return '32_a0ff'
    return None


def patch(stock, blob0):
    size, count, offs, data = parse(stock)
    old0 = offs[1] - offs[0] if count > 1 else size - offs[0]
    delta = len(blob0) - old0
    nsize = size + delta
    table = struct.pack(f'<II{count}I', count, nsize, offs[0], *[o + delta for o in offs[1:]])
    rest = data[offs[1]:] if count > 1 else b''
    hdr = bytearray(stock[:512])
    struct.pack_into('<I', hdr, 4, nsize)
    return bytes(hdr) + table + blob0 + rest


def main(argv):
    cmd = argv[0]
    if cmd == 'blobs':
        png, outdir = argv[1:3]
        for fmt in FORMATS:
            z = zlib.compress(raw_frame(png, fmt), 9)
            open(f'{outdir}/{fmt}.z', 'wb').write(z)
            print(f'{fmt}.z  {len(z)} bytes')
    elif cmd == 'patch':
        stock_p, png, out = argv[1:4]
        stock = open(stock_p, 'rb').read()
        size, count, offs, data = parse(stock)
        end0 = offs[1] if count > 1 else size
        n, first4 = frame_info(data[offs[0]:end0])
        fmt = argv[argv.index('--format') + 1] if '--format' in argv else pick_format(n, first4)
        if fmt is None:
            sys.exit(f'frame 0 is {n} bytes, first pixel {first4.hex()}: unknown format, '
                     f'pass --format {"|".join(FORMATS)} if you know it')
        new = patch(stock, zlib.compress(raw_frame(png, fmt), 9))
        open(out, 'wb').write(new)
        print(f'format {fmt}; {len(stock[:512 + size])} -> {len(new)} bytes; wrote {out}')
    elif cmd == 'info':
        img = open(argv[1], 'rb').read()
        size, count, offs, data = parse(img)
        print(f'data {size} bytes, {count} images')
        for i, o in enumerate(offs):
            end = offs[i + 1] if i + 1 < count else size
            n, first4 = frame_info(data[o:end])
            print(f'  [{i:2}] off {o:8} len {end - o:8} raw {n:9} first {first4.hex()}')
    elif cmd == 'fake':
        out, fmt = argv[1:3]
        bpp, apos, aval = FORMATS[fmt]
        black = bytearray(bpp)
        if apos is not None:
            black[apos] = aval
        frames = [bytes(black) * (W * H)]                          # boot logo
        frames += [bytes([i * 9 % 256]) * (300 * 300 * bpp) for i in range(1, 12)]  # small icons
        frames += [bytes(black) * (W * H)]                         # another full-screen one
        blobs = [zlib.compress(f, 9) for f in frames]
        count = len(blobs)
        offs, o = [], 8 + 4 * count
        for b in blobs:
            offs.append(o)
            o += len(b)
        data = struct.pack(f'<II{count}I', count, o, *offs) + b''.join(blobs)
        hdr = struct.pack('<II', MAGIC, len(data)) + b'LOGO'.ljust(32, b'\0')
        img = hdr.ljust(512, b'\xff') + data
        open(out, 'wb').write(img.ljust(8 << 20, b'\0'))  # 8 MiB, like a real logo partition
        print('wrote', out)
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main(sys.argv[1:])
