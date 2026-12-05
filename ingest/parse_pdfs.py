"""Read every PDF page by page: text + tables + page number."""

# bringing in the tools: 
import json
from pathlib import Path # working with file paths

import fitz  # PyMuPDF: open and read PDFs
from tqdm import tqdm # for progress bars


PDF_DIR = Path("data/raw/pdfs") # where the PDFs are stored
OUT_FILE = Path("data/processed/pages.jsonl") # where the output will be saved (JSON Lines format)


def main():
    OUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    pdfs = sorted(PDF_DIR.glob("*.pdf"))

    total_pages = pages_with_tables = empty_pages = 0

    with OUT_FILE.open("w") as out:
        for pdf_path in tqdm(pdfs, desc="Reading PDFs"):
            doc_name = pdf_path.stem
            with fitz.open(pdf_path) as doc:
                for page_num, page in enumerate(doc):
                    text = page.get_text().strip()

                    tables = []
                    try:
                        for table in page.find_tables().tables:
                            tables.append(table.to_markdown())
                    except Exception:
                        pass

                    if not text:
                        empty_pages += 1
                    if tables:
                        pages_with_tables += 1
                    total_pages += 1

                    record = {
                        "id": f"{doc_name}_p{page_num}",
                        "doc_name": doc_name,
                        "page_num": page_num,
                        "text": text,
                        "tables": tables,
                    }
                    out.write(json.dumps(record) + "\n")

    print(f"Documents: {len(pdfs)} | pages: {total_pages}")
    print(f"Pages with tables: {pages_with_tables} | empty pages (likely scanned): {empty_pages}")


if __name__ == "__main__":
    main()