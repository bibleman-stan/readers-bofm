"""Why do llm-direct 3nephi / mormon align badly? Print sentence-text heads and locate order breaks."""
import re, sys
from common import REPO, load_book, UPOS, FORM, START
for book in ("mormon", "3nephi"):
    texts = [ln[9:] for ln in (REPO / "data/parses/llm-direct" / f"{book}.conllu").read_text(encoding="utf-8").splitlines() if ln.startswith("# text = ")]
    ids = [ln for ln in (REPO / "data/parses/llm-direct" / f"{book}.conllu").read_text(encoding="utf-8").splitlines() if ln.startswith("# sent_id")]
    print(book, "llm-direct sentences:", len(texts), "first sent_ids:", ids[:3], "last:", ids[-2:])
    W = load_book("WORK", book)
    keys = sorted(W, key=lambda k: tuple(int(x) for x in k.split(":")))
    vtext = {k: " ".join(t[FORM] for s in W[k] for t in s if t[UPOS] != "PUNCT") for k in keys}
    norm = lambda s: re.sub(r"[^a-z0-9 ]", "", s.lower())
    allw = {k: norm(v) for k, v in vtext.items()}
    # for each llm sentence find the verse containing its first 6 words
    last = None
    seq = []
    for i, t in enumerate(texts):
        w = " ".join(norm(t).split()[:6])
        hit = next((k for k in keys if w and w in allw[k]), None)
        seq.append(hit)
    # report order breaks
    def keynum(k): return tuple(int(x) for x in k.split(":")) if k else None
    breaks = []
    prev = None
    for i, k in enumerate(seq):
        if k and prev and keynum(k) < keynum(prev):
            breaks.append((i, prev, k))
        if k: prev = k
    print("  first 5 sentence->verse:", seq[:5], " order breaks:", breaks[:12], "n=", len(breaks))
    covered = {k for k in seq if k}
    missing = [k for k in keys if k not in covered]
    print("  verses with no llm sentence starting in them:", len(missing), missing[:30])
