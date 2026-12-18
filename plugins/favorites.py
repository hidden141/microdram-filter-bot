# FEATURE: Favorites / watchlist (+ new-episode notifications)
from pyrogram import Client, filters
from database import favs, series, utcnow
from services.views import series_rows, series_view, with_back


@Client.on_callback_query(filters.regex(r"^fav_(\w+)$"))
async def toggle(c, q):
    uid, sid = q.from_user.id, q.matches[0].group(1)
    key = f"{uid}:{sid}"
    if await favs.find_one({"_id": key}):
        await favs.delete_one({"_id": key})
        await q.answer("💔 Favorites se hata diya")
    else:
        await favs.update_one({"_id": key}, {"$set": {"uid": uid, "sid": sid, "at": utcnow()}}, upsert=True)
        await q.answer("⭐ Favorites mein add! Naya episode aane par notification milegi.", show_alert=True)
    text, kb = await series_view(uid, sid)
    await q.edit_message_text(text, reply_markup=kb)


async def _items(uid):
    ids = [f["sid"] async for f in favs.find({"uid": uid}).sort("at", -1).limit(20)]
    return [s async for s in series.find({"_id": {"$in": ids}})]


@Client.on_callback_query(filters.regex("^favs$"))
async def list_cb(c, q):
    items = await _items(q.from_user.id)
    if not items:
        return await q.answer("Favorites khali hai. Series page par ⭐ dabao.", show_alert=True)
    await q.edit_message_text("⭐ <b>Your Favorites</b>", reply_markup=with_back(series_rows(items)))


@Client.on_message(filters.command("favorites") & filters.private)
async def list_cmd(c, m):
    items = await _items(m.from_user.id)
    if not items:
        return await m.reply_text("Favorites khali hai.")
    await m.reply_text("⭐ <b>Your Favorites</b>", reply_markup=with_back(series_rows(items)))
