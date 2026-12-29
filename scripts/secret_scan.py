#!/usr/bin/env python3
"""
Strict Secret Scanner: scans all repository files before every GitHub push.
Aborts with exit code 1 if any API key, token, private key, password, or forbidden file is found.
"""

import re
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

FORBIDDEN_FILENAMES = {
    ".env",
    "mcp_config.json",
}
FORBIDDEN_SUFFIXES = (".env", ".key", ".pem", ".secret")

SECRET_PATTERNS = [
    ("GitHub Token", re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{20,}\b")),
    ("GitHub Fine-Grained PAT", re.compile(r"\bgithub_pat_[A-Za-z0-9_]{20,}\b")),
    ("Google API Key", re.compile(r"\bAIza[0-9A-Za-z\-_]{35}\b")),
    ("OpenAI / Anthropic Key", re.compile(r"\bsk-(?:proj-|ant-)?[A-Za-z0-9\-_]{20,}\b")),
    ("AWS Access Key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("Private Key Header", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----")),
    ("Bearer Token", re.compile(r"Authorization\s*:\s*Bearer\s+[A-Za-z0-9\._\-]{20,}")),
    ("Hardcoded Monkey Key", re.compile(r"MONKEY_INDEXER_API_KEY\s*=\s*['\"]?[A-Za-z0-9_\-]{12,}['\"]?")),
    ("Slack Token", re.compile(r"\bxox[baprs]-[0-9A-Za-z\-]{10,}\b")),
]

SKIP_DIRS = {".git", "node_modules", "__pycache__", "receipts"}


def main() -> None:
    hits = []
    files_scanned = 0

    for path in BASE_DIR.rglob("*"):
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        if not path.is_file():
            continue

        rel = path.relative_to(BASE_DIR)
        name = path.name

        if name in FORBIDDEN_FILENAMES or name.endswith(FORBIDDEN_SUFFIXES):
            hits.append((str(rel), "Forbidden sensitive filename"))
            continue

        # Skip scanning the scanner itself for pattern literals
        if str(rel) == "scripts/secret_scan.py":
            continue

        files_scanned += 1
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            continue

        for label, pat in SECRET_PATTERNS:
            m = pat.search(text)
            if m:
                hits.append((str(rel), f"Matched {label}"))

    print(f"[Secret Scan] Scanned {files_scanned} files -> {len(hits)} hits.")
    if hits:
        for rel, reason in hits:
            print(f"  [BLOCKED] {rel}: {reason}")
        sys.exit(1)
    print("[Secret Scan] PASS (0 secrets found). Safe to push.")


if __name__ == "__main__":
    main()
