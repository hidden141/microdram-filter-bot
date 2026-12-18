# FEATURE: browse by category / language (hashtags in caption: #hindi #ceo ...)
from pyrogram import Client, filters
from pyrogram.types import InlineKeyboardMarkup as IKM, InlineKeyboardButton as IKB
from config import PER_PAGE
from database import series
from utils.parse import short
from services.views import series_rows, with_back


@Client.on_callback_query(filters.regex("^browse$"))
async def browse(c, q):
    tags = sorted(t for t in await series.distinct("tags") if t)[:40]
    if not tags:
        return await q.answer("Abhi koi category nahi hai.", show_alert=True)
    rows, row = [], []
    for t in tags:
        row.append(IKB(f"#{t}", callback_data=f"cat_{short(t, 30)}_0"))
        if len(row) == 2:
            rows.append(row)
            row = []
    if row:
        rows.append(row)
    await q.edit_message_text("🗂 <b>Category chuno:</b>", reply_markup=with_back(rows))


@Client.on_callback_query(filters.regex(r"^cat_(.+)_(\d+)$"))
async def category(c, q):
    tag, page = q.matches[0].group(1), int(q.matches[0].group(2))
    flt = {"tags": tag}
    total = await series.count_documents(flt)
    items = await series.find(flt).sort("last_added", -1).skip(page * PER_PAGE).limit(PER_PAGE).to_list(PER_PAGE)
    rows = series_rows(items)
    nav = []
    if page > 0:
        nav.append(IKB("⬅️ Prev", callback_data=f"cat_{tag}_{page - 1}"))
    if (page + 1) * PER_PAGE < total:
        nav.append(IKB("Next ➡️", callback_data=f"cat_{tag}_{page + 1}"))
    if nav:
        rows.append(nav)
    rows.append([IKB("🗂 Categories", callback_data="browse")])
    await q.edit_message_text(f"🗂 <b>#{tag}</b> ({total})", reply_markup=with_back(rows))
