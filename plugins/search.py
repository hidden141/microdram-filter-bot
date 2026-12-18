# FEATURE: search (normalized + fuzzy spelling) + pagination
import difflib, re, time
from pyrogram import Client, filters
from pyrogram.types import InlineKeyboardMarkup as IKM, InlineKeyboardButton as IKB
from config import PER_PAGE
from database import series
from helpers import not_joined, fsub_markup, back_btn
from utils.parse import normalize, short
from services.views import series_rows

_cache = {"t": 0, "names": {}}


async def run_search(query, page):
    words = [normalize(w) for w in query.split() if normalize(w)]
    flt = {"$and": [{"n": {"$regex": re.escape(w)}} for w in words]} if words else {"_id": None}
    total = await series.count_documents(flt)
    items = await series.find(flt).sort("last_added", -1).skip(page * PER_PAGE).limit(PER_PAGE).to_list(PER_PAGE)
    return total, items


async def suggest(query):
    if time.time() - _cache["t"] > 300:
        _cache["names"] = {s["n"]: s async for s in series.find({}, {"n": 1, "title": 1, "eps": 1})}
        _cache["t"] = time.time()
    close = difflib.get_close_matches(normalize(query), list(_cache["names"]), n=5, cutoff=0.55)
    return [_cache["names"][n] for n in close]


def results_markup(items, total, page, query):
    rows = series_rows(items)
    nav = []
    if page > 0:
        nav.append(IKB("⬅️ Prev", callback_data=f"pg_{page - 1}_{short(query, 40)}"))
    if (page + 1) * PER_PAGE < total:
        nav.append(IKB("Next ➡️", callback_data=f"pg_{page + 1}_{short(query, 40)}"))
    if nav:
        rows.append(nav)
    return IKM(rows)


@Client.on_message(filters.private & filters.text & ~filters.regex(r"^/"))
async def search(c, m):
    missing = await not_joined(c, m.from_user.id)
    if missing:
        return await m.reply_text("⚠️ Pehle channels join karo.", reply_markup=await fsub_markup(c, missing))
    total, items = await run_search(m.text, 0)
    if items:
        return await m.reply_text(f"🔎 <b>{total}</b> series mili: <b>{m.text}</b>",
                                  reply_markup=results_markup(items, total, 0, m.text))
    sugg = await suggest(m.text)
    rows = series_rows(sugg)
    rows.append([IKB("📝 Request this drama", callback_data=f"rq_{short(m.text, 45)}")])
    await m.reply_text("😔 Exact match nahi mila." + (" Kya ye dhoondh rahe the? 👇" if sugg else ""),
                       reply_markup=IKM(rows))


@Client.on_callback_query(filters.regex(r"^pg_(\d+)_(.*)$"))
async def page_cb(c, q):
    page, query = int(q.matches[0].group(1)), q.matches[0].group(2)
    total, items = await run_search(query, page)
    await q.edit_message_reply_markup(results_markup(items, total, page, query))


@Client.on_callback_query(filters.regex("^search$"))
async def search_btn(c, q):
    await q.edit_message_text("🔍 Bas drama ka naam type karke bhej do.\nExample: <code>CEO ki wife</code>",
                              reply_markup=back_btn())
