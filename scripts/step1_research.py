#!/usr/bin/env python3
"""
Step 1: Real Google Autocomplete Long-Tail Keyword Research for UK IPTV Market.
Queries Google Suggest API (hl=en, gl=gb), filters 3-6 word commercial/comparison/device/
pain-point/local-intent keywords, drops outdated years (2018-2025), scores, deduplicates
by slug, and saves research/google-serp-uk.json.
"""

import json
import re
import string
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
OUT_FILE = BASE_DIR / "research" / "google-serp-uk.json"
TARGET_COUNT = 1000

OUTDATED_YEARS_RE = re.compile(r"\b(201[0-9]|202[0-5])\b")
DISALLOWED_RE = re.compile(
    r"\b(porn|xxx|adult|sex|nude|crack|cracked|nulled|keygen|torrent|piratebay|scamming|arrested|police|prison|jail|fine|fined|illegal|raids?|shutdown|shut down|court|lawsuit)\b",
    re.IGNORECASE,
)

# High-value commercial, device, pain-point, and UK local-intent seeds
BASE_SEEDS = [
    # Commercial & Comparison
    "best iptv uk",
    "iptv uk",
    "uk iptv",
    "iptv service uk",
    "best iptv service uk",
    "iptv provider uk",
    "best iptv provider uk",
    "iptv subscription uk",
    "best iptv subscription uk",
    "top iptv uk",
    "reliable iptv uk",
    "premium iptv uk",
    "cheap iptv uk",
    "affordable iptv uk",
    "iptv uk 2026",
    "iptv uk 2027",
    "best iptv uk 2026",
    "best iptv uk 2027",
    "iptv uk trial",
    "iptv uk free trial",
    "iptv uk review",
    "iptv uk reviews",
    "iptv uk comparison",
    "best iptv for uk",
    "uk iptv service",
    "uk iptv provider",
    "uk iptv subscription",
    "british iptv",
    "iptv uk reddit",
    "best iptv uk reddit",
    "iptv uk trustpilot",
    "legit iptv uk",
    "trusted iptv uk",
    "iptv uk monthly",
    "iptv uk annual",
    "iptv uk deals",
    "iptv uk packages",
    "iptv uk reseller",
    "iptv uk multiroom",
    "iptv uk 2 connections",
    "iptv uk multiple devices",
    "iptv uk family plan",
    # Devices & Players
    "iptv firestick uk",
    "best iptv firestick uk",
    "iptv fire tv uk",
    "iptv firestick 4k uk",
    "iptv smart tv uk",
    "best iptv smart tv uk",
    "iptv samsung tv uk",
    "iptv lg tv uk",
    "iptv sony tv uk",
    "iptv hisense tv uk",
    "iptv android tv uk",
    "iptv google tv uk",
    "iptv apple tv uk",
    "iptv nvidia shield uk",
    "iptv formuler uk",
    "iptv formuler z11 uk",
    "iptv mag box uk",
    "iptv box uk",
    "best iptv box uk",
    "iptv tivimate uk",
    "iptv smarters uk",
    "iptv smarters pro uk",
    "iptv ibo player uk",
    "iptv kodi uk",
    "iptv roku uk",
    "iptv iphone uk",
    "iptv ipad uk",
    "iptv ios uk",
    "iptv android uk",
    "iptv pc uk",
    "iptv windows uk",
    "iptv mac uk",
    "iptv xbox uk",
    "iptv ps5 uk",
    "iptv chromecast uk",
    "iptv app uk",
    "best iptv app uk",
    "iptv player uk",
    "best iptv player uk",
    "iptv m3u uk",
    "iptv xtream codes uk",
    # Pain-points & Performance
    "iptv no buffering uk",
    "anti freeze iptv uk",
    "iptv without buffering uk",
    "iptv buffering fix",
    "iptv freezing fix",
    "iptv 4k uk",
    "iptv uhd uk",
    "iptv full hd uk",
    "iptv 60fps uk",
    "iptv catch up uk",
    "iptv epg uk",
    "iptv vod uk",
    "iptv stable uk",
    "iptv fast zapping",
    "iptv without vpn uk",
    "iptv with vpn uk",
    "best vpn for iptv uk",
    "iptv isp blocking uk",
    "iptv bt broadband",
    "iptv sky broadband",
    "iptv virgin media",
    "iptv talktalk",
    "iptv vodafone broadband",
    "iptv ee broadband",
    "iptv internet speed",
    "iptv setup guide",
    "how to install iptv",
    "how to setup iptv",
    # Local UK Intent, Sports & Content
    "iptv premier league uk",
    "iptv football uk",
    "iptv sports uk",
    "best iptv for sports uk",
    "best iptv for football uk",
    "iptv sky sports uk",
    "iptv tnt sports uk",
    "iptv boxing uk",
    "iptv ppv uk",
    "iptv f1 uk",
    "iptv cricket uk",
    "iptv rugby uk",
    "iptv tennis uk",
    "iptv golf uk",
    "iptv ufc uk",
    "iptv movies uk",
    "iptv series uk",
    "iptv uk channels",
    "iptv british channels",
    "iptv uk live tv",
    "iptv london",
    "iptv manchester",
    "iptv birmingham",
    "iptv liverpool",
    "iptv leeds",
    "iptv glasgow",
    "iptv edinburgh",
    "iptv scotland",
    "iptv wales",
    "iptv northern ireland",
    "iptv ireland",
    "iptv uk and ireland",
    "iptv uk expats",
    "iptv uk abroad",
    "iptv uk in spain",
    "iptv uk in france",
    "iptv uk in usa",
    "iptv uk sky alternative",
    "iptv virgin media alternative",
    "cord cutting uk iptv",
]

ALPHA_STEMS = [
    "iptv uk",
    "best iptv uk",
    "uk iptv",
    "iptv service uk",
    "iptv provider uk",
    "iptv subscription uk",
    "iptv firestick",
    "best iptv for",
    "iptv smart tv",
    "iptv tivimate",
    "iptv smarters",
    "iptv 4k",
    "iptv sports",
    "iptv football",
    "iptv box",
    "iptv app",
    "iptv player",
    "iptv vpn",
    "iptv setup",
    "iptv buffering",
    "iptv channels uk",
    "iptv review",
    "iptv trial",
    "iptv multiroom",
    "iptv catch up",
    "iptv apple tv",
    "iptv android tv",
    "iptv samsung tv",
    "iptv lg tv",
    "iptv formuler",
]

MODIFIER_PREFIXES = [
    "best",
    "top",
    "cheap",
    "reliable",
    "stable",
    "fast",
    "4k",
    "how to",
    "which",
    "compare",
    "buy",
    "get",
]


def build_seed_list() -> list[str]:
    seeds = list(dict.fromkeys(BASE_SEEDS))
    for stem in ALPHA_STEMS:
        for ch in string.ascii_lowercase:
            seeds.append(f"{stem} {ch}")
    for stem in ["iptv uk", "iptv firestick", "iptv smart tv", "iptv sports", "iptv box", "iptv player"]:
        for mod in MODIFIER_PREFIXES:
            seeds.append(f"{mod} {stem}")
    return list(dict.fromkeys(seeds))


def fetch_suggestions(query: str) -> tuple[str, list[str]]:
    url = (
        "https://suggestqueries.google.com/complete/search?"
        + urllib.parse.urlencode({"client": "chrome", "hl": "en", "gl": "gb", "q": query})
    )
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": (
                "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
            ),
            "Accept-Language": "en-GB,en;q=0.9",
        },
    )
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=8) as resp:
                raw = resp.read().decode("utf-8", errors="ignore")
                data = json.loads(raw)
                if isinstance(data, list) and len(data) > 1 and isinstance(data[1], list):
                    return query, [str(s).strip() for s in data[1] if isinstance(s, str)]
                return query, []
        except Exception:
            time.sleep(0.25 * (attempt + 1))
    return query, []


def slugify(text: str) -> str:
    s = text.lower().strip()
    s = re.sub(r"[^a-z0-9]+", "-", s)
    return s.strip("-")


def score_keyword(kw: str) -> tuple[int, str]:
    k = kw.lower()
    score = 50
    intent = "commercial"

    # UK locality boost
    if any(t in k for t in ["uk", "british", "england", "scotland", "wales", "london", "manchester", "ireland", "sky", "bt ", "virgin", "premier league", "tnt sports"]):
        score += 25

    # Strong commercial / comparison signals
    if any(t in k for t in ["best", "top", "review", "reviews", "vs", "compare", "comparison", "alternative", "reliable", "trusted", "legit", "premium"]):
        score += 20
        intent = "comparison"
    if any(t in k for t in ["subscription", "provider", "service", "price", "cost", "cheap", "affordable", "buy", "trial", "deal", "package", "monthly", "annual", "plan"]):
        score += 18
        intent = "commercial"

    # Device / player signals
    if any(t in k for t in ["firestick", "fire tv", "smart tv", "samsung", "lg", "android tv", "apple tv", "shield", "formuler", "mag", "tivimate", "smarters", "ibo", "roku", "kodi", "box", "app", "player", "iphone", "ipad", "chromecast", "pc", "mac", "xbox"]):
        score += 14
        if intent == "commercial":
            intent = "device"

    # Pain-point / feature signals
    if any(t in k for t in ["buffering", "freeze", "4k", "uhd", "60fps", "vpn", "catch up", "epg", "vod", "multiroom", "connections", "setup", "install", "fix", "isp", "blocking", "broadband"]):
        score += 12
        if intent == "commercial":
            intent = "pain_point"

    # Sports / content signals
    if any(t in k for t in ["sports", "football", "premier league", "boxing", "ppv", "f1", "cricket", "rugby", "ufc", "movies", "channels"]):
        score += 12

    # Fresh year boost
    if "2026" in k or "2027" in k:
        score += 10

    # Ideal word count (3-5 words)
    wc = len(k.split())
    if 3 <= wc <= 5:
        score += 8
    elif wc == 6:
        score += 4

    return score, intent


def main() -> None:
    seeds = build_seed_list()
    print(f"[Step 1] Querying Google Autocomplete (hl=en, gl=gb) with {len(seeds)} seeds...")

    raw_map: dict[str, set[str]] = {}
    t0 = time.time()

    with ThreadPoolExecutor(max_workers=12) as pool:
        futures = [pool.submit(fetch_suggestions, s) for s in seeds]
        done = 0
        for fut in as_completed(futures):
            seed, suggestions = fut.result()
            done += 1
            for sug in suggestions:
                clean = re.sub(r"\s+", " ", sug.strip().lower())
                if not clean:
                    continue
                raw_map.setdefault(clean, set()).add(seed)
            if done % 150 == 0:
                print(f"  ... {done}/{len(seeds)} seeds queried ({len(raw_map)} unique raw suggestions)")

    elapsed = time.time() - t0
    print(f"[Step 1] Completed {len(seeds)} queries in {elapsed:.1f}s -> {len(raw_map)} raw unique suggestions.")

    # Filter: 3-6 words, must relate to IPTV, drop outdated years (2010-2025), drop disallowed
    candidates = []
    seen_slugs = set()

    for kw, matched_seeds in raw_map.items():
        if "iptv" not in kw:
            continue
        if OUTDATED_YEARS_RE.search(kw):
            continue
        if DISALLOWED_RE.search(kw):
            continue
        words = kw.split()
        if not (3 <= len(words) <= 6):
            continue
        # Ensure mostly ASCII alphanumeric + spaces + basic punctuation
        if not re.match(r"^[a-z0-9\s\-\+\./&']+$", kw):
            continue
        slug = slugify(kw)
        if not slug or len(slug) < 8 or slug in seen_slugs:
            continue
        seen_slugs.add(slug)
        score, intent = score_keyword(kw)
        candidates.append(
            {
                "keyword": kw,
                "slug": slug,
                "word_count": len(words),
                "score": score,
                "intent": intent,
                "seed_hits": len(matched_seeds),
                "sample_seeds": sorted(list(matched_seeds))[:3],
            }
        )

    candidates.sort(key=lambda x: (-x["score"], -x["seed_hits"], x["keyword"]))
    selected = candidates[:TARGET_COUNT]

    payload = {
        "market": "uk",
        "language": "en",
        "gl": "gb",
        "brand": "one4k TV",
        "target_url": "https://one4k.com",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "seeds_queried": len(seeds),
        "raw_suggestions_count": len(raw_map),
        "filtered_candidates_count": len(candidates),
        "selected_count": len(selected),
        "keywords": selected,
    }

    OUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    OUT_FILE.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[Step 1] Saved {len(selected)} scored keywords (out of {len(candidates)} filtered) to {OUT_FILE}")
    if len(selected) < TARGET_COUNT:
        print(f"[WARNING] Only found {len(selected)} < {TARGET_COUNT} keywords!")


if __name__ == "__main__":
    main()
