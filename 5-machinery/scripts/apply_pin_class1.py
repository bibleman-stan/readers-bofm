"""a53 Class 1 (Stan: "Method: break"): where the rules break before a coordinated clause
with its OWN subject and the pin joins it, the pin takes the break - but only at a genuine
clause boundary, tested on the parse (not on the opening word):
  (1) after any connective (and / but / or / yea / now / for …), the first content word is
      the subject (nsubj, or expletive it / there) of a finite verb H that is a coordinated or
      juxtaposed clause (conj / parataxis), and H's clause starts exactly at the boundary;
  (2) the word before the boundary belongs to a different clause than H;
  (3) both resulting lines are at least 4 words.
Prints every accepted and rejected place; writes the pins only with --write.
    PYTHONPATH=../atu-method .venv/Scripts/python.exe 5-machinery/scripts/apply_pin_class1.py [--write]
"""
import argparse, io, json, re, sys, contextlib
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(REPO / "5-machinery" / "scripts"))
import bofm_generate as g      # noqa: E402

PINS = REPO / "data" / "text-files" / "v4-editorial" / "overrides.json"
PLACES = REPO / "private" / "pin-class-places.json"
CONNECT = {"and", "but", "or", "nor", "yea", "now", "for", "behold", "therefore", "wherefore", "then", "o"}
FINITE_NO = {"having", "being"}


def al(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())


def clause_of(t, by):
    up, seen = t, set()
    while up is not None and int(up.id) not in seen:
        seen.add(int(up.id))
        if up.upos in ("VERB", "AUX") or any(x.head and int(x.head) == int(up.id) and (x.deprel or "") == "cop" for x in by.values()):
            return up
        up = by.get(int(up.head)) if up.head else None
    return None


def subtree_min(t, by):
    ids, front = {int(t.id)}, [t]
    while front:
        nxt = [x for x in by.values() if x.head and int(x.head) in {int(f.id) for f in front} and int(x.id) not in ids]
        ids |= {int(x.id) for x in nxt}; front = nxt
    return min(ids)


def genuine(sents, pos):
    toks = [t for s in sents for t in s]
    off, p = {}, 0
    for t in toks:
        off[id(t)] = p; p += len(al(t.form or ""))
    first = next((t for t in toks if off[id(t)] == pos and al(t.form or "")), None)
    if first is None:
        return False, "no token at boundary"
    s = next(s for s in sents if first in s)
    by = {int(x.id): x for x in s}
    words = [x for x in s if al(x.form or "") and int(x.id) >= int(first.id)]
    content = next((x for x in words if (x.form or "").lower() not in CONNECT
                    and (x.deprel or "").split(":")[0] not in ("cc", "discourse", "advmod", "mark")), None)
    if content is None:
        return False, "no content word"
    if (content.deprel or "").split(":")[0] not in ("nsubj", "expl", "csubj"):
        return False, f"first content word '{content.form}' is {content.deprel}, not a subject"
    H = by.get(int(content.head)) if content.head else None
    if H is None or (H.deprel or "").split(":")[0] not in ("conj", "parataxis", "root"):
        return False, f"its verb is {H.deprel if H else None}, not a coordinated clause"
    if (H.form or "").lower().endswith("ing") or any(x.head and int(x.head) == int(H.id)
                                                    and (x.form or "").lower() in FINITE_NO for x in s):
        return False, "non-finite"
    if subtree_min(H, by) != int(first.id):
        return False, "the clause does not start at the boundary"
    prev = next((x for x in reversed(s) if int(x.id) < int(first.id) and al(x.form or "")), None)
    if prev is not None and clause_of(prev, by) is H:
        return False, "the word before belongs to the same clause"
    if prev is not None and (prev.form or "").lower().endswith(("soever", "ever")):
        return False, "a free relative ('whithersoever I will') is one unit"
    pv = clause_of(prev, by) if prev is not None else None
    from bofm_v1_fabric import _VERBA_DICENDI
    if pv is not None and ((pv.lemma or "").lower() in _VERBA_DICENDI or (pv.lemma or "").lower() in ("swear", "know", "think", "suppose", "believe")) \
            and not any(x.head and int(x.head) == int(pv.id) and (x.deprel or "").split(":")[0] in ("obj", "ccomp") for x in s):
        return False, "the clause is the content of the verb before it (that-less complement)"
    return True, "ok"


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args()
    C = json.loads(PLACES.read_text(encoding="utf-8"))
    places = [x for x in C.get("RULES-BREAK|PARATACTIC|own-subject", []) if not x.get("law")]
    pins = json.loads(PINS.read_text(encoding="utf-8"))
    accepted = rejected = 0
    cache = {}
    for x in sorted(places, key=lambda z: (z["ref"], -z["pos"])):
        book, cv = x["ref"].rsplit(" ", 1); c, v = map(int, cv.split(":"))
        if book not in cache:
            with contextlib.redirect_stderr(io.StringIO()):
                cache[book] = g.parse_book(book)
        ok, why = genuine(cache[book][(c, v)], x["pos"])
        L = pins[x["ref"]]
        acc, new = 0, None
        for i, ln in enumerate(L):
            if acc < x["pos"] < acc + len(al(ln)):
                need, n = x["pos"] - acc, 0
                for j, ch in enumerate(ln):
                    n += ch.isalnum()
                    if ch.isalnum() and n == need:
                        cut = j + 1
                        while cut < len(ln) and not ln[cut].isalnum() and ln[cut] != "-":
                            cut += 1
                        left, right = ln[:cut].rstrip(), ln[cut:].lstrip()
                        if len(left.split()) >= 4 and len(right.split()) >= 4:
                            new = (i, left, right)
                        else:
                            ok, why = False, "a resulting line under 4 words"
                        break
                break
            acc += len(al(ln))
        if ok and new:
            accepted += 1
            print(f"ACCEPT {x['ref']}: …{' '.join(new[1].split()[-5:])} / {' '.join(new[2].split()[:7])}…")
            if a.write:
                i, left, right = new
                L[i:i + 1] = [left, right]
        else:
            rejected += 1
            print(f"reject {x['ref']}: {why} — …{x['left'][-40:]} ‖ {x['right'][:40]}")
    print(f"== accepted {accepted}, rejected {rejected}")
    if a.write:
        raw = PINS.read_text(encoding="utf-8")
        PINS.write_text(json.dumps(pins, ensure_ascii=False, indent=2) + ("\n" if raw.endswith("\n") else ""), encoding="utf-8")


if __name__ == "__main__":
    main()
