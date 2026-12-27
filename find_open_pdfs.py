import csv
import json
import os
import re
import time
import urllib.parse
from difflib import SequenceMatcher

import download_aqa_papers as base


ROOT = os.path.abspath(os.path.dirname(__file__))
MANIFEST = os.path.join(ROOT, "download_manifest.csv")
OUT_MANIFEST = os.path.join(ROOT, "download_manifest_openalex.csv")


def norm_title(value):
    return re.sub(r"[^a-z0-9]+", " ", value.lower()).strip()


def similarity(a, b):
    return SequenceMatcher(None, norm_title(a), norm_title(b)).ratio()


def openalex_candidates(title):
    url = "https://api.openalex.org/works?per-page=5&search=" + urllib.parse.quote(title)
    data, _, _ = base.read_url(url, timeout=35)
    payload = json.loads(data.decode("utf-8"))
    urls = []
    for work in payload.get("results", []):
        if similarity(title, work.get("title") or "") < 0.74:
            continue
        locs = []
        if work.get("primary_location"):
            locs.append(work["primary_location"])
        locs.extend(work.get("locations") or [])
        for loc in locs:
            if not loc:
                continue
            pdf_url = loc.get("pdf_url")
            landing_url = loc.get("landing_page_url")
            if pdf_url and pdf_url not in urls:
                urls.append(pdf_url)
            if landing_url and landing_url not in urls:
                urls.append(landing_url)
    return urls


def main():
    with open(MANIFEST, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))

    for row in rows:
        if row["status"] in {"downloaded", "exists"}:
            continue
        filename = base.clean_filename(f"{row['venue']}_{row['title']}") + ".pdf"
        out_path = os.path.join(ROOT, row["year"], filename)
        rel_path = os.path.relpath(out_path, ROOT)
        print(f"Searching OpenAlex: {row['year']} {row['venue']} - {row['title']}", flush=True)
        try:
            candidates = openalex_candidates(row["title"])
        except Exception as exc:
            row["note"] = f"OpenAlex error: {type(exc).__name__}: {exc}"
            continue
        for cand in candidates:
            status, pdf_url, _ = base.download_pdf(cand, out_path)
            if status == "downloaded":
                row["status"] = "downloaded_openalex"
                row["pdf_url"] = pdf_url
                row["file"] = rel_path
                row["note"] = "Found via OpenAlex"
                break
        if row["status"] not in {"downloaded_openalex", "downloaded", "exists"}:
            row["note"] = row.get("note") or "No valid OpenAlex PDF found"
        time.sleep(0.8)

    with open(OUT_MANIFEST, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {OUT_MANIFEST}")


if __name__ == "__main__":
    main()
