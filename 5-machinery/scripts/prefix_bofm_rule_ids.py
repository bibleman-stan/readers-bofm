"""atu-method m76 / m77 (Stan 2026-12-01: "it's a cognitive aid for ME, not you"; form BOFM-R11):
BoFM rule IDs carry the corpus prefix wherever Stan reads them.

    R19, R13a        -> BOFM-R19, BOFM-R13a
    EP-1             -> BOFM-EP-1
    M4-BoFM-1        -> BOFM-M4-1   (suffix forms move to the front)
    R-INV, R-REL ... -> BOFM-R-INV, BOFM-R-REL  (parse-repair labels: atu-method m78, Stan
                        2026-12-02; the closed list is parse_repair.py's own labels)

The R family is shared with readers-gnt (GNT-R11), so a mention on a line that names another
corpus (GNT, Greek, Hebrew, Tanakh, LXX, Vulgate, readers-gnt …) is NOT changed; it is listed
for a call by hand. Never touched: fenced code, an ID already prefixed, an ID inside a path,
filename or longer word (validate_rule_19, R6-GNT). Records are the caller's to exclude.
Link targets into the canon (`colometry-canon.md#R6: …`) are rewritten to the new heading even
in records - the words of a record stay, its pointers keep working.

    python prefix_bofm_rule_ids.py <file> ...            # dry run: counts + held lines
    python prefix_bofm_rule_ids.py --apply <file> ...
    python prefix_bofm_rule_ids.py --anchors-only --apply <file> ...
    python prefix_bofm_rule_ids.py --calibrate
"""
import argparse, re, sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

SUFFIX = re.compile(r"(?<![\w./\\-])M4-BoFM-(\d+)(?![\w-])")
EP = re.compile(r"(?<![\w./\\-])EP-(\d+)(?![\w-])")
R = re.compile(r"(?<![\w./\\-])R(\d{1,2}[a-z]?)(?![\w-])")
OTHER = re.compile(r"\b(GNT|Greek|Hebrew|Tanakh|TNK|LXX|Vulgate|readers-gnt|readers-tanakh|Matt|Mark|Luke|John|Rom)\b")
ANCHOR = re.compile(r"(colometry-canon\.md#)(R\d{1,2}[a-z]?|EP-\d+|M4-BoFM-\d+)(?=[:>)\s])")
FENCE = re.compile(r"^\s*(```|~~~)")
# parse-repair labels (m78): the closed list defined in parse_repair.py; CROSS-N before CROSS
REPAIR = re.compile(r"(?<![\w./\\-])R-(ASIDE|CC|CMP|CROSS-N|CROSS|INV|NEEDS|REL|THERE|VOC|WLD)(?![\w-])")


def _anchor(m):
    rid = m.group(2)
    if rid.startswith("M4-BoFM-"):
        return m.group(1) + "BOFM-M4-" + rid.rsplit("-", 1)[1]
    return m.group(1) + "BOFM-" + rid


def prefix_line(line):
    line = ANCHOR.sub(_anchor, line)
    # protect link targets already rewritten (…#BOFM-R6: …) from a second pass
    line = SUFFIX.sub(lambda m: f"BOFM-M4-{m.group(1)}", line)
    line = EP.sub(lambda m: f"BOFM-EP-{m.group(1)}", line)
    line = R.sub(lambda m: f"BOFM-R{m.group(1)}", line)
    line = REPAIR.sub(lambda m: f"BOFM-R-{m.group(1)}", line)
    return line


def process(text, anchors_only=False):
    out, n, held, in_fence = [], 0, [], False
    for i, line in enumerate(text.split("\n"), 1):
        if FENCE.match(line):
            in_fence = not in_fence
            out.append(line); continue
        if in_fence:
            out.append(line); continue
        if anchors_only:
            new = ANCHOR.sub(_anchor, line)
        elif OTHER.search(line) and (R.search(line) or EP.search(line) or REPAIR.search(line)):
            new = ANCHOR.sub(_anchor, line)
            held.append((i, line))
        else:
            new = prefix_line(line)
        if new != line:
            n += 1
        out.append(new)
    return "\n".join(out), n, held


def calibrate():
    cases = [
        ("### R19: Cataphoric", "### BOFM-R19: Cataphoric"),
        ("### R13a: Never End", "### BOFM-R13a: Never End"),
        ("### EP-1: \"According To\"", "### BOFM-EP-1: \"According To\""),
        ("### M4-BoFM-1: Subject-Orphan", "### BOFM-M4-1: Subject-Orphan"),
        ("see R6 and R7, then R18a.", "see BOFM-R6 and BOFM-R7, then BOFM-R18a."),
        ("already BOFM-R11 stays", "already BOFM-R11 stays"),
        ("validate_rule_19_ud.py stays; R-REL moves", "validate_rule_19_ud.py stays; BOFM-R-REL moves"),
        ("R-CROSS-N, the twin of R-CROSS", "BOFM-R-CROSS-N, the twin of BOFM-R-CROSS"),
        ("counts[\"R-INV\"] += 1", "counts[\"BOFM-R-INV\"] += 1"),
        ("already BOFM-R-WLD stays", "already BOFM-R-WLD stays"),
        ("R-FOO and R-INVERT are not labels", "R-FOO and R-INVERT are not labels"),
        ("path 1-method/R6.md stays", "path 1-method/R6.md stays"),
        ("[R6](<1-method/colometry-canon.md#R6: Causal Clauses Break>)",
         "[BOFM-R6](<1-method/colometry-canon.md#BOFM-R6: Causal Clauses Break>)"),
        ("R100 and RR6 are not IDs", "R100 and RR6 are not IDs"),
    ]
    for src, want in cases:
        got = prefix_line(src)
        assert got == want, f"calibration: {src!r} -> {got!r}, want {want!r}"
    t, n, held = process("GNT R11 is theirs; BoFM R11 too")
    assert held and "R11" in t and "BOFM-" not in t, "calibration: a mixed-corpus line must be held"
    t, n, _ = process("```\nR6 in code\n```\nR6 here")
    assert t == "```\nR6 in code\n```\nBOFM-R6 here", f"calibration: fence ({t!r})"
    print("calibration ok")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="*")
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--anchors-only", action="store_true")
    ap.add_argument("--calibrate", action="store_true")
    a = ap.parse_args()
    calibrate()
    if a.calibrate:
        return
    for f in a.files:
        p = Path(f)
        raw = p.read_text(encoding="utf-8")
        new, n, held = process(raw, a.anchors_only)
        print(f"{f}: {n} lines changed, {len(held)} held for a hand call")
        for i, line in held:
            print(f"   HELD {f}:{i}: {line.strip()[:160]}")
        if a.apply and new != raw:
            p.write_text(new, encoding="utf-8", newline="")


if __name__ == "__main__":
    main()
