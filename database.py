import datetime as dt
from motor.motor_asyncio import AsyncIOMotorClient
from config import MONGO_URI

db = AsyncIOMotorClient(MONGO_URI)["microdrama"]
videos = db["videos"]
series = db["series"]
users = db["users"]
favs = db["favs"]
history = db["history"]
requests_col = db["requests"]
codes = db["codes"]
deletes = db["deletes"]
schedules = db["schedules"]
payments = db["payments"]


def utcnow():
    return dt.datetime.utcnow()


async def is_premium(uid: int) -> bool:
    u = await users.find_one({"_id": uid})
    return bool(u and u.get("premium_until") and u["premium_until"] > utcnow())


async def add_premium(uid: int, days: int):
    u = await users.find_one({"_id": uid})
    now = utcnow()
    base = max(now, u["premium_until"]) if u and u.get("premium_until") else now
    until = base + dt.timedelta(days=days)
    await users.update_one({"_id": uid}, {"$set": {"premium_until": until}}, upsert=True)
    return until
