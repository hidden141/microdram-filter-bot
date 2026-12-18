import os, hashlib


def _load_env():
    """Load .env (project folder or Render Secret Files). Real env vars take priority."""
    here = os.path.dirname(os.path.abspath(__file__))
    for path in (os.path.join(here, ".env"), "/etc/secrets/.env", ".env"):
        if not os.path.isfile(path):
            continue
        with open(path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                k, v = line.split("=", 1)
                v = v.strip().strip('"').strip("'")
                os.environ.setdefault(k.strip(), v)


_load_env()


def _int(name, default=0):
    """int env var; empty/missing -> default"""
    v = os.environ.get(name, "").strip()
    return int(v) if v else default


def _ints(name):
    return [int(x) for x in os.environ.get(name, "").split()]

API_ID = int(os.environ["API_ID"].strip())
API_HASH = os.environ["API_HASH"].strip()
BOT_TOKEN = os.environ["BOT_TOKEN"].strip()
MONGO_URI = os.environ["MONGO_URI"].strip()

ADMINS = _ints("ADMINS")
FORCE_SUB = _ints("FORCE_SUB")
DB_CHANNEL = _int("DB_CHANNEL")
UPDATE_CHANNEL = _int("UPDATE_CHANNEL")
UPDATE_LINK = os.environ.get("UPDATE_LINK", "https://t.me/yourchannel")
LOG_CHANNEL = _int("LOG_CHANNEL", 0)          # optional logs + request alerts
ADMIN_USERNAME = os.environ.get("ADMIN_USERNAME", "youradmin")
TMDB_API_KEY = os.environ.get("TMDB_API_KEY", "")

DELETE_AFTER = 30 * 60
PER_PAGE = 8
BRAND = "ROAROIC"
FREE_DAILY_LIMIT = _int("FREE_DAILY_LIMIT", 5)
REFERRAL_DAYS = _int("REFERRAL_DAYS", 3)
TZ_OFFSET_MIN = _int("TZ_OFFSET_MIN", 330)     # IST
AUTO_POST = os.environ.get("AUTO_POST", "new")                  # new | all | off

# plans: "days:price,days:price"
PLANS = {int(d): int(p) for d, p in
         (x.split(":") for x in (os.environ.get("PLANS") or "7:29,30:99,90:249").split(","))}
RAZORPAY_KEY_ID = os.environ.get("RAZORPAY_KEY_ID", "")
RAZORPAY_KEY_SECRET = os.environ.get("RAZORPAY_KEY_SECRET", "")
UPI_ID = os.environ.get("UPI_ID", "")
PORT = _int("PORT", 0)
SECRET = os.environ.get("SECRET") or hashlib.sha256(BOT_TOKEN.encode()).hexdigest()


def plans_text():
    lines = "\n".join(f"• {d} Days – ₹{p}" for d, p in sorted(PLANS.items()))
    return (f"💎 <b>Premium Plans</b>\n\n{lines}\n\n"
            "✅ Forward & save allowed\n✅ Unlimited episodes daily\n✅ Priority updates")
