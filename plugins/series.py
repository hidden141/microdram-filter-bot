# FEATURE: series page with episode list (paginated)
from pyrogram import Client, filters
from services.views import series_view


@Client.on_callback_query(filters.regex(r"^sr_(\w+)$"))
async def open_series(c, q):
    text, kb = await series_view(q.from_user.id, q.matches[0].group(1))
    await q.edit_message_text(text, reply_markup=kb)


@Client.on_callback_query(filters.regex(r"^ep_(\w+)_(\d+)$"))
async def ep_page(c, q):
    text, kb = await series_view(q.from_user.id, q.matches[0].group(1), int(q.matches[0].group(2)))
    await q.edit_message_text(text, reply_markup=kb)
