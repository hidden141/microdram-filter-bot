import os, hashlib

API_ID = int(os.environ["API_ID"])
API_HASH = os.environ["API_HASH"]
BOT_TOKEN = os.environ["BOT_TOKEN"]
MONGO_URI = os.environ["MONGO_URI"]

ADMINS = [int(x) for x in os.environ.get("ADMINS", "").split()]
FORCE_SUB = [int(x) for x in os.environ.get("FORCE_SUB", "").split()]
DB_CHANNEL = int(os.environ["DB_CHANNEL"])
UPDATE_CHANNEL = int(os.environ["UPDATE_CHANNEL"])
UPDATE_LINK = os.environ.get("UPDATE_LINK", "https://t.me/yourchannel")
LOG_CHANNEL = int(os.environ.get("LOG_CHANNEL", "0"))          # optional logs + request alerts
ADMIN_USERNAME = os.environ.get("ADMIN_USERNAME", "youradmin")
TMDB_API_KEY = os.environ.get("TMDB_API_KEY", "")

DELETE_AFTER = 30 * 60
PER_PAGE = 8
BRAND = "ROAROIC"
FREE_DAILY_LIMIT = int(os.environ.get("FREE_DAILY_LIMIT", "5"))
REFERRAL_DAYS = int(os.environ.get("REFERRAL_DAYS", "3"))
TZ_OFFSET_MIN = int(os.environ.get("TZ_OFFSET_MIN", "330"))     # IST
AUTO_POST = os.environ.get("AUTO_POST", "new")                  # new | all | off

# plans: "days:price,days:price"
PLANS = {int(d): int(p) for d, p in
         (x.split(":") for x in os.environ.get("PLANS", "7:29,30:99,90:249").split(","))}
RAZORPAY_KEY_ID = os.environ.get("RAZORPAY_KEY_ID", "")
RAZORPAY_KEY_SECRET = os.environ.get("RAZORPAY_KEY_SECRET", "")
UPI_ID = os.environ.get("UPI_ID", "")
PORT = int(os.environ.get("PORT", "0"))
SECRET = os.environ.get("SECRET") or hashlib.sha256(BOT_TOKEN.encode()).hexdigest()


def plans_text():
    lines = "\n".join(f"• {d} Days – ₹{p}" for d, p in sorted(PLANS.items()))
    return (f"💎 <b>Premium Plans</b>\n\n{lines}\n\n"
            "✅ Forward & save allowed\n✅ Unlimited episodes daily\n✅ Priority updates")
