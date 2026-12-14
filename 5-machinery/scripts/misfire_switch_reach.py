"""A Lane B switch's gate packet (m147 release train): its reach against the default build, both bands, with EVERY changed
break listed - the switch's own (default -> on) and every break where the on-build differs from the published text (v5 -> on),
so a change the default build already carries (held at v5) is never shown in the lines without a bullet (the gap atu-method's
section 13 found at Alma 36:26: the packet showed v5 against on, but listed only default -> on).

    PYTHONPATH=../atu-method SEAM_<SWITCH>=1 python 5-machinery/scripts/misfire_switch_reach.py <off_dir> <on_dir> <label> \
        <private.md> <summary.json>

Per changed verse (default lines != on lines, either band): v5, default and on lines; whole-verse syllables
(seam_sim.line_syllables); its holds - pinned (final-pins.json), switch-gate held, UD-fold held, an edition-flags hold, the
engine's review list - and, per break, published yes/no and Skousen yes/no (PRIVATE: <private.md> only, never committed).
"Would publish" applies publish_edition's apply_pins and hold_drift to a copy of each band (as train_reach.py) and counts the
verses that then differ from v5 and did not under the default build. <summary.json> carries counts and refs only.
"""
import sys, io, json, shutil, tempfile, contextlib
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.stdout.reconfigure(encoding="utf-8")
import switch_reach as sr
import publish_steps as pe            # the pins and holds (publish_edition is imported by nothing)
from edition_paths import PREGOLD
_argv = sys.argv
sys.argv = ["seam_sim.py", "x"]
with contextlib.redirect_stdout(io.StringIO()):
    import seam_sim as ss
sys.argv = _argv
REPO = HERE.parents[1]


def calibrate():
    """m23: a break the default already has and v5 lacks is listed under v5 -> on and not under default -> on."""
    pub, off, on = ["a bb c d"], ["a bb", "c d"], ["a bb", "c", "d"]
    own, vs5 = marks(off, on, pub, set(), True), marks(pub, on, pub, set(), True)
    assert [k["at"] for k in own] == ["a bb c / d"] and sorted(k["at"] for k in vs5) == ["a bb / c d", "a bb c / d"], \
        f"calibration: break lists ({own}, {vs5})"
    assert ss.line_syllables(["even", "that", "he", "should", "baptize", "the", "Messiah", "with", "water"]) >= 9


def marks(a, b, pub, sk, sk_ok):
    """added / removed breaks from lines a to lines b, each with published and Skousen marks"""
    ba, bb, bp = sr.breaks(a), sr.breaks(b), sr.breaks(pub)
    out = []
    for kind, ps in (("added", sorted(bb - ba)), ("removed", sorted(ba - bb))):
        for p in ps:
            out.append({"kind": kind, "at": sr.at(a if kind == "removed" else b, p), "pub": p in bp,
                        "sk": (p in sk) if sk_ok else None})
    return out


def published_diff(build, band):
    """{verse} that differ from v5-pregold after pins and holds, on a copy of build's band (train_reach.py's test)"""
    with tempfile.TemporaryDirectory() as td:
        tdir = Path(td) / band
        shutil.copytree(build / band, tdir)
        if (build / "review-held.txt").exists():
            shutil.copyfile(build / "review-held.txt", Path(td) / "review-held.txt")
        with contextlib.redirect_stdout(io.StringIO()):
            pe.apply_pins(tdir)
            pe.hold_drift(tdir)
        out = set()
        for f in sorted(tdir.glob("*-v5.txt")):
            num = f.name.split("-")[0]
            a, b = sr.verses(f), sr.verses(PREGOLD / f.name)
            out |= {f"{sr.KEYS[num]} {k}" for k in a if a[k] != b.get(k)}
        return out


def lines_of(d, band, ref):
    bk, c = ref.split()
    num = {v: k for k, v in sr.KEYS.items()}[bk]
    f = sorted((Path(d) / band).glob(f"{num}-*.txt"))
    return sr.verses(f[0]).get(c, []) if f else []


def main():
    calibrate()
    a = sys.argv[1:]
    if len(a) < 5:
        print(__doc__); sys.exit(2)
    off_dir, on_dir, label, priv, summ = Path(a[0]), Path(a[1]), a[2], Path(a[3]), Path(a[4])
    rd = lambda p: {k.strip() for k in p.read_text(encoding="utf-8").splitlines() if k.strip() and not k.startswith("#")} \
        if p.exists() else set()
    pinned = set(json.loads(pe.PINS.read_text(encoding="utf-8"))["pins"])
    sgh, udh = rd(HERE / "switch-gate-held.txt"), rd(HERE / "ud-fold-held.txt")
    efh = set(json.loads((HERE / "edition-flags.json").read_text(encoding="utf-8")).get("holds", {}))
    review = lambda d: rd(d / "review-held.txt") | rd(d / "outer-review.txt")
    rv_on, rv_off = review(on_dir), review(off_dir)
    sk_dir = REPO / "data/text-files/v1-skousen-breaks"
    rows = sr.compare(off_dir, on_dir, sk_dir if sk_dir.exists() else None)
    pub_base = {b: published_diff(off_dir, b) for b in ("oral", "silent")}
    pub_on = {b: sorted(published_diff(on_dir, b) - pub_base[b]) for b in ("oral", "silent")}
    yn = lambda b: "-" if b is None else ("yes" if b else "no")
    P = [f"# {label}: reach against the default build (PRIVATE - Skousen per break; never commit)", "",
         "Every changed break is listed: **own** = default -> on (what the switch does); **v5** = v5 -> on (every break where "
         "the on-build differs from the published text, the default's held changes included).", ""]
    S = {"label": label, "bands": {}, "verses": []}
    for band in ("oral", "silent"):
        R = [r for r in rows if r["band"] == band]
        syl = 0
        body = []
        for x in R:
            ref = x["ref"]
            sk_lines = None
            if x["sk_ok"]:
                bk, c = ref.split()
                num = {v: k for k, v in sr.KEYS.items()}[bk]
                skf = sorted(sk_dir.glob(f"{num}-*.txt"))
                sk_lines = sr.verses(skf[0]).get(c) if skf else None
            sk = sr.breaks(sk_lines) if sk_lines else set()
            own = marks(x["off"], x["on"], x["pub"], sk, x["sk_ok"])
            vs5 = marks(x["pub"], x["on"], x["pub"], sk, x["sk_ok"])
            words = " ".join(x["on"]).split()
            vsyl = ss.line_syllables(words)
            syl += vsyl
            holds = (["PINNED (publish takes Stan's lines)"] if ref in pinned else []) \
                + (["switch-gate held"] if ref in sgh else []) + (["UD-fold held"] if ref in udh else []) \
                + (["edition-flags hold"] if ref in efh else []) + (["REVIEW TIER (publish keeps v5)"] if ref in rv_on else []) \
                + (["NEW REVIEW"] if ref in rv_on and ref not in rv_off else []) \
                + (["WOULD PUBLISH"] if ref in pub_on[band] else [])
            body += [f"### {band} {ref} [{label}] " + " ".join(holds), "", f"whole verse: {len(words)} words, {vsyl} syllables",
                     "", "v5 (published):"] + [f"    {s}" for s in x["pub"]] + ["default build:"] \
                + [f"    {s}" for s in x["off"]] + ["on-build:"] + [f"    {s}" for s in x["on"]]
            body += [f"- own {k['kind']} `{k['at']}` - published {yn(k['pub'])}; Skousen {yn(k['sk'])}" for k in own]
            body += [f"- v5 {k['kind']} `{k['at']}` - " + ("the switch's own" if any(
                o["kind"] == k["kind"] and o["at"] == k["at"] for o in own) else "the default build's (held at v5)")
                + f"; Skousen {yn(k['sk'])}" for k in vs5] + [""]
            S["verses"].append({"band": band, "ref": ref, "holds": holds, "words": len(words), "syllables": vsyl,
                                "pub": x["pub"], "off": x["off"], "on": x["on"],
                                "own": [{"kind": k["kind"], "at": k["at"], "pub": k["pub"]} for k in own],
                                "v5": [{"kind": k["kind"], "at": k["at"]} for k in vs5]})
        c = sr.counts(rows, band)
        c.update({"syllables": syl, "would_publish": pub_on[band]})
        S["bands"][band] = c
        P += [f"## {band}: {len(R)} verses, {syl} syllables (whole verses); own breaks added {c['added']}, removed "
              f"{c['removed']}; published toward {c['pub_toward']} / away {c['pub_away']}; Skousen toward {c['sk_toward']} / "
              f"away {c['sk_away']}; would publish after pins and holds: {len(pub_on[band])} "
              f"({', '.join(pub_on[band]) or 'none'})", ""] + body
    S["new_review"] = sorted(rv_on - rv_off)
    S["left_review"] = sorted(rv_off - rv_on)
    P += ["## review list", "", f"newly in review: {', '.join(S['new_review']) or 'none'}",
          f"left review: {', '.join(S['left_review']) or 'none'}", ""]
    priv.parent.mkdir(parents=True, exist_ok=True)
    priv.write_text("\n".join(P) + "\n", encoding="utf-8")
    summ.write_text(json.dumps(S, indent=1, ensure_ascii=False), encoding="utf-8")
    print(label, {b: (S["bands"][b]["verses"], S["bands"][b]["syllables"], len(S["bands"][b]["would_publish"]))
                  for b in S["bands"]}, "new review", len(S["new_review"]))


if __name__ == "__main__":
    main()
