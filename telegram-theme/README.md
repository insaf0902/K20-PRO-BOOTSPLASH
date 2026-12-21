# Liquid Glass: Telegram themes for Android

Light and dark themes for Telegram on Android in the style of "liquid glass". Message
bubbles, service pills, the input bar and menus use see-through colours over a soft,
blurred wallpaper that is built into each theme file. The accent is a system blue
(`#0A84FF`) and toggles are green.

| Theme | File | Look |
|---|---|---|
| Light | `LiquidGlassLight.attheme` | Frosted white glass over a pastel wallpaper |
| Dark | `LiquidGlassDark.attheme` | Smoked glass over a deep blue, violet, teal and magenta wallpaper; your messages are see-through blue to indigo |

<img src="wallpaper_preview.jpg" width="180"> <img src="wallpaper_preview_dark.jpg" width="180">

## Install
1. Copy `LiquidGlassLight.attheme` or `LiquidGlassDark.attheme` to your phone.
2. Send it to yourself in **Saved Messages**, then tap the file and choose **Apply**.
   (Or open it from a file manager with Telegram.)

## For the best glass look
- **Settings → Chat Settings**: set the corner radius to its highest value.
- **Settings → Power Saving**: leave the animation and blur effects on, so the chat header
  and input bar blur the messages that scroll behind them.

## Rebuild or tweak
Edit the palette at the top of `build_theme.py`. The dark theme is made from the light
one through `DARK_REMAP`, with per-key changes in `DARK_OVERRIDES`. Colours are `#AARRGGBB`, and a lower
alpha gives clearer glass. Then run:

```sh
pip install pillow numpy
python3 build_theme.py   # builds both themes
```
