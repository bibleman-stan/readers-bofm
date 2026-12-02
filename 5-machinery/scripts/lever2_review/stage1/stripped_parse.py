"""Q2 punctuation-stripped reparse of every verse that carries a net lever-2 edit.

Variant A: the verse text with every PUNCT token's characters blanked.
Variant B: variant A, and the word after a stripped . ; : ? ! is lower-cased unless it is a
           proper noun or "I"/"O" (a capital after a stripped stop is itself a punctuation trace).
Parser: the repo's own (bofm_generate._build_parses = the batched form of _parse_verse; same
pipelines, same archaic normalisation). Asserted equal to _parse_verse on sample verses.
Output: stripped_parses.json  {variant: {"book c:v": [[form, head_word_index, deprel, upos, sent_idx], ...]}}
(head_word_index is the index in the verse's stripped word list; -1 = root).
"""
import sys, io, json, re, time, contextlib
sys.path.insert(0, r"C:\Users\bibleman\repos\readers-bofm\5-machinery\scripts")
from common import BOOKS, load_book, SCR, ID, HEAD, DEPREL, UPOS, FORM, START, END, verse_tokens
import bofm_generate as g


def strip_text(text, sents, lower_after_stop=False):
    chars = list(text)
    toks = [t for s in sents for t in s]
    toks.sort(key=lambda t: t[START])
    prev_stop = False
    for t in toks:
        if t[UPOS] == "PUNCT":
            for i in range(t[START], t[END]):
                chars[i] = " "
            if any(ch in ".;:?!" for ch in t[FORM]):
                prev_stop = True
            continue
        if lower_after_stop and prev_stop and t[UPOS] != "PROPN" and t[FORM] not in ("I", "O") \
                and t[FORM] not in ("God", "Lord", "Christ", "Jesus"):
            chars[t[START]] = chars[t[START]].lower()
        prev_stop = False
    return re.sub(r"\s+", " ", "".join(chars)).strip()


def self_test():
    sents = [[[1, 2, "nsubj", "PRON", "he", "He", 0, 2], [2, 0, "root", "VERB", "go", "went", 3, 7], [3, 2, "punct", "PUNCT", ".", ".", 7, 8]],
             [[1, 2, "cc", "CCONJ", "and", "And", 9, 12], [2, 0, "root", "VERB", "come", "came", 13, 17], [3, 2, "punct", "PUNCT", ",", ",", 17, 18],
              [4, 2, "nsubj", "PROPN", "Nephi", "Nephi", 19, 24]]]
    text = "He went. And came, Nephi"
    assert strip_text(text, sents) == "He went And came Nephi", strip_text(text, sents)       # known-good: no punctuation left
    assert strip_text(text, sents, True) == "He went and came Nephi"
    assert not re.search(r"[.,;:?!]", strip_text(text, sents))
    # known-bad guard: an unstripped text is detected by the same regex
    assert re.search(r"[.,;:?!]", text)
    print("strip self-test OK")


def to_rows(parsed_sents):
    words = [t for s in parsed_sents for t in s]
    idx = {}
    k = 0
    for si, s in enumerate(parsed_sents):
        for t in s:
            idx[(si, int(t.id))] = k
            k += 1
    rows = []
    for si, s in enumerate(parsed_sents):
        for t in s:
            h = int(t.head)
            rows.append([t.form, -1 if h == 0 else idx.get((si, h), -2), t.deprel, t.upos, si])
    return rows


def main():
    self_test()
    edits = json.loads((SCR / "ledger_edits.json").read_text(encoding="utf-8"))
    targets = sorted({(e["book"], e["verse"]) for e in edits})
    print("verses to reparse:", len(targets))
    v0 = {}
    jobs = {}
    for bi, book in enumerate(BOOKS):
        with contextlib.redirect_stdout(io.StringIO()):
            v0[book] = g.read_v0(book)
    for book, verse in targets:
        c, v = (int(x) for x in verse.split(":"))
        text = v0[book][(c, v)]
        sents = load_book("WORK", book)[verse]
        # the cache offsets must index this text
        for t in sents[0][:3]:
            assert text[t[START]:t[END]] == t[FORM], (book, verse, t, text[:40])
        jobs[(0, BOOKS.index(book), c, v)] = strip_text(text, sents, False)
        jobs[(1, BOOKS.index(book), c, v)] = strip_text(text, sents, True)
    # known-good: batched parser == _parse_verse on 3 stripped verses
    sample = list(jobs.items())[:3]
    t0 = time.time()
    batch = g._build_parses(dict(sample))
    for k, txt in sample:
        single = g._parse_verse(txt)
        assert to_rows(single) == to_rows(batch[k]), ("batched != _parse_verse", k)
    print("batched parser == _parse_verse on 3 stripped verses: OK", round(time.time() - t0, 1), "s")
    out = {"A": {}, "B": {}}
    keys = sorted(jobs)
    CH = 150
    for i in range(0, len(keys), CH):
        chunk = {k: jobs[k] for k in keys[i:i + CH]}
        res = g._build_parses(chunk)
        for k, sents in res.items():
            var, bi, c, v = k
            out["AB"[var]][f"{BOOKS[bi]} {c}:{v}"] = {"text": jobs[k], "rows": to_rows(sents)}
        print(f"  parsed {min(i + CH, len(keys))}/{len(keys)}  {round(time.time() - t0)}s", flush=True)
    (SCR / "stripped_parses.json").write_text(json.dumps(out), encoding="utf-8")
    print("wrote stripped_parses.json")


if __name__ == "__main__":
    main()
