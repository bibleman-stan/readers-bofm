"""One chapter, side by side: the published lines next to the w37 simulation's read-aloud lines, every
verse shown (unchanged ones too), each added break with its strength and reasons. Stan's sampling
passage is Mosiah 18 ("I will not be happy until I see better, more granular splits in Mosiah 18";
"That's my random sampling location", 2026-12-02).

    python 5-machinery/scripts/seam_sim_chapter.py <sim_dir> <book> <chapter> <out.md> [<sim_dir_m40_weight>]

<sim_dir> is seam_sim.py output (SEAM_M40=bar); the optional second run (SEAM_M40=weight) adds a note
wherever m40 as a weight would give different lines.
"""
import sys, json, re
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import seam_probe as sp


def words(lines):
    return sum(len(l.split()) for l in lines)


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sim, book, ch, out = Path(sys.argv[1]), sys.argv[2], int(sys.argv[3]), Path(sys.argv[4])
    alt = Path(sys.argv[5]) if len(sys.argv) > 5 else None
    pub = {cv: ls for cv, ls in sp.published(book).items() if cv[0] == ch}
    load = lambda d: {r["ref"]: r for r in json.loads((d / "changed-oral.json").read_text(encoding="utf-8"))}
    sim_r = load(sim)
    alt_r = load(alt) if alt else {}
    summ = json.loads((sim / "summary.json").read_text(encoding="utf-8"))
    name = book[0].upper() + book[1:] if not book[0].isdigit() else book[0] + " " + book[1].upper() + book[2:]

    before = [l for cv in sorted(pub) for l in pub[cv]]
    after = [l for cv in sorted(pub) for l in (sim_r.get(f"{book} {cv[0]}:{cv[1]}") or {"after": pub[cv]})["after"]]
    changed = sum(1 for cv in pub if f"{book} {cv[0]}:{cv[1]}" in sim_r)
    longest = lambda ls: max(len(l.split()) for l in ls)
    L = [f"# {name} {ch}: published lines next to the w46 (a′) simulation (2026-12-02)", "",
         "**Why this chapter.** Stan's sampling passage: *\"I will not be happy until I see better, more granular "
         f"splits in Mosiah 18.\"* Every verse is shown. **Nothing here is published**: the right column is the w37 "
         "simulation (`seam_sim.py`) in the read-aloud band, which governs (wiki w40), under w46 (a′): only grammar "
         "bars a break; m84, the bare member, a67 and a63 are weights; m40's subject bar is on.", "",
         "**How to read it.** A line marked **＋** is a break the new rules add. Under each changed verse, every "
         "added break is listed with its **strength** (the score plus length pressure; 5 is the bar to clear, "
         "*forced* means the line was over 25 words) and the reasons that produced it.", "",
         "| | Published | New rules (read-aloud) |", "|---|---:|---:|",
         f"| lines | {len(before)} | {len(after)} |",
         f"| words per line | {words(before) / len(before):.1f} | {words(after) / len(after):.1f} |",
         f"| longest line (words) | {longest(before)} | {longest(after)} |",
         f"| verses changed | | {changed} of {len(pub)} |", ""]
    mine = [a for a in summ["anchors"] if a.startswith(f"{book} {ch}:") and "oral" in a and "Stan's breaks" in a]
    if mine:
        L += ["**Stan's own lines in this chapter** (anchors in `seam_sim.py`):", ""] + [f"- {a}" for a in mine] + [""]
    for cv in sorted(pub):
        ref = f"{book} {cv[0]}:{cv[1]}"
        r = sim_r.get(ref)
        L.append(f"## {cv[0]}:{cv[1]}" + ("" if r else " — unchanged"))
        L.append("")
        if not r:
            L += [f"    {l}" for l in pub[cv]] + [""]
            continue
        starts = {sp.al(l) for l in pub[cv]}
        new = [("＋ " if sp.al(l) not in starts and not any(sp.al(p).startswith(sp.al(l)) for p in pub[cv]) else "") + l
               for l in r["after"]]
        esc = lambda s: s.replace("|", "\\|")
        L += ["| Published | New rules (read-aloud) |", "|---|---|",
              f"| {'<br>'.join(esc(l) for l in pub[cv])} | {'<br>'.join(esc(l) for l in new)} |", ""]
        for b in r["breaks"]:
            s = "forced" if b["forced"] else b["strength"]
            L.append(f"- break before *{b['word']}*: strength **{s}**; {'; '.join(b['why'])}")
        if alt and (alt_r.get(ref) or {"after": pub[cv]})["after"] != r["after"]:
            L.append(f"- *m40 as a weight would give:* " + " / ".join((alt_r.get(ref) or {"after": pub[cv]})["after"]))
        L.append("")
    # w47: a clause still unsettled is never held silently - list every [undecided] seam left in a
    # line over 13 words (read-aloud band), for review
    import io, contextlib
    import seam_sim as ss, bofm_generate as g
    with contextlib.redirect_stderr(io.StringIO()):
        parse = g.parse_book(book)
    ss.apply_a61(book, parse)          # the a61 overlay the simulation reads
    review = []
    for cv in sorted(pub):
        lines = (sim_r.get(f"{book} {cv[0]}:{cv[1]}") or {"after": pub[cv]})["after"]
        v = ss.Verse(lines, parse.get(cv, []))
        acc = 0
        for ln in lines:
            a, b = acc, acc + len(sp.al(ln)); acc = b
            if len(ln.split()) <= 13:
                continue
            for o, tys, s, i in v.cands:
                if a < o < b:
                    sc, _r, why = ss.score(v, a, o, b, tys, s, i)
                    if sc is None and why and why[0].startswith("[undecided]"):
                        h, by, kids, _sp = ss._unit_head(s, i)
                        noun = by[int(by[h].head)].form if by[h].head and int(by[h].head) in by else ""
                        rest = " ".join(t.form for t in s if int(t.id) >= i)[:70]
                        review.append(f"- **{cv[0]}:{cv[1]}** … {noun} / *{rest}* - {why[0]}")
    L += ["## Review items (w47: unsettled, not split, listed)", ""] + (review or ["None in this chapter."]) + [""]
    # named rows (atu-method on m100, 2026-12-02): seams that qualify but that Stan has not ruled on;
    # step 3 decides them - shown with whether the simulation takes them
    named = [(cv, ph, note) for (b2, cv, ph, note) in getattr(ss, "NAMED_ROWS", []) if b2 == book and cv[0] == ch]
    if named:
        L += ["## Named rows (qualify as a seam; Stan has not ruled; step 3 decides)", ""]
        for cv, ph, note in named:
            lines = (sim_r.get(f"{book} {cv[0]}:{cv[1]}") or {"after": pub[cv]})["after"]
            taken = any(sp.al(l).startswith(sp.al(ph)) for l in lines)
            L.append(f"- **{cv[0]}:{cv[1]}** / *{ph}* - {note}: **{'taken' if taken else 'not taken'}**")
        L.append("")
    if getattr(ss, "JD_ONSET", None) is not None:
        L += [f"*Engine settings:* join-default lowered threshold {'on' if ss.JD_LOW else 'off'}, onset {ss.JD_ONSET} words "
              f"(the canon's BoFM ceiling is 14, framework §2 size); pair-under-one-modal weight "
              f"{'on' if getattr(ss, 'PAIR_MODAL', False) else 'off'}. At a join-default site only the positive signs "
              "(D3, D4, D5) count, against 2, or 1 past the onset (framework §2 step 3).", ""]
    out.write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"{out}: {changed} of {len(pub)} verses changed; lines {len(before)} -> {len(after)}; "
          f"words/line {words(before) / len(before):.1f} -> {words(after) / len(after):.1f}")


if __name__ == "__main__":
    main()
