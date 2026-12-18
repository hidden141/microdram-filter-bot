from pyrogram.types import InlineKeyboardMarkup as IKM, InlineKeyboardButton as IKB
from pyrogram.errors import UserNotParticipant
from config import FORCE_SUB, UPDATE_LINK, BRAND

_INVITES = {}


async def get_link(client, chat_id):
    if chat_id not in _INVITES:
        try:
            _INVITES[chat_id] = await client.export_chat_invite_link(chat_id)
        except Exception:
            chat = await client.get_chat(chat_id)
            _INVITES[chat_id] = chat.invite_link or f"https://t.me/{chat.username}"
    return _INVITES[chat_id]


async def not_joined(client, uid):
    missing = []
    for ch in FORCE_SUB:
        try:
            m = await client.get_chat_member(ch, uid)
            if m.status.name in ("LEFT", "BANNED"):
                missing.append(ch)
        except UserNotParticipant:
            missing.append(ch)
        except Exception as e:
            print(f"[force-sub] check failed for {ch}: {e} (bot us channel mein admin hai?)")
    return missing


async def fsub_markup(client, missing):
    rows = [[IKB(f"📢 Join Channel {i}", url=await get_link(client, ch))]
            for i, ch in enumerate(missing, 1)]
    rows.append([IKB("✅ I Joined", callback_data="check_sub")])
    return IKM(rows)


def main_menu():
    return IKM([
        [IKB("🔍 Search Shows", callback_data="search"), IKB("🔥 Trending", callback_data="trending")],
        [IKB("🆕 Latest", callback_data="latest"), IKB("🗂 Browse", callback_data="browse")],
        [IKB("▶️ Continue", callback_data="continue"), IKB("⭐ Favorites", callback_data="favs")],
        [IKB("📝 Request Drama", callback_data="request"), IKB("🎁 Refer & Earn", callback_data="refer")],
        [IKB("👤 My Plan", callback_data="myplan"), IKB("💎 Buy Subscription", callback_data="buy")],
        [IKB("📋 Plans", callback_data="plans"), IKB("❓ Help", callback_data="help")],
        [IKB("📢  UPDATED CHANNEL  📢", url=UPDATE_LINK)],
        [IKB("ℹ️ About", callback_data="about")],
    ])


def back_btn():
    return IKM([[IKB("⬅️ Back", callback_data="home")]])


async def send_menu(target, edit=False):
    text = (f"👋 <b>Welcome to {BRAND} Microdrama Bot!</b>\n\n"
            "Type any drama name to search, or use the buttons below.")
    if edit:
        await target.edit_message_text(text, reply_markup=main_menu())
    else:
        await target.reply_text(text, reply_markup=main_menu())
