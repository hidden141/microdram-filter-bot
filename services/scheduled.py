# Scheduled broadcasts + shared broadcast helper
import asyncio
from pyrogram.errors import FloodWait
from database import users, schedules, utcnow


async def broadcast_copy(client, chat_id, msg_id):
    ok = 0
    async for u in users.find({}, {"_id": 1}):
        try:
            await client.copy_message(u["_id"], chat_id, msg_id)
            ok += 1
        except FloodWait as e:
            await asyncio.sleep(e.value)
        except Exception:
            pass
        await asyncio.sleep(0.05)
    return ok


async def loop(client):
    while True:
        try:
            async for s in schedules.find({"at": {"$lte": utcnow()}, "done": False}):
                await schedules.update_one({"_id": s["_id"]}, {"$set": {"done": True}})
                ok = await broadcast_copy(client, s["chat_id"], s["msg_id"])
                try:
                    await client.send_message(s["admin"], f"✅ Scheduled broadcast bheja: {ok} users")
                except Exception:
                    pass
        except Exception as e:
            print("schedule error:", e)
        await asyncio.sleep(30)
