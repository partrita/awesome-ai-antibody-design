#!/usr/bin/env python3
"""Collect weekly paper candidates for awesome-ai-antibody-design.

The script is dependency-free (standard library only) so the GitHub Action needs no install
step. It queries preprints and PubMed, scores each hit by keyword coverage, deduplicates
against ``data/papers.json`` and rewrites the ``weekly-papers`` block in README.md.

Design notes
------------
* Nothing is auto-merged. The workflow turns the diff into a pull request and a human decides
  whether a candidate belongs in the curated tables.
* Preprints are searched through Europe PMC's ``SRC:PPR`` index rather than bioRxiv's
  date-paged ``details`` endpoint: that endpoint returns 30 records per cursor and offers no
  keyword search, so a busy week would need ~80 requests and still miss most matches. Europe
  PMC covers bioRxiv and medRxiv and supports proper queries.
* Failures are per-source: one API being down does not abort the run unless both fail.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "papers.json"
MARKDOWN_PATH = ROOT / "data" / "candidates.md"
README_PATH = ROOT / "README.md"
START = "<!-- weekly-papers:start -->"
END = "<!-- weekly-papers:end -->"
USER_AGENT = "awesome-ai-antibody-design/1.0 (+https://github.com/partrita/awesome-ai-antibody-design)"

QUERIES = [
    "antibody design",
    '"antibody language model"',
    "nanobody",
    '"affinity maturation" AND antibody',
    'antibody AND (developability OR humanization OR humanness)',
]

WEIGHTS = {
    "antibody": 3,
    "nanobody": 3,
    "vhh": 2,
    "fab": 1,
    "affinity maturation": 2,
    "de novo": 1,
    "diffusion": 1,
    "language model": 1,
    "developability": 1,
    "humanization": 1,
    "humanisation": 1,
    "cdr": 1,
    "bispecific": 1,
    "antibody-antigen": 2,
}


def get_json(url: str, params: dict[str, Any] | None = None, timeout: int = 30) -> Any:
    if params:
        url = f"{url}?{urllib.parse.urlencode(params)}"
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=timeout) as response:  # noqa: S310 - fixed hosts
        return json.load(response)


def score(*texts: str | None) -> int:
    blob = " ".join(text for text in texts if text).lower()
    return sum(weight for keyword, weight in WEIGHTS.items() if keyword in blob)


def normalize_doi(doi: str | None) -> str:
    if not doi:
        return ""
    doi = doi.strip().lower()
    doi = re.sub(r"^https?://(dx\.)?doi\.org/", "", doi)
    return doi.rstrip(".")


def fetch_preprints(days: int, limit: int) -> list[dict[str, Any]]:
    """Search bioRxiv/medRxiv preprints through Europe PMC (SRC:PPR)."""
    end = date.today()
    start = end - timedelta(days=days)
    topic = " OR ".join(f"({term})" for term in QUERIES)
    query = f"({topic}) AND SRC:PPR AND FIRST_PDATE:[{start} TO {end}]"
    payload = get_json(
        "https://www.ebi.ac.uk/europepmc/webservices/rest/search",
        {
            "query": query,
            "format": "json",
            "pageSize": str(limit),
            "resultType": "core",
            "sort": "P_PDATE_D desc",
        },
    )
    results = (payload.get("resultList") or {}).get("result", []) if isinstance(payload, dict) else []
    papers = []
    for item in results:
        title = item.get("title") or ""
        abstract = item.get("abstractText") or ""
        relevance = score(title, abstract)
        if relevance < 3:
            continue
        doi = normalize_doi(item.get("doi"))
        publisher = (item.get("bookOrReportDetails") or {}).get("publisher") or "preprint"
        papers.append(
            {
                "doi": doi,
                "title": " ".join(title.split()),
                "authors": (item.get("authorString") or "").replace(";", ",")[:300],
                "venue": publisher,
                "published": item.get("firstPublicationDate") or str(end),
                "url": f"https://doi.org/{doi}"
                if doi
                else f"https://europepmc.org/article/PPR/{item.get('id', '')}",
                "source": "preprint",
                "score": relevance,
            }
        )
        if len(papers) >= limit:
            break
    return papers


def fetch_pubmed(days: int, limit: int) -> list[dict[str, Any]]:
    end = date.today()
    start = end - timedelta(days=days)
    query = " OR ".join(f"({term})" for term in QUERIES)
    term = f"({query}) AND ({start:%Y/%m/%d}:{end:%Y/%m/%d}[dp])"
    search = get_json(
        "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi",
        {
            "db": "pubmed",
            "term": term,
            "retmode": "json",
            "retmax": str(limit),
            "sort": "pub_date",
            "tool": "awesome-ai-antibody-design",
        },
    )
    ids = search.get("esearchresult", {}).get("idlist", [])
    if not ids:
        return []
    summary = get_json(
        "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi",
        {"db": "pubmed", "id": ",".join(ids), "retmode": "json", "tool": "awesome-ai-antibody-design"},
    )
    result = summary.get("result", {})
    papers = []
    for pmid in ids:
        item = result.get(pmid, {})
        title = item.get("title") or ""
        identifiers = item.get("articleids", []) or []
        doi = normalize_doi(
            next((entry.get("value") for entry in identifiers if entry.get("idtype") == "doi"), None)
        )
        relevance = score(title)
        if relevance < 3:
            continue
        papers.append(
            {
                "doi": doi,
                "pmid": pmid,
                "title": " ".join(title.rstrip(".").split()),
                "authors": ", ".join(
                    entry.get("name", "") for entry in (item.get("authors") or [])[:3]
                ),
                "venue": item.get("fulljournalname") or item.get("source") or "PubMed",
                "published": (item.get("pubdate") or str(end))[:10],
                "url": f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/",
                "source": "pubmed",
                "score": relevance,
            }
        )
        if len(papers) >= limit:
            break
    return papers


def load_existing() -> dict[str, Any]:
    if not DATA_PATH.exists():
        return {"generated_at": None, "papers": []}
    try:
        payload = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        print(f"warning: {DATA_PATH} is not valid JSON; starting fresh", file=sys.stderr)
        return {"generated_at": None, "papers": []}
    if not isinstance(payload, dict) or not isinstance(payload.get("papers"), list):
        return {"generated_at": None, "papers": []}
    return payload


def merge(existing: list[dict[str, Any]], incoming: list[dict[str, Any]]) -> list[dict[str, Any]]:
    seen = {normalize_doi(item.get("doi")) or item.get("url", "") for item in existing}
    merged = list(existing)
    for item in incoming:
        key = normalize_doi(item.get("doi")) or item.get("url", "")
        if key and key in seen:
            continue
        seen.add(key)
        merged.append(item)
    merged.sort(key=lambda item: (item.get("published") or "", item.get("score") or 0), reverse=True)
    return merged[:400]


def render_block(papers: list[dict[str, Any]], generated_at: str, limit: int = 5) -> str:
    lines = [
        START,
        f"<!-- generated by scripts/fetch_papers.py at {generated_at}; do not edit by hand -->",
        "",
    ]
    if not papers:
        lines += [
            "_No candidates found in the last run. The workflow retries every week._",
        ]
    else:
        lines.append(f"_Latest {min(limit, len(papers))} candidates from the automated search._")
        lines.append("")
        for paper in papers[:limit]:
            title = (paper.get("title") or "Untitled").replace("[", "(").replace("]", ")")
            venue = paper.get("venue") or "preprint"
            published = paper.get("published") or ""
            authors = paper.get("authors") or ""
            suffix = f" — {authors}" if authors else ""
            lines.append(
                f"- **[{title}]({paper.get('url')})**{suffix}  \n"
                f"  *{venue}*, {published} · relevance {paper.get('score', 0)} · "
                f"`{paper.get('source', '?')}`"
            )
    lines += ["", END]
    return "\n".join(lines)


def update_readme(block: str) -> None:
    text = README_PATH.read_text(encoding="utf-8")
    if START not in text or END not in text:
        raise SystemExit(f"README.md is missing the {START} / {END} markers")
    head, _, rest = text.partition(START)
    _, _, tail = rest.partition(END)
    README_PATH.write_text(f"{head}{block}{tail}", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--since-days", type=int, default=7, help="Look-back window (default: 7).")
    parser.add_argument("--limit", type=int, default=20, help="Max records per source.")
    parser.add_argument("--dry-run", action="store_true", help="Print candidates, change nothing.")
    args = parser.parse_args()

    now = datetime.now(timezone.utc)
    stamp = now.astimezone(timezone(timedelta(hours=9))).strftime("%Y-%m-%d %H:%M KST")
    errors = []
    incoming: list[dict[str, Any]] = []
    for name, fetcher in (("preprints", fetch_preprints), ("pubmed", fetch_pubmed)):
        try:
            found = fetcher(args.since_days, args.limit)
            print(f"{name}: {len(found)} candidates")
            incoming.extend(found)
        except (urllib.error.URLError, TimeoutError, ValueError, json.JSONDecodeError) as exc:
            errors.append(f"{name}: {exc}")
            print(f"warning: {name} failed: {exc}", file=sys.stderr)

    if len(errors) == 2:
        print("error: every source failed; leaving files untouched", file=sys.stderr)
        return 1

    existing = load_existing()
    merged = merge(existing.get("papers", []), incoming)
    new_count = len(merged) - len(existing.get("papers", []))
    print(f"{new_count} new candidate(s), {len(merged)} kept in data/papers.json")

    block = render_block(merged, stamp)
    if args.dry_run:
        print(block)
        return 0

    DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    DATA_PATH.write_text(
        json.dumps({"generated_at": now.isoformat(), "papers": merged}, ensure_ascii=False, indent=2)
        + "\n",
        encoding="utf-8",
    )
    MARKDOWN_PATH.write_text(block + "\n", encoding="utf-8")
    update_readme(block)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
