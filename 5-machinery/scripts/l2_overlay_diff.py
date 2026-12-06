"""Line diff of a proposed parse overlay, per book and band - the fold gate's report (atu-method's parse audit, 2026-12-05:
"Prepare SEAM_L2_OVERLAY to take collect.py's output ... Then report a line diff per book through your gate").

    PYTHONPATH=../atu-method .venv/Scripts/python.exe 5-machinery/scripts/l2_overlay_diff.py <overlay.json> <work_dir> \
        <report.md> <private_dir> [--base <existing default run dir>]

Runs seam_sim with the shipped flags twice - without the overlay (or reuses --base) and with SEAM_L2_OVERLAY - and writes:
  <report.md>        per book and band: verses changed, breaks added / removed, Skousen toward / away (counts only), the
                     overlay's applied / skipped-as-stale counts; every changed verse with our before / after lines
  <private_dir>/     Skousen's lines beside ours (third-party arrangement: never committed)
Nothing is folded and nothing is published (publish_edition refuses SEAM_L2_OVERLAY).

Calibration (m23), before any run is read: the differ must find a planted one-break change in a copy of a run, and must
find nothing between a run and itself; a failed calibration exits 2.
"""
import os, re, sys, json, shutil, subprocess, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import skousen_column as sc

REPO = Path(__file__).resolve().parents[2]
SK = REPO / "data/text-files/v1-skousen-breaks"


def book_of(f):
    return re.sub(r"^\d+-|-2020.*$", "", f.stem)


def diff(off, on, band):
    """{book: [(verse, before lines, after lines, added, removed)]}"""
    out = {}
    for f in sorted((off / band).glob("*.txt")):
        A, B = sc.verses(f), sc.verses(on / band / f.name)
        for cv, la in A.items():
            lb = B.get(cv, [])
            if la != lb:
                ba, bb = sc.breaks(la), sc.breaks(lb)
                out.setdefault(book_of(f), []).append((cv, la, lb, len(bb - ba), len(ba - bb)))
    return out


def calibrate(run):
    with tempfile.TemporaryDirectory() as td:
        cp = Path(td) / "cp"
        shutil.copytree(run, cp)
        f = sorted((cp / "oral").glob("*.txt"))[0]
        L = f.read_text(encoding="utf-8").splitlines()
        k = next(i for i, ln in enumerate(L) if ln.strip() and not re.fullmatch(r"\d+:\d+", ln.strip())
                 and i + 1 < len(L) and L[i + 1].strip() and not re.fullmatch(r"\d+:\d+", L[i + 1].strip()))
        L[k:k + 2] = [L[k].rstrip() + " " + L[k + 1].strip()]
        f.write_text("\n".join(L) + "\n", encoding="utf-8")
        if diff(run, run, "oral") or not diff(run, cp, "oral"):
            print("CALIBRATION FAILED - the differ must find a planted join and nothing in a run against itself")
            sys.exit(2)


def run_sim(out, overlay=None):
    env = dict(os.environ)
    env.pop("SEAM_L2_OVERLAY", None)
    if overlay:
        env["SEAM_L2_OVERLAY"] = str(overlay)
    r = subprocess.run([sys.executable, str(REPO / "5-machinery/scripts/seam_sim.py"), str(out)], cwd=REPO, env=env,
                       capture_output=True, text=True, encoding="utf-8")
    if r.returncode != 0:
        print(r.stdout[-1500:], r.stderr[-2500:])
        sys.exit("seam_sim failed")
    return r.stdout


def main():
    a = sys.argv[1:]
    if len(a) < 4:
        print(__doc__); sys.exit(2)
    import os as _os
    overlays = [Path(x) for x in a[0].split(_os.pathsep) if x.strip()]      # applied in this order
    overlay = overlays[0]
    work, report, private = Path(a[1]), Path(a[2]), Path(a[3])
    base = Path(a[a.index("--base") + 1]) if "--base" in a else None
    work.mkdir(parents=True, exist_ok=True); private.mkdir(parents=True, exist_ok=True)
    docs = [json.loads(o.read_text(encoding="utf-8")) for o in overlays]
    ents = [e for d in docs for e in (d.get("corrections") or d.get("entries") or [])]
    doc = {"review": [r for d in docs for r in d.get("review", [])], "failed": [f for d in docs for f in d.get("failed", [])]}
    if base is None:
        base = work / "base"
        run_sim(base)
    calibrate(base)
    on = work / "overlay"
    log = run_sim(on, _os.pathsep.join(str(o) for o in overlays))
    stale = (on / "l2-stale.txt").read_text(encoding="utf-8").split("\n") if (on / "l2-stale.txt").exists() else []
    stale = [s for s in stale if s.strip()]
    lines = [f"# Parse-overlay line diff: {', '.join('`' + o.name + '`' for o in overlays)} (applied in that order)", "",
             f"Entries: {len(ents)} (single-auditor: {sum(1 for e in ents if e.get('single'))}); held for review in the file, "
             f"never applied: {len(doc.get('review', []))}; failed verses in the file: {len(doc.get('failed', []))}; "
             f"skipped as made on another base: {len(stale)}.", "",
             "| book | band | verses | added | removed | Skousen toward / away |", "|---|---|---|---|---|---|"]
    body = []
    for band in ("oral", "silent"):
        d = diff(base, on, band)
        for bk, rows in sorted(d.items()):
            tw = aw = 0
            for cv, la, lb, ad, rm in rows:
                skf = next((f for f in SK.glob("*.txt") if book_of(f).replace("_", "") == bk.replace("_", "")), None)
                S = sc.verses(skf).get(cv) if skf else None
                if S and sc.al(" ".join(S)) == sc.al(" ".join(la)):
                    sb, ba, bb = sc.breaks(S), sc.breaks(la), sc.breaks(lb)
                    tw += len((bb - ba) & sb) + len((ba - bb) - sb)
                    aw += len((bb - ba) - sb) + len((ba - bb) & sb)
            lines.append(f"| {bk} | {band} | {len(rows)} | {sum(r[3] for r in rows)} | {sum(r[4] for r in rows)} | {tw} / {aw} |")
            for cv, la, lb, ad, rm in rows:
                body += [f"- **{bk} {cv}** ({band})", "  - before: " + " / ".join(la), "  - after : " + " / ".join(lb)]
    lines += ["", "## Stale entries (skipped)", ""] + [f"- {s}" for s in stale] + ["", "## Changed verses (our lines)", ""] + body
    report.write_text("\n".join(lines) + "\n", encoding="utf-8")
    # Skousen's lines beside ours: private only
    for band in ("oral", "silent"):
        subprocess.run([sys.executable, str(REPO / "5-machinery/scripts/skousen_column.py"), str(base / band), str(on / band),
                        str(private / f"{overlay.stem}-skousen-{band}.md")], cwd=REPO, capture_output=True)
    print(f"report: {report}; Skousen beside it: {private}")


if __name__ == "__main__":
    main()
