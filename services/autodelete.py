# Persistent auto-delete (survives restarts)
import asyncio, datetime as dt
from config import DELETE_AFTER
from database import deletes, utcnow


async def schedule_delete(chat_id, msg_id, secs=DELETE_AFTER):
    await deletes.insert_one({"chat_id": chat_id, "msg_id": msg_id,
                              "at": utcnow() + dt.timedelta(seconds=secs)})


async def loop(client):
    while True:
        try:
            async for d in deletes.find({"at": {"$lte": utcnow()}}).limit(100):
                try:
                    await client.delete_messages(d["chat_id"], d["msg_id"])
                except Exception:
                    pass
                await deletes.delete_one({"_id": d["_id"]})
        except Exception as e:
            print("autodelete error:", e)
        await asyncio.sleep(30)
