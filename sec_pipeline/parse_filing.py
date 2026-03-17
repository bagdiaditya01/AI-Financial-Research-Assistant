from bs4 import BeautifulSoup


def parse_filing(file_path: str) -> str:
    with open(file_path, "rb") as f:
        raw = f.read()

    # SEC documents can contain mixed/invalid utf-8 bytes; ignore decoding errors.
    html = raw.decode("utf-8", errors="ignore")
    soup = BeautifulSoup(html, "html.parser")
    return soup.get_text()

