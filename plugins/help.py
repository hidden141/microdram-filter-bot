# FEATURE: Help
from pyrogram import Client, filters
from config import ADMIN_USERNAME
from helpers import back_btn


@Client.on_callback_query(filters.regex("^help$"))
async def help_(c, q):
    await q.edit_message_text(
        "❓ <b>Help</b>\n\n1. Drama ka naam type karo\n2. Series kholo, episode chuno\n"
        "3. Video 30 min mein auto-delete hoti hai\n4. Forward/save + unlimited ke liye Premium lo\n\n"
        "<b>Commands</b>\n/request - drama request\n/favorites - saved series\n"
        "/continue - jahan chhoda tha\n/refer - free premium\n/redeem CODE - code lagao\n\n"
        f"Problem? @{ADMIN_USERNAME}", reply_markup=back_btn())
