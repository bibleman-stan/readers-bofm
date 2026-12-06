"""Census of lines that end on a preposition (FW-BAR-LINEEND, atu-method/1-method/framework.md l.74): every break inside
a verse whose line's last word is an ADP, or an ADV / PART / SCONJ spelled like a preposition or particle, with how the
live parse hangs it and whether the word has an object of its own before the break.

    PYTHONPATH=../atu-method .venv/Scripts/python.exe 5-machinery/scripts/lineend_prep_census.py <lines_dir> [<label>]
        [--md out.md] [--switch]

<lines_dir> holds the book files (*-2020-sb-v5.txt): data/text-files/v5-published, or a seam_sim band folder
(<out>/oral, <out>/silent). --switch also prints what SEAM_LINEEND_PREP's test (seam_sim.lineend_prep_reason) says.

Classes (read from the tree, never from punctuation):
  OBJ_LATER_CASE  case / mark, its head (the object) after the break  - SEAM_LINE_END's l.73 test already bars it
  STRANDED        case / mark, its head before the break               - "ornamented with;" ends its clause: free
  OWN_OBJ         any other deprel, with a word of its own before the break
  PRT             compound:prt - a verb particle ("rose up")             - free
  NO_OBJ          ADP, no case / mark / compound:prt, nothing of its own before the break
                  RNR: the next line opens with a coordinator and a member conjoined to the word's head - the SHAPE of
                  right-node raising ("come at / and were partaking of the fruit"); a shared object only where --switch
                  marks BAR (a particle or a stranded passive has the shape and no shared object); OTHER: the rest
  ADV_FORM        tagged ADV / PART / SCONJ but spelled like a preposition - listed for reading, not barred
"""
import sys, io, re, contextlib
from collections import Counter
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.stdout.reconfigure(encoding="utf-8")
import seam_sim as ss, bofm_generate as g  # noqa: E402

KEYS = {"01": "1nephi", "02": "2nephi", "03": "jacob", "04": "enos", "05": "jarom", "06": "omni", "07": "words-of-mormon",
        "08": "mosiah", "09": "alma", "10": "helaman", "11": "3nephi", "12": "4nephi", "13": "mormon", "14": "ether",
        "15": "moroni"}
NAMES = {"1nephi": "1 Ne", "2nephi": "2 Ne", "jacob": "Jacob", "enos": "Enos", "jarom": "Jarom", "omni": "Omni",
         "words-of-mormon": "W of M", "mosiah": "Mosiah", "alma": "Alma", "helaman": "Hel", "3nephi": "3 Ne",
         "4nephi": "4 Ne", "mormon": "Mormon", "ether": "Ether", "moroni": "Moroni"}
PREP_FORMS = ss.PREPOSITIONS | {"up", "down", "forth", "out", "away", "off", "back", "abroad", "aside", "along", "around",
                                "round", "across", "behind", "beyond", "within", "without", "near", "past", "thereof",
                                "therein", "thereto", "beneath", "above", "below", "between", "throughout", "upon"}


def verses(path):
    out, ref = {}, None
    for ln in Path(path).read_text(encoding="utf-8").splitlines():
        s = ln.strip()
        if re.fullmatch(r"\d+:\d+", s):
            ref = s; out[ref] = []
        elif ref and s:
            out[ref].append(s)
    return out


def classify(prev, rest, by_of):
    c1 = [x for x in prev if x.upos != "PUNCT"]
    c2 = [x for x in rest if x.upos != "PUNCT"]
    if not c1 or not c2:
        return None
    x, nxt = c1[-1], c2[0]
    f = (x.form or "").lower()
    if not (x.upos == "ADP" or (x.upos in ("ADV", "PART", "SCONJ") and f in PREP_FORMS)):
        return None
    if f == "to" and x.upos == "PART":
        return None                                   # the infinitive "to": its own class (l.73), not a preposition
    bx, kx = by_of(x)
    if bx is None or bx.get(int(x.id)) is not x:
        return None
    same = by_of(nxt)[0] is bx
    bpos = int(nxt.id) if same else 10 ** 6
    rel = (x.deprel or "").split(":")[0]
    h = int(x.head) if x.head and int(x.head) in bx else None
    own = [c for c in kx.get(int(x.id), []) if bx[c].upos != "PUNCT"]
    if x.upos != "ADP":
        cls = "ADV_FORM"
    elif rel in ("case", "mark"):
        cls = "OBJ_LATER_CASE" if (h is not None and h >= bpos) else "STRANDED"
    elif (x.deprel or "") == "compound:prt":
        cls = "PRT"
    elif any(c < bpos for c in own):
        cls = "OWN_OBJ"
    else:
        cls = "NO_OBJ"
    sub = ""
    if cls in ("NO_OBJ", "ADV_FORM", "PRT"):
        conj_after = h is not None and any((bx[c].deprel or "").split(":")[0] == "conj" and c >= bpos for c in kx.get(h, []))
        sub = "RNR" if same and nxt.upos == "CCONJ" and conj_after else ("sentence-end" if not same else "OTHER")
    return dict(form=x.form, upos=x.upos, deprel=x.deprel, head=(bx[h].form if h else "root"),
                own=[bx[c].form for c in own], cls=cls, sub=sub, same=same, x=x, nxt=nxt)


def tokens_scan():
    """--tokens: every ADP in the live parse, with a break planted right after it - where SEAM_LINEEND_PREP's test would
    bar a line end, wherever the engine might put one (its whole potential reach, line breaks or not)"""
    hits = []
    for bk in KEYS.values():
        with contextlib.redirect_stderr(io.StringIO()):
            p = g.parse_book(bk)
        ss.apply_a61(bk, p)
        for cv, sents in p.items():
            by_of = ss._by_of_factory(sents)
            for s in sents:
                for n, x in enumerate(s):
                    if x.upos != "ADP" or n + 1 >= len(s):
                        continue
                    r = ss.lineend_prep_reason(s[:n + 1], s[n + 1:], by_of)
                    # beyond SEAM_LINE_END's own l.73 test (which already bars a case / mark ADP with its head after the
                    # break, unless punctuation follows it): only what the new test adds is listed
                    if r and not ss.line_end_reason(s[:n + 1], s[n + 1:], by_of):
                        words = [t.form for t in s]
                        hits.append(f"- {NAMES[bk]} {cv[0]}:{cv[1]} {x.form} {x.deprel} :: "
                                    f"{' '.join(words[max(0, n - 7):n + 1])} / {' '.join(words[n + 1:n + 8])}  [{r[:60]}]")
    print(f"## SEAM_LINEEND_PREP potential reach: {len(hits)} ADP tokens the test bars after\n")
    print("\n".join(hits))


def main():
    if "--tokens" in sys.argv:
        return tokens_scan()
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    d = Path(a[0]); label = a[1] if len(a) > 1 else d.name
    md = sys.argv[sys.argv.index("--md") + 1] if "--md" in sys.argv else None
    sw = "--switch" in sys.argv
    rows = []
    for fp in sorted(d.glob("*.txt")):
        bk = KEYS.get(fp.name.split("-")[0])
        if not bk:
            continue
        with contextlib.redirect_stderr(io.StringIO()):
            p = g.parse_book(bk)
        ss.apply_a61(bk, p)
        for ref, lines in verses(fp).items():
            cv = tuple(int(n) for n in ref.split(":"))
            if len(lines) < 2 or cv not in p:
                continue
            sents = p[cv]
            ss.CURRENT_VERSE = f"{bk} {ref}"
            v = ss.Verse(lines, sents)
            by_of = ss._by_of_factory(sents)
            total = len(ss.al(" ".join(lines)))
            acc = 0
            for k, ln in enumerate(lines[:-1]):
                acc += len(ss.al(ln))
                prev, rest = v.toks(acc - len(ss.al(ln)), acc), v.toks(acc, total)
                r = classify(prev, rest, by_of)
                if not r:
                    continue
                r["ref"] = f"{NAMES[bk]} {ref}"; r["key"] = f"{bk} {ref}"
                r["at"] = f"{ln[-45:]} / {lines[k + 1][:40]}"
                if sw:
                    r["bar"] = bool(ss.lineend_prep_reason(prev, rest, by_of))
                rows.append(r)
    cnt = Counter((r["cls"], r["sub"]) for r in rows)
    out = [f"## {label}: {len(rows)} line ends on a preposition-like word", ""]
    out += [f"- {c}{' / ' + s if s else ''}: {n}" for (c, s), n in sorted(cnt.items())]
    out.append("")
    for c in ("OBJ_LATER_CASE", "NO_OBJ", "OWN_OBJ", "PRT", "ADV_FORM", "STRANDED"):
        rs = [r for r in rows if r["cls"] == c]
        if not rs:
            continue
        out += [f"### {c} ({len(rs)})", ""]
        for r in sorted(rs, key=lambda r: (r["sub"], r["key"])):
            out.append(f"- {r['ref']} [{r['sub'] or '-'}] {r['form']} {r['upos']} {r['deprel']} > {r['head']}"
                       + (f" own={r['own']}" if r["own"] else "") + (f" BAR" if r.get("bar") else "")
                       + f" :: {r['at']}")
        out.append("")
    text = "\n".join(out)
    print(text)
    if md:
        Path(md).write_text(text + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
