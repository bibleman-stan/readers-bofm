"""Publish the edition: lay out the generator's assembled lines (data/text-files/v4-assembled/) with the
w37 seam simulation (seam_sim.py, read-aloud band) and write the result to data/text-files/v5-published/,
which build_book.py and the validators read. Shipped by Stan 2026-12-03 ("ship the preview version;
it's an improvement").

Refuses to write unless every verse's words, headers and order are identical to v4-assembled (only line
breaks may differ) and the simulation's own calibration passed (it exits non-zero otherwise).

    PYTHONPATH=../atu-method .venv/Scripts/python.exe 5-machinery/scripts/publish_edition.py [--dry-run]
then: py -3 build_book.py --all booklist.txt --out books/ ; bump sw.js
"""
import re, sys, shutil, subprocess, tempfile, os, json
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
ASSEMBLED = REPO / "data/text-files/v4-assembled"
PUBLISHED = REPO / "data/text-files/v5-published"
PINS = REPO / "data/text-files/v4-editorial/final-pins.json"
_norm = lambda x: re.sub(r"[^a-z0-9]", "", x.lower())


def apply_pins(folder):
    """Lever-3 per-verse pins (final-pins.json): Stan's per-verse judgment, applied after the simulation; checked
    against the engine on every build and reported where it differs (pin_vs_rules.py). Refuses if a pin's words
    differ from the verse's. Returns the pinned verse names."""
    if not PINS.exists():
        return []
    pins = json.loads(PINS.read_text(encoding="utf-8"))["pins"]
    done = []
    for key, pin in pins.items():
        book, cv = key.rsplit(" ", 1)
        f = next((f for f in Path(folder).glob("*-v5.txt") if _norm(re.sub(r"^\d+-|-2020.*$", "", f.stem)) == _norm(book)), None)
        assert f is not None, f"pin {key}: no book file"
        L = f.read_text(encoding="utf-8").splitlines()
        i = L.index(cv)
        j = i + 1
        while j < len(L) and L[j].strip() and not re.fullmatch(r"\d+:\d+", L[j].strip()):
            j += 1
        old = L[i + 1:j]
        assert " ".join(old).split() == " ".join(pin["lines"]).split(), f"pin {key}: words differ from the verse - refused"
        L[i + 1:j] = pin["lines"]
        f.write_text("\n".join(L) + "\n", encoding="utf-8")
        done.append(key)
    return done


# Verses whose engine lines drifted from v5-published and failed the two-lens audit (atu-method's drift verdict on
# 2ae96b6, 2026-12-03, PASS-WITH-EXCLUSIONS): each keeps its v5 lines (l.144 / m41: "published lines kept
# meanwhile") until its engine fix passes. The lines are read from v5-published at publish time, so they cannot
# drift; words are checked as for a pin.
DRIFT_HELD = {
    # one line of 60 counted words (l.139); loses the licensed break before "because of the excellent qualities";
    # release when the "--but" elliptical conjunct / a61 round 3 fix passes
    "alma 46:40": "drift verdict 2ae96b6: 60-word line",
    # "unto me / of thy seed, upon all the face of the earth" is a fragment (l.127); drops l.128's ruled break;
    # release when the relative-end-outranks-inside fix passes
    "ether 1:43": "drift verdict 2ae96b6: relative-tail fragment",
}


def hold_drift(folder):
    """Put each DRIFT_HELD verse's current v5-published lines into the laid-out folder. Returns the held names."""
    done = []
    for key in DRIFT_HELD:
        book, cv = key.rsplit(" ", 1)
        name = next(f.name for f in PUBLISHED.glob("*-v5.txt") if _norm(re.sub(r"^\d+-|-2020.*$", "", f.stem)) == _norm(book))
        src = (PUBLISHED / name).read_text(encoding="utf-8").splitlines()
        i = src.index(cv); j = i + 1
        while j < len(src) and src[j].strip() and not re.fullmatch(r"\d+:\d+", src[j].strip()):
            j += 1
        keep = src[i + 1:j]
        f = Path(folder) / name
        L = f.read_text(encoding="utf-8").splitlines()
        a = L.index(cv); b = a + 1
        while b < len(L) and L[b].strip() and not re.fullmatch(r"\d+:\d+", L[b].strip()):
            b += 1
        assert " ".join(L[a + 1:b]).split() == " ".join(keep).split(), f"drift hold {key}: words differ - refused"
        L[a + 1:b] = keep
        f.write_text("\n".join(L) + "\n", encoding="utf-8")
        done.append(key)
    return done


def blocks(text):
    out, cur = [], None
    for ln in text.splitlines():
        s = ln.strip()
        if not s:
            continue
        if re.fullmatch(r"\d+:\d+", s):
            cur = [s, []]; out.append(cur)
        elif cur is None:
            out.append([s, []])
        else:
            cur[1].append(s)
    return out


def main():
    dry = "--dry-run" in sys.argv
    if "--pins-only" in sys.argv:          # apply the pins to the current edition, no simulation run
        print("pinned:", ", ".join(apply_pins(PUBLISHED)) or "none"); return
    with tempfile.TemporaryDirectory() as td:
        r = subprocess.run([sys.executable, str(REPO / "5-machinery/scripts/seam_sim.py"), td],
                           cwd=REPO, env=os.environ.copy(), capture_output=True, text=True, encoding="utf-8")
        if r.returncode != 0:
            print(r.stdout[-2000:], r.stderr[-3000:])
            sys.exit("seam_sim failed (calibration or error): nothing written")
        oral = Path(td) / "oral"
        print("pinned:", ", ".join(apply_pins(oral)) or "none")
        print("drift held at v5:", ", ".join(hold_drift(oral)) or "none")
        bad, lines_old, lines_new = 0, 0, 0
        for f in sorted(ASSEMBLED.glob("*-v5.txt")):
            A, B = blocks(f.read_text(encoding="utf-8")), blocks((oral / f.name).read_text(encoding="utf-8"))
            if [x[0] for x in A] != [x[0] for x in B]:
                print(f.name, "verse headers or order differ"); bad += 1; continue
            for x, y in zip(A, B):
                if " ".join(x[1]).split() != " ".join(y[1]).split():
                    print(f.name, x[0], "words differ"); bad += 1
            lines_old += sum(len(x[1]) for x in A); lines_new += sum(len(x[1]) for x in B)
        if bad:
            sys.exit(f"{bad} parity failures: nothing written")
        print(f"parity: words identical in all books; lines {lines_old:,} assembled -> {lines_new:,} published")
        if dry:
            print("dry run: v5-published not written"); return
        for f in sorted(oral.glob("*-v5.txt")):
            shutil.copyfile(f, PUBLISHED / f.name)
        print(f"wrote {PUBLISHED}")


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    main()
