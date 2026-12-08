import hashlib
import json
import re

import faiss
import numpy as np

from config import EMBEDDING_MODEL, FAISS_PATH, GOOGLE_API_KEY, META_PATH


def _local_embed(text: str, dim: int = 256) -> list[float]:
    """Simple offline word-hash embedding, used when there is no Gemini key."""
    vec = [0.0] * dim
    for word in re.findall(r"[a-z]+", text.lower()):
        vec[int(hashlib.md5(word.encode()).hexdigest(), 16) % dim] += 1.0
    return vec


def _embed(texts: list[str], method: str) -> np.ndarray:
    if method == "gemini":
        from langchain_google_genai import GoogleGenerativeAIEmbeddings
        model = GoogleGenerativeAIEmbeddings(model=EMBEDDING_MODEL, google_api_key=GOOGLE_API_KEY)
        vectors = [model.embed_query(t) for t in texts]
    else:
        vectors = [_local_embed(t) for t in texts]
    arr = np.array(vectors, dtype="float32")
    faiss.normalize_L2(arr)
    return arr


def build_index(notes: list[dict]) -> str:
    method = "gemini" if GOOGLE_API_KEY else "local"
    vectors = _embed([n["text"] for n in notes], method)
    index = faiss.IndexFlatIP(vectors.shape[1])
    index.add(vectors)
    faiss.write_index(index, str(FAISS_PATH))
    META_PATH.write_text(json.dumps({"method": method, "notes": notes}, indent=2), encoding="utf-8")
    return method


def search_notes(query: str, region: str | None = None, k: int = 3) -> list[dict]:
    meta = json.loads(META_PATH.read_text(encoding="utf-8"))
    index = faiss.read_index(str(FAISS_PATH))
    _, ids = index.search(_embed([query], meta["method"]), len(meta["notes"]))
    hits = [meta["notes"][i] for i in ids[0] if i >= 0]
    if region:
        hits = [h for h in hits if h["region"].lower() == region.lower()]
    return hits[:k]