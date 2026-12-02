"""Show where the llm-direct token stream diverges from the live stream (mormon)."""
import re, sys
from common import REPO, load_book, UPOS, FORM, START
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
book = sys.argv[1]
W = load_book("WORK", book)
a = [norm(t[FORM]) for k in sorted(W, key=lambda k: tuple(int(x) for x in k.split(":"))) for t in sorted((t for s in W[k] for t in s), key=lambda t: t[START]) if t[UPOS] != "PUNCT" and norm(t[FORM])]
b = []
for ln in (REPO / "data/parses/llm-direct" / f"{book}.conllu").read_text(encoding="utf-8").splitlines():
    c = ln.split("\t")
    if len(c) >= 8 and c[0].isdigit() and c[3] != "PUNCT" and norm(c[1]):
        b.append(norm(c[1]))
i = 0
while i < min(len(a), len(b)) and a[i] == b[i]:
    i += 1
print("first divergence at word", i)
print(" live:", " ".join(a[i - 8:i + 30]))
print(" llm :", " ".join(b[i - 8:i + 30]))
from collections import Counter
ca, cb = Counter(a), Counter(b)
print("word-count differences (live - llm), top:", [(w, ca[w] - cb[w]) for w, _ in (ca - cb).most_common(12)])
print("word-count differences (llm - live), top:", [(w, cb[w] - ca[w]) for w, _ in (cb - ca).most_common(12)])
