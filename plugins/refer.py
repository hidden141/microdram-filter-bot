# FEATURE: Refer & Earn
from pyrogram import Client, filters
from config import REFERRAL_DAYS
from database import users
from helpers import back_btn


async def _text(c, uid):
    me = await c.get_me()
    u = await users.find_one({"_id": uid}) or {}
    return (f"🎁 <b>Refer & Earn</b>\n\nHar naye dost par <b>{REFERRAL_DAYS} din Premium</b> free!\n"
            f"(Reward tab milta hai jab dost channels join kar leta hai)\n\n"
            f"🔗 Tumhara link:\n<code>https://t.me/{me.username}?start=ref_{uid}</code>\n\n"
            f"👥 Successful referrals: {u.get('ref_count', 0)}")


@Client.on_callback_query(filters.regex("^refer$"))
async def refer_cb(c, q):
    await q.edit_message_text(await _text(c, q.from_user.id), reply_markup=back_btn())


@Client.on_message(filters.command("refer") & filters.private)
async def refer_cmd(c, m):
    await m.reply_text(await _text(c, m.from_user.id))
