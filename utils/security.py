import hmac, hashlib
from config import SECRET


def sign(mid, uid) -> str:
    return hmac.new(SECRET.encode(), f"{mid}:{uid}".encode(), hashlib.sha256).hexdigest()[:8]


def verify(mid, uid, tok) -> bool:
    return hmac.compare_digest(sign(mid, uid), tok)
