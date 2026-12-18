# Razorpay Payment Links - auto verify (no webhook needed)
import time, aiohttp
from config import RAZORPAY_KEY_ID, RAZORPAY_KEY_SECRET
from database import payments, add_premium, utcnow

API = "https://api.razorpay.com/v1/payment_links"


def enabled():
    return bool(RAZORPAY_KEY_ID and RAZORPAY_KEY_SECRET)


def _auth():
    return aiohttp.BasicAuth(RAZORPAY_KEY_ID, RAZORPAY_KEY_SECRET)


async def create_link(uid, days, amount):
    payload = {"amount": amount * 100, "currency": "INR",
               "description": f"{days} days premium",
               "reference_id": f"{uid}-{int(time.time())}",
               "notes": {"uid": str(uid), "days": str(days)}}
    async with aiohttp.ClientSession(auth=_auth()) as s:
        async with s.post(API, json=payload) as r:
            d = await r.json()
    if "id" not in d:
        raise RuntimeError(str(d))
    await payments.insert_one({"_id": d["id"], "uid": uid, "days": days,
                               "amount": amount, "status": "created", "at": utcnow()})
    return d["id"], d["short_url"]


async def check_link(link_id, uid):
    """returns (status, premium_until or None)"""
    p = await payments.find_one({"_id": link_id})
    if not p or p["uid"] != uid:
        return "invalid", None
    async with aiohttp.ClientSession(auth=_auth()) as s:
        async with s.get(f"{API}/{link_id}") as r:
            d = await r.json()
    status = d.get("status", "unknown")
    if status == "paid":
        claim = await payments.update_one({"_id": link_id, "status": "created"}, {"$set": {"status": "paid"}})
        if claim.modified_count:
            return "paid", await add_premium(uid, p["days"])
        return "already", None
    return status, None
