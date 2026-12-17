"""Embed every chunk and store it in Elasticsearch."""
import json
from pathlib import Path

from elasticsearch import Elasticsearch, helpers
from sentence_transformers import SentenceTransformer
from tqdm import tqdm

CHUNKS_FILE = Path("data/processed/chunks.jsonl")
INDEX = "financerag_chunks"
MODEL_NAME = "BAAI/bge-small-en-v1.5"
BATCH = 64

MAPPING = {
    "properties": {
        "text": {"type": "text"},
        "doc_name": {"type": "keyword"},
        "page_num": {"type": "integer"},
        "type": {"type": "keyword"},
        "session_id": {"type": "keyword"},
        "embedding": {"type": "dense_vector", "dims": 384, "index": True, "similarity": "cosine"},
    }
}


def batches(path, size):
    batch = []
    with path.open() as f:
        for line in f:
            batch.append(json.loads(line))
            if len(batch) == size:
                yield batch
                batch = []
    if batch:
        yield batch


def main():
    es = Elasticsearch("http://localhost:9200")
    model = SentenceTransformer(MODEL_NAME)

    if es.indices.exists(index=INDEX):
        es.indices.delete(index=INDEX)
    es.indices.create(index=INDEX, mappings=MAPPING)

    total = 0
    for batch in tqdm(batches(CHUNKS_FILE, BATCH), desc="Embedding + indexing"):
        vectors = model.encode([c["text"] for c in batch], normalize_embeddings=True)
        actions = [
            {
                "_index": INDEX,
                "_id": c["id"],
                "_source": {**c, "session_id": "public", "embedding": v.tolist()},
            }
            for c, v in zip(batch, vectors)
        ]
        helpers.bulk(es, actions)
        total += len(actions)

    es.indices.refresh(index=INDEX)
    print(f"Indexed {total} chunks into '{INDEX}'")


if __name__ == "__main__":
    main()