"""Classes 2 + 3 of a53: when does a coordinated verb that SHARES its subject take its own line?
Stan (2026-12-01): find a better criterion from the method; his pins are one weight, not the
arbiter. For every shared-subject conj VERB site in the pinned verses, record the pin's
decision, the rules' decision and the method's features, then score candidate criteria.

Features (all from the parse):
  content   the member has its own complement or adjunct (the guard: m1 / m37 (c))
  register  HEIGHTENED / CONVERSATIONAL / NARRATIVE / DOUBT (boundary_matrix speech spans)
  run       members in the series (the verb's head and its conj siblings)
  shift     a new place or time inside the member (a time / place word, an obl of place)
  past      narrative past tense (bofm_decisions._past) on both verbs
  aux       the member shares an auxiliary / modal with the first verb ("may live and move")

Criteria (each requires `content` and no shared aux):
  A30      the current rule: past on both, and (an adjunct beyond the object or run >= 3)
  REG      heightened register
  RUN3     run >= 3
  SHIFT    a new place or time
  REG|RUN3, REG|SHIFT, REG|RUN3|SHIFT, A30|REG
Reported: agreement with the pins, sites changed vs the current rules, per register.
    PYTHONPATH=../atu-method .venv/Scripts/python.exe 5-machinery/scripts/series_criteria.py
"""
import io, json, re, sys, contextlib
from collections import Counter, defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(REPO / "5-machinery" / "scripts"))
import bofm_generate as g      # noqa: E402
import bofm_decisions as d     # noqa: E402
import boundary_matrix as bm   # noqa: E402

PINS = REPO / "data" / "text-files" / "v4-editorial" / "overrides.json"
PLACE_WORDS = {"land", "city", "wilderness", "house", "temple", "place", "mountain", "sea", "waters",
               "river", "valley", "tent", "tents", "prison", "camp", "borders"}
TIME_WORDS = {"day", "days", "night", "morning", "year", "years", "time", "then", "after", "when"}


def al(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())


def kids(t, by):
    return [x for x in by.values() if x.head and int(x.head) == int(t.id)]


def features(t, by):
    head = by.get(int(t.head))
    ks = kids(t, by)
    rels = [(x.deprel or "").split(":")[0] for x in ks]
    content = any(r in ("obj", "iobj", "obl", "ccomp", "xcomp", "advcl", "advmod") for r in rels)
    more = any(r in ("obl", "advcl", "ccomp", "xcomp", "iobj") for r in rels)
    sibs = [x for x in kids(head, by) if (x.deprel or "").split(":")[0] == "conj" and x.upos == "VERB"]
    run = len(sibs) + 1
    sub_words = {(x.form or "").lower() for x in by.values() if x.head and int(x.head) == int(t.id)} | \
                {(x.form or "").lower() for x in by.values() if x.head and by.get(int(x.head)) in ks}
    shift = bool(sub_words & PLACE_WORDS) or bool(sub_words & TIME_WORDS)
    head_aux = any((x.deprel or "").startswith("aux") for x in kids(head, by))
    own_aux = any((x.deprel or "").startswith("aux") for x in ks)
    shared_aux = head_aux and not own_aux
    past = d._past(head, by) and d._past(t, by)
    return {"content": content, "more": more, "run": run, "shift": shift, "aux": shared_aux, "past": past}


CRITERIA = {
    "A30 (current)": lambda f, reg: f["past"] and (f["more"] or f["run"] >= 3),
    "REG": lambda f, reg: reg == "HEIGHTENED",
    "RUN3": lambda f, reg: f["run"] >= 3,
    "SHIFT": lambda f, reg: f["shift"],
    "REG|RUN3": lambda f, reg: reg == "HEIGHTENED" or f["run"] >= 3,
    "REG|SHIFT": lambda f, reg: reg == "HEIGHTENED" or f["shift"],
    "REG|RUN3|SHIFT": lambda f, reg: reg == "HEIGHTENED" or f["run"] >= 3 or f["shift"],
    "A30|REG": lambda f, reg: (f["past"] and (f["more"] or f["run"] >= 3)) or reg == "HEIGHTENED",
    "A30|REG|SHIFT": lambda f, reg: (f["past"] and (f["more"] or f["run"] >= 3)) or reg == "HEIGHTENED" or f["shift"],
    "A30 no-past": lambda f, reg: f["more"] or f["run"] >= 3,
    "A30|REG*PAR": lambda f, reg: (f["past"] and (f["more"] or f["run"] >= 3)) or
                                  (reg == "HEIGHTENED" and (f["obj_pair"] or f["run"] >= 3)),
}


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    pins = json.loads(PINS.read_text(encoding="utf-8"))
    sites = []
    cache = {}
    for key, L in pins.items():
        book, cv = key.rsplit(" ", 1); c, v = map(int, cv.split(":"))
        if book not in cache:
            with contextlib.redirect_stderr(io.StringIO()):
                try:
                    cache[book] = (g.read_v0(book), g.parse_book(book))
                except Exception:
                    cache[book] = None
        if not cache[book] or (c, v) not in cache[book][1]:
            continue
        v0, parsed = cache[book]
        sents = parsed[(c, v)]
        if al(" ".join(L)) != al(v0[(c, v)]):
            continue
        with contextlib.redirect_stderr(io.StringIO()):
            rules = g.verse_atu_lines(v0[(c, v)], sents)
        P, R = bm.breaks(L), bm.breaks(rules)
        reg = bm._spans(book).get((c, v), ("DOUBT", []))[0]
        toks = [t for s in sents for t in s]
        off, pos = {}, 0
        for t in toks:
            off[id(t)] = pos; pos += len(al(t.form or ""))
        for s in sents:
            by = {int(x.id): x for x in s}
            for t in s:
                if (t.deprel or "").split(":")[0] != "conj" or t.upos != "VERB":
                    continue
                head = by.get(int(t.head)) if t.head else None
                if head is None or head.upos not in ("VERB", "AUX") or int(head.id) > int(t.id):
                    continue
                if any((x.deprel or "").split(":")[0] in ("nsubj", "csubj", "expl") for x in kids(t, by)):
                    continue                                   # own subject: not this question
                ids, front = {int(t.id)}, [t]
                while front:
                    nxt = [x for x in s if x.head and int(x.head) in {int(f.id) for f in front} and int(x.id) not in ids]
                    ids |= {int(x.id) for x in nxt}; front = nxt
                start = min(i for i in ids if al(by[i].form or ""))
                p = off[id(by[start])]
                if p == 0:
                    continue
                f = features(t, by)
                f["obj_pair"] = any((x.deprel or "").split(":")[0] == "obj" for x in kids(t, by)) and \
                    any((x.deprel or "").split(":")[0] == "obj" for x in kids(head, by))
                hids = sorted(i for i in by if int(head.id) <= i < start)
                sites.append({"ref": key, "pin": p in P, "rules": p in R, "reg": reg, **f,
                              "first": " ".join(by[i].form for i in hids)[-60:],
                              "member": " ".join(by[i].form for i in sorted(ids) if i >= start)[:70]})
    print(f"shared-subject member sites in pinned verses: {len(sites)}; pin breaks {sum(x['pin'] for x in sites)}; "
          f"rules break {sum(x['rules'] for x in sites)}")
    print("register:", Counter(x["reg"] for x in sites))
    print(f"{'criterion':<18} agree-with-pins  breaks  changed-vs-rules   agree by register (H / N / C / D)")
    for name, fn in CRITERIA.items():
        dec = [bool(x["content"] and not x["aux"] and fn(x, x["reg"])) for x in sites]
        agree = sum(1 for x, dd in zip(sites, dec) if dd == x["pin"]) / len(sites)
        changed = sum(1 for x, dd in zip(sites, dec) if dd != x["rules"])
        byreg = []
        for r in ("HEIGHTENED", "NARRATIVE", "CONVERSATIONAL", "DOUBT"):
            sub = [(x, dd) for x, dd in zip(sites, dec) if x["reg"] == r]
            byreg.append(f"{sum(1 for x, dd in sub if dd == x['pin']) / len(sub):.0%}" if sub else "-")
        print(f"{name:<18} {agree:>8.1%}  {sum(dec):>8}  {changed:>10}        {' / '.join(byreg)}")
    Path(REPO / "private" / "series-sites.json").write_text(json.dumps(sites), encoding="utf-8")


if __name__ == "__main__":
    main()
