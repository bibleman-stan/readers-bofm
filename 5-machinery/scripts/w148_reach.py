"""Reach of SEAM_W130 as w148 (a) / w152 (a) / w145 (a) build it (W130_TRAILING_ADJUNCT_JOIN): every oral and silent line
that differs between a build with the switch off and one with it on, verse by verse, with Skousen's mark at each break
the switch removes or adds. Read-only; nothing here publishes.

  toward   the switch removes a break where Skousen joins, or adds one where he breaks
  away     the reverse
  n.a.     Skousen has no aligned word there (no Skousen file, or the word is not in his text)

Each changed break is typed from the engine's own parse (a61 applied, the build's repairs run), at the phrase that opens
the line the break started: 'cprep' - the phrase holds a complex preposition the parse tags VERB ("according to",
"concerning": seam_sim._w130_cprep); 'content' - a noun in it takes a content clause (seam_sim._w148_content); 'relative' -
a relative clause (acl:relcl) inside it; 'plain' - none of these (the class SEAM_W130 already joined); 'added' - a break
the switch adds (a break moved). A joined break whose line runs past 25 words is also counted as 'past-proxy' (the
syllable bound, w152 (a)). A third build (--prior DIR: SEAM_W130=1 on the code before this change) marks each change as
'prior' (SEAM_W130 already made it) or 'new'. A fourth (--noshell DIR: SEAM_W130=1 SEAM_W130_SHELL=0) marks a change
'SHELL-ONLY' where it stands only with the content-clause noun's new-referent exemption; --shell-list FILE lists them.

Third-party arrangement: Skousen's marks per line go only to <private.md> (never committed); stdout and --counts carry
counts only.

    PYTHONPATH=../atu-method .venv/Scripts/python.exe 5-machinery/scripts/w148_reach.py <off_dir> <on_dir> <private.md>
        [--prior DIR] [--noshell DIR] [--counts counts.json] [--lines lines.md] [--shell-list shell.txt]
"""
import sys, io, re, json, difflib, contextlib
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))

REPO = Path(__file__).resolve().parents[2]
SK = REPO / "data/text-files/v1-skousen-breaks"
al = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())


def verses(path):
    out, ref = {}, None
    if not Path(path).exists():
        return out
    for ln in Path(path).read_text(encoding="utf-8").splitlines():
        s = ln.strip()
        if re.fullmatch(r"\d+:\d+", s):
            ref = s; out[ref] = []
        elif ref and s:
            out[ref].append(s)
    return out


def opens(lines):
    """word indices that open a line (after the first)"""
    o, n = set(), 0
    for k, ln in enumerate(lines):
        if k:
            o.add(n)
        n += len(ln.split())
    return o


def sk_map(ours, theirs):
    a = [al(w) for ln in ours for w in ln.split()]
    b = [al(w) for ln in theirs for w in ln.split()]
    m = {}
    for blk in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
        for d in range(blk.size):
            m[blk.a + d] = blk.b + d
    return m


def kind_at(ss, lines, sents, n):
    """the class of the phrase opening at word n of the verse's lines, read from the engine's parse"""
    words = [w for x in lines for w in x.split()]
    off = len(al(" ".join(words[:n])))
    v = ss.Verse(lines, sents)
    for s in sents:
        tok = next((x for x in s if v.off.get(id(x)) == off and x.upos != "PUNCT"), None)
        if tok is None:
            continue
        h, by, kids, span = ss._unit_head(s, int(tok.id))
        sub, st = {h}, list(kids.get(h, []))
        while st:
            d = st.pop(); sub.add(d); st += kids.get(d, [])
        if any(ss._w130_cprep(j, by, kids) for j in sub):
            return "cprep"
        if any(by[j].upos in ("NOUN", "PROPN", "PRON", "NUM", "DET") and ss._w148_content(j, by, kids) for j in sub):
            return "content"
        if any((by[j].deprel or "") == "acl:relcl" for j in sub if j != h):
            return "relative"
        return "plain"
    return "unaligned"


def calibrate():
    """m23: a removed break Skousen lacks is toward; an added break he shares is toward"""
    assert opens(["a b", "c d e"]) == {2}
    m = sk_map(["a b c d e"], ["a b c", "d e"])
    assert m[3] == 3 and 3 in opens(["a b c", "d e"])


def main():
    calibrate()
    if len(sys.argv) < 4 or sys.argv[1].startswith("-"):
        print(__doc__); sys.exit(2)
    import seam_sim as ss
    off, on, priv = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    prior = Path(sys.argv[sys.argv.index("--prior") + 1]) if "--prior" in sys.argv else None
    counts_p = Path(sys.argv[sys.argv.index("--counts") + 1]) if "--counts" in sys.argv else None
    lines_p = Path(sys.argv[sys.argv.index("--lines") + 1]) if "--lines" in sys.argv else None
    noshell = Path(sys.argv[sys.argv.index("--noshell") + 1]) if "--noshell" in sys.argv else None
    shell_p = Path(sys.argv[sys.argv.index("--shell-list") + 1]) if "--shell-list" in sys.argv else None
    fname = {ss.g._published_target(b).name: b for b in ss.g.BOOKFILE}
    parsed = {}
    rows = []
    for band in ("oral", "silent"):
        for f in sorted((off / band).glob("*.txt")):
            vo, vn = verses(f), verses(on / band / f.name)
            vp = verses(prior / band / f.name) if prior else {}
            vx = verses(noshell / band / f.name) if noshell else {}
            num = f.name.split("-")[0]
            skf = sorted(SK.glob(f"{num}-*.txt"))
            vs = verses(skf[0]) if skf else {}
            book = fname.get(f.name, re.sub(r"^\d+-|-2020.*$", "", f.stem))
            for ref, lo in vo.items():
                ln_ = vn.get(ref, [])
                if ln_ == lo:
                    continue
                if book not in parsed:
                    with contextlib.redirect_stderr(io.StringIO()):
                        parsed[book] = ss.g.parse_book(book)
                    ss.apply_a61(book, parsed[book])
                c_, v_ = (int(x) for x in ref.split(":"))
                sents = parsed[book].get((c_, v_), [])
                ss.CURRENT_VERSE = f"{book} {ref}"
                words = [w for x in lo for w in x.split()]
                oo, on_ = opens(lo), opens(ln_)
                po = opens(vp[ref]) if prior and ref in vp else None
                xo = opens(vx[ref]) if noshell and ref in vx else None
                sl = vs.get(ref)
                m = sk_map(lo, sl) if sl else {}
                so = opens(sl) if sl else set()
                # the new line holding each word, for the past-proxy count
                line_of, acc = {}, 0
                for x in ln_:
                    k_ = len(x.split())
                    for d in range(k_):
                        line_of[acc + d] = k_
                    acc += k_
                ch = []
                for n in sorted(oo ^ on_):
                    added = n in on_
                    k = "added" if added else kind_at(ss, lo, sents, n)
                    j = m.get(n)
                    sk = "n.a." if j is None else ("toward" if (j in so) == added else "away")
                    pr = None if po is None else ("prior" if (n in po) == added else "new")
                    # shell-only: with the content-clause noun's exemption off (SEAM_W130_SHELL=0) this break is as built off
                    shell = xo is not None and ((n in xo) == (n in oo))
                    ch.append({"n": n, "added": added, "kind": k, "sk": sk, "prior": pr, "shell": shell,
                               "past_proxy": (not added) and line_of.get(n, 0) > ss.OUTER})
                rows.append({"band": band, "ref": f"{book} {ref}", "old": lo, "new": ln_, "sk": sl, "changes": ch})
    summ = {}
    for band in ("oral", "silent"):
        rb = [r for r in rows if r["band"] == band]
        bk = {}
        for r in rb:
            for c in r["changes"]:
                for key in ([c["kind"]] + (["past-proxy"] if c["past_proxy"] else []) + (["shell-only"] if c["shell"] else [])):
                    e = bk.setdefault(key, {"breaks": 0, "new": 0, "toward": 0, "away": 0, "n.a.": 0})
                    e["breaks"] += 1; e[c["sk"]] += 1; e["new"] += c["prior"] == "new"
        summ[band] = {"verses": len(rb), "lines_off": sum(len(r["old"]) for r in rb), "lines_on": sum(len(r["new"]) for r in rb),
                      "breaks_joined": sum(1 for r in rb for c in r["changes"] if not c["added"]),
                      "breaks_added": sum(1 for r in rb for c in r["changes"] if c["added"]),
                      "skousen": {k: sum(1 for r in rb for c in r["changes"] if c["sk"] == k) for k in ("toward", "away", "n.a.")},
                      "verses_with_a_new_change": sum(any(c["prior"] == "new" for c in r["changes"]) for r in rb) if prior else None,
                      "verses_with_a_shell_only_change": sum(any(c["shell"] for c in r["changes"]) for r in rb) if noshell else None,
                      "by_kind": bk}
    print(json.dumps(summ, indent=1))
    tag = lambda c: (f"{c['kind']}{' past-proxy' if c['past_proxy'] else ''}{' SHELL-ONLY' if c['shell'] else ''}"
                     f"{' ' + c['prior'] if c['prior'] else ''}{' MOVED' if c['added'] else ''}")
    if shell_p:     # the joins the new-referent exemption alone releases (our own lines; no Skousen)
        with shell_p.open("w", encoding="utf-8") as fh:
            fh.write("# SEAM_W130: changes that stand only with the content-clause noun's new-referent exemption "
                     "(SEAM_W130_SHELL=0 builds them as the switch-off build)\n\n")
            for r in rows:
                words = [w for x in r["old"] for w in x.split()]
                for c in r["changes"]:
                    if c["shell"]:
                        fh.write(f"{r['ref']} ({r['band']}): {'added' if c['added'] else 'joined'} before "
                                 f"'{' '.join(words[c['n']:c['n'] + 6])}' [{tag(c)}]\n")
    if counts_p:
        counts_p.write_text(json.dumps(summ, indent=1) + "\n", encoding="utf-8")
    priv.parent.mkdir(parents=True, exist_ok=True)
    with priv.open("w", encoding="utf-8") as fh:
        fh.write("# LOCAL ONLY - SEAM_W130 (w148 / w152 / w145) reach with Skousen's mark at each changed break; never commit\n\n")
        for r in rows:
            fh.write(f"## {r['ref']} ({r['band']})\n\n")
            words = [w for x in r["old"] for w in x.split()]
            for c in r["changes"]:
                fh.write(f"- {'added' if c['added'] else 'joined'} before '{' '.join(words[c['n']:c['n'] + 6])}' [{tag(c)}]"
                         f" - Skousen: {c['sk']}\n")
            fh.write("\n  off:\n" + "".join(f"    {x}\n" for x in r["old"]) + "  on:\n" + "".join(f"    {x}\n" for x in r["new"]) + "\n")
    if lines_p:     # our own lines only (public-domain text), no Skousen
        with lines_p.open("w", encoding="utf-8") as fh:
            for r in rows:
                words = [w for x in r["old"] for w in x.split()]
                tags = "; ".join(f"{'+' if c['added'] else '-'}'{' '.join(words[c['n']:c['n'] + 4])}' {tag(c)}"
                                 for c in r["changes"])
                fh.write(f"## {r['ref']} ({r['band']}) - {tags}\n\n")
                fh.write("  off:\n" + "".join(f"    {x}\n" for x in r["old"]) + "  on:\n" + "".join(f"    {x}\n" for x in r["new"]) + "\n")


if __name__ == "__main__":
    main()
