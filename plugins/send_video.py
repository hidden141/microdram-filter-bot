# FEATURE: send video - privacy mode, next/prev episode, free daily limit,
#          watermark caption, per-user token, 30 min persistent auto-delete, history
from pyrogram import Client, filters
from pyrogram.types import InlineKeyboardMarkup as IKM, InlineKeyboardButton as IKB
from config import DB_CHANNEL, BRAND, FREE_DAILY_LIMIT
from database import videos, series, history, users, is_premium, utcnow
from helpers import not_joined
from utils.security import sign, verify
from services.limits import check_and_count
from services.autodelete import schedule_delete
from services.logger import log


@Client.on_callback_query(filters.regex(r"^p_(\d+)_([0-9a-f]{8})$"))
async def play(c, q):
    uid = q.from_user.id
    mid, tok = int(q.matches[0].group(1)), q.matches[0].group(2)
    if not verify(mid, uid, tok):                       # per-user token
        return await q.answer("🔒 Ye button tumhare liye nahi hai. Bot mein khud search karo.", show_alert=True)
    if await not_joined(c, uid):
        return await q.answer("Pehle channels join karo!", show_alert=True)
    doc = await videos.find_one({"_id": mid})
    if not doc:
        return await q.answer("❌ Video available nahi hai.", show_alert=True)
    ok, _ = await check_and_count(uid)
    if not ok:
        await q.answer(f"⚠️ Free limit ({FREE_DAILY_LIMIT} episodes/day) khatam!", show_alert=True)
        return await c.send_message(
            uid, f"⚠️ Aaj ke {FREE_DAILY_LIMIT} free episodes khatam.\nUnlimited ke liye Premium lo 👇",
            reply_markup=IKM([[IKB("💎 Buy Subscription", callback_data="buy")]]))

    prem = await is_premium(uid)
    sid, ep = doc["series_id"], doc.get("ep")
    rows = []
    if ep is not None:
        prev = await videos.find_one({"series_id": sid, "ep": {"$lt": ep}}, sort=[("ep", -1)])
        nxt = await videos.find_one({"series_id": sid, "ep": {"$gt": ep}}, sort=[("ep", 1)])
        nav = []
        if prev:
            nav.append(IKB("⏮ Previous", callback_data=f"p_{prev['_id']}_{sign(prev['_id'], uid)}"))
        if nxt:
            nav.append(IKB("Next Episode ▶️", callback_data=f"p_{nxt['_id']}_{sign(nxt['_id'], uid)}"))
        if nav:
            rows.append(nav)
    rows.append([IKB("📃 All Episodes", callback_data=f"sr_{sid}")])

    title = f"{doc['title']} - Ep {ep}" if ep is not None else doc["title"]
    caption = (f"<b>{title}</b>\n\n"
               "🗑 This video is auto-deleted in 30 minutes.\n"
               + ("" if prem else "🔒 Forwarding and saving are disabled on the free plan.\n")
               + f"⚡ Powered by {BRAND}\n👤 ID: {uid}")           # watermark
    try:
        sent = await c.copy_message(uid, DB_CHANNEL, mid, caption=caption,
                                    reply_markup=IKM(rows), protect_content=not prem)
    except Exception:
        # video DB channel se delete ho chuki hai -> index se hatao, free count wapas do
        await videos.delete_one({"_id": mid})
        await series.update_one({"_id": sid}, {"$inc": {"eps": -1}})
        if not prem:
            await users.update_one({"_id": uid}, {"$inc": {"cnt": -1}})
        await log(c, f"⚠️ Video missing in DB channel, removed from index: {title} (msg {mid})")
        return await q.answer("❌ Ye video ab available nahi hai.", show_alert=True)
    await q.answer("✅ Video bhej di!")
    await schedule_delete(uid, sent.id)
    await history.update_one({"_id": f"{uid}:{sid}"},
                             {"$set": {"uid": uid, "sid": sid, "ep": ep, "mid": mid, "at": utcnow()}},
                             upsert=True)
    await series.update_one({"_id": sid}, {"$inc": {"plays": 1}})
    await log(c, f"▶️ {q.from_user.mention} (<code>{uid}</code>) → {title}")
