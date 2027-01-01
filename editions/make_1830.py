"""Write the site's Analysis pages (/analysis/) from the public 1830 text, and one set of pages for each version of it.

    python editions/make_1830.py
    python editions/make_1830.py --add <slug> <table file> "<name>" "<one sentence>"

Reads 0-data/1830/{text,layers,parse} and writes 0-data/1830/pages, which the site serves at /analysis/, and
0-data/1830/forward, served at /1830/, where the same pages were until F201: one short page for each that sends the
reader on. The second form
registers a new version (an entry in layers.json; its table goes in layers/) and builds it. A version is the same
pages with each verse divided into lines: a table gives one row per word of the text, and `break` 1 opens a line.

The text is pinned by its manifest's SHA-256. Every verse on every written page is read back and compared with the text
The grammar tags come from the automatic parse, pinned the same way; no hand corrects it.
Where the text differs from the 1830 printing the word carries a mark; 0-data/1830/notes holds the notes (the wiki's
table, pinned). Every verse is read back before the script reports success: exactly on the plain pages, and every letter and mark on the pages with lines.
"""
import csv, hashlib, html, json, re, shutil, sys
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(Path(__file__).resolve().parent)]
import compare    # the Compare pages
import sentence_caps    # capitals that only open a sentence
import modern_words    # the word lists for Modern, and the verse-by-verse choices

PINNED = "c73850534e5731e7aa16477aa9fa2dd0e37ae6f881d1a11db7e888b3e807f7fb"
PARSE_PINNED = "3449bccbeb596795e63c3c356063dcf13f7dca14fb4d4258a3cea99749b559ab"
DATA = Path(__file__).resolve().parents[1] / "0-data" / "1830"
OUT = DATA / "pages"
FORWARD = DATA / "forward"    # served at /1830/, the Analysis address until F201 (Stan, 2026-12-30)
NOTES_PINNED = "8ad72b8c"
REGISTRY = Path(__file__).resolve().parent / "layers.json"
BOOKS = ["1 Nephi", "2 Nephi", "Jacob", "Enos", "Jarom", "Omni", "Words of Mormon", "Mosiah", "Alma", "Helaman",
         "3 Nephi", "4 Nephi", "Mormon", "Ether", "Moroni"]
SHORT = ["1 Ne", "2 Ne", "Jac", "Eno", "Jar", "Omn", "WoM", "Mos", "Alm", "Hel", "3 Ne", "4 Ne", "Morm", "Eth", "Moro"]
# the notes on the pages: atu-nlp-wiki admin/page-notes.md (Stan, 2026-12-20: one short sentence where one will do)
LABEL = "The 1830 text in today's verses."    # the note of Verses
MARKS = "\u00b0 marks a note; tap it."
# The look is the reader's own (reader.html): its colors, typeface, top bar, pill buttons and line spacing; dark unless the
# reader's light mode is on, at the reader's text size
CSS = """:root{color-scheme:dark;--bg:#1c1f24;--bar:rgba(28,31,36,.95);--text:#d4d0c8;--dim:#8899aa;--faint:#556;
--accent:#7cafc2;--border:rgba(255,255,255,.06);--on:#cfe7f1;--num:#666;--size:17px;--panel:#22262d}
html.light{color-scheme:light;--bg:#f5f0e8;--bar:rgba(245,240,232,.95);--text:#3a3630;--dim:#6a7a8a;--faint:#999;
--accent:#3a7a92;--border:rgba(0,0,0,.06);--on:#1f4f61;--num:#948e85;--panel:#fbf8f2}
*{margin:0;padding:0;box-sizing:border-box}html{background:var(--bg)}
body{color:var(--text);font:var(--size)/1.65 Literata,Georgia,serif;letter-spacing:.02em;word-spacing:.06em;
max-width:42em;margin:0 auto;padding:96px 26px 4em}
@media(max-width:600px){body{padding-left:calc(.75em + 26px);padding-right:calc(.75em + 26px)}}
a{color:var(--accent)}header,.ver{position:fixed;left:0;right:0;background:var(--bar);backdrop-filter:blur(16px);
-webkit-backdrop-filter:blur(16px);border-bottom:1px solid var(--border);z-index:2;letter-spacing:0;word-spacing:0}
.bar{max-width:42em;margin:0 auto;display:flex;align-items:center}
header{top:0;height:44px}header .bar{height:43px;padding:0 14px;justify-content:space-between;font-size:.84em;font-weight:600}
header a{text-decoration:none;white-space:nowrap}header .go{font:600 14px system-ui,sans-serif;color:var(--text);
text-decoration:underline;padding:0 8px}
.ver{top:44px}.ver .bar{padding:8px 14px;gap:6px;line-height:1.4}
.list{position:relative;display:flex;gap:6px;overflow-x:auto;min-width:0;scrollbar-width:none}
.ver a,.ver b,.mod{flex:none;white-space:nowrap;text-decoration:none;color:var(--text);background:rgba(124,175,194,.08);
border:1px solid rgba(124,175,194,.25);border-radius:999px;padding:6px 14px;
font:500 13px -apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;cursor:pointer}
.ver b,.mod[aria-pressed=true]{background:rgba(124,175,194,.22);border-color:rgba(124,175,194,.55);color:var(--on)}
.sep{flex:none;width:1px;height:18px;background:var(--border)}
header svg{display:block;width:18px;height:18px;fill:currentColor}header .ic{display:flex;align-items:center;gap:8px;height:43px;min-width:36px;
justify-content:center;background:none;border:0;color:var(--dim);cursor:pointer;font:inherit}header .right{display:flex;align-items:center;flex:none}header .left{display:flex;align-items:center;min-width:0}
header #books{color:var(--accent);min-width:0}#books svg{flex:none}#books .t{min-width:0;overflow:hidden;text-overflow:ellipsis}#books svg{color:var(--dim);fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round}
.books{display:grid;grid-auto-flow:dense;grid-template-columns:repeat(5,1fr);gap:7px;max-width:360px;letter-spacing:0;word-spacing:0}
@media(max-width:380px){.books{grid-template-columns:repeat(4,1fr)}}
.books a{padding:9px 4px;border-radius:8px;background:rgba(124,175,194,.03);border:1px solid var(--border);color:var(--dim);
font-size:12px;line-height:1.3;text-align:center;text-decoration:none}html.light .books a{border-color:rgba(0,0,0,.12)}
.books a:hover,.books a[aria-expanded=true]{background:rgba(124,175,194,.12);color:var(--text);border-color:rgba(124,175,194,.35)}
.books div{grid-column:1/-1;display:flex;flex-wrap:wrap;gap:5px;padding:8px;border:1px solid var(--border);border-radius:8px}
.books div a{min-width:34px;padding:6px 0}.start{font-size:.65em;text-transform:uppercase;letter-spacing:.1em;color:var(--faint);font-weight:600;margin:2em 0 .8em}
.scrim{position:fixed;inset:0;background:rgba(0,0,0,.45);z-index:4;display:none}.scrim.open{display:block}.scrim.over{z-index:6}
/* the verses of a chapter, as in the reader */
#pick{position:fixed;top:50%;left:50%;transform:translate(-50%,-50%);width:280px;max-width:90vw;max-height:80vh;overflow-y:auto;background:var(--panel);
border:1px solid var(--border);border-radius:12px;padding:16px 20px 20px;z-index:7;display:none;letter-spacing:0;word-spacing:0;outline:0}#pick.open{display:block}
#pick a{text-decoration:none}#pick>a{font-size:.92em;font-weight:600}#pick p{font-size:.72em;color:var(--dim);margin-bottom:12px}
#pick div{display:flex;flex-wrap:wrap;gap:4px}#pick div a{width:44px;height:44px;display:flex;align-items:center;justify-content:center;border-radius:6px;
font-size:.72em;color:var(--dim)}#pick div a:hover{background:rgba(124,175,194,.12);color:var(--text)}
#toc,#sheet{position:fixed;left:0;right:0;max-width:42rem;margin:0 auto;background:var(--panel);z-index:5;overflow-y:auto;
visibility:hidden;letter-spacing:0;word-spacing:0;outline:0}#toc.open,#sheet.open{visibility:visible}
#toc{top:44px;max-height:calc(100vh - 60px);padding:16px 20px 20px;border-radius:0 0 16px 16px;border-bottom:1px solid var(--border)}
#sheet{bottom:0;max-height:85vh;padding:0 20px 14px;border-radius:16px 16px 0 0;border-top:1px solid var(--border);transform:translateY(100%);
transition:transform .3s cubic-bezier(.32,.72,0,1),visibility 0s .3s;font-size:17px}#sheet.open{transform:none;transition:transform .3s cubic-bezier(.32,.72,0,1)}
#sheet .grab{width:36px;height:4px;border-radius:2px;background:rgba(128,128,128,.3);margin:8px auto 6px}
#sheet h3{font-size:.6em;text-transform:uppercase;letter-spacing:.1em;color:var(--dim);font-weight:600;margin:10px 0 4px}
#sheet label{display:flex;align-items:center;justify-content:space-between;padding:7px 0;font-size:.82em;line-height:1.35;cursor:pointer}
#sheet label+label{border-top:1px solid var(--border)}#sheet small{display:block;font-size:.83em;color:var(--dim)}
#sheet input{appearance:none;-webkit-appearance:none;flex:none;position:relative;width:40px;height:24px;margin-left:12px;border-radius:12px;background:rgba(128,128,128,.25);cursor:pointer}
#sheet input::after{content:"";position:absolute;top:3px;left:3px;width:18px;height:18px;border-radius:50%;background:#888;transition:left .2s}
#sheet input:checked{background:var(--accent)}#sheet input:checked::after{left:19px;background:#fff}
.sizes{display:flex;gap:6px}.sizes button{flex:1;padding:7px 0;border-radius:8px;border:1px solid var(--border);background:none;color:var(--dim);
font:13px Literata,Georgia,serif;cursor:pointer}.sizes button[aria-pressed=true]{background:rgba(124,175,194,.15);border-color:rgba(124,175,194,.35);color:var(--accent)}
/* punctuation and the capitals that only open a sentence are off where the page shows lines, as in the reader */
.p,.cap{font-style:normal}html.bare :is(.l,#out) .p{font-size:0}html.bare :is(.l,#out) .p.d{display:inline-block;width:4px}
html.bare :is(.l,#out) .cap{text-transform:lowercase}html.nonum .n{display:none}.l[hidden]{display:none}
.v,h2,.ch{scroll-margin-top:6em}h1{font-weight:400;font-size:1.6em;line-height:1.2;margin:.6em 0 .5em}
h2{font-size:.88em;font-weight:600;color:var(--dim);border-bottom:1px solid var(--border);margin:2.2em 0 1em;padding-bottom:6px}
p{margin:0 0 .8em}.table{overflow-x:auto;margin:1em 0}table{border-collapse:collapse;font-size:.8em;line-height:1.4}
th,td{text-align:left;vertical-align:top;padding:5px 8px;border-bottom:1px solid var(--border)}th{color:var(--dim);font-weight:600}.label a{overflow-wrap:anywhere}.label{font-size:.72em;line-height:1.6;color:var(--dim);margin:.6em 0 1.4em}
.ch{font:600 13px system-ui,sans-serif;color:var(--dim);margin-right:.6em}
.h{font-style:italic;opacity:.65;font-size:.9em}
.n{color:var(--num);font-size:.6em;vertical-align:super;margin-right:3px}@media(min-resolution:2dppx){html:not(.light) .n{color:#55585d}}
.l{display:block;line-height:1.22;margin-bottom:1.5em;padding-left:1.4em;text-indent:-1.4em}
p.v>.n+.l,p.v>.n+.g>.l:first-child,.aid p.v>.n+.g{margin-top:.2em}p.v>.l:last-child,p.v>.g:last-child>.l:last-child{margin-bottom:0}
/* lines that are one while Modern is on (joined()) */
.g{display:contents}.aid .g{display:block;line-height:1.22;margin-bottom:1.5em;padding-left:1.4em;text-indent:-1.4em}.aid p.v>.g:last-child{margin-bottom:0}
.aid .g>.l:not([hidden]){display:inline;padding:0}
/* verse numbers off: one even gap between every line, as in the reader (body.show-lines.hide-verse-num); with no number
   to mark it, the gap before the next verse was smaller than the gap inside one (Mosiah 15:10-11, 2027-01-01).
   Only verses drawn as lines: a page of verse prose keeps its paragraph gap */
html.nonum p.v:has(>.l,>.g){margin-bottom:0}html.nonum p.v>.n+.l,html.nonum p.v>.n+.g>.l:first-child,html.nonum .aid p.v>.n+.g{margin-top:0}
html.nonum p.v>.l:last-child,html.nonum p.v>.g:last-child>.l:last-child,html.nonum .aid p.v>.g:last-child{margin-bottom:1.5em}
u.sw{text-decoration:underline dotted rgba(124,175,194,.55);text-underline-offset:3px}u.sw.q{text-decoration:none}
html.light u.sw{text-decoration-color:rgba(58,122,146,.4)}.aid u.sw{color:#7cafc2;text-decoration:none;cursor:pointer}
html.light .aid u.sw{color:#3a7a92}.aid u.sw.on{background:#f4e3b2;color:#1f1d1a}
.nt{font-style:normal;cursor:pointer;color:#e0915c;padding:0 .12em}.nt::after{content:"\\00b0"}.nt.slip{color:#6f675c}.nt.kept{color:#8aa4b8}
html.light .nt{color:#b3541e}html.light .nt.slip{color:#bfb5a6}html.light .nt.kept{color:#4f6f8a}.nt.on,.w.on{background:#f4e3b2;color:#1f1d1a}
#info{position:fixed;left:0;right:0;bottom:0;flex-direction:column;max-height:45vh;background:#22262d;color:#d4d0c8;border-top:1px solid #7cafc2;
z-index:3;font:15px/1.4 system-ui,sans-serif;display:none}#info a{color:#9fd0ff}
#info .ih{flex:none;text-align:right;padding:.45em 1em 0}#info-body{flex:1 1 auto;min-height:0;overflow-y:auto;padding:.3em 1em .7em}
#info .tip-close{background:none;border:1px solid rgba(124,175,194,.6);color:#d4d0c8;border-radius:12px;padding:.15em .8em;font:14px system-ui,sans-serif;cursor:pointer}"""

# before the page is drawn: the reader's light mode, text size and verse numbers, and punctuation off unless switched on
THEME_SCRIPT = """<script>(function(){var h=document.documentElement,g=function(k){try{return localStorage.getItem('bomreader-'+k)}catch(e){}};
h.classList.toggle('light',g('light')==='1');h.classList.toggle('nonum',g('verse-num')==='0');h.classList.toggle('bare',g('punct')!=='1');
h.style.setProperty('--size',{small:'15px',large:'20px'}[g('size')]||'17px')})()</script>"""

# the reader's icons
GEAR = ("<svg viewBox=\"0 0 24 24\"><path d=\"M19.14 12.94c.04-.3.06-.61.06-.94 0-.32-.02-.64-.07-.94l2.03-1.58a.49.49 0 00.12-.61l-1.92-3.32a.49.49 0 00-.59-.22l-2.39.96c-.5-.38-1.03-.7-1.62-.94l-.36-2.54a.48.48 0 00-.48-.41h-3.84a.48.48 0 00-.48.41l-.36 2.54c-.59.24-1.13.57-1.62.94l-2.39-.96a.49.49 0 00-.59.22L2.74 8.87a.48.48 0 00.12.61l2.03 1.58c-.05.3-.07.62-.07.94s.02.64.07.94l-2.03 1.58a.49.49 0 00-.12.61l1.92 3.32c.12.22.37.29.59.22l2.39-.96c.5.38 1.03.7 1.62.94l.36 2.54c.05.24.26.41.48.41h3.84c.24 0 .44-.17.48-.41l.36-2.54c.59-.24 1.13-.56 1.62-.94l2.39.96c.22.08.47 0 .59-.22l1.92-3.32c.12-.22.07-.47-.12-.61l-2.01-1.58zM12 15.6A3.6 3.6 0 1115.6 12 3.61 3.61 0 0112 15.6z\"/></svg>")
HELP = ("<svg viewBox=\"0 0 24 24\"><path d=\"M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm1 17h-2v-2h2v2zm2.07-7.75l-.9.92C13.45 12.9 13 13.5 13 15h-2v-.5c0-1.1.45-2.1 1.17-2.83l1.24-1.26c.37-.36.59-.86.59-1.41 0-1.1-.9-2-2-2s-2 .9-2 2H8c0-2.21 1.79-4 4-4s4 1.79 4 4c0 .88-.36 1.68-.93 2.25z\"/></svg>")
MENU = "<svg viewBox=\"0 0 24 24\"><path d=\"M3 6h18M3 12h18M3 18h18\"/></svg>"
HOUSE = "<svg viewBox=\"0 0 24 24\"><path d=\"M10 20v-6h4v6h5v-8h3L12 3 2 12h3v8z\"/></svg>"    # Home, top left (F222)
SEARCH = "<svg viewBox=\"0 0 24 24\"><path d=\"M15.5 14h-.79l-.28-.27A6.47 6.47 0 0016 9.5 6.5 6.5 0 109.5 16c1.61 0 3.09-.59 4.23-1.57l.27.28v.79l5 4.99L20.49 19l-4.99-5zm-6 0C7.01 14 5 11.99 5 9.5S7.01 5 9.5 5 14 7.01 14 9.5 11.99 14 9.5 14z\"/></svg>"


def books_grid(chapters):
    """the reader's grid of books; CONTROLS opens a book's chapters, then a chapter's verses. chapters: {book: [verses in each]}"""
    return "<div class=\"books\">" + "".join(f"<a href=\"{slug(b)}.html\" data-n=\"{' '.join(map(str, chapters[b]))}\" title=\"{b}\">{s}</a>"
                                           for b, s in zip(BOOKS, SHORT)) + "</div>"


def switch(key, name, says=""):
    return f"<label><span>{name}{f'<small>{says}</small>' if says else ''}</span><input type=\"checkbox\" role=\"switch\" data-k=\"{key}\"></label>"


def sheet(lines, numbers):
    """the reader's settings panel, with the switches that do something on this page"""
    rows = ((switch("punct", "Punctuation", "Show punctuation and sentence capitals in the lines") if lines else "")
            + (switch("verse-num", "Verse numbers", "Show small superscript verse numbers") if numbers else ""))
    sizes = "".join(f"<button type=\"button\" data-size=\"{s}\">{s.capitalize()}</button>" for s in ("small", "medium", "large"))
    return ("<div class=\"scrim\"></div><div id=\"sheet\" role=\"dialog\" aria-modal=\"true\" tabindex=\"-1\" aria-label=\"Settings\"><div class=\"grab\"></div>"
            + (f"<h3>Reading</h3>{rows}" if rows else "") + f"<h3>Text size</h3><div class=\"sizes\">{sizes}</div>"
            f"<h3>Display</h3>{switch('light', 'Light mode')}</div>")


# the settings panel and the books panel; a change keeps the verse being read in place
CONTROLS = """<script>(function(){var h=document.documentElement,scrim=document.querySelector('.scrim'),stack=[];
function get(k){try{return localStorage.getItem('bomreader-'+k)}catch(e){}}function put(k,v){try{localStorage.setItem('bomreader-'+k,v)}catch(e){}}
function shade(){scrim.classList.toggle('open',stack.length>0);scrim.classList.toggle('over',stack.length>1)}
function shut(){var o=stack.pop();if(!o)return;o.panel.classList.remove('open');shade();o.from.setAttribute('aria-expanded','false');o.from.focus({preventScroll:true})}
function shutAll(){while(stack.length)shut()}
function open(b,p){stack.push({panel:p,from:b});p.classList.add('open');shade();b.setAttribute('aria-expanded','true');p.scrollTop=0;p.focus({preventScroll:true})}
function swap(b,p){var was=stack.length&&stack[0].panel===p;shutAll();if(!was)open(b,p)}
scrim.addEventListener('click',shut);document.addEventListener('keydown',function(e){if(!stack.length)return;var panel=stack[stack.length-1].panel;if(e.key==='Escape'){shut();return}
if(e.key!=='Tab')return;var all=panel.querySelectorAll('a,button,input'),at=document.activeElement,end=e.shiftKey?all[0]:all[all.length-1];
if(at===end||!panel.contains(at)||(e.shiftKey&&at===panel)){e.preventDefault();(e.shiftKey?all[all.length-1]:all[0]).focus()}});
function held(change){var bar=document.querySelector('.ver').getBoundingClientRect().bottom+8,all=document.querySelectorAll('.v'),v=null,top=0;
for(var i=0;i<all.length&&scrollY>0;i++)if(all[i].getBoundingClientRect().bottom>bar){v=all[i];top=v.getBoundingClientRect().top;break}
change();if(v)scrollBy(0,v.getBoundingClientRect().top-top)}
var sheet=document.getElementById('sheet'),gear=document.getElementById('gear');gear.addEventListener('click',function(){show();swap(gear,sheet)});
var to={light:['light','1','0'],punct:['bare','1','0'],'verse-num':['nonum','1','0']};
function show(){sheet.querySelectorAll('input').forEach(function(i){var k=i.getAttribute('data-k'),c=h.classList.contains(to[k][0]);i.checked=k==='light'?c:!c});
sheet.querySelectorAll('button').forEach(function(b){b.setAttribute('aria-pressed',b.getAttribute('data-size')===(get('size')||'medium'))})}
sheet.addEventListener('change',function(e){var k=e.target.getAttribute('data-k'),on=e.target.checked;put(k,on?'1':'0');
held(function(){h.classList.toggle(to[k][0],k==='light'?on:!on)})});
sheet.addEventListener('click',function(e){var s=e.target.getAttribute('data-size');if(!s)return;put('size',s);
held(function(){h.style.setProperty('--size',{small:'15px',medium:'17px',large:'20px'}[s])});show();
sheet.querySelectorAll('button').forEach(function(b){b.setAttribute('aria-pressed',b===e.target)})});
var grid=document.querySelector('.books');if(!grid)return;var here=location.pathname.split('/').pop();
var pick=document.createElement('div');pick.id='pick';pick.tabIndex=-1;pick.setAttribute('role','dialog');pick.setAttribute('aria-modal','true');document.body.appendChild(pick);
function counts(a){return a.getAttribute('data-n').split(' ')}
function link(box,to,text,says){var x=document.createElement('a');x.href=to;x.textContent=text;if(says)x.setAttribute('aria-label',says);box.appendChild(x);return x}
function verses(from,book,c){var f=book.getAttribute('href'),all=counts(book),d=document.createElement('div');pick.textContent='';
pick.setAttribute('aria-label',book.title+' '+c+': select a verse');link(pick,all.length>1?f+'#c'+c:f,'Chapter '+c);
pick.appendChild(document.createElement('p')).textContent='Select a verse:';for(var v=1;v<=+all[c-1];v++)link(d,f+'#v'+c+'-'+v,v,book.title+' '+c+':'+v);
pick.appendChild(d);open(from,pick)}
function chapters(a){var old=grid.querySelector('div'),same=old&&old.previousSibling===a;if(old){old.previousSibling.setAttribute('aria-expanded','false');old.remove()}
if(same)return;var d=document.createElement('div'),n=counts(a).length,f=a.getAttribute('href');
for(var c=1;c<=n;c++)link(d,f+'#c'+c,c,a.title+' '+c).setAttribute('aria-expanded','false');
a.after(d);a.setAttribute('aria-expanded','true')}
grid.addEventListener('click',function(e){var a=e.target.closest('a');if(!a||e.ctrlKey||e.metaKey||e.shiftKey)return;
e.preventDefault();if(!a.hasAttribute('data-n'))verses(a,a.parentNode.previousSibling,+a.textContent);else if(counts(a).length>1)chapters(a);else verses(a,a,1)});
pick.addEventListener('click',function(e){var a=e.target.closest('a');if(!a||e.ctrlKey||e.metaKey||e.shiftKey)return;
var same=a.hash===location.hash&&a.pathname===location.pathname;shutAll();if(same){e.preventDefault();var t=a.hash&&document.querySelector(a.hash);
if(t)t.scrollIntoView();else{scrollTo(0,0);dispatchEvent(new Event('hashchange'))}}});
var toc=document.getElementById('toc'),books=document.getElementById('books');if(!toc)return;
books.addEventListener('click',function(e){e.preventDefault();var a=grid.querySelector('a[href="'+here+'"]');
if(a&&counts(a).length>1&&!(grid.querySelector('div')&&grid.querySelector('div').previousSibling===a))chapters(a);swap(books,toc)})})()</script>"""

# "Reader" goes to the verse being read
BACK_SCRIPT = """<script>(function(){var a=document.querySelector('header .go'),base=a.getAttribute('href'),book=a.getAttribute('data-book');
if(!book)return;function keep(){var v=null;if(scrollY>0){var all=document.querySelectorAll('.v[id]');for(var i=0;i<all.length;i++)
if(all[i].getBoundingClientRect().bottom>document.querySelector('.ver').getBoundingClientRect().bottom+8){v=all[i];break}}a.setAttribute('href',base+'#'+book+(v?'-'+v.id.slice(1):''))}
['pointerdown','touchstart','focus','click','contextmenu'].forEach(function(e){a.addEventListener(e,keep,{passive:true})})})()</script>"""

def esc(text):
    return html.escape(text, quote=False)


def slug(book):
    return book.lower().replace(" ", "-")


def table_rows(path):
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE))


def load(src):
    m = src / "manifest.json"
    assert hashlib.sha256(m.read_bytes()).hexdigest() == PINNED, "not the pinned public text"
    listed = json.loads(m.read_text(encoding="utf-8"))["sha256"]
    for name in [f"{b.replace(' ', '_')}.txt" for b in BOOKS] + ["headings.tsv", "words.tsv", "paragraphs.tsv"]:
        h = listed[name]
        assert hashlib.sha256((src / name).read_bytes()).hexdigest() == h, f"{name} does not match the manifest"
    books = {}
    for b in BOOKS:
        raw = (src / f"{b.replace(' ', '_')}.txt").read_text(encoding="utf-8").replace("\r\n", "\n")
        verses = {}
        for block in raw.strip().split("\n\n"):
            head, _, body = block.strip("\n").partition("\n")
            name, ref = head.rsplit(" ", 1)
            assert name == b and body and "\n" not in body and ref not in verses, head
            verses[ref] = body
        books[b] = verses
    headings = {(r["book"], r["before"]): r["heading"] for r in table_rows(src / "headings.tsv")}
    assert all(b in books and (v in books[b] or v == "end") for b, v in headings), "a heading points at no verse"
    return books, headings


WORDS = {}      # (book, ref) -> [(start, end, word number)]
# Choices for the 1830 wording that the word lists do not make: "exceeding" by what it modifies, and the plural
# "hath" / "doth" and other -eth verbs read one by one, and the verbs told in the past ("he saith unto me" in a story is
# "he said to me"; "saith the Lord" stays "says") (modern-1830.tsv: word number in words.tsv, verse, form, modern)
CHOSEN = {}     # word number -> modern word
WHO = {}        # word number -> "who" / "whom" where "which" means a person (w276; which-who-1830.tsv)
OVERLAID = set()    # words of WHO inside another swap that keeps "which"


def modern_at(pieces, book, ref, text):
    """each line's swaps. They are chosen once on the whole verse and then laid over the lines, so every version reads
    the same however it divides the verse"""
    swaps = mend(modern(book, ref, text), text, 0, WORDS[book, ref], CHOSEN, f"{book_id(book)} {ref}")
    for start, end, n in WORDS[book, ref]:    # "which" of people
        if n not in WHO:
            continue
        new = WHO[n].capitalize() if text[start].isupper() else WHO[n]
        i = next((i for i, s in enumerate(swaps) if s[0] < end and s[1] > start), None)
        if i is None:
            swaps.append((start, end, new, True))
        else:    # already inside a phrase's swap: change the "which" it carries over
            x, y, phrase, quiet = swaps[i]
            changed, k = re.subn(r"(?i)\bwhich\b", new, phrase, count=1)
            if k:
                swaps[i] = (x, y, changed, quiet)
            else:
                OVERLAID.add(n)
    for start, end, n in WORDS[book, ref]:    # a word read one by one, and "shew", where no other swap holds the word
        word = text[start:end]
        new = CHOSEN.get(n) if word.lower() != "exceeding" else None
        if re.fullmatch(r"(?i)shew(n|ed|ing|eth|est)?", word):
            new = word.lower().replace("shew", "show").replace("showeth", "shows").replace("showest", "show")
        if new and new != word.lower() and not any(s[0] < end and s[1] > start for s in swaps):
            swaps.append((start, end, new.capitalize() if word[0].isupper() else new, True))
    swaps.sort()
    spans, at = [], 0
    for piece in pieces:
        at = text.index(piece, at)
        spans.append((at, at + len(piece)))
        at += len(piece)
    out = [[] for _ in pieces]
    for x, y, new, quiet in swaps:
        parts = [(i, max(x, a), min(y, b)) for i, (a, b) in enumerate(spans) if x < b and y > a]
        words, have = new.split(), [len(text[p:q].split()) for _, p, q in parts]
        if len(parts) == 1:
            shares = [new]
        elif not re.search(r"\w", new):    # only a mark is left (", that" -> ","): it closes the line before
            shares = [new] + [""] * (len(parts) - 1)
        elif len(words) == sum(have):    # word for word
            shares = [" ".join(words[sum(have[:i]):sum(have[:i + 1])]) for i in range(len(parts))]
        else:    # fewer or more words: first to lines that are wholly part of the phrase, so none is left empty
                 # ("Now it came to pass / that" -> "Now" / ""), then to the last ("did / rejoice" -> "" / "rejoiced")
            whole = [j for j, (i, p, q) in enumerate(parts)
                     if not re.search(r"\w", text[spans[i][0]:p] + text[q:spans[i][1]])]
            order = whole + [j for j in reversed(range(len(parts))) if j not in whole]
            to = sorted(order[:len(words)])
            # joining words (and "behold", "yes") stay together, on the lines that need a word ("Behold now it came to pass / that" ->
            # "Behold now" / "", not "Behold" / "now"; ClWiki, w432)
            if all(re.sub(r"[^a-z]", "", w.lower()) in JOINING | {"behold", "yes"} for w in words):
                to = sorted((whole or [0])[:len(words)])    # no whole line: the line the phrase begins on ("Yes, and")
            shares = [""] * len(parts)
            for n_, j in enumerate(to):
                shares[j] = words[n_] if j != to[-1] else " ".join(words[n_:])
        for (i, p, q), share in zip(parts, shares):
            a = spans[i][0]
            out[i].append((p - a, q - a, share, quiet))
    for piece, mine in zip(pieces, out):
        left, done = "", 0
        for x, y, new, _ in mine:
            left += piece[done:x] + new
            done = y
        # a line holding only the "that" of "it came to pass / that" closes up, since Modern drops the word everywhere
        if not (left + piece[done:]).strip() and piece.strip(" ,") != "that":
            EMPTIED.add(f"{book_id(book)} {ref}: {piece}")
    return out


# words that only join: a line must not be left with nothing else (atu-nlp-wiki, admin/layer-rules/joining-words.md)
JOINING = set("and but or nor for yet that if because as soon wherefore therefore nevertheless moreover now then thus also again "
              "even yea inasmuch insomuch".split())


def only_joins(words):
    words = ["".join(c for c in w.lower() if c.isalpha()) for w in re.split(r"\s+|--|\u2014", words)]
    return any(words) and all(w in JOINING for w in words if w)


def joined(pieces, swaps):
    """[(first, last)]: the lines to show as one while Modern is on. Modern turns "And it came to pass / that he returned" into
    "And / then he returned": a line it leaves with joining words alone takes the next line of its verse, until a
    line has another word. A line that holds only such words in the 1830 wording stays."""
    modern = []
    for piece, mine in zip(pieces, swaps):
        left, done = "", 0
        for x, y, new, _ in mine:
            left += piece[done:x] + new
            done = y
        modern.append(left + piece[done:])
    out, i = [], 0
    while i < len(pieces):
        last = i
        if only_joins(modern[i]) and not only_joins(pieces[i]):
            while last + 1 < len(pieces) and only_joins(" ".join(modern[i:last + 1])):
                last += 1
            if any(re.search(r"\w", x) for x in modern[i + 1:last + 1]):
                out.append((i, last))
            else:
                last = i
        i = last + 1
    return out


def grouped(lines, groups, name):
    """the lines' markup, with a wrapper around each group; the space inside it shows only while the lines are one"""
    lines = list(lines)
    for a, z in reversed(groups):
        lines[a:z + 1] = [f"<span class=\"{name}\">{' '.join(lines[a:z + 1])}</span>"]
    return lines


def breaks_of(table, words):
    """{(book, ref): [(end of the word before, start of the word that opens a line)]}; the table matches words.tsv"""
    rows = table_rows(table)
    assert len(rows) == len(words), f"{table.name}: {len(rows)} rows for {len(words)} words"
    cuts, last = {}, None
    for r, w in zip(rows, words):
        assert (r["word"], r["book"], r["verse"], r["form"]) == (w["word"], w["book"], w["verse"], w["form"]), \
            f"{table.name}: row {r['word']} is not that word"
        key = (w["book"], w["verse"])
        if last and last[0] == key and r["break"] == "1":
            cuts.setdefault(key, []).append((int(last[1]), int(w["start"])))
        last = (key, w["end"])
    return cuts


def breaks_in(table, words, pinned):
    """breaks_of for a table of some verses only: its hash is the pinned one, each verse is whole, each row is that word"""
    assert hashlib.sha256(table.read_bytes()).hexdigest() == pinned, f"{table.name} is not the pinned file"
    at, whole, verses = {w["word"]: w for w in words}, {}, {}
    for w in words:
        whole.setdefault((w["book"], w["verse"]), []).append(w["word"])
    for r in table_rows(table):
        w = at.get(r["word"])
        assert w and (r["book"], r["verse"], r["form"]) == (w["book"], w["verse"], w["form"]), f"{table.name}: row {r['word']} is not that word"
        verses.setdefault((w["book"], w["verse"]), []).append((r, w))
    cuts = {}
    for key, pairs in verses.items():
        assert [w["word"] for _, w in pairs] == whole[key] and pairs[0][0]["break"] == "1", f"{table.name}: {key} is not whole"
        cuts[key] = [(int(a["end"]), int(w["start"])) for (_, a), (r, w) in zip(pairs, pairs[1:]) if r["break"] == "1"]
    return cuts


def load_paragraphs(path, books):
    """{(book, ref): [offsets in the verse where a paragraph of the 1830 printing opens]}"""
    opens = {}
    for r in table_rows(path):
        text, at = books[r["book"]][r["verse"]], int(r["offset"])
        assert (at == 0) == (r["place"] == "start") and (at == 0 or text[at - 1] in " -\u2014"), \
            f"{r['book']} {r['verse']}: a paragraph opens inside a word"
        opens.setdefault((r["book"], r["verse"]), []).append(at)
    return opens


def lines_of(text, cuts):
    at = [0]
    for prev_end, start in cuts:
        space = text[prev_end:start].rfind(" ")
        at.append(prev_end + space + 1 if space >= 0 else start)
    at.append(len(text))
    out = [text[a:b].strip() for a, b in zip(at, at[1:])]
    assert all(out) and "".join("".join(out).split()) == "".join(text.split()), "lines do not reassemble to the verse"
    return out


def credit(layer):
    """a layer's licence credit, the licence's name a link to it"""
    if "credit" not in layer:
        return ""
    name = "CC BY-NC 4.0"
    assert name in layer["credit"], "the credit names its licence"
    return esc(layer["credit"]).replace(name, f"<a href=\"{layer['licence']}\">{name}</a>")


# the About page; its sources and figures are said here once, not on each page
# the About page: the reader's text (F223, ClWiki's refinement of the owner's draft, wiki 88376df7), then this page's
# own facts on how its lines were made (w395); its sources and figures are said here once, not on each page
ABOUT = ("<p><b>The text.</b> This site uses the first edition (1830). The wording of the 1830 printing is usually kept. "
         "The few exceptions have a note on the Analysis pages. Royal Skousen’s work informed some of the places where the "
         "1830 text has been modified. Other editions of the Book of Mormon influenced others.</p>"
         "<p><b>Marks.</b> On the Analysis pages, ° marks a note. A pale ° marks a slip of a letter. Tap the mark to read the note.</p>"
         "<p><b>Modern wording.</b> To make the text more approachable for modern readers, the Modern button shows archaic words "
         "and phrases in more modern English. Words and phrases that have been changed appear in blue. Tap one to see the original.</p>"
         "<p><b>Brief summaries.</b> A very brief overview of each book gives readers essential background and key themes. "
         "<a href=\"../#introductions\">Read the summaries</a></p>"
         "<p><b>The lines.</b> Line breaks show the divisions between ideas, clauses, or chunks of speech. When a line is too "
         "long for the screen, it continues on the next row, indented to distinguish it from a new line. In the reader, turn Lines off to read "
         "the text in the Book of Mormon’s modern verse divisions.</p>"
         "<p><b>Mechanical breaks.</b> Automated text parsers and segmenters were used to create some of the layers on the site. "
         "The Analysis view lets you examine these divisions and explore how different linguistic theories map onto the text "
         "of the Book of Mormon. Programs made every version here but Verses and Paragraphs; no line was moved by hand. The "
         "grammar the programs read was corrected first, under written rules. A lone "    # no claim that AI did or did not do anything (Stan, 2026-12-27)
         "“and” moves to the next line; that step is ours. The 1830 punctuation had some influence.</p>"
         "<p><b>Search and study.</b> Find a word or phrase anywhere in the text, explore its different forms, and see the words "
         "around it. Compare how often words appear in different books, explore how sentences are built, or find a verse you "
         "only partly remember. <a href=\"search/\">Explore the search and study tools</a></p>")
# version and its source
SOURCES = [("clauses", "Each line is a clause; a clause interrupted by another goes on in a new line. A relative clause stays on one line with the noun or pronoun it describes, up to 30 syllables, as in the cola of ancient rhetoric (Marschall 2024)."),
           ("discourse-units", "SLSeg 0.2: Tofiloski, Brooke and Taboada, 2009"),
           ("edu-trained", "IsaNLP RST Parser v3: Elena Chistova"),
           ("cola", "Nässelqvist, <i>Public Reading in Early Christianity</i>, 2015, pp. 128–133"),
           ("speech-units", "Croft, “Intonation Units and Grammatical Structure,” <i>Linguistics</i> 33, 1995; for “as … as” and “so … as”, "
            "Quirk and others, <i>A Comprehensive Grammar of the English Language</i>, 1985, §7.86"),
           ("predicted-pauses", "Watson and Gibson, <i>Language and Cognitive Processes</i> 19, 2004")]
# w395: the page says nothing about accuracy; it claims none, and "with no hand corrections" above says how the lines
# were made. Accuracy on this text has not been measured (w394); the dataset's documentation says so for scholars.


def about(layers):
    rows = "".join(f"<tr><td><a href=\"{k}/\">{esc(layers[k]['short'])}</a></td><td>{source}</td></tr>"
                   for k, source in SOURCES)
    body = [f"<h1>About this version of the Book of Mormon</h1>{ABOUT}",
            "<div class=\"table\"><table><tr><th>Version</th><th>Source</th></tr>"
            f"{rows}</table></div>"]
    (OUT / "about.html").write_text(page("About this version of the Book of Mormon", "\n".join(body), layers, ""), encoding="utf-8", newline="\n")


# a view that left the site -> the view its old addresses lead to, at the same book and verse
MOVED = {"clause-pieces": "clauses"}    # Atoms (Stan, 2026-12-19, w368: published methods only)


def forward():
    """F201: every page the site served at /1830/ sends the reader on to its address under /analysis/, the concordance's
    too, keeping everything after ? and # (the verse, and on the concordance the whole search); location.replace, so Back
    skips it; a plain link without script. The views in MOVED go straight to the view that replaced them."""
    if FORWARD.exists():
        shutil.rmtree(FORWARD)
    names = sorted({p.relative_to(OUT).as_posix() for p in OUT.rglob("*.html")}
                   | {f"{old}/{n}" for old in MOVED for n in ["index.html"] + [f"{slug(b)}.html" for b in BOOKS]}
                   | {"search/index.html"})
    for name in names:
        first, _, rest = name.partition("/")
        target = f"{MOVED.get(first, first)}/{rest}" if rest else name
        target = target[:-len("index.html")] if target.endswith("index.html") else target
        to = "../" * (name.count("/") + 1) + "analysis/" + target
        f = FORWARD / name
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text("<!DOCTYPE html>\n<html lang=\"en\"><head><meta charset=\"utf-8\"><title>Book of Mormon, 1830, Analysis</title>"
                     f"<link rel=\"canonical\" href=\"{to}\"><script>location.replace('{to}'+location.search+location.hash)</script>"
                     f"<noscript><meta http-equiv=\"refresh\" content=\"0;url={to}\"></noscript></head>"
                     f"<body><a href=\"{to}\">Open Analysis</a></body></html>\n", encoding="utf-8", newline="\n")
    return len(names)


CLASSES = {"ADJ": "adjective", "ADP": "preposition", "ADV": "adverb", "AUX": "auxiliary", "CCONJ": "conjunction",
           "DET": "determiner", "INTJ": "interjection", "NOUN": "noun", "NUM": "number", "PART": "particle",
           "PRON": "pronoun", "PROPN": "name", "SCONJ": "subordinator", "SYM": "symbol", "VERB": "verb", "X": "other",
           "PUNCT": "punctuation"}
RELATIONS = {"root": "main word of the sentence", "nsubj": "subject", "csubj": "clause as subject", "obj": "object",
             "iobj": "indirect object", "obl": "phrase attached to a verb or adjective", "vocative": "person addressed",
             "expl": "filler word", "dislocated": "element set apart", "advcl": "adverbial clause",
             "advmod": "adverb modifier", "discourse": "discourse word", "aux": "auxiliary", "cop": "linking verb",
             "mark": "word introducing a clause", "nmod": "phrase modifying a noun", "appos": "renaming phrase",
             "nummod": "number modifier", "acl": "clause modifying a noun", "amod": "adjective modifier",
             "det": "determiner", "case": "preposition or marker", "conj": "joined item", "cc": "coordinating word",
             "fixed": "part of a fixed phrase", "flat": "part of a name", "compound": "part of a compound",
             "list": "list item", "parataxis": "clause set beside", "orphan": "stranded item", "punct": "punctuation",
             "ccomp": "clause as complement", "xcomp": "complement sharing a subject", "dep": "unclear relation",
             "goeswith": "part of a split word", "reparandum": "corrected start"}
SUBTYPES = {"pass": "passive", "poss": "possessive", "relcl": "relative clause", "prt": "verb particle",
            "tmod": "time", "npmod": "measure", "unmarked": "no preposition", "agent": "agent", "outer": "outer",
            "preconj": "before the pair", "predet": "before the determiner", "desc": "describing"}


def relation(deprel):
    base, _, sub_ = deprel.partition(":")
    return RELATIONS.get(base, base) + (f" ({SUBTYPES.get(sub_, sub_)})" if sub_ else "")


def load_parse(folder, words):
    """{(book, ref): [(start offset of a word's piece, its label, its details)]}, one entry per word of words.tsv"""
    m = folder / "manifest.json"
    assert hashlib.sha256(m.read_bytes()).hexdigest() == PARSE_PINNED, "not the pinned parse"
    info = json.loads(m.read_text(encoding="utf-8"))
    assert info["text_manifest_sha256"] == PINNED    # the corrected parse: its corrections are counted in the pinned manifest
    for name, h in info["sha256"].items():
        assert hashlib.sha256((folder / name).read_bytes()).hexdigest() == h, f"{name} does not match the manifest"
    verses = {b: json.loads((folder / f"{b.replace(' ', '_')}.json").read_text(encoding="utf-8")) for b in BOOKS}
    tokens = {}
    for b, refs in verses.items():
        sentence_caps.PARSE[book_id(b)] = refs
        for ref, sentences in refs.items():
            got = []
            for sentence in sentences:
                forms = {t[0]: t[5] for t in sentence}
                for i, head, deprel, upos, _lemma, _form, start, end in sentence:    # every token: the parse has none for marks alone,
                    got.append((start, end, CLASSES[upos], relation(deprel)                   # and a word it tags PUNCT keeps that label
                                + (f" of \u201c{forms[head]}\u201d" if head else "")))
            tokens[b, ref] = got
    tags = {}
    for w in words:
        start, end = int(w["start"]), int(w["end"])
        mine = [t for t in tokens[w["book"], w["verse"]] if t[0] < end and t[1] > start]
        assert mine, f"word {w['word']} has no token"
        label = " + ".join(dict.fromkeys(t[2] for t in mine))
        tags.setdefault((w["book"], w["verse"]), []).append((start, end, label, "; ".join(f"{t[2]}: {t[3]}" for t in mine)))
    return tags


def tagged(text, line, at, tags, notes, low):
    """the line's words, each with its class under it; `at` is the line's offset in the verse"""
    end = at + len(line)
    words = [t for t in tags if at <= t[0] < end]
    starts = [at]
    for before, w in zip(words, words[1:]):
        space = text[before[1]:w[0]].rfind(" ")
        starts.append(before[1] + space + 1 if space >= 0 else w[0])
    out = []
    for a, b, w in zip(starts, starts[1:] + [end], words):
        piece = text[a:b]
        out.append(f"<b class=\"w\" title=\"{html.escape(w[3])}\">{marked(piece.strip(), a + len(piece) - len(piece.lstrip()), notes, (), low)}<small>{w[2]}</small></b>"
                   + (" " if piece.endswith(" ") else ""))
    return "".join(out)


TAG_STYLE = """<style>.w{display:inline-block;font-weight:normal;text-indent:0;text-align:center;vertical-align:top;
line-height:1.25;margin:0 0 .35em;cursor:pointer}.w small{display:block;font:11px system-ui,sans-serif;color:#8a7f70;padding:0 .2em}
.w.on{background:#f4e3b2;color:#1f1d1a}</style>"""



# switching version lands on the verse being read: the first one showing below the row of versions
PLACE_SCRIPT = """<script>var bar=document.querySelector('.ver'),cur=bar.querySelector('b');if(cur)cur.parentNode.scrollLeft=cur.offsetLeft-16;
document.querySelectorAll('.ver a').forEach(function(a){var base=a.getAttribute('href');
function keep(){var v=null;if(scrollY>0){var all=document.querySelectorAll('.v');for(var i=0;i<all.length;i++)
if(all[i].getBoundingClientRect().bottom>Math.max(bar.getBoundingClientRect().bottom,0)+8){v=all[i];break}
if(v&&v===all[0]&&v.getBoundingClientRect().top>innerHeight/2)v=null}a.setAttribute('href',v?base+'#'+v.id:base)}
['pointerdown','focus','click','contextmenu'].forEach(function(e){a.addEventListener(e,keep)})})</script>"""

# on every Analysis page: a control reached by keyboard is brought fully into view, and turning a phone, which reflows the
# page, leaves the verse being read where it was
HOLD_SCRIPT = """<script>(function(){var bar=document.querySelector('.ver'),kept=null,wide=innerWidth;
bar.addEventListener('focusin',function(e){(e.target.closest('label')||e.target).scrollIntoView({block:'nearest',inline:'nearest'})});
function under(){return bar.getBoundingClientRect().bottom+8}
function reading(){if(innerWidth!==wide)return;kept=null;var u=under(),all=document.querySelectorAll('.v[id]');for(var i=0;i<all.length;i++){
var r=all[i].getBoundingClientRect();if(r.bottom>u){kept={id:all[i].id,top:r.top,part:r.top<u?(u-r.top)/r.height:0};break}}}
addEventListener('scroll',reading,{passive:true});addEventListener('resize',function(){if(innerWidth===wide)return;wide=innerWidth;
var v=kept&&scrollY>0&&document.getElementById(kept.id);if(v){var r=v.getBoundingClientRect();
scrollBy(0,r.top-(kept.part?under()-kept.part*r.height:kept.top))}reading()})})()</script>"""


def load_notes(path, words):
    """{(book, ref): [(offset, goes after the word, kind, note)]}; each row is checked against the text's words"""
    assert hashlib.sha256(path.read_bytes()).hexdigest().startswith(NOTES_PINNED), "not the pinned notes table"
    at = {}
    for w in words:
        at.setdefault((w["book"], w["verse"]), []).append((int(w["start"]), int(w["end"]), w["form"]))
    notes = {}
    for r in table_rows(path):
        key, n, k = (r["book"], r["verse"]), int(r["n"]), int(r["words"])
        v = at[key]
        if k:
            mine = v[n - 1:n - 1 + k]
            assert len(mine) == k and " ".join(m[2] for m in mine) == r["this text"], f"note at {key} word {n}: other words"
            pos, after = mine[-1][1], True
        else:
            pos, after = (v[n - 1][0], False) if n <= len(v) else (v[-1][1], True)
        note = r["note"]
        if k > 6:    # the mark sits after a long stretch: say which words the note means
            note += f" The words: \u201c{r['this text']}\u201d"
        notes.setdefault(key, []).append((pos, after, r["kind"], note))
    return notes


class _Swaps(HTMLParser):
    """the visible text of a built line, and [(from, to, modern, quiet)] for its swapped words"""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.text, self.open, self.swaps = "", [], []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "span":
            cls = a.get("class") or ""
            self.open.append((len(self.text), a["data-mod"], "swap-quiet" in cls) if "data-mod" in a else None)

    def handle_endtag(self, tag):
        if tag == "span":
            top = self.open.pop()
            if top:
                self.swaps.append((top[0], len(self.text), top[1], top[2]))

    def handle_data(self, data):
        self.text += data


_MODERN = {}    # (verse key, line) -> swaps: the versions share many lines


EMPTIED = set()    # lines that Modern would leave with no words


def book_id(book):
    return "words-of-mormon" if book == "Words of Mormon" else book.lower().replace(" ", "")


def mend(swaps, line, at, where, chosen, key):
    """apply the 1830 choices to one line's swaps; `at` is the line's offset in the verse, `where` the verse's words"""
    out = []
    for x, y, new, quiet in swaps:
        orig = line[x:y]
        first = orig.split(" ")[0].lower()
        n = next((n for start, end, n in where if start <= at + x < end), None)
        pick = chosen.get(n)
        if first == "exceeding" and " " not in orig:
            if pick is None:
                continue
            new = pick.capitalize() if orig[0].isupper() else pick
        elif orig.lower() == "an exceeding":    # decided by what "exceeding" modifies
            pick2 = chosen.get(next((n for start, end, n in where if start <= at + x + 3 < end), None))
            if pick2 is None:
                continue
            new = ("An " if orig[0] == "A" else "an ") + pick2 if pick2 == "exceedingly" else new
        elif pick == "have" and first == "hath":
            new = re.sub(r"(?i)^has\b", lambda m: "Have" if m[0][0] == "H" else "have", new)
        elif pick == "do" and first == "doth":
            new = "do" if orig.lower() == "doth" else orig.split(" ", 1)[1]
        elif pick and first == "art":
            new = pick
        elif pick == "had" and first == "hath":    # told in the past
            new = re.sub(r"(?i)^(has|have)\b", lambda m: "Had" if m[0][0] == "H" else "had", new)
        elif pick and first in ("come", "wist"):    # a command, or a verb after "shall", taken for the past
            new = pick
        elif pick == "dare":    # "durst" where the speaker means the present
            new = re.sub(r"\bdared\b", "dare", new)
        elif pick and first == "do":    # "do bear record" told in the past: one word for both
            rest = re.match(r" [a-z]+", line[y:]) if orig.lower() == "do" else None
            new, y = pick, y + (rest.end() if rest else 0)
        elif pick and first.endswith(("eth", "ith")) and first != "hath":    # a plural subject: the verb read one by one
            new = " ".join([pick.capitalize() if orig[0].isupper() else pick, *new.split()[1:]])
        new = new.replace("moultened", "melted").replace("harrass", "harass")
        new = new.replace("haves", "have").replace("shew", "show").replace("Shew", "Show")
        if first == "hence" and line[y:].lstrip().startswith("forth"):
            continue
        # a command drops its pronoun ("repent ye" -> "repent"), but not where a helping verb follows: there the pronoun
        # is the next clause's subject ("except ye repent ye can", "which ye say ye have sent")
        if (re.search(r" (ye|thou) ?$", orig, re.I) and not re.search(r"\b(you|ye|thou)\b", new, re.I)
                and re.match(r"\s*(can|shall|will|may|must|should|would|could|might|have|hast|hath)\b", line[y:])):
            new = new.rstrip() + " you" + (" " if orig.endswith(" ") else "")
        # nor where the pronoun is joined to another ("get thou and this people")
        if re.search(r" (ye|thou)$", orig, re.I) and not re.search(r"\byou\b", new) and re.match(r" and (this|thy|your|all)\b", line[y:]):
            new += " you"
        new = re.sub(r"\bunto\b", "to", new)
        if key == "mosiah 12:27" and first == "teachest":
            new = "do you teach"
        elif key == "mosiah 12:27" and first == "thou":
            new = ""
        # a swap never carries the space at its edge: a line may break right there ("repent you / can")
        while orig[-1:] == " " == new[-1:]:
            orig, new, y = orig[:-1], new[:-1], y - 1
        if new != orig:
            out.append((x, y, new, quiet))
    return out


def modern(book, ref, text):
    """the reader's swaps for a whole verse, as offsets in its text"""
    key = f"{book_id(book)} {ref}"
    seen = _MODERN.get(key)
    if seen is None:
        h = _Swaps()
        h.feed(modern_words.modern_html(text, key))
        h.close()
        assert h.text == text.replace("--", "\u2014"), f"{key}: the swap list changed the text: {h.text!r}"
        dashes = [m.start() - i for i, m in enumerate(re.finditer("--", text))]    # where each sits in h.text
        back = lambda p: p + sum(d < p for d in dashes)
        seen = [(back(x), back(y), new, quiet) for x, y, new, quiet in h.swaps]
        seen = _MODERN[key] = modern_words.phrase_swaps(seen, text, key)    # phrases chosen in their verse (F86)
    return seen


# what the line views hide; an apostrophe after a letter is spelling ("Nephi's")
PUNCT = re.compile(r"--|\u2014|[,;:.!?()]|(?<![A-Za-z])['\u2018\u2019]")


def capitals(book, ref, text):
    """where the capitals stand that are there only because the word opens a sentence: [(start, end)] in the verse"""
    low, seen, out = sentence_caps.decide([text], book_id(book), *map(int, ref.split(":"))), {}, []
    for m in sentence_caps.WORD.finditer(text):
        k = seen[m[0]] = seen.get(m[0], -1) + 1
        if (m[0], k) in low:
            out.append(m.span())
    return out


def marked(piece, start, notes, swaps=(), low=None):
    """the piece of a verse beginning at offset `start`, escaped, with its marks; a mark adds no text to the page.
    low: the verse's capitals(), where the page can hide punctuation"""
    end, events = start + len(piece), []    # (position, order, markup): at one place close, then mark, then open
    for pos, after, kind, note in sorted(notes, key=lambda x: (x[0], not x[1])):
        if not (start < pos <= end if after else start <= pos < end):
            continue
        p = pos - start
        if after:    # past the word's own punctuation
            while p < len(piece) and not piece[p].isspace() and not piece[p].isalnum() and piece[p] not in "—-(":
                p += 1
        n = html.escape(note)
        cls = {"letter slip": "nt slip", "1830 kept": "nt kept"}.get(kind, "nt")    # kept: the 1830 wording stands, so its own colour
        events.append((p, 1, f"<i class=\"{cls}\" role=\"button\" tabindex=\"0\" title=\"{n}\" aria-label=\"{n}\"></i>"))
    caps = [(x - start, y - start) for x, y in low or () if x < end and y > start]
    for x, y, new, quiet in swaps:    # offsets within this piece
        # a capital at the swap's first word goes on the swap; one further in keeps its own mark inside the swap, since
        # with Modern off the swap shows the 1830 words ("And again: It came to pass that", Mosiah 6:3, w432)
        inside = [c for c in caps if c[0] <= x < c[1]]
        caps = [c for c in caps if c not in inside]
        # a swap is lowered whole, so only if no later word in either wording is a name
        lower = inside and not any(w[0].isupper() for part in (piece[x:y], new)
                                   for w in sentence_caps.WORD.findall(part)[1:] if w not in ("I", "O"))
        events.append((x, 2, f"<u class=\"sw{' q' if quiet else ''}{' cap' if lower else ''}\" data-m=\"{html.escape(new)}\">"))
        events.append((y, 0, "</u>"))
    if low is not None:
        for m in PUNCT.finditer(piece):
            events.append((m.start(), 3, f"<i class=\"p{' d' if m[0] in ('--', chr(8212)) else ''}\">"))
            events.append((m.end(), -1, "</i>"))
        for x, y in caps:
            events += [(x, 3, "<i class=\"cap\">"), (y, -1, "</i>")]
    out, done = [], 0
    for p, _, markup in sorted(events, key=lambda e: (e[0], e[1])):
        out.append(esc(piece[done:p]) + markup)
        done = p
    out.append(esc(piece[done:]))
    return "".join(out)


# Modern words: swap each marked word's text, keeping any difference mark inside it and the reader's place (the first
# verse below the bar as it is measured now, as held() takes it; it was a fixed 108 px, F164)
SWAP = r"""var keep=[].slice.call(u.querySelectorAll('.nt'));
if(u.was===undefined){keep.forEach(function(n){n.remove()});u.was=u.innerHTML;u.setAttribute('data-o',u.textContent)}
u.innerHTML=ON?u.getAttribute('data-m').replace(/(--|\u2014)|([,;:.!?()])|[&<>]/g,function(c,d,p){return d?'<i class="p d">'+d+'</i>':p?'<i class="p">'+p+'</i>':
'&#'+c.charCodeAt(0)+';'}):u.was;keep.forEach(function(n){u.appendChild(n)})"""
MODERN_SCRIPT = """<script>(function(){var btn=document.querySelector('.mod'),on=false;if(!btn)return;
function set(v){var all=document.querySelectorAll('.v'),first=null,top=0,u=document.querySelector('.ver').getBoundingClientRect().bottom+8;
for(var i=0;i<all.length;i++)if(all[i].getBoundingClientRect().bottom>u){first=all[i];top=first.getBoundingClientRect().top;break}
on=v;document.querySelectorAll('.sw').forEach(function(u){__SWAP__});
document.querySelectorAll('.l').forEach(function(l){l.hidden=!/[A-Za-z]/.test(l.textContent)});document.body.classList.toggle('aid',v);btn.setAttribute('aria-pressed',v);
if(first&&scrollY>0)scrollBy(0,first.getBoundingClientRect().top-top)}
btn.addEventListener('click',function(){set(!on)})})()</script>""".replace("__SWAP__", SWAP.replace("ON?", "v?"))


INFO_SCRIPT = """<div id="info" role="region" aria-label="Note" aria-live="polite"><div class="ih"><button type="button" class="tip-close">Close</button></div><div id="info-body"></div></div><script>(function(){
// the reader's strip, alike (CodBM): Close in a row of its own above the note, Escape, the focus back on what opened it
var i=document.getElementById('info'),b=document.getElementById('info-body'),from=null;
function hide(back){if(i.style.display==='none'||!i.style.display)return;i.style.display='none';var o=document.querySelector('.on');if(o)o.classList.remove('on');
var f=from;from=null;if(back&&f&&f.focus)f.focus()}
i.querySelector('.tip-close').onclick=function(e){e.stopPropagation();hide(true)};
function show(e){var t=e.target.closest('.nt')||e.target.closest('.aid .sw')||e.target.closest('.w'),o=document.querySelector('.on');if(o)o.classList.remove('on');
if(!t||t===o){if(!e.target.closest('#info')){i.style.display='none';from=null}return}e.preventDefault();t.classList.add('on');from=t;
i.style.display='flex';b.scrollTop=0;if(t.classList.contains('nt')){b.textContent=t.title+' ';var a=document.createElement('a');
a.href='__ABOUT__';a.textContent='About these choices';b.appendChild(a)}else if(t.classList.contains('sw'))
b.textContent='1830: \\u201c'+t.getAttribute('data-o')+'\\u201d';else b.textContent=t.firstChild.textContent+' \u2014 '+t.title}
document.addEventListener('click',show);document.addEventListener('keydown',function(e){if(e.key==='Escape'){hide(true);return}
if((e.key==='Enter'||e.key===' ')&&e.target.classList&&e.target.classList.contains('nt'))show(e)})})()</script>"""


def nav(layers, here, book):
    """the version buttons; on a book page each one opens the same book"""
    up = "../" if here else ""
    out = []
    for key, name in [("compare", "Compare"), ("", "Verses")] + [(k, v["short"]) for k, v in layers.items() if k != "compare"]:
        to = up + (key + "/" if key else "") + book
        out.append(f"<b>{esc(name)}</b>" if key == here else f"<a href=\"{to or './'}\">{esc(name)}</a>")
    button = ("<button class=\"mod\" type=\"button\" aria-pressed=\"false\" title=\"Old words in today’s English. Tap a blue word for the original.\">Modern</button><span class=\"sep\"></span>"
              if book and not layers.get(here, {}).get("tags") else "")
    return "<div class=\"ver\"><div class=\"bar\">" + button + "<div class=\"list\">" + " ".join(out) + "</div></div></div>"


def page(title, body, layers, here, book="", bar="", head="", chapters=None):
    """head: what stands above the label; chapters: {book: [verses in each]}, for the books panel of a book's page"""
    top, up = "../../" if here else "../", "../" if here else ""
    layer = layers.get(here, {})
    note = esc(layer["says"] if here else LABEL) + " " + MARKS + (f"<br>{credit(layer)}" if "credit" in layer else "")
    name = book[:-5]    # "1-nephi.html" -> the reader's "1nephi"
    bid = name if name == "words-of-mormon" else name.replace("-", "")
    where = (f"<a class=\"ic\" id=\"books\" href=\"./\" role=\"button\" aria-expanded=\"false\" title=\"Books and chapters\">{MENU}"
             f"<span class=\"t\">{next(b for b in BOOKS if slug(b) == name)}</span></a>" if book else "<a href=\"./\">Analysis</a>")
    compared = here == compare.KEY
    return ("<!DOCTYPE html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">"
            "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">"
            f"<title>{esc(title)}</title>"
            "<link rel=\"stylesheet\" href=\"https://fonts.googleapis.com/css2?family=Literata:ital,opsz,wght@0,7..72,400;"
            "0,7..72,600;1,7..72,400&amp;display=swap\">"
            f"<style>{CSS}</style>{THEME_SCRIPT}</head><body>\n"
            f"<header><div class=\"bar\"><div class=\"left\"><a class=\"ic\" id=\"home\" href=\"{top}\" aria-label=\"Home\" title=\"Home\">{HOUSE}</a>"
            f"{where}</div><div class=\"right\"><a class=\"go\" href=\"{top}\" data-book=\"{bid}\">Reader</a>"
            f"<a class=\"ic\" id=\"search\" href=\"{up}search/\" aria-label=\"Search\" title=\"Search words and grammar (concordance)\">{SEARCH}</a>"
            f"<button class=\"ic\" id=\"gear\" type=\"button\" aria-label=\"Settings\" aria-expanded=\"false\" title=\"Reading settings\">{GEAR}</button>"
            f"<a class=\"ic\" href=\"{up}about.html\" aria-label=\"About\" title=\"About these pages\">{HELP}</a></div></div></header>\n"
            f"{bar or nav(layers, here, book)}\n{head}"
            f"<div class=\"label\">{note}</div>\n"
            f"{body}\n" + (f"<div id=\"toc\" role=\"dialog\" aria-modal=\"true\" tabindex=\"-1\" aria-label=\"Books\">{books_grid(chapters)}</div>" if chapters else "")
            + sheet(compared or (here and not layer.get("paragraphs")) or not book, not compared or not book)
            + f"{CONTROLS}{BACK_SCRIPT}</body></html>\n")


def intro(here, layers):
    return f"<h1>Book of Mormon, 1830{esc(', ' + layers[here]['full'] if here else '')}</h1>"


def chapter_counts(books):
    """{book: [how many verses each chapter has]}"""
    return {b: list(Counter(ref.split(":")[0] for ref in verses).values()) for b, verses in books.items()}


def first_page(title, layers, here, chapters):
    """a version's first page: the reader's grid of books"""
    search = "../search/" if here else "search/"
    entry = f'<p><a href="{search}">Concordance · Search words and grammar</a></p>'
    return page(title, entry + f"<p class=\"start\">Start reading</p>{books_grid(chapters)}", layers, here, head=intro(here, layers))


def write(books, headings, layers, notes, here, cuts, tags=None, paragraphs=None):
    out = OUT / here
    out.mkdir(parents=True, exist_ok=True)
    name = f", {layers[here]['full']}" if here else ""
    chapters = chapter_counts(books)
    for b, verses in books.items():
        body, seen = [f"<h1>{b}</h1>"], None
        run = []    # the paragraph being filled, on the Paragraphs pages

        def close():
            if run:
                body.append("<p>" + " ".join(run) + "</p>")
                run.clear()

        for ref, text in verses.items():
            c, v = ref.split(":")
            # today's chapter may begin inside a paragraph of 1830: then its number goes in the running paragraph
            inside = (c != seen and run and (b, ref) not in headings and 0 not in paragraphs.get((b, ref), [])
                      if paragraphs is not None else False)
            if (c != seen and not inside) or (b, ref) in headings:
                close()
            if c != seen:
                if inside:
                    run.append(f"<b class=\"ch\" id=\"c{c}\">Chapter {c}</b>")
                else:
                    body.append(f"<h2 id=\"c{c}\">{b} {c}</h2>")
                seen = c
            if (b, ref) in headings:
                body.append(f"<p class=\"h\">{esc(headings[b, ref])}</p>")
            mine = notes.get((b, ref), [])
            if paragraphs is not None:
                starts = paragraphs.get((b, ref), [])
                edges = sorted({0, len(text), *starts})
                pieces = [text[x:y].rstrip() for x, y in zip(edges, edges[1:])]
                for x, piece, sw in zip(edges, pieces, modern_at(pieces, b, ref, text)):
                    if x in starts:
                        close()
                    head = f"id=\"v{c}-{v}\"><span class=\"n\">{c}:{v}</span>" if x == 0 else f"data-more=\"{c}-{v}\">"
                    run.append(f"<span class=\"v\" {head}{marked(piece, x, mine, sw)}</span>")
                continue
            inner = marked(text, 0, mine, modern_at([text], b, ref, text)[0])
            if here:
                spans, at, low = [], 0, capitals(b, ref, text)
                pieces = lines_of(text, cuts.get((b, ref), []))
                swaps = [None] * len(pieces) if tags else modern_at(pieces, b, ref, text)
                for l, sw in zip(pieces, swaps):
                    at = text.index(l, at)
                    spans.append(f"<span class=\"l\">{tagged(text, l, at, tags[b, ref], mine, low) if tags else marked(l, at, mine, sw, low)}</span>")
                    at += len(l)
                inner = "".join(spans if tags else grouped(spans, joined(pieces, swaps), "g"))
            body.append(f"<p class=\"v\" id=\"v{c}-{v}\"><span class=\"n\">{c}:{v}</span>{inner}</p>")
        close()
        if (b, "end") in headings:
            body.append(f"<p class=\"h\">{esc(headings[b, 'end'])}</p>")
        if tags:
            body = [TAG_STYLE] + body
        body.append(INFO_SCRIPT.replace("__ABOUT__", ("../" if here else "") + "about.html"))
        body.append(MODERN_SCRIPT)
        body.append(PLACE_SCRIPT)
        body.append(HOLD_SCRIPT)
        (out / f"{slug(b)}.html").write_text(page(f"{b} (1830{name})", "\n".join(body), layers, here, f"{slug(b)}.html",
                                                  chapters=chapters),
                                             encoding="utf-8", newline="\n")
    (out / "index.html").write_text(first_page(f"Book of Mormon, 1830{name}", layers, here, chapters),
                                    encoding="utf-8", newline="\n")
    total = marks = 0
    for b, verses in books.items():
        got = {}
        written = (out / f"{slug(b)}.html").read_text(encoding="utf-8")
        if paragraphs is None:
            found = re.findall(r"<p class=\"v\" id=\"v(\d+)-(\d+)\"><span class=\"n\">[\d:]+</span>(.*?)</p>", written)
        else:
            found = [(c or c2, v or v2, inner) for c, v, c2, v2, inner in re.findall(
                r"<span class=\"v\" (?:id=\"v(\d+)-(\d+)\"><span class=\"n\">[\d:]+</span>|data-more=\"(\d+)-(\d+)\">)(.*?)</span>",
                written)]
            opened = {(c or c2, v or v2, bool(c2)) for c, v, c2, v2 in re.findall(
                r"<p><span class=\"v\" (?:id=\"v(\d+)-(\d+)\"|data-more=\"(\d+)-(\d+)\")", written)}
            want = {(*ref.split(":"), x > 0) for (book, ref), starts in paragraphs.items() if book == b for x in starts}
            want |= {(*ref.split(":"), False) for book, ref in headings if book == b and ref != "end"}
            assert opened == want, f"{b}: paragraphs open elsewhere than in 1830: {sorted(opened ^ want)[:5]}"
        for c, v, inner in found:
            marks += len(re.findall(r"<i class=\"nt", inner))
            inner = re.sub(r"<small>.*?</small>", "", inner).replace("</span><span class=\"l\">", " ")
            inner = re.sub(r"<[^>]*>", "", inner)
            ref = f"{c}:{v}"
            got[ref] = got[ref] + " " + html.unescape(inner) if ref in got else html.unescape(inner)
        assert got.keys() == verses.keys(), b
        for ref, text in verses.items():
            if here:    # a line may end at "--", where the text has no space
                assert "".join(got[ref].split()) == "".join(text.split()), f"{b} {ref}"
            else:
                assert got[ref] == text, f"{b} {ref}"
        total += len(got)
    assert total == 6604, total
    assert marks == sum(map(len, notes.values())), f"{here or 'verses'}: {marks} marks on the pages"
    n = sum(len(x) for x in cuts.values()) + total
    print(f"{here or 'verses'}: {total} verses read back equal to the text" + (f", {n} lines" if here else ""))


def main():
    args = sys.argv[1:]
    layers = json.loads(REGISTRY.read_text(encoding="utf-8")) if REGISTRY.exists() else {}
    if "--add" in args:
        i = args.index("--add")
        key, table, name, says = args[i + 1:i + 5]
        args = args[:i]
        layers[key] = {"table": table, "short": name, "full": name, "says": says}
        REGISTRY.write_text(json.dumps(layers, indent=1) + "\n", encoding="utf-8", newline="\n")
    assert not args, "arguments are only taken with --add"
    layers = {k: v for k, v in layers.items() if not v.get("reader")}    # lines only the reader shows are no Analysis view
    src, tables = DATA / "text", DATA / "layers"
    books, headings = load(src)
    words = table_rows(src / "words.tsv")
    notes = load_notes(DATA / "notes" / "notes-1830.tsv", words)
    for w in words:
        WORDS.setdefault((w["book"], w["verse"]), []).append((int(w["start"]), int(w["end"]), int(w["word"])))
    forms = {int(w["word"]): w for w in words}
    for r in table_rows(Path(__file__).resolve().parent / "modern-1830.tsv"):
        w = forms[int(r["word"])]
        assert (f"{w['book']} {w['verse']}", w["form"].lower()) == (r["verse"], r["form"]), f"modern-1830.tsv: {r['word']}"
        CHOSEN[int(r["word"])] = r["modern"]
    for r in table_rows(Path(__file__).resolve().parent / "which-who-1830.tsv"):
        w = forms[int(r["word"])]
        assert (f"{w['book']} {w['verse']}", w["form"].lower()) == (r["verse"], "which"), f"which-who-1830.tsv: {r['word']}"
        WHO[int(r["word"])] = r["modern"]
    modern_words.check_counts({f"{book_id(b)} {ref}": t for b, vs in books.items() for ref, t in vs.items()})
    parsed = load_parse(DATA / "parse", words)
    write(books, headings, layers, notes, "", {})
    about(layers)
    compare.write(sys.modules[__name__], books, headings, layers, notes, words)
    for key, v in layers.items():
        if v.get("paragraphs"):
            write(books, headings, layers, notes, key, {}, paragraphs=load_paragraphs(src / v["table"], books))
            continue
        tags = parsed if v.get("tags") else None
        write(books, headings, layers, notes, key, breaks_of(tables / v["table"], words), tags)
    print(f"forward: {forward()} old /1830/ addresses lead to /analysis/")


if __name__ == "__main__":
    main()
    if OVERLAID:
        print(f"which/who: {len(OVERLAID)} word(s) inside another swap, left as it reads: {sorted(OVERLAID)}")
    assert not EMPTIED, f"Modern leaves a line empty: {sorted(EMPTIED)[:10]}"
    print(f"phrase rows that took in a space or comma after them: {len(modern_words.TOOK_IN)}")
    used = {w.lower() for seen in _MODERN.values() for s_ in seen for w in re.findall(r"[A-Za-z]+", s_[2])}
    (Path(sys.argv[0]).resolve().parent / "modern-words.txt").write_text("\n".join(sorted(used)) + "\n", encoding="utf-8")
