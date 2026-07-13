"""
Pulls DOL OFLC's quarterly LCA (Labor Condition Application) Disclosure
Data files — free, public, official H-1B/H-1B1/E-3 certification records.

Access note: dol.gov's file host (www.dol.gov/sites/dolgov/files/...) sits
behind Akamai bot protection that returns 403 to requests carrying a
spoofed browser User-Agent (verified via repeated curl tests — every
attempt with a Chrome-style User-Agent string was blocked). Counter-
intuitively, plain/default requests (Python's `requests` default UA, or
curl with no -A flag at all) are let through without issue — this was
confirmed reproducibly across multiple fiscal years/quarters. So: this
fetcher deliberately does NOT set a custom User-Agent.

URL pattern (confirmed working):
  https://www.dol.gov/sites/dolgov/files/ETA/oflc/pdfs/LCA_Disclosure_Data_FY{year}_Q{quarter}.xlsx

Pulls the last ~4 fiscal years of quarterly files, skipping any quarter
that 404s (not yet published, or a naming variant not covered here).
"""
from pathlib import Path

import requests

RAW_DIR = Path(__file__).resolve().parent.parent / "data" / "raw"
URL_TMPL = "https://www.dol.gov/sites/dolgov/files/ETA/oflc/pdfs/LCA_Disclosure_Data_FY{year}_Q{quarter}.xlsx"

# Deliberately NOT spoofing a browser User-Agent (see module docstring).
HEADERS = {}

FISCAL_YEARS = [2022, 2023, 2024, 2025, 2026]
QUARTERS = [1, 2, 3, 4]


def main():
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    fetched = []
    for year in FISCAL_YEARS:
        for q in QUARTERS:
            url = URL_TMPL.format(year=year, quarter=q)
            dest = RAW_DIR / f"lca_FY{year}_Q{q}.xlsx"
            try:
                resp = requests.get(url, headers=HEADERS, timeout=60, stream=True)
            except requests.exceptions.RequestException as e:
                print(f"  FY{year} Q{q}: request failed ({e.__class__.__name__}), skipping")
                continue
            if resp.status_code == 404:
                print(f"  FY{year} Q{q}: not published (404), skipping")
                continue
            if resp.status_code != 200:
                print(f"  FY{year} Q{q}: HTTP {resp.status_code}, skipping")
                continue
            with open(dest, "wb") as f:
                for chunk in resp.iter_content(chunk_size=1 << 20):
                    f.write(chunk)
            size_mb = dest.stat().st_size / (1024 * 1024)
            print(f"  FY{year} Q{q}: downloaded ({size_mb:.1f} MB)")
            fetched.append((year, q, dest))

    print(f"\nFetched {len(fetched)} quarterly files.")
    for year, q, path in fetched:
        print(f"  {path.name}")


if __name__ == "__main__":
    main()
