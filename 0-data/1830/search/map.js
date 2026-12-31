'use strict';
// "On one map": up to three searches side by side over the whole text (F210). ClAM, 2026-12-30.
// 1. The map. One row for each search and one tile for each chapter, darker for more places: where the rows are dark
//    together, the searches meet. After Hearst (1995, "TileBars: Visualization of Term Distribution Information in
//    Full Text Information Access", CHI '95, section "TileBars"; read by ClWiki): "the darkness of a square indicates
//    the frequency of terms in the segment", "white indicates 0, black indicates 8 or more instances", one row for
//    each set of words, shades of one gray. She counts; shading for the length of the part is our own step, and so
//    is taking chapters as the parts (hers are found by a program).
// 2. Running totals. A line for each search that rises by one at every place, from the first verse to the last: a
//    cumulative graph, as the function "progression" of the R package textometry (0.1.6) draws one. No claim rests on it.
// 3. The densest stretches. A window of so many printed words is moved over the text, and the stretches that hold
//    most places are listed, none overlapping another. Our own step (the idea is from WordCruncher's program page);
//    the chapter counts stay beside it, and the even share is given for comparison only, not as a test.
// Counting is apart from drawing: makeMap.counts, makeMap.dense, makeMap.tone.
// The page gives find(query) -> hits (or a promise of them) for the present scope, and lines(hits,label).
const makeMap=(()=>{
  const most=3;                       // three searches: the three colours of these views are told apart by all readers
  const windows=[100,300,1000],shown=5,least=3;
  const chapterOf=v=>v.ref.split(':')[0];
  const kept=new WeakMap();
  function layout(verses){
    let L=kept.get(verses);if(L)return L;
    const books=[],chapters=[],start=new Map(),chapter=new Map();let words=0;
    for(const v of verses){
      let b=books.at(-1);if(!b||b.name!==v.book){b={name:v.book,start:words,words:0,first:chapters.length,n:0};books.push(b)}
      let c=chapters.at(-1);const ch=chapterOf(v);
      if(!c||c.book!==v.book||c.ch!==ch){c={book:v.book,ch,start:words,words:0,i:chapters.length};chapters.push(c);b.n++}
      start.set(v,words);chapter.set(v,c.i);words+=v.words.length;b.words+=v.words.length;c.words+=v.words.length;
    }
    kept.set(verses,L={books,chapters,start,chapter,words});return L;
  }
  // How dark a tile is, from 0 to 1. By count: none is white, 8 or more is darkest (Hearst). For the length of the
  // chapter: 8 or more places in every 1,000 words is darkest; that scale is our choice.
  const tone=(n,words,byLength)=>!n?0:Math.min(1,(byLength?1000*n/words:n)/8);
  function counts(verses,sets){
    const L=layout(verses);
    const rows=sets.map(s=>{
      const by=L.chapters.map(()=>[]),pos=[];
      for(const h of s.hits){by[L.chapter.get(h.v)].push(h);pos.push([L.start.get(h.v)+h.t.w,h])}
      pos.sort((a,b)=>a[0]-b[0]);
      return {query:s.query,total:s.hits.length,by,pos:pos.map(p=>p[0]),at:pos.map(p=>p[1])};
    });
    // Chapters where every search has a place: by the smallest of their counts, then by the sum.
    const together=rows.length<2?[]:L.chapters.filter(c=>rows.every(r=>r.by[c.i].length))
      .map(c=>({c,n:rows.map(r=>r.by[c.i].length)})).sort((a,b)=>Math.min(...b.n)-Math.min(...a.n)||b.n.reduce((x,y)=>x+y)-a.n.reduce((x,y)=>x+y)||a.c.i-b.c.i);
    return {L,rows,together};
  }
  // The stretches of `width` printed words that hold most places: each begins at a place; none overlaps one already taken.
  // An expected count for the reader: never "0.0" for an amount that is not nothing.
  function amount(x,fmt){return x<=0?'0':x<0.05?'fewer than 0.1':x<9.95?x.toFixed(1):fmt(Math.round(x))}
  function dense(pos,width,keep=shown,min=least){
    const cand=[];let j=0;
    for(let i=0;i<pos.length;i++){if(j<i)j=i;while(j<pos.length&&pos[j]<pos[i]+width)j++;if(j-i>=min)cand.push([i,j])}
    cand.sort((a,b)=>(b[1]-b[0])-(a[1]-a[0])||a[0]-b[0]);
    const out=[];
    for(const [i,j] of cand){
      if(out.length>=keep)break;
      if(out.every(o=>pos[i]>=pos[o.i]+width||pos[o.i]>=pos[i]+width))out.push({i,j,n:j-i});
    }
    return out;
  }
  const upTo=(pos,x)=>{let lo=0,hi=pos.length;while(lo<hi){const m=(lo+hi)>>1;if(pos[m]<=x)lo=m+1;else hi=m}return lo};
  const step=max=>{const raw=max/4,p=10**Math.floor(Math.log10(raw||1));return [1,2,5,10].map(m=>m*p).find(x=>x>=raw)||1};
  const short=name=>name.replace('Words of Mormon','W of M').replace('Nephi','Ne').replace('Helaman','Hel').replace('Mosiah','Mos')
    .replace('Mormon','Morm').replace('Moroni','Moro').replace('Jacob','Jac');

  function make({root,esc,fmt,lines,find}){
    let state=null;
    const places=n=>fmt(n)+(n===1?' place':' places');
    const sw=i=>'<span class="mp-sw s'+i+'" aria-hidden="true"></span>';
    function chart(s){
      const {L,rows}=s.c,W=1000,H=200,max=Math.max(1,...rows.map(r=>r.total)),st=step(max),top=Math.ceil(max/st)*st,n=400;
      let out='<div class="mp-chart"><svg viewBox="0 0 '+W+' '+H+'" preserveAspectRatio="none" role="img" aria-label="Running totals from the first verse to the last">';
      L.books.forEach((b,i)=>{out+='<rect class="seg'+(i%2?' odd':'')+'" x="'+(b.start/L.words*W).toFixed(2)+'" y="0" width="'+(b.words/L.words*W).toFixed(2)+'" height="'+H+'"/>'});
      for(let y=st;y<=top;y+=st)out+='<line class="mp-grid" x1="0" x2="'+W+'" y1="'+(H-y/top*H).toFixed(1)+'" y2="'+(H-y/top*H).toFixed(1)+'"/>';
      rows.forEach((r,i)=>{
        let d='M0 '+H;
        for(let k=1;k<=n;k++){const x=k/n*L.words;d+=' L'+(k/n*W).toFixed(1)+' '+(H-upTo(r.pos,x-1)/top*H).toFixed(1)}
        out+='<path class="mp-line s'+i+'" d="'+d+'"/>';
      });
      out+='</svg>';
      for(let y=st;y<=top;y+=st)out+='<span class="mp-tick" style="bottom:'+(y/top*100).toFixed(1)+'%">'+fmt(y)+'</span>';
      out+='<span class="mp-cross" hidden></span></div><div class="strip-names mp-names" aria-hidden="true">';
      L.books.forEach(b=>{const w=b.words/L.words*100;out+='<span style="width:'+w.toFixed(3)+'%">'+(w>4.2?esc(short(b.name)):'')+'</span>'});
      return out+'</div><p class="mp-say" aria-live="polite">&nbsp;</p>';
    }
    function tiles(s){
      const {L,rows}=s.c;
      return '<div class="mp-books">'+L.books.map(b=>'<div class="mp-book"><span class="mp-name">'+esc(b.name)+'</span><div class="mp-rows">'+
        rows.map((r,i)=>'<div class="mp-row">'+(rows.length>1?sw(i):'')+L.chapters.slice(b.first,b.first+b.n).map(c=>{
          const k=r.by[c.i].length,a=tone(k,c.words,s.byLength);
          return '<button class="mp-t'+(k?'':' none')+'" data-s="'+i+'" data-c="'+c.i+'"'+(k?' style="background:color-mix(in srgb,var(--ink) '+Math.round(a*100)+'%,transparent)"':' tabindex="-1"')+
            ' title="'+esc(c.book+' '+c.ch+' · '+r.query+': '+(k?places(k):'none'))+'" aria-label="'+esc(c.book+' '+c.ch+', '+r.query+', '+(k?places(k):'none'))+'"></button>';
        }).join('')+'</div>').join('')+'</div></div>').join('')+'</div>';
    }
    function draw(s){
      state=s;s.c=counts(s.verses,s.sets);
      const {L,rows,together}=s.c,where=s.scope?' in '+esc(s.scope):'';
      const chips='<div class="mp-sets">'+rows.map((r,i)=>'<span class="mp-set">'+sw(i)+'<code>'+esc(r.query)+'</code> <span class="n">'+fmt(r.total)+'</span>'+
        (i?'<button class="mp-x" data-s="'+i+'" title="Take this search off the map" aria-label="Remove '+esc(r.query)+'">×</button>':'')+'</span>').join('')+
        (rows.length<most?'<form class="mp-add"><input name="q" autocomplete="off" spellcheck="false" placeholder="Add a search, for example hope" aria-label="A search to add"><button>Add</button></form>'
          :'<span class="note">Three searches at most. Take one off to add another.</span>')+'</div>'+
        (s.error?'<p class="mp-err" role="alert">'+esc(s.error)+'</p>':'');
      let lead,second='';
      if(rows.length<2){lead='<strong>'+esc(rows[0].query)+'</strong>'+where+', chapter by chapter';second='Add a second search to see where the two meet.'}
      else if(together.length){
        const t=together[0];
        lead='They meet in <strong>'+fmt(together.length)+'</strong> of '+fmt(L.chapters.length)+' chapters'+where+', most of all in <strong>'+esc(t.c.book+' '+t.c.ch)+'</strong>';
        second=rows.map((r,i)=>esc(r.query)+' '+fmt(t.n[i])).join(', ')+' in '+esc(t.c.book+' '+t.c.ch)+'. A chapter counts when each search has at least one place in it.';
      }else lead='No chapter'+where+' holds all of these';
      const mode='<span class="mp-mode" role="group" aria-label="What the shade shows"><button data-mode="count" aria-pressed="'+!s.byLength+'">By count</button><button data-mode="length" aria-pressed="'+!!s.byLength+'">For the chapter’s length</button></span>';
      const scale='<span class="mp-scale" aria-hidden="true">none'+[0,.25,.5,.75,1].map(a=>'<i'+(a?' style="background:color-mix(in srgb,var(--ink) '+a*100+'%,transparent)"':' class="none"')+'></i>').join('')+(s.byLength?'8 or more in every 1,000 words':'8 or more')+'</span>';
      const map='<section class="card wide"><h3>The map</h3><p class="note">One tile for each chapter'+(rows.length>1?', one row for each search':'')+'; a stronger shade means more places. Select a tile to read its lines.</p>'+
        '<div class="mp-tools">'+mode+scale+'</div>'+tiles(s)+'<p class="mp-say mp-tile-say" aria-live="polite">&nbsp;</p></section>';
      const meet=together.length?'<section class="card"><h3>Where they meet</h3><p class="note">Chapters that hold every search, ordered by the smallest of their counts in the chapter.</p><div class="rows">'+
        together.slice(0,8).map(t=>'<button class="row mp-meet" data-c="'+t.c.i+'"><span class="name">'+esc(t.c.book+' '+t.c.ch)+'</span><span class="num">'+t.n.map((x,i)=>sw(i)+fmt(x)).join(' ')+'</span></button>').join('')+
        '</div>'+(together.length>8?'<p class="note">'+fmt(together.length-8)+' more chapters hold them all.</p>':'')+'</section>':'';
      const total='<section class="card wide"><h3>Running totals</h3><p class="note">The line shows the running total across the text. Steep means many places close together; flat means none. '+
        'Point at the chart to read the totals up to that chapter.</p>'+chart(s)+'</section>';
      const span=Math.min(s.width,L.words),even=r=>r.total*span/L.words;   // a text shorter than the window: the length that is there
      const thick='<section class="card wide"><h3>The densest stretches</h3><p class="note">Stretches within at most <select class="mp-win" aria-label="Width of the window in printed words">'+
        windows.map(w=>'<option'+(w===s.width?' selected':'')+'>'+w+'</option>').join('')+'</select> printed words'+(s.scope?'':', across chapters but not across books')+
        '. Listed: the stretches that hold most places, none overlapping another, with at least '+least+'.</p><div class="mp-dense">'+
        rows.map((r,i)=>{
          const d=s.dense[i];
          return '<div><h4>'+(rows.length>1?sw(i):'')+'<code>'+esc(r.query)+'</code></h4>'+(d.length?'<div class="rows">'+d.map((o,k)=>{
            const a=r.at[o.i].v,b=r.at[o.j-1].v;
            return '<button class="row mp-d" data-s="'+i+'" data-k="'+k+'"><span class="name">'+esc(a.book+' '+a.ref)+(a===b?'':' to '+esc((b.book===a.book?'':b.book+' ')+b.ref))+'</span><span class="num">'+places(o.n)+'</span></button>';
          }).join('')+'</div><p class="note">Spread evenly, '+fmt(span)+' words would hold '+amount(even(r),fmt)+'. That is for comparison; it is not a test.</p>'
            :'<p class="note">No stretch of '+fmt(s.width)+' words holds '+least+' places.</p>')+'</div>';
        }).join('')+'</div></section>';
      const table='<details class="mp-table"><summary>The numbers as a table</summary><table><thead><tr><th>Book</th><th>Printed words</th>'+rows.map(r=>'<th><code>'+esc(r.query)+'</code></th>').join('')+'</tr></thead><tbody>'+
        L.books.map(b=>'<tr><th>'+esc(b.name)+'</th><td>'+fmt(b.words)+'</td>'+rows.map(r=>'<td>'+fmt(L.chapters.slice(b.first,b.first+b.n).reduce((n,c)=>n+r.by[c.i].length,0))+'</td>').join('')+'</tr>').join('')+
        '</tbody></table></details>';
      root.innerHTML='<div class="mapview">'+chips+'<p class="lead">'+lead+'.</p>'+(second?'<p class="second">'+second+'</p>':'')+
        '<div class="glance">'+map+meet+total+thick+'</div>'+table+
        '<details class="mp-how"><summary>How this is made</summary><p class="note">The map follows Hearst (1995, section “TileBars”): a row for each search, a tile for each part of the text, a stronger shade for more, an empty tile for none and the strongest for 8 or more. '+
        'Taking chapters as the parts, and shading for a chapter’s length, are our own steps. The running totals are a cumulative graph, as the R package textometry draws one. The densest stretches are our own step. '+
        'A place is counted at the first word of what was found. These are counts of what the searches found; a count does not show a cause.</p></details></div>';
    }
    const fresh=s=>{s.dense=s.sets.map(x=>null);return s};
    function redo(s){
      const c=counts(s.verses,s.sets),L=c.L;
      // A window does not run from one book into the next: each book's places are searched apart.
      s.dense=c.rows.map(r=>{
        const all=[];
        for(const b of L.books){
          const lo=upTo(r.pos,b.start-1),hi=upTo(r.pos,b.start+b.words-1);
          for(const o of dense(r.pos.slice(lo,hi),s.width,shown,least))all.push({i:o.i+lo,j:o.j+lo,n:o.n});
        }
        return all.sort((a,b)=>b.n-a.n||a.i-b.i).slice(0,shown);
      });
      draw(s);
    }
    root.addEventListener?.('click',e=>{
      const s=state;if(!s)return;const t=e.target.closest?.bind(e.target);if(!t)return;
      let b;
      if((b=t('.mp-t'))){const r=s.c.rows[+b.dataset.s],c=s.c.L.chapters[+b.dataset.c],h=r.by[c.i];if(h.length)lines?.(h,r.query+' in '+c.book+' '+c.ch);return}
      if((b=t('.mp-meet'))){const c=s.c.L.chapters[+b.dataset.c];lines?.(s.c.rows.flatMap(r=>r.by[c.i]),'all of these in '+c.book+' '+c.ch);return}
      if((b=t('.mp-d'))){const r=s.c.rows[+b.dataset.s],o=s.dense[+b.dataset.s][+b.dataset.k];lines?.(r.at.slice(o.i,o.j),r.query+', '+o.n+' places within '+s.width+' words');return}
      if((b=t('.mp-x'))){s.sets.splice(+b.dataset.s,1);s.error='';redo(s);return}
      if((b=t('[data-mode]'))){s.byLength=b.dataset.mode==='length';draw(s);return}
    });
    root.addEventListener?.('change',e=>{
      const s=state,b=e.target.closest?.('.mp-win');if(!s||!b)return;
      s.width=+b.value;redo(s);
    });
    root.addEventListener?.('submit',e=>{
      const f=e.target.closest?.('.mp-add');if(!f)return;e.preventDefault?.();
      api.add(String(f.q?.value??f.querySelector?.('input')?.value??'').trim());
    });
    const sayAt=(e,box)=>{const r=box.getBoundingClientRect();return Math.min(1,Math.max(0,(e.clientX-r.left)/r.width))};
    root.addEventListener?.('pointermove',e=>{
      const s=state;if(!s)return;
      const tile=e.target.closest?.('.mp-t'),box=e.target.closest?.('.mp-chart');
      const ts=root.querySelector?.('.mp-tile-say'),cs=root.querySelector?.('.mp-chart+.mp-names+.mp-say'),cross=root.querySelector?.('.mp-cross');
      if(ts)ts.textContent=tile?tile.title+(tile.classList.contains('none')?'':' · select to read'):'\u00a0';
      if(!cs)return;
      if(!box){cs.textContent='\u00a0';if(cross)cross.hidden=true;return}
      const f=sayAt(e,box),L=s.c.L,x=f*L.words;let c=L.chapters[0];for(const k of L.chapters){if(k.start<=x)c=k;else break}
      cs.textContent='Up to the end of '+c.book+' '+c.ch+': '+s.c.rows.map(r=>r.query+' '+fmt(upTo(r.pos,c.start+c.words-1))+' of '+fmt(r.total)).join(' · ');
      if(cross){cross.hidden=false;cross.style.left=(f*100).toFixed(2)+'%'}
    });
    const api={
      show(input){
        const sets=[{query:input.query,hits:input.hits}];
        redo(fresh({verses:input.verses,scope:input.scope||'',sets,width:300,byLength:false,error:''}));
        return (input.others||[]).reduce((p,q)=>p.then(()=>api.add(q)),Promise.resolve());
      },
      // Adds a search to the map. A search that cannot be read, finds nothing, or is there already is said so and not added.
      async add(query){
        const s=state;if(!s||!query)return;
        const fail=m=>{if(state===s){s.error=m;draw(s)}};
        if(s.sets.length>=most)return fail('Three searches at most. Take one off to add another.');
        if(s.sets.some(x=>x.query===query))return fail('“'+query+'” is on the map already.');
        let hits;
        try{const r=await find(query);hits=Array.isArray(r)?r:r?.hits}catch(err){return fail('This search could not be read: '+(err?.message||err))}
        if(state!==s)return;                                   // another search was shown meanwhile
        if(!hits?.length)return fail('“'+query+'” finds nothing here, so it was not added.');
        s.sets.push({query,hits});s.error='';redo(s);
      },
      reset(){state=null;root.innerHTML=''},
      figures:()=>state&&{queries:state.sets.map(x=>x.query),totals:state.c.rows.map(r=>r.total),together:state.c.together.map(t=>[t.c.book+' '+t.c.ch,...t.n]),
        dense:state.dense.map(d=>d.map(o=>o.n)),width:state.width,byLength:state.byLength,error:state.error}
    };
    return api;
  }
  return Object.assign(make,{counts,dense,tone,layout,upTo,most,windows,amount});
})();
if(typeof module!=='undefined')module.exports=makeMap;
