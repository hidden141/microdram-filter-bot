# FEATURE: /start, forced subscribe, referral link, deep link to a series, home
from pyrogram import Client, filters
from database import users, utcnow
from helpers import not_joined, fsub_markup, send_menu
from services.referral import try_reward
from services.logger import log
from services.views import series_view


async def _open(c, target, uid, payload, edit=False):
    await try_reward(c, uid)
    if payload.startswith("s_"):
        text, kb = await series_view(uid, payload[2:])
        return await (target.edit_message_text(text, reply_markup=kb) if edit
                      else target.reply_text(text, reply_markup=kb))
    await send_menu(target, edit=edit)


@Client.on_message(filters.command("start") & filters.private)
async def start(c, m):
    uid = m.from_user.id
    payload = m.command[1] if len(m.command) > 1 else ""
    r = await users.update_one({"_id": uid}, {"$setOnInsert": {"joined": utcnow()}}, upsert=True)
    if r.upserted_id:
        await log(c, f"🆕 New user: {m.from_user.mention} (<code>{uid}</code>)")
        if payload.startswith("ref_"):
            try:
                ref = int(payload[4:])
                if ref != uid and await users.find_one({"_id": ref}):
                    await users.update_one({"_id": uid}, {"$set": {"ref_by": ref}})
            except ValueError:
                pass
    await users.update_one({"_id": uid}, {"$set": {"pending": payload}})
    missing = await not_joined(c, uid)
    if missing:
        return await m.reply_text(
            "⚠️ <b>Pehle neeche diye channels join karo, phir bot use kar sakte ho.</b>",
            reply_markup=await fsub_markup(c, missing))
    await _open(c, m, uid, payload)


@Client.on_callback_query(filters.regex("^check_sub$"))
async def check_sub(c, q):
    uid = q.from_user.id
    if await not_joined(c, uid):
        return await q.answer("❌ Abhi sab channels join nahi kiye!", show_alert=True)
    u = await users.find_one({"_id": uid}) or {}
    await _open(c, q, uid, u.get("pending", ""), edit=True)


@Client.on_callback_query(filters.regex("^home$"))
async def home(c, q):
    await send_menu(q, edit=True)
