# Liquid Glass Light: Telegram theme for Android

A light theme for Telegram on Android in the style of "liquid glass". Message bubbles,
service pills, the input bar and menus use see-through frosted-white and blue-tinted
colours. They sit on a soft, blurred pastel wallpaper that is built into the theme file.
The accent is a system blue (`#0A84FF`) and toggles are green.

![wallpaper](wallpaper_preview.jpg)

## Install
1. Copy `LiquidGlassLight.attheme` to your phone.
2. Send it to yourself in **Saved Messages**, then tap the file and choose **Apply**.
   (Or open it from a file manager with Telegram.)

## For the best glass look
- **Settings → Chat Settings**: set the corner radius to its highest value.
- **Settings → Power Saving**: leave the animation and blur effects on, so the chat header
  and input bar blur the messages that scroll behind them.

## Rebuild or tweak
Edit the palette at the top of `build_theme.py`. Colours are `#AARRGGBB`, and a lower
alpha gives clearer glass. Then run:

```sh
pip install pillow numpy
python3 build_theme.py
```
