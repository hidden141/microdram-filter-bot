# Premium expiry reminder (2 days before)
import asyncio, datetime as dt
from pyrogram.types import InlineKeyboardMarkup as IKM, InlineKeyboardButton as IKB
from database import users, utcnow


async def loop(client):
    while True:
        try:
            now = utcnow()
            async for u in users.find({"premium_until": {"$gt": now, "$lt": now + dt.timedelta(days=2)}}):
                if u.get("reminded") == u["premium_until"]:
                    continue
                try:
                    await client.send_message(
                        u["_id"], "⏰ Tumhara Premium 2 din se kam mein khatam ho raha hai.\nRenew karo!",
                        reply_markup=IKM([[IKB("💎 Renew Now", callback_data="buy")]]))
                except Exception:
                    pass
                await users.update_one({"_id": u["_id"]}, {"$set": {"reminded": u["premium_until"]}})
                await asyncio.sleep(0.05)
        except Exception as e:
            print("reminder error:", e)
        await asyncio.sleep(3600)
