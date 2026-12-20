"""The 1830 text in the reader's own interface: a preview at /preview/1830/.

    python editions/make_reader.py

Writes 0-data/1830/reader: a copy of the root index.html with the few changes listed in PAGE, one file per book in the
books/ format, and the two search files. Lines shows the Cola version; Modern is the same choice the Analysis pages
(/1830/, make_1830.py) make. Run it again after the text, the layer, a Modern table or index.html changes. Every verse
is read back and compared with the text.
"""
import hashlib, html, json, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path[:0] = [str(HERE)]
import make_1830 as m
from modern_words import wrap_punctuation
import sentence_caps
from stem_index import build_stem_map

OUT = m.DATA / "reader"
LINES = "cola"    # the version the Lines button shows: its line length is closest to the reader's


def setup():
    """the same loading make_1830.main does, plus the parse for sentence capitals"""
    src = m.DATA / "text"
    books, headings = m.load(src)
    words = m.table_rows(src / "words.tsv")
    for w in words:
        m.WORDS.setdefault((w["book"], w["verse"]), []).append((int(w["start"]), int(w["end"]), int(w["word"])))
    for r in m.table_rows(HERE / "modern-1830.tsv"):
        m.CHOSEN[int(r["word"])] = r["modern"]
    for r in m.table_rows(HERE / "which-who-1830.tsv"):
        m.WHO[int(r["word"])] = r["modern"]
    layers = json.loads(m.REGISTRY.read_text(encoding="utf-8"))
    cuts = m.breaks_of(m.DATA / "layers" / layers[LINES]["table"], words)
    for v in layers.values():    # the chapters Stan has finished replace Cola in them (w378, w379)
        if v.get("reader") == "lines":
            cuts.update(m.breaks_in(m.DATA / "layers" / v["table"], words, v["sha256"]))
    m.load_parse(m.DATA / "parse", words)    # checks the pin; the parse decides which capitals only open a sentence
    return books, headings, cuts


def shown(text):
    """text as the reader prints it: punctuation in the reader's spans"""
    safe = text.replace("&", "\x00").replace("<", "\x01").replace(">", "\x02")
    out = wrap_punctuation(safe)
    # an apostrophe after a letter is spelling ("Nephi's"), not punctuation: it stays when punctuation is hidden
    out = re.sub("(?<=[A-Za-z])<span class=\"punct\">([\u2019'])</span>", r"\1", out)
    return out.replace("\x00", "&amp;").replace("\x01", "&lt;").replace("\x02", "&gt;")


def attr(text):
    return html.escape(text.replace("--", "\u2014"), quote=True).replace("&#x27;", "'")


def line_html(piece, swaps):
    out, done = [], 0
    for x, y, new, quiet in swaps:
        out.append(shown(piece[done:x]))
        out.append(f"<span class=\"swap{' swap-quiet' if quiet else ''}\" data-orig=\"{attr(piece[x:y])}\" "
                   f"data-mod=\"{attr(new)}\">{shown(piece[x:y])}</span>")
        done = y
    out.append(shown(piece[done:]))
    return "".join(out)


def plain(markup):
    return html.unescape(re.sub(r"<[^>]*>", "", markup))


SECTIONS = json.loads((HERE / "section-headings.json").read_text(encoding="utf-8"))    # book, chapter, verse: title


def section_heading(title):
    """Format a pericope title into a two-tier HTML header.

    Splits on colon to create a main title and subtitle line.
    Extracts parenthetical scripture references (Isaiah X:Y, Malachi X:Y)
    into a separate styled span.

    Examples:
      "The Song of the Vineyard: God's People Fail to Bear Fruit (Isaiah 5:1–7)"
      → main: "The Song of the Vineyard"
      → sub:  "God's People Fail to Bear Fruit"  ref: "Isaiah 5:1–7"

      "Nephi Explains Isaiah's Difficult Prophecies"
      → main: "Nephi Explains Isaiah's Difficult Prophecies"  (no subtitle)
    """
    # Extract parenthetical scripture reference if present (Isaiah, Malachi, etc.)
    # Also extract verse-range references like (vv. 1–8) or (v. 3)
    ref_match = re.search(r'\s*\(([^)]*(?:Isaiah|Malachi|Genesis|Exodus|Psalm|Isa|Mal|Gen|Exo|Psa|Mic|Deut|Lev)[^)]*)\)\s*$', title)
    ref_html = ''
    if ref_match:
        ref_text = ref_match.group(1)
        ref_html = f'<span class="pericope-ref">{ref_text}</span>'
        title = title[:ref_match.start()]

    # Extract verse-range references like (vv. 1–8) or (v. 3)
    vv_match = re.search(r'\s*\((vv?\.\s*\d+(?:\s*\u2013\s*\d+)?)\)\s*$', title)
    vv_html = ''
    if vv_match:
        vv_text = vv_match.group(1)
        vv_html = f'<span class="pericope-vv">{vv_text}</span>'
        title = title[:vv_match.start()]

    # Split on colon for two-tier display (but not if colon is inside quotes)
    if ': ' in title and "'" not in title.split(': ')[0][-5:]:
        parts = title.split(': ', 1)
        main_title = parts[0].strip()
        subtitle = parts[1].strip()
        inner = f'<span class="pericope-main">{main_title}</span>'
        inner += f'<span class="pericope-sub">{subtitle}</span>'
        if ref_html:
            inner += ref_html
        if vv_html:
            inner += vv_html
        return f'<div class="pericope-header pericope-two-tier">{inner}</div>'
    else:
        # Single-tier: no colon split
        inner = f'<span class="pericope-main">{title}</span>'
        if ref_html:
            inner += ref_html
            if vv_html:
                inner += vv_html
            # Use pericope-with-ref class so ref gets its own line via flex
            return f'<div class="pericope-header pericope-with-ref">{inner}</div>'
        if vv_html:
            inner += vv_html
        return f'<div class="pericope-header">{inner}</div>'


def heading(text):
    """an 1830 chapter heading; the bare "CHAPTER IV." ones are left to the Analysis pages"""
    if re.fullmatch(r"CHAPTER [IVXL]+\.", text.strip()):
        return ""
    return f"<div class=\"heading-1830\">{html.escape(text.replace('--', chr(8212)), quote=False)}</div>"


def verse(book, ref, text, cuts):
    bid = m.book_id(book)
    c, v = map(int, ref.split(":"))
    para = line_html(text, m.modern_at([text], book, ref, text)[0])
    pieces = m.lines_of(text, cuts.get((book, ref), []))
    swaps = m.modern_at(pieces, book, ref, text)
    lines = [line_html(p, s) for p, s in zip(pieces, swaps)]
    lines = sentence_caps.wrap_html(lines, sentence_caps.decide(pieces, bid, c, v))
    want = text.replace("--", "\u2014")
    assert plain(para) == want, f"{bid} {ref}: {plain(para)!r}"
    assert "".join("".join(map(plain, lines)).split()) == "".join(want.split()), f"{bid} {ref}: lines"
    out = [f"<div class=\"verse\"><span class=\"verse-num\">{ref}</span>", f"  <span class=\"line-para\">{para}</span>"]
    out += [f"  {x}" for x in m.grouped([f"<span class=\"line\">{x}</span>" for x in lines], m.joined(pieces, swaps), "line-g")]
    return "\n".join(out + ["</div>"])


def book_html(book, verses, headings, cuts):
    bid = m.book_id(book)
    chapters = {}
    for ref, text in verses.items():
        chapters.setdefault(int(ref.split(":")[0]), []).append((ref, text))
    out = [f"<div id=\"book-{bid}\" class=\"book-content\">"]
    for ch, rows in chapters.items():
        p = [f"<div id=\"ch-{bid}-{ch}\" class=\"chapter-content\">", f"<div class=\"chapter-title\">Chapter {ch}</div>",
             "<div class=\"chapter-nav\">"]
        p.append(f"  <a href=\"#\" onclick=\"showChapter('{bid}', {ch - 1}); return false;\" class=\"chapter-nav-link\">"
                 f"&larr; Ch {ch - 1}</a>" if ch > 1 else "  <span class=\"chapter-nav-disabled\">&larr; Intro</span>")
        p.append(f"  <a href=\"#\" onclick=\"showChapter('{bid}', {ch + 1}); return false;\" class=\"chapter-nav-link\">"
                 f"Ch {ch + 1} &rarr;</a>" if ch < len(chapters) else "  <span class=\"chapter-nav-disabled\">End</span>")
        p.append("</div>")
        for ref, text in rows:
            title = SECTIONS.get(bid, {}).get(str(ch), {}).get(ref.split(":")[1])
            if title:
                p.append(section_heading(title))
            if (book, ref) in headings:
                p.append(heading(headings[book, ref]))
            p.append(verse(book, ref, text, cuts))
        if ch == max(chapters) and (book, "end") in headings:
            p.append(heading(headings[book, "end"]))
        p.append("</div>")
        out.append("\n".join(p))
    out.append("</div>")
    return "\n".join(out) + "\n"


def by_hand():
    """where the reader's lines are Stan's: "1 Nephi 1–2 and 2 Nephi 1", from the tables marked for the reader's Lines"""
    layers = json.loads(m.REGISTRY.read_text(encoding="utf-8"))
    chapters = {}
    for v in layers.values():
        if v.get("reader") == "lines":
            for r in m.table_rows(m.DATA / "layers" / v["table"]):
                chapters.setdefault(r["book"], set()).add(int(r["verse"].split(":")[0]))
    def span(cs):
        cs, out, i = sorted(cs), [], 0
        while i < len(cs):
            j = i
            while j + 1 < len(cs) and cs[j + 1] == cs[j] + 1:
                j += 1
            out.append(f"{cs[i]}–{cs[j]}" if j > i else str(cs[i]))
            i = j + 1
        return ", ".join(out)
    named = [f"{b} {span(cs)}" for b, cs in chapters.items()]
    return ", ".join(named[:-1]) + " and " + named[-1] if len(named) > 1 else "".join(named)


HAND = by_hand()
HAND_SAYS = f" In {HAND} the lines are divided by hand." if HAND else ""
# Every change to the reader's page: (what is there, what the preview has instead). Each must be found exactly once.
ABOUT_TEXT = ("This is the text of the first edition of the Book of Mormon (1830), with printing errors corrected, in "
              "today's chapters and verses.")
PAGE = [
    ("<title>The Book of Mormon \u2014 Reading Edition</title>",
     "<title>The Book of Mormon, 1830 \u2014 Reading Edition (preview)</title><meta name=\"robots\" content=\"noindex\">"
     "<style>.heading-1830{font-style:italic;opacity:.65;font-size:.9em;margin:1.2em 0 .8em}"
     "body.light-mode .topbar,body.light-mode .layer-bar{background:rgba(245,240,232,.95)}"
     "body.light-mode #lines-pill.active-lines,body.light-mode #aid-pill.active-aid{color:#1f4f61}body.light-mode input:not(:checked)+.toggle-track{background:#cfc8bb}body.light-mode.aid-active .swap{color:#3a7a92 !important}</style>"),
    ("<link rel=\"manifest\" href=\"manifest.json\">", ""),
    ("href=\"icon-192.png\"", "href=\"../../icon-192.png\""),
    ("<a class=\"topbar-icon\" href=\"1830/\" title=\"The 1830 text\"",
     "<a class=\"topbar-icon\" href=\"../../1830/compare/\" title=\"Analysis: the other ways of dividing the lines\""),
    ("color:inherit; text-decoration:underline;\">1830</a>", "color:inherit; text-decoration:underline;\">Analysis</a>"),
    ("<p>This is a reading edition of the Book of Mormon.", f"<p>{ABOUT_TEXT} It is a reading edition."),
    ("The text is set in atomic thought units (ATUs): short lines that each carry a single complete idea, following natural "
     "pauses in speech. This makes it easier to read aloud, easier to follow visually, and more accessible for people who are "
     "learning English or meeting the Book of Mormon for the first time.",
     "The text is divided into lines by a computer program, after a published procedure for Greek prose: each line holds at "
     "least one verb, very short pieces join a neighbor, and some lines run long. Shorter lines can make the text easier to "
     "read aloud and to follow." + HAND_SAYS + " Analysis, in the top bar, shows other ways of dividing it."),
    ("Shows the text in thought-unit lines, one complete idea per line, for reading aloud and following easily.",
     "Shows the text divided into lines by a computer program, for reading aloud and following easily." + HAND_SAYS),
    ("title=\"Toggle ATU lines / traditional verses\"", "title=\"Toggle lines / traditional verses\""),
    ("<p class=\"landing-desc\">In this edition, the underlying text of the Book of Mormon remains unchanged, but",
     f"<p class=\"landing-desc\">{ABOUT_TEXT} In this edition the words of that text remain unchanged, but"),
    ("Text based on the public domain edition of the Book of Mormon.",
     f"{ABOUT_TEXT} Corrections to the 1830 printing follow the text-critical work of Royal Skousen where they can also "
     "be read in other public sources."),
    ("atomic-thought-unit (ATU) formatting,", "line divisions,"),
    ("tap any underlined word to see it.", "tap a blue word to see it."),
    # no offline copy for a preview: the front page's service worker stays as it is
    ("navigator.serviceWorker.register('./sw.js')", "Promise.reject('preview')"),
    ("<div id=\"offline-section\">", "<div id=\"offline-section\" style=\"display:none\">"),
]


# Added to the reader's page: light mode and text size are remembered (the Analysis pages read them too), and Analysis
# opens the Compare page at the verse being read
# and lines that are one while Modern is on are drawn as one (make_1830.joined)
SHARED = """<style>.line-g{display:contents}body.show-lines .line-g .line{margin-bottom:var(--cola-gap)}
body.show-lines:not(.hide-verse-num) .line-g:last-child .line:last-child{margin-bottom:0}
body.show-lines.aid-active .line-g{display:block;line-height:1.45;margin-bottom:var(--cola-gap);padding-left:var(--wrap-indent);text-indent:calc(var(--wrap-indent) * -1)}
body.show-lines.aid-active:not(.hide-verse-num) .line-g:last-child{margin-bottom:0}body.show-lines.aid-active .line-g .line{display:inline;padding:0}</style>
<script>(function(){function keep(k,v){try{localStorage.setItem(k,v)}catch(e){}}
var dark=window.toggleDarkMode,size=window.setSize;
window.toggleDarkMode=function(){dark();keep('bomreader-light',document.body.classList.contains('light-mode')?'1':'0')};
function held(change){var v=null,top=0,all=document.querySelectorAll('#book-content-container .verse');
for(var i=0;i<all.length;i++){var r=all[i].getBoundingClientRect();if(r.height&&r.bottom>108){v=all[i];top=r.top;break}}
change();if(v&&scrollY>0)scrollBy(0,v.getBoundingClientRect().top-top)}
var tip=document.createElement('div');tip.style.cssText='position:fixed;left:0;right:0;bottom:0;padding:.7em 1em;'+
'background:#22262d;color:#d4d0c8;border-top:1px solid #7cafc2;font:15px/1.4 system-ui,sans-serif;z-index:300;display:none';
document.body.appendChild(tip);document.addEventListener('click',function(e){var w=e.target.closest&&e.target.closest('.aid-active .swap');
if(w){tip.textContent='1830: \u201c'+w.getAttribute('data-orig')+'\u201d';tip.style.display='block'}else tip.style.display='none'});
// turning a phone reflows the page: the verse being read stays where it was
var kept=null,wide=innerWidth;function reading(){if(innerWidth!==wide)return;kept=null;var all=document.querySelectorAll('#book-content-container .verse');
for(var i=0;i<all.length;i++){var r=all[i].getBoundingClientRect();if(r.height&&r.bottom>108){kept={v:all[i],top:r.top,part:r.top<108?(108-r.top)/r.height:0};break}}}
addEventListener('scroll',reading,{passive:true});addEventListener('resize',function(){if(innerWidth===wide)return;wide=innerWidth;
if(!kept||!document.contains(kept.v)||scrollY<=0){reading();return}var r=kept.v.getBoundingClientRect();
scrollBy(0,r.top-(kept.part?108-kept.part*r.height:kept.top));reading()});
window.setSize=function(s){held(function(){size(s)});keep('bomreader-size',s)};
document.addEventListener('DOMContentLoaded',function(){try{if(localStorage.getItem('bomreader-light')==='1'&&
!document.body.classList.contains('light-mode'))dark();var s=localStorage.getItem('bomreader-size');if(s)size(s)}catch(e){}});
var a=document.querySelector('.topbar-icons a');function place(){var to='';if(!document.body.classList.contains('welcome-active')){
var all=document.querySelectorAll('#book-content-container .verse');for(var i=0;i<all.length;i++){var r=all[i].getBoundingClientRect();
if(r.height&&r.bottom>108){var id=all[i].closest('.book-content').id.slice(5),ref=all[i].querySelector('.verse-num').textContent.trim();
to=bookMeta[id].name.toLowerCase().replace(/ /g,'-')+
'.html#v'+ref.replace(':','-');break}}}a.setAttribute('href','../../1830/compare/'+to)}
['pointerdown','touchstart','focus','click','contextmenu'].forEach(function(e){a.addEventListener(e,place,{passive:true})})})()</script>
"""


def page(stamp):
    text = (ROOT / "index.html").read_text(encoding="utf-8")
    changes = PAGE + [(f"fetch('data/{n}_index.json')", f"fetch('data/{n}_index.json?v={stamp}')")
                      for n in ("search", "stem")]
    for old, new in changes:
        assert text.count(old) == 1, f"index.html: expected once, found {text.count(old)}: {old[:60]!r}"
        text = text.replace(old, new)
    # visits to the preview are not counted
    text, k = re.subn(r"<!-- Google Analytics -->.*?</script>\s*<script>.*?</script>", "", text, count=1, flags=re.S)
    assert k == 1 and "googletagmanager" not in text, "analytics block not removed"
    # the starred notes are the old edition's; these files carry none
    text, k = re.subn(r"\s*<div class=\"feature-card\">\s*<div class=\"feature-name\">Starred notes</div>.*?</div>\s*</div>",
                      "", text, count=1, flags=re.S)
    assert k == 1, "starred-notes card not found"
    assert text.count("</body>") == 1
    return text.replace("</body>", SHARED + "</body>")


def main():
    books, headings, cuts = setup()
    (OUT / "books").mkdir(parents=True, exist_ok=True)
    (OUT / "data").mkdir(exist_ok=True)

    def write(path, text):
        path.write_text(text, encoding="utf-8", newline="\n")

    counts, index, vocabulary = {}, [], set()
    for i, (book, verses) in enumerate(books.items()):
        bid = m.book_id(book)
        write(OUT / "books" / f"{bid}.html", book_html(book, verses, headings, cuts))
        for ref, text in verses.items():
            c, v = map(int, ref.split(":"))
            t = text.replace("--", "\u2014")
            index.append({"b": i, "c": c, "v": v, "t": t})
            vocabulary.update(w.strip("'") for w in re.findall(r"[a-z']{2,}", t.lower()))
            counts.setdefault(bid, {}).setdefault(c, []).append(v)
    assert len(index) == 6604, len(index)
    compact = dict(ensure_ascii=False, separators=(",", ":"))
    search = json.dumps({"books": list(books), "bookIds": [m.book_id(b) for b in books], "verses": index}, **compact)
    stems = {k: sorted(v) for k, v in sorted(build_stem_map(vocabulary - {""}).items()) if len(v) >= 2}
    write(OUT / "data" / "search_index.json", search)
    write(OUT / "data" / "stem_index.json", json.dumps(stems, **compact))
    markup = page(hashlib.sha256(search.encode("utf-8")).hexdigest()[:8])
    # the verse picker's counts, written into the page, must be these books'
    listed = markup.split("var VERSE_COUNTS = {", 1)[1].split("};", 1)[0]
    for bid, chapters in counts.items():
        row = re.search(rf"'{bid}': \{{([^}}]*)\}}", listed)
        assert row, f"no verse counts for {bid}"
        have = {int(a): int(b) for a, b in (x.split(":") for x in row[1].split(","))}
        assert have == {c: len(v) for c, v in chapters.items()}, f"{bid}: verse counts differ"
    write(OUT / "index.html", markup)
    print(f"reader: {len(index)} verses read back equal to the text, {len(books)} books -> {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
