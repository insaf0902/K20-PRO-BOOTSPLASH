#!/usr/bin/env python3
"""Builds "Liquid Glass" Light, Dark and AMOLED, Telegram for Android themes (.attheme).

The themes lean on translucent (alpha) colours laid over a soft, blurred
wallpaper that is embedded in the file, so bubbles, panels and service
messages read like frosted (light) or smoked (dark, AMOLED) glass.

Each wallpaper has liquid-glass drops on it: clear shapes that bend the
colours behind them, with a bright rim where the light catches the edge.

The chat header, input bar, pinned bar and player are kept see-through
(GLASS_BAR), so that Telegram's own in-chat blur shows the messages
scrolling behind them as blurred glass. A theme cannot switch that blur
on: it is Telegram's setting (see README).

Usage: python3 build_theme.py
  -> writes LiquidGlassLight/Dark/AMOLED.attheme
"""
import io
import os

import numpy as np
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))

# ---- palette -------------------------------------------------------------
ACCENT = "#FF0A84FF"        # iOS-style system blue
ACCENT_SOFT = "#330A84FF"
TEXT = "#FF1C1C1E"
TEXT_2 = "#FF6E6E73"
TEXT_3 = "#FF8E8E93"
GLASS = "#B8FFFFFF"         # frosted white, ~72% opacity
GLASS_STRONG = "#E6FFFFFF"  # ~90%
GLASS_BAR = "#C7F7F9FC"   # ~78%: lets the in-chat blur show through
SURFACE = "#FFF4F6FA"
CARD = "#FFF3F4FC"          # icy lavender: main screen and cards, tinted like the glass
CARD_UNDER = "#FFE7EBF7"    # a shade deeper, behind cards and section headers
HAIRLINE = "#1F3C3C43"
OUT_BUBBLE = "#C7D6E9FF"    # tinted glass
OUT_BUBBLE_2 = "#C7E3DAFF"

C = {
    # ---- window / lists ---------------------------------------------------
    "windowBackgroundWhite": CARD,
    "windowBackgroundGray": CARD_UNDER,
    "windowBackgroundWhiteBlackText": TEXT,
    "windowBackgroundWhiteGrayText": TEXT_3,
    "windowBackgroundWhiteGrayText2": TEXT_3,
    "windowBackgroundWhiteGrayText3": TEXT_3,
    "windowBackgroundWhiteGrayText4": TEXT_2,
    "windowBackgroundWhiteGrayIcon": TEXT_3,
    "windowBackgroundWhiteBlueText": ACCENT,
    "windowBackgroundWhiteBlueText4": ACCENT,
    "windowBackgroundWhiteBlueHeader": ACCENT,
    "windowBackgroundWhiteBlueIcon": ACCENT,
    "windowBackgroundWhiteBlueButton": ACCENT,
    "windowBackgroundWhiteLinkText": ACCENT,
    "windowBackgroundWhiteValueText": ACCENT,
    "windowBackgroundWhiteInputField": "#FFD1D1D6",
    "windowBackgroundWhiteInputFieldActivated": ACCENT,
    "windowBackgroundWhiteHintText": TEXT_3,
    "windowBackgroundChecked": ACCENT,
    "windowBackgroundCheckText": "#FFFFFFFF",
    "graySection": CARD_UNDER,
    "graySectionText": TEXT_2,
    "divider": HAIRLINE,
    "listSelectorSDK21": "#140A84FF",
    "progressCircle": ACCENT,
    "fastScrollActive": ACCENT,
    "fastScrollInactive": "#FFC7C7CC",
    "fastScrollText": "#FFFFFFFF",
    "switchTrack": "#FFE3E3E8",
    "switchTrackChecked": "#FF34C759",
    "switch2Track": "#FFE3E3E8",
    "switch2TrackChecked": "#FF34C759",
    "checkbox": ACCENT,
    "checkboxCheck": "#FFFFFFFF",
    "checkboxSquareBackground": ACCENT,
    "checkboxSquareCheck": "#FFFFFFFF",
    "checkboxSquareUnchecked": "#FFC7C7CC",
    "radioBackground": "#FFC7C7CC",
    "radioBackgroundChecked": ACCENT,
    "featuredStickers_addButton": ACCENT,
    "featuredStickers_addButtonPressed": "#FF0070E0",
    "featuredStickers_buttonText": "#FFFFFFFF",
    "featuredStickers_unread": ACCENT,
    "contextProgressInner1": ACCENT_SOFT,
    "contextProgressOuter1": ACCENT,
    "undo_background": "#E61C1C1E",
    "undo_infoColor": "#FFFFFFFF",
    "undo_cancelColor": "#FF64D2FF",
    # ---- action bar -------------------------------------------------------
    "actionBarDefault": GLASS_BAR,
    "actionBarDefaultIcon": ACCENT,
    "actionBarDefaultTitle": TEXT,
    "actionBarDefaultSubtitle": TEXT_3,
    "actionBarDefaultSelector": "#1A0A84FF",
    "actionBarDefaultSearch": TEXT,
    "actionBarDefaultSearchPlaceholder": TEXT_3,
    "actionBarDefaultSubmenuBackground": GLASS_STRONG,
    "actionBarDefaultSubmenuItem": TEXT,
    "actionBarDefaultSubmenuItemIcon": TEXT_2,
    "actionBarDefaultSubmenuSeparator": "#0F000000",
    "actionBarActionModeDefault": GLASS_BAR,
    "actionBarActionModeDefaultIcon": ACCENT,
    "actionBarActionModeDefaultTop": "#0F000000",
    "actionBarActionModeDefaultSelector": "#1A0A84FF",
    "actionBarDefaultArchived": "#FFEEF0F5",
    "actionBarDefaultArchivedIcon": TEXT_2,
    "actionBarDefaultArchivedTitle": TEXT,
    "actionBarDefaultArchivedSelector": "#14000000",
    "actionBarTabActiveText": ACCENT,
    "actionBarTabUnactiveText": TEXT_3,
    "actionBarTabLine": ACCENT,
    "actionBarTabSelector": "#140A84FF",
    "actionBarWhiteSelector": "#140A84FF",
    "actionBarBrowser": GLASS_BAR,
    # ---- glass bottom tab bar (Chats / Contacts / Settings / Profile) ------
    # Key names come from a community report on Telegram's glass redesign:
    # unset, the selected tab falls back to chat_messagePanelSend. Telegram
    # ignores keys it does not know, so these are harmless if names differ.
    "glass_targetMainTabs": "#FFF7F8FE",   # the tint the frosted bar blends toward
    "glass_tabSelected": ACCENT,           # selected tab pill
    "glass_tabSelectedText": ACCENT,       # selected tab icon and label
    # ---- chat list --------------------------------------------------------
    "chats_name": TEXT,
    "chats_secretName": "#FF34C759",
    "chats_secretIcon": "#FF34C759",
    "chats_message": TEXT_3,
    "chats_message_threeLines": TEXT_3,
    "chats_nameMessage": TEXT,
    "chats_nameMessage_threeLines": TEXT,
    "chats_attachMessage": ACCENT,
    "chats_actionMessage": ACCENT,
    "chats_draft": "#FFFF3B30",
    "chats_date": TEXT_3,
    "chats_pinnedOverlay": "#127A6CF0",   # pinned chats: a faint violet glass strip
    "chats_pinnedIcon": "#FFC7C7CC",
    "chats_tabletSelectedOverlay": "#140A84FF",
    "chats_unreadCounter": ACCENT,
    "chats_unreadCounterMuted": "#FFC7C7CC",
    "chats_unreadCounterText": "#FFFFFFFF",
    "chats_mentionIcon": "#FFFFFFFF",
    "chats_muteIcon": "#FFC7C7CC",
    "chats_sentCheck": ACCENT,
    "chats_sentReadCheck": ACCENT,
    "chats_sentClock": TEXT_3,
    "chats_sentError": "#FFFF3B30",
    "chats_sentErrorIcon": "#FFFFFFFF",
    "chats_verifiedBackground": ACCENT,
    "chats_verifiedCheck": "#FFFFFFFF",
    "chats_onlineCircle": "#FF34C759",
    "chats_actionBackground": ACCENT,
    "chats_actionPressedBackground": "#FF0070E0",
    "chats_actionIcon": "#FFFFFFFF",
    "chats_archiveBackground": "#FF8E8E93",
    "chats_archivePinBackground": "#FFAEAEB2",
    "chats_archiveIcon": "#FFFFFFFF",
    "chats_archiveText": "#FFFFFFFF",
    "chats_menuBackground": "#FFFBFCFE",
    "chats_menuItemText": TEXT,
    "chats_menuItemIcon": TEXT_2,
    "chats_menuItemCheck": ACCENT,
    "chats_menuName": TEXT,
    "chats_menuPhone": TEXT_2,
    "chats_menuPhoneCats": TEXT_2,
    "chats_menuCloud": "#FFFFFFFF",
    "chats_menuCloudBackgroundCats": ACCENT,
    "chats_menuTopBackground": "#FFE6EEFB",
    "chats_menuTopBackgroundCats": "#FFE6EEFB",
    "chats_menuTopShadow": "#00000000",
    "chats_menuTopShadowCats": "#00000000",
    # ---- profile / avatars ------------------------------------------------
    "avatar_backgroundActionBarBlue": GLASS_BAR,
    "avatar_actionBarIconBlue": ACCENT,
    "avatar_actionBarSelectorBlue": "#1A0A84FF",
    "avatar_subtitleInProfileBlue": TEXT_2,
    "avatar_backgroundInProfileBlue": ACCENT,
    "avatar_backgroundSaved": ACCENT,
    "avatar_backgroundArchived": "#FFAEAEB2",
    "avatar_backgroundBlue": "#FF5AC8FA",
    "avatar_backgroundCyan": "#FF64D2FF",
    "avatar_backgroundGreen": "#FF30D158",
    "avatar_backgroundOrange": "#FFFF9F0A",
    "avatar_backgroundPink": "#FFFF6482",
    "avatar_backgroundRed": "#FFFF453A",
    "avatar_backgroundViolet": "#FFBF5AF2",
    "avatar_text": "#FFFFFFFF",
    "profile_title": TEXT,
    "profile_status": TEXT_2,
    "profile_actionBackground": ACCENT,
    "profile_actionPressedBackground": "#FF0070E0",
    "profile_actionIcon": "#FFFFFFFF",
    "profile_verifiedBackground": ACCENT,
    "profile_verifiedCheck": "#FFFFFFFF",
    "profile_tabText": TEXT_3,
    "profile_tabSelectedText": ACCENT,
    "profile_tabSelectedLine": ACCENT,
    "profile_tabSelector": "#140A84FF",
    # ---- chat: bubbles ----------------------------------------------------
    "chat_inBubble": GLASS,
    "chat_inBubbleSelected": "#D9EAF2FF",
    "chat_inBubbleShadow": "#14000000",
    "chat_outBubble": OUT_BUBBLE,
    "chat_outBubbleGradient": OUT_BUBBLE_2,
    "chat_outBubbleSelected": "#E0C2DCFF",
    "chat_outBubbleShadow": "#14000000",
    "chat_messageTextIn": TEXT,
    "chat_messageTextOut": TEXT,
    "chat_messageLinkIn": ACCENT,
    "chat_messageLinkOut": "#FF0062CC",
    "chat_textSelectBackground": "#330A84FF",
    "chat_inTimeText": TEXT_3,
    "chat_outTimeText": "#FF5E7FA8",
    "chat_inTimeSelectedText": TEXT_3,
    "chat_outTimeSelectedText": "#FF5E7FA8",
    "chat_outSentCheck": "#FF3C8CE6",
    "chat_outSentCheckSelected": "#FF3C8CE6",
    "chat_outSentCheckRead": "#FF0A84FF",
    "chat_outSentCheckReadSelected": "#FF0A84FF",
    "chat_outSentClock": "#FF5E7FA8",
    "chat_outSentClockSelected": "#FF5E7FA8",
    "chat_inSentClock": TEXT_3,
    "chat_inViews": TEXT_3,
    "chat_outViews": "#FF5E7FA8",
    "chat_inMenu": TEXT_3,
    "chat_outMenu": "#FF5E7FA8",
    "chat_inReplyLine": ACCENT,
    "chat_outReplyLine": "#FF0062CC",
    "chat_inReplyNameText": ACCENT,
    "chat_outReplyNameText": "#FF0062CC",
    "chat_inReplyMessageText": TEXT,
    "chat_outReplyMessageText": TEXT,
    "chat_inReplyMediaMessageText": TEXT_3,
    "chat_outReplyMediaMessageText": "#FF5E7FA8",
    "chat_inForwardedNameText": ACCENT,
    "chat_outForwardedNameText": "#FF0062CC",
    "chat_inViaBotNameText": ACCENT,
    "chat_outViaBotNameText": "#FF0062CC",
    "chat_inPreviewLine": ACCENT,
    "chat_outPreviewLine": "#FF0062CC",
    "chat_inSiteNameText": ACCENT,
    "chat_outSiteNameText": "#FF0062CC",
    "chat_inContactNameText": ACCENT,
    "chat_outContactNameText": "#FF0062CC",
    "chat_inInstant": ACCENT,
    "chat_outInstant": "#FF0062CC",
    "chat_inLoader": ACCENT,
    "chat_outLoader": "#FF3C8CE6",
    "chat_inLoaderSelected": "#FF0070E0",
    "chat_outLoaderSelected": "#FF0070E0",
    "chat_inMediaIcon": "#FFFFFFFF",
    "chat_outMediaIcon": "#FFFFFFFF",
    "chat_inFileBackground": "#330A84FF",
    "chat_outFileBackground": "#330062CC",
    "chat_inAudioProgress": "#FFFFFFFF",
    "chat_outAudioProgress": "#FFDDEBFF",
    "chat_inAudioSeekbar": "#33000000",
    "chat_inAudioSeekbarFill": ACCENT,
    "chat_outAudioSeekbar": "#330062CC",
    "chat_outAudioSeekbarFill": "#FF0062CC",
    "chat_inVoiceSeekbar": "#33000000",
    "chat_inVoiceSeekbarFill": ACCENT,
    "chat_outVoiceSeekbar": "#400062CC",
    "chat_outVoiceSeekbarFill": "#FF0062CC",
    "chat_inAudioTitleText": TEXT,
    "chat_outAudioTitleText": TEXT,
    "chat_inAudioPerformerText": TEXT_3,
    "chat_outAudioPerformerText": "#FF5E7FA8",
    "chat_inFileNameText": TEXT,
    "chat_outFileNameText": TEXT,
    "chat_inFileInfoText": TEXT_3,
    "chat_outFileInfoText": "#FF5E7FA8",
    # ---- chat: service, wallpaper, misc ----------------------------------
    "chat_serviceBackground": "#59FFFFFF",
    "chat_serviceBackgroundSelected": "#80FFFFFF",
    "chat_serviceText": "#FF3A3A3C",
    "chat_serviceLink": ACCENT,
    "chat_serviceIcon": "#FF3A3A3C",
    # No "chat_wallpaper" key: Telegram uses that solid colour in place of
    # the wallpaper image built into the file, so the image would not show.
    "chat_selectedBackground": "#260A84FF",
    "chat_unreadMessagesStartBackground": GLASS,
    "chat_unreadMessagesStartText": ACCENT,
    "chat_unreadMessagesStartArrowIcon": ACCENT,
    "chat_status": ACCENT,
    "chat_goDownButton": GLASS_STRONG,
    "chat_goDownButtonIcon": TEXT_2,
    "chat_goDownButtonCounterBackground": ACCENT,
    "chat_goDownButtonCounter": "#FFFFFFFF",
    "chat_topPanelBackground": GLASS_BAR,
    "chat_topPanelLine": ACCENT,
    "chat_topPanelTitle": ACCENT,
    "chat_topPanelMessage": TEXT_2,
    "chat_topPanelClose": TEXT_3,
    "chat_replyPanelIcons": ACCENT,
    "chat_replyPanelName": ACCENT,
    "chat_replyPanelLine": HAIRLINE,
    "chat_replyPanelClose": TEXT_3,
    "chat_secretTimerBackground": "#66000000",
    "chat_secretTimerText": "#FFFFFFFF",
    "chat_stickerNameText": "#FFFFFFFF",
    "chat_botButtonText": TEXT,
    "chat_botKeyboardButtonBackground": GLASS_STRONG,
    "chat_botKeyboardButtonBackgroundPressed": "#FFE5E5EA",
    "chat_botKeyboardButtonText": TEXT,
    "chat_reactionServiceButtonBackgroundSelected": "#590A84FF",
    # ---- chat: input panel & emoji ---------------------------------------
    "chat_messagePanelBackground": GLASS_BAR,
    "chat_messagePanelShadow": "#0F000000",
    "chat_messagePanelText": TEXT,
    "chat_messagePanelHint": TEXT_3,
    "chat_messagePanelCursor": ACCENT,
    "chat_messagePanelIcons": TEXT_3,
    "chat_messagePanelSend": ACCENT,
    "chat_messagePanelVoiceLock": TEXT_3,
    "chat_messagePanelVoiceLockBackground": GLASS_STRONG,
    "chat_messagePanelVoicePressed": "#FFFFFFFF",
    "chat_messagePanelVoiceBackground": ACCENT,
    "chat_messagePanelVoiceDelete": TEXT_3,
    "chat_messagePanelVoiceDuration": TEXT,
    "chat_recordedVoiceBackground": ACCENT,
    "chat_recordedVoicePlayPause": "#FFFFFFFF",
    "chat_recordedVoiceProgress": "#80FFFFFF",
    "chat_recordedVoiceProgressInner": "#FFFFFFFF",
    "chat_recordedVoiceDot": "#FFFF3B30",
    "chat_recordVoiceCancel": ACCENT,
    "chat_recordTime": TEXT_2,
    "chat_emojiPanelBackground": "#E6F4F6FA",
    "chat_emojiPanelShadowLine": "#0F000000",
    "chat_emojiPanelEmptyText": TEXT_3,
    "chat_emojiPanelIcon": TEXT_3,
    "chat_emojiPanelIconSelected": ACCENT,
    "chat_emojiPanelStickerPackSelector": "#1A0A84FF",
    "chat_emojiPanelStickerPackSelectorLine": ACCENT,
    "chat_emojiPanelBackspace": TEXT_3,
    "chat_emojiPanelTrendingTitle": TEXT,
    "chat_emojiPanelTrendingDescription": TEXT_3,
    "chat_emojiPanelBadgeBackground": ACCENT,
    "chat_emojiPanelBadgeText": "#FFFFFFFF",
    "chat_emojiPanelStickerSetName": TEXT_3,
    "chat_emojiPanelStickerSetNameIcon": TEXT_3,
    "chat_emojiSearchBackground": "#14767680",
    "chat_emojiSearchIcon": TEXT_3,
    "chat_emojiBottomPanelIcon": TEXT_3,
    "chat_attachCameraIcon": "#FFFFFFFF",
    "chat_attachGalleryBackground": ACCENT,
    "chat_attachGalleryIcon": "#FFFFFFFF",
    "chat_attachFileBackground": "#FF34AADC",
    "chat_attachFileIcon": "#FFFFFFFF",
    "chat_attachAudioBackground": "#FFFF9500",
    "chat_attachAudioIcon": "#FFFFFFFF",
    "chat_attachLocationBackground": "#FF34C759",
    "chat_attachLocationIcon": "#FFFFFFFF",
    "chat_attachContactBackground": "#FFFFCC00",
    "chat_attachContactIcon": "#FFFFFFFF",
    "chat_attachPollBackground": "#FFFF9F0A",
    "chat_attachPollIcon": "#FFFFFFFF",
    "chat_attachUnactiveTab": TEXT_3,
    "chat_attachActiveTab": ACCENT,
    "chat_attachEmptyImage": "#FFC7C7CC",
    "chat_attachPhotoBackground": "#0A000000",
    # ---- dialogs / sheets -------------------------------------------------
    "dialogBackground": "#F7FBFCFE",
    "dialogBackgroundGray": SURFACE,
    "dialogTextBlack": TEXT,
    "dialogTextGray": TEXT_2,
    "dialogTextGray2": TEXT_3,
    "dialogTextGray3": TEXT_3,
    "dialogTextBlue": ACCENT,
    "dialogTextLink": ACCENT,
    "dialogTextHint": TEXT_3,
    "dialogLinkSelection": "#330A84FF",
    "dialogIcon": TEXT_2,
    "dialogButton": ACCENT,
    "dialogButtonSelector": "#140A84FF",
    "dialogInputField": "#FFD1D1D6",
    "dialogInputFieldActivated": ACCENT,
    "dialogCheckboxSquareBackground": ACCENT,
    "dialogCheckboxSquareCheck": "#FFFFFFFF",
    "dialogCheckboxSquareUnchecked": "#FFC7C7CC",
    "dialogRoundCheckBox": ACCENT,
    "dialogRoundCheckBoxCheck": "#FFFFFFFF",
    "dialogRadioBackground": "#FFC7C7CC",
    "dialogRadioBackgroundChecked": ACCENT,
    "dialogSearchBackground": "#14767680",
    "dialogSearchHint": TEXT_3,
    "dialogSearchIcon": TEXT_3,
    "dialogSearchText": TEXT,
    "dialogFloatingButton": ACCENT,
    "dialogFloatingButtonPressed": "#FF0070E0",
    "dialogFloatingIcon": "#FFFFFFFF",
    "dialogLineProgress": ACCENT,
    "dialogLineProgressBackground": "#FFE5E5EA",
    "dialogGrayLine": HAIRLINE,
    "dialogScrollGlow": "#FFF4F6FA",
    "dialogBadgeBackground": ACCENT,
    "dialogBadgeText": "#FFFFFFFF",
    "dialogShadowLine": "#0F000000",
    "dialogTopBackground": "#FFC7C7CC",
    "key_sheet_scrollUp": "#FFC7C7CC",
    "key_sheet_other": "#FFC7C7CC",
    # ---- player / calls ---------------------------------------------------
    "inappPlayerBackground": GLASS_BAR,
    "inappPlayerPlayPause": ACCENT,
    "inappPlayerTitle": TEXT,
    "inappPlayerPerformer": TEXT_2,
    "inappPlayerClose": TEXT_3,
    "returnToCallBackground": "#FF34C759",
    "returnToCallText": "#FFFFFFFF",
    "player_actionBarTitle": TEXT,
    "player_actionBarSubtitle": TEXT_3,
    "player_actionBarSelector": "#140A84FF",
    "player_actionBarItems": TEXT_2,
    "player_background": "#FFFBFCFE",
    "player_button": TEXT,
    "player_buttonActive": ACCENT,
    "player_progress": ACCENT,
    "player_progressBackground": "#FFE5E5EA",
    "player_progressCachedBackground": "#FFD1D1D6",
    "player_time": TEXT_3,
    "files_folderIconBackground": "#FFE6EEFB",
    "files_folderIcon": ACCENT,
    "files_iconText": "#FFFFFFFF",
    "location_sendLocationBackground": ACCENT,
    "location_sendLocationIcon": "#FFFFFFFF",
    "location_sendLiveLocationBackground": "#FFFF9500",
    "location_sendLiveLocationIcon": "#FFFFFFFF",
    "passport_authorizeBackground": ACCENT,
    "passport_authorizeText": "#FFFFFFFF",
    "picker_enabledButton": ACCENT,
    "picker_badge": ACCENT,
    "picker_badgeText": "#FFFFFFFF",
    "statisticChartLine_blue": ACCENT,
}


# ---- dark variant ----------------------------------------------------------
# The dark theme is the light one with every colour value swapped through
# this table (same role -> dark equivalent). Pure white is left out on
# purpose: it is mostly text/icons on the accent colour, which stay white.
DARK_REMAP = {
    # text
    "#FF1C1C1E": "#FFF2F2F7",
    "#FF6E6E73": "#FFAEAEB2",
    "#FF8E8E93": "#FF8D8D96",
    "#FF3A3A3C": "#FFF2F2F7",
    # accent shades
    "#FF0070E0": "#FF409CFF",
    "#FF0062CC": "#FF9FCBFF",
    "#FF5E7FA8": "#FFA3BCE0",
    "#FF3C8CE6": "#FF7FB6FF",
    # surfaces
    "#FFF4F6FA": "#FF0B0D12",
    "#FFFBFCFE": "#FF15171D",
    "#FFE6EEFB": "#FF1A2233",
    "#FFEAF0FA": "#FF0E1118",
    "#FFEEF0F5": "#FF1A1C22",
    # smoked glass
    "#B8FFFFFF": "#A62A2D38",
    "#E6FFFFFF": "#E62A2C34",
    "#C7F7F9FC": "#B8141620",
    "#E6F4F6FA": "#E60F1116",
    "#F7FBFCFE": "#F71C1E26",
    "#C7D6E9FF": "#B81E58C8",
    "#C7E3DAFF": "#B84A3FC0",
    "#D9EAF2FF": "#D9343848",
    "#E0C2DCFF": "#E02A6AD0",
    # lines, shadows, overlays
    "#1F3C3C43": "#1FFFFFFF",
    "#0F000000": "#33000000",
    "#14000000": "#40000000",
    "#0A000000": "#14FFFFFF",
    "#33000000": "#33FFFFFF",
    "#14767680": "#3D767680",
    "#59FFFFFF": "#59000000",
    "#E61C1C1E": "#F23A3A3C",
    # greys
    "#FFC7C7CC": "#FF48484A",
    "#FFD1D1D6": "#FF3A3A3C",
    "#FFE3E3E8": "#FF39393D",
    "#FFE5E5EA": "#FF2C2C2E",
    "#FFAEAEB2": "#FF636366",
    # system colours, dark-mode tints
    "#FF34C759": "#FF30D158",
    "#FFFF3B30": "#FFFF453A",
    "#FFFF9500": "#FFFF9F0A",
    "#FFFFCC00": "#FFFFD60A",
    "#FF34AADC": "#FF64D2FF",
}

# Keys whose dark value does not follow from the table above.
DARK_OVERRIDES = {
    "windowBackgroundWhite": "#FF141827",   # main screen: navy tinted like the glass
    "glass_targetMainTabs": "#FF232838",    # smoked navy glass for the tab bar
    "glass_tabSelectedText": "#FF64B5FF",   # a lighter blue reads better on dark glass
    "windowBackgroundGray": "#FF0B0D17",
    "graySection": "#FF0B0D17",
    "chats_pinnedOverlay": "#129C8CFF",
    "chat_serviceBackgroundSelected": "#80000000",
    "chat_outSentCheckRead": "#FF9FCBFF",
    "chat_outSentCheckReadSelected": "#FF9FCBFF",
    "chat_outFileBackground": "#33FFFFFF",
    "chat_outAudioSeekbar": "#40FFFFFF",
    "chat_outVoiceSeekbar": "#40FFFFFF",
    "chat_outAudioProgress": "#FF1E58C8",
    "chat_unreadMessagesStartText": "#FF64D2FF",
    "chat_textSelectBackground": "#590A84FF",
    "listSelectorSDK21": "#1FFFFFFF",
}

# ---- AMOLED variant --------------------------------------------------------
# Built from the dark theme: every solid surface becomes true black, so
# unlit pixels stay off; the glass keeps a faint tint over a black wallpaper
# with small, dim glows.
AMOLED_REMAP = {
    "#FF0B0D12": "#FF000000",
    "#FF15171D": "#FF000000",
    "#FF0E1118": "#FF000000",
    "#FF1A1C22": "#FF000000",
    "#FF1A2233": "#FF0A1020",
    "#B8141620": "#B3000000",
    "#E60F1116": "#E6000000",
    "#F71C1E26": "#F70E0E12",
    "#E62A2C34": "#E61C1C22",
    "#A62A2D38": "#99222430",
    "#D9343848": "#D92C3040",
    "#FF2C2C2E": "#FF1C1C1E",
    "#FF39393D": "#FF2C2C2E",
    "#FF3A3A3C": "#FF2C2C2E",
    "#59000000": "#73000000",
}

AMOLED_OVERRIDES = {
    "windowBackgroundWhite": "#FF000000",
    "windowBackgroundGray": "#FF000000",
    "graySection": "#FF000000",
    "chats_pinnedOverlay": "#1A9C8CFF",
    "glass_targetMainTabs": "#FF141418",    # near-black smoked glass for the tab bar
    "divider": "#26FFFFFF",
    "chats_menuBackground": "#FF000000",
    # dark pills vanish on black: use a faint light glass instead
    "chat_serviceBackground": "#2EFFFFFF",
    "chat_serviceBackgroundSelected": "#4DFFFFFF",
}

LIGHT_WALLPAPER = dict(
    base=(238, 243, 251), sheen=18,
    glass=dict(tint=(255, 255, 255), tint_alpha=0.0, rim=0.6, shadow=0.12,
               saturate=2.6, glow=0.02), blobs=[
        ((0.15, 0.12), 0.55, (170, 205, 255)),   # sky blue
        ((0.90, 0.30), 0.50, (214, 190, 255)),   # lavender
        ((0.10, 0.62), 0.50, (176, 236, 228)),   # mint
        ((0.85, 0.85), 0.60, (255, 210, 228)),   # blush
        ((0.50, 0.45), 0.35, (255, 238, 214)),   # peach glow
    ])

DARK_WALLPAPER = dict(
    base=(9, 11, 20), sheen=10,
    glass=dict(tint=(150, 170, 230), tint_alpha=0.10, rim=0.55, shadow=0.35,
               saturate=1.3), blobs=[
        ((0.15, 0.12), 0.55, (24, 62, 150)),     # deep blue
        ((0.90, 0.30), 0.50, (82, 38, 140)),     # violet
        ((0.10, 0.62), 0.50, (12, 92, 96)),      # teal
        ((0.85, 0.85), 0.60, (120, 30, 84)),     # magenta
        ((0.50, 0.45), 0.35, (36, 44, 92)),      # indigo glow
    ])


AMOLED_WALLPAPER = dict(
    base=(0, 0, 0), sheen=0, grain=0, falloff=3.0, black_floor=3,
    glass=dict(tint=(0, 0, 0), tint_alpha=0.0, rim=0.45, shadow=0.0), blobs=[
        ((0.10, 0.08), 0.40, (16, 40, 110)),     # blue
        ((0.95, 0.35), 0.35, (52, 20, 96)),      # violet
        ((0.05, 0.70), 0.35, (6, 56, 60)),       # teal
        ((0.90, 0.92), 0.40, (80, 16, 56)),      # magenta
    ])


def amoled_colours():
    a = {k: AMOLED_REMAP.get(v, v) for k, v in dark_colours().items()}
    a.update(AMOLED_OVERRIDES)
    return a


def dark_colours():
    d = {k: DARK_REMAP.get(v, v) for k, v in C.items()}
    d.update(DARK_OVERRIDES)
    return d


# ---- liquid glass shapes ---------------------------------------------------
# Glass drops lying on the wallpaper: smooth-merged circles and a capsule,
# given as (x, y, radius) in fractions of the width (x, r) and height (y).
GLASS_SHAPES = [
    [(0.80, 0.12, 0.25), (0.56, 0.19, 0.13), (0.95, 0.25, 0.11)],   # top-right cluster
    [("capsule", 0.02, 0.50, 0.42, 0.41, 0.10)],                     # pill, mid-left
    [(0.74, 0.75, 0.23), (0.50, 0.86, 0.11)],                        # bottom-right drop
    [(0.20, 0.66, 0.055)],                                           # small droplet
    [(0.18, 0.08, 0.045)],                                           # tiny droplet
]


def _smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)


def _glass_sdf(xx, yy, w, h, dy=0.0):
    """Signed distance (px) to the glass shapes; negative inside."""
    total = None
    for group in GLASS_SHAPES:
        g = None
        for s in group:
            if s[0] == "capsule":
                _, x1, y1, x2, y2, r = s
                ax, ay, bx, by = x1 * w, y1 * h + dy, x2 * w, y2 * h + dy
                px, py = xx - ax, yy - ay
                vx, vy = bx - ax, by - ay
                t = np.clip((px * vx + py * vy) / (vx * vx + vy * vy), 0, 1)
                d = np.hypot(px - vx * t, py - vy * t) - r * w
            else:
                cx, cy, r = s
                d = np.hypot(xx - cx * w, yy - (cy * h + dy)) - r * w
            g = d if g is None else _smin(g, d, 0.06 * w)
        total = g if total is None else np.minimum(total, g)
    return total


def _sample(img, x, y):
    """Bilinear lookup of img at float coordinates (clamped to the edges)."""
    h, w = img.shape[:2]
    x = np.clip(x, 0, w - 1.001)
    y = np.clip(y, 0, h - 1.001)
    x0, y0 = x.astype(np.int32), y.astype(np.int32)
    fx, fy = (x - x0)[..., None], (y - y0)[..., None]
    a, b = img[y0, x0], img[y0, x0 + 1]
    c, d = img[y0 + 1, x0], img[y0 + 1, x0 + 1]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


def add_glass(bg, tint, tint_alpha, rim, shadow, saturate=1.0, glow=0.10):
    """Lays refractive glass drops with bright rims over the background."""
    h, w = bg.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = _glass_sdf(xx, yy, w, h)
    gy, gx = np.gradient(d)
    n = np.hypot(gx, gy) + 1e-6
    nx, ny = gx / n, gy / n                       # outward normal
    edge = 0.085 * w                              # width of the curved rim
    bevel = 1 - np.clip(-d / edge, 0, 1)          # 1 at the rim, 0 in the flat middle
    # refraction: the curved rim bends the backdrop inwards, the middle magnifies a little
    bend = (bevel ** 2.2) * 0.075 * w
    cx, cy = w / 2, h / 2
    # each colour bends a little differently, giving a faint rainbow at the rim
    inside = np.empty_like(bg)
    for ch, k in enumerate((0.88, 1.0, 1.14)):
        rx = xx + nx * bend * k - (xx - cx) * 0.04
        ry = yy + ny * bend * k - (yy - cy) * 0.04
        inside[..., ch] = _sample(bg[..., ch:ch + 1], rx, ry)[..., 0]
    # glass deepens the colours it bends, most strongly toward the rim
    grey = inside.mean(axis=2, keepdims=True)
    boost = 1 + (saturate - 1) * (0.4 + 0.6 * bevel)[..., None]
    inside = grey + (inside - grey) * boost
    inside = inside * (1 - tint_alpha) + np.array(tint, np.float32) * tint_alpha
    # light from the top-left: bright rim facing it, softer one opposite
    lx, ly = -0.6, -0.8
    facing = nx * lx + ny * ly
    thin = np.exp(np.minimum(d, 0) / (0.006 * w)) * (d < 0.5)
    wide = np.exp(np.minimum(d, 0) / (0.03 * w)) * (d < 0.5)
    spec = thin * (0.25 + 0.75 * np.clip(facing, 0, 1)) + wide * 0.35 * np.clip(facing, 0, 1) ** 3
    spec += thin * 0.45 * np.clip(-facing, 0, 1) + wide * 0.12 * np.clip(-facing, 0, 1) ** 2
    inside += (spec * rim)[..., None] * 255
    inside += (bevel ** 3 * rim * glow)[..., None] * 255          # soft fresnel glow
    # soft shadow under each drop
    ds = _glass_sdf(xx, yy, w, h, dy=0.012 * h)
    sh = np.exp(-np.maximum(ds, 0) / (0.03 * w)) * shadow
    out = bg * (1 - sh[..., None])
    cover = np.clip(0.5 - d, 0, 1)[..., None]     # anti-aliased edge
    return out * (1 - cover) + inside * cover


def make_wallpaper(base, blobs, sheen, glass, grain=2, falloff=1.6, black_floor=0,
                   w=1080, h=2340, seed=26):
    """Blurred colour blobs (the liquid backdrop) under refractive glass drops."""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    img = np.ones((h, w, 3), np.float32) * np.array(base, np.float32)
    for (cx, cy), r, col in blobs:
        cx, cy = cx * w, cy * h
        rad = r * w
        d2 = ((xx - cx) ** 2 + (yy - cy) ** 2) / (rad * rad)
        a = np.exp(-d2 * falloff)[..., None] * 0.85
        img = img * (1 - a) + np.array(col, np.float32) * a
    # glossy diagonal sheen
    band = np.clip(1 - np.abs((xx / w - yy / h * 0.45) - 0.35) * 3.0, 0, 1)
    img += (band ** 3)[..., None] * sheen
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
    bg = np.array(im.filter(ImageFilter.GaussianBlur(40)), np.float32)
    px = np.clip(add_glass(bg, **glass), 0, 255).astype(np.uint8)
    if black_floor:
        # snap near-black to true black so those pixels switch off on OLED
        px[px.max(axis=2) < black_floor] = 0
    if grain:
        # subtle film grain stops banding on AMOLED/LCD panels
        g = np.random.default_rng(seed).integers(-grain, grain + 1, (h, w, 1), dtype=np.int16)
        px = np.clip(px.astype(np.int16) + g, 0, 255).astype(np.uint8)
    im = Image.fromarray(px)
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=90, optimize=True)
    return im, buf.getvalue()


def write_theme(name, colours, wallpaper, preview):
    out = os.path.join(HERE, name)
    im, jpg = make_wallpaper(**wallpaper)
    im.resize((360, 780)).save(os.path.join(HERE, preview), quality=85)
    with open(out, "wb") as f:
        f.write(("\n".join(f"{k}={v}" for k, v in colours.items()) + "\n").encode())
        f.write(b"WPS\n")
        f.write(jpg)
        f.write(b"\nWPE\n")
    print(f"wrote {out}: {len(colours)} colour keys, wallpaper {len(jpg)//1024} KiB")


def main():
    write_theme("LiquidGlassLight.attheme", C, LIGHT_WALLPAPER, "wallpaper_preview.jpg")
    write_theme("LiquidGlassDark.attheme", dark_colours(), DARK_WALLPAPER,
                "wallpaper_preview_dark.jpg")
    write_theme("LiquidGlassAMOLED.attheme", amoled_colours(), AMOLED_WALLPAPER,
                "wallpaper_preview_amoled.jpg")


if __name__ == "__main__":
    main()
