# The two scroll-time fixes, applied to editions/reader.html or to a built index.html: python speed_patch.py <file> A|B|AB
import pathlib, sys
p = pathlib.Path(sys.argv[1]); which = sys.argv[2]; t = p.read_text(encoding="utf-8")

A = [(
"""    function check() {
      queued = false;
      var at = document.elementFromPoint(innerWidth / 2, innerHeight / 2), book = at && at.closest && at.closest('.book-content');""",
"""    function check() {
      queued = false;
      // with no book shown from an earlier copy there is nothing to label: the page is not asked what lies under its middle,
      // which on every scroll frame cost the browser a hit test of the whole book (Alma: about 800 ms in one jump, F42)
      var earlier = searched;
      for (var k in loadedBooks) if (loadedBooks[k] === 'earlier') { earlier = true; break; }
      if (!earlier) { flag.style.display = 'none'; return; }
      var at = document.elementFromPoint(innerWidth / 2, innerHeight / 2), book = at && at.closest && at.closest('.book-content');""")]

B = [(
"""var kept=null,wide=innerWidth;function reading(){if(innerWidth!==wide)return;kept=null;var all=document.querySelectorAll('#book-content-container .verse');
for(var i=0;i<all.length;i++){var r=all[i].getBoundingClientRect();if(r.height&&r.bottom>108){kept={v:all[i],top:r.top,part:r.top<108?(108-r.top)/r.height:0};break}}}
addEventListener('scroll',reading,{passive:true});""",
"""// once a frame at most, and by halving within each shown book: measuring every verse from the top on every scroll event
// cost a long book thousands of measurements a second (F42)
var kept=null,wide=innerWidth,due=false;function reading(){due=false;if(innerWidth!==wide)return;kept=null;
var books=document.querySelectorAll('#book-content-container > .book-content');
for(var b=0;b<books.length;b++){if(books[b].style.display==='none')continue;var all=books[b].getElementsByClassName('verse'),n=all.length;
if(!n||all[n-1].getBoundingClientRect().bottom<=108)continue;var lo=0,hi=n-1;
while(lo<hi){var mid=(lo+hi)>>1;if(all[mid].getBoundingClientRect().bottom>108)hi=mid;else lo=mid+1}
for(var i=lo;i<n;i++){var r=all[i].getBoundingClientRect();if(r.height&&r.bottom>108){kept={v:all[i],top:r.top,part:r.top<108?(108-r.top)/r.height:0};return}}}}
addEventListener('scroll',function(){if(!due){due=true;requestAnimationFrame(reading)}},{passive:true});""")]

C = [("""          var y = rect.top + window.scrollY - 72;
          window.scrollTo({ top: Math.max(0, y), behavior: 'smooth' });""",
"""          var y = Math.max(0, rect.top + window.scrollY - 72);
          // a jump of more than a screen is made at once: a smooth scroll through Alma to chapter 32 took 1.7 s (F42)
          window.scrollTo({ top: y, behavior: Math.abs(y - window.scrollY) > innerHeight ? 'auto' : 'smooth' });""")]
for a, b in (A if "A" in which else []) + (B if "B" in which else []) + (C * 2 if "C" in which else []):
    assert t.count(a) >= 1, a[:80]
    t = t.replace(a, b, 1)
p.write_text(t, encoding="utf-8", newline="\n")
print("patched", which, p)
