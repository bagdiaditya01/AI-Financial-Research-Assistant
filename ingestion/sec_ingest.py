import argparse
from pathlib import Path

from sec_pipeline.download_filing import download_filing
from sec_pipeline.fetch_filings import get_filings
from sec_pipeline.get_cik import get_cik
from sec_pipeline.parse_filing import parse_filing


def ingest_filings(ticker: str, max_filings: int = 3) -> list[dict]:
    cik = get_cik(ticker)
    if not cik:
        raise ValueError(f"CIK not found for ticker: {ticker}")

    filings = get_filings(cik)[:max_filings]
    output_dir = Path("data/sec_filings/parsed")
    output_dir.mkdir(parents=True, exist_ok=True)

    records: list[dict] = []
    for filing in filings:
        raw_file_path = download_filing(cik, filing["accession"], filing["document"])
        text = parse_filing(raw_file_path)

        text_filename = f"{ticker.upper()}__{filing['form']}__{filing['accession']}.txt"
        text_path = output_dir / text_filename
        text_path.write_text(text, encoding="utf-8")

        records.append(
            {
                "ticker": ticker.upper(),
                "cik": cik,
                "form": filing["form"],
                "accession": filing["accession"],
                "source_document": filing["document"],
                "raw_file_path": raw_file_path,
                "parsed_text_path": str(text_path),
            }
        )
    return records


def main() -> None:
    parser = argparse.ArgumentParser(description="Ingest SEC filings and save parsed text.")
    parser.add_argument("--ticker", default="AAPL", help="Ticker symbol (example: AAPL)")
    parser.add_argument("--max-filings", type=int, default=3, help="Number of recent filings")
    args = parser.parse_args()

    results = ingest_filings(args.ticker, args.max_filings)
    print(f"Ingested {len(results)} filings for {args.ticker.upper()}")
    for item in results:
        print(item["parsed_text_path"])


if __name__ == "__main__":
    main()