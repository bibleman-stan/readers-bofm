"""Per-join triage of a seam_sim flag run, for atu-method's two lenses (w75 group C, 2026-12-03).

For every break the flag run REMOVES (a join), one row:
  verse, band, the removed break's seam class (S-a ... S-h, or "none": no licensed seam there),
  whether it joins across a clause boundary (S-a, or a finite verb on each side of the old break),
  the joined line's words (whitespace-counted, as seam_sim's stats), whether it passes the band's span
  (oral about 6 words, silent about 13: atu-method framework.md:138, :143) or 25,
  Skousen toward / away for that one break, and whether the verse is overridden or pinned
  (overridden verses are left out of the "excluded" count).

The committed table carries verse names and OUR lines only. With --private <file>, Skousen's lines for each
verse go to that file (his arrangement is never committed; CLAUDE.md, third-party material).

m23: the seam-class column is calibrated on two known joins before anything is written (see CAL).

Usage (venv python, PYTHONPATH=../atu-method):
  join_triage.py <off_dir> <part>=<on_dir> [<part>=<on_dir> ...] --out <md> [--private <md>]
"""
import sys, io, re, json, contextlib
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import seam_sim as ss
import seam_probe as sp
import bofm_generate as g
import skousen_column as sc

REPO = Path(__file__).resolve().parents[2]
SPAN = {"oral": 6, "silent": 13}
al = sc.al
# (part, band, book, c:v, the first words of the line the join ends, expected class set, expected clause flag)
CAL = [
    ("newref", "oral", "mosiah", "18:32", "having discovered a movement", {"S-a"}, True),   # a participial clause
    ("newref", "oral", "mosiah", "9:2", "and a blood-thirsty man", {"S-b"}, False),        # inside one noun phrase
    ("newref", "oral", "1nephi", "10:4", "a prophet would the Lord God", {"S-d"}, True),  # not S-a; a finite clause each side
    ("v2", "oral", "1nephi", "8:5", "and stood before me.", {"S-b"}, False),     # m108 V2: the closed class (came / stood)
    ("v2", "oral", "1nephi", "11:8", "and beheld a tree;", {"S-b"}, False),      # m108 V2: the size bound (looked / beheld)
]

# --added: (part, band, book, c:v, the first words of the line the added break starts, expected class set)
CAL_ADDED = [
    ("over", "silent", "1nephi", "2:3", "wherefore he did as the Lord", {"S-a"}),   # the S-a default's own known case
    ("under", "silent", "1nephi", "1:12", "he was filled with the Spirit", {"S-a"}),  # a 9-word line, under the span
]

_parse = {}


def parse(book):
    if book not in _parse:
        with contextlib.redirect_stderr(io.StringIO()):
            p = g.parse_book(book)
        ss.apply_a61(book, p)
        _parse[book] = p
    return _parse[book]


def spans(lines):
    out, acc = [], 0
    for ln in lines:
        n = len(al(ln)); out.append((acc, acc + n, ln)); acc += n
    return out


def finite(toks, sents):
    """A finite clause on this side: a predicate with a subject of its own whose verb (or copula / auxiliary) is no
    -ing form. Structural, because the live parse carries no morphological features (no VerbForm)."""
    tree = {}
    for s in sents:
        by, kids, _sp = sp._tree(s)
        for k, x in by.items():
            tree[id(x)] = (k, by, kids)
    for t in toks:
        if id(t) not in tree:
            continue
        k, by, kids = tree[id(t)]
        ch = [by[m] for m in kids.get(k, [])]
        if not any((c.deprel or "").startswith(("nsubj", "expl")) for c in ch):
            continue
        verbs = [t] if t.upos in ("VERB", "AUX") else [c for c in ch if (c.deprel or "").split(":")[0] in ("cop", "aux")]
        if verbs and not any((v.form or "").lower().endswith("ing") for v in verbs):
            return True
    return False


def joins(book, ref, off_lines, on_lines, band):
    """One dict per removed break in this verse."""
    c, v = (int(x) for x in ref.split(":"))
    sents = parse(book).get((c, v), [])
    j = " ".join(off_lines)
    ss.CURRENT_VERSE = f"{book} {ref}"
    vv = ss.Verse([j], sents)
    off_sp, on_sp = spans(off_lines), spans(on_lines)
    removed = sorted(sc.breaks(off_lines) - sc.breaks(on_lines))
    rows = []
    for pos in removed:
        tys = set()
        for oo, ty, _s, _i in vv.cands:
            if oo == pos:
                tys |= set(ty)
        left = next(a for a, b, _ln in off_sp if b == pos)
        right = next(b for a, b, _ln in off_sp if a == pos)
        fin = finite(vv.toks(left, pos), sents) and finite(vv.toks(pos, right), sents)
        joined = next(ln for a, b, ln in on_sp if a < pos < b)
        nxt = next(ln for a, b, ln in off_sp if a == pos)
        rows.append({"pos": pos, "cls": tys, "clause": "S-a" in tys or fin, "words": len(joined.split()),
                     "joined": joined, "second": nxt})
    return rows


def adds(book, ref, off_lines, on_lines, band):
    """One dict per break the flag run ADDS in this verse: its class, the two new lines' words, the weights
    scored at it inside the off-run line that held it, and the input (v4-assembled) line it falls in."""
    c, v = (int(x) for x in ref.split(":"))
    sents = parse(book).get((c, v), [])
    j = " ".join(off_lines)
    ss.CURRENT_VERSE = f"{book} {ref}"
    ss.CURRENT_BAND = band
    vv = ss.Verse([j], sents)
    off_sp, on_sp = spans(off_lines), spans(on_lines)
    inp = _input(book).get((c, v), [])
    in_sp = spans(inp) if al(" ".join(inp)) == al(j) else []
    rows = []
    for pos in sorted(sc.breaks(on_lines) - sc.breaks(off_lines)):
        cand = [(ty, s_, i_) for oo, ty, s_, i_ in vv.cands if oo == pos]
        tys = set().union(*(set(x[0]) for x in cand)) if cand else set()
        a, b = next((a, b) for a, b, _ln in off_sp if a < pos < b)
        why = ss.score(vv, a, pos, b, *cand[0])[2] if cand else []
        left = next(ln for a2, b2, ln in on_sp if b2 == pos)
        right = next(ln for a2, b2, ln in on_sp if a2 == pos)
        line_in = next((n for n, (a2, b2, _ln) in enumerate(in_sp) if a2 < pos < b2), None)
        rows.append({"pos": pos, "cls": tys, "left": left, "right": right, "why": why, "input_line": line_in})
    return rows


_inputs = {}


def _input(book):
    if book not in _inputs:
        with contextlib.redirect_stderr(io.StringIO()):
            _inputs[book] = sp.published(book)
    return _inputs[book]


def main_added(off, runs, out, priv, ovn, nk):
    """--added: the triage of the breaks a flag run adds (atu-method's review of 197edd3)."""
    for part, band, book, ref, start, cls in CAL_ADDED:
        if part not in runs:
            continue
        f = g._published_target(book).name
        A, B = sc.verses(off / band / f), sc.verses(runs[part] / band / f)
        hit = [r for r in adds(book, ref, A[ref], B[ref], band) if r["right"].startswith(start)]
        assert hit and hit[0]["cls"] == cls, f"calibration: join_triage --added - {book} {ref} '{start}': {hit[:1]}"
    rows, sk_lines = [], {}
    for part, on in runs.items():
        for band in ("oral", "silent"):
            for f in sorted((off / band).glob("*.txt")):
                book = book_of(f.name)
                A, B = sc.verses(f), sc.verses(on / band / f.name)
                fs = sc.skousen_file(f, sc.SKOUSEN)
                S = sc.verses(fs) if fs else {}
                for ref, la in A.items():
                    lb = B.get(ref, [])
                    if la == lb:
                        continue
                    ls = S.get(ref)
                    aligned = ls is not None and al(" ".join(ls)) == al(" ".join(la))
                    name = f"{book} {ref}"
                    new_lines = [ln for ln in lb if ln not in la]
                    for r in adds(book, ref, la, lb, band):
                        r.update(part=part, band=band, verse=name, over=nk(name) in ovn,
                                 sk=("toward" if r["pos"] in sc.breaks(ls) else "away") if aligned else "n/a",
                                 short=[ln for ln in (r["left"], r["right"]) if ln in new_lines and len(ln.split()) <= 4])
                        rows.append(r)
                        if aligned:
                            sk_lines[name] = ls
    esc = lambda s: s.replace("|", "\\|")
    head, body = [], []
    for part in runs:
        for band in ("oral", "silent"):
            rs = [r for r in rows if r["part"] == part and r["band"] == band]
            ex = [r for r in rs if not r["over"]]
            short = {(r["verse"], ln) for r in rs for ln in r["short"]}
            per_line = {}
            for r in rs:
                if "S-a" in r["cls"] and r["input_line"] is not None:
                    per_line.setdefault((r["verse"], r["input_line"]), []).append(r)
            multi = {k: v for k, v in per_line.items() if len(v) >= 2}
            head.append(f"| {part} | {band} | {len(rs)} | {len({r['verse'] for r in rs})} | {sum('S-a' in r['cls'] for r in rs)} | "
                        f"{len(short)} | {len(multi)} | {sum(r['sk'] == 'toward' for r in rs)} / {sum(r['sk'] == 'away' for r in rs)} | "
                        f"{sum(r['sk'] == 'toward' for r in ex)} / {sum(r['sk'] == 'away' for r in ex)} |")
            if multi:
                body.append(f"\n**{part} {band}: input lines with two or more S-a breaks added ({len(multi)})**\n")
                body += [f"- {k[0]}, input line {k[1] + 1}: " + " / ".join(esc(x["right"][:40]) for x in v) for k, v in sorted(multi.items())]
            if short:
                body.append(f"\n**{part} {band}: new lines of 4 words or fewer ({len(short)})**\n")
                body += [f"- {v}: {esc(ln)}" for v, ln in sorted(short)]
    table = ["| part | band | verse | class | words (left / right) | weights at the seam | Skousen | overridden | new line (ours) |",
             "|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        wts = "; ".join(w for w in r["why"] if not w.startswith(("S-", "JD_SITE")))
        table.append(f"| {r['part']} | {r['band']} | {r['verse']} | {'/'.join(sorted(r['cls'])) or 'none'} | "
                     f"{len(r['left'].split())} / {len(r['right'].split())} | {esc(wts)} | {r['sk']} | "
                     f"{'yes' if r['over'] else 'no'} | {esc(r['right'])} |")
    intro = [f"# Added-break triage: {', '.join(runs)} against flag off", "",
             "Written by `5-machinery/scripts/join_triage.py --added`. One row per break the flag run adds: the engine's seam "
             "class, the words of the two lines it makes, the weights scored at that seam (the ones a default overrode), "
             "Skousen (toward: he breaks there too), and whether the verse is overridden or pinned (left out of excluded). "
             "Our lines only; Skousen's lines are in the private copy.", "",
             "| part | band | breaks added | verses | S-a | new lines ≤ 4 words | input lines with 2+ S-a added | Skousen raw toward / away | excluded |",
             "|---|---|---|---|---|---|---|---|---|"]
    out.write_text("\n".join(intro + head + body) + "\n\n" + "\n".join(table) + "\n", encoding="utf-8")
    if priv:
        priv.write_text("\n".join(f"## {k}\n" + "\n".join(v) + "\n" for k, v in sorted(sk_lines.items())), encoding="utf-8")
    print("\n".join(intro[-2:] + head))
    print(f"{len(rows)} added-break rows -> {out}")


def book_of(fname):
    return {g._published_target(b).name: b for b in g.BOOKFILE}[fname]


def calibrate(runs, off):
    missing = [p for p in runs if not any(c[0] == p for c in CAL)]
    assert not missing, f"calibration: join_triage has no known joins for part(s) {missing} - add them to CAL first (m23)"
    for part, band, book, ref, start, cls, clause in CAL:
        if part not in runs:
            continue
        f = g._published_target(book).name
        A, B = sc.verses(off / band / f), sc.verses(runs[part] / band / f)
        hit = [r for r in joins(book, ref, A[ref], B[ref], band) if r["second"].startswith(start)]
        assert hit, f"calibration: join_triage - no join at {book} {ref} before '{start}' ({part}, {band})"
        assert hit[0]["cls"] == cls and hit[0]["clause"] == clause, \
            f"calibration: join_triage - {book} {ref} read as {hit[0]['cls']} clause={hit[0]['clause']}, expected {cls} {clause}"


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    args = sys.argv[1:]
    if not args or args[0].startswith("-"):
        print(__doc__); sys.exit(2)
    off = Path(args[0])
    runs = {a.split("=", 1)[0]: Path(a.split("=", 1)[1]) for a in args[1:] if "=" in a and not a.startswith("-")}
    out = Path(args[args.index("--out") + 1])
    priv = Path(args[args.index("--private") + 1]) if "--private" in args else None
    ov = set(json.loads((REPO / "data/text-files/v4-editorial/overrides.json").read_text(encoding="utf-8")))
    ov |= set(json.loads((REPO / "data/text-files/v4-editorial/final-pins.json").read_text(encoding="utf-8"))["pins"])
    nk = lambda r: re.sub(r"[^a-z0-9]", "", r.rsplit(" ", 1)[0].lower()) + " " + r.rsplit(" ", 1)[1]
    ovn = {nk(k) for k in ov}
    if "--added" in args:
        return main_added(off, runs, out, priv, ovn, nk)
    calibrate(runs, off)
    rows, sk_lines = [], {}
    for part, on in runs.items():
        for band in ("oral", "silent"):
            for f in sorted((off / band).glob("*.txt")):
                book = book_of(f.name)
                A, B = sc.verses(f), sc.verses(on / band / f.name)
                fs = sc.skousen_file(f, sc.SKOUSEN)
                S = sc.verses(fs) if fs else {}
                for ref, la in A.items():
                    lb = B.get(ref, [])
                    if la == lb:
                        continue
                    ls = S.get(ref)
                    aligned = ls is not None and al(" ".join(ls)) == al(" ".join(la))
                    name = f"{book} {ref}"
                    for r in joins(book, ref, la, lb, band):
                        r.update(part=part, band=band, verse=name,
                                 sk=("away" if r["pos"] in sc.breaks(ls) else "toward") if aligned else "n/a",
                                 over=nk(name) in ovn)
                        rows.append(r)
                        if aligned:
                            sk_lines[name] = ls
    tally = []
    for part in runs:
        for band in ("oral", "silent"):
            rs = [r for r in rows if r["part"] == part and r["band"] == band]
            ex = [r for r in rs if not r["over"]]
            tally.append(f"| {part} | {band} | {len(rs)} | {len({r['verse'] for r in rs})} | "
                         f"{sum('S-a' in r['cls'] for r in rs)} | {sum(r['clause'] for r in rs)} | "
                         f"{sum(r['words'] > SPAN[band] for r in rs)} | {sum(r['words'] > 25 for r in rs)} | "
                         f"{sum(r['sk'] == 'toward' for r in rs)} / {sum(r['sk'] == 'away' for r in rs)} | "
                         f"{sum(r['sk'] == 'toward' for r in ex)} / {sum(r['sk'] == 'away' for r in ex)} |")
    esc = lambda s: s.replace("|", "\\|")
    body = ["| part | band | verse | seam class | clause boundary | words | > span | > 25 | Skousen | overridden | joined line (ours) |",
            "|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        body.append(f"| {r['part']} | {r['band']} | {r['verse']} | {'/'.join(sorted(r['cls'])) or 'none'} | "
                    f"{'yes' if r['clause'] else 'no'} | {r['words']} | {'yes' if r['words'] > SPAN[r['band']] else 'no'} | "
                    f"{'yes' if r['words'] > 25 else 'no'} | {r['sk']} | {'yes' if r['over'] else 'no'} | {esc(r['joined'])} |")
    head = ["| part | band | joins | verses | S-a joins | clause-boundary joins | over span | over 25 | Skousen raw toward / away | excluded toward / away |",
            "|---|---|---|---|---|---|---|---|---|---|"]
    intro = [f"# Per-join triage: {', '.join(runs)} against flag off", "",
             "Written by `5-machinery/scripts/join_triage.py` (calibrated: " + "; ".join(f"{b} {r} {'/'.join(sorted(c))} clause={k}"
                                                                         for _p, _bd, b, r, _st, c, k in CAL) + ").",
             "One row per break the flag run removes. Our lines only; Skousen's lines are in the private copy.", "",
             "- **seam class:** the engine's class for the removed break (`none`: no licensed seam there).",
             "- **clause boundary:** S-a, or a finite clause on each side of the old break (a predicate with its own subject, "
             "its verb no -ing form). Read structurally, since the live parse has no morphological features. It also flags "
             "a relative clause inside the joined line, so it over-flags rather than misses.",
             f"- **> span:** past the band's span (oral {SPAN['oral']}, silent {SPAN['silent']} words; atu-method framework.md:138, :143). "
             "Every oral join passes 6.",
             "- **Skousen:** toward means Skousen has no break there either. **overridden:** the verse is in overrides.json or "
             "final-pins.json, and is left out of the excluded count.", ""]
    out.write_text("\n".join(intro + head + tally) + "\n\n" + "\n".join(body) + "\n", encoding="utf-8")
    if priv:
        priv.write_text("\n".join(f"## {k}\n" + "\n".join(v) + "\n" for k, v in sorted(sk_lines.items())), encoding="utf-8")
    print("\n".join(head + tally))
    print(f"{len(rows)} join rows -> {out}" + (f"; Skousen lines for {len(sk_lines)} verses -> {priv}" if priv else ""))


if __name__ == "__main__":
    main()
