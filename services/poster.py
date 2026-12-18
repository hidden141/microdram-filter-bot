# 3-step poster fallback: TMDB -> manual poster -> video thumbnail
import aiohttp
from pyrogram.types import InlineKeyboardMarkup as IKM, InlineKeyboardButton as IKB
from config import TMDB_API_KEY, UPDATE_CHANNEL, BRAND
from database import videos
from utils.parse import make_sid


async def tmdb_lookup(title):
    if not TMDB_API_KEY:
        return None
    try:
        async with aiohttp.ClientSession() as s:
            async with s.get("https://api.themoviedb.org/3/search/multi",
                             params={"api_key": TMDB_API_KEY, "query": title},
                             timeout=aiohttp.ClientTimeout(total=10)) as r:
                data = await r.json()
        for it in data.get("results", []):
            if it.get("poster_path"):
                return "https://image.tmdb.org/t/p/w500" + it["poster_path"], it.get("overview", "")
    except Exception:
        pass
    return None


async def resolve_poster(client, title, manual=None):
    """returns (poster, overview, source) - poster None if nothing found"""
    poster, overview, src = None, "", ""
    found = await tmdb_lookup(title)
    if found:
        poster, overview = found
        src = "TMDB"
    if manual:
        poster, src = manual, "manual"
    if not poster:
        doc = await videos.find_one({"series_id": make_sid(title), "thumb": {"$ne": None}})
        if doc:
            poster = await client.download_media(doc["thumb"], in_memory=True)
            src = "video thumbnail"
    return poster, overview[:300], src


async def post_update(client, title, desc, poster):
    me = await client.get_me()
    caption = (f"🎬 <b>New Microdrama Added!</b>\n\n<b>{title}</b>\n"
               f"{desc}\n\n⚡ Powered by {BRAND}")
    kb = IKM([[IKB("▶️ Watch Now", url=f"https://t.me/{me.username}?start=s_{make_sid(title)}")]])
    await client.send_photo(UPDATE_CHANNEL, poster, caption=caption, reply_markup=kb)
