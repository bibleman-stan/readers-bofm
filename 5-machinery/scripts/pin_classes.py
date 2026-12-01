"""Sort the pins by CLASS (Stan, 2026-12-01: pins are evidence, not authority; the method
decides each class). For every pinned verse, every boundary where the pin and the rules
disagree is described as the matrix sees it, then grouped:

  direction   PIN-BREAKS (the pin breaks, the rules join) / RULES-BREAK (the reverse)
  kind        what the clause opening there does (w26): PARATACTIC / ENHANCING /
              ELABORATING / EMBEDDED / NONE (no clause of its own: a phrase)
  opener      its first word after and / but / or (that, for, which, yea, because …)
  signals     D3 vantage, D4 parallel, D6 continuity (boundary_matrix definitions)

Writes 2-evidence/pin-classes-<date>.md: classes largest first, with examples.
    PYTHONPATH=../atu-method .venv/Scripts/python.exe 5-machinery/scripts/pin_classes.py
"""
import argparse, io, json, re, sys, contextlib
from collections import Counter, defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(REPO / "5-machinery" / "scripts"))
import bofm_generate as g      # noqa: E402
import boundary_matrix as bm   # noqa: E402

PINS = REPO / "data" / "text-files" / "v4-editorial" / "overrides.json"
SKIP = {"and", "but", "or", "nor"}


def al(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())


FAMILY = {"that": "that", "for": "reason", "because": "reason", "insomuch": "reason", "lest": "reason",
          "wherefore": "reason", "therefore": "reason", "which": "relative", "who": "relative",
          "whom": "relative", "whose": "relative", "yea": "marker", "behold": "marker", "even": "marker",
          "wo": "marker", "o": "marker", "when": "frame", "if": "frame", "as": "frame", "after": "frame",
          "until": "frame", "while": "frame", "save": "exception", "except": "exception",
          "saying": "speech", "said": "speech", "saith": "speech"}
SUBJECTS = {"i", "we", "ye", "you", "thou", "he", "she", "it", "they", "the", "a", "an", "this", "these", "there", "his", "their", "my", "our"}


def family(op, right):
    if op in FAMILY:
        return FAMILY[op]
    if op in SUBJECTS or (right[:1].isupper() and op not in FAMILY):
        return "own-subject"
    return "other"


LIGHT = {"them", "they", "he", "him", "those", "these", "all", "whosoever", "one", "ye", "you", "it", "that", "this"}


def law_cut(toks, ri, sent_of):
    """The hard bond a break at token ri would cut, or None. Laws, not weights: a restrictive
    relative from a light head; a preposition / determiner from its noun; a verb from its
    first that-complement; a bare member of a noun list (no verb of its own) from the list."""
    li = ri - 1
    while li >= 0 and not al(toks[li].form or ""):
        li -= 1
    if li < 0:
        return None
    L, R = toks[li], toks[ri]
    s = sent_of[id(R)]
    if sent_of[id(L)] is not s:
        return None
    by = {int(t.id): t for t in s}
    Lh = by.get(int(L.head)) if L.head else None
    if L.upos == "ADP" and (L.deprel or "") == "case" and Lh is not None and int(Lh.id) > int(L.id):
        return "preposition|noun"
    if (L.deprel or "").split(":")[0] in ("det", "amod", "nummod") and Lh is not None and int(Lh.id) > int(L.id):
        return "determiner|noun"
    rf = (R.form or "").lower()
    Rh = by.get(int(R.head)) if R.head else None
    if rf in ("that", "who", "which", "whom") and Rh is not None and "relcl" in (Rh.deprel or "")             and L.upos == "PRON" and (L.form or "").lower() in LIGHT:
        return "relative|head"
    purpose = Rh is not None and any(x.head and int(x.head) == int(Rh.id) and (x.deprel or "").startswith("aux")
                                     and (x.form or "").lower() in ("may", "might", "mayest", "mightest") for x in s)
    if rf == "that" and (R.deprel or "") == "mark" and Rh is not None and not purpose             and (Rh.deprel or "").split(":")[0] in ("ccomp", "csubj"):
        earlier = any((x.form or "").lower() == "that" and (x.deprel or "") == "mark" and int(x.id) < int(R.id)
                      and by.get(int(x.head)) is not None and by[int(x.head)].head == Rh.head for x in s)
        if not earlier:
            return "verb|first-that-complement"
    # a bare noun-list member: the clause/phrase opening here is a noun conjunct with no verb
    first = R if (R.deprel or "") != "cc" else next((x for x in s if int(x.id) > int(R.id) and al(x.form or "")
                                                    and (x.deprel or "") not in ("det", "amod", "nmod:poss")), R)
    head = first
    while head is not None and (head.deprel or "").split(":")[0] in ("det", "amod", "case", "cc", "nmod:poss"):
        head = by.get(int(head.head)) if head.head else None
    if head is not None and head.upos in ("NOUN", "PROPN") and (head.deprel or "").split(":")[0] == "conj":
        h2 = by.get(int(head.head)) if head.head else None
        sub = [x for x in s if x.head and int(x.head) == int(head.id)]
        if h2 is not None and h2.upos in ("NOUN", "PROPN") and not any(x.upos in ("VERB", "AUX") for x in sub):
            return "noun-list member"
    return None


def opener(text_after):
    w = [x.lower().strip(".,;:?!()-\"'") for x in text_after.split()][:4]
    w = [x for x in w if x]
    for x in w:
        if x not in SKIP:
            return x
    return w[0] if w else ""


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", default="2026-12-01")
    a = ap.parse_args()
    pins = json.loads(PINS.read_text(encoding="utf-8"))
    by_book = defaultdict(list)
    for key in pins:
        book, cv = key.rsplit(" ", 1)
        by_book[book].append((key, cv))
    classes = defaultdict(list)
    laws = defaultdict(list)
    n_verses = n_sites = 0
    for book, keys in sorted(by_book.items()):
        with contextlib.redirect_stderr(io.StringIO()):
            try:
                v0, parsed = g.read_v0(book), g.parse_book(book)
            except Exception:
                continue
        for key, cv in keys:
            c, v = map(int, cv.split(":"))
            if (c, v) not in parsed:
                continue
            text, sents = v0[(c, v)], parsed[(c, v)]
            with contextlib.redirect_stderr(io.StringIO()):
                rules = g.verse_atu_lines(text, sents)
            pin = pins[key]
            if al(" ".join(pin)) != al(text):
                continue                                   # cross-verse merge etc.: not comparable
            P, R = bm.breaks(pin), bm.breaks(rules)
            dis = sorted((P - R) | (R - P))
            if not dis:
                continue
            n_verses += 1
            toks = [t for s in sents for t in s]
            offsets, pos = {}, 0
            for t in toks:
                offsets[id(t)] = pos; pos += len(al(t.form or ""))
            reg = bm._spans(book).get((c, v), ("DOUBT", []))[0]
            joined = " ".join(pin)
            for p in dis:
                n_sites += 1
                t, by = bm.clause_at(sents, p, offsets)
                kind = bm.clause_category(t, by) if t is not None else "NONE"
                if t is not None and (t.deprel or "").split(":")[0] not in bm.CLAUSAL:
                    kind = "NONE" if kind == "NONE" else kind
                # the words at the boundary, from the pin's text
                acc, k = 0, 0
                ws = joined.split()
                while k < len(ws) and acc < p:
                    acc += len(al(ws[k])); k += 1
                left, right = " ".join(ws[max(0, k - 6):k]), " ".join(ws[k:k + 8])
                op = family(opener(right), right.split()[0] if right.split() else "")
                D = bm.grade(t, by, p, offsets, [], reg) if t is not None else {}
                direction = "PIN-BREAKS" if p in P else "RULES-BREAK"
                sent_of = {id(t): s_ for s_ in sents for t in s_}
                ri = next((i for i, t in enumerate(toks) if offsets[id(t)] == p and al(t.form or "")), None)
                law = law_cut(toks, ri, sent_of) if ri is not None else None
                if law:
                    laws[(direction, law)].append({"ref": key, "left": left, "right": right, "pos": p})
                cls = (direction, kind, op)
                classes[cls].append({"ref": key, "pos": p, "law": law, "kind": kind, "left": left, "right": right, "reg": reg,
                                     "D3": D.get("D3", 0), "D4": D.get("D4", 0), "D6": D.get("D6", 0)})
    ranked = sorted(classes.items(), key=lambda kv: -len(kv[1]))
    out = [f"# Pin classes — where the pins and the rules disagree ({a.date})", "",
           "Stan (2026-12-01): pins are evidence, not authority; the method decides each class. "
           f"{n_verses} pinned verses disagree with the rules at {n_sites} places. Each place is "
           "classed by direction, what the clause opening there does (w26), and its first word. "
           "*PIN-BREAKS*: the pin breaks where the rules join. *RULES-BREAK*: the reverse.", "",
           "| # | direction | clause kind | opener | places | verses | D3 / D4 / D6 present | sermon share |",
           "|---:|---|---|---|---:|---:|---|---:|"]
    for i, ((d, k, op), xs) in enumerate(ranked[:60], 1):
        nv = len({x["ref"] for x in xs})
        d3 = sum(1 for x in xs if x["D3"]); d4 = sum(1 for x in xs if x["D4"]); d6 = sum(1 for x in xs if x["D6"])
        sh = sum(1 for x in xs if x["reg"] == "HEIGHTENED") / len(xs)
        out.append(f"| {i} | {d} | {k} | {op} | {len(xs)} | {nv} | {d3} / {d4} / {d6} | {sh:.0%} |")
    out += ["", "## The largest classes, with examples", ""]
    for i, ((d, k, op), xs) in enumerate(ranked[:20], 1):
        out += [f"### {i}. {d} · {k} · *{op}* — {len(xs)} places", ""]
        for x in xs[:4]:
            out.append(f"- **{x['ref']}** — …{x['left']} **‖** {x['right']}…")
        out.append("")
    lawrows = ["", "## Decided by law, not weights", "",
               "A break that cuts a hard bond is wrong whoever makes it. *RULES-BREAK* rows are rule "
               "defects (the pin stays until the rule class is fixed); *PIN-BREAKS* rows are pin errors "
               "(that break comes out of the pin).", "",
               "| who breaks | bond cut | places | verses | examples |", "|---|---|---:|---:|---|"]
    for (d, law), xs in sorted(laws.items(), key=lambda kv: -len(kv[1])):
        ex = "; ".join(f"{x['ref']}: …{' '.join(x['left'].split()[-3:])} ‖ {' '.join(x['right'].split()[:4])}…" for x in xs[:3])
        lawrows.append(f"| {d} | {law} | {len(xs)} | {len({x['ref'] for x in xs})} | {ex} |")
    out[6:6] = lawrows
    (REPO / "private").mkdir(exist_ok=True)
    (REPO / "private" / "pin-law-places.json").write_text(json.dumps(
        {f"{d}|{law}": xs for (d, law), xs in laws.items()}, ensure_ascii=False, indent=1), encoding="utf-8")
    (REPO / "private" / "pin-class-places.json").write_text(json.dumps(
        {"|".join(k): v for k, v in classes.items()}, ensure_ascii=False, indent=1), encoding="utf-8")
    path = REPO / "2-evidence" / f"pin-classes-{a.date}.md"
    path.write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"{n_verses} verses, {n_sites} places, {len(classes)} classes -> {path}")
    for (d, law), xs in sorted(laws.items(), key=lambda kv: -len(kv[1])):
        print(f"  LAW {len(xs):>4}  {d:<12} {law}")
    for (d, k, op), xs in ranked[:15]:
        print(f"  {len(xs):>4}  {d:<12} {k:<12} {op}")


if __name__ == "__main__":
    main()
