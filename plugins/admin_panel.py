# FEATURE: /admin inline panel
import datetime as dt
from pyrogram import Client, filters
from pyrogram.types import InlineKeyboardMarkup as IKM, InlineKeyboardButton as IKB
from config import ADMINS, TZ_OFFSET_MIN
from database import requests_col, codes, schedules, users, utcnow
from services.views import stats_text

PANEL = IKM([
    [IKB("📊 Stats", callback_data="adm_stats"), IKB("📝 Requests", callback_data="adm_req")],
    [IKB("💎 Premium", callback_data="adm_prem"), IKB("🚫 Bans", callback_data="adm_bans")],
    [IKB("🎟 Codes", callback_data="adm_codes"), IKB("📢 Broadcast", callback_data="adm_bc")],
    [IKB("⏰ Schedules", callback_data="adm_sch")],
])
BACK = IKM([[IKB("⬅️ Panel", callback_data="adm_home")]])


@Client.on_message(filters.command("admin") & filters.user(ADMINS))
async def admin(c, m):
    await m.reply_text("🛠 <b>Admin Panel</b>", reply_markup=PANEL)


@Client.on_callback_query(filters.regex(r"^adm_(\w+)$") & filters.user(ADMINS))
async def adm(c, q):
    k = q.matches[0].group(1)
    kb = BACK
    if k == "home":
        return await q.edit_message_text("🛠 <b>Admin Panel</b>", reply_markup=PANEL)
    if k == "stats":
        text = await stats_text()
    elif k == "req":
        items = await requests_col.find({"status": "pending"}).sort("at", 1).limit(10).to_list(10)
        text = "📝 <b>Pending Requests</b>" + ("" if items else "\n\nKoi nahi.")
        rows = [[IKB(f"✅ {r['name'][:30]}", callback_data=f"rqdone_{r['_id']}")] for r in items]
        kb = IKM(rows + [[IKB("⬅️ Panel", callback_data="adm_home")]])
    elif k == "prem":
        n = await users.count_documents({"premium_until": {"$gt": utcnow()}})
        text = f"💎 Active premium: {n}\n\n/addpremium user_id days\n/removepremium user_id"
    elif k == "bans":
        n = await users.count_documents({"banned": True})
        text = f"🚫 Banned: {n}\n\n/ban user_id\n/unban user_id"
    elif k == "codes":
        n = await codes.count_documents({"used_by": None})
        text = f"🎟 Unused codes: {n}\n\n/gencode days [count]"
    elif k == "bc":
        text = "📢 Kisi message par reply karke:\n/broadcast  (abhi)\n/schedule 20:00  (IST)"
    else:
        off = dt.timedelta(minutes=TZ_OFFSET_MIN)
        rows = [f"• {(s['at'] + off):%d %b %H:%M} IST" async for s in schedules.find({"done": False}).sort("at", 1)]
        text = "⏰ <b>Pending schedules</b>\n\n" + ("\n".join(rows) or "Koi nahi.") + "\n\n/schedules"
    await q.edit_message_text(text, reply_markup=kb)
