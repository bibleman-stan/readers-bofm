"""Fix the doc-pointer check's flags in evidence docs written by build agents: a bare scratch/private filename is rewritten as
plain words ("the w144-review output"), a repo file named by its bare name gets its full repo path. Reads the validator's
own report, so it fixes exactly what the check flags, and only in the docs named on the command line (or every 2-evidence
doc dated with the given stamp).

    py -3 5-machinery/scripts/unpath_doc_names.py 2026-12-06          # docs whose name holds the stamp
    py -3 5-machinery/scripts/unpath_doc_names.py --check 2026-12-06   # report only

Calibration (m23): a planted bare name in a temp copy is rewritten; a name inside a URL is left alone.
"""
import re, subprocess, sys
from pathlib import Path
R = Path(__file__).resolve().parents[2]
VAL = R / "5-machinery/validators/colometry/validate_doc_pointers.py"


def flagged():
    out = subprocess.run([sys.executable, str(VAL)], capture_output=True, text=True, encoding="utf-8", cwd=R,
                         env={**__import__("os").environ, "PYTHONIOENCODING": "utf-8"}).stdout
    tail = out.split("Violations found", 1)[-1]
    cur, pairs = None, []
    for line in tail.splitlines():
        m = re.match(r"\s{2}(\S.*?): \d+ references?$", line)
        if m:
            cur = m.group(1); continue
        m = re.match(r"\s{4}(\S+?):(\d+)$", line)
        if m and cur:
            pairs.append((cur, m.group(1).replace("\\", "/")))
    return pairs


def repo_path(name):
    if "/" in name:
        return None
    hits = [p for p in R.rglob(name) if ".claude" not in p.parts and ".git" not in p.parts and "private" not in p.parts]
    return hits[0].relative_to(R).as_posix() if len(hits) == 1 else None


def rewrite(text, name):
    full = repo_path(name)
    if full:
        new = f"`{full}`"
    else:
        stem = Path(name).name.rsplit(".", 1)[0]
        kind = "script" if name.endswith((".py", ".sh")) else "output"
        new = f"the {stem} {kind}" if "/" not in name else f"the {stem} file in the private review folder"
    pat = r"`?(?<![\w/.:-])" + re.escape(name) + r"(?![\w])`?"
    return re.sub(pat, new, text)


def calibrate():
    t = "see `w999-probe.txt` and https://x.org/w999-probe.txt"
    r = rewrite(t, "w999-probe.txt")
    assert "the w999-probe output" in r and "https://x.org/w999-probe.txt" in r, r


def main():
    calibrate()
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    stamp = args[0] if args else None
    pairs = [(n, d) for n, d in flagged() if d.startswith("2-evidence/") and (stamp is None or stamp in d)]
    by_doc = {}
    for n, d in pairs:
        by_doc.setdefault(d, set()).add(n)
    for d, names in sorted(by_doc.items()):
        print(d, sorted(names))
        if "--check" in sys.argv:
            continue
        p = R / d
        t = p.read_text(encoding="utf-8")
        for n in sorted(names, key=len, reverse=True):
            t = rewrite(t, n)
        p.write_text(t, encoding="utf-8")


if __name__ == "__main__":
    main()
