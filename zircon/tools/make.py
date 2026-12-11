"""Render the Resurrection Remix boot logo for the Redmi Note 13 Pro+ (zircon).

Same design as the raphael logo (../../tools/make.py), laid out for the
1220x2712 panel (from the kernel's panel-n16u-42-02-0a-dsc-vdo.c).

usage: make.py source.png rr_swoosh_mask.png out.png
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

src, rrmask, out = sys.argv[1:4]
W, H = 1220, 2712
S = W / 1080                      # scale against the 1080-wide raphael layout
HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, '..', '..', 'assets', 'fonts')

WHITE = (240, 240, 240)
# Android green with R == B, so the colour is identical whether the
# bootloader reads pixels as BGRA or RGBA.
GREEN = (96, 220, 96)

im = Image.open(src).convert('RGB')
# cut out #GETRESURRECTED (source rows 1003-1070) before erasing
tag = im.crop((0, 1003, im.width, 1070))
d0 = ImageDraw.Draw(im)
d0.rectangle([0, 712, im.width, 892], fill=0)     # old slanted mark
d0.rectangle([0, 1003, im.width, 1070], fill=0)   # old tagline
sc = W / im.width
nh = round(im.height * sc)
oy = (H - nh) // 2
im = im.resize((W, nh), Image.LANCZOS)
c = Image.new('RGB', (W, H), 0)
c.paste(im, (0, oy))
mark_cy = oy + (718 + 886) / 2 * sc


def silver(mask, top_v=250, bot_v=140):
    bb = mask.getbbox()
    g = Image.new('RGB', mask.size)
    d = ImageDraw.Draw(g)
    for y in range(bb[1], bb[3] + 1):
        t = (y - bb[1]) / max(1, bb[3] - bb[1])
        v = int(top_v - (top_v - bot_v) * t)
        d.line([(0, y), (mask.width, y)], fill=(v, v, v))
    return g


# RR swoosh logo
m = Image.open(rrmask).convert('L')
m = m.crop(m.getbbox())
lw = round(340 * S)
lh = round(m.height * lw / m.width)
m = m.resize((lw, lh), Image.LANCZOS)
full = Image.new('L', (W, H), 0)
ly = round(mark_cy - lh / 2)
full.paste(m, ((W - lw) // 2, ly))
c.paste(silver(full), (0, 0), full)

# #GETRESURRECTED: original pixels at 60%
TS = 0.60
tw_, th_ = round(tag.width * sc * TS), round(tag.height * sc * TS)
t = tag.resize((tw_, th_), Image.LANCZOS)
c.paste(t, ((W - tw_) // 2, ly + lh + round(70 * S)))


def bugdroid(h, s=4):
    """Android robot head (CC BY 3.0, Google): half-disc, antennae, eyes. Height ~h px."""
    R = h * s
    img = Image.new('L', (int(R * 2.0), int(R * 1.35)), 0)
    d = ImageDraw.Draw(img)
    cx, base = img.width / 2, img.height - 1
    r = R * 0.9
    d.pieslice([cx - r, base - r, cx + r, base + r], 180, 360, fill=255)
    for side in (-1, 1):
        x0 = cx + side * r * 0.45
        y0 = base - r * 0.80
        x1 = x0 + side * r * 0.28
        y1 = y0 - r * 0.42
        d.line([x0, y0, x1, y1], fill=255, width=int(R * 0.09))
        w = R * 0.045
        d.ellipse([x1 - w, y1 - w, x1 + w, y1 + w], fill=255)
        ex = cx + side * r * 0.42
        ey = base - r * 0.38
        er = r * 0.09
        d.ellipse([ex - er, ey - er, ex + er, ey + er], fill=0)
    img = img.crop(img.getbbox())
    return img.resize((img.width // s, img.height // s), Image.LANCZOS)


def unlock_icon(h, stroke, s=4):
    """Outline open padlock (like the stock Xiaomi 'unlocked' mark). Height h px."""
    H4, st = int(h * s), int(stroke * s)
    bw = int(H4 * 0.78)
    img = Image.new('L', (bw + st * 2, H4 + st), 0)
    d = ImageDraw.Draw(img)
    ox = st // 2
    body_top = int(H4 * 0.47)
    d.rounded_rectangle([ox, body_top, ox + bw, H4], radius=int(H4 * 0.10), outline=255, width=st)
    sx0, sx1 = ox + int(bw * 0.20), ox + int(bw * 0.80)
    top = int(H4 * 0.02)
    d.arc([sx0, top, sx1, top + (sx1 - sx0)], 180, 360, fill=255, width=st)
    mid = top + (sx1 - sx0) // 2
    d.rectangle([sx1 - st, mid, sx1, body_top], fill=255)                 # right leg
    d.rectangle([sx0, mid, sx0 + st, mid + int(H4 * 0.08)], fill=255)      # short left leg = open
    img = img.crop(img.getbbox())
    return img.resize((img.width // s, img.height // s), Image.LANCZOS)


d = ImageDraw.Draw(c)

# Unlocked mark. zircon has a centred punch-hole camera at the top,
# so the mark sits lower than on raphael to stay clear of it.
lock = unlock_icon(46 * S, 3.2 * S)
c.paste((225, 225, 225), ((W - lock.width) // 2, 230), lock)

# "Powered by / android" lockup with the robot head
f_small = ImageFont.truetype(os.path.join(FONTS, 'Poppins-Medium.ttf'), round(30 * S))
f_big = ImageFont.truetype(os.path.join(FONTS, 'Poppins-SemiBold.ttf'), round(72 * S))
word = "android"
bb_word = f_big.getbbox(word)
word_w = bb_word[2] - bb_word[0]
asc_top = bb_word[1]
robot = bugdroid(48 * S)
gap = round(12 * S)
x0 = (W - (word_w + gap + robot.width)) / 2 - bb_word[0]
base_y = H - round((2340 - 2215) * S)         # same distance from the bottom as raphael
wy = base_y - f_big.getmetrics()[0]
d.text((x0, wy), word, font=f_big, fill=WHITE)
pb = f_small.getbbox("Powered by")
py = wy + asc_top - pb[3] - round(6 * S)
d.text((x0 + bb_word[0] - pb[0], py), "Powered by", font=f_small, fill=WHITE)
c.paste(GREEN, (int(x0 + bb_word[2] + gap), int(base_y - robot.height)), robot)

# Make every pixel have R == B (the art is grey + the green above), so a
# BGRA/RGBA mix-up in the bootloader cannot change any colour, and make
# near-black background pure black so it compresses well.
r, g, b = c.split()
rb = Image.blend(r, b, 0.5)
c = Image.merge('RGB', (rb, g, rb)).point(lambda v: 0 if v <= 3 else v)
c.save(out)
print('wrote', out, c.size)
