"""Download every FinanceBench PDF that the questions refer to."""
import json
import time
from pathlib import Path

import requests
from datasets import load_dataset
from tqdm import tqdm

PDF_URL = "https://github.com/patronus-ai/financebench/raw/main/pdfs/{}.pdf"
RAW_DIR = Path("data/raw")
PDF_DIR = RAW_DIR / "pdfs"


def main():
    PDF_DIR.mkdir(parents=True, exist_ok=True)

    ds = load_dataset("PatronusAI/financebench", split="train")
    doc_names = sorted(set(ds["doc_name"]))
    print(f"Questions: {len(ds)} | unique documents: {len(doc_names)}")

    failed = {}
    for name in tqdm(doc_names, desc="Downloading"):
        out = PDF_DIR / f"{name}.pdf"
        if out.exists():
            continue

        try:
            resp = requests.get(PDF_URL.format(name), timeout=120)
        except requests.RequestException as exc:
            failed[name] = str(exc)
            continue

        if resp.status_code != 200 or not resp.content.startswith(b"%PDF"):
            failed[name] = f"status {resp.status_code}"
            continue

        out.write_bytes(resp.content)
        time.sleep(0.2)

    (RAW_DIR / "failed_downloads.json").write_text(json.dumps(failed, indent=2))
    print(f"Done. Failed: {len(failed)}")


if __name__ == "__main__":
    main()