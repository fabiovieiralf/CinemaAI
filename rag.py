import numpy as np
import config

_index = None


def embed(text):
    response = config.client.embeddings.create(
        model=config.EMBED_MODEL,
        input=text
    )
    return np.array(response.data[0].embedding)


def build_index():
    global _index
    _index = []

    for path in sorted(config.DOCS_DIR.glob("*.md")):
        content = path.read_text()
        _index.append({
            "source": path.name,
            "content": content,
            "embedding": embed(content)
        })

    return _index


def search_policies(query, top_k=2):
    global _index

    if _index is None:
        build_index()

    query_vector = embed(query)
    results = []

    for document in _index:
        vector = document["embedding"]

        similarity = float(
            np.dot(query_vector, vector) /
            (np.linalg.norm(query_vector) *
             np.linalg.norm(vector))
        )

        results.append({
            "source": document["source"],
            "content": document["content"],
            "similarity": round(similarity, 4)
        })

    results.sort(
        key=lambda item: item["similarity"],
        reverse=True
    )

    return results[:top_k]


if __name__ == "__main__":
    documents = build_index()
    print(f"Indexed {len(documents)} documents.")

    for result in search_policies("What is the refund policy?"):
        print(result["source"], result["similarity"])
        print(result["content"])
