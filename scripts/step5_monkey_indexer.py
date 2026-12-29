#!/usr/bin/env python3
"""
Step 5 (WAIT FOR EXPLICIT USER GREEN LIGHT BEFORE RUNNING --submit):
Monkey Indexer submission & read-only status checker.
Reads MONKEY_INDEXER_API_KEY from local gitignored .env (never prints or logs the key).
- --submit: POST https://monkeyindexer.com/api/v1/submit (max 50 URLs/call, paced <150 URLs/min),
  saves receipts locally in gitignored receipts/.
- --status: GET https://monkeyindexer.com/api/v1/submissions (read-only, 0 credits),
  prints per-market summary table (Market | Total | Indexed | Pending).
"""

import argparse
import json
import os
import sys
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
ENV_FILE = BASE_DIR / ".env"
URLS_FILE = BASE_DIR / "exports" / "colab-urls-uk.txt"
RECEIPTS_DIR = BASE_DIR / "receipts"


def load_api_key() -> str:
    key = os.environ.get("MONKEY_INDEXER_API_KEY", "").strip()
    if not key and ENV_FILE.exists():
        for line in ENV_FILE.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line.startswith("MONKEY_INDEXER_API_KEY="):
                key = line.split("=", 1)[1].strip().strip('"').strip("'")
                break
    if not key:
        print("[ERROR] MONKEY_INDEXER_API_KEY not found in environment or local .env.", file=sys.stderr)
        sys.exit(1)
    return key


def submit_urls(api_key: str, limit: int | None) -> None:
    urls = [u.strip() for u in URLS_FILE.read_text(encoding="utf-8").splitlines() if u.strip()]
    if limit:
        urls = urls[:limit]

    RECEIPTS_DIR.mkdir(parents=True, exist_ok=True)
    receipts = []
    batch_size = 50  # max 50 URLs/call
    # Pace under 150 URLs/minute -> at least 22s between 50-URL batches (~136 URLs/min max)
    pace_seconds = 22.0

    total_batches = (len(urls) + batch_size - 1) // batch_size
    print(f"[Monkey Indexer] Submitting {len(urls)} UK Colab URLs in {total_batches} batches (<=50/call, <150/min)...")

    for b_idx in range(total_batches):
        chunk = urls[b_idx * batch_size : (b_idx + 1) * batch_size]
        payload = json.dumps({"urls": chunk}).encode("utf-8")
        req = urllib.request.Request(
            "https://monkeyindexer.com/api/v1/submit",
            data=payload,
            method="POST",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
                "Accept": "application/json",
            },
        )
        with urllib.request.urlopen(req, timeout=30) as resp:
            body = json.loads(resp.read().decode("utf-8", errors="ignore"))
        receipt = {
            "market": "uk",
            "batch": b_idx + 1,
            "count": len(chunk),
            "submitted_at": datetime.now(timezone.utc).isoformat(),
            "response": body,
        }
        receipts.append(receipt)
        print(f"  Batch {b_idx + 1}/{total_batches}: submitted {len(chunk)} URLs.")
        if b_idx + 1 < total_batches:
            time.sleep(pace_seconds)

    ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    out = RECEIPTS_DIR / f"monkey-indexer-uk-{ts}.json"
    out.write_text(json.dumps(receipts, indent=2), encoding="utf-8")
    print(f"[Monkey Indexer] Saved local receipt to {out}")


def check_status(api_key: str) -> None:
    req = urllib.request.Request(
        "https://monkeyindexer.com/api/v1/submissions",
        method="GET",
        headers={
            "Authorization": f"Bearer {api_key}",
            "Accept": "application/json",
        },
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read().decode("utf-8", errors="ignore"))

    items = data if isinstance(data, list) else data.get("submissions", data.get("data", []))
    stats: dict[str, dict[str, int]] = {}
    for row in items:
        url = str(row.get("url", ""))
        market = "UK" if "/notebooks/uk/" in url else "OTHER"
        status = str(row.get("status", "")).lower()
        bucket = stats.setdefault(market, {"total": 0, "indexed": 0, "pending": 0})
        bucket["total"] += 1
        if status in ("indexed", "completed", "done", "success"):
            bucket["indexed"] += 1
        else:
            bucket["pending"] += 1

    print("| Market | Total | Indexed | Pending |")
    print("| :--- | ---: | ---: | ---: |")
    for m, s in sorted(stats.items()):
        print(f"| {m} | {s['total']} | {s['indexed']} | {s['pending']} |")


def main() -> None:
    parser = argparse.ArgumentParser(description="Monkey Indexer helper (requires explicit user approval for --submit).")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--submit", action="store_true", help="Submit UK Colab URLs (spends credits).")
    group.add_argument("--status", action="store_true", help="Read-only status check (0 credits).")
    parser.add_argument("--limit", type=int, default=None, help="Optional max URLs to submit.")
    args = parser.parse_args()

    api_key = load_api_key()
    if args.submit:
        submit_urls(api_key, args.limit)
    else:
        check_status(api_key)


if __name__ == "__main__":
    main()
