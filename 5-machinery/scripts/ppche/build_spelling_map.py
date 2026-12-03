"""m109: an Early Modern spelling map from the EarlyPrint sample (MorphAdorner's standard spellings).

EarlyPrint's <w reg="..."> keeps archaic forms ("loveth", "seekest") and standardises print conventions
("fauour" -> "favour", "vnto" -> "unto"). MorphAdorner itself needs Java, which this machine lacks; its
output, the EarlyPrint TEI, does not. For each lower-cased original form the most frequent single-word
regularisation is kept, only where it differs and is seen at least MIN times. Used only to normalise text
FED TO STANZA; gold trees are never changed.

    python 5-machinery/scripts/ppche/build_spelling_map.py
writes <substrate>/ppche-work/spelling-map.json (private: EarlyPrint-derived)
"""
import re, json, sys
from collections import Counter, defaultdict
from pathlib import Path

SUB = Path.home() / "Dropbox/bom-reader-private/substrate"
EP = SUB / "emode-substrate/earlyprint-sample"
OUT = SUB / "ppche-work/spelling-map.json"
MIN = 3
W = re.compile(r'<w\b([^>]*)>([^<]+)</w>')
REG = re.compile(r'\breg="([^"]+)"')   # EarlyPrint writes reg only where it differs: no reg = kept as is


def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    seen = defaultdict(Counter)
    files = [f for f in EP.rglob("*.xml") if ".git" not in f.parts]
    for n, f in enumerate(files, 1):
        for attrs, orig in W.findall(f.read_text(encoding="utf-8", errors="replace")):
            mreg = REG.search(attrs)
            o = orig.strip().lower()
            r = mreg.group(1).strip().lower() if mreg else o
            if o and r and " " not in r and re.fullmatch(r"[a-z'\-]+", o) and re.fullmatch(r"[a-z'\-]+", r):
                seen[o][r] += 1
        if n % 50 == 0:
            print(n, len(files), len(seen), flush=True)
    m = {}
    for o, c in seen.items():
        r, k = c.most_common(1)[0]          # identity counted too: "thee" is usually kept as "thee"
        if r != o and k >= MIN:
            m[o] = r
    OUT.write_text(json.dumps(m, ensure_ascii=False, sort_keys=True), encoding="utf-8")
    # calibration: forms the map must standardise and archaic forms it must keep
    for o, r in (("vnto", "unto"), ("fauour", "favour"), ("heauen", "heaven"), ("euery", "every"), ("vpon", "upon")):
        assert m.get(o) == r, f"calibration: {o} -> {m.get(o)} (want {r})"
    for keep in ("loveth", "seekest", "hath", "doth", "thee"):
        assert keep not in m, f"calibration: archaic {keep} must be kept, map has {m[keep]}"
    print(f"files {len(files)}; forms mapped {len(m)}; calibration passed; wrote {OUT}")


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    main()
