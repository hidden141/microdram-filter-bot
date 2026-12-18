# Free daily episode limit
import datetime as dt
from config import FREE_DAILY_LIMIT, TZ_OFFSET_MIN
from database import users, is_premium, utcnow


def today():
    return (utcnow() + dt.timedelta(minutes=TZ_OFFSET_MIN)).strftime("%Y-%m-%d")


async def used_today(uid):
    u = await users.find_one({"_id": uid}) or {}
    return u.get("cnt", 0) if u.get("day") == today() else 0


async def check_and_count(uid):
    if await is_premium(uid):
        return True, 0
    cnt = await used_today(uid)
    if cnt >= FREE_DAILY_LIMIT:
        return False, cnt
    await users.update_one({"_id": uid}, {"$set": {"day": today(), "cnt": cnt + 1}}, upsert=True)
    return True, cnt + 1
