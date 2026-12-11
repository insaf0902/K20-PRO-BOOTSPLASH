#!/bin/sh
# Run the real installer script against synthetic logo partitions, with a
# stubbed getprop, and check the result matches tools/mtklogo.py's own patch
# byte for byte.
#   zircon/tools/test.sh            host busybox stands in for the bundled one
#   QEMU=1 zircon/tools/test.sh     the bundled arm64 busybox, via qemu-aarch64-static
# Run zircon/build.sh first.
set -e
Z=$(cd "$(dirname "$0")/.." && pwd)
BB=${BB:-$(command -v busybox)}
T=$(mktemp -d)
trap 'rm -rf "$T"' EXIT
mkdir -p "$T/stub" "$T/zip" "$T/sd"
cd "$T/zip" && unzip -q "$Z/../out/RRSplash-zircon.zip" && cd - >/dev/null
if [ -n "$QEMU" ]; then
  # every applet the script calls runs in the bundled arm64 busybox under qemu
  ARM="$T/zip/bin/busybox"
  mkdir -p "$T/arm"
  for a in $(qemu-aarch64-static "$ARM" --list); do
    printf '#!/bin/sh\nexec qemu-aarch64-static "%s" %s "$@"\n' "$ARM" "$a" > "$T/arm/$a"
    chmod +x "$T/arm/$a"
  done
  SH="qemu-aarch64-static $ARM sh"
  export ZS_NO_BB=1
  STUBPATH="$T/stub:$T/arm"
else
  cp "$BB" "$T/zip/bin/busybox"                  # host-arch busybox for the test run
  SH="$BB sh"
  STUBPATH="$T/stub"
fi
cat > "$T/stub/getprop" <<'EOF'
#!/bin/sh
case "$1" in ro.product.device) echo "${FAKE_DEVICE:-zircon}" ;; esac
EOF
chmod +x "$T/stub/getprop"
fail=0
run() {  # name expect(ok|fail) partition-image [device]
  rm -rf "$T/sd"/* "$T/zip/xbin"
  # ui_print reopens /proc/self/fd/N, which would truncate a log file: give it a pipe
  { FAKE_DEVICE=${4:-zircon} ZS_TMP="$T/zip" ZS_SDCARD="$T/sd" ZS_PART="$3" PATH="$STUBPATH:$PATH" \
      $SH "$T/zip/META-INF/com/google/android/updater-script" 3 1 x 2>&1; echo "rc=$?"; } | cat > "$T/log"
  if grep -qx 'rc=0' "$T/log"; then got=ok; else got=fail; fi
  if [ "$got" = "$2" ]; then echo "PASS $1"; else echo "FAIL $1 (expected $2, got $got)"; fail=1; fi
  sed -n 's/^ui_print \(..*\)/      \1/p' "$T/log"
}
for fmt in 32_a3ff 32_a0ff 16; do
  python3 "$Z/tools/mtklogo.py" fake "$T/$fmt.part" $fmt >/dev/null
  cp "$T/$fmt.part" "$T/$fmt.orig"
  run "$fmt" ok "$T/$fmt.part"
  python3 "$Z/tools/mtklogo.py" patch "$T/$fmt.orig" "$Z/boot_logo_1220x2712.png" "$T/$fmt.ref" >/dev/null
  n=$(wc -c < "$T/$fmt.ref")
  if head -c "$n" "$T/$fmt.part" | cmp -s - "$T/$fmt.ref" && cmp -s "$T/sd/$fmt.part_backup.img" "$T/$fmt.orig"; then
    echo "PASS $fmt matches mtklogo.py patch, backup is the original"
  else echo "FAIL $fmt output differs from mtklogo.py patch or bad backup"; fail=1; fi
  run "$fmt reflash" ok "$T/$fmt.part"
  head -c "$n" "$T/$fmt.part" | cmp -s - "$T/$fmt.ref" && echo "PASS $fmt reflash is identical" || { echo "FAIL $fmt reflash"; fail=1; }
done
cp "$T/32_a3ff.orig" "$T/x.part"
run "wrong device refused" fail "$T/x.part" raphael
cmp -s "$T/x.part" "$T/32_a3ff.orig" && echo "PASS untouched" || { echo "FAIL changed"; fail=1; }
head -c 100000 /dev/urandom > "$T/junk.part"
run "non-MediaTek image refused" fail "$T/junk.part"
python3 - "$T/32_a3ff.orig" "$T/odd.part" <<'EOF'
import sys, struct, zlib
d = bytearray(open(sys.argv[1], 'rb').read())
size, count = struct.unpack_from('<II', d, 4)[0], struct.unpack_from('<I', d, 512)[0]
o0, o1 = struct.unpack_from('<II', d, 520)
blob = zlib.compress(b'\0' * (1080 * 2400 * 4), 9)    # a 1080x2400 frame: wrong size
d = d[:512 + o0] + blob + d[512 + o1:512 + size]
delta = len(blob) - (o1 - o0)
struct.pack_into('<I', d, 4, size + delta); struct.pack_into('<I', d, 516, size + delta)
for i in range(1, count):
    struct.pack_into('<I', d, 520 + 4 * i, struct.unpack_from('<I', d, 520 + 4 * i)[0] + delta)
open(sys.argv[2], 'wb').write(bytes(d) + b'\0' * 65536)
EOF
cp "$T/odd.part" "$T/odd.orig"
run "unknown frame size refused" fail "$T/odd.part"
cmp -s "$T/odd.part" "$T/odd.orig" && echo "PASS untouched" || { echo "FAIL changed"; fail=1; }
exit $fail
