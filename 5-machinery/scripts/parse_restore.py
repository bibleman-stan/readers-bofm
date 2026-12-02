"""Restore the live parse under Stan's rulings a64 (a), a65 (c) and a66 (a), 2026-12-02, into a
SCRATCH copy of data/parses/v0-cache. Never writes the live parse: the line diff is measured and read
first (a64: "measured in scratch first").

Base = the parse before June's lever-2 waves (commit 45278ed). Live = data/parses/v0-cache. Every word
is addressed by its position in the verse, so sentence splits and merges do not move it.

  a66 (a) series follow UD: every word whose base label is `conj` and whose head or label June changed
          goes back to its base head and label.
  a65 (c) a June sentence merge is kept only where the later piece cannot stand alone on its words:
          it opens with a subordinator, or it is speech after a frame (the piece before ends on a
          speech verb). Every other merge returns to the base sentence split. Sentence boundaries the
          2026-11-30 repair put a word off are put back where the base had them.
  a64 (a) structure: with the sentences settled, any word whose head now lies in another sentence,
          on a punctuation mark, or whose root label disagrees with its head, goes back to its base
          value; inside a kept merge, only the later piece's root may hang on the earlier piece (the
          merge applier's numbering shortcut mis-addressed the rest). A kept merge that still does not
          make one tree is undone.

Gate: every sentence written has exactly one root, no cycle, every head inside it; ids 1..n. The script
asserts this and refuses to write otherwise.

    PYTHONPATH=<atu-method> .venv/Scripts/python.exe 5-machinery/scripts/parse_restore.py <scratch_dir>
"""
import json, subprocess, sys
from collections import Counter
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent.parent
LIVE = REPO / "data" / "parses" / "v0-cache"
BASE = "45278ed"
BOOKS = ["1nephi", "2nephi", "jacob", "enos", "jarom", "omni", "words-of-mormon", "mosiah", "alma",
         "helaman", "3nephi", "4nephi", "mormon", "ether", "moroni"]
SUBORDINATORS = {"that", "because", "if", "when", "lest", "though", "although", "unless", "except", "save",
                 "whether", "than", "as", "until", "till", "while", "whereas", "insomuch", "inasmuch",
                 "whither", "where", "which", "who", "whom", "whose", "wherein", "whereby"}
UNDONE_KEPT = []    # verses whose merge the words required but whose link could not be repaired: for a61
SPEECH = {"saying", "said", "saith", "spake", "say", "says", "cried", "answered", "sayeth", "sayest"}


def base_book(book):
    r = subprocess.run(["git", "-C", str(REPO), "show", f"{BASE}:data/parses/v0-cache/{book}.json"],
                       capture_output=True)
    return json.loads(r.stdout.decode("utf-8")) if not r.returncode else None


def flatten(sents):
    """[{'si','id','hp','rel','tok'}] in surface order; hp = head as verse position or 'ROOT'."""
    out = []
    for si, sent in enumerate(sents):
        base = len(out)
        idpos = {t[0]: base + k for k, t in enumerate(sent)}
        for t in sent:
            h = t[1]
            out.append(dict(si=si, id=t[0], hp="ROOT" if h == 0 else idpos.get(h, "BAD"), rel=t[2], tok=list(t)))
    return out


def bounds(fl):
    return {p for p in range(1, len(fl)) if fl[p]["si"] != fl[p - 1]["si"]}


def words(fl, a, b):
    return [x for x in fl[a:b] if x["tok"][3] != "PUNCT"]


def keep_merge(fb, b, segs):
    """a65 (c): does the later piece (base sentence starting at b) fail to stand alone on its words?"""
    later = words(fb, b, next((e for e in sorted(segs) if e > b), len(fb)))
    prev_start = max([0] + [e for e in segs if e < b])
    earlier = words(fb, prev_start, b)
    if later and (later[0]["tok"][5].lower() in SUBORDINATORS or later[0]["tok"][3] == "SCONJ"):
        return "subordinator"
    if earlier and earlier[-1]["tok"][5].lower() in SPEECH:
        return "speech after a frame"
    return None


def valid(fl, seg_of):
    """One root per sentence, heads inside the sentence, no cycles."""
    by = {}
    for p, x in enumerate(fl):
        by.setdefault(seg_of[p], []).append(p)
    for s, ps in by.items():
        if sum(1 for p in ps if fl[p]["hp"] == "ROOT") != 1:
            return False
        if any((fl[p]["hp"] == "ROOT") != (fl[p]["rel"] == "root") for p in ps):
            return False               # a link still labelled "root" is not a repair we can make
        for p in ps:
            h = fl[p]["hp"]
            if h != "ROOT" and (h == "BAD" or seg_of[h] != s):
                return False
        for p in ps:                      # cycle walk
            seen, q = set(), p
            while fl[q]["hp"] != "ROOT":
                if q in seen:
                    return False
                seen.add(q); q = fl[q]["hp"]
    return True


def restore_verse(live, base, stats, cv):
    fl, fb = flatten(live), flatten(base)
    if [x["tok"][5] for x in fl] != [x["tok"][5] for x in fb]:
        stats["verse text differs from base (skipped)"] += 1
        return live
    for x in fl:
        x["rel"] = x["tok"][2]
    revert = set()
    # a66: series back to UD
    for p, (x, y) in enumerate(zip(fl, fb)):
        if y["rel"] == "conj" and (x["hp"], x["rel"]) != (y["hp"], y["rel"]):
            revert.add(p); stats["a66 series member back to UD"] += 1
    # a65: sentence boundaries = base's, minus merges kept on their words
    Lb, Ll = bounds(fb), bounds(fl)
    keep = set()
    for b in sorted(Lb - Ll):
        why = keep_merge(fb, b, Lb)
        if why:
            keep.add(b); stats[f"a65 merge kept ({why})"] += 1
        else:
            stats["a65 merge undone"] += 1
    stats["a64 boundary put back where the base had it"] += len(Ll - Lb)
    target = Lb - keep

    def seg_map(tb):
        seg, s = [], 0
        for p in range(len(fl)):
            if p in tb:
                s += 1
            seg.append(s)
        return seg

    def build(tb, revert):
        seg = seg_map(tb)
        cur = [dict(x) for x in fl]
        for p in revert:
            cur[p]["hp"], cur[p]["rel"] = fb[p]["hp"], fb[p]["rel"]
        changed = True
        while changed:                     # a64: heads that cross a sentence, hang on punctuation, bad roots
            changed = False
            for p, x in enumerate(cur):
                bad = (x["hp"] == "BAD" or (x["hp"] != "ROOT" and seg[x["hp"]] != seg[p])
                       or (x["hp"] != "ROOT" and fl[x["hp"]]["tok"][3] == "PUNCT" and fb[p]["hp"] != x["hp"])
                       or (x["hp"] == "ROOT") != (x["rel"] == "root"))
                # inside a kept merge only the later piece's base root may hang across the base boundary
                if not bad and x["hp"] != "ROOT" and fb[p]["hp"] != "ROOT":
                    bseg = seg_map(Lb)
                    if bseg[x["hp"]] != bseg[p]:
                        bad = True
                if bad and (x["hp"], x["rel"]) != (fb[p]["hp"], fb[p]["rel"]):
                    if fb[p]["hp"] == "ROOT" and x["rel"] != "root" and any(
                            q != p and seg[q] == seg[p] and cur[q]["hp"] == "ROOT" for q in range(len(cur))):
                        continue           # a piece root inside a kept merge keeps a well-formed link
                    cur[p]["hp"], cur[p]["rel"] = fb[p]["hp"], fb[p]["rel"]
                    changed = True
        return cur, seg

    cur, seg = build(target, revert)
    if not valid(cur, seg):
        # a kept merge that does not make one tree is undone
        stats["a64 kept merge undone (no single well-formed tree)"] += len(keep)
        UNDONE_KEPT.append(cv)
        stats["a65 merge undone"] += len(keep)
        keep = set()
        cur, seg = build(Lb, revert)
    if not valid(cur, seg):
        stats["verse falls back wholly to base"] += 1
        return base
    # back to sentence lists with ids 1..n
    out, idmap = [], {}
    for p in range(len(cur)):
        s = seg[p]
        while len(out) <= s:
            out.append([])
        idmap[p] = len(out[s]) + 1
        out[s].append(None)
    for p, x in enumerate(cur):
        t = list(x["tok"])
        t[0] = idmap[p]
        t[1] = 0 if x["hp"] == "ROOT" else idmap[x["hp"]]
        t[2] = x["rel"]
        out[seg[p]][idmap[p] - 1] = t
    if out != live:
        stats["verses changed"] += 1
    return out


def check_book(data):
    for cv, sents in data.items():
        for s in sents:
            ids = [t[0] for t in s]
            assert ids == list(range(1, len(s) + 1)), cv
            assert sum(1 for t in s if t[1] == 0) == 1, f"{cv}: roots"
            assert all(t[1] == 0 or 1 <= t[1] <= len(s) for t in s), f"{cv}: head out of range"
            assert all((t[1] == 0) == (t[2] == "root") for t in s), f"{cv}: root label"
            head = {t[0]: t[1] for t in s}
            for t in s:
                seen, q = set(), t[0]
                while head[q]:
                    assert q not in seen, f"{cv}: cycle"
                    seen.add(q); q = head[q]


def calibrate():
    """m23: an untouched verse stays identical; a merge before a subordinator is kept; a plain
    two-sentence merge is undone; a planted cycle is caught by the gate."""
    s = Counter()
    a = [[[1, 2, "nsubj", "PRON", "he", "He", 0, 2], [2, 0, "root", "VERB", "go", "went", 3, 7]]]
    assert restore_verse(a, a, s, "t") == a
    base = [[[1, 2, "nsubj", "PRON", "he", "He", 0, 2], [2, 0, "root", "VERB", "go", "went", 3, 7]],
            [[1, 2, "nsubj", "PRON", "they", "They", 9, 13], [2, 0, "root", "VERB", "come", "came", 14, 18]]]
    merged = [[[1, 2, "nsubj", "PRON", "he", "He", 0, 2], [2, 0, "root", "VERB", "go", "went", 3, 7],
               [3, 4, "nsubj", "PRON", "they", "They", 9, 13], [4, 2, "conj", "VERB", "come", "came", 14, 18]]]
    assert restore_verse(merged, base, s, "t") == base, "a plain merge must be undone"
    base2 = [[[1, 2, "nsubj", "PRON", "he", "He", 0, 2], [2, 0, "root", "VERB", "go", "went", 3, 7]],
             [[1, 3, "mark", "SCONJ", "that", "That", 9, 13], [2, 3, "nsubj", "PRON", "they", "they", 14, 18],
              [3, 0, "root", "VERB", "come", "came", 19, 23]]]
    merged2 = [[[1, 2, "nsubj", "PRON", "he", "He", 0, 2], [2, 0, "root", "VERB", "go", "went", 3, 7],
                [3, 5, "mark", "SCONJ", "that", "That", 9, 13], [4, 5, "nsubj", "PRON", "they", "they", 14, 18],
                [5, 2, "advcl", "VERB", "come", "came", 19, 23]]]
    assert restore_verse(merged2, base2, s, "t") == merged2, "a merge before a subordinator must be kept"
    try:
        check_book({"t": [[[1, 2, "nsubj", "PRON", "a", "a", 0, 1], [2, 1, "root", "VERB", "b", "b", 2, 3]]]})
        raise SystemExit("calibration: the gate missed a planted bad tree")
    except AssertionError:
        pass
    return True


def main():
    out_dir = Path(sys.argv[1]); out_dir.mkdir(parents=True, exist_ok=True)
    calibrate()
    stats = Counter()
    for book in BOOKS:
        live = json.loads((LIVE / f"{book}.json").read_text(encoding="utf-8"))
        base = base_book(book)
        out = {}
        for cv, sents in live.items():
            out[cv] = restore_verse(sents, base[cv], stats, f"{book} {cv}") if base and cv in base else sents
        check_book(out)
        (out_dir / f"{book}.json").write_text(json.dumps(out), encoding="utf-8")
    (out_dir / "merges-for-a61.json").write_text(json.dumps(UNDONE_KEPT, indent=1), encoding="utf-8")
    print("calibration: ok; every written tree passed the gate")
    for k, v in sorted(stats.items()):
        print(f"  {k}: {v}")


if __name__ == "__main__":
    main()
