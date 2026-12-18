import asyncio, datetime as dt
from pyrogram.types import InlineKeyboardMarkup as IKM, InlineKeyboardButton as IKB
from database import series, favs, utcnow


async def notify_favorites(client, sid, title, ep):
    cutoff = utcnow() - dt.timedelta(hours=6)       # throttle: max once per 6h per series
    s = await series.find_one_and_update(
        {"_id": sid, "$or": [{"last_notified": {"$lt": cutoff}}, {"last_notified": {"$exists": False}}]},
        {"$set": {"last_notified": utcnow()}})
    if not s:
        return
    label = f"Episode {ep}" if ep is not None else "naya episode"
    async for f in favs.find({"sid": sid}):
        try:
            await client.send_message(
                f["uid"], f"🔔 <b>{title}</b> ka {label} aa gaya!",
                reply_markup=IKM([[IKB("▶️ Dekho", callback_data=f"sr_{sid}")]]))
        except Exception:
            pass
        await asyncio.sleep(0.05)
