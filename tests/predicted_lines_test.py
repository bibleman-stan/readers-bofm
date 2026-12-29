"""The reader's Lines view takes each chapter's lines from the right table (w454): make_reader.reader_cuts on made-up tables.

    python tests/predicted_lines_test.py [folder holding make_reader.py, default editions/]

Three chapters of made-up words: 1 Nephi 1 (two verses) is finished by Stan and also has predicted rows, 1 Nephi 2 has
predicted rows only, 1 Nephi 3 neither. Each table marks different breaks, so the result says which one was used:
  1. the finished chapter takes Stan's lines in every verse, the predicted rows there count for nothing (in 1:2 he
     has no break and the predicted table has two: the verse has none);
  2. the unfinished chapter takes the predicted lines; 3. the chapter in neither takes Cola;
  4. with no predicted entry in layers.json the unfinished chapter takes Cola, as before w454;
  5. Stan's table with a row by predicted, 6. the predicted table with a row by stan, 7. the predicted table with a
     break by none, and 8. the predicted table not whole each stop the build and say why;
  9-12. CodBM's four (his NO on e15b77e8, which built with each): Stan's break inside a verse by none, a predicted
     break inside a verse by verse, a predicted break value 2, and every predicted break set to 0 still by predicted:
     each row not in the one form (a verse's first word 1/verse, then 1/stan or 1/predicted, or 0/none) stops.
Exit 0 only if all hold. No site is built; standard library only (make_reader's imports are loaded, nothing is read).
"""
import copy, hashlib, pathlib, sys, tempfile

REPO = pathlib.Path(__file__).resolve().parents[1]
CODE = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else REPO / "editions"
sys.path.insert(0, str(CODE))
failed = []


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what)
    if not ok:
        failed.append(what)


try:
    import make_reader as r
    have = hasattr(r, "reader_cuts")
except Exception as e:    # a crash at the import is a failure with its reason
    have, r = False, None
    print(f"import: {type(e).__name__}: {e}")
check(have, "make_reader.reader_cuts is there")
if not have:
    sys.exit(1)
m = r.m

VERSES = [("1 Nephi", "1:1"), ("1 Nephi", "1:2"), ("1 Nephi", "2:1"), ("1 Nephi", "3:1")]
FORMS = ["And", "it", "came"]
words_text = "word\tbook\tverse\tn\tstart\tend\tform\n"
n = 0
for book, ref in VERSES:
    at = 0
    for i, f in enumerate(FORMS, 1):
        n += 1
        words_text += f"{n}\t{book}\t{ref}\t{i}\t{at}\t{at + len(f)}\t{f}\n"
        at += len(f) + 1
HEAD = "word\tbook\tverse\tform\tbreak\tby\topens\n"


def table(verses, opens, by):
    """rows for the verses' words; `opens` the word places (1-3) after the first that open a line, marked `by`"""
    out, k = HEAD, 0
    for book, ref in VERSES:
        for i, f in enumerate(FORMS, 1):
            k += 1
            if (book, ref) not in verses:
                continue
            brk = i == 1 or i in opens.get(ref, ())
            out += f"{k}\t{book}\t{ref}\t{f}\t{1 if brk else 0}\t{'verse' if i == 1 else (by if brk else 'none')}\t\n"
    return out


ch1, ch2 = [("1 Nephi", "1:1"), ("1 Nephi", "1:2")], [("1 Nephi", "2:1")]
cola = table(VERSES, {"1:1": [3], "1:2": [3], "2:1": [3], "3:1": [3]}, "none")
stan = table(ch1, {"1:1": [2]}, "stan")
pred = table(ch1 + ch2, {"1:1": [2, 3], "1:2": [2, 3], "2:1": [2]}, "predicted")

with tempfile.TemporaryDirectory() as tmp:
    d = pathlib.Path(tmp)
    (d / "words.tsv").write_text(words_text, encoding="utf-8", newline="")
    words = m.table_rows(d / "words.tsv")

    def layers_for(stan_text, pred_text):
        out = {"cola": {"table": "layer-cola.tsv"}}
        (d / "layer-cola.tsv").write_text(cola, encoding="utf-8", newline="")
        for key, name, kind, text, chapters in (("stan", "layer-stan.tsv", "lines", stan_text, ["1 Nephi 1"]),
                                               ("draft", "layer-draft.tsv", "lines-predicted", pred_text,
                                                ["1 Nephi 1", "1 Nephi 2"])):
            if text is None:
                continue
            (d / name).write_text(text, encoding="utf-8", newline="")
            out[key] = {"table": name, "reader": kind, "chapters": chapters,
                        "sha256": hashlib.sha256((d / name).read_bytes()).hexdigest()}
        return out

    def cuts(stan_text, pred_text):
        try:
            return r.reader_cuts(layers_for(stan_text, pred_text), copy.deepcopy(words), words_text, d), ""
        except SystemExit as e:
            return None, str(e.code)
        except Exception as e:
            return None, f"{type(e).__name__}: {e}"

    def opens(c, ref):
        """the word places (2 or 3) that open a line in the verse; word 2 starts at 4, word 3 at 7"""
        return sorted({4: 2, 7: 3}[s] for _, s in c[("1 Nephi", ref)])

    c, why = cuts(stan, pred)
    check(c is not None, "Stan's, predicted and Cola together build" + (f" (stopped: {why})" if why else ""))
    if c is not None:
        check(opens(c, "1:1") == [2], f"1. 1 Nephi 1:1 has Stan's line at word 2 only, no predicted one ({opens(c, '1:1')})")
        check(opens(c, "1:2") == [], f"1. 1 Nephi 1:2 has none: Stan has none there, the predicted two count for nothing ({opens(c, '1:2')})")
        check(opens(c, "2:1") == [2], f"2. 1 Nephi 2:1 has the predicted line at word 2 ({opens(c, '2:1')})")
        check(opens(c, "3:1") == [3], f"3. 1 Nephi 3:1 has Cola's line at word 3 ({opens(c, '3:1')})")
    c, why = cuts(stan, None)
    check(c is not None and opens(c, "2:1") == [3] and opens(c, "1:1") == [2],
          "4. with no predicted entry 1 Nephi 2:1 has Cola's line, 1:1 Stan's" + (f" (stopped: {why})" if why else ""))
    c, why = cuts(stan.replace("\tstan\t", "\tpredicted\t"), pred)
    check(c is None and "rows by predicted" in why, f"5. Stan's table with a row by predicted stops: {why}")
    c, why = cuts(stan, pred.replace("2\t1 Nephi\t1:1\tit\t1\tpredicted", "2\t1 Nephi\t1:1\tit\t1\tstan"))
    check(c is None and "rows by stan" in why, f"6. the predicted table with a row by stan stops: {why}")
    c, why = cuts(stan, pred.replace("8\t1 Nephi\t2:1\tit\t1\tpredicted", "8\t1 Nephi\t2:1\tit\t1\tnone"))
    check(c is None and "not in the form" in why, f"7. the predicted table with a break by none stops: {why}")
    c, why = cuts(stan, "".join(l for l in pred.splitlines(True) if not l.startswith("9\t")))
    check(c is None and "not whole: 1 Nephi 2" in why, f"8. the predicted table missing a word of 1 Nephi 2 stops: {why}")
    for no, what, s_text, p_text in (
            (9, "Stan's break inside 1:1 by none", stan.replace("2\t1 Nephi\t1:1\tit\t1\tstan", "2\t1 Nephi\t1:1\tit\t1\tnone"), pred),
            (10, "a predicted break inside 2:1 by verse", stan, pred.replace("8\t1 Nephi\t2:1\tit\t1\tpredicted", "8\t1 Nephi\t2:1\tit\t1\tverse")),
            (11, "a predicted break value 2", stan, pred.replace("8\t1 Nephi\t2:1\tit\t1\tpredicted", "8\t1 Nephi\t2:1\tit\t2\tpredicted")),
            (12, "every predicted break 0, still by predicted", stan, pred.replace("\t1\tpredicted\t", "\t0\tpredicted\t"))):
        assert s_text != stan or p_text != pred, no    # the case is planted
        c, why = cuts(s_text, p_text)
        check(c is None and "not in the form" in why, f"{no}. {what} stops: {why}")

print("all passed" if not failed else f"FAILED: {len(failed)}")
sys.exit(1 if failed else 0)
