# FEATURE: /bulkindex start_id end_id  (old videos from DB channel)
from pyrogram import Client, filters
from config import ADMINS, DB_CHANNEL
from services.indexing import index_message


@Client.on_message(filters.command("bulkindex") & filters.user(ADMINS))
async def bulk(c, m):
    try:
        start, end = int(m.command[1]), int(m.command[2])
    except Exception:
        return await m.reply_text("Usage: /bulkindex start_msg_id end_msg_id")
    status = await m.reply_text("⏳ Indexing...")
    stats = {"new_series": 0, "new_ep": 0, "updated": 0, "dup": 0}
    ids = list(range(start, end + 1))
    for i in range(0, len(ids), 100):
        msgs = await c.get_messages(DB_CHANNEL, ids[i:i + 100])
        for msg in msgs:
            if msg and not msg.empty and (msg.video or msg.document):
                res = await index_message(c, msg, autopost=False)
                if res in stats:
                    stats[res] += 1
    await status.edit_text("✅ Bulk index done\n\n" + "\n".join(f"{k}: {v}" for k, v in stats.items()))
