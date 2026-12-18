# FEATURE: Request a drama (+ admin "Added" button notifies user)
from bson import ObjectId
from pyrogram import Client, filters
from pyrogram.types import InlineKeyboardMarkup as IKM, InlineKeyboardButton as IKB
from config import ADMINS, LOG_CHANNEL
from database import requests_col, utcnow
from helpers import back_btn


async def file_request(c, user, name):
    name = name.strip()[:80]
    if await requests_col.count_documents({"uid": user.id, "status": "pending"}) >= 5:
        return "⚠️ Tumhari 5 requests pending hain. Thoda wait karo."
    if await requests_col.find_one({"uid": user.id, "name": name, "status": "pending"}):
        return "ℹ️ Ye request pehle se pending hai."
    r = await requests_col.insert_one({"uid": user.id, "name": name, "status": "pending", "at": utcnow()})
    kb = IKM([[IKB("✅ Added", callback_data=f"rqdone_{r.inserted_id}")]])
    text = f"📝 <b>New Request</b>\n\n<b>{name}</b>\nFrom: {user.mention} (<code>{user.id}</code>)"
    targets = [LOG_CHANNEL] if LOG_CHANNEL else ADMINS
    for t in targets:
        try:
            await c.send_message(t, text, reply_markup=kb)
        except Exception:
            pass
    return "✅ Request admin ko bhej di! Add hote hi tumhe message aayega."


@Client.on_message(filters.command("request") & filters.private)
async def request_cmd(c, m):
    if len(m.command) < 2:
        return await m.reply_text("Usage: <code>/request Drama Name</code>")
    await m.reply_text(await file_request(c, m.from_user, m.text.split(None, 1)[1]))


@Client.on_callback_query(filters.regex(r"^rq_(.+)$"))
async def request_cb(c, q):
    msg = await file_request(c, q.from_user, q.matches[0].group(1))
    await q.answer(msg, show_alert=True)


@Client.on_callback_query(filters.regex("^request$"))
async def request_btn(c, q):
    await q.edit_message_text("📝 <b>Drama Request</b>\n\nIs format mein bhejo:\n"
                              "<code>/request Drama Name</code>", reply_markup=back_btn())


@Client.on_callback_query(filters.regex(r"^rqdone_([0-9a-f]{24})$") & filters.user(ADMINS))
async def request_done(c, q):
    doc = await requests_col.find_one_and_update(
        {"_id": ObjectId(q.matches[0].group(1)), "status": "pending"}, {"$set": {"status": "done"}})
    if not doc:
        return await q.answer("Pehle se done hai.", show_alert=True)
    try:
        await c.send_message(doc["uid"], f"🎉 Tumhari request <b>{doc['name']}</b> add ho gayi! Search karke dekho.")
    except Exception:
        pass
    await q.edit_message_text(q.message.text.html + "\n\n✅ <b>Added</b>")
