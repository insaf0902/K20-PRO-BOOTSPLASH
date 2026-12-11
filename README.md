# Redmi K20 Pro Bootsplash — Resurrection Remix

Custom boot logo for the **Redmi K20 Pro / Mi 9T Pro (`raphael`)**, flashable from TWRP / OrangeFox.

<p align="center"><img src="assets/preview.png" width="300" alt="Boot logo preview"></p>

- Silver Resurrection Remix "double swoosh" logo with `#GETRESURRECTED`
- Small outline "unlocked" padlock at the top, like the stock Redmi unlocked boot screen
- Stock-style **Powered by android** lockup with the green robot head at the bottom
- Shown on normal boot **and** on unlocked-bootloader boot (no "unlocked" warning screen)
- Fastboot and "system destroyed" screens stay stock

> ⚠️ **Only for raphael.** The installer refuses to flash on any other device.
>
> Looking for the **Redmi Note 13 Pro+ (`zircon`)**? See [below](#redmi-note-13-pro-zircon).

## Download

Get **`RRSplash-Raphael.zip`** from the [latest release](https://github.com/insaf0902/K20-PRO-BOOTSPLASH/releases/latest).

## Install

1. [Download](https://github.com/insaf0902/K20-PRO-BOOTSPLASH/releases/latest) `RRSplash-Raphael.zip`, or build it yourself (see below).
2. Boot into TWRP / OrangeFox and flash the zip.
3. Reboot.

The installer:

1. checks that the device is `raphael`
2. finds the `logo` partition (`/dev/block/by-name/logo` or `/dev/block/bootdevice/by-name/logo`)
3. checks the image fits the partition
4. backs up your current logo to `/sdcard/logo_backup.img` (once; never overwrites an existing backup)
5. writes the new logo and reads it back to verify

### Restore stock

```sh
fastboot flash logo logo_backup.img
```

or flash `logo.img` from the official MIUI fastboot ROM.

## Build

Requirements: `python3` with Pillow and `zip`. The Poppins font is bundled in `assets/fonts/`.

```sh
./build.sh            # -> out/RRSplash-raphael.zip
```

You can also zip it by hand: `zip -r RRSplash-raphael.zip META-INF cache`.

## Redmi Note 13 Pro+ (`zircon`)

<p align="center"><img src="zircon/preview.png" width="300" alt="zircon boot logo preview"></p>

The same design, laid out for zircon's 1220×2712 panel. The lock icon sits lower so the punch-hole
camera doesn't cover it. Everything for zircon is in [`zircon/`](zircon).

> ⚠️ **Only for zircon** (Redmi Note 13 Pro+, MediaTek MT6886). The installer refuses any other device.
> **Not yet tried on a real phone:** so far it has only been tested against synthetic logo images.
> If it refuses to flash, nothing was changed. Please open an issue with the log.

### How it differs from raphael

zircon is a MediaTek phone. Its `logo` partition holds **every** bootloader picture (boot logo,
charging animation, battery digits…) as zlib-compressed raw frames behind one table. Shipping a whole
`logo.img` would replace those pictures with ones from a different firmware build. Instead, the zip
**patches your own partition** while it flashes:

1. checks the device is `zircon`
2. finds `logo` (or `logo_a` / `logo_b`, using the active slot)
3. reads it and checks it is a MediaTek logo image (magic `0x58881688`, `LOGO` name, sane table)
4. unpacks frame 0 (the boot logo) and works out its format from its size and first pixel:
   1220×2712 32-bit with alpha last or first, or RGB565. **Any other result aborts with nothing written.**
5. builds the new image: the original header and table, the new frame 0, every other frame copied byte for byte
6. checks the new image is well formed and fits the partition
7. backs up the partition to `/sdcard/logo_backup.img` (or `logo_a_backup.img`…), only once, and
   **refuses to flash if it can't save a backup**
8. writes the new image, reads it back to compare, and puts the original back if they differ

It brings its own static **arm64** busybox (Ubuntu `busybox-static` 1.36.1). The 32-bit busybox the
raphael zip uses may not run on MT6886: its Cortex-A715 cores have no 32-bit mode.

Every colour in the picture has equal red and blue values, so it looks the same whether the bootloader
reads pixels as BGRA or RGBA. Only frame 0 is replaced. If your bootloader shows a separate picture for
unlocked boot, fastboot or charging, those stay stock.

### Install / restore

Flash `RRSplash-zircon.zip` from a recovery for zircon (TWRP / OrangeFox) with internal storage
decrypted, then reboot. To restore:

```sh
fastboot flash logo logo_backup.img        # or logo_a / logo_b, matching the backup's name
```

To patch on a PC instead (for example with a `logo.img` from the fastboot ROM):

```sh
python3 zircon/tools/mtklogo.py info  logo.img                    # list the pictures
python3 zircon/tools/mtklogo.py patch logo.img zircon/boot_logo_1220x2712.png logo-rr.img
fastboot flash logo logo-rr.img
```

### Build and test

```sh
zircon/build.sh                    # -> out/RRSplash-zircon.zip
zircon/tools/test.sh               # runs the installer against synthetic logo partitions
QEMU=1 zircon/tools/test.sh        # same, but with the bundled arm64 busybox (needs qemu-user-static)
```

The test checks that the installer's output matches `mtklogo.py patch` byte for byte for each pixel
format, that flashing twice gives the same result, and that wrong devices, non-MediaTek data and
unknown frame sizes are refused without touching the partition.

| Path | Contents |
|---|---|
| `zircon/META-INF/com/google/android/update-binary` | Unpacks the zip, starts the bundled busybox |
| `zircon/META-INF/com/google/android/updater-script` | On-device patcher (steps above) |
| `zircon/bin/busybox` | Static arm64 busybox 1.36.1 (GPL-2.0, see `busybox.COPYING`) |
| `zircon/boot_logo_1220x2712.png` | Final boot picture |
| `zircon/tools/make.py` | Composes the 1220×2712 boot picture |
| `zircon/tools/mtklogo.py` | MediaTek logo tool: payloads, PC-side patch, info, test images |
| `zircon/tools/test.sh` | Installer test harness |

## Repository layout (raphael)

| Path | Contents |
|---|---|
| `META-INF/com/google/android/update-binary` | Installer: shell script with busybox attached (from topjohnwu's Magisk) |
| `META-INF/com/google/android/updater-script` | Install logic (device check, backup, flash, verify) |
| `cache/logo.img` | Ready-to-flash `logo` partition image |
| `assets/source.png` | Original artwork (`#GETRESURRECTED`) |
| `assets/rr_swoosh.svg` | Resurrection Remix logo (from Simple Icons) |
| `assets/rr_swoosh_mask.png` | The SVG rendered to 1200×1200 (`tools/render_svg.js`) |
| `assets/boot_logo_1080x2340.png` | Final boot picture |
| `assets/fonts/Poppins-*.ttf` | Poppins font (SIL OFL 1.1, see `OFL-Poppins.txt`) |
| `tools/make.py` | Composes the 1080×2340 boot picture |
| `tools/pack.py` | Writes the picture into slots 1 and 3 of `logo.img` |
| `tools/render_svg.js` | Renders the SVG with Playwright/Chromium |

## `logo.img` format

Xiaomi `LOGO!!!!` format: zeros up to `0x4000`, then the magic `LOGO!!!!` followed by
(offset, length) pairs counted in 4 KiB blocks. Each slot holds an uncompressed 24-bit BMP.

| Slot | Offset | Size | Screen |
|---|---|---|---|
| 1 | `0x5000` | 1080×2340 | Boot logo |
| 2 | `0x740000` | 1080×1920 | Fastboot (stock) |
| 3 | `0xD2F000` | 1080×2340 | Boot logo, unlocked bootloader |
| 4 | `0x146A000` | 1080×1920 | "The system has been destroyed" (stock) |

## Credits

- Resurrection Remix logo: Resurrection Remix OS, via [Simple Icons](https://simpleicons.org/). No license is
  stated for this icon; it belongs to the Resurrection Remix project.
- The Android robot is reproduced or modified from work created and shared by Google and used according
  to terms described in the [Creative Commons 3.0 Attribution License](https://creativecommons.org/licenses/by/3.0/).
  Android is a trademark of Google LLC.
- [Poppins](https://fonts.google.com/specimen/Poppins) font: The Poppins Project Authors, SIL Open Font License 1.1.
- Installer `update-binary` and busybox: topjohnwu (Magisk).
- zircon busybox: [BusyBox](https://busybox.net/) (GPL-2.0), Ubuntu `busybox-static` 1:1.36.1-6ubuntu3.1 arm64 build; source: Ubuntu package `busybox` of the same version.
- zircon panel size from Xiaomi's [kernel source](https://github.com/MiCode/Xiaomi_Kernel_OpenSource/tree/zircon-t-oss).
- Based on the original EvoSplash zip for raphael.
