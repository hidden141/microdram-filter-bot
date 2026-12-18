# Create MongoDB indexes at startup (fast search at thousands of videos/users)
from database import videos, series, favs, history, deletes, schedules, users, requests_col


async def ensure_indexes():
    await videos.create_index("series_id")
    await videos.create_index("uid")
    await series.create_index("n")
    await series.create_index("last_added")
    await series.create_index("plays")
    await series.create_index("tags")
    await favs.create_index("sid")
    await favs.create_index("uid")
    await history.create_index([("uid", 1), ("at", -1)])
    await deletes.create_index("at")
    await schedules.create_index([("done", 1), ("at", 1)])
    await users.create_index("premium_until")
    await requests_col.create_index([("uid", 1), ("status", 1)])
