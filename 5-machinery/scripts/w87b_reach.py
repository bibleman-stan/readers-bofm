"""SEAM_W87B's reach and gate packet: every verse the switch changes, in both bands, as whole verses - the published (v5)
lines beside the switch-on lines, with syllable counts - and, for the read-aloud band (the edition's), whether the change
would publish once publish_edition's holds and Stan's pins are applied.

    PYTHONPATH=../atu-method .venv/Scripts/python.exe 5-machinery/scripts/w87b_reach.py <off run> <on run> <packet.md> \
        [--named "2nephi 8:15,..."]

<off run> / <on run>: seam_sim run folders (each with oral/ and silent/), the same code with SEAM_W87B unset and =1.
Our own lines only: no third-party arrangement is read or written.
"""
import argparse, json, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import seam_sim as ss                    # noqa: E402  (line_syllables: the engine's own count)
import publish_steps as pe               # noqa: E402  (the pins and holds; publish_edition is imported by nothing)

REPO = Path(__file__).resolve().parents[2]
_norm = lambda x: re.sub(r"[^a-z0-9]", "", x.lower())


def read(folder):
    out = {}
    for f in sorted(Path(folder).glob("*-v5.txt")):
        book = _norm(re.sub(r"^\d+-|-2020.*$", "", f.stem))
        cur = None
        for ln in f.read_text(encoding="utf-8").split("\n"):
            m = re.fullmatch(r"(\d+):(\d+)", ln.strip())
            if m:
                cur = f"{book} {m.group(1)}:{m.group(2)}"; out[cur] = []
            elif ln.strip() and cur:
                out[cur].append(ln.strip())
    return out


def syl(line):
    return ss.line_syllables([w for w in line.split() if re.search(r"[A-Za-z0-9]", w)])


def holds(on_run):
    """publish_edition.hold_drift's lists, read as it reads them (the on run's own review list)"""
    h = dict(pe.DRIFT_HELD)
    h.update(json.loads((REPO / "5-machinery/scripts/edition-flags.json").read_text(encoding="utf-8")).get("holds", {}))
    h.update({k: "DASH_HELD" for k in pe._dash_held()})
    rv = Path(on_run) / "review-held.txt"
    if rv.exists():
        h.update({k.strip(): "engine review (w102 (2))" for k in rv.read_text(encoding="utf-8").splitlines() if k.strip()})
    for name, why in (("ud-fold-held.txt", "UD fold hold"), ("switch-gate-held.txt", "switch gate hold")):
        p = REPO / "5-machinery/scripts" / name
        if p.exists():
            h.update({k.strip(): why for k in p.read_text(encoding="utf-8").splitlines() if k.strip() and not k.startswith("#")})
    m140 = REPO / "5-machinery/scripts/m140-released.txt"
    rel = {k.strip() for k in m140.read_text(encoding="utf-8").splitlines() if k.strip() and not k.startswith("#")} \
        if m140.exists() else set()
    return {k: v for k, v in h.items() if k not in rel}


def key_of(ref):
    """'1nephi 10:11' -> the hold / pin key spelling ('1nephi 10:11'): both use the engine's book names"""
    return ref


def block(title, lines):
    return [f"  {title}:"] + [f"    {ln}   ({syl(ln)} syl)" for ln in lines]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("off"); ap.add_argument("on"); ap.add_argument("packet")
    ap.add_argument("--named", default="")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    v5 = read(REPO / "data/text-files/v5-pregold")
    pins = set(json.loads(pe.PINS.read_text(encoding="utf-8"))["pins"]) if pe.PINS.exists() else set()
    H = holds(a.on)
    out, summary = [], []
    for band in ("oral", "silent"):
        off, on = read(Path(a.off) / band), read(Path(a.on) / band)
        changed = [r for r in on if on[r] != off.get(r)]
        summary.append(f"{band}: {len(changed)} verses changed by the switch")
        out += [f"## {band} band: {len(changed)} verses", ""]
        for r in changed:
            if band == "oral":
                if r in pins:
                    status = "pinned (Stan's lines publish; the engine change does not)"
                elif r in H:
                    status = f"held ({H[r]}): published lines kept"
                else:
                    status = "would publish"
            else:
                status = "silent band (measurement only)"
            same_v5 = on[r] == v5.get(r)
            out += [f"### {r} - {status}" + (" - on equals v5" if same_v5 else "")]
            out += ["```"] + block("v5", v5.get(r, [])) + block("off", off.get(r, [])) * (off.get(r) != v5.get(r)) \
                + block("on", on[r]) + ["```", ""]
            if band == "oral":
                summary.append(f"  {r}: {status}{' (on equals v5)' if same_v5 else ''}")
    if a.named:
        on, off = read(Path(a.on) / "oral"), read(Path(a.off) / "oral")
        summary.append("named published breaks (oral): does the switch change the verse (on vs off)?")
        for r in [x.strip() for x in a.named.split(",") if x.strip()]:
            summary.append(f"  {r}: {'changed by the switch' if on.get(r) != off.get(r) else 'not changed by the switch'}"
                           f"{'; v5 differs from off' if off.get(r) != v5.get(r) else ''}; v5: {' / '.join(v5.get(r, []))}"
                           f" || on: {' / '.join(on.get(r, []))}")
    # the pull still rises (atu-method's must-not, asserted in seam_sim's calibration): 6+ words on a name, a joined line
    # past 13 words - the read-aloud break stands with the switch on
    on, off = read(Path(a.on) / "oral"), read(Path(a.off) / "oral")
    out += ["## must-not: the pull still rises (6+ words, joined line past 13 words; break kept with the switch on)", ""]
    for bk, cv, phrase in ss.W87B_RISING:
        r = f"{bk} {cv[0]}:{cv[1]}"
        L = on.get(r, [])
        k = next((n for n, x in enumerate(L) if x.startswith(phrase)), None)
        n = len(L[k - 1].split()) + len(L[k].split()) if k else None
        out += [f"### {r} - '/ {phrase}': " + (f"break kept; the joined line would be {n} words" if k else "BREAK LOST")
                + (" - on equals off" if L == off.get(r) else " - on differs from off"), "```"]
        out += block("v5", v5.get(r, [])) + block("on", L) + ["```", ""]
        summary.append(f"must-not (rising pull) {r} '/ {phrase}': {'kept, joined line would be %d words' % n if k else 'LOST'}"
                       f"{'' if L == off.get(r) else ' (on differs from off)'}")
    Path(a.packet).parent.mkdir(parents=True, exist_ok=True)
    Path(a.packet).write_text("# SEAM_W87B gate packet: v5 vs switch-on, whole verses\n\n" + "\n".join(summary) + "\n\n"
                              + "\n".join(out) + "\n", encoding="utf-8")
    print("\n".join(summary))


if __name__ == "__main__":
    main()
