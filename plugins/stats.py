# FEATURE: /stats
from pyrogram import Client, filters
from config import ADMINS
from services.views import stats_text


@Client.on_message(filters.command("stats") & filters.user(ADMINS))
async def stats(c, m):
    await m.reply_text(await stats_text())
