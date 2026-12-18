# FEATURE: admin premium management
from pyrogram import Client, filters
from config import ADMINS
from database import users, add_premium


@Client.on_message(filters.command("addpremium") & filters.user(ADMINS))
async def addpremium(c, m):
    try:
        uid, days = int(m.command[1]), int(m.command[2])
    except Exception:
        return await m.reply_text("Usage: /addpremium user_id days")
    until = await add_premium(uid, days)
    await m.reply_text(f"✅ {uid} premium till {until:%d %b %Y}")
    try:
        await c.send_message(uid, f"🎉 Premium activated for {days} days!")
    except Exception:
        pass


@Client.on_message(filters.command("removepremium") & filters.user(ADMINS))
async def removepremium(c, m):
    try:
        uid = int(m.command[1])
    except Exception:
        return await m.reply_text("Usage: /removepremium user_id")
    await users.update_one({"_id": uid}, {"$unset": {"premium_until": ""}})
    await m.reply_text("✅ Removed.")
