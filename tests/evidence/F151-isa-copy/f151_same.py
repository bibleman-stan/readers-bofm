# F151: the copy editions/isaiah_links.py gives the same HTML as ClAM's link_sources.py (057f4e5) on every citation.
# py -3 -I -X utf8 f151_same.py <worktree> <ClAM's link_sources.py>
import csv, glob, html, importlib.util, re, sys
def load(n, p):
    s = importlib.util.spec_from_file_location(n, p); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
mine, theirs = load("mine", sys.argv[1] + "/editions/isaiah_links.py"), load("theirs", sys.argv[2])
seen = {}
for f in sorted(glob.glob(sys.argv[1] + "/0-data/1830/isaiah/notes-*.tsv")):
    for r in csv.DictReader(open(f, encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE):
        seen.setdefault((r["source"], r.get("book") or "2 Nephi"), r["kind"])
diff = [k for k in seen if mine.linked(*k) != theirs.linked(*k)]
links = sum(len(mine.spans(*k)) for k in seen)
same = all(html.unescape(re.sub(r"<[^>]*>", "", mine.linked(*k))) == k[0] for k in seen)
print(len(seen), "citations (all kinds),", links, "links;", len(diff), "differ from ClAM's; words unchanged in all:", same)
for k in diff[:5]: print(" ", k)
# every citation shown (note, intro, who) linked: none without a link, and no name or reference left outside one (as ClAM's
# program lists them)
shown = [k for k, kind in seen.items() if kind in ("note", "intro", "who")]
none = [k for k in shown if not mine.spans(*k)]
bare = [k for k in shown if re.search(r"\d+:\d|Barnes|Skinner|Ellicott|Jamieson|Maclaren|Cambridge", re.sub(r"<a .*?</a>", "", mine.linked(*k)))]
print(len(shown), "citations shown;", len(none), "without a link;", len(bare), "with a name or reference left outside a link")
for k in (none + bare)[:20]: print("  ", k)
