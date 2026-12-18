# FEATURE: Plans
from pyrogram import Client, filters
from config import plans_text
from helpers import back_btn


@Client.on_callback_query(filters.regex("^plans$"))
async def plans(c, q):
    await q.edit_message_text(plans_text(), reply_markup=back_btn())
