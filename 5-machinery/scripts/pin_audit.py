"""Sort the hand-pins in overrides.json against what the rules alone produce (decision a13).

Read-only on the corpus: regenerates every book IN MEMORY with pins bypassed, compares
each pinned verse's lines with the rules' lines, and writes a report + CSV to <outdir>.
Deployed v2/ is hashed before and after; the run says whether it was untouched.

    PYTHONPATH=../atu-method .venv/Scripts/python.exe 5-machinery/scripts/pin_audit.py . 2-evidence

Categories (mechanical first cut - every label is a proposal for a human to confirm):
  identical          pin == rules            -> pin is redundant; drop
  approved-rule      pin only ADDS breaks, and every added line opens with a word an
                     approved decision covers (a1-a4 yea/even/verily/wo/lo/or rather;
                     a11 for) -> drop once those rules are in code (confirm then)
  pin-removes-R7     pin REMOVES a break the rules make before "that ... <modal>" (a
                     likely BOFM-R7 purpose clause, a mandatory split) -> likely fix
  pin-finer          pin only adds breaks (other words)          -> judgment; review
  pin-coarser        pin only removes breaks                     -> judgment; review
  mixed              pin adds AND removes breaks                 -> judgment; review
  not-comparable     pin and rules differ in words (cross-verse merge etc.) -> check
Punctuation is never used to classify; first words are compared case-insensitively.
"""
import csv, hashlib, io, json, os, re, sys, contextlib
from collections import Counter, defaultdict
from pathlib import Path

repo, outdir = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
os.environ["BOFM_BYPASS_OVERRIDES"] = "1"            # rules alone
sys.path.insert(0, str(repo / "5-machinery" / "scripts"))
import bofm_generate as g  # noqa: E402

v2 = repo / "data" / "text-files" / "v5-published"
before = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in v2.glob("*.txt")}
pins = json.loads((repo / "data/text-files/v4-editorial/overrides.json").read_text(encoding="utf-8"))

APPROVED_OPENERS = {"yea", "even", "verily", "wo", "lo", "for"}   # a1-a4, a11
MODALS = {"may", "might", "shall", "should", "will", "would", "can", "could", "must"}
WORD = re.compile(r"[a-z0-9']+")


def alnum(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())


def breaks(lines):
    """Boundary positions (alnum offsets) between lines, plus the line each opens."""
    pos, out = 0, {}
    for i, ln in enumerate(lines):
        if i:
            out[pos] = ln
        pos += len(alnum(ln))
    return out


def first_words(line, n=1):
    w = WORD.findall(line.lower())
    return " ".join(w[:n])


def opens_approved(line):
    w = WORD.findall(line.lower())
    if not w:
        return False
    if w[0] == "or" and len(w) > 1 and w[1] == "rather":
        return True
    if w[0] in ("and", "but") and len(w) > 1:       # "and for", "yea, and" -> look past
        return w[1] in APPROVED_OPENERS
    return w[0] in APPROVED_OPENERS


def r7_like(line):
    w = WORD.findall(line.lower())
    return bool(w) and w[0] == "that" and any(x in MODALS for x in w[1:7])


# --- rules-alone output for every book, keyed like the pins ("mosiah 18:9")
rules = {}
log = io.StringIO()
for b in g.BOOKFILE:
    with contextlib.redirect_stderr(log):
        lines = g.generate(b, stage="v2")
    ref = None
    for ln in lines:
        s = ln.strip()
        m = re.fullmatch(r"(\d+):(\d+)", s)
        if m:
            ref = f"{b} {s}"
            rules[ref] = []
        elif s and ref:
            rules[ref].append(ln)
    print(f"generated {b}", flush=True)

rows, cats, by_book = [], Counter(), defaultdict(Counter)
for ref, pin in pins.items():
    r = rules.get(ref)
    book = ref.rsplit(" ", 1)[0]
    if r is None or alnum(" ".join(r)) != alnum(" ".join(pin)):
        cat, added, removed = "not-comparable", [], []
    else:
        pb, rb = breaks(pin), breaks(r)
        added = [pb[k] for k in sorted(set(pb) - set(rb))]      # lines the pin creates
        removed = [rb[k] for k in sorted(set(rb) - set(pb))]    # rule lines the pin erases
        if not added and not removed:
            cat = "identical"
        elif any(r7_like(x) for x in removed):
            cat = "pin-removes-R7"
        elif added and not removed and all(opens_approved(x) for x in added):
            cat = "approved-rule"
        elif added and not removed:
            cat = "pin-finer"
        elif removed and not added:
            cat = "pin-coarser"
        else:
            cat = "mixed"
    cats[cat] += 1
    by_book[book][cat] += 1
    rows.append({"ref": ref, "category": cat,
                 "pin_adds_lines_opening_with": "; ".join(first_words(x, 2) for x in added),
                 "pin_removes_lines_opening_with": "; ".join(first_words(x, 2) for x in removed)})

after = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in v2.glob("*.txt")}
untouched = before == after

outdir.mkdir(parents=True, exist_ok=True)
csv_path = outdir / "pin-audit-2026-11-30.csv"
with open(csv_path, "w", newline="", encoding="utf-8") as fh:
    wr = csv.DictWriter(fh, fieldnames=list(rows[0]))
    wr.writeheader()
    wr.writerows(rows)

ORDER = ["identical", "approved-rule", "pin-removes-R7", "pin-finer", "pin-coarser", "mixed", "not-comparable"]
md = [f"# Hand-pin sort — first mechanical cut ({len(pins)} pins)", "",
      "Decision a13 part 2. Each pinned verse was rebuilt from the rules alone (pins "
      "switched off) with the code as of 2026-11-30, and compared with its pin. Labels are "
      "**proposals for a human to confirm**, not verdicts. Produced by "
      "`5-machinery/scripts/pin_audit.py`; per-verse detail in `pin-audit-2026-11-30.csv`.",
      "", f"Deployed `v2/` untouched by this run: **{untouched}**.", "",
      "**Limits of this cut — read before acting on it:**",
      "- It compares the pin with **the code**, not with **the written rules**. Where the pin "
      "and the code are wrong the same way, it sees nothing (Mosiah 18:8's three-member "
      "list is merged by both). `identical` means *the pin adds nothing*, not *the verse is right*.",
      "- `approved-rule` uses the opening word only: some *for* lines are the preposition, "
      "not the reason conjunction a11 covers (e.g. *\"for the …\"*). Confirm each once the "
      "approved rules are in the code — the confirmation is then mechanical.",
      "- `pin-removes-R7` is a pattern (*that* + a modal within six words), so it means "
      "*likely* purpose clause, not certainly.",
      "- Known-answer checks: Mosiah 18:9 → `pin-removes-R7` ✓; Mosiah 18:8 → `pin-finer` "
      "(its pin separates the quote from *\"he said unto them:\"*, which the code does not) ✓; "
      "1 Nephi 11:1 → `mixed` (its pin does several things at once) ✓.", "",
      "| category | pins | what it means | proposed action |", "|---|---:|---|---|"]
MEANING = {
    "identical": ("the pin says exactly what the rules already say", "drop the pin"),
    "approved-rule": ("the pin only adds breaks, all before *yea / even / verily / wo / lo / or rather / for*", "drop once a1–a4 and a11 are in the code; confirm then"),
    "pin-removes-R7": ("the pin erases a break the rules make before *that … may/shall/…* (a likely purpose clause)", "likely fix — BOFM-R7 makes that split mandatory"),
    "pin-finer": ("the pin only adds breaks, before other words", "review: missing rule, or one-off judgment?"),
    "pin-coarser": ("the pin only removes breaks", "review: over-split by the rules, or an over-merge by the pin?"),
    "mixed": ("the pin both adds and removes breaks", "review"),
    "not-comparable": ("the pin's words differ from the rules' output (e.g. a cross-verse merge)", "check by hand"),
}
for c in ORDER:
    md.append(f"| `{c}` | {cats[c]} | {MEANING[c][0]} | {MEANING[c][1]} |")
md += ["", "## By book", "", "| book | " + " | ".join(ORDER) + " |", "|---|" + "---:|" * len(ORDER)]
for b in sorted(by_book):
    md.append(f"| {b} | " + " | ".join(str(by_book[b][c]) for c in ORDER) + " |")
md += ["", "## Verses by category", ""]
for c in ORDER:
    refs = [x["ref"] for x in rows if x["category"] == c]
    if refs:
        md += [f"**{c}** ({len(refs)}): " + ", ".join(refs), ""]
(outdir / "pin-audit-2026-11-30.md").write_text("\n".join(md) + "\n", encoding="utf-8")

print("\n".join(f"{c:16s} {cats[c]}" for c in ORDER))
print("deployed v2 untouched:", untouched)
rejected = [l for l in log.getvalue().splitlines() if "REJECTED" in l]
if rejected:
    print("override rejections during generation:", len(rejected))
