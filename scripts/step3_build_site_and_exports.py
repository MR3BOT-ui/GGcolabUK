#!/usr/bin/env python3
"""
Step 3 & 4 Helper:
- Generates README.md with Open-in-Colab badges linking to all 1,000 UK notebooks.
- Generates docs/index.html (GitHub Pages interactive index) linking to all 1,000 notebooks.
- Exports all public Google Colab URLs to:
  - exports/colab-urls-uk.txt (1 URL per line)
  - exports/colab-urls-uk.md (one-click-copy Markdown grouped by market & 50-URL batches)
"""

import html
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
MANIFEST_FILE = BASE_DIR / "research" / "notebooks-manifest-uk.json"
README_FILE = BASE_DIR / "README.md"
DOCS_INDEX = BASE_DIR / "docs" / "index.html"
TXT_EXPORT = BASE_DIR / "exports" / "colab-urls-uk.txt"
MD_EXPORT = BASE_DIR / "exports" / "colab-urls-uk.md"

REPO_OWNER = "MR3BOT-ui"
REPO_NAME = "GGcolabUK"
BRAND = "one4k TV"
TARGET_URL = "https://one4k.com"
BADGE_URL = "https://colab.research.google.com/assets/colab-badge.svg"


def build_readme(items: list[dict]) -> str:
    pages_url = f"https://{REPO_OWNER.lower()}.github.io/{REPO_NAME}/"
    lines = [
        f"# {BRAND} — UK IPTV Benchmark & Colab Notebook Hub (1,000 Guides)",
        "",
        f"Public collection of **1,000 pure-Markdown Google Colab research notebooks** benchmarking UK IPTV performance, 4K UHD bitrates, device compatibility, cord-cutter savings, and anti-buffering setups for **[{BRAND}]({TARGET_URL})**.",
        "",
        f"- **Official Target Site**: [{BRAND} ({TARGET_URL})]({TARGET_URL})",
        f"- **Interactive GitHub Pages Directory**: [{pages_url}]({pages_url})",
        "- **Market**: United Kingdom (`en-GB`, `gl=gb`)",
        "- **Notebook Format**: Pure Markdown UTF-8 `.ipynb` (nbformat 4, `toc_visible: false`, 0 code cells)",
        "- **Editorial Rotation**: Format A (Lab Telemetry), Format B (Buyer's Guide), Format C (Cord-Cutter Breakdown), Format D (Hardware Tuning)",
        "",
        "## Complete UK Notebook Index (Open in Google Colab)",
        "",
        "| # | Focus Keyword | Format | Open in Colab |",
        "| ---: | :--- | :---: | :--- |",
    ]
    for it in items:
        badge = f"[![Open In Colab]({BADGE_URL})]({it['colab_url']})"
        lines.append(f"| {it['index']} | {it['keyword']} | Format {it['format']} | {badge} |")
    lines.append("")
    return "\n".join(lines)


def build_docs_html(items: list[dict]) -> str:
    rows_html = []
    for it in items:
        kw_esc = html.escape(it["keyword"])
        title_esc = html.escape(it["title"])
        url_esc = html.escape(it["colab_url"])
        gh_url = html.escape(f"https://github.com/{REPO_OWNER}/{REPO_NAME}/blob/main/{it['rel_path']}")
        fmt = html.escape(it["format"])
        intent = html.escape(it["intent"])
        rows_html.append(
            f'<tr data-fmt="{fmt}" data-intent="{intent}" data-q="{kw_esc.lower()} {title_esc.lower()}">'
            f"<td>{it['index']}</td>"
            f'<td><strong>{kw_esc}</strong><div class="sub">{title_esc}</div></td>'
            f'<td><span class="badge fmt-{fmt}">Format {fmt}</span></td>'
            f'<td><a class="colab-btn" href="{url_esc}" target="_blank" rel="noopener">Open in Colab</a> '
            f'<a class="gh-link" href="{gh_url}" target="_blank" rel="noopener">Source</a></td>'
            f"</tr>"
        )

    rows_joined = "\n".join(rows_html)
    return f"""<!DOCTYPE html>
<html lang="en-GB">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{BRAND} UK IPTV Research Hub — 1,000 Google Colab Notebooks</title>
  <meta name="description" content="Explore 1,000 UK IPTV Google Colab benchmark notebooks comparing 4K UHD bitrates, Firestick & Smart TV setups, and anti-freeze performance with {BRAND} ({TARGET_URL}).">
  <style>
    :root {{
      --bg: #0b1020; --card: #121a30; --text: #edf2ff; --muted: #9aa7c7;
      --accent: #38bdf8; --accent2: #f9ab00; --border: #233054;
    }}
    * {{ box-sizing: border-box; }}
    body {{ margin: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; background: var(--bg); color: var(--text); line-height: 1.5; }}
    header {{ max-width: 1200px; margin: 0 auto; padding: 32px 20px 16px; }}
    h1 {{ margin: 0 0 8px; font-size: 1.85rem; }}
    p.lead {{ margin: 0 0 16px; color: var(--muted); }}
    .cta {{ display: inline-block; background: var(--accent); color: #06101f; font-weight: 700; padding: 10px 18px; border-radius: 8px; text-decoration: none; }}
    .controls {{ max-width: 1200px; margin: 0 auto; padding: 12px 20px; display: flex; gap: 12px; flex-wrap: wrap; align-items: center; }}
    input[type="search"], select {{ background: var(--card); color: var(--text); border: 1px solid var(--border); padding: 10px 14px; border-radius: 8px; font-size: 0.95rem; }}
    input[type="search"] {{ flex: 1; min-width: 240px; }}
    .count {{ color: var(--muted); font-size: 0.9rem; }}
    main {{ max-width: 1200px; margin: 0 auto; padding: 8px 20px 48px; }}
    table {{ width: 100%; border-collapse: collapse; background: var(--card); border-radius: 12px; overflow: hidden; }}
    th, td {{ text-align: left; padding: 12px 14px; border-bottom: 1px solid var(--border); vertical-align: middle; }}
    th {{ background: #182342; font-size: 0.85rem; text-transform: uppercase; letter-spacing: 0.04em; color: var(--muted); }}
    .sub {{ font-size: 0.82rem; color: var(--muted); margin-top: 2px; }}
    .badge {{ display: inline-block; padding: 3px 8px; border-radius: 999px; font-size: 0.78rem; font-weight: 600; background: #1f2e57; color: #c7d7ff; white-space: nowrap; }}
    .colab-btn {{ display: inline-block; background: var(--accent2); color: #111; font-weight: 700; font-size: 0.82rem; padding: 6px 11px; border-radius: 6px; text-decoration: none; white-space: nowrap; }}
    .gh-link {{ color: var(--accent); font-size: 0.82rem; margin-left: 8px; text-decoration: none; white-space: nowrap; }}
    @media (max-width: 720px) {{ th:nth-child(3), td:nth-child(3) {{ display: none; }} }}
  </style>
</head>
<body>
  <header>
    <h1>{BRAND} — UK IPTV Google Colab Research Hub</h1>
    <p class="lead">1,000 real-SERP UK long-tail benchmark notebooks covering 4K UHD bitrates, Firestick &amp; Smart TV setups, cord-cutter savings, and anti-buffering guides.</p>
    <a class="cta" href="{TARGET_URL}" target="_blank" rel="noopener">Visit {BRAND} Official UK Portal &rarr;</a>
  </header>
  <section class="controls">
    <input id="q" type="search" placeholder="Filter 1,000 UK keywords (e.g. firestick, 4k, tivimate, premier league)..." aria-label="Filter notebooks">
    <select id="fmt" aria-label="Filter by format">
      <option value="">All Formats (A–D)</option>
      <option value="A">Format A: Lab Telemetry</option>
      <option value="B">Format B: Buyer's Guide</option>
      <option value="C">Format C: Cord-Cutter</option>
      <option value="D">Format D: Hardware Tuning</option>
    </select>
    <span class="count" id="count">Showing {len(items)} of {len(items)} notebooks</span>
  </section>
  <main>
    <table>
      <thead>
        <tr>
          <th style="width:60px;">#</th>
          <th>UK Focus Keyword &amp; Notebook Title</th>
          <th style="width:110px;">Format</th>
          <th style="width:190px;">Launch</th>
        </tr>
      </thead>
      <tbody id="rows">
{rows_joined}
      </tbody>
    </table>
  </main>
  <script>
    const qInput = document.getElementById('q');
    const fmtSel = document.getElementById('fmt');
    const rows = Array.from(document.querySelectorAll('#rows tr'));
    const countEl = document.getElementById('count');
    function filter() {{
      const q = qInput.value.trim().toLowerCase();
      const f = fmtSel.value;
      let shown = 0;
      for (const r of rows) {{
        const okQ = !q || r.dataset.q.includes(q);
        const okF = !f || r.dataset.fmt === f;
        const show = okQ && okF;
        r.style.display = show ? '' : 'none';
        if (show) shown++;
      }}
      countEl.textContent = `Showing ${{shown}} of ${{rows.length}} notebooks`;
    }}
    qInput.addEventListener('input', filter);
    fmtSel.addEventListener('change', filter);
  </script>
</body>
</html>
"""


def build_exports(items: list[dict]) -> None:
    urls = [it["colab_url"] for it in items]
    TXT_EXPORT.parent.mkdir(parents=True, exist_ok=True)
    TXT_EXPORT.write_text("\n".join(urls) + "\n", encoding="utf-8")

    md_lines = [
        f"# Public Google Colab URLs Ready for Indexing — UK Market ({len(urls)} URLs)",
        "",
        f"- **Market**: United Kingdom (`en-GB`, `gl=gb`)",
        f"- **Brand**: {BRAND} ({TARGET_URL})",
        f"- **Repository**: `https://github.com/{REPO_OWNER}/{REPO_NAME}`",
        "- **Priority**: `colab.research.google.com/github/...` URLs only (direct `github.com` URLs excluded).",
        "",
        "## Full UK List (One-Click Copy)",
        "",
        "```text",
        *urls,
        "```",
        "",
        "## Pre-Split Batches (50 URLs / Batch for Monkey Indexer)",
        "",
    ]
    batch_size = 50
    for i in range(0, len(urls), batch_size):
        bnum = (i // batch_size) + 1
        chunk = urls[i : i + batch_size]
        md_lines.extend(
            [
                f"### UK Batch {bnum:02d} (URLs {i + 1}–{i + len(chunk)})",
                "",
                "```text",
                *chunk,
                "```",
                "",
            ]
        )
    MD_EXPORT.write_text("\n".join(md_lines), encoding="utf-8")


def main() -> None:
    items = json.loads(MANIFEST_FILE.read_text(encoding="utf-8"))
    README_FILE.write_text(build_readme(items), encoding="utf-8")
    DOCS_INDEX.parent.mkdir(parents=True, exist_ok=True)
    DOCS_INDEX.write_text(build_docs_html(items), encoding="utf-8")
    build_exports(items)
    print(f"[Step 3/4] Built README.md, docs/index.html, {TXT_EXPORT.name}, and {MD_EXPORT.name} for {len(items)} UK notebooks.")


if __name__ == "__main__":
    main()
