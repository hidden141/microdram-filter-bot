# FEATURE: /broadcast (reply to a message)
from pyrogram import Client, filters
from config import ADMINS
from services.scheduled import broadcast_copy


@Client.on_message(filters.command("broadcast") & filters.user(ADMINS) & filters.reply)
async def broadcast(c, m):
    status = await m.reply_text("📢 Broadcasting...")
    ok = await broadcast_copy(c, m.chat.id, m.reply_to_message.id)
    await status.edit_text(f"✅ Sent to {ok} users")
