import requests


def get_filings(cik: str) -> list[dict]:
    url = f"https://data.sec.gov/submissions/CIK{cik}.json"
    headers = {"User-Agent": "AI-Financial-Research-Assistant (contact: you@example.com)"}

    data = requests.get(url, headers=headers, timeout=30).json()
    filings = data["filings"]["recent"]

    results: list[dict] = []
    for form, accession, document in zip(
        filings["form"],
        filings["accessionNumber"],
        filings["primaryDocument"],
    ):
        if form in ["10-K", "10-Q"]:
            results.append({"form": form, "accession": accession, "document": document})
    return results

