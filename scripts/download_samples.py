#!/usr/bin/env python3
"""Download public SEC EDGAR credit agreement exhibits for demo/testing.

These are real credit agreements and amendments filed as exhibits.
All documents are public and freely available from the SEC.

Usage:
    python scripts/download_samples.py
"""

import os
import time
import urllib.request

SAMPLE_DIR = os.path.join(os.path.dirname(__file__), "..", "sample_docs")

# SEC requires User-Agent with company name + email (no parentheses wrapper)
HEADERS = {
    "User-Agent": "AmendmentImpactAnalyzer research@example.com",
    "Accept-Encoding": "identity",
}

EXHIBITS = [
    # Pair A: Jacobs Solutions — base + amendment
    {
        "filename": "jacobs_base_credit_agreement.html",
        "url": "https://www.sec.gov/Archives/edgar/data/52988/000005298819000014/secondarcreditagreement.htm",
        "description": "Jacobs Solutions - Second Amended and Restated Credit Agreement (Mar 2019)",
    },
    {
        "filename": "jacobs_first_amendment.html",
        "url": "https://www.sec.gov/Archives/edgar/data/52988/000119312520321536/d76488dex101.htm",
        "description": "Jacobs Solutions - First Amendment (Dec 2020)",
    },
    # Pair B: Brady Corporation — base + amendment
    {
        "filename": "brady_base_credit_agreement.html",
        "url": "https://www.sec.gov/Archives/edgar/data/746598/000074659819000121/exhibit101creditagreement-.htm",
        "description": "Brady Corporation - Credit Agreement (Aug 2019)",
    },
    {
        "filename": "brady_first_amendment.html",
        "url": "https://www.sec.gov/Archives/edgar/data/746598/000074659821000203/exhibit101creditagreementa.htm",
        "description": "Brady Corporation - First Amendment (Dec 2021)",
    },
    # Pair C: Dayforce (Ceridian) — base + amendment
    {
        "filename": "dayforce_base_credit_agreement.html",
        "url": "https://www.sec.gov/Archives/edgar/data/1725057/000095017024023418/day-ex10_1.htm",
        "description": "Dayforce - Credit Agreement (Feb 2024)",
    },
    {
        "filename": "dayforce_first_amendment.html",
        "url": "https://www.sec.gov/Archives/edgar/data/1725057/000119312525026652/d857804dex101.htm",
        "description": "Dayforce - First Amendment (Feb 2025)",
    },
    # Pair D: Delta Air Lines — base + amendment
    {
        "filename": "delta_base_credit_agreement.html",
        "url": "https://www.sec.gov/Archives/edgar/data/27904/000002790418000016/dal6302018ex101.htm",
        "description": "Delta Air Lines - Credit Agreement (Jun 2018)",
    },
    {
        "filename": "delta_amendment.html",
        "url": "https://www.sec.gov/Archives/edgar/data/27904/000002790422000003/dal12312021ex101c.htm",
        "description": "Delta Air Lines - Amendment (Dec 2021)",
    },
]


def download_file(url: str, filepath: str, description: str) -> bool:
    """Download a single file from SEC EDGAR."""
    if os.path.exists(filepath):
        print(f"  [SKIP] {os.path.basename(filepath)} already exists")
        return True

    print(f"  Downloading: {description}")
    print(f"    URL: {url}")

    try:
        req = urllib.request.Request(url, headers=HEADERS)
        with urllib.request.urlopen(req, timeout=30) as response:
            data = response.read()
            with open(filepath, "wb") as f:
                f.write(data)
        print(f"    Saved: {os.path.basename(filepath)} ({len(data):,} bytes)")
        return True
    except Exception as e:
        print(f"    ERROR: {e}")
        print(f"    You can manually download from: {url}")
        return False


def main():
    os.makedirs(SAMPLE_DIR, exist_ok=True)
    print(f"Downloading sample SEC EDGAR exhibits to {os.path.abspath(SAMPLE_DIR)}/\n")

    success_count = 0
    for exhibit in EXHIBITS:
        filepath = os.path.join(SAMPLE_DIR, exhibit["filename"])
        if download_file(exhibit["url"], filepath, exhibit["description"]):
            success_count += 1
        # Respect SEC rate limits
        time.sleep(1.0)

    print(f"\nDone. {success_count}/{len(EXHIBITS)} files downloaded.")
    print(f"Files are in: {os.path.abspath(SAMPLE_DIR)}/")
    print("\nTo compare a pair, start the backend and frontend, then upload:")
    print("  Base:      sample_docs/jacobs_base_credit_agreement.html")
    print("  Amendment: sample_docs/jacobs_first_amendment.html")


if __name__ == "__main__":
    main()
