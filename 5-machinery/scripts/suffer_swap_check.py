"""suffer -> allow, read from the parse (Stan 2026-12-06: "we agreed to swap out suffer for allow"; Alma 48:24 "could not
suffer to lay down their lives" was missed). The live parse's suffer-forms split by grammar:
  PERMISSION  a passive auxiliary on the verb, an xcomp, a clause marked "to", or a content clause (ccomp / parataxis)
              marked "that"                 - "suffer the law to be altered", "were suffered to depart"
  ENDURANCE   a noun object only, nothing, or a purpose clause (advcl "that he might")
              - "suffer death", "suffereth according to the flesh that he might take upon him" (Alma 7:13)
--write derives data/parses/suffer-permission.json ("book c:v" -> ordinals of the verse's suffer-forms, in order), which
build_book.mark_suffer reads; build_book's older text frames (suffer that / suffer them to / suffer <person> … that) still
run. Without --write it checks the build: every parse-PERMISSION form must come out "allow", and it lists every swapped
form the parse reads as ENDURANCE (the older text frames' calls) for reading. Calibration (m23) is asserted: Alma 48:24
and Mosiah 2:12 must swap; Mosiah 17:10, Alma 33:22 and Alma 7:13 must not.

    PYTHONPATH=../atu-method .venv/Scripts/python.exe 5-machinery/scripts/suffer_swap_check.py [--write]
"""
import sys, io, re, json, contextlib
from collections import defaultdict
from pathlib import Path
R = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(R)); sys.path.insert(0, str(R / "5-machinery/scripts"))
sys.stdout.reconfigure(encoding="utf-8")

BOOKS = ["1nephi", "2nephi", "jacob", "enos", "jarom", "omni", "words-of-mormon", "mosiah", "alma", "helaman",
         "3nephi", "4nephi", "mormon", "ether", "moroni"]
FORM = re.compile(r"\b(suffer|suffered|suffereth)\b", re.I)
OUT = R / "data/parses/suffer-permission.json"


def parse_classes():
    import bofm_generate as g
    out = {}
    for bk in BOOKS:
        with contextlib.redirect_stderr(io.StringIO()), contextlib.redirect_stdout(io.StringIO()):
            p = g.parse_book(bk)
        for (c, v), item in p.items():
            sents = item.get("sentences") if isinstance(item, dict) else item
            seq = []
            for s in sents:
                toks = s.get("tokens", s) if isinstance(s, dict) else s
                marks = {(m.head, (m.form or "").lower()) for m in toks if m.deprel == "mark"}
                for t in toks:
                    if not FORM.fullmatch(t.form or ""):
                        continue
                    kids = [k for k in toks if k.head == t.id]
                    seq.append(any(k.deprel == "aux:pass" for k in kids) or any(
                        k.deprel == "xcomp" or (k.deprel in ("ccomp", "advcl", "acl", "parataxis") and (k.id, "to") in marks)
                        or (k.deprel in ("ccomp", "parataxis") and (k.id, "that") in marks) for k in kids))
            if seq:
                out[f"{bk} {c}:{v}"] = seq
    return out


def v5_verses():
    out = {}
    for line in (R / "booklist.txt").read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        bid, path = line.split()[:2]
        from edition_paths import pregold_of
        path = pregold_of(path)   # booklist names the reader's edition; measure pre-gold
        cur = None
        for l in (R / path).read_text(encoding="utf-8").splitlines():
            m = re.fullmatch(r"(\d+):(\d+)", l.strip())
            if m:
                cur = f"{bid} {m.group(1)}:{m.group(2)}"; out[cur] = []; continue
            if cur and l.strip():
                out[cur].append(l)
    return out


def built_flags(bb, lines, key, sl):
    """Per suffer-form, in order: does the line view come out as an allow-form?"""
    flags = []
    for l in bb.mark_suffer(lines, key):
        html = bb.apply_swaps(l, sl)
        for m in re.finditer(r'<span class="swap[^"]*" data-orig="([^"]*)" data-mod="([^"]*)">[^<]*</span>|\b(suffer|suffered|suffereth)\b', html, re.I):
            if m.group(3):
                flags.append(False)
            elif FORM.search(m.group(1)):
                flags.append(m.group(2).lower().startswith("allow"))
    return flags


def main():
    pc = parse_classes()
    if "--write" in sys.argv:
        data = {k: [i for i, p in enumerate(seq) if p] for k, seq in sorted(pc.items()) if any(seq)}
        OUT.write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8")
        print(f"wrote {OUT.name}: {sum(len(v) for v in data.values())} permission forms in {len(data)} verses")
    import build_book as bb
    bb._SUFFER_PERM = None
    sl = bb.build_swap_list()
    vv = v5_verses()
    for key, want in {"alma 48:24": True, "mosiah 2:12": True, "mosiah 17:10": False, "alma 33:22": False,
                      "alma 7:13": False}.items():
        f = built_flags(bb, vv[key], key, sl)
        if not f or f[0] != want:
            print(f"CALIBRATION FAILED at {key}: built={f}, parse={pc.get(key)}, want first={want}"); sys.exit(2)
    bad, n = defaultdict(list), 0
    for key, lines in vv.items():
        seq = pc.get(key, [])
        got = built_flags(bb, lines, key, sl)
        if len(seq) != len(got):
            if seq or got:
                bad["count mismatch (parse vs text)"].append(f"{key} parse={len(seq)} text={len(got)}")
            continue
        ctx = re.sub(r"\s+", " ", " ".join(lines))
        offs = [m.start() for m in FORM.finditer(ctx)]
        for i, (perm, sw) in enumerate(zip(seq, got)):
            n += 1
            snip = ctx[max(0, offs[i] - 40):offs[i] + 70]
            if perm and not sw:
                bad["parse PERMISSION, not swapped"].append(f"{key}  …{snip}…")
            elif sw and not perm:
                bad["swapped by a text frame, parse ENDURANCE (read these)"].append(f"{key}  …{snip}…")
    print(f"suffer-forms compared: {n}; swapped: {sum(1 for key, l in vv.items() for f in built_flags(bb, l, key, sl) if f)}")
    for k, v in bad.items():
        print(f"\n== {k}: {len(v)}")
        for s in v:
            print("  ", s)
    if bad.get("parse PERMISSION, not swapped"):
        sys.exit(1)


if __name__ == "__main__":
    main()
