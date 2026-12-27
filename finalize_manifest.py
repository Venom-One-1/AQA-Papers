import csv
import os
import re

import download_aqa_papers as base


ROOT = os.path.abspath(os.path.dirname(__file__))
IN_MANIFEST = os.path.join(ROOT, "download_manifest.csv")
OUT_MANIFEST = os.path.join(ROOT, "download_manifest_final.csv")


MANUAL_PDF_URLS = {
    "DanceFix: An Exploration in Group Dance Neatness Assessment through Fixing Abnormal Challenges of Human Pose": "https://ojs.aaai.org/index.php/AAAI/article/view/32959/35114",
    "Towards Cross-View Multimodality Action Quality Assessment for Traditional Chinese Medicine Physical Therapy": "https://hubertshum.com/publications/tnsre2026acupuncture/files/tnsre2026acupuncture.pdf",
    "Enhancing Long-Term Action Quality Assessment: A Dual-Modality Dataset and Causal Cross-Modal Framework for Trampoline Gymnastics": "https://mdpi-res.com/d_attachment/sensors/sensors-25-05824/article_deploy/sensors-25-05824.pdf",
    "I3D-AE-LSTM: A 2-Stream Autoencoder for Action Quality Assessment Using A Newly Created Cricket Batsman Video Dataset": "https://openaccess.thecvf.com/content/WACV2025/papers/Moodley_I3D-AE-LSTM_A_2-Stream_Autoencoder_for_Action_Quality_Assessment_using_a_WACV_2025_paper.pdf",
}


def is_valid_pdf(path):
    try:
        with open(path, "rb") as f:
            return f.read(5) == b"%PDF-"
    except OSError:
        return False


def filename_for(row):
    return base.clean_filename(f"{row['venue']}_{row['title']}") + ".pdf"


def find_pdf(row):
    expected = os.path.join(ROOT, row["year"], filename_for(row))
    if is_valid_pdf(expected):
        return expected
    title_words = re.sub(r"[^a-z0-9]+", " ", row["title"].lower()).split()
    title_words = [w for w in title_words if len(w) > 3][:5]
    year_dir = os.path.join(ROOT, row["year"])
    for name in os.listdir(year_dir):
        path = os.path.join(year_dir, name)
        if not name.lower().endswith(".pdf") or not is_valid_pdf(path):
            continue
        name_l = name.lower()
        if all(w in name_l for w in title_words[:3]):
            return path
    return ""


def failure_note(row):
    if not row["source_url"]:
        return "No linked paper URL in Reference list"
    url = row["source_url"].lower()
    if any(host in url for host in ["ieeexplore.ieee.org", "doi.org/10.1109"]):
        return "IEEE page returned HTML/access page instead of PDF"
    if any(host in url for host in ["dl.acm.org", "doi.org/10.1145"]):
        return "ACM page returned 403 or no direct PDF"
    if any(host in url for host in ["sciencedirect.com", "doi.org/10.1016"]):
        return "ScienceDirect page blocked automated PDF download or no open PDF found"
    if any(host in url for host in ["springer.com", "doi.org/10.1007"]):
        return "Springer returned HTML challenge page instead of PDF"
    if "wiley.com" in url or "doi.org/10.1049" in url:
        return "Wiley/IET returned 403 for PDF endpoints"
    if "researchgate.net" in url:
        return "ResearchGate page did not expose a direct downloadable PDF"
    return "No valid public PDF found by automated checks"


def main():
    rows = list(csv.DictReader(open(IN_MANIFEST, newline="", encoding="utf-8-sig")))
    for row in rows:
        path = find_pdf(row)
        if path:
            row["status"] = "downloaded"
            row["file"] = os.path.relpath(path, ROOT)
            row["pdf_url"] = MANUAL_PDF_URLS.get(row["title"], row["pdf_url"] or row["source_url"])
            row["note"] = ""
        elif row["status"] == "no_source_url":
            row["note"] = failure_note(row)
        else:
            row["status"] = "failed"
            row["file"] = ""
            row["note"] = failure_note(row)
    with open(OUT_MANIFEST, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {OUT_MANIFEST}")


if __name__ == "__main__":
    main()
