# FEATURE: auto-index videos posted in DB channel (series/episode/tags from caption)
from pyrogram import Client, filters
from config import DB_CHANNEL
from services.indexing import index_message
from services.logger import log


@Client.on_message(filters.chat(DB_CHANNEL) & (filters.video | filters.document))
async def index_video(c, m):
    res = await index_message(c, m)
    if res == "dup":
        await log(c, f"♻️ Duplicate skipped (DB msg {m.id})")
