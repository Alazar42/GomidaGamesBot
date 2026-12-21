# buttons.py
from urllib.parse import parse_qsl, urlencode, urljoin, urlsplit, urlunsplit

import httpx
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, KeyboardButton, ReplyKeyboardMarkup, WebAppInfo


HUB_URL = "https://gomida-hub-nine.vercel.app"


async def main_mini_app_username(bot):
    profile = await bot.get_me()
    if not profile.has_main_web_app:
        return None

    # During a rollout the new links are usable only after the Hub serves the game redirect.
    try:
        async with httpx.AsyncClient(timeout=4.0) as client:
            response = await client.get(HUB_URL + "/?tgWebAppStartParam=play_matchafrica")
    except httpx.RequestError:
        return None

    destination = urljoin(HUB_URL, response.headers.get("location", ""))
    if response.status_code == 307 and destination == HUB_URL + "/play/gomida-house/matchafrica?play=1":
        return profile.username
    return None


def game_play_markup(game, main_app_username, *, invite_ref=None, telegram_user_id=None):
    button_text = game.get("button_text") or f"Play {game['name']}"
    if main_app_username:
        start_param = game["start_param"]
        if invite_ref:
            start_param = f"{start_param}__{invite_ref}"
        link = f"https://t.me/{main_app_username}?{urlencode({'startapp': start_param})}"
        button = InlineKeyboardButton(button_text, url=link)
    else:
        parts = urlsplit(game["url"])
        params = parse_qsl(parts.query, keep_blank_values=True)
        if invite_ref:
            params.append(("startapp", invite_ref))
        if telegram_user_id and game.get("short_name") == "matchafrica":
            params.append(("tg_user_id", telegram_user_id))
        link = urlunsplit(parts._replace(query=urlencode(params)))
        button = InlineKeyboardButton(button_text, web_app=WebAppInfo(url=link))
    return InlineKeyboardMarkup([[button]])

hub_button = KeyboardButton("Hub", web_app=WebAppInfo(url=HUB_URL + "/"))

# Regular menu (without contact request) - for users who haven't shared contact
regular_menu_keyboard = [
    [
        KeyboardButton("👤 Account"), KeyboardButton("🎮 Play")
    ],
    [
        KeyboardButton("✉️ Invite"), KeyboardButton("🏆 Leaderboard")
    ],
    [
        KeyboardButton("📜Terms & Conditions"), KeyboardButton("⚙️ Settings")
    ],
    [hub_button]
]

# Initial menu with contact request button and skip option
initial_menu_keyboard = [
    [
        KeyboardButton("📞 Share Contact", request_contact=True)
    ],
    [hub_button]
]

# Menu after contact is shared (all features unlocked)
unlocked_menu_keyboard = [
    [
        KeyboardButton("👤 Account"), KeyboardButton("🎮 Play")
    ],
    [
        KeyboardButton("✉️ Invite"), KeyboardButton("🏆 Leaderboard")
    ],
    [
        KeyboardButton("📜Terms & Conditions"), KeyboardButton("⚙️ Settings")
    ],
    [hub_button]
]

regular_menu_markup = ReplyKeyboardMarkup(regular_menu_keyboard)
initial_menu_markup = ReplyKeyboardMarkup(initial_menu_keyboard)
unlocked_menu_markup = ReplyKeyboardMarkup(unlocked_menu_keyboard)
