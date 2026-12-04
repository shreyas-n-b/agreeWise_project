"""FAISS-backed retriever over the official DPDP and GDPR provision corpus."""

from __future__ import annotations

import hashlib
import json
import os
from functools import lru_cache
from pathlib import Path

import faiss
import numpy as np
from dotenv import load_dotenv

from src.common.llm import get_embeddings
from src.common.schema import Provision

PROJECT_ROOT = Path(__file__).resolve().parents[2]
PROVISIONS_PATH = PROJECT_ROOT / "data" / "law_corpus" / "provisions.json"
INDEX_DIR = PROJECT_ROOT / ".cache" / "law_index"


def _embed(texts: list[str], task_type: str) -> np.ndarray:
    """Embed texts in batches of at most 50 and return L2-normalized float32 vectors."""
    if not texts:
        return np.empty((0, 0), dtype=np.float32)
    vectors = get_embeddings().embed_documents(texts, batch_size=50, task_type=task_type)
    arr = np.asarray(vectors, dtype=np.float32)
    faiss.normalize_L2(arr)
    return arr


@lru_cache(maxsize=1)
def _load_index() -> tuple[faiss.IndexFlatIP, list[Provision]]:
    """Load or build and disk-cache the FAISS index and aligned Provision list."""
    provisions_bytes = PROVISIONS_PATH.read_bytes()
    provisions = [Provision(**rec) for rec in json.loads(provisions_bytes.decode("utf-8"))]
    by_id = {p.id: p for p in provisions}

    load_dotenv(PROJECT_ROOT / ".env", override=False)
    embed_model = (os.getenv("LLM_EMBED_MODEL") or "").strip()
    if not embed_model:
        raise ValueError("Missing required environment variable: LLM_EMBED_MODEL")
    fingerprint = hashlib.sha256(provisions_bytes + embed_model.encode("utf-8")).hexdigest()

    index_path = INDEX_DIR / "index.faiss"
    meta_path = INDEX_DIR / "meta.json"
    if index_path.exists() and meta_path.exists():
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
        if meta.get("fingerprint") == fingerprint and len(meta.get("ids", [])) == len(provisions):
            ordered = [by_id[pid] for pid in meta["ids"] if pid in by_id]
            if len(ordered) == len(provisions):
                return faiss.read_index(str(index_path)), ordered

    docs = [f"{p.law} {p.id}: {p.heading}\n{p.text}" for p in provisions]
    vecs = _embed(docs, "RETRIEVAL_DOCUMENT")
    index = faiss.IndexFlatIP(vecs.shape[1])
    index.add(vecs)

    INDEX_DIR.mkdir(parents=True, exist_ok=True)
    faiss.write_index(index, str(index_path))
    meta_path.write_text(
        json.dumps({"fingerprint": fingerprint, "ids": [p.id for p in provisions]}, indent=2) + "\n",
        encoding="utf-8",
    )
    return index, provisions


def retrieve(queries: list[str], k: int = 4) -> list[list[Provision]]:
    """Retrieve up to k provisions per query (balanced DPDP and GDPR) in rank order."""
    if not queries:
        return []
    index, provisions = _load_index()
    q_vecs = _embed(queries, "RETRIEVAL_QUERY")
    search_k = len(provisions)
    _, indices = index.search(q_vecs, search_k)

    dpdp_quota = k // 2
    gdpr_quota = k - dpdp_quota
    results: list[list[Provision]] = []
    for row in indices:
        dpdp_count = 0
        gdpr_count = 0
        selected: list[Provision] = []
        for idx in row:
            if not (0 <= idx < len(provisions)):
                continue
            prov = provisions[idx]
            if prov.id.startswith("DPDP") and dpdp_count < dpdp_quota:
                selected.append(prov)
                dpdp_count += 1
            elif prov.id.startswith("GDPR") and gdpr_count < gdpr_quota:
                selected.append(prov)
                gdpr_count += 1
            if len(selected) == k:
                break
        results.append(selected)
    return results
