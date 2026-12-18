from config import REFERRAL_DAYS
from database import users, add_premium


async def try_reward(client, uid):
    """Give referrer free premium once the referred user has joined all channels."""
    u = await users.find_one({"_id": uid})
    if not u or not u.get("ref_by") or u.get("ref_paid"):
        return
    res = await users.update_one({"_id": uid, "ref_paid": {"$ne": True}}, {"$set": {"ref_paid": True}})
    if not res.modified_count:
        return
    ref = u["ref_by"]
    await add_premium(ref, REFERRAL_DAYS)
    await users.update_one({"_id": ref}, {"$inc": {"ref_count": 1}})
    try:
        await client.send_message(ref, f"🎉 Tumhare referral se naya user juda! "
                                       f"+{REFERRAL_DAYS} din Premium mil gaya.")
    except Exception:
        pass
