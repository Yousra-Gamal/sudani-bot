"""Loads the BGE-M3 embedder and the BGE reranker."""
import torch
from sentence_transformers import SentenceTransformer
from transformers import AutoModelForSequenceClassification, AutoTokenizer

from .config import DEVICE, EMB_MODEL, RERANK_MODEL


embedder = SentenceTransformer(EMB_MODEL, device=DEVICE)
embedder.max_seq_length = 512
if DEVICE == "cuda":
    embedder.half()

def embed(texts, bs=32):
    return embedder.encode(list(texts), batch_size=bs, normalize_embeddings=True,
                           show_progress_bar=False).astype("float32")

rr_tok = AutoTokenizer.from_pretrained(RERANK_MODEL)
rr_model = AutoModelForSequenceClassification.from_pretrained(
    RERANK_MODEL, dtype=torch.float16 if DEVICE == "cuda" else torch.float32).to(DEVICE).eval()

@torch.no_grad()
def rerank(query, docs, bs=8):
    out = []
    for i in range(0, len(docs), bs):
        part = docs[i:i + bs]
        enc = rr_tok([query] * len(part), part, padding=True, truncation=True,
                     max_length=512, return_tensors="pt").to(DEVICE)
        out += torch.sigmoid(rr_model(**enc).logits.view(-1).float()).cpu().tolist()
    return out
