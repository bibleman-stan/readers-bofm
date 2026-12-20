"""The Compare pages of the 1830 edition (/1830/compare/): each verse once, with a letter wherever a chosen version opens a
line, and under it the lines of each chosen version side by side. Called by make_1830.py, which owns the text, the
tables, the Modern words and the look; `m` is that module.

A verse is stored as its pieces: the text cut at every place where any version opens a line. A version is the list of
pieces that open its lines, so every column is the same words. Modern can turn a phrase that runs over two lines into one
word; where the pieces would put that word on another line than the version's own page does, the verse also holds that
version's own lines (`own`).
"""
import html, json, re

KEY = "compare"
# version (layers.json) -> its letter; the order is the order on the page. Paragraphs and Tags are not line divisions.
LETTERS = {"clauses": "C", "discourse-units": "E", "edu-trained": "G", "cola": "O", "speech-units": "S",
           "printers-marks": "M", "predicted-pauses": "P"}
FIRST = ["clauses", "discourse-units", "edu-trained", "cola", "speech-units"]    # on until the visitor chooses
SAYS = ("Each verse with the lines of several versions side by side. A letter marks a place where that version starts a new "
        "line; an outline means every chosen version does.")
CSS = """body{max-width:calc(var(--size)*76);padding-top:148px}header .bar,.ver .bar{max-width:calc(var(--size)*76);padding-left:26px;padding-right:26px}
.ver .bar.two{padding-top:0;gap:14px;font:500 13px -apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;color:var(--dim);
overflow-x:auto;scrollbar-width:none;white-space:nowrap}.two label{display:inline-flex;align-items:center;gap:6px;flex:none;cursor:pointer}
.two select{font:inherit;color:var(--text);background:var(--bg);border:1px solid rgba(124,175,194,.25);border-radius:999px;padding:4px 8px}
.two input{accent-color:var(--accent)}
.tg{flex:none;display:inline-flex;align-items:center;gap:7px;white-space:nowrap;color:var(--dim);background:none;border:1px solid var(--border);
border-radius:999px;padding:5px 12px 5px 7px;font:500 13px -apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;cursor:pointer}
.tg[aria-pressed=true]{color:var(--text);background:rgba(124,175,194,.12);border-color:rgba(124,175,194,.35)}
.tg:not([aria-pressed=true]) .k{opacity:.5}
.kC{--k:#7cafc2}.kE{--k:#dd9a6a}.kG{--k:#c895bd}.kO{--k:#74bfa6}.kS{--k:#cdb56a}.kM{--k:#98c17c}.kP{--k:#dc8f94}
html.light .kC{--k:#2c6c85}html.light .kE{--k:#a04f1a}html.light .kG{--k:#8a4a7d}html.light .kO{--k:#1d7059}
html.light .kS{--k:#7a6212}html.light html.light .kM{--k:#4a7030}html.light .kP{--k:#a3424a}
.k{display:inline-block;min-width:17px;border-radius:4px;font:700 11px/17px system-ui,sans-serif;font-style:normal;letter-spacing:0;
text-align:center;color:var(--k);background:var(--border);background:color-mix(in srgb,var(--k) 20%,transparent)}
.v{scroll-margin-top:150px}article{border:1px solid var(--border);border-radius:12px;background:rgba(124,175,194,.035);padding:14px 18px 16px;margin:0 0 16px}
html.light article{border-color:rgba(0,0,0,.1)}
.ref{border:0;padding:0;font:600 13px system-ui,sans-serif;color:var(--dim);letter-spacing:0;margin:0 0 4px}.ref small{font-weight:400;font-size:12px;margin-left:8px;opacity:.8}
.flow{line-height:2.05}.gap{display:inline-flex;gap:2px;margin:0 .35em 0 .1em;vertical-align:.08em;border-radius:5px;cursor:help}
.gap.all{margin:0 .55em 0 .35em;outline:1px solid var(--dim);outline-offset:2px}
.cols{display:grid;gap:14px 26px;grid-template-columns:repeat(auto-fit,minmax(min(100%,13.5em),1fr));font-size:.88em;line-height:1.42}
.flow+.cols{margin-top:10px;border-top:1px solid var(--border);padding-top:12px}
.cols h3{font:600 12px system-ui,sans-serif;letter-spacing:0;border-bottom:2px solid var(--k);padding-bottom:3px;margin:0 0 6px}
.cols h3 a{color:var(--k);text-decoration:none}.cols h3 a:hover{text-decoration:underline}
.cols div div{padding-left:1.1em;text-indent:-1.1em;margin-bottom:.3em}.both .cols .nt{display:none}
.aid .cols .g{line-height:inherit;margin-bottom:.3em;padding-left:1.1em;text-indent:-1.1em}.aid .cols .g>div:not([hidden]){display:inline;padding:0}
.turn{display:flex;justify-content:space-between;margin:1.6em 0}.turn a{font-size:.9em}#credit:empty{display:none}
@media(max-width:600px){body,header .bar,.ver .bar{padding-left:14px;padding-right:14px}article{padding:12px 13px}}"""
SCRIPT = """<script>(function(){var $=function(i){return document.getElementById(i)},D=JSON.parse($('verses').textContent),L=__LAYERS__,
BOOK='__BOOK__',root=document.documentElement,bar=document.querySelector('.ver'),modern=document.querySelector('.mod'),first=true;
function get(k){try{return localStorage.getItem(k)}catch(e){return null}}function put(k,v){try{localStorage.setItem(k,v)}catch(e){}}
var saved=get('bomreader-compare'),on={},mod=get('bomreader-modern')==='1';
(saved===null?__FIRST__:saved.split(',')).forEach(function(k){on[k]=true});
var mode=get('bomreader-compare-show');if(mode)$('show').value=mode;if(!$('show').value)$('show').value='both';
function under(){return Math.max(bar.getBoundingClientRect().bottom,0)+8}
function chapter(){return D.chapters[$('chapter').selectedIndex]}
function plural(n,w){return n+' '+w+(n===1?'':'s')}
function words(){document.querySelectorAll('#out .sw').forEach(function(u){__SWAP__});document.body.classList.toggle('aid',mod);modern.setAttribute('aria-pressed',mod);
document.querySelectorAll('.cols div div').forEach(function(l){l.hidden=!/[A-Za-z]/.test(l.textContent)})}
function draw(){var use=L.filter(function(x){return on[x.key]}),show=$('show').value,differ=$('differ').checked,h='',c=chapter(),n=0;
document.querySelectorAll('.tg').forEach(function(b){b.setAttribute('aria-pressed',!!on[b.getAttribute('data-k')])});
c.verses.forEach(function(v){var at={},id='v'+c.n+'-'+v.n,places=0,all=0;
use.forEach(function(x){v.opens[x.i].forEach(function(p){(at[p]=at[p]||[]).push(x)})});
for(var p in at){places++;if(at[p].length===use.length)all++}
if(v.head)h+='<p class="h">'+v.head+'</p>';if(differ&&all===places)return;n++;
h+='<article class="v '+show+'" id="'+id+'"><h2 class="ref">'+c.n+':'+v.n+(use.length?'<small>'+(places?plural(places,'place')+' marked'+
(use.length>1?', '+all+' by every chosen version':''):'no line division')+'</small>':'')+'</h2>';
if(show!=='lines'||!use.length)h+='<div class="flow">'+v.pieces.map(function(t,i){var a=at[i];return(a?'<span class="gap'+
(a.length===use.length&&a.length>1?' all':'')+'" title="New line in: '+a.map(function(x){return x.name}).join(', ')+'">'+
a.map(function(x){return'<i class="k k'+x.letter+'">'+x.letter+'</i>'}).join('')+'</span>':'')+t}).join('')+'</div>';
if(show!=='marks'&&use.length)h+='<div class="cols">'+use.map(function(x){var s=[0].concat(v.opens[x.i],[v.pieces.length]);
var ls=(v.own&&v.own[x.i]||s.slice(0,-1).map(function(a,i){return v.pieces.slice(a,s[i+1]).join('')})).map(function(t){return'<div>'+t+'</div>'});
(v.join&&v.join[x.i]||[]).slice().reverse().forEach(function(q){ls.splice(q[0],q[1],'<div class="g">'+ls.slice(q[0],q[0]+q[1]).join(' ')+'</div>')});
return'<div class="k'+x.letter+'"><h3><a href="../'+x.key+'/'+BOOK+'.html#'+id+'" title="Read the whole book this way">'+x.name+'</a></h3>'+
ls.join('')+'</div>'}).join('')+'</div>';h+='</article>'});
if(c===D.chapters[D.chapters.length-1]&&D.end)h+='<p class="h">'+D.end+'</p>';
if(!n)h+='<p class="label">The chosen versions agree in every verse of this chapter.</p>';
var k=$('chapter').selectedIndex,to=function(i,t){return D.chapters[i]?'<a href="#c'+D.chapters[i].n+'">'+t(D.chapters[i].n)+'</a>':'<span></span>'};
$('out').innerHTML=h+'<div class="turn">'+to(k-1,function(x){return'\\u2039 Chapter '+x})+to(k+1,function(x){return'Chapter '+x+' \\u203a'})+'</div>';
$('title').textContent=D.book+' '+c.n;$('credit').innerHTML=use.map(function(x){return x.credit}).join('');words()}
function held(change){var all=document.querySelectorAll('.v'),i=0,id=null,top=0;for(;i<all.length;i++)
if(all[i].getBoundingClientRect().bottom>under()){id=all[i].id;top=all[i].getBoundingClientRect().top;break}
var moved=scrollY>0;change();if(!id||!moved)return;var v=document.getElementById(id),want=+id.split('-')[1];
if(!v)v=[].filter.call(document.querySelectorAll('.v'),function(e){return+e.id.split('-')[1]>want})[0];
if(v)scrollBy(0,v.getBoundingClientRect().top-top)}
function place(){var t=/^#(?:v(\\d+)-(\\d+)|c(\\d+))$/.exec(location.hash),c=t?(t[1]||t[3]):(first?'':D.chapters[0].n),i=D.chapters.findIndex(function(x){return x.n===c});
if(i>=0)$('chapter').selectedIndex=i;else if(!first)return;if(t&&t[1])$('differ').checked=false;first=false;draw();
var v=t&&t[1]&&document.getElementById('v'+t[1]+'-'+t[2]);if(v&&t[2]!=='1')v.scrollIntoView();else scrollTo(0,0)}
document.querySelectorAll('.tg').forEach(function(b){b.addEventListener('click',function(){var k=b.getAttribute('data-k');on[k]=!on[k];
put('bomreader-compare',L.filter(function(x){return on[x.key]}).map(function(x){return x.key}).join(','));held(draw)})});
$('show').addEventListener('change',function(){put('bomreader-compare-show',$('show').value);held(draw)});
$('differ').addEventListener('change',function(){held(draw)});
$('chapter').addEventListener('change',function(){location.hash='c'+chapter().n});
modern.addEventListener('click',function(){held(function(){mod=!mod;put('bomreader-modern',mod?'1':'0');words()})});
window.addEventListener('pageshow',function(e){if(e.persisted&&(get('bomreader-modern')==='1')!==mod)held(function(){mod=!mod;words()})});
window.addEventListener('hashchange',place);document.querySelectorAll('.whole a').forEach(function(a){var base=a.getAttribute('href');
['pointerdown','focus','click','contextmenu'].forEach(function(e){a.addEventListener(e,function(){var all=document.querySelectorAll('.v'),i=0;
for(;i<all.length;i++)if(all[i].getBoundingClientRect().bottom>under()){a.setAttribute('href',base+'#'+all[i].id);break}})})});
if('scrollRestoration' in history)history.scrollRestoration='manual';place()})()</script>"""


def bar(m, layers, chapters):
    """the two rows of controls: which versions, then which chapter and what to show"""
    buttons = "".join(f"<button class=\"tg\" type=\"button\" data-k=\"{k}\" aria-pressed=\"false\" title=\"{html.escape(layers[k]['says'])}\">"
                      f"<i class=\"k k{a}\">{a}</i>{m.esc(layers[k]['short'])}</button>" for k, a in LETTERS.items())
    options = "".join(f"<option>{c}</option>" for c in chapters)
    return ("<div class=\"ver\"><div class=\"bar\"><button class=\"mod\" type=\"button\" aria-pressed=\"false\">Modern</button>"
            f"<span class=\"sep\"></span><div class=\"list\">{buttons}</div></div><div class=\"bar two\">"
            f"<label>Chapter <select id=\"chapter\" autocomplete=\"off\">{options}</select></label>"
            "<label>Show <select id=\"show\" autocomplete=\"off\"><option value=\"both\">marks and lines</option>"
            "<option value=\"marks\">marks only</option><option value=\"lines\">lines only</option></select></label>"
            "<label><input id=\"differ\" type=\"checkbox\" autocomplete=\"off\">only verses where they differ</label></div></div>")


def pieces_of(m, book, ref, text, cuts, mine):
    """one verse: its pieces as markup, and for each version the pieces that open a line (and its own lines, if needed)"""
    swaps = lambda parts: m.modern_at(parts, book, ref, text)
    lines, starts, low = [], [], m.capitals(book, ref, text)
    for k in LETTERS:
        at, here = 0, []
        lines.append(m.lines_of(text, cuts[k].get((book, ref), [])))
        for line in lines[-1]:
            at = text.index(line, at)
            here.append(at)
            at += len(line)
        starts.append(here)
    edges = sorted({x for s in starts for x in s})
    spans = list(zip(edges, edges[1:] + [len(text)]))
    plain = [text[a:b].rstrip() for a, b in spans]
    pieces = [m.marked(p, a, mine, sw, low) + text[a + len(p):b] for (a, b), p, sw in zip(spans, plain, swaps(plain))]
    for i in range(1, len(pieces)):    # a dropped word leaves its comma: no space before it
        if pieces[i - 1].endswith(" ") and re.match(r"[,.;:!?]", read(pieces[i], True)):
            pieces[i - 1] = pieces[i - 1][:-1] + "<u class=\"sw q\" data-m=\"\"> </u>"
    verse = {"pieces": pieces, "opens": [[edges.index(x) for x in s[1:]] for s in starts]}
    for i, (s, parts) in enumerate(zip(starts, lines)):
        own = [m.marked(p, a, mine, sw, low) for a, p, sw in zip(s, parts, swaps(parts))]
        if any(read(x, True).split() != read(y, True).split() for x, y in zip(own, divided(verse, i))):
            verse.setdefault("own", {})[str(i)] = own
    join = {str(i): [[a, z - a + 1] for a, z in groups] for i, parts in enumerate(lines)
            if (groups := m.joined(parts, swaps(parts)))}
    if join:
        verse["join"] = join    # lines shown as one while Modern is on: [first, how many]
    return verse


def divided(verse, i):
    """the lines of version `i`, as the page's script puts them together"""
    if str(i) in verse.get("own", {}):
        return verse["own"][str(i)]
    at = [0, *verse["opens"][i], len(verse["pieces"])]
    return ["".join(verse["pieces"][x:y]) for x, y in zip(at, at[1:])]


def read(markup, modern=False):
    """what the reader sees in a piece of a page"""
    if modern:
        markup = re.sub(r"<u class=\"sw[^\"]*\" data-m=\"([^\"]*)\">.*?</u>", r"\1", markup)
    return html.unescape(re.sub(r"<[^>]*>", "", markup))


def write(m, books, headings, layers, notes, words):
    """one page per book, and the list of books; each verse and each version's lines are read back from the page"""
    out = m.OUT / KEY
    out.mkdir(parents=True, exist_ok=True)
    cuts = {k: m.breaks_of(m.DATA / "layers" / layers[k]["table"], words) for k in LETTERS}
    known = {**layers, KEY: {"short": "Compare", "full": "Compare", "says": SAYS, "paragraphs": True}}
    chosen = [{"key": k, "i": i, "letter": a, "name": layers[k]["short"], "credit": m.credit(layers[k])}
              for i, (k, a) in enumerate(LETTERS.items())]
    safe = lambda x: json.dumps(x, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    script = SCRIPT.replace("__LAYERS__", safe(chosen)).replace("__FIRST__", safe(FIRST)).replace("__SWAP__", m.SWAP.replace("ON?", "mod?"))
    emptied, counts, total, own = set(m.EMPTIED), m.chapter_counts(books), 0, 0
    for b, verses in books.items():
        chapters, name = {}, f"{m.slug(b)}.html"
        for ref, text in verses.items():
            c, v = ref.split(":")
            chapters.setdefault(c, []).append({"n": v, **pieces_of(m, b, ref, text, cuts, notes.get((b, ref), [])),
                                               **({"head": m.esc(headings[b, ref])} if (b, ref) in headings else {})})
        data = {"book": b, "chapters": [{"n": c, "verses": v} for c, v in chapters.items()],
                "end": m.esc(headings.get((b, "end"), ""))}
        whole = " \u00b7 ".join(f"<a href=\"../{k + '/' if k else ''}{name}\">{m.esc(n)}</a>"
                                for k, n in [("", "Verses")] + [(k, v["short"]) for k, v in layers.items()])
        body = [f"<style>{CSS}</style><h1 id=\"title\">{b}</h1>",
                f"<p class=\"label whole\">Read the whole book one way: {whole}</p><p class=\"label\" id=\"credit\"></p>",
                f"<noscript><p>This page needs JavaScript. <a href=\"../{name}\">Read {b} by verse</a>.</p></noscript>",
                f"<div id=\"out\"></div><p class=\"label\">{m.esc(m.GUIDED)} {m.esc(m.MADE)} <a href=\"../about.html\">About</a></p>",
                f"<script type=\"application/json\" id=\"verses\">{safe(data)}</script>",
                m.INFO_SCRIPT.replace("__ABOUT__", "../about.html"), script.replace("__BOOK__", m.slug(b)), m.HOLD_SCRIPT]
        (out / name).write_text(m.page(f"{b} (1830, Compare)", "\n".join(body), known, KEY, name, bar(m, layers, chapters),
                                       chapters=counts),
                                encoding="utf-8", newline="\n")
        # read back
        written = (out / name).read_text(encoding="utf-8")
        got = json.loads(re.search(r"id=\"verses\">(.*?)</script>", written, re.S)[1])
        seen = {f"{c['n']}:{v['n']}": v for c in got["chapters"] for v in c["verses"]}
        assert seen.keys() == verses.keys(), b
        for ref, text in verses.items():
            v = seen[ref]
            assert read("".join(v["pieces"])) == text, f"{b} {ref}"
            same = lambda markup, part, sw: read(markup, True).split() == read(m.marked(part, 0, [], sw), True).split()
            assert same("".join(v["pieces"]), text, m.modern_at([text], b, ref, text)[0]), f"{b} {ref}: Modern"
            for i, k in enumerate(LETTERS):    # both wordings, line by line, as on the version's own page
                want, got_ = m.lines_of(text, cuts[k].get((b, ref), [])), divided(v, i)
                assert [read(x).strip() for x in got_] == want, f"{b} {ref}: {k}"
                assert all(map(same, got_, want, m.modern_at(want, b, ref, text))), f"{b} {ref}: {k}, Modern"
            own += len(v.get("own", {}))
            total += 1
    assert total == 6604, total
    m.EMPTIED.clear()    # a piece may be empty in Modern ("it came to pass / that"); the page hides a line that is
    m.EMPTIED.update(emptied)
    (out / "index.html").write_text(m.first_page("Book of Mormon, 1830, Compare", known, KEY, counts), encoding="utf-8",
                                    newline="\n")
    print(f"{KEY}: {total} verses and the lines of {len(LETTERS)} versions read back equal, Modern on and off ({own} with their own lines)")
