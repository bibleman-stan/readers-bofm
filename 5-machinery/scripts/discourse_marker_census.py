"""Census of discourse/interjection words in the deployed BoFM text and live parse.
Read-only. Usage: python -I 5-machinery/scripts/discourse_marker_census.py <repo_root>
Produces the counts table in 1-method/discourse-word-table.md (2026-11-30).

Per marker:
  initial  = first content word on its line (only other leader words before it)
  mid      = real content on BOTH sides within the line
  dangling = last content word on its line (only leaders/punctuation after it)
Parse: what the parser attaches the marker to -
  clause = a verb (the marker opens its own statement)
  phrase = a noun/pronoun/adjective/number (the marker amplifies a phrase)
"""
import re, sys, glob, os
from collections import Counter, defaultdict

root = sys.argv[1]
MARKERS = ["yea", "behold", "lo", "verily", "nay", "amen", "o", "wo", "now", "even"]
LEADERS = {"and", "or", "but", "nor", "yet", "yea", "behold", "lo", "now", "for",
           "wherefore", "therefore", "even", "o", "verily"}
WORD = re.compile(r"[A-Za-z']+")

pos = defaultdict(Counter)
dangling_eg = defaultdict(list)
for f in sorted(glob.glob(os.path.join(root, "data/text-files/v5-published/*-v5.txt"))):
    book = os.path.basename(f).split("-")[1]
    ref = None
    for line in open(f, encoding="utf-8"):
        s = line.strip()
        if not s:
            continue
        if re.fullmatch(r"\d+:\d+", s):
            ref = s
            continue
        words = [w.lower() for w in WORD.findall(s)]
        for i, w in enumerate(words):
            if w not in MARKERS:
                continue
            # 'now'/'even' are only discourse uses when after punctuation or line-start
            if w in ("now", "even"):
                m = list(re.finditer(r"\b%s\b" % w, s, re.I))
                k = sum(1 for x in words[:i] if x == w)
                if k >= len(m):
                    continue
                pre = s[: m[k].start()].rstrip()
                if pre and pre[-1] not in ",;:(" and not pre.lower().endswith(("and", "yea")):
                    continue
            before = [x for x in words[:i] if x not in LEADERS]
            after = [x for x in words[i + 1:] if x not in LEADERS]
            if not before:
                pos[w]["initial"] += 1
            elif not after:
                pos[w]["dangling"] += 1
                if len(dangling_eg[w]) < 2:
                    dangling_eg[w].append(f"{book} {ref}: ...{s[-60:]}")
            else:
                pos[w]["mid"] += 1

head = defaultdict(Counter)
CLAUSE, PHRASE = {"VERB", "AUX"}, {"NOUN", "PROPN", "PRON", "NUM", "ADJ", "DET"}
for f in glob.glob(os.path.join(root, "data/parses/v0-cache-conllu/*.conllu")):
    sent = []
    def flush():
        ids = {t[0]: t for t in sent}
        for t in sent:
            w = t[1].lower()
            if w not in MARKERS or w in ("now", "even"):
                continue
            if t[7] not in ("discourse", "advmod", "vocative", "cc") and t[3] != "INTJ":
                continue
            h = ids.get(t[6])
            up = h[3] if h else "ROOT"
            head[w]["clause" if up in CLAUSE else "phrase" if up in PHRASE else "other"] += 1
    for line in open(f, encoding="utf-8"):
        line = line.rstrip("\n")
        if not line:
            flush(); sent = []
        elif not line.startswith("#"):
            c = line.split("\t")
            if len(c) == 10 and c[0].isdigit():
                sent.append(c)
    flush()

print(f"{'marker':8s} {'initial':>8s} {'mid':>6s} {'dangling':>9s}   parse: {'clause':>6s} {'phrase':>6s} {'other':>6s}")
for w in MARKERS:
    p, h = pos[w], head[w]
    print(f"{w:8s} {p['initial']:8d} {p['mid']:6d} {p['dangling']:9d}   "
          f"       {h['clause']:6d} {h['phrase']:6d} {h['other']:6d}")
print("\nDANGLING EXAMPLES:")
for w in MARKERS:
    for e in dangling_eg[w]:
        print(f"  [{w}] {e}")
