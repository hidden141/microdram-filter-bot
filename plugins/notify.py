# FEATURE: manual /notify  (3-step poster fallback: TMDB -> reply photo -> thumbnail)
# Usage: /notify Drama Name | description     (optionally reply to a poster photo)
from pyrogram import Client, filters
from config import ADMINS
from services.poster import resolve_poster, post_update


@Client.on_message(filters.command("notify") & filters.user(ADMINS))
async def notify(c, m):
    args = m.text.split(None, 1)
    if len(args) < 2:
        return await m.reply_text("Usage: <code>/notify Title | description</code>\n"
                                  "Manual poster ke liye photo par reply karo.")
    title, _, desc = args[1].partition("|")
    title, desc = title.strip(), desc.strip()
    manual = m.reply_to_message.photo.file_id if (m.reply_to_message and m.reply_to_message.photo) else None
    poster, overview, src = await resolve_poster(c, title, manual)
    if not poster:
        return await m.reply_text("❌ Poster nahi mila. Poster photo par reply karke /notify bhejo.")
    await post_update(c, title, desc or overview, poster)
    await m.reply_text(f"✅ Update channel par post ho gaya. (Poster: {src})")
