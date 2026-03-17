import requests


def get_cik(ticker: str) -> str | None:
    url = "https://www.sec.gov/files/company_tickers.json"
    headers = {"User-Agent": "AI-Financial-Research-Assistant (contact: you@example.com)"}

    data = requests.get(url, headers=headers, timeout=30).json()
    for company in data.values():
        if company["ticker"].lower() == ticker.lower():
            return str(company["cik_str"]).zfill(10)
    return None

