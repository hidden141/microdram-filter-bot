# FEATURE: Redeem codes  (/gencode days [count] - admin,  /redeem CODE - user)
import secrets
from pyrogram import Client, filters
from config import ADMINS
from database import codes, add_premium, utcnow


@Client.on_message(filters.command("gencode") & filters.user(ADMINS))
async def gencode(c, m):
    try:
        days = int(m.command[1])
        n = min(int(m.command[2]), 50) if len(m.command) > 2 else 1
    except Exception:
        return await m.reply_text("Usage: /gencode days [count]")
    out = []
    for _ in range(n):
        code = secrets.token_hex(4).upper()
        await codes.insert_one({"_id": code, "days": days, "used_by": None, "at": utcnow()})
        out.append(f"<code>{code}</code>")
    await m.reply_text(f"🎟 {days}-day codes:\n\n" + "\n".join(out))


@Client.on_message(filters.command("redeem") & filters.private)
async def redeem(c, m):
    if len(m.command) < 2:
        return await m.reply_text("Usage: /redeem CODE")
    doc = await codes.find_one_and_update(
        {"_id": m.command[1].strip().upper(), "used_by": None},
        {"$set": {"used_by": m.from_user.id, "used_at": utcnow()}})
    if not doc:
        return await m.reply_text("❌ Code invalid ya pehle use ho chuka hai.")
    until = await add_premium(m.from_user.id, doc["days"])
    await m.reply_text(f"🎉 Code lag gaya! Premium active till <code>{until:%d %b %Y}</code>")
