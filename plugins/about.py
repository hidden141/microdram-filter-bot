# FEATURE: About
from pyrogram import Client, filters
from config import BRAND
from helpers import back_btn


@Client.on_callback_query(filters.regex("^about$"))
async def about(c, q):
    await q.edit_message_text(f"ℹ️ <b>About</b>\n\nLatest microdramas ek hi jagah.\n\n⚡ Powered by {BRAND}",
                              reply_markup=back_btn())
