"""
Step 3a - RAG: index the runbooks and retrieve the most relevant sections.

- Splits each runbook into sections (Symptoms, Likely causes, Diagnosis, ...)
- Embeds each section with a free local model (sentence-transformers)
- Stores the vectors in a local Chroma database (chroma_db/)

Build the index:   python rag.py
Then test a query: python rag.py "disk is almost full on the log partition"
"""

import os
import sys
import glob
import chromadb

RUNBOOK_DIR = "runbooks"
DB_DIR = "chroma_db"
COLLECTION = "runbooks"
EMBED_MODEL = "all-MiniLM-L6-v2"  # small, free, runs on a normal laptop CPU

_embedder = None


def get_embedder():
    """Load the embedding model once and reuse it."""
    global _embedder
    if _embedder is None:
        from sentence_transformers import SentenceTransformer
        _embedder = SentenceTransformer(EMBED_MODEL)
    return _embedder


def embed(texts):
    return get_embedder().encode(texts, normalize_embeddings=True).tolist()


def chunk_runbook(path):
    """Split a runbook into one chunk per '## ' section.
    Every chunk keeps the runbook title, so it still makes sense on its own."""
    text = open(path, encoding="utf-8").read()
    lines = text.splitlines()
    title = lines[0].lstrip("# ").strip()
    header = "\n".join(lines[:2])  # title + alert type line

    chunks, current, section = [], [], "Overview"
    for line in lines[2:]:
        if line.startswith("## "):
            if current:
                chunks.append((section, "\n".join(current).strip()))
            section, current = line[3:].strip(), []
        else:
            current.append(line)
    if current:
        chunks.append((section, "\n".join(current).strip()))

    doc_id = os.path.basename(path).split("_")[0]  # e.g. RB-003
    return [{
        "id": f"{doc_id}-{i}",
        "text": f"{header}\nSection: {sec}\n{body}",
        "metadata": {"runbook_id": doc_id, "title": title, "section": sec},
    } for i, (sec, body) in enumerate(chunks) if body]


def get_collection():
    client = chromadb.PersistentClient(path=DB_DIR)
    return client.get_or_create_collection(COLLECTION, metadata={"hnsw:space": "cosine"})


def build_index():
    client = chromadb.PersistentClient(path=DB_DIR)
    if COLLECTION in [c.name for c in client.list_collections()]:
        client.delete_collection(COLLECTION)  # rebuild from scratch
    col = client.create_collection(COLLECTION, metadata={"hnsw:space": "cosine"})

    chunks = []
    for path in sorted(glob.glob(os.path.join(RUNBOOK_DIR, "*.md"))):
        chunks.extend(chunk_runbook(path))

    col.add(ids=[c["id"] for c in chunks],
            documents=[c["text"] for c in chunks],
            metadatas=[c["metadata"] for c in chunks],
            embeddings=embed([c["text"] for c in chunks]))
    print(f"Indexed {len(chunks)} chunks from {RUNBOOK_DIR}/")


def retrieve(query, k=4):
    """Return the k most similar runbook sections for a query."""
    res = get_collection().query(query_embeddings=embed([query]), n_results=k)
    return [{
        "text": doc,
        "runbook_id": meta["runbook_id"],
        "title": meta["title"],
        "section": meta["section"],
        "score": round(1 - dist, 3),  # cosine similarity
    } for doc, meta, dist in zip(res["documents"][0], res["metadatas"][0],
                                 res["distances"][0])]


if __name__ == "__main__":
    if len(sys.argv) > 1:
        for hit in retrieve(" ".join(sys.argv[1:])):
            print(f"[{hit['score']}] {hit['runbook_id']} - {hit['title']} ({hit['section']})")
    else:
        build_index()
