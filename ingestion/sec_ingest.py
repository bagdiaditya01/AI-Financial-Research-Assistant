from sec_pipeline.get_cik import get_cik
from sec_pipeline.fetch_filings import get_filings
from sec_pipeline.download_filing import download_filing
from sec_pipeline.parse_filing import parse_filing

def main() -> None:
    ticker = "AAPL"

    cik = get_cik(ticker)
    if not cik:
        raise SystemExit(f"CIK not found for ticker: {ticker}")

    filings = get_filings(cik)

    for filing in filings[:2]:
        file_path = download_filing(cik, filing["accession"], filing["document"])
        text = parse_filing(file_path)
        print(text[:1000])

if __name__ == "__main__":
    main()