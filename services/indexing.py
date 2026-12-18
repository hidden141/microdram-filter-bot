import asyncio
from config import AUTO_POST
from database import videos, series, utcnow
from utils.parse import parse_caption, make_sid, normalize
from services.logger import log
from services.poster import resolve_poster, post_update
from services.favnotify import notify_favorites


async def _autopost(client, title):
    try:
        poster, overview, src = await resolve_poster(client, title)
        if not poster:
            return await log(client, f"⚠️ Auto-post skipped (poster nahi mila): {title}\n"
                                     f"/notify se manually post karo.")
        await post_update(client, title, overview, poster)
        await log(client, f"📣 Auto-posted: {title} (poster: {src})")
    except Exception as e:
        await log(client, f"❌ Auto-post failed: {title}\n{e}")


async def index_message(client, m, autopost=True):
    """returns: dup | new_series | new_ep | updated | None"""
    media = m.video or m.document
    if not media:
        return None
    uid = media.file_unique_id
    if await videos.find_one({"uid": uid, "_id": {"$ne": m.id}}):
        return "dup"
    title, ep, tags = parse_caption(m.caption, getattr(media, "file_name", "") or "")
    sid, now = make_sid(title), utcnow()
    thumbs = getattr(media, "thumbs", None)
    r = await videos.update_one(
        {"_id": m.id},
        {"$set": {"title": title, "series_id": sid, "ep": ep, "uid": uid,
                  "thumb": thumbs[0].file_id if thumbs else None},
         "$setOnInsert": {"added": now}}, upsert=True)
    new_video = r.upserted_id is not None
    sr = await series.update_one(
        {"_id": sid},
        {"$set": {"title": title, "n": normalize(title), "last_added": now},
         "$addToSet": {"tags": {"$each": tags}},
         "$setOnInsert": {"created": now, "plays": 0}}, upsert=True)
    new_series = sr.upserted_id is not None
    if new_video:
        await series.update_one({"_id": sid}, {"$inc": {"eps": 1}})
        if autopost and AUTO_POST != "off" and (new_series or AUTO_POST == "all"):
            asyncio.create_task(_autopost(client, title))
        if not new_series:
            asyncio.create_task(notify_favorites(client, sid, title, ep))
    return "new_series" if new_series else ("new_ep" if new_video else "updated")
