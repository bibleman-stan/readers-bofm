"""Build the a19 reading sheet from a trial report's borderline list (decision a19(c)).
Usage: python short_calibration_sheet.py <trial_report.md> <out_sheet.md>"""
import re, sys

src, out = sys.argv[1], sys.argv[2]
md = open(src, encoding="utf-8").read()
sec = md.split("**Borderline cases (9–16 words)**")[1].split("\n## ")[0]
rows = re.findall(r"- \*\*(\d+:\d+)\*\* \((\d+) words, (joined|split)\): \*(.+?)\* / \*(.+?)\*\s*$", sec, re.M)

KIND = {"because": "reason", "for": "reason", "that": "purpose / that-clause", "insomuch": "result", "if": "if-clause"}
def kind(a, b):
    w = re.findall(r"[A-Za-z']+", b.lower())
    while w and w[0] in ("and", "but", "now", "o"):
        w = w[1:]
    if w and w[0] in KIND:
        return KIND[w[0]]
    if re.search(r"(?i)\bif\b", a.split()[0:3] and " ".join(a.split()[:3]) or ""):
        return "if-clause (main clause follows)"
    return "if-clause (main clause follows)" if re.search(r"(?i)\bif\b", a) else "other"

L = ["# a19 reading sheet — where does \"short\" stop?", "",
     "Decision a19(c), 2026-11-30. Each case is a break the approved rules would make, "
     "shown as the two lines it would produce. **Mark each one: would you keep it as ONE "
     "line (join) or TWO (split)?** Put an `x` in the box. The number for \"short\" is then "
     "set where your *join* answers stop — and if they don't stop cleanly at a number, "
     "that tells us the test should not be a word count alone.", "",
     f"Source: [`mosiah-trial-2026-11-30.md`](mosiah-trial-2026-11-30.md), Mosiah only. "
     f"Current setting: 12 words (cases at 12 or fewer are joined today). Your two reference "
     f"edits from Mosiah 2:21 (16 words, both joined) are listed first.", ""]
L += ["## Your reference calls (already decided by your 2:21 edit)", "",
      "- **2:21** (16 words, purpose) — you **joined**: *by lending you breath, / that ye may live and move and do according to your own will,*",
      "- **2:21** (16 words, if-clause) — you **joined**: *I say, if ye should serve him with all your whole souls / yet ye would be unprofitable servants.*", ""]
cur = None
for ref, n, state, a, b in sorted(rows, key=lambda r: (int(r[1]), [int(x) for x in r[0].split(":")])):
    if n != cur:
        cur = n
        L += ["", f"## {n} words" + ("  *(joined today)*" if int(n) <= 12 else "  *(split today)*"), ""]
    L += [f"- **Mosiah {ref}** · {kind(a, b)}",
          f"  > {a}  ",
          f"  > {b}", ""]
    if re.search(r"(?i)\bthat[,;:]?\s*$", a.strip()):
        L += ["  *Already settled — the first line ends on a joining* that*, which a17 never "
              "allows, so this joins whatever the number. No need to mark.*", ""]
    else:
        L += ["  - [ ] join", "  - [ ] split", ""]
L += ["", "---", "", "When you have marked them, tell me (or just save the file) and the number goes "
      "into the Decision Log under a19."]
open(out, "w", encoding="utf-8").write("\n".join(L) + "\n")
print(f"{len(rows)} cases written to {out}")
