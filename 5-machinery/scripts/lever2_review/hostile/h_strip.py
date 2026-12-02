"""Witness 1, built fresh: reparse every verse holding a present June edit with punctuation blanked
(each mark replaced by a space, so character offsets are preserved and words align by start offset).
Variant A: punctuation blanked. Variant B: also lower-case the first letter after a removed . ? !
Uses the repo's own batched parser (_build_parses). Writes only to this scratch folder."""
import sys, json, re, unicodedata, io, contextlib
from collections import Counter, defaultdict
from h_common import *

sys.path.insert(0, str(REPO / "5-machinery" / "scripts"))
import bofm_generate as g

edits = json.load(open(HERE / "h_edits_cls.json"))
pres = [e for e in edits if e.get("cls") and e["fate"] == "present"]
verses = sorted({(e["book"], e["cv"]) for e in pres})
SKOUSEN = {("ether", "1:43"), ("alma", "37:41"), ("alma", "39:11"), ("mosiah", "26:36")}


def is_punct(ch):
    return unicodedata.category(ch).startswith("P") and ch not in "'’"  # keep apostrophes inside words


def strip_a(text):
    return "".join(" " if is_punct(c) else c for c in text)


def strip_b(text):
    out = list(strip_a(text))
    for m in re.finditer(r"[.?!]", text):
        j = m.end()
        while j < len(text) and (text[j].isspace() or is_punct(text[j])):
            j += 1
        if j < len(text) and text[j].isupper() and not (text[j] == "I" and (j + 1 == len(text) or not text[j + 1].isalpha())):
            out[j] = text[j].lower()
    return "".join(out)


# self-tests
assert strip_a("Lo, he came.") == "Lo  he came "
assert len(strip_a("a; b")) == 4
assert strip_b("things. And thus") == "things  and thus"
assert strip_b("Lord. I said") == "Lord  I said"          # pronoun I keeps its capital
assert strip_b("Lord, And") == "Lord  And"               # only after a full stop
assert not any(is_punct(c) for c in strip_a("O Lord; yea, “thus”: (saith) him!"))

if __name__ == "__main__":
    ALLV = (("A", strip_a), ("B", strip_b), ("O", lambda s: s))   # O = control: original text, must reproduce the base parse
    want = sys.argv[1:] or ["A", "B"]
    for variant, fn in [x for x in ALLV if x[0] in want]:
        out = {}
        for book in BOOKS:
            v0 = g.read_v0(book)  # includes Skousen restorations
            todo = {}
            for (b, cv) in verses:
                if b != book or (b, cv) in SKOUSEN:
                    continue
                ch, v = map(int, cv.split(":"))
                text = v0[(ch, v)]
                # the cache's offsets must index this text
                fl = flatten(book_at("WORK", book)[cv])
                assert all(text[t["s"]:t["e"]] == t["form"] for t in fl), (book, cv)
                todo[(ch, v)] = fn(text)
            if not todo:
                continue
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                parsed = g._build_parses(todo)
            for (ch, v), sents in parsed.items():
                out[f"{book} {ch}:{v}"] = [[t.as_list() for t in s] for s in sents]
            print(variant, book, len(todo), flush=True)
        (HERE / f"h_strip_{variant}.json").write_text(json.dumps(out), encoding="utf-8")
