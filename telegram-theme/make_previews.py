#!/usr/bin/env python3
"""Renders mock-up preview screenshots of the Liquid Glass themes.

These are HTML mock-ups drawn with the themes' own colour values and
wallpapers (not captures of the Telegram app). The chat header and input
bar use a CSS backdrop blur to show how the see-through bars look with
Telegram's blur turned on.

Usage: python3 make_previews.py   (needs Node with Playwright)
  -> previews/<theme>.html, then shot.js turns them into PNGs
"""
import base64
import os

import build_theme as b

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "previews")

THEMES = [
    ("light", "Light", b.C, "wallpaper_preview.jpg"),
    ("dark", "Dark", b.dark_colours(), "wallpaper_preview_dark.jpg"),
    ("amoled", "AMOLED", b.amoled_colours(), "wallpaper_preview_amoled.jpg"),
]

CHATS = [
    ("Maya", "Sure, see you at 7!", "18:42", 2, "Pink", False),
    ("Design Team", "Leo: new mockups are up", "18:10", 14, "Violet", True),
    ("Dad", "Call me when you're free", "17:55", 0, "Green", False),
    ("Weekend Trip", "You: I'll book the cabin", "16:20", 0, "Orange", False),
    ("Sam", "Photo", "15:03", 1, "Cyan", False),
    ("Book Club", "Next pick: something short", "Mon", 0, "Blue", True),
    ("Alex", "haha yes", "Sun", 0, "Red", False),
]

MESSAGES = [
    # the first messages scroll up under the see-through header, to show the blur
    ("in", "Okay so who's bringing the blanket this time, because last time it was me twice", "20:58"),
    ("out", "I'll bring it, promise! And the good cups", "21:01"),
    ("out", "Are we still on for Saturday? I can bring the speaker and some snacks", "21:04"),
    ("in", "Yes! Picnic at the lake, I pinned it so nobody forgets", "21:06"),
    ("svc", "Today"),
    ("in", "Hey! Did you try the new theme?", "18:31"),
    ("out", "Just applied it, the glass bubbles look great", "18:32"),
    ("in", "Turn on blur in Power Saving, the header goes frosted when you scroll", "18:33"),
    ("out", "Oh nice, that's the bit I was missing", "18:35"),
    ("reply", "Sure, see you at 7!", "18:42"),
]


def css(v):
    a, r, g, bl = (int(v[i:i + 2], 16) for i in (1, 3, 5, 7))
    return f"rgba({r},{g},{bl},{a / 255:.3f})"


def page(key, label, c, wall):
    k = lambda name: css(c[name])

    def soft(name, alpha):
        v = c[name]
        return css("#%02X%s" % (int(alpha * 255), v[3:]))
    with open(os.path.join(HERE, wall), "rb") as f:
        wall_uri = "data:image/jpeg;base64," + base64.b64encode(f.read()).decode()

    rows = []
    for i, (name, msg, time, unread, colour, muted) in enumerate(CHATS):
        pinned = i < 2   # the first two chats are pinned
        badge = ""
        if unread:
            bg = k("chats_unreadCounterMuted") if muted else k("chats_unreadCounter")
            badge = f'<span class="badge" style="background:{bg}">{unread}</span>'
        rows.append(f'''
        <div class="row" style="background:{k("chats_pinnedOverlay") if pinned else "transparent"}">
          <div class="av" style="background:{k("avatar_background" + colour)}">{name[0]}</div>
          <div class="rt">
            <div class="l1"><span class="nm">{name}</span><span class="dt">{"📌 " if pinned else ""}{time}</span></div>
            <div class="l2"><span class="ms">{msg}</span>{badge}</div>
          </div>
        </div>''')

    bubbles = []
    for m in MESSAGES:
        if m[0] == "svc":
            bubbles.append(f'<div class="svc">{m[1]}</div>')
            continue
        kind, text, time = m
        if kind == "reply":
            bubbles.append(f'''<div class="b in"><div class="rp"><b>You</b><span>Dinner tonight?</span></div>
              {text}<span class="tm">{time}</span></div>''')
        elif kind == "in":
            bubbles.append(f'<div class="b in">{text}<span class="tm">{time}</span></div>')
        else:
            bubbles.append(f'<div class="b out">{text}<span class="tm">{time} <span class="ck">✓✓</span></span></div>')

    return f'''<!DOCTYPE html><html><head><meta charset="utf-8"><style>
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
body {{ font-family: Roboto, "Noto Sans", Arial, sans-serif; background: #d9dde6;
  display: flex; gap: 28px; padding: 28px; width: max-content; }}
body.dk {{ background: #000; }}
.ph {{ width: 360px; height: 780px; border-radius: 34px; overflow: hidden; position: relative;
  box-shadow: 0 10px 40px rgba(0,0,0,.25), 0 0 0 1px rgba(128,128,128,.25); }}
.sb {{ height: 24px; font-size: 12px; padding: 5px 18px; display: flex; justify-content: space-between;
  color: {k("actionBarDefaultTitle")}; }}
.ab {{ height: 56px; display: flex; align-items: center; padding: 0 16px; gap: 16px;
  color: {k("actionBarDefaultTitle")}; font-size: 20px; font-weight: 500; }}
.ic {{ color: {k("actionBarDefaultIcon")}; font-size: 22px; width: 24px; text-align: center; }}
.top {{ position: absolute; left: 0; right: 0; top: 0; z-index: 2; background: {k("actionBarDefault")};
  backdrop-filter: blur(22px) saturate(1.6); -webkit-backdrop-filter: blur(22px) saturate(1.6);
  border-bottom: 1px solid {k("divider")}; }}
/* chat list */
.list {{ background: {k("windowBackgroundWhite")}; height: 100%; }}
.list .top {{ position: static; }}
.tabs {{ display: flex; gap: 22px; padding: 0 18px; font-size: 14px; font-weight: 500;
  color: {k("actionBarTabUnactiveText")}; }}
.tabs span {{ padding: 10px 0; }}
.tabs .on {{ color: {k("actionBarTabActiveText")}; border-bottom: 3px solid {k("actionBarTabLine")}; }}
.row {{ display: flex; gap: 12px; padding: 9px 14px 0; height: 72px; }}
.av {{ width: 54px; height: 54px; border-radius: 50%; color: {k("avatar_text")}; display: flex;
  align-items: center; justify-content: center; font-size: 22px; font-weight: 500; flex: none; }}
.rt {{ flex: 1; border-bottom: 1px solid {k("divider")}; padding-top: 4px; min-width: 0; }}
.l1, .l2 {{ display: flex; justify-content: space-between; align-items: center; gap: 8px; }}
.nm {{ color: {k("chats_name")}; font-weight: 500; font-size: 16px; }}
.dt {{ color: {k("chats_date")}; font-size: 13px; }}
.ms {{ color: {k("chats_message")}; font-size: 15px; margin-top: 5px; white-space: nowrap;
  overflow: hidden; text-overflow: ellipsis; }}
.badge {{ color: {k("chats_unreadCounterText")}; font-size: 12px; font-weight: 600; min-width: 22px;
  height: 22px; border-radius: 11px; display: flex; align-items: center; justify-content: center; padding: 0 6px; }}
.tabs-bar {{ position: absolute; left: 14px; right: 14px; bottom: 14px; height: 64px; z-index: 3;
  border-radius: 32px; display: flex; align-items: center; justify-content: space-around; padding: 0 6px;
  background: {soft("glass_targetMainTabs", 0.72)};
  backdrop-filter: blur(18px) saturate(1.8); -webkit-backdrop-filter: blur(18px) saturate(1.8);
  box-shadow: 0 6px 24px rgba(0,0,0,.18), inset 0 1px 0 rgba(255,255,255,.55), 0 0 0 1px {k("divider")}; }}
.tab {{ display: flex; flex-direction: column; align-items: center; gap: 2px; font-size: 11px;
  color: {k("chats_message")}; padding: 6px 14px; border-radius: 22px; position: relative; }}
.tab b {{ font-size: 19px; font-weight: 400; line-height: 1; }}
.tab.on {{ background: {soft("glass_tabSelected", 0.16)}; color: {k("glass_tabSelectedText")}; font-weight: 500; }}
.tab .cnt {{ position: absolute; top: 0; right: 4px; background: {k("chats_unreadCounter")};
  color: {k("chats_unreadCounterText")}; font-size: 10px; font-weight: 600; border-radius: 8px; padding: 1px 5px; }}
.fab {{ position: absolute; right: 18px; bottom: 92px; width: 56px; height: 56px; border-radius: 50%;
  background: {k("chats_actionBackground")}; color: {k("chats_actionIcon")}; font-size: 24px;
  display: flex; align-items: center; justify-content: center; box-shadow: 0 4px 14px rgba(0,0,0,.25); }}
/* chat */
.chat {{ background: url({wall_uri}) center/cover; height: 100%; }}
.msgs {{ position: absolute; left: 0; right: 0; bottom: 64px; top: 0; padding: 0 10px 64px;  /* scrolled up a little so a bubble slides under the header */
  display: flex; flex-direction: column; justify-content: flex-end; gap: 6px; }}
.svc {{ align-self: center; background: {k("chat_serviceBackground")}; color: {k("chat_serviceText")};
  font-size: 13px; font-weight: 500; padding: 4px 11px; border-radius: 13px; margin: 4px 0;
  backdrop-filter: blur(12px); -webkit-backdrop-filter: blur(12px); }}
.b {{ max-width: 78%; padding: 7px 11px 8px; border-radius: 18px; font-size: 15px; line-height: 1.35;
  box-shadow: 0 1px 2px {k("chat_inBubbleShadow")}; }}
.b .tm {{ font-size: 11.5px; float: right; margin: 7px 0 -4px 10px; }}
.in {{ align-self: flex-start; background: {k("chat_inBubble")}; color: {k("chat_messageTextIn")};
  border-bottom-left-radius: 6px; }}
.in .tm {{ color: {k("chat_inTimeText")}; }}
.out {{ align-self: flex-end; color: {k("chat_messageTextOut")}; border-bottom-right-radius: 6px;
  background: linear-gradient(135deg, {k("chat_outBubble")}, {k("chat_outBubbleGradient")}); }}
.out .tm {{ color: {k("chat_outTimeText")}; }}
.ck {{ color: {k("chat_outSentCheckRead")}; letter-spacing: -3px; }}
.rp {{ border-left: 3px solid {k("chat_inReplyLine")}; padding-left: 7px; margin-bottom: 4px; font-size: 13.5px;
  display: flex; flex-direction: column; }}
.rp b {{ color: {k("chat_inReplyNameText")}; font-weight: 500; }}
.rp span {{ color: {k("chat_inReplyMessageText")}; }}
.hd .ttl {{ display: flex; flex-direction: column; flex: 1; }}
.hd .ttl small {{ font-size: 13px; font-weight: 400; color: {k("actionBarDefaultSubtitle")}; }}
.hd .av {{ width: 40px; height: 40px; font-size: 17px; }}
.pin {{ display: flex; gap: 10px; padding: 7px 16px; border-top: 1px solid {k("divider")};
  font-size: 13.5px; }}
.pin i {{ width: 2px; background: {k("chat_topPanelLine")}; border-radius: 1px; }}
.pin b {{ color: {k("chat_topPanelTitle")}; font-weight: 500; display: block; }}
.pin span {{ color: {k("chat_topPanelMessage")}; }}
.inp {{ position: absolute; left: 0; right: 0; bottom: 0; height: 64px; z-index: 2; display: flex;
  align-items: center; gap: 14px; padding: 0 16px; background: {k("chat_messagePanelBackground")};
  backdrop-filter: blur(22px) saturate(1.6); -webkit-backdrop-filter: blur(22px) saturate(1.6);
  border-top: 1px solid {k("divider")}; }}
.inp .hint {{ flex: 1; color: {k("chat_messagePanelHint")}; font-size: 16px; }}
.inp .ic {{ color: {k("chat_messagePanelIcons")}; }}
.inp .snd {{ width: 42px; height: 42px; border-radius: 50%; background: {k("chat_messagePanelVoiceBackground")};
  color: #fff; display: flex; align-items: center; justify-content: center; font-size: 18px; }}
.tag {{ position: absolute; left: 0; right: 0; bottom: -2px; }}
</style></head><body class="{'dk' if key != 'light' else ''}">
<div class="ph"><div class="list">
  <div class="top"><div class="sb"><span>9:41</span><span>▲ ▮</span></div>
    <div class="ab"><span class="ic">☰</span><span style="flex:1">Telegram</span><span class="ic">⌕</span></div>
    <div class="tabs"><span class="on">All</span><span>Personal</span><span>Work</span><span>Groups</span></div></div>
  {"".join(rows)}
  <div class="fab">✎</div>
  <div class="tabs-bar">
    <div class="tab on"><span class="cnt">17</span><b>💬</b>Chats</div>
    <div class="tab"><b>☺</b>Contacts</div>
    <div class="tab"><b>⚙</b>Settings</div>
    <div class="tab"><b>◉</b>Profile</div>
  </div>
</div></div>
<div class="ph"><div class="chat">
  <div class="top hd"><div class="sb"><span>9:41</span><span>▲ ▮</span></div>
    <div class="ab"><span class="ic">←</span><div class="av" style="background:{k("avatar_backgroundPink")}">M</div>
      <div class="ttl">Maya<small>online</small></div><span class="ic">⋮</span></div>
    <div class="pin"><i></i><div><b>Pinned message</b><span>Saturday: picnic at the lake</span></div></div></div>
  <div class="msgs">{"".join(bubbles)}</div>
  <div class="inp"><span class="ic">☺</span><span class="hint">Message</span><span class="ic">⌁</span>
    <span class="snd">●</span></div>
</div></div>
</body></html>'''


def main():
    os.makedirs(OUT, exist_ok=True)
    for key, label, colours, wall in THEMES:
        with open(os.path.join(OUT, f"{key}.html"), "w") as f:
            f.write(page(key, label, colours, wall))
        print("wrote", f"previews/{key}.html")


if __name__ == "__main__":
    main()
