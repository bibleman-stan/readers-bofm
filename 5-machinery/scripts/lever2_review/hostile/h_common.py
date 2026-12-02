"""Hostile-check helpers. Written fresh; does not import the reviewer's code. Read-only on the repo."""
import json, subprocess, functools
from pathlib import Path

REPO = Path(r"C:\Users\bibleman\repos\readers-bofm")
HERE = Path(__file__).resolve().parent
BOOKS = ["1nephi", "2nephi", "jacob", "enos", "jarom", "omni", "words-of-mormon",
         "mosiah", "alma", "helaman", "3nephi", "4nephi", "mormon", "ether", "moroni"]
BASE = "45278ed"
JUNE = ["ee9adf6", "4534cce", "93469eb", "76dd5fe", "53ddb1b", "64b4703", "79b4083", "10ce1eb",
        "869bfa8", "b96f9bf", "b907034", "9190831", "09f2834"]
NOV = ["7041a6d", "1214e48"]
CHAIN = [BASE] + JUNE + NOV + ["WORK"]


def git_list_commits():
    """Every commit that touched v0-cache, oldest first, as git itself reports (full history)."""
    out = subprocess.run(["git", "-C", str(REPO), "log", "--full-history", "--format=%h", "--reverse",
                          "--", "data/parses/v0-cache"], capture_output=True, text=True).stdout.split()
    return out


@functools.lru_cache(maxsize=None)
def book_at(commit, book):
    if commit == "WORK":
        return json.loads((REPO / "data/parses/v0-cache" / f"{book}.json").read_text(encoding="utf-8"))
    r = subprocess.run(["git", "-C", str(REPO), "show", f"{commit}:data/parses/v0-cache/{book}.json"],
                       capture_output=True)
    if r.returncode:
        return None
    return json.loads(r.stdout.decode("utf-8"))


def flatten(sents):
    """Verse -> list of tokens in surface order, each a dict with
    pos (index in verse), si (sentence index), id, hp (head as verse position, 'ROOT', or 'BAD'),
    rel, upos, form, s, e.  Duplicate ids inside a sentence make hp 'DUP' for anything pointing at them."""
    toks = []
    for si, sent in enumerate(sents):
        ids = [t[0] for t in sent]
        base = len(toks)
        idpos = {}
        dup = set()
        for k, t in enumerate(sent):
            if t[0] in idpos:
                dup.add(t[0])
            idpos[t[0]] = base + k
        for k, t in enumerate(sent):
            h = t[1]
            if h == 0:
                hp = "ROOT"
            elif h in dup:
                hp = "DUP"
            elif h in idpos:
                hp = idpos[h]
            else:
                hp = "BAD"
            toks.append(dict(pos=base + k, si=si, id=t[0], hp=hp, rel=t[2], upos=t[3], lemma=t[4],
                             form=t[5], s=t[6], e=t[7]))
    return toks


def surface(toks):
    return [(t["form"], t["s"], t["e"]) for t in toks]


def boundaries(toks):
    return {t["pos"] for t in toks if t["pos"] > 0 and t["si"] != toks[t["pos"] - 1]["si"]}


def ref_norm(book, cv):
    return f"{book} {cv}"


def _selftest():
    v = [[[1, 2, "nsubj", "PRON", "he", "He", 0, 2], [2, 0, "root", "VERB", "go", "went", 3, 7]],
         [[1, 2, "cc", "CCONJ", "and", "And", 9, 12], [2, 0, "root", "VERB", "come", "came", 13, 17]]]
    f = flatten(v)
    assert [t["hp"] for t in f] == [1, "ROOT", 3, "ROOT"], f
    assert boundaries(f) == {2}
    bad = [[[1, 5, "x", "X", "a", "a", 0, 1], [1, 0, "root", "X", "b", "b", 2, 3]]]
    fb = flatten(bad)
    assert fb[0]["hp"] == "BAD"
    dup = [[[1, 0, "root", "X", "a", "a", 0, 1], [1, 1, "x", "X", "b", "b", 2, 3], [2, 1, "x", "X", "c", "c", 4, 5]]]
    assert flatten(dup)[2]["hp"] == "DUP"


_selftest()
