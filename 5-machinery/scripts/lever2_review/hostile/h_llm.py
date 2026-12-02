"""llm-direct integrity: tree validity and whether a sentence's words spell its own # text line."""
import re, sys
from collections import Counter
from h_common import *
from h_tree import check_sentence

LD = REPO / "data/parses/llm-direct"


def read_conllu(text):
    sents, cur, meta = [], [], {}
    for ln in text.splitlines():
        if not ln.strip():
            if cur:
                sents.append((meta, cur))
            cur, meta = [], {}
            continue
        if ln.startswith("#"):
            m = re.match(r"#\s*(\S+)\s*=\s*(.*)", ln)
            if m:
                meta[m.group(1)] = m.group(2)
            continue
        cur.append(ln.split("\t"))
    if cur:
        sents.append((meta, cur))
    return sents


def surface_of(rows):
    out, skip_to = [], 0
    for r in rows:
        if "." in r[0]:
            continue
        if "-" in r[0]:
            a, b = map(int, r[0].split("-")); out.append(r[1]); skip_to = b; continue
        if int(r[0]) <= skip_to:
            continue
        out.append(r[1])
    return out


def squash(s):
    s = s.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    return re.sub(r"\s+", "", s)


def assess(meta, rows):
    words = [r for r in rows if r[0].isdigit()]
    tree = []
    for r in words:
        try:
            tree.append([int(r[0]), int(r[6]), r[7]])
        except ValueError:
            tree.append([int(r[0]), -1, r[7]])
    tags = check_sentence(tree)
    txt_ok = squash(meta.get("text", "")) == squash("".join(surface_of(rows)))
    return tags, txt_ok


# planted cases
good = read_conllu("# text = He went.\n1\tHe\the\tPRON\t_\t_\t2\tnsubj\t_\t_\n2\twent\tgo\tVERB\t_\t_\t0\troot\t_\t_\n3\t.\t.\tPUNCT\t_\t_\t2\tpunct\t_\t_\n")
assert assess(*good[0]) == (set(), True)
badtxt = read_conllu("# text = He went.\n1\tShe\tshe\tPRON\t_\t_\t2\tnsubj\t_\t_\n2\twent\tgo\tVERB\t_\t_\t0\troot\t_\t_\n3\t.\t.\tPUNCT\t_\t_\t2\tpunct\t_\t_\n")
assert assess(*badtxt[0])[1] is False
dup = read_conllu("# text = a b\n1\ta\ta\tX\t_\t_\t0\troot\t_\t_\n1\tb\tb\tX\t_\t_\t1\tdep\t_\t_\n")
assert "dup_ids" in assess(*dup[0])[0]
print("llm self-tests passed")

ALL = Counter(); TAGS = Counter()
print(f"{'book':16}{'sents':>6}{'text!=words':>12}{'bad-tree':>9}")
for b in BOOKS:
    p = LD / f"{b}.conllu"
    ss = read_conllu(p.read_text(encoding="utf-8"))
    nbad = ntxt = 0; tg = Counter()
    for meta, rows in ss:
        tags, ok = assess(meta, rows)
        if tags - {"contiguous_multiroot", "interleaved"} or tags:
            nbad += bool(tags); tg.update(tags)
        ntxt += not ok
    ALL["sents"] += len(ss); ALL["txt"] += ntxt; ALL["bad"] += nbad; TAGS.update(tg)
    print(f"{b:16}{len(ss):6}{ntxt:12}{nbad:9}  {dict(tg)}")
print(f"{'ALL':16}{ALL['sents']:6}{ALL['txt']:12}{ALL['bad']:9}  {dict(TAGS)}")
