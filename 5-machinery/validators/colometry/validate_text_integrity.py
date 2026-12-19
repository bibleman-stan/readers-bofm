"""Word integrity: every verse of a layout folder has exactly the source words (legacy-data/text-files/v0-bofm-original,
read by the generator's own read_v0, so the four Skousen 1830 restorations in v0-skousen-restorations.json are part
of the source), in order, line breaks and punctuation ignored. A cross-verse merge (v4-editorial/cross-verse-merges.json)
moves words between two verses, so the pair is compared as one (atu-method, 2026-12-03, after the generator was found writing
"But, But, wo, wo," for Jacob 3:3 without its override). A layout may move breaks; it may never add, drop or
change a word. Calibrated before it reports (m23): an injected duplicate word must be caught, and the source
compared with itself must pass.

    python 5-machinery/validators/colometry/validate_text_integrity.py [layout_dir]   (default: v5-pregold)
Exit 1 on any mismatch; prints "RESULT: violations=N" for run_all.py's gate (baseline 0, so any differing verse
blocks a commit). The calibration runs on every call.
"""
import sys, re
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO.parent / "atu-method"))   # bofm_generate imports atu_method; the hook runs bare py -3
V0 = REPO / "legacy-data/text-files/v0-bofm-original"
al = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())


def source():
    sys.path.insert(0, str(REPO / "5-machinery/scripts"))
    import bofm_generate as g
    out = {}
    for book in g.BOOKFILE:
        for (c, v), text in g.read_v0(book).items():
            out[(norm(book), f"{c}:{v}")] = text
    return out


def cache_rebuild(src):
    """The clean-archive fallback (m179 (a)): read_v0 rebuilds the verse texts from the tracked parse cache when the
    gitignored folder is absent. While the folder is present, the rebuild must equal it in every verse, or a clean
    archive would lay out different words. Returns the differing verses; calibrated with a planted change."""
    sys.path.insert(0, str(REPO / "5-machinery/scripts"))
    import bofm_generate as g
    reb = {}
    for book in g.BOOKFILE:
        for (c, v), text in g.v0_from_cache(book).items():
            reb[(norm(book), f"{c}:{v}")] = text
    diff = lambda a: sorted(k for k in set(a) | set(reb) if a.get(k) != reb.get(k))
    key = next(k for k in src if k[0] == "jarom")
    planted = dict(src); planted[key] = planted[key][:-1] + "#"
    assert diff(planted) == [key], "calibration: a planted one-character change in the source must be the only difference"
    return diff(src)


def merges():
    import json
    m = json.loads((REPO / "legacy-data/text-files/v4-editorial/cross-verse-merges.json").read_text(encoding="utf-8"))["merges"]
    return [(norm(x["first_ref"].rsplit(" ", 1)[0]), x["first_ref"].rsplit(" ", 1)[1], x["second_ref"].rsplit(" ", 1)[1]) for x in m]


def layout(path):
    out, ref = {}, None
    for ln in Path(path).read_text(encoding="utf-8").splitlines():
        s = ln.strip()
        if re.fullmatch(r"\d+:\d+", s):
            ref = s; out[ref] = []
        elif ref and s:
            out[ref].append(s)
    return out


def check(folder, src):
    bad, n = [], 0
    pairs = {(b, v1): v2 for b, v1, v2 in merges()}
    seconds = {(b, v2) for b, v1, v2 in merges()}
    for f in sorted(Path(folder).glob("*.txt")):
        book = norm(re.sub(r"^\d+-|-2020.*$", "", f.stem))
        L = layout(f)
        for ref, lines in L.items():
            n += 1
            if (book, ref) in seconds:
                continue                            # compared with its pair's first verse
            s = src.get((book, ref))
            if s is None:
                bad.append((f"{book} {ref}", "not in the source")); continue
            a = al(" ".join(lines))
            if (book, ref) in pairs:
                v2 = pairs[(book, ref)]
                a += al(" ".join(L.get(v2, []))); s = s + " " + src.get((book, v2), "")
            b = al(s)
            if a != b:
                k = next((i for i in range(min(len(a), len(b))) if a[i] != b[i]), min(len(a), len(b)))
                bad.append((f"{book} {ref}", f"layout '…{a[max(0, k - 15):k + 15]}…' vs source '…{b[max(0, k - 15):k + 15]}…'"))
    return n, bad


def calibrate(src):
    import tempfile
    key = next(k for k in src if k[0] == "jacob" and k[1] == "3:3")
    words = src[key].split()
    with tempfile.TemporaryDirectory() as d:
        good = Path(d) / "good"; good.mkdir(); bad = Path(d) / "bad"; bad.mkdir()
        (good / "03-jacob-2020-sb-v5.txt").write_text("3:3\n" + src[key].strip() + "\n", encoding="utf-8")
        (bad / "03-jacob-2020-sb-v5.txt").write_text("3:3\n" + " ".join(words[:1] + words) + "\n", encoding="utf-8")
        assert not check(good, src)[1], "calibration: the source must pass against itself"
        assert check(bad, src)[1], "calibration: an injected duplicate word ('But, But,') must be caught"


# ---- The PAGE arm (atu-method 2026-12-04): the built pages' original-wording view against the layout, word for word.
# The text files were right while the live page of 1 Ne 1:17 read "I make a abridgment": the swap layer changed an
# article outside its swap span to fit the modern word. Both renderings of every verse are read (the paragraph span
# "line-para" and the "line" spans); their visible text is the original view (each swap span shows its data-orig).

def page_verses(html):
    out = {}
    # Two verse kinds: plain, and "has-kjv-diff" (551 verses, the Isaiah / KJV parallels), whose lines carry
    # "line verse-normal" and are followed by a KJV comparison line - KJV text, not the edition's, so it is not read.
    nxt = r'(?=<span data-line-index|<span class="line verse-diff"|$)'
    # A gold-study verse (publication (b)) adds the class "hand-lined" and the attributes data-gold and title
    for m in re.finditer(r'<div class="verse(?: has-kjv-diff)?(?: hand-lined)?"(?: [^>]*)?><span class="verse-num">(\d+:\d+)</span>(.*?)</div>',
                         html, flags=re.S):
        ref, body = m.group(1), m.group(2)
        para = re.search(r'<span class="line-para">(.*?)</span>\s*' + nxt, body, flags=re.S)
        lines = re.findall(r'<span data-line-index="\d+" class="line(?: verse-normal)?">(.*?)</span>\s*' + nxt, body, flags=re.S)
        strip = lambda s: al(re.sub(r"<[^>]+>", " ", s))
        out[ref] = (strip(para.group(1)) if para else "", strip(" ".join(lines)))
    return out


def check_pages(folder, pages):
    bad, n = [], 0
    lay = {}
    for f in Path(folder).glob("*.txt"):
        lay[norm(re.sub(r"^\d+-|-2020.*$", "", f.stem))] = layout(f)
    pairs = {(b, v1): v2 for b, v1, v2 in merges()}
    seconds = {(b, v2): v1 for b, v1, v2 in merges()}
    for book, html in pages.items():
        pv = page_verses(html)
        for ref, (para, lines) in pv.items():
            n += 1
            want = al(" ".join(lay.get(book, {}).get(ref, [])))
            if not want and (book, ref) not in seconds:
                continue
            # A cross-verse merge (cross-verse-merges.json) moves words into the first verse's lines; the paragraph view
            # keeps the source verse division. The paragraph of the pair is compared as one, against the pair's layout.
            para_got, para_want = para, want
            if (book, ref) in pairs:
                v2 = pairs[(book, ref)]
                para_got = para + pv.get(v2, ("", ""))[0]
                para_want = want + al(" ".join(lay.get(book, {}).get(v2, [])))
            elif (book, ref) in seconds:
                para_got = ""                       # compared with its pair's first verse
            for view, got, want in (("paragraph", para_got, para_want), ("lines", lines, want)):
                if got and got != want:
                    k = next((i for i in range(min(len(got), len(want))) if got[i] != want[i]), min(len(got), len(want)))
                    bad.append((f"{book} {ref} [page, {view}]", f"page '…{got[max(0, k - 15):k + 15]}…' vs layout '…{want[max(0, k - 15):k + 15]}…'"))
    return n, bad


def calibrate_pages(folder, pages):
    planted = dict(pages)
    planted["1nephi"] = planted["1nephi"].replace(">an abridgment</span>", ">a abridgment</span>", 1)
    assert planted["1nephi"] != pages["1nephi"], "calibration: could not plant the 1 Ne 1:17 'a abridgment' defect"
    assert any(r.startswith("1nephi 1:17") for r, _ in check_pages(folder, planted)[1]), \
        "calibration: the planted 'a abridgment' (1 Ne 1:17) must be caught"
    n = check_pages(folder, pages)[0]
    want = sum(len(layout(f)) for f in Path(folder).glob("*.txt"))
    assert n == want, f"calibration: {n} verses read from the pages, the layout has {want} - the markup reader is blind to some"
    # a hand-lined (gold-study) verse must be read: the first plain verse of 1 Nephi, given the gold markup, still is
    m_ = re.search(r'<div class="verse"><span class="verse-num">(\d+:\d+)</span>', pages["1nephi"])
    assert m_, "calibration: no plain verse found in 1 Nephi to give the hand-lined markup"
    gold_page = pages["1nephi"].replace(m_.group(0), f'<div class="verse hand-lined" data-gold="v1" title="Lined by hand '
                                        f'(gold study)"><span class="verse-num">{m_.group(1)}</span>', 1)
    assert m_.group(1) in page_verses(gold_page) and page_verses(gold_page)[m_.group(1)] == page_verses(pages["1nephi"])[m_.group(1)], \
        f"calibration: a hand-lined verse (1 Ne {m_.group(1)} with the gold markup) must be read as before"
    # a KJV-diff verse (1 Ne 20:1, Isaiah 48) must be read, and its KJV comparison line must not be
    pv = page_verses(pages["1nephi"])
    assert "20:1" in pv and "hearkenandhearthis" in pv["20:1"][1] and "hearyethis" not in pv["20:1"][1], \
        "calibration: the KJV-diff verse 1 Ne 20:1 must be read, without its KJV line"


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    src = source()
    calibrate(src)
    if V0.is_dir():
        rd = cache_rebuild(src)
        print(f"source: {V0.name} (independent of the parse); the parse-cache rebuild equals it in "
              f"{len(src) - len(rd)} of {len(src)} verses")
    else:
        rd = []
        print(f"source: {V0.name} absent - FELL BACK to the parse-cache rebuild, which is not independent of the parse")
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else REPO / "legacy-data/text-files/v5-pregold"
    n, bad = check(folder, src)
    print(f"{folder}: {n} verses checked, {len(bad)} differ from the source")
    bad += [(f"{b} {cv}", "parse-cache rebuild differs from v0-bofm-original") for b, cv in rd]
    books = REPO / "books"
    if len(sys.argv) <= 1 and books.exists():
        pages = {norm(f.stem): f.read_text(encoding="utf-8") for f in books.glob("*.html")}
        pages = {b: h for b, h in pages.items() if b in {norm(re.sub(r"^\d+-|-2020.*$", "", f.stem)) for f in folder.glob("*.txt")}}
        calibrate_pages(folder, pages)
        pn, pbad = check_pages(folder, pages)
        print(f"books/: {pn} verses read from {len(pages)} pages, {len(pbad)} differ from the layout in the original-wording view")
        bad += pbad
    print(f"RESULT: violations={len(bad)}")
    for r, why in bad[:60]:
        print(f"  {r}: {why}")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
