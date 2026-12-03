"""Size the Ether 1:43 class (atu-method, 2026-12-03): a TRAILING obl / advmod hung on a verb inside an
acl:relcl whose head noun sits in a comparison (case "than") or directly in a main-clause predicate, where
the published layout depends on that span (a break falls inside the relative or before the trailing
phrase). Calibration (m23): Ether 1:43 "upon all the face of the earth" must be found.
    PYTHONPATH=../atu-method python 5-machinery/scripts/relcl_tail_scan.py"""
import sys, io, re, contextlib
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import seam_sim as ss, seam_probe as sp, bofm_generate as g

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
rel = lambda t: (t.deprel or "").split(":")[0]
hits = []
CASES = {}


def verses_of(f):
    out, cur = {}, None
    for ln in f.read_text(encoding="utf-8").splitlines():
        x = ln.strip()
        if re.fullmatch(r"\d+:\d+", x):
            cur = tuple(int(y) for y in x.split(":")); out[cur] = []
        elif cur and x:
            out[cur].append(x)
    return out
for book in g.BOOKFILE:
    with contextlib.redirect_stderr(io.StringIO()):
        parsed, pub = g.parse_book(book), sp.published(book)
    ship = verses_of(Path("data/text-files/v5-published") / g._published_target(book).name)
    ss.apply_a61(book, parsed)
    for cv, sents in parsed.items():
        lines = pub.get(cv, [])
        for s in sents:
            by = {int(t.id): t for t in s if str(t.id).isdigit()}
            kids = {}
            for t in by.values():
                if t.head and t.head != "0":
                    kids.setdefault(int(t.head), []).append(int(t.id))
            for v, t in by.items():
                if t.deprel != "acl:relcl" or not t.head or int(t.head) not in by:
                    continue
                n = by[int(t.head)]
                comp = any((by[k].form or "").lower() == "than" for k in kids.get(int(n.id), []))
                main = n.head and int(n.head) in by and rel(by[int(n.head)]) == "root"
                if not (comp or main):
                    continue
                deps = sorted(k for k in kids.get(v, []) if rel(by[k]) in ("obl", "advmod") and k > v)
                if not deps:
                    continue
                tail = deps[-1]
                # its span: tail and its descendants; trailing = nothing of the relative's after it
                st, own = [tail], set()
                while st:
                    d = st.pop(); own.add(d); st += kids.get(d, [])
                if any(k > max(own) and by[k].upos != "PUNCT" and k in by for k in kids.get(v, [])):
                    continue
                first = min(own)
                words = [by[k].form for k in sorted(own) if by[k].upos != "PUNCT"]
                # layout: is a line break inside the relative, or directly before the trailing phrase?
                joined = " | ".join(lines)
                before = " ".join(x.form for x in s[:0])
                phrase = " ".join(words[:4])
                brk = any(ln.strip().lower().startswith(phrase.lower()) for ln in ship.get(cv, []))
                base = next((ln for ln in lines if phrase.lower() in ln.lower()), "")
                forced = len(re.findall(r"[A-Za-z']+", base)) > 25
                hits.append((book, cv, (by[first].form or ""), " ".join(words)[:60], brk, comp, forced))
                sent_i = sents.index(s)
                CASES[(book, cv, tail)] = {
                    "case": f"{book} {cv[0]}:{cv[1]}",
                    "text": " ".join(x.form for x in s if str(x.id).isdigit()),
                    "focus_words": [by[tail].form, t.form, n.form],
                    "question": (f"The phrase '{' '.join(words)}' has its head '{by[tail].form}' (id {tail}) attached as "
                                 f"{by[tail].deprel} to '{t.form}' (id {v}), the verb of a relative clause (acl:relcl) on "
                                 f"'{n.form}' (id {n.id}). Is that attachment right under UD v2, or does the phrase belong "
                                 f"to another head?"),
                    "tokens": [{"sent": sent_i, "id": int(x.id), "form": x.form, "lemma": x.lemma, "upos": x.upos,
                                "head": int(x.head or 0), "deprel": x.deprel} for x in s if str(x.id).isdigit()]}
cal = [h for h in hits if h[0] == "ether" and h[1] == (1, 43) and h[3].lower().startswith("upon all the face")]
assert cal, "calibration: Ether 1:43 'upon all the face of the earth' must be found"
dep = [h for h in hits if h[4]]
print(f"candidates (trailing obl/advmod on a relative's verb, head noun in a comparison or main predicate): {len(hits)}")
print(f"  of which the SHIPPED layout opens a line on the trailing phrase: {len(dep)}")
print(f"  of which the base line holding it is past 25 words (a forced split can fall in the span): {sum(h[6] for h in hits)}")
for h in dep:
    print(f"  {h[0]} {h[1][0]}:{h[1][1]} | {'comparison' if h[5] else 'main predicate'} | '{h[3]}'")
if "--cases" in sys.argv:          # a61's input for the layout-dependent cases (atu-method, 2026-12-03)
    import json
    out = Path(sys.argv[sys.argv.index("--cases") + 1])
    sel = [CASES[k] for k in CASES if any(h[0] == k[0] and h[1] == k[1] and h[4] for h in hits)]
    sel = [c for c in sel if any(c["case"] == f"{h[0]} {h[1][0]}:{h[1][1]}" and h[4] and h[3].split()[0] in c["question"] for h in hits)]
    out.write_text(json.dumps(sel, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"wrote {len(sel)} a61 cases -> {out}")
if "--watch" in sys.argv:          # the a61 watch set: past 25 words, not layout-dependent today
    w = [h for h in hits if h[6] and not h[4]]
    print(f"\na61 watch set ({len(w)}): long-line candidates not layout-dependent today")
    for h in w:
        print(f"  {h[0]} {h[1][0]}:{h[1][1]} | '{h[3]}'")
