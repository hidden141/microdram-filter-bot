# Shared message builders (text + keyboard)
from pyrogram.types import InlineKeyboardMarkup as IKM, InlineKeyboardButton as IKB
from database import videos, series, favs, history, users, codes, requests_col, schedules, payments, utcnow
from utils.security import sign

EP_PER_PAGE = 30


def series_rows(items):
    return [[IKB(f"📺 {s['title'][:38]} ({s.get('eps', 0)} eps)", callback_data=f"sr_{s['_id']}")]
            for s in items]


def with_back(rows):
    return IKM(rows + [[IKB("⬅️ Back", callback_data="home")]])


async def series_view(uid, sid, page=0):
    s = await series.find_one({"_id": sid})
    if not s:
        return "❌ Series nahi mili.", with_back([])
    eps = await videos.find({"series_id": sid}).sort([("ep", 1), ("_id", 1)]).to_list(None)
    total = len(eps)
    chunk = eps[page * EP_PER_PAGE:(page + 1) * EP_PER_PAGE]
    rows = []
    h = await history.find_one({"_id": f"{uid}:{sid}"})
    if eps:
        target = eps[0]
        label = "▶️ Start Watching"
        if h and h.get("ep") is not None:
            nxt = next((e for e in eps if e.get("ep") is not None and e["ep"] > h["ep"]), None)
            if nxt:
                target, label = nxt, f"▶️ Continue Ep {nxt['ep']}"
        rows.append([IKB(label, callback_data=f"p_{target['_id']}_{sign(target['_id'], uid)}")])
    row = []
    for i, e in enumerate(chunk, page * EP_PER_PAGE + 1):
        row.append(IKB(str(e["ep"]) if e.get("ep") is not None else f"#{i}",
                       callback_data=f"p_{e['_id']}_{sign(e['_id'], uid)}"))
        if len(row) == 5:
            rows.append(row)
            row = []
    if row:
        rows.append(row)
    nav = []
    if page > 0:
        nav.append(IKB("⬅️ Prev", callback_data=f"ep_{sid}_{page - 1}"))
    if (page + 1) * EP_PER_PAGE < total:
        nav.append(IKB("Next ➡️", callback_data=f"ep_{sid}_{page + 1}"))
    if nav:
        rows.append(nav)
    is_fav = bool(await favs.find_one({"_id": f"{uid}:{sid}"}))
    rows.append([IKB("💔 Remove Favorite" if is_fav else "⭐ Add to Favorites", callback_data=f"fav_{sid}")])
    tags = " ".join(f"#{t}" for t in s.get("tags", [])[:6])
    text = f"📺 <b>{s['title']}</b>\n🎞 {total} episodes\n{tags}\n\nEpisode chuno 👇"
    return text, with_back(rows)


async def stats_text():
    return (f"📊 <b>Stats</b>\n\n👥 Users: {await users.count_documents({})}\n"
            f"💎 Premium: {await users.count_documents({'premium_until': {'$gt': utcnow()}})}\n"
            f"🚫 Banned: {await users.count_documents({'banned': True})}\n"
            f"📺 Series: {await series.count_documents({})}\n"
            f"🎞 Videos: {await videos.count_documents({})}\n"
            f"💰 Paid orders: {await payments.count_documents({'status': 'paid'})}")
