"""The publish check for ruled verse cases (atu-nlp-wiki w250; atu-method, 2026-12-10): every case a ruling fixes shows in
the edition, or the publish fails.

    python 5-machinery/scripts/ruled_cases.py [folder]            check (default: v5-published); exit 1 on a failure
    python 5-machinery/scripts/ruled_cases.py --harvest <out.md>  every "a / b" quoted in the rulings that the edition
                                                                  does not break there (for classifying; not enforced)

Enforced: (1) every pin; (2) every verse in stan-overrides.json that is not pinned; (3) ruled-cases.tsv rows marked
"enforce": book c:v <tab> join|break <tab> words (a break is written "a / b") <tab> ruling <tab> enforce|pending."""
import json, re, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
PUBLISHED = REPO / "data/text-files/v5-published"
CASES = REPO / "5-machinery/scripts/ruled-cases.tsv"
al = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())


def verses(folder):
    out = {}
    for f in sorted(Path(folder).glob("*-v5.txt")):
        book = al(re.sub(r"^\d+-|-2020.*$", "", f.stem))
        cv = None
        for ln in f.read_text(encoding="utf-8").splitlines():
            s = ln.strip()
            if re.fullmatch(r"\d+:\d+", s):
                cv = f"{book} {s}"
                out[cv] = []
            elif s and cv:
                out[cv].append(s)
    return out


def _key(k):
    book, cv = k.rsplit(" ", 1)
    return f"{al(book)} {cv}"


def shows(lines, kind, words):
    if kind == "join":
        return any(al(words) in al(x) for x in lines)
    parts = [al(p) for p in words.split(" / ")]
    L = [al(x) for x in lines]
    for n in range(len(L) - len(parts) + 1):
        w = L[n:n + len(parts)]
        if w[0].endswith(parts[0]) and w[-1].startswith(parts[-1]) and w[1:-1] == parts[1:-1]:
            return True
    return False


def check(folder):
    """(failures, pending) - each a list of strings"""
    V = verses(folder)
    bad, pending = [], []
    pins = json.loads((REPO / "data/text-files/v4-editorial/final-pins.json").read_text(encoding="utf-8"))["pins"]
    squash = lambda ls: [re.sub(r"\s+", "", x) for x in ls]
    for k, p in pins.items():
        if squash(V.get(_key(k), [])) != squash(p["lines"]):
            bad.append(f"{k}: pin not shown")
    pinned = {_key(k) for k in pins}
    so = REPO / "5-machinery/scripts/stan-overrides.json"
    ovf = REPO / "data/text-files/v4-editorial/overrides.json"
    if so.exists() and ovf.exists():
        ov = json.loads(ovf.read_text(encoding="utf-8"))
        for k in json.loads(so.read_text(encoding="utf-8"))["verses"]:
            if ov.get(k) and _key(k) not in pinned and squash(V.get(_key(k), [])) != squash(ov[k]):
                bad.append(f"{k}: Stan's override line not shown")
    for k, ls in V.items():                              # an opening bracket never ends a line
        if any(x.endswith(("(", "[")) for x in ls):
            bad.append(f"{k}: a line ends with an opening bracket")
    for row in CASES.read_text(encoding="utf-8").splitlines():
        if not row.strip() or row.startswith("#"):
            continue
        k, kind, words, ruling, state = row.split("\t")
        assert kind in ("join", "break") and state in ("enforce", "pending"), row
        if _key(k) not in V:
            bad.append(f"{k}: no such verse ({ruling})")
        elif not shows(V[_key(k)], kind, words):
            (bad if state == "enforce" else pending).append(f"{k}: {kind} '{words}' not shown ({ruling})")
    return bad, pending


def calibrate():
    v = ["And now I return to an account", "of the wars"]
    assert shows(v, "join", "I return to an account") and not shows(v, "join", "an account of the wars"), "calibration: join"
    assert shows(v, "break", "an account / of the wars") and not shows(v, "break", "I return / to an account"), "calibration: break"
    assert shows(["a b,", "c d,", "e f"], "break", "b / c d / e"), "calibration: three lines"


def harvest(out_path):
    V = verses(PUBLISHED)
    flat = {k: al(" ".join(ls)) for k, ls in V.items()}
    sources = [Path.home() / "work/atu-nlp-wiki/wiki-decision-log.md", REPO.parent / "atu-method/method-decision-log.md",
               REPO.parent / "atu-method/1-method/framework.md", REPO / "bofm-decision-log.md"]
    seen, rows, shown = set(), [], 0
    for f in sources:
        for n, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
            for m in re.finditer(r'"([^"]{5,300})"|\*([^*]{5,300})\*|“([^”]{5,300})”', line):
                q = next(x for x in m.groups() if x)
                if " / " not in q:
                    continue
                parts = [p.strip(" .…") for p in q.split(" / ")]
                whole = al("".join(parts))
                if len(whole) < 12 or whole in seen:
                    continue
                seen.add(whole)
                hits = [k for k, t in flat.items() if whole in t]
                if not 0 < len(hits) <= 3:
                    continue
                if any(shows(V[k], "break", " / ".join(parts)) for k in hits):
                    shown += 1
                    continue
                ids = ", ".join(dict.fromkeys(re.findall(r"\b[wma]\d{1,3}\b", line)))[:60]
                rows.append(f"- **{', '.join(hits)}** `{q}` ({f.parent.name}/{f.name}:{n}{'; ' + ids if ids else ''})")
    M = ["# Breaks quoted in the rulings that the edition does not show (to classify: must-break, must-not, or neither)", "",
         f"- Quoted breaks found in the text: {shown + len(rows)}; shown today: {shown}; not shown: {len(rows)}.",
         "- A must-NOT quoted with a slash belongs in this list when it is correctly joined.", ""] + rows
    Path(out_path).write_text("\n".join(M) + "\n", encoding="utf-8")
    print("quoted", shown + len(rows), "| shown", shown, "| not shown", len(rows))


calibrate()

if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if sys.argv[1:2] == ["--harvest"]:
        harvest(sys.argv[2])
    else:
        bad, pending = check(sys.argv[1] if len(sys.argv) > 1 else PUBLISHED)
        print(f"ruled cases: {len(bad)} failing, {len(pending)} pending")
        for x in bad:
            print("  FAIL", x)
        for x in pending:
            print("  pending", x)
        sys.exit(1 if bad else 0)
