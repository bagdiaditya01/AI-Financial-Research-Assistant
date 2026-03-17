import os

import requests


def download_filing(cik: str, accession: str, document: str) -> str:
    accession_clean = accession.replace("-", "")
    url = f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{accession_clean}/{document}"
    headers = {"User-Agent": "AI-Financial-Research-Assistant (contact: you@example.com)"}

    response = requests.get(url, headers=headers, timeout=60)
    response.raise_for_status()

    os.makedirs("data/sec_filings", exist_ok=True)
    file_path = f"data/sec_filings/{document}"
    with open(file_path, "wb") as f:
        f.write(response.content)
    return file_path

