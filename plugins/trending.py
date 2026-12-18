# FEATURE: Trending (most played) + Latest (recently added)
from pyrogram import Client, filters
from database import series
from services.views import series_rows, with_back


@Client.on_callback_query(filters.regex("^trending$"))
async def trending(c, q):
    items = await series.find({"plays": {"$gt": 0}}).sort("plays", -1).limit(10).to_list(10)
    if not items:
        return await q.answer("Abhi trending data nahi hai.", show_alert=True)
    await q.edit_message_text("🔥 <b>Trending Top 10</b>", reply_markup=with_back(series_rows(items)))


@Client.on_callback_query(filters.regex("^latest$"))
async def latest(c, q):
    items = await series.find({}).sort("last_added", -1).limit(10).to_list(10)
    if not items:
        return await q.answer("Abhi koi series nahi hai.", show_alert=True)
    await q.edit_message_text("🆕 <b>Latest Added</b>", reply_markup=with_back(series_rows(items)))
