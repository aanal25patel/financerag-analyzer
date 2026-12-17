"""Ask a question and see which chunks the search finds."""
import sys

from elasticsearch import Elasticsearch
from sentence_transformers import SentenceTransformer

INDEX = "financerag_chunks"
MODEL_NAME = "BAAI/bge-small-en-v1.5"
QUERY_PREFIX = "Represent this sentence for searching relevant passages: "


def search(question, k=5):
    es = Elasticsearch("http://localhost:9200")
    model = SentenceTransformer(MODEL_NAME)

    vector = model.encode(QUERY_PREFIX + question, normalize_embeddings=True)

    result = es.search(
        index=INDEX,
        knn={"field": "embedding", "query_vector": vector.tolist(), "k": k, "num_candidates": 100},
        source=["doc_name", "page_num", "type", "text"],
    )
    return result["hits"]["hits"]


if __name__ == "__main__":
    question = " ".join(sys.argv[1:])
    for rank, hit in enumerate(search(question), start=1):
        src = hit["_source"]
        print(f"\n#{rank}  score={hit['_score']:.3f}  {src['doc_name']}  page {src['page_num']}  ({src['type']})")
        print(src["text"][:300], "...")

        