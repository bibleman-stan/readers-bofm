"""Repair the dash blind spot in the derived Skousen file (data/text-files/v1-skousen-breaks/, local,
gitignored - third-party arrangement). atu-method, 2026-12-03: our text glues "people--Repent" into one
token where Skousen-2009 prints "people, saying: / Repent ye,"; the derivation could not place his break
inside the token and moved it after it. For every derived line ending in a dash-glued token "a--b", the
printed edition decides (pdftotext -layout of raw/Skousen-2009-full.pdf):
  - a printed line ends at "a" and the next begins with "b …" -> his break is before "b": move "b" down;
  - a printed line ends at "b" and the next begins with the derived next line -> the derived line is right;
  - neither found -> unresolved, listed, left as it is.
Calibration (m23): Alma 8:29 must come out "… saying-- / Repent ye," and Alma 20:5 "… unto me-- / Go …".
Run once, on the unrepaired file: once Alma 8:29 is repaired its calibration case no longer occurs, and the
script refuses (by design). Remaining sites are settled by skousen_crosscheck.py --settle (the wiki's extractor).
Writes the repaired files in place only with --write; otherwise reports. Counts and verse names only.

    python 5-machinery/scripts/fix_skousen_dash.py <skousen-full.txt> [--write]
"""
import sys, re
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SK = REPO / "data/text-files/v1-skousen-breaks"
W = lambda s: re.findall(r"[a-z0-9']+", s.lower().replace("--", " "))


def pdf_lines(path):
    out = []
    for ln in Path(path).read_text(encoding="utf-8", errors="replace").splitlines():
        s = re.sub(r"^\s*\d+\s+", "", ln.strip())          # a verse number opening the printed line
        ws = W(s)
        if ws:
            out.append(ws)
    return out


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    P = pdf_lines(sys.argv[1])
    ends = {}
    for i in range(len(P) - 1):
        ends.setdefault(tuple(P[i][-2:]), []).append(i)
    fixed, kept, unresolved, cal = [], 0, [], {}
    for f in sorted(SK.glob("*.txt")):
        L = f.read_text(encoding="utf-8").splitlines()
        cur = None
        changed = False
        for i in range(len(L) - 1):
            s = L[i].strip()
            if re.fullmatch(r"\d+:\d+", s):
                cur = s; continue
            m = re.search(r"(\S+)--([A-Za-z][\w']*)([,;:.!?]*)$", s)
            nxt = L[i + 1].strip()
            if not m or not nxt or re.fullmatch(r"\d+:\d+", nxt):
                continue
            a, b, tail = W(m.group(1))[-1:], m.group(2).lower(), m.group(3)
            before = W(s[:m.start(2)])[-2:]
            after_b = [b] + W(nxt)[:2]
            hit_before = any(P[k + 1][:len(after_b)] == after_b for k in ends.get(tuple(before), []))
            with_b = W(s)[-2:]
            hit_after = any(P[k + 1][:2] == W(nxt)[:2] for k in ends.get(tuple(with_b), []))
            ref = f"{f.name.split('-', 2)[1]} {cur}"
            if hit_before and not hit_after:
                L[i] = L[i].rstrip()[: len(L[i].rstrip()) - len(m.group(2) + tail)].rstrip()
                L[i + 1] = m.group(2) + tail + " " + nxt
                fixed.append(ref); changed = True
                cal[ref] = (L[i], L[i + 1])
            elif hit_after and not hit_before:
                kept += 1
            else:
                unresolved.append(ref)
        if changed and "--write" in sys.argv:
            f.write_text("\n".join(L) + "\n", encoding="utf-8")
    for ref, end, start in (("alma 8:29", "saying--", "Repent"), ("alma 20:5", "me--", "Go")):
        got = cal.get(ref)
        assert got and got[0].endswith(end) and got[1].startswith(start), f"calibration: {ref} must become '…{end} / {start} …' ({got})"
    print(f"dash-glued line ends: repaired {len(fixed)}, confirmed as printed {kept}, unresolved {len(unresolved)}")
    print("unresolved:", ", ".join(unresolved[:40]) + (" …" if len(unresolved) > 40 else ""))
    print("written" if "--write" in sys.argv else "report only (no --write)")


if __name__ == "__main__":
    main()
