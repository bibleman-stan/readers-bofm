# F144: the editorial section titles came off the reader, and nothing else of the book pages changed.
# py -3 -X utf8 tests/evidence/F144-titles-off/check_titles_off.py <base commit, the live one>   (from the repository root)
# 1. Every book page (0-data/1830/reader/text/*.html) equals the base commit's with its title lines taken out: the text,
#    the 1830 chapter headings, the Isaiah help and every layer are as they were. 909 title lines in all.
# 2. No book page holds a title line now.
# 3. The page (index.html): the book introductions (bookIntrosFull, bookIntros) are the same, word for word; the switch
#    and toggleSections are gone; one rule still hides the titles in books saved under an earlier release.
import re, subprocess, sys
from pathlib import Path

base = sys.argv[1]
R = Path("0-data/1830/reader")
show = lambda p: subprocess.run(["git", "show", f"{base}:{p}"], capture_output=True, check=True).stdout.decode("utf-8")
title = re.compile(r'^<div class="pericope-header[^"]*">.*</div>$')
bad = 0
def ok(c, t):
    global bad
    bad += not c; print(("ok   " if c else "FAIL ") + t)

gone = 0
for f in sorted((R / "text").glob("*.html")):
    old = show(f.as_posix()).split("\n"); new = f.read_text(encoding="utf-8").split("\n")
    kept = [l for l in old if not title.match(l)]; gone += len(old) - len(kept)
    ok(kept == new, f"{f.name}: the page of {base} less its {len(old) - len(kept)} title lines")
    ok(not any(title.match(l) or "pericope" in l for l in new), f"{f.name}: no title left")
ok(gone == 909, f"title lines taken out in all: {gone} (909 in section-headings.json)")

old = show((R / "index.html").as_posix()); new = (R / "index.html").read_text(encoding="utf-8")
intro = lambda s, name: re.search(r"\n  var " + name + r" = [\[{].*?\n  [\]}];", s, re.S).group(0)
for name in ("bookIntrosFull", "bookIntros"):
    ok(intro(old, name) == intro(new, name), f"index.html: {name}, the book introductions, the same ({len(intro(new, name))} characters)")
ok("sections-toggle" not in new and "toggleSections" not in new and "show-sections" not in new and "Section headings" not in new,
   "index.html: the switch, toggleSections and the About page's card gone")
ok(new.count(".pericope-header { display: none !important; }") == 1 and new.count("pericope") == 1,
   "index.html: one rule still hides the titles of a book saved earlier, and nothing else names them")
print(f"{bad} FAILED" if bad else "all passed")
sys.exit(1 if bad else 0)
