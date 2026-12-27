import csv
import html
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from html.parser import HTMLParser


ROOT = os.path.abspath(os.path.dirname(__file__))
README = os.path.join(ROOT, "README_Awesome-AQA.md")
USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36"
)


def clean_filename(value, max_len=150):
    value = re.sub(r"[\\/:*?\"<>|]", "_", value)
    value = re.sub(r"\s+", " ", value).strip()
    value = value.rstrip(". ")
    return value[:max_len].rstrip(". ")


def request(url, timeout=35):
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "text/html,application/pdf,application/xhtml+xml,*/*",
        },
    )
    return urllib.request.urlopen(req, timeout=timeout)


def read_url(url, timeout=35):
    with request(url, timeout=timeout) as resp:
        data = resp.read()
        final_url = resp.geturl()
        content_type = resp.headers.get("Content-Type", "")
    return data, final_url, content_type


class PdfLinkParser(HTMLParser):
    def __init__(self, base_url):
        super().__init__()
        self.base_url = base_url
        self.meta_pdf_urls = []
        self.link_pdf_urls = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "meta":
            key = (attrs.get("name") or attrs.get("property") or "").lower()
            content = attrs.get("content")
            if content and key in {
                "citation_pdf_url",
                "bepress_citation_pdf_url",
                "eprints.document_url",
                "dc.identifier",
            }:
                if ".pdf" in content.lower() or "/pdf" in content.lower():
                    self.meta_pdf_urls.append(urllib.parse.urljoin(self.base_url, html.unescape(content)))
        if tag in {"a", "link"}:
            href = attrs.get("href")
            if not href:
                return
            href_l = href.lower()
            text = " ".join(
                [
                    attrs.get("type", ""),
                    attrs.get("rel", "") if isinstance(attrs.get("rel"), str) else "",
                    attrs.get("title", ""),
                    attrs.get("aria-label", ""),
                ]
            ).lower()
            if ".pdf" in href_l or "/pdf" in href_l or "download" in href_l or "epdf" in href_l:
                self.link_pdf_urls.append(urllib.parse.urljoin(self.base_url, html.unescape(href)))


def parse_pdf_links(page_bytes, base_url):
    parser = PdfLinkParser(base_url)
    try:
        parser.feed(page_bytes.decode("utf-8", errors="ignore"))
    except Exception:
        return []
    seen = set()
    urls = []
    for url in parser.meta_pdf_urls + parser.link_pdf_urls:
        if url not in seen:
            urls.append(url)
            seen.add(url)
    return urls


def normalize_arxiv(url):
    parsed = urllib.parse.urlparse(url)
    path = parsed.path
    if "arxiv.org" not in parsed.netloc:
        return url
    arxiv_id = path.split("/")[-1]
    if path.startswith("/abs/"):
        return f"https://arxiv.org/pdf/{arxiv_id}.pdf"
    if path.startswith("/pdf/") and not arxiv_id.endswith(".pdf"):
        return f"{url}.pdf"
    return url


def candidate_urls(url):
    if not url:
        return []
    url = normalize_arxiv(url)
    parsed = urllib.parse.urlparse(url)
    netloc = parsed.netloc.lower()
    path = parsed.path
    urls = [url]

    doi = None
    if "doi.org" in netloc:
        doi = path.lstrip("/")
    elif "/doi/" in path:
        doi = path.split("/doi/", 1)[1].lstrip("/")
        doi = re.sub(r"^(abs|full|abstract|epdf|pdf)/", "", doi)
    if doi:
        doi = urllib.parse.unquote(doi)
        if doi.startswith("10.1109/"):
            m = re.search(r"(\d{7,9})$", doi)
            if m:
                urls.append(f"https://ieeexplore.ieee.org/stamp/stamp.jsp?tp=&arnumber={m.group(1)}")
        if doi.startswith("10.1145/"):
            urls.append(f"https://dl.acm.org/doi/pdf/{doi}")
        if doi.startswith("10.1007/"):
            urls.append(f"https://link.springer.com/content/pdf/{doi}.pdf")
        if doi.startswith("10.1016/"):
            urls.append(url)
        if doi.startswith("10.1049/"):
            urls.append(f"https://ietresearch.onlinelibrary.wiley.com/doi/epdf/{doi}")

    m = re.search(r"ieeexplore\.ieee\.org/(?:abstract/)?document/(\d+)", url)
    if m:
        urls.insert(0, f"https://ieeexplore.ieee.org/stamp/stamp.jsp?tp=&arnumber={m.group(1)}")
    if "ojs.aaai.org" in netloc and "/article/view/" in path:
        article_id = path.rstrip("/").split("/")[-1]
        urls.append(f"https://ojs.aaai.org/index.php/AAAI/article/download/{article_id}")
    if "mdpi.com" in netloc and not path.endswith("/pdf"):
        urls.append(url.rstrip("/") + "/pdf")
    if "sciencedirect.com" in netloc and "/science/article/pii/" in path:
        pii = path.rstrip("/").split("/")[-1]
        urls.append(f"https://www.sciencedirect.com/science/article/pii/{pii}/pdfft")
    if "dl.acm.org" in netloc and "/doi/" in path and "/doi/pdf/" not in path:
        urls.append(url.replace("/doi/abs/", "/doi/pdf/").replace("/doi/", "/doi/pdf/"))
    if "link.springer.com/article/" in url:
        doi = url.split("/article/", 1)[1]
        urls.append(f"https://link.springer.com/content/pdf/{doi}.pdf")
    if "ietresearch.onlinelibrary.wiley.com/doi/full/" in url:
        urls.append(url.replace("/doi/full/", "/doi/epdf/"))

    seen = []
    for item in urls:
        if item not in seen:
            seen.append(item)
    return seen


def is_pdf(data, content_type):
    head = data[:2048].lstrip()
    return head.startswith(b"%PDF") or "application/pdf" in content_type.lower()


def download_pdf(url, out_path):
    tried = []
    expanded = []
    for first_url in candidate_urls(url):
        if first_url not in expanded:
            expanded.append(first_url)
    for cand in list(expanded):
        try:
            data, final_url, content_type = read_url(cand)
            tried.append((cand, final_url, content_type, len(data), "fetched"))
            if is_pdf(data, content_type):
                with open(out_path, "wb") as f:
                    f.write(data)
                return "downloaded", final_url, tried
            for linked in parse_pdf_links(data, final_url):
                if linked not in expanded:
                    expanded.append(linked)
        except Exception as exc:
            tried.append((cand, "", "", 0, f"{type(exc).__name__}: {exc}"))
        time.sleep(0.6)
    return "failed", "", tried


def parse_rows():
    text = open(README, encoding="utf-8").read().splitlines()
    rows = []
    in_reference = False
    for line in text:
        if line.startswith("## Reference list"):
            in_reference = True
            continue
        if in_reference and line.startswith("## "):
            break
        if not in_reference or not line.startswith("| ![](https://img.shields.io/badge/"):
            continue
        badge = re.search(r"/badge/([^-]+)-", line)
        if not badge:
            continue
        label = urllib.parse.unquote(badge.group(1)).replace("%20", " ")
        m = re.search(r"^(.*?)\s+(20\d{2})$", label)
        if not m:
            continue
        venue, year = m.group(1), m.group(2)
        if year not in {"2025", "2026"}:
            continue
        cells = line.strip().strip("|").split("|")
        title_cell = cells[1].strip()
        link = re.search(r"\[([^\]]+)\]\(([^)]+)\)", title_cell)
        if link:
            title, url = link.group(1), link.group(2)
        else:
            title = re.split(r"\s+\(", title_cell, 1)[0].strip()
            url = ""
        rows.append({"year": year, "venue": venue, "title": title, "url": url})
    return rows


def main():
    rows = parse_rows()
    manifest_path = os.path.join(ROOT, "download_manifest.csv")
    trial_path = os.path.join(ROOT, "download_attempts.csv")
    os.makedirs(os.path.join(ROOT, "2025"), exist_ok=True)
    os.makedirs(os.path.join(ROOT, "2026"), exist_ok=True)

    with open(manifest_path, "w", newline="", encoding="utf-8-sig") as mf, open(
        trial_path, "w", newline="", encoding="utf-8-sig"
    ) as tf:
        manifest = csv.DictWriter(
            mf,
            fieldnames=["year", "venue", "title", "source_url", "status", "pdf_url", "file", "note"],
        )
        trials = csv.DictWriter(
            tf,
            fieldnames=["year", "venue", "title", "candidate_url", "final_url", "content_type", "bytes", "result"],
        )
        manifest.writeheader()
        trials.writeheader()

        for idx, row in enumerate(rows, start=1):
            filename = clean_filename(f"{row['venue']}_{row['title']}") + ".pdf"
            out_path = os.path.join(ROOT, row["year"], filename)
            rel_path = os.path.relpath(out_path, ROOT)
            if not row["url"]:
                status, pdf_url, tried = "no_source_url", "", []
                note = "No linked paper URL in README row"
            elif os.path.exists(out_path) and os.path.getsize(out_path) > 1024:
                status, pdf_url, tried = "exists", "", []
                note = "Already present"
            else:
                print(f"[{idx}/{len(rows)}] {row['year']} {row['venue']} - {row['title']}", flush=True)
                status, pdf_url, tried = download_pdf(row["url"], out_path)
                note = "" if status == "downloaded" else "No valid PDF found or accessible"
                if status != "downloaded" and os.path.exists(out_path):
                    os.remove(out_path)
            for cand, final, ctype, size, result in tried:
                trials.writerow(
                    {
                        "year": row["year"],
                        "venue": row["venue"],
                        "title": row["title"],
                        "candidate_url": cand,
                        "final_url": final,
                        "content_type": ctype,
                        "bytes": size,
                        "result": result,
                    }
                )
            manifest.writerow(
                {
                    "year": row["year"],
                    "venue": row["venue"],
                    "title": row["title"],
                    "source_url": row["url"],
                    "status": status,
                    "pdf_url": pdf_url,
                    "file": rel_path if status in {"downloaded", "exists"} else "",
                    "note": note,
                }
            )
    print(f"Parsed {len(rows)} rows")
    print(f"Wrote {manifest_path}")
    print(f"Wrote {trial_path}")


if __name__ == "__main__":
    main()



