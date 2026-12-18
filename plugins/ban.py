# FEATURE: ban/unban + spam protection (runs before every other handler)
import time
from pyrogram import Client, filters, StopPropagation
from config import ADMINS
from database import users

BANNED, HITS, MUTED = set(), {}, {}
_loaded = False


async def _load():
    global _loaded
    if not _loaded:
        async for u in users.find({"banned": True}, {"_id": 1}):
            BANNED.add(u["_id"])
        _loaded = True


async def _gate(update, is_cb):
    uid = update.from_user.id if update.from_user else 0
    if not uid or uid in ADMINS:
        return
    await _load()
    if uid in BANNED:
        if is_cb:
            await update.answer("🚫 Tum banned ho.", show_alert=True)
        else:
            await update.reply_text("🚫 Tumhe is bot se ban kar diya gaya hai.")
        raise StopPropagation
    now = time.time()
    if MUTED.get(uid, 0) > now:
        raise StopPropagation
    hits = [t for t in HITS.get(uid, []) if now - t < 10] + [now]
    HITS[uid] = hits
    if len(hits) > 10:                       # >10 actions in 10 sec = spam
        MUTED[uid] = now + 60
        if not is_cb:
            await update.reply_text("⏳ Bahut tez! 1 minute ruko.")
        raise StopPropagation


@Client.on_message(filters.private, group=-1)
async def gate_msg(c, m):
    await _gate(m, False)


@Client.on_callback_query(group=-1)
async def gate_cb(c, q):
    await _gate(q, True)


@Client.on_message(filters.command("ban") & filters.user(ADMINS))
async def ban(c, m):
    try:
        uid = int(m.command[1])
    except Exception:
        return await m.reply_text("Usage: /ban user_id")
    await users.update_one({"_id": uid}, {"$set": {"banned": True}}, upsert=True)
    BANNED.add(uid)
    await m.reply_text(f"🚫 {uid} banned.")


@Client.on_message(filters.command("unban") & filters.user(ADMINS))
async def unban(c, m):
    try:
        uid = int(m.command[1])
    except Exception:
        return await m.reply_text("Usage: /unban user_id")
    await users.update_one({"_id": uid}, {"$unset": {"banned": ""}})
    BANNED.discard(uid)
    await m.reply_text(f"✅ {uid} unbanned.")
