"""In-memory generate() over a chosen parse cache. Usage: h_lines.py dump <label> <cachedir>
The cache dir is passed via BOFM_V0_CACHE_DIR before import; nothing is written to the repo."""
import sys, os, io, re, json, contextlib
from pathlib import Path
HERE = Path(__file__).resolve().parent
REPO = Path(r"C:\Users\bibleman\repos\readers-bofm")
BOOKS = ["1nephi", "2nephi", "jacob", "enos", "jarom", "omni", "words-of-mormon",
         "mosiah", "alma", "helaman", "3nephi", "4nephi", "mormon", "ether", "moroni"]


def split_verses(lines):
    out, cur = {}, None
    for ln in lines:
        s = ln.strip()
        if re.fullmatch(r"\d+:\d+", s):
            cur = s; out[cur] = []
        elif s and cur is not None:
            out[cur].append(ln.rstrip("\n"))
    return out


assert split_verses(["1:1", "a", "", "1:2", "b", "c"]) == {"1:1": ["a"], "1:2": ["b", "c"]}

if __name__ == "__main__":
    label, cdir = sys.argv[2], sys.argv[3]
    os.environ["BOFM_V0_CACHE_DIR"] = cdir
    for k in ("BOFM_MATRIX", "BOFM_BYPASS_OVERRIDES", "BOFM_R_ASIDE", "BOFM_A51"):
        assert not os.environ.get(k), k
    sys.path.insert(0, str(REPO / "5-machinery" / "scripts"))
    import bofm_generate as g
    assert Path(g.CACHE_DIR) == Path(cdir), g.CACHE_DIR
    out = {}
    for b in BOOKS:
        with contextlib.redirect_stdout(io.StringIO()):
            lines = g.generate(b)
        out[b] = split_verses(lines)
        print(b, len(out[b]), sum(len(v) for v in out[b].values()), flush=True)
    (HERE / f"h_lines_{label}.json").write_text(json.dumps(out), encoding="utf-8")
