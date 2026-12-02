"""Shared helpers for the lever-2 fitness review (read-only on the repo)."""
import json
import subprocess
import functools
from pathlib import Path

REPO = Path(r"C:\Users\bibleman\repos\readers-bofm")
SCR = Path(__file__).resolve().parent
BOOKS = ["1nephi", "2nephi", "jacob", "enos", "jarom", "omni", "words-of-mormon",
         "mosiah", "alma", "helaman", "3nephi", "4nephi", "mormon", "ether", "moroni"]
ID, HEAD, DEPREL, UPOS, LEMMA, FORM, START, END = range(8)

CHAIN = [
    ("45278ed", "base (pre-lever-2)"),
    ("ee9adf6", "PTA fullclass 482"),
    ("4534cce", "pass-1 LDA+BDD"),
    ("93469eb", "PDS 86"),
    ("76dd5fe", "wave-2 LDA+BDD 334"),
    ("53ddb1b", "bake wave-2a into PROD json"),
    ("64b4703", "PDS wave-2b 131"),
    ("79b4083", "PDS wave-2c 216"),
    ("10ce1eb", "LDA+BDD wave-3 29"),
    ("869bfa8", "42 fixes (CSA a37:4 + LDA4 + BDD4)"),
    ("b96f9bf", "wave-5 37 CSA"),
    ("b907034", "WH bare-sub sweep"),
    ("9190831", "and-that sweep"),
    ("09f2834", "150 pure-that"),
    ("7041a6d", "2026-11-30 repair"),
    ("1214e48", "2026-11-30 export level + Alma 34:7"),
    ("WORK", "working tree"),
]


@functools.lru_cache(maxsize=None)
def load_book(commit, book):
    if commit == "WORK":
        return json.loads((REPO / "data/parses/v0-cache" / f"{book}.json").read_text(encoding="utf-8"))
    out = subprocess.run(["git", "-C", str(REPO), "show", f"{commit}:data/parses/v0-cache/{book}.json"],
                         capture_output=True)
    if out.returncode != 0:
        raise RuntimeError(out.stderr.decode("utf-8", "replace"))
    return json.loads(out.stdout.decode("utf-8"))


def verse_tokens(sents):
    """Flatten a verse to {start_char: (head_start_char, deprel, upos, form, sent_index)}.
    head_start_char: -1 = root (HEAD 0); None = HEAD does not resolve inside its sentence."""
    out = {}
    for si, sent in enumerate(sents):
        by_id = {}
        for t in sent:
            by_id.setdefault(t[ID], t)
        for t in sent:
            h = t[HEAD]
            if h == 0:
                hs = -1
            elif h in by_id:
                hs = by_id[h][START]
            else:
                hs = None
            out[t[START]] = (hs, t[DEPREL], t[UPOS], t[FORM], si)
    return out
