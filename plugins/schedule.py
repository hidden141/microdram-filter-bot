# FEATURE: scheduled broadcast  (/schedule HH:MM  - reply to a message, time in IST)
import datetime as dt
from bson import ObjectId
from pyrogram import Client, filters
from config import ADMINS, TZ_OFFSET_MIN
from database import schedules, utcnow


@Client.on_message(filters.command("schedule") & filters.user(ADMINS) & filters.reply)
async def schedule(c, m):
    try:
        hh, mm = map(int, m.command[1].split(":"))
    except Exception:
        return await m.reply_text("Usage: reply karke <code>/schedule 20:00</code> (IST)")
    off = dt.timedelta(minutes=TZ_OFFSET_MIN)
    local = utcnow() + off
    target = local.replace(hour=hh, minute=mm, second=0, microsecond=0)
    if target <= local:
        target += dt.timedelta(days=1)
    r = await schedules.insert_one({"at": target - off, "chat_id": m.chat.id,
                                    "msg_id": m.reply_to_message.id, "admin": m.from_user.id, "done": False})
    await m.reply_text(f"⏰ Scheduled: {target:%d %b %H:%M} IST\nID: <code>{r.inserted_id}</code>")


@Client.on_message(filters.command("schedules") & filters.user(ADMINS))
async def list_schedules(c, m):
    off = dt.timedelta(minutes=TZ_OFFSET_MIN)
    rows = [f"• {(s['at'] + off):%d %b %H:%M} IST — <code>{s['_id']}</code>"
            async for s in schedules.find({"done": False}).sort("at", 1)]
    await m.reply_text("⏰ <b>Pending</b>\n\n" + ("\n".join(rows) or "Koi nahi.") +
                       "\n\nCancel: /cancelschedule ID")


@Client.on_message(filters.command("cancelschedule") & filters.user(ADMINS))
async def cancel(c, m):
    try:
        r = await schedules.delete_one({"_id": ObjectId(m.command[1]), "done": False})
    except Exception:
        return await m.reply_text("Usage: /cancelschedule ID")
    await m.reply_text("✅ Cancelled." if r.deleted_count else "❌ Nahi mila.")
