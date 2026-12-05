"""Cut every page into small overlapping chunks; tables stay whole."""
import json
from pathlib import Path

from tqdm import tqdm

IN_FILE = Path("data/processed/pages.jsonl")
OUT_FILE = Path("data/processed/chunks.jsonl")
CHUNK_WORDS = 300
OVERLAP_WORDS = 50


def split_words(text, size, overlap):
    words = text.split()
    step = size - overlap
    return [" ".join(words[i:i + size]) for i in range(0, len(words), step) if words[i:i + size]]


def main():
    n_pages = n_text = n_table = 0
    with IN_FILE.open() as f, OUT_FILE.open("w") as out:
        for line in tqdm(f, desc="Chunking"):
            page = json.loads(line)
            n_pages += 1
            base = {"doc_name": page["doc_name"], "page_num": page["page_num"]}

            for i, piece in enumerate(split_words(page["text"], CHUNK_WORDS, OVERLAP_WORDS)):
                chunk = {**base, "id": f'{page["id"]}_t{i}', "type": "text", "text": piece}
                out.write(json.dumps(chunk) + "\n")
                n_text += 1

            for i, table in enumerate(page["tables"]):
                chunk = {**base, "id": f'{page["id"]}_tab{i}', "type": "table", "text": table}
                out.write(json.dumps(chunk) + "\n")
                n_table += 1

    print(f"Pages: {n_pages} | text chunks: {n_text} | table chunks: {n_table}")


if __name__ == "__main__":
    main()