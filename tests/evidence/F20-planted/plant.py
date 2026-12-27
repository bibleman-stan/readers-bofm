# F20: one planted fault per browser test, in a copy of a built site. Each fault breaks only what that test guards; the
# test must fail on it (and pass on the same site unplanted). python plant.py <site folder> <case>
# A change to index.html renews PAGE_SHA256 in sw.js, so the worker keeps the planted page as it would a real release's:
# the test then fails on the fault, not on the worker refusing the page.
import hashlib, pathlib, re, sys

site, case = pathlib.Path(sys.argv[1]), sys.argv[2]


def sub(rel, old, new, count=1):
    p = site / rel
    s = p.read_text(encoding="utf-8")
    n = s.count(old)
    assert n == count, f"{rel}: {n} matches for {old[:60]!r}, wanted {count}"
    p.write_text(s.replace(old, new), encoding="utf-8", newline="")


def join_first_line(rel, verse):
    """the first two lines of a verse as one: the words unchanged, a line break gone"""
    p = site / rel
    s = p.read_text(encoding="utf-8")
    i = s.index(f'id="{verse}"')
    j = s.index('</span><span class="l">', i)
    assert j - i < 2000, "the verse's second line is not near its start"
    p.write_text(s[:j] + " " + s[j + len('</span><span class="l">'):], encoding="utf-8", newline="")


def page_sha():
    sw = (site / "sw.js").read_text(encoding="utf-8")
    version = re.search(r"const VERSION = '([0-9a-f]+)'", sw).group(1)
    page = (site / "index.html").read_bytes().decode("utf-8")
    return sw, hashlib.sha256(page.replace(version, "RELEASE").encode("utf-8")).hexdigest()


sw, before = page_sha()
assert f"PAGE_SHA256 = '{before}'" in sw, "PAGE_SHA256 is not this page's: the site is not as built"

if case == "switch":        # the new worker drops the earlier stores without bringing their books over
    sub("sw.js", "  for (const name of await earlierStores()) for (const url of await savedEarlier(name)) want.add(url);\n", "")
    sub("sw.js", "  await Promise.race([keepEarlier(), new Promise(done => setTimeout(done, 15000))]);\n",
        "  for (const name of await earlierStores()) await caches.delete(name);\n")
elif case == "page-choice":  # any page naming a stamp is shown: broken, mixed or earlier
    sub("sw.js", "else if (its && !EARLIER.stamps.includes(its) && whole(text, its)) return response;", "else if (its) return response;")
elif case == "cut-page":     # the worker keeps a front page without checking it whole
    sub("sw.js", "return whole(text, VERSION) && await digest(new TextEncoder().encode(text.split(VERSION).join('RELEASE'))) === PAGE_SHA256;",
        "return true;")
elif case == "jump-settle":  # a verse jump is not put right once its smooth scroll is stopped
    sub("index.html", "if (v && v.offsetHeight && Math.abs(off) >= 2) {", "if (false) {")
elif case == "keys":         # Escape on a chapter's verses no longer goes back to the chapter
    sub("index.html", "      if (document.getElementById('verse-popover').classList.contains('open')) {\n        closeVersePopover();",
        "      if (false) {\n        closeVersePopover();")
elif case == "rapid":        # the search wording of the earlier-copy label stays when the reader scrolls into another book
    sub("index.html", "if (searched && book && book !== searched) searched = null;", "")
elif case == "vm":           # on the Cola pages a verse opened lands under the bar
    for p in sorted((site / "1830" / "cola").glob("*.html")):
        if "scroll-margin-top:6em" in p.read_text(encoding="utf-8"):
            sub(p.relative_to(site).as_posix(), ".v,h2,.ch{scroll-margin-top:6em}", ".v,h2,.ch{scroll-margin-top:0}")
elif case == "gear":         # the Cola page loses one line break the reader has (Mosiah 2:1, not one of Stan's chapters)
    join_first_line("1830/cola/mosiah.html", "v2-1")
elif case == "cmp":          # a version's own page loses one line break its Compare column has (Clauses, 1 Nephi 1:3)
    join_first_line("1830/clauses/1-nephi.html", "v1-3")
elif case == "joins":        # with Modern on, a joined pair of lines on the Clauses pages shows as two lines again
    for p in sorted((site / "1830" / "clauses").glob("*.html")):
        if ".aid .g>.l:not([hidden]){display:inline;padding:0}" in p.read_text(encoding="utf-8"):
            sub(p.relative_to(site).as_posix(), ".aid .g>.l:not([hidden]){display:inline;padding:0}", "")
else:
    sys.exit("no such case: " + case)

sw, after = page_sha()
if after != before:
    sub("sw.js", f"PAGE_SHA256 = '{before}'", f"PAGE_SHA256 = '{after}'")
print("planted", case)
