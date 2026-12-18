import re, hashlib

EP_PATTERNS = [
    re.compile(r"\bS\d{1,2}\s*E(\d{1,4})\b", re.I),
    re.compile(r"\b(?:episode|ep|e)\s*[-._:#]*\s*(\d{1,4})\b", re.I),
    re.compile(r"\bpart\s*[-._:#]*\s*(\d{1,4})\b", re.I),
]


def normalize(s: str) -> str:
    return re.sub(r"[^a-z0-9\u0900-\u097f]+", "", s.lower())


def make_sid(title: str) -> str:
    return hashlib.md5(normalize(title).encode()).hexdigest()[:8]


def short(s: str, nbytes: int = 40) -> str:
    return s.encode()[:nbytes].decode(errors="ignore")


def parse_caption(text, fallback_name=""):
    """caption -> (series title, episode number or None, [hashtags])"""
    raw = (text or "").strip()
    if not raw and fallback_name:
        raw = re.sub(r"\.[A-Za-z0-9]{2,4}$", "", fallback_name)
        raw = re.sub(r"[_.]+", " ", raw)
    first = next((l for l in raw.splitlines() if l.strip()), "Untitled")
    tags = sorted({t.lower() for t in re.findall(r"#(\w+)", raw)})
    line = re.sub(r"#\w+", "", first)
    ep = None
    for p in EP_PATTERNS:
        mt = p.search(line)
        if mt:
            ep = int(mt.group(1))
            line = line[:mt.start()] + " " + line[mt.end():]
            break
    if ep is None:
        for p in EP_PATTERNS:
            mt = p.search(raw)
            if mt:
                ep = int(mt.group(1))
                break
    title = re.sub(r"[\-_|:•]+", " ", line)
    title = re.sub(r"\s+", " ", title).strip() or "Untitled"
    return title, ep, tags
