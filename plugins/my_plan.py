# FEATURE: My Plan
from pyrogram import Client, filters
from config import FREE_DAILY_LIMIT
from database import users, is_premium
from helpers import back_btn
from services.limits import used_today


@Client.on_callback_query(filters.regex("^myplan$"))
async def myplan(c, q):
    uid = q.from_user.id
    if await is_premium(uid):
        u = await users.find_one({"_id": uid})
        text = (f"👤 <b>My Plan</b>\n\n💎 Premium\n"
                f"⏳ Expires: <code>{u['premium_until']:%d %b %Y, %H:%M} UTC</code>\n♾ Unlimited episodes")
    else:
        text = (f"👤 <b>My Plan</b>\n\n🆓 Free\n"
                f"📺 Aaj: {await used_today(uid)}/{FREE_DAILY_LIMIT} episodes\n"
                "• Forward & save disabled\n• Video 30 min mein auto-delete\n\n"
                "Upgrade ke liye <b>Buy Subscription</b> dabao.")
    await q.edit_message_text(text, reply_markup=back_btn())
