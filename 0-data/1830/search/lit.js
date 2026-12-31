'use strict';
// "Places in the chapter": a chapter's text with the places of the search marked in it (F210). ClAM, 2026-12-31.
// A list of found lines cuts each place out of its passage. This view puts the places back: it shows one chapter,
// verse by verse, with every found wording marked, and a strip of the book's chapters that says how many places
// each chapter has, so a reader can go from a line to its passage and from one passage to the next.
// Everything on the page is a plain count of the search's places:
//  - A place is a printed place: a wording that the search found twice (the parse reads "cannot" as two words) is
//    one place, as in "On either side".
//  - A chapter's number is the number of places whose verse is in the chapter; the numbers of a book's chapters add
//    up to the book's number, and the books' numbers add up to the number in the opening sentence.
//  - The text is the text of the build, verse by verse. The lines of the reading pages are not shown here.
//  - A search with several parts (faith AND hope, faith near5(hope)) has one place for each hit, as in the lines.
//    The other parts that go with a place are marked too, in a lighter way, and are not counted. The page gives
//    parts(hit) for them: the stretches of the hit's verse that the page's own lines color. A part that lies in
//    another verse (hit.outside, a search across verses) is marked in that verse.
// Keeping a search marked while one reads is an old tool of Bible and corpus programs; nothing of theirs is used,
// and the page and its steps are ours.
// The page may give open(verse) to open a verse elsewhere, and link(verse) for the address of the verse on the
// Analysis pages; with it a link above the text opens the chapter there. makeLit.layout() counts without drawing;
// figures() is what the address keeps.
const makeLit=(()=>{
  const WRONG='Check the book and the chapter.';
  const chapterOf=v=>String(v.ref).split(':')[0],verseOf=v=>String(v.ref).split(':')[1]||String(v.ref);
  const kept=new WeakMap();
  // the books and chapters of the text, in the order of the text
  function shape(verses){
    let L=kept.get(verses);if(L)return L;
    const books=[],at=new Map();
    for(const v of verses){
      let b=at.get(v.book);if(!b){at.set(v.book,b={book:v.book,chapters:[],at:new Map()});books.push(b)}
      const ch=chapterOf(v);let c=b.at.get(ch);if(!c){b.at.set(ch,c={book:v.book,ch,verses:[]});b.chapters.push(c)}
      c.verses.push(v);
    }
    kept.set(verses,L={books,at});return L;
  }
  // layout({verses,hits,parts}) -> {books:[{book,n,chapters:[{book,ch,verses,n}]}],total,twice,outside,marks,also,others}
  // marks: for each verse with a place, the stretches of its text to mark, joined where two places overlap
  // also: for each verse, the stretches of the search's other parts, without what a place already covers; others: how many
  // far: for each verse that holds a part of a place in another verse, those places (the hits that were counted)
  const joined=m=>{m.sort((a,b)=>a[0]-b[0]||a[1]-b[1]);const out=[];
    for(const x of m){const last=out[out.length-1];if(last&&x[0]<=last[1])last[1]=Math.max(last[1],x[1]);else out.push([x[0],x[1]])}
    return out};
  function layout({verses,hits,parts=null}){
    const S=shape(verses),inText=new Set(verses),seen=new Map(),per=new Map(),marks=new Map(),also=new Map(),far=new Map();let total=0,twice=0,outside=0,others=0;
    const more=(v,a,b)=>{if(!(b>a))return;let m=also.get(v);if(!m)also.set(v,m=[]);m.push([a,b])};
    for(const h of hits){
      let u=seen.get(h.v);if(!u)seen.set(h.v,u=new Set());const id=h.t.w*65536+h.last;
      if(u.has(id)){twice++;continue}u.add(id);
      if(!inText.has(h.v)){outside++;continue}
      total++;per.set(h.v,(per.get(h.v)||0)+1);
      let m=marks.get(h.v);if(!m)marks.set(h.v,m=[]);m.push([h.v.words[h.t.w].start,h.v.words[h.last].end]);
      if(parts)for(const x of parts(h)||[])more(h.v,x.start,x.end);
      for(const o of h.outside||[])if(inText.has(o.v)&&o.v.words[o.t.w]){more(o.v,o.v.words[o.t.w].start,o.v.words[o.t.w].end);
        let f=far.get(o.v);if(!f)far.set(o.v,f=new Set());f.add(h)}
    }
    for(const [v,m] of marks)marks.set(v,joined(m));
    for(const [v,m] of also){
      const out=[],own=marks.get(v)||[];
      for(let [a,b] of joined(m)){
        for(const [x,y] of own){if(y<=a||x>=b)continue;if(x>a)out.push([a,x]);a=Math.max(a,y)}
        if(b>a)out.push([a,b]);
      }
      if(out.length){also.set(v,out);others+=out.length}else also.delete(v);
    }
    const books=S.books.map(b=>{const chapters=b.chapters.map(c=>({book:c.book,ch:c.ch,verses:c.verses,n:c.verses.reduce((a,v)=>a+(per.get(v)||0),0)}));
      return {book:b.book,chapters,n:chapters.reduce((a,c)=>a+c.n,0)}});
    return {books,total,twice,outside,marks,per,also,others,far};
  }

  function make({root,esc,fmt,open=null,link=null}){
    let input=null,state=null,L=null;
    const places=n=>fmt(n)+(n===1?' place':' places');
    const q=s=>'“'+esc(s)+'”';
    const name=c=>c.book+' '+c.ch;
    function draw(){
      const {verses,hits}=input;
      if(!L)L=layout({verses,hits,parts:input.parts});
      const what=input.query?q(input.query):'the found words';
      const flat=L.books.flatMap(b=>b.chapters),book=L.books.find(b=>b.book===state.book),here=book.chapters.find(c=>c.ch===state.chapter),k=flat.indexOf(here);
      let prev=null,next=null;
      for(let i=k-1;i>=0;i--)if(flat[i].n){prev=flat[i];break}
      for(let i=k+1;i<flat.length;i++)if(flat[i].n){next=flat[i];break}
      // a chapter without a place can hold a word that goes with a place in another chapter (a search across verses): say so at the top
      // (the chapter is named, and the places are counted by themselves: three marked words can go with one place; CodWiki)
      const guests=()=>{if(here.n)return '';let words=0;const from=new Set();
        for(const v of here.verses){const m=L.also.get(v);if(!m)continue;words+=m.length;for(const h of L.far.get(v)||[])from.add(h)}
        if(!words||!from.size)return '';
        const homes=flat.filter(c=>[...from].some(h=>h.v.book===c.book&&chapterOf(h.v)===c.ch)).map(name);
        const where=homes.length===1?esc(homes[0]):homes.length===2?esc(homes[0])+' and '+esc(homes[1]):fmt(homes.length)+' other chapters';
        return (words===1?' A word marked here goes':' The words marked here go')+' with '+(from.size===1?'a place':'places')+' in '+where+'.'};
      const lead=!L.total?esc(name(here))+'. The search found no place, so nothing is marked.':
        esc(name(here))+' has '+(here.n?fmt(here.n):'none')+' of the '+places(L.total)+' with '+what+'.'+guests();
      const most=book.chapters.reduce((a,c)=>Math.max(a,c.n),0);
      const pickBook='<label>Book <select data-set="book">'+L.books.map(b=>'<option value="'+esc(b.book)+'"'+(b===book?' selected':'')+'>'+esc(b.book)+' ('+fmt(b.n)+')</option>').join('')+'</select></label>';
      const strip='<div class="lt-strip" role="group" aria-label="'+esc(book.book)+': places in each chapter">'+book.chapters.map(c=>
        '<button type="button" class="lt-ch" data-ch="'+esc(c.ch)+'" aria-pressed="'+(c===here)+'" style="background:color-mix(in srgb,var(--blue) '+(most?Math.round(55*c.n/most):0)+'%,transparent)" aria-label="'+esc(name(c))+': '+places(c.n)+'">'+
        '<span class="lt-c">'+esc(c.ch)+'</span><span class="lt-n">'+(c.n?fmt(c.n):'')+'</span></button>').join('')+'</div>';
      const step=(c,way)=>c?'<button type="button" class="sd-link" data-go="'+esc(c.book)+'|'+esc(c.ch)+'">'+(way<0?'← ':'')+esc(name(c))+' ('+fmt(c.n)+')'+(way>0?' →':'')+'</button>':'';
      const steps=prev||next?'<p class="lt-steps"><span>'+(prev?'Previous chapter with a place: '+step(prev,-1):'')+'</span><span>'+(next?'Next chapter with a place: '+step(next,1):'')+'</span></p>':'';
      const only=here.n&&here.verses.length>1?'<label class="sd-box"><input type="checkbox" data-set="only"'+(state.only?' checked':'')+'> Only the verses with a place</label>':'';
      const text=v=>{const m=[...(L.marks.get(v)||[]).map(x=>[x[0],x[1],1]),...(L.also.get(v)||[]).map(x=>[x[0],x[1],0])].sort((a,b)=>a[0]-b[0]);
        let s='',p=0;for(const [a,b,place] of m){s+=esc(v.text.slice(p,a))+(place?'<mark>':'<span class="lt-also">')+esc(v.text.slice(a,b))+(place?'</mark>':'</span>');p=b}return s+esc(v.text.slice(p))};
      const there=link?link(here.verses.find(v=>verseOf(v)===state.verse)||here.verses[0]):'';
      const away=there?'<p class="lt-open"><a href="'+esc(there)+'" target="_blank" rel="noopener">Open '+esc(name(here))+' in Analysis ↗</a></p>':'';
      const shown=state.only?here.verses.filter(v=>L.per.get(v)):here.verses;
      const stretches=here.verses.reduce((a,v)=>a+(L.marks.get(v)||[]).length,0);
      let prior=-1;
      const rows=shown.map(v=>{const i=here.verses.indexOf(v),skip=state.only&&prior>=0&&i>prior+1;prior=i;
        return (skip?'<li class="lt-skip" aria-hidden="true">…</li>':'')+'<li class="lt-v'+(L.per.get(v)?' lt-has':'')+(state.verse===verseOf(v)?' lt-at':'')+'" data-verse="'+esc(verseOf(v))+'">'+
          (open?'<button type="button" class="lt-num sd-link" data-open="'+i+'" aria-label="Open '+esc(v.book+' '+v.ref)+'">'+esc(verseOf(v))+'</button>':'<span class="lt-num">'+esc(verseOf(v))+'</span>')+
          '<span class="lt-t">'+text(v)+'</span></li>'}).join('');
      root.innerHTML='<p class="lead">'+lead+'</p>'+
        '<div class="sd-tools">'+pickBook+only+'</div>'+strip+steps+
        away+'<ol class="lt-text">'+rows+'</ol>'+steps+
        '<p class="note foot lt-foot">Each box is a chapter of '+esc(book.book)+'; its number is how many of the '+places(L.total)+' stand in it, and a darker box has more. '+
          (there?'The text is shown verse by verse, without the line divisions; the link above opens the chapter with them.':'The text is shown verse by verse; the lines of the reading pages are not shown here.')+
          (L.others?' A place is marked like <mark>this</mark> and is counted. The other words of the search that go with a place are marked like <span class="lt-also">this</span> and are not counted.':'')+
          (stretches<here.n?' Where two places overlap, one mark shows both, so '+esc(name(here))+' has '+fmt(stretches)+(stretches===1?' mark':' marks')+' for its '+places(here.n)+'.':'')+
          (L.twice?' A printed place that the search found twice is one place.':'')+
          (L.outside?' '+fmt(L.outside)+(L.outside===1?' place lies':' places lie')+' outside the text shown and '+(L.outside===1?'is':'are')+' not counted.':'')+'</p>';
    }
    const go=(book,chapter,verse=null)=>{
      const b=L.books.find(x=>x.book===book);if(!b)return false;
      const c=chapter==null?(b.chapters.find(x=>x.n)||b.chapters[0]):b.chapters.find(x=>x.ch===String(chapter));if(!c)return false;
      state.book=b.book;state.chapter=c.ch;state.verse=verse==null?null:String(verse);state.only=false;return true;
    };
    root.addEventListener('click',e=>{
      const at=s=>e.target.closest?.(s);let b;
      if((b=at('[data-ch]'))){if(go(state.book,b.dataset.ch))draw();return}
      if((b=at('[data-go]'))){const [book,ch]=b.dataset.go.split('|');if(go(book,ch))draw();return}
      if((b=at('[data-open]'))&&open){const c=L.books.find(x=>x.book===state.book).chapters.find(x=>x.ch===state.chapter),v=c.verses[+b.dataset.open];if(v)open(v)}
    });
    root.addEventListener('change',e=>{
      const s=e.target.closest?.('[data-set]');if(!s)return;
      if(s.dataset.set==='book'){if(!go(s.value,null))return}
      else if(s.dataset.set==='only')state.only=!!s.checked;
      else return;
      draw();
    });
    return {
      // show({verses,hits,query,parts,book,chapter,verse,only}): without a book the page opens at the first chapter with
      // a place; with a book and no chapter, at that book's first chapter with a place.
      show(next){
        input=next;L=layout({verses:next.verses,hits:next.hits,parts:next.parts});state={book:null,chapter:null,verse:null,only:false};
        const first=L.books.find(b=>b.n)||L.books[0];
        if(!first||!go(next.book??first.book,next.chapter??null,next.verse??null)){input=null;L=null;state=null;throw Error(WRONG)}
        const c=L.books.find(b=>b.book===state.book).chapters.find(x=>x.ch===state.chapter);
        state.only=!!next.only&&c.n>0&&c.verses.length>1;draw();
      },
      reset(){input=null;state=null;L=null;root.innerHTML=''},
      figures:()=>{
        if(!input)return null;
        const b=L.books.find(x=>x.book===state.book),c=b.chapters.find(x=>x.ch===state.chapter);
        return {book:state.book,chapter:state.chapter,verse:state.verse,only:state.only,total:L.total,twice:L.twice,outside:L.outside,others:L.others,inBook:b.n,inChapter:c.n,verses:c.verses.length,chapters:b.chapters.map(x=>x.n)};
      }
    };
  }
  return Object.assign(make,{layout,shape});
})();
if(typeof module!=='undefined')module.exports=makeLit;
