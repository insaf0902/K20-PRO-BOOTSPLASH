# Liquid Glass: Telegram themes for Android

Light, dark and AMOLED themes for Telegram on Android in the style of "liquid glass". Message
bubbles, service pills, the input bar and menus use see-through colours over a soft,
blurred wallpaper that is built into each theme file. The accent is a system blue
(`#0A84FF`) and toggles are green.

Each wallpaper has **liquid-glass drops** on it: clear, merged shapes that bend and
deepen the colours behind them. Each drop has a bright rim on the side facing the light,
a faint rainbow at the edge, and a soft shadow. In AMOLED the drops are only outlines,
so the black around them stays true black.

<img src="wallpaper_preview.jpg" width="180"> <img src="wallpaper_preview_dark.jpg" width="180"> <img src="wallpaper_preview_amoled.jpg" width="180">

| Theme | File | Look |
|---|---|---|
| Light | `LiquidGlassLight.attheme` | Frosted white glass over a pastel wallpaper |
| Dark | `LiquidGlassDark.attheme` | Smoked glass over a deep blue, violet, teal and magenta wallpaper; your messages are see-through blue to indigo |
| AMOLED | `LiquidGlassAMOLED.attheme` | True-black screens, menus and pop-ups (those pixels switch off), with dim colour glows in the chat wallpaper and the same smoked glass |

## Previews
These are mock-ups drawn with each theme's real colours and wallpaper, not captures
of the Telegram app. In the chat, a message is scrolling under the header to show how
it looks with Telegram's blur on.

**Light**
![Light](previews/light.png)

**Dark**
![Dark](previews/dark.png)

**AMOLED**
![AMOLED](previews/amoled.png)

## Install
1. Copy one of the `.attheme` files to your phone.
2. Send it to yourself in **Saved Messages**, then tap the file and choose **Apply**.
   (Or open it from a file manager with Telegram.)

## Main screen
Telegram shows wallpapers only inside chats. Its main screen (the chat list) can have
only a single background colour, so the glass look there comes from colour:
- **Background:** the chat list is tinted to match the glass, icy lavender in Light and
  deep navy in Dark. AMOLED stays true black.
- **Pinned chats:** pinned chats sit on a faint violet glass strip.
- **Header:** the header is see-through, so with blur on, chats scrolling under it look
  frosted.

### Bottom tab bar
The themes also colour Telegram's floating glass tab bar (Chats, Contacts, Settings,
Profile): frosted white in Light, smoked navy in Dark and near-black smoked glass in
AMOLED. The selected tab is blue. Telegram doesn't publish the names of these settings,
so they come from a community report and may not match your version (see
`glass_targetMainTabs`, `glass_tabSelected` and `glass_tabSelectedText` in
`build_theme.py`). If a part of the bar doesn't change, open the theme in Telegram's
theme editor, tap the palette button, then tap the bar. The editor lists the settings
that control it.

### Wallpaper not showing?
- Re-apply the latest theme file. Earlier versions set a solid chat background colour,
  which Telegram showed in place of the wallpaper.
- If you once picked a wallpaper yourself, Telegram may keep it. Go to **Settings →
  Chat Settings → Change Wallpaper** and choose the theme's wallpaper, which is
  usually first in the list.
- A channel or chat can have its own wallpaper. Check that chat's own wallpaper option
  in its menu.

## Blur in chats
In all three themes the chat header, input bar, pinned-message bar and music player are
see-through, at about 70–80% opacity. With Telegram's blur on, the messages that scroll
under them show through as blurred glass. A theme file can't switch the blur on, so
turn it on yourself:

- **Settings → Power Saving**: keep the effects on (or turn Power Saving off), and make
  sure the blur option under the interface effects is on. On some phones Telegram turns
  blur off by default to save performance.
- If your Telegram version has no blur option, the bars still look see-through, but the
  messages behind them aren't blurred.

The wallpapers are drawn into the theme files, so they look the same whether or not
the blur is on.

## For the best glass look
- **Settings → Chat Settings**: set the corner radius to its highest value.

## Rebuild or tweak
Edit the palette at the top of `build_theme.py`. The dark theme is made from the light
one through `DARK_REMAP`, with per-key changes in `DARK_OVERRIDES`. The AMOLED theme is made
from the dark one the same way (`AMOLED_REMAP`, `AMOLED_OVERRIDES`). `GLASS_BAR` sets how
see-through the chat bars are. `GLASS_SHAPES` sets where the glass drops sit and how big they
are, and the `glass=` settings on each wallpaper set rim brightness, tint and shadow. Colours are `#AARRGGBB`, and a lower
alpha gives clearer glass. Then run:

```sh
pip install pillow numpy
python3 build_theme.py   # builds all three themes
```

To redraw the previews (needs Node with Playwright):

```sh
python3 make_previews.py && node shot.js
```
