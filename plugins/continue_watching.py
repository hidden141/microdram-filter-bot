# FEATURE: Continue Watching
from pyrogram import Client, filters
from pyrogram.types import InlineKeyboardButton as IKB
from database import history, series, videos
from utils.security import sign
from services.views import with_back


async def _rows(uid):
    rows = []
    async for h in history.find({"uid": uid}).sort("at", -1).limit(8):
        s = await series.find_one({"_id": h["sid"]})
        if not s:
            continue
        nxt = None
        if h.get("ep") is not None:
            nxt = await videos.find_one({"series_id": h["sid"], "ep": {"$gt": h["ep"]}}, sort=[("ep", 1)])
        if nxt:
            rows.append([IKB(f"▶️ {s['title'][:30]} • Ep {nxt['ep']}",
                             callback_data=f"p_{nxt['_id']}_{sign(nxt['_id'], uid)}")])
        else:
            rows.append([IKB(f"📺 {s['title'][:35]}", callback_data=f"sr_{h['sid']}")])
    return rows


@Client.on_callback_query(filters.regex("^continue$"))
async def cont_cb(c, q):
    rows = await _rows(q.from_user.id)
    if not rows:
        return await q.answer("Abhi tak kuch nahi dekha.", show_alert=True)
    await q.edit_message_text("▶️ <b>Continue Watching</b>", reply_markup=with_back(rows))


@Client.on_message(filters.command("continue") & filters.private)
async def cont_cmd(c, m):
    rows = await _rows(m.from_user.id)
    if not rows:
        return await m.reply_text("Abhi tak kuch nahi dekha.")
    await m.reply_text("▶️ <b>Continue Watching</b>", reply_markup=with_back(rows))
