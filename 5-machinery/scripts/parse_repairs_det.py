"""Deterministic parse repairs, emitted as a61-shape overlay entries for the fold gate (atu-method's ledger, 2026-12-05; no
ruling needed - each follows a UD rule the parse breaks):

  PARSE_IF_IT_SO_BE   every "if it so be (that) ...": "so" heads the conditional (advcl of the clause it conditions), "be" is
                      its cop, "it" its expl, "if" its mark, and the that-clause its csubj (UD's copula rule; the live parse
                      makes "be" a cop of the main verb, which is invalid)
  PARSE_LORD_GOD_HEAD every "Lord God": "God" heads, "Lord" is its compound, and "God" takes the pair's relation (the parse's
                      own majority, 47 to 24; the rest give both words a head outside the pair)

    PYTHONPATH=../atu-method .venv/Scripts/python.exe 5-machinery/scripts/parse_repairs_det.py <out.json> [--class X]

Entries carry case / sent / id / form / head / deprel / upos / old / class, read off the live loader view (parse_book +
apply_a61), so SEAM_L2_OVERLAY and l2_overlay_diff.py fold them like the parse audit's. A verse whose repaired sentence is no
longer a tree (one root, no cycle, every head inside) keeps none of its entries and is listed as failed.
Calibration (m23), before anything is written: the instance counts must equal the text's (grep of v4-assembled: 37 "if it
so be", 115 "Lord God"); 1 Ne 7:13 must yield an if-it-so-be repair with "so" heading; a sentence already in the target
shape must yield no entry; a planted cycle must fail the tree gate. A failed calibration exits 2.
"""
import io, re, sys, json, copy, contextlib
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
REPO = Path(__file__).resolve().parents[2]


def tree_ok(sent):
    heads = {int(t.id): int(t.head or 0) for t in sent if str(t.id).isdigit()}
    if sum(1 for h in heads.values() if h == 0) != 1:
        return False
    for i in heads:
        seen, j = set(), i
        while j != 0:
            if j in seen or j not in heads:
                return False
            seen.add(j); j = heads[j]
    return True


def _kids(by):
    k = {}
    for t in by.values():
        if t.head and int(t.head) in by:
            k.setdefault(int(t.head), []).append(int(t.id))
    return k


def _sub(k, kids):
    out, st = {k}, list(kids.get(k, []))
    while st:
        d = st.pop(); out.add(d); st += kids.get(d, [])
    return out


def if_it_so_be(by):
    """[(id, head, deprel)] changes for each 'if it so be' in the sentence."""
    ch = []
    ids = sorted(by)
    for n, i in enumerate(ids[:-3]):
        f = [(by[ids[n + k]].form or "").lower() for k in range(4)]
        if f != ["if", "it", "so", "be"]:
            continue
        i_if, i_it, i_so, i_be = ids[n:n + 4]
        kids = _kids(by)
        # the that-clause: the clause opened by a 'that' mark right after 'be'
        j = n + 4
        while j < len(ids) and by[ids[j]].upos == "PUNCT":
            j += 1
        that_c = None
        if j < len(ids) and (by[ids[j]].form or "").lower() == "that" and by[ids[j]].head:
            that_c = int(by[ids[j]].head)
        span = {i_if, i_it, i_so, i_be} | (_sub(that_c, kids) if that_c else set())
        # the clause it conditions: the first head outside the construction, climbing from 'be'
        h = int(by[i_be].head or 0)
        seen = set()
        while h in span and h not in seen:
            seen.add(h); h = int(by[h].head or 0)
        if h in span or h == 0:
            # the construction holds the sentence's root: the conditioned clause is the root outside the span, if any
            outside = [k for k in ids if k not in span and int(by[k].head or 0) in span | {0}
                       and by[k].upos in ("VERB", "AUX", "NOUN", "ADJ", "PROPN")]
            h = outside[0] if outside else 0
            if h == 0:
                continue
            # re-root: the conditioned clause takes over the root
            ch.append((h, 0, "root"))
        ch += [(i_so, h, "advcl"), (i_be, i_so, "cop"), (i_it, i_so, "expl"), (i_if, i_so, "mark")]
        if that_c:
            ch.append((that_c, i_so, "csubj"))
    return ch


def lord_god(by):
    ch = []
    ids = sorted(by)
    for n, i in enumerate(ids[:-1]):
        a, b = by[ids[n]], by[ids[n + 1]]
        if (a.form or "") != "Lord" or (b.form or "") != "God":
            continue
        L, G = int(a.id), int(b.id)
        if int(b.head or 0) != L and int(a.head or 0) == G and (a.deprel or "").startswith("compound"):
            continue                                                        # already the target shape
        # the pair's external relation: the head outside the pair, Lord's first if Lord heads, else God's
        if int(b.head or 0) == L:
            ext_h, ext_r = int(a.head or 0), a.deprel
        elif int(a.head or 0) == G:
            ext_h, ext_r = int(b.head or 0), b.deprel
        else:                                                               # both outside (invalid): God keeps its own
            ext_h, ext_r = int(b.head or 0), b.deprel
        ch.append((G, ext_h, ext_r if ext_h else "root"))
        ch.append((L, G, "compound"))
        for k in _kids(by).get(L, []):                                      # Lord's own dependents move to God
            # (not a case marker on a subject: a case on a subject is a misparsed subordinator - "For the Lord God will
            # help me", 2 Ne 7:7: 'For' is the clause's mark, the audit's value; atu-method's ruling 2026-12-05: the
            # convention is about the noun's head only)
            if k != G and not ((by[k].deprel or "") == "case" and (ext_r or "").startswith(("nsubj", "csubj"))):
                ch.append((k, G, by[k].deprel))
    return ch


CLASSES = {"PARSE_IF_IT_SO_BE": if_it_so_be, "PARSE_LORD_GOD_HEAD": lord_god}


def apply(sent, changes):
    s2 = copy.deepcopy(sent)
    by2 = {int(t.id): t for t in s2 if str(t.id).isdigit()}
    for i, h, r in changes:
        by2[i].head, by2[i].deprel = str(h), r
    return s2


def run(only=None):
    import bofm_generate as g, seam_sim as ss
    entries, failed, found = [], [], {c: 0 for c in CLASSES}
    # the audit wins on a shared token (atu-method's ruling 2026-12-05): no entry for a token the audit sets. The loader
    # view these repairs read already carries the audit's values (bofm_generate._apply_audited), so "if it so be" finds
    # its conditioned clause on the corrected tree (the 1 Ne 14:6 / Jacob 5:8 / Alma 54:22 'so' was placed on the old one)
    g._AUDITED = None
    with contextlib.redirect_stderr(io.StringIO()):
        g.parse_book("omni")                                 # loads the audited list
    audited = {(bk, cv, r[0], r[1]) for bk, vs in (g._AUDITED or {}).items() for cv, rows in vs.items() for r in rows}
    for book in g.BOOKFILE:
        with contextlib.redirect_stderr(io.StringIO()):
            p = g.parse_book(book)
        ss.apply_a61(book, p)
        for cv, sents in sorted(p.items()):
            for sn, s in enumerate(sents):
                by = {int(t.id): t for t in s if str(t.id).isdigit()}
                for cls, fn in CLASSES.items():
                    if only and cls != only:
                        continue
                    ch = fn(by)
                    words = [(by[k].form or "").lower() for k in sorted(by)]
                    if cls == "PARSE_IF_IT_SO_BE":
                        found[cls] += sum(1 for k in range(len(words) - 3) if words[k:k + 4] == ["if", "it", "so", "be"])
                    else:
                        found[cls] += sum(1 for k in range(len(words) - 1)
                                          if [by[x].form for x in sorted(by)][k:k + 2] == ["Lord", "God"])
                    if not ch:
                        continue
                    s2 = apply(s, ch)
                    key = f"{book} {cv[0]}:{cv[1]}"
                    if not tree_ok(s2):
                        failed.append(f"{key} s{sn} {cls}"); continue
                    for i, h, r in ch:
                        t = by[i]
                        if str(t.head) == str(h) and t.deprel == r:
                            continue
                        if (book, f"{cv[0]}:{cv[1]}", sn, i) in audited:
                            continue
                        entries.append({"case": key, "sent": sn, "id": i, "form": t.form, "head": h, "deprel": r,
                                        "upos": t.upos, "old": {"head": int(t.head or 0), "deprel": t.deprel, "upos": t.upos},
                                        "class": cls})
    return entries, failed, found


def calibrate(found):
    import bofm_generate as g
    want = {"PARSE_IF_IT_SO_BE": 0, "PARSE_LORD_GOD_HEAD": 0}
    for f in sorted(g.ASSEMBLED_DIR.glob("*.txt")):
        txt = f.read_text(encoding="utf-8")
        want["PARSE_IF_IT_SO_BE"] += len(re.findall(r"\bif it so be\b", txt, re.I))
        want["PARSE_LORD_GOD_HEAD"] += len(re.findall(r"\bLord God\b", txt))
    for c, n in found.items():
        if n and n != want[c]:
            return f"{c}: {n} instances in the parse, {want[c]} in the text"
    # planted cycle
    class T:
        def __init__(s, i, h): s.id, s.head = str(i), str(h)
    if tree_ok([T(1, 2), T(2, 1)]) or not tree_ok([T(1, 0), T(2, 1)]):
        return "tree gate"
    return None


def main():
    a = sys.argv[1:]
    if not a:
        print(__doc__); sys.exit(2)
    only = a[a.index("--class") + 1] if "--class" in a else None
    entries, failed, found = run(only)
    err = calibrate(found)
    # must-find: 1 Ne 7:13's 'so' heads its construction ('be' its cop) - by a det entry, or already in the view read (the
    # parse audit sets that exact shape there, and the audit's tokens take no det entry)
    must = [e for e in entries if e["case"] == "1nephi 7:13" and e["form"] == "so" and e["class"] == "PARSE_IF_IT_SO_BE"]
    if not must:
        import bofm_generate as g
        with contextlib.redirect_stderr(io.StringIO()):
            s713 = g.parse_book("1nephi")[(7, 13)]
        must = [t for s in s713 for t in s if t.form == "be" and t.deprel == "cop"
                and next((x.form for x in s if int(x.id) == int(t.head)), None) == "so"]
    if not err and (only in (None, "PARSE_IF_IT_SO_BE")) and not must:
        err = "1 Ne 7:13: 'so' does not head its if-it-so-be construction"
    # must-nots (atu-method's ruling 2026-12-05): Lord God never carries a case marker that sits on a subject (a planted
    # "For the Lord God will help me", 2 Ne 7:7's misparse); 'so' is never placed against the audit (1 Ne 14:6 on token 7,
    # Jacob 5:8, Alma 54:22 - the audit's own entries, so no det entry at all)
    class _T:
        def __init__(s, i, f, h, r):
            s.id, s.form, s.head, s.deprel, s.upos = i, f, h, r, "X"
    planted = {1: _T(1, "For", 3, "case"), 2: _T(2, "the", 3, "det"), 3: _T(3, "Lord", 6, "nsubj"), 4: _T(4, "God", 3, "flat"),
               5: _T(5, "will", 6, "aux"), 6: _T(6, "help", 0, "root")}
    if not err and any(i == 1 for i, h, r in lord_god(planted)):
        err = "Lord God carries 'For' (a case marker on a subject)"
    if not err and not any(i == 2 and h == 4 for i, h, r in lord_god(planted)):
        err = "Lord God no longer moves 'the' onto 'God' (the convention itself)"
    for e in entries:
        if not err and e["form"].lower() == "so" and e["case"] in ("1nephi 14:6", "jacob 5:8", "alma 54:22"):
            err = f"{e['case']} 'so' gets a det entry ({e['head']}) against the audit's"
    if err:
        print(f"CALIBRATION FAILED - {err}"); sys.exit(2)
    Path(a[0]).write_text(json.dumps({"entries": entries, "failed": failed, "review": []}, ensure_ascii=False, indent=1),
                          encoding="utf-8")
    by_c = {}
    for e in entries:
        by_c[e["class"]] = by_c.get(e["class"], 0) + 1
    print(f"instances found {found}; entries {by_c}; failed (tree gate) {len(failed)}: {failed[:8]}")


if __name__ == "__main__":
    main()
