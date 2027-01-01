'use strict';
// "Names": where each name stands in the text, and which names stand with it (F210). ClAM, 2026-12-31.
// A reader asks of a name: where is it in the book, and who is there with it? This view answers from the parse's
// own tags and from nothing else:
//  - A name is a dictionary form that the parse tags as a proper noun (PROPN) in more than half of its places:
//    names of persons, peoples and places, and titles such as "Lord". It is counted only where it is tagged so.
//    Which words are names is settled on the whole text, also when one book is searched (CodWiki's review of
//    b365121): else "judge" would be a name in one book and not in the text.
//    A name is a word, not a person: two persons with one name are one row, and a person with two names has two.
//    A name written as one word with hyphens and held by the parse in parts is one name where every part is tagged
//    as a name ("Maher-shalal-hash-baz", "Anti-Nephi-Lehi"): see wholes() below.
//  - Where it stands: one tile for each chapter of the text searched, in the order of the text, darker for more
//    places (darkest from 8, the scale of "On one map").
//  - With which others: the verses (or the chapters, if the reader asks) that have both names in two printed
//    words: the parts of one written name, as of "Anti-Nephi-Lehi", do not stand together (CodWiki). The score is the
//    Dice measure on the scale of the Neighbors table, 14 + log2(2 x together / (verses of the one + verses of the
//    other)), after Rychly 2008, p. 9. He counts pairs of words; counting verses or chapters is our own step.
//    A score says how much of the two names' verses they share; it says nothing of why.
// The idea of a line for each name along the text, and of names joined where they share a part, is in the scout
// report of 2026-12-30 (idea 17). The counting is ours.
// The page gives lines(hits,label) and, if it can, run(query). makeNames.index() and makeNames.together() count
// without drawing; figures() is what the address keeps; table() is the list for a download.
const makeNames=(()=>{
  const UNITS=['verse','chapter'],ORDERS=['score','count'],LEASTS=[1,2,3,5,10],SORTS=['n','name','first','chapters'];
  const STEP=30,ROWS=10,DARK=8,NARROW=3;   // NARROW: a book is named over the tiles if its name fits at this width of a chapter's tile, in px (the style sheet hides a name that still does not fit)
  const WRONG='Check the unit, the order, the least number of times and the column to sort by.';
  const fold=s=>String(s).toLowerCase().replace(/[‘’]/g,"'");
  const cmp=(a,b)=>a.localeCompare(b,'en');
  const chapterOf=v=>String(v.ref).split(':')[0];
  const score=(both,a,b)=>14+Math.log2(2*both/(a+b));
  const kept=new WeakMap(),able=new WeakMap();
  const counted=(v,t)=>t.lemma&&t.lemma!=='_'&&v.words[t.w];
  const most=forms=>[...forms].sort((a,b)=>b[1]-a[1]||cmp(a[0],b[0]))[0][0];   // the spelling most often printed
  // A name is shown with its adjective in the list where it has that adjective in more than half of its places.
  const mostly=e=>e.as.length&&e.as[0].n*2>e.n?e.as[0]:null;
  // A name written as one word with hyphens ("Maher-shalal-hash-baz", "Anti-Nephi-Lehi", "Lehi-Nephi", held by the parse in
  // parts; "Ani-anti", held whole) is one name where every part is tagged as a name. Its key is the written word; its parts are not
  // counted for the names "Lehi" or "Nephi", which name it on their own pages (ClWiki, CodAM and CodWiki on UD74,
  // 2027-01-01: the live list had rows for "shalal", "hash" and "baz"). How the parts hang together in the tree
  // ("flat", or "compound" as in "Anti-Christ") is not asked.
  // wholes(v) -> Map token -> {key,form,parts,lem} at the first part of such a word, null at each later part; lem: the
  // dictionary forms of its parts, by which a search for one of them as a name finds the word too.
  const clean=s=>s.replace(/^[^\p{L}\p{N}]+|[^\p{L}\p{N}]+$/gu,'');
  const wholeOf=new WeakMap();
  function wholes(v){
    let W=wholeOf.get(v);if(W)return W;
    W=new Map();const ts=v.tokens;
    for(let i=0;i<ts.length;){
      let j=i+1;while(j<ts.length&&ts[j].w===ts[i].w)j++;
      const at=v.words[ts[i].w];
      if(at&&typeof v.text==='string'){
        const word=clean(v.text.slice(at.start,at.end)),part=ts.slice(i,j);
        if(word.includes('-')&&part.every(t=>t.pos==='PROPN'&&counted(v,t))){
          W.set(part[0],{key:fold(word),form:word,lem:new Set(part.map(t=>fold(t.lemma))),parts:new Set(part.flatMap(t=>[fold(t.lemma),fold(t.form)]).flatMap(s=>s.split('-')).filter(Boolean))});
          for(const t of part.slice(1))W.set(t,null)}
      }
      i=j}
    wholeOf.set(v,W);return W}
  // The names of a whole text: the dictionary forms tagged PROPN in more than half of their places in it.
  function eligible(all){
    let S=able.get(all);if(S)return S;
    const n=new Map(),p=new Map();
    for(const v of all){const W=wholes(v);for(const t of v.tokens){if(!counted(v,t))continue;const w=W.get(t);if(w===null)continue;
      const k=w?w.key:fold(t.lemma);n.set(k,(n.get(k)||0)+1);if(t.pos==='PROPN')p.set(k,(p.get(k)||0)+1)}}
    S=new Set();for(const [k,c] of p)if(c*2>n.get(k))S.add(k);
    able.set(all,S);return S;
  }
  // Two names stand together in a verse or a chapter only in two printed words: A and B are their printed words there.
  const apart=(A,B)=>{if(A.size>1||B.size>1)return true;for(const w of A)return !B.has(w);return false};
  // index(verses) -> {books:[{name,first,n}],chapters:[{book,ch,i}],where:Map verse->{vi,ci},names:[...],by:Map key->name,
  //   inVerse:Map vi->[keys],inChapter:[Set of keys]}
  // a name: {key,shown,n,all,hits:[{v,t,last}],vi:[verse numbers],ch:Map chapter number->places,first,last,
  //   wv:Map verse number->its printed words there,wc:Map chapter number->its printed words there}
  // verses is the text searched; all is the whole text, which settles what a name is (verses itself if not given).
  function index(verses,all=verses){
    let X=kept.get(verses);if(X&&X.all===all)return X;
    const names_=eligible(all);
    const books=[],chapters=[],where=new Map(),total=new Map(),tagged=new Map();
    verses.forEach((v,vi)=>{
      let b=books[books.length-1];if(!b||b.name!==v.book){b={name:v.book,first:chapters.length,n:0};books.push(b)}
      let c=chapters[chapters.length-1];const ch=chapterOf(v);
      if(!c||c.book!==v.book||c.ch!==ch){c={book:v.book,ch,i:chapters.length};chapters.push(c);b.n++}
      where.set(v,{vi,ci:c.i});
      const W=wholes(v);
      for(const t of v.tokens){
        if(!counted(v,t))continue;
        const w=W.get(t);if(w===null)continue;
        const k=w?w.key:fold(t.lemma),form=w?w.form:t.form;total.set(k,(total.get(k)||0)+1);
        if(t.pos!=='PROPN')continue;
        let e=tagged.get(k);if(!e)tagged.set(k,e={key:k,n:0,forms:new Map(),hits:[],vi:[],ch:new Map(),wv:new Map(),wc:new Map(),parts:null,lem:null,before:null});
        if(w){if(!e.parts){e.parts=new Set();e.lem=new Map()}for(const x of w.parts)e.parts.add(x);for(const x of w.lem)e.lem.set(x,(e.lem.get(x)||0)+1)}
        e.n++;e.forms.set(form,(e.forms.get(form)||0)+1);e.hits.push({v,t,last:t.w});
        // An adjective printed with a capital directly before the name, that belongs to it in the parse ("Holy Ghost",
        // where only "Ghost" is tagged as a name): it is shown with the name and is no name itself. The capital is what
        // tells a part of the name from any adjective ("whole Palestina", "more Bible", "same God" on UD75), so the first
        // word of a verse, which has a capital anyway, does not count (ClWiki, 2027-01-01). The capital is asked of the
        // printed word, and the printed word is what is shown: the parse holds "All-powerful" (Jacob 2:5) in two parts,
        // and the part that hangs on the name is "powerful" (CodWiki, 2027-01-01).
        const p=w?null:v.tokens[t.i-1],at=p&&v.words[p.w],pf=at&&typeof v.text==='string'?clean(v.text.slice(at.start,at.end)):p&&p.form;
        if(p&&p.pos==='ADJ'&&p.rel==='amod'&&p.parent===t&&p.w===t.w-1&&p.w>0&&at&&/^\p{Lu}/u.test(pf)){
          if(!e.before)e.before=new Map();const kb=fold(pf);let f=e.before.get(kb);if(!f)e.before.set(kb,f={n:0,forms:new Map()});
          f.n++;f.forms.set(pf,(f.forms.get(pf)||0)+1)}
        if(e.vi[e.vi.length-1]!==vi)e.vi.push(vi);
        e.ch.set(c.i,(e.ch.get(c.i)||0)+1);
        let a=e.wv.get(vi);if(!a)e.wv.set(vi,a=new Set());a.add(t.w);
        let b=e.wc.get(c.i);if(!b)e.wc.set(c.i,b=new Set());b.add(vi*4096+t.w);
      }
    });
    const names=[];
    for(const e of tagged.values()){
      e.all=total.get(e.key);if(!names_.has(e.key))continue;
      e.shown=most(e.forms);
      // as: the name with each adjective that stands before it, the commonest first: [{n,text}]
      e.as=e.before?[...e.before.values()].map(f=>({n:f.n,text:most(f.forms)+' '+e.shown})).sort((a,b)=>b.n-a.n||cmp(a.text,b.text)):[];
      e.first=e.hits[0].v;e.last=e.hits[e.hits.length-1].v;names.push(e);
    }
    names.sort((a,b)=>b.n-a.n||cmp(a.shown,b.shown)||cmp(a.key,b.key));
    const by=new Map(names.map(e=>[e.key,e])),inVerse=new Map(),inChapter=chapters.map(()=>new Set());
    for(const e of names){
      for(const vi of e.vi){let l=inVerse.get(vi);if(!l)inVerse.set(vi,l=[]);l.push(e.key)}
      for(const ci of e.ch.keys())inChapter[ci].add(e.key);
    }
    // partOf: a part -> the written names that have it, in the order of the list
    const partOf=new Map();
    for(const e of names)if(e.parts)for(const x of e.parts){let l=partOf.get(x);if(!l)partOf.set(x,l=[]);l.push(e)}
    // called: a name with its adjective, as a reader types it ("holy ghost") -> the names it can mean
    const called=new Map();
    for(const e of names)for(const a of e.as){const k=fold(a.text);let l=called.get(k);if(!l)called.set(k,l=[]);l.push(e)}
    kept.set(verses,X={verses,all,books,chapters,where,names,by,inVerse,inChapter,partOf,called});return X;
  }
  // together(X,key,unit) -> {name,unit,size,rows:[{name,n,units,of,score}]}: every other name that shares a verse
  // (or a chapter) with the name; units are the numbers of the shared verses (or chapters), in the order of the text.
  function together(X,key,unit='verse'){
    const a=X.by.get(key);if(!a)return null;
    const size=e=>unit==='chapter'?e.ch.size:e.vi.length,both=new Map();
    const add=(k,u)=>{if(k===key)return;let l=both.get(k);if(!l)both.set(k,l=[]);l.push(u)};
    const two=(k,A,B)=>k!==key&&apart(A,B);
    if(unit==='chapter'){for(const ci of [...a.ch.keys()].sort((x,y)=>x-y))for(const k of X.inChapter[ci])if(two(k,a.wc.get(ci),X.by.get(k).wc.get(ci)))add(k,ci)}
    else for(const vi of a.vi)for(const k of X.inVerse.get(vi))if(two(k,a.wv.get(vi),X.by.get(k).wv.get(vi)))add(k,vi);
    const rows=[...both].map(([k,units])=>{const e=X.by.get(k);return {name:e,n:units.length,units,of:size(e),score:score(units.length,size(a),size(e))}});
    return {name:a,unit,size:size(a),rows};
  }
  const ordered=(rows,order)=>rows.slice().sort(order==='count'
    ?(a,b)=>b.n-a.n||b.score-a.score||cmp(a.name.shown,b.name.shown)
    :(a,b)=>b.score-a.score||b.n-a.n||cmp(a.name.shown,b.name.shown));
  // The chapters where both stand: the shared chapters, or the chapters of the shared verses.
  const sharedChapters=(X,row,unit)=>new Set(unit==='chapter'?row.units:row.units.map(vi=>X.where.get(X.verses[vi]).ci));
  // The lines to read for two names. Same verse: one line for each verse, from the first of the two names to the last.
  // Same chapter: the places of both names in the shared chapters, in the order of the text.
  function pairHits(X,a,row,unit){
    const b=row.name;
    if(unit==='chapter'){
      const in_=new Set(row.units),pos=h=>{const w=X.where.get(h.v);return [w.vi,h.t.w]};
      return [...a.hits,...b.hits].filter(h=>in_.has(X.where.get(h.v).ci)).sort((x,y)=>{const p=pos(x),q=pos(y);return p[0]-q[0]||p[1]-q[1]});
    }
    const at=e=>{if(!e.at){e.at=new Map();for(const h of e.hits){let l=e.at.get(h.v);if(!l)e.at.set(h.v,l=[]);l.push(h)}}return e.at};
    const A=at(a),B=at(b);
    return row.units.map(vi=>{const v=X.verses[vi],hs=[...A.get(v),...B.get(v)].sort((x,y)=>x.t.w-y.t.w);return {v,t:hs[0].t,last:hs[hs.length-1].t.w}});
  }

  function make({root,esc,fmt,lines=null,run=null}){
    let input=null,state=null,X=null,T=null;
    const q=s=>'“'+esc(s)+'”';
    const times=n=>n===1?'once':n===2?'twice':fmt(n)+' times';
    const plural=(n,one,many)=>fmt(n)+' '+(n===1?one:many);
    const two=x=>x.toFixed(1);
    const ref=v=>v.book+' '+v.ref;
    const chapterName=ci=>X.chapters[ci].book+' '+X.chapters[ci].ch;
    const tone=k=>(0.25+0.75*Math.min(1,k/DARK)).toFixed(2);
    const shared=u=>u==='chapter'?'chapter':'verse';
    // One line of tiles for a name: a tile for each chapter that has it. marks: the chapters to mark underneath.
    function strip(e,marks,big){
      const n=X.chapters.length,h=big?16:10,under=marks?5:0;
      let s='<svg class="nm-strip'+(big?' nm-big':'')+'" viewBox="0 0 '+n+' '+(h+under)+'" preserveAspectRatio="none"'+
        ' role="img" aria-label="'+esc(e.shown)+': in '+fmt(e.ch.size)+' of the '+plural(n,'chapter','chapters')+'">';
      s+=X.books.slice(1).map(b=>'<line class="nm-edge" x1="'+b.first+'" x2="'+b.first+'" y1="0" y2="'+(h+under)+'"/>').join('');
      for(const [ci,k] of e.ch)s+='<rect class="nm-tile" data-ch="'+ci+'" data-k="'+esc(e.key)+'" x="'+ci+'" y="0" width="1" height="'+h+'" fill-opacity="'+tone(k)+'"><title>'+esc(chapterName(ci))+': '+esc(e.shown)+' '+times(k)+'</title></rect>';
      if(marks)for(const ci of marks)s+='<rect class="nm-both" x="'+ci+'" y="'+(h+1)+'" width="1" height="'+(under-1)+'"/>';
      return s+'</svg>';
    }
    // The books above the tiles: each as wide as its chapters, named where the name fits.
    const axis=()=>'<div class="nm-axis" aria-hidden="true">'+X.books.map(b=>'<span style="flex:'+b.n+' 0 0" title="'+esc(b.name)+'">'+
      (X.books.length===1||b.n*NARROW*2>=b.name.length*13?esc(b.name):'')+'</span>').join('')+'</div>';
    const sel=(name,list,now,label)=>'<label>'+label[0]+' <select data-set="'+name+'">'+list.map(([x,say])=>'<option value="'+x+'"'+(x===now?' selected':'')+'>'+say+'</option>').join('')+'</select>'+(label[1]?' '+label[1]:'')+'</label>';
    const form=()=>'<form class="nm-form sd-tools"><label>Find a name <input class="nm-in" name="nm" type="text" list="nm-all" autocomplete="off" autocapitalize="off" spellcheck="false"></label>'+
      '<datalist id="nm-all">'+X.names.flatMap(e=>mostly(e)?[e.shown,mostly(e).text]:[e.shown]).map(s=>'<option value="'+esc(s)+'">').join('')+'</datalist><button class="nm-go">Show</button></form>';
    const SAME='<p class="note nm-same">People and places that share a name are counted together: for example, Moroni the captain and Moroni the son of Mormon are one row.</p>';
    const U=()=>state.name&&state.unit==='chapter'?'chapters':'verses';
    const how=()=>'<details class="nm-how"><summary>How this is counted</summary><p class="note">A name here is a dictionary form that the parse of this text tags as a proper noun in more than half of its places in the whole text: names of persons, peoples and places, and titles such as “Lord”. '+
      'It is counted only where it is tagged so. Which words are names is the parse’s tagging; its accuracy on this text has not been measured. '+
      'A name is a word, not a person: two persons with one name are one row, and a person with two names has two rows. '+
      'An adjective printed with a capital directly before a name that it belongs to in the parse, as “Holy” in “Holy Ghost”, is shown with the name. No adjective is counted as a name. '+
      'A name written as one word with hyphens, as “Anti-Nephi-Lehi”, is one name where the parse tags each of its parts as a name: it has its own row and is not counted for “Lehi” or “Nephi”.</p>'+
      '<p class="note">Two names stand together where one verse has both (or one chapter, if you ask for chapters) in two printed words. '+
      'The score is 14 + log₂(2 × together / ('+U()+' of the one + '+U()+' of the other)), the measure of the Neighbors table (Rychlý 2008, p. 9), counted here on verses or chapters and not on pairs of words; that step is ours. '+
      'It rises with the share of their '+U()+' that the two names have in common, so two rare names that always stand together score higher than two common names that often do. It does not say why two names stand together.</p></details>';
    const link=e=>'<button type="button" class="sd-link" data-name="'+esc(e.key)+'">'+esc(e.shown)+'</button>';
    const series=l=>l.length<2?l.join(''):l.slice(0,-1).join(', ')+' and '+l[l.length-1];
    // a word that is no name by itself but a part of written names: the reader is shown them
    const missed=()=>{
      if(!state.miss)return '';
      const of=X.partOf.get(fold(state.miss))||[];
      return '<p class="note" role="status">'+q(state.miss)+(of.length?' by itself':'')+' is not among the names of the text searched'+
        (of.length?'; it is a part of the written '+(of.length===1?'name ':'names ')+series(of.map(link)):'')+'.</p>'};
    // The written names that have this name as a part, and the names that are parts of this written name: each is
    // counted on its own page only.
    const parts=a=>{
      const of=(X.partOf.get(a.key)||[]).filter(e=>e!==a),mine=a.parts?[...a.parts].map(k=>X.by.get(k)).filter(e=>e&&e!==a):[];
      const all=of.reduce((n,e)=>n+e.n,0),also=a.parts?0:of.reduce((n,e)=>n+(e.lem.get(a.key)||0),0);
      return (of.length?'<p class="note nm-part">'+esc(a.shown)+' is also a part of the written '+(of.length===1?'name ':'names ')+series(of.map(e=>link(e)+' ('+plural(e.n,'place','places')+')'))+
          ', counted as '+(of.length===1?'a name of its own: its places are':'names of their own: their places are')+' not counted here.'+
          (run&&also?' The search for '+q(a.shown)+' as a name also finds '+(also<all?fmt(also)+' of those places':all===1?'that place':'those '+fmt(all)+' places')+', because it goes by the dictionary form.':'')+'</p>':'')+
        (a.parts?'<p class="note nm-part">'+esc(a.shown)+' is written as one word and counted as one name'+(mine.length?'; its places are not counted for '+series(mine.map(link)):'')+'.</p>':'')};

    // The adjectives printed with a capital that stand directly before the name and belong to it: at most three, each in 2 places or more, or
    // the one that the name has in more than half of its places.
    const asNote=a=>{
      const l=a.as.filter(x=>x.n>=2||x.n*2>a.n).slice(0,3),one=l.length===1;if(!l.length)return '';
      return '<p class="note nm-part">'+esc(a.shown)+' stands as '+series(l.map((x,i)=>q(x.text)+(one?', with a capital,':'')+' in '+fmt(x.n)+(i?'':' of its '+plural(a.n,'place','places'))))+(one?'':', each with a capital')+
        ': the '+(one?'word before it belongs':'words before it belong')+' to it in the parse and '+(one?'is not counted as a name':'are not counted as names')+'.</p>'};

    function list(){
      const S=state.sort,dir=state.rev?-1:1,first=e=>X.where.get(e.first).vi;
      const rows=X.names.slice().sort((a,b)=>dir*(S==='name'?cmp(a.shown,b.shown):S==='first'?first(a)-first(b)||a.hits[0].t.w-b.hits[0].t.w:S==='chapters'?b.ch.size-a.ch.size||b.n-a.n:b.n-a.n)||cmp(a.shown,b.shown)||cmp(a.key,b.key));
      const some=rows.slice(0,state.more),left=rows.length-some.length;
      const head=(id,label,cls)=>'<th scope="col"'+(cls?' class="'+cls+'"':'')+(S===id?' aria-sort="'+((id==='name'||id==='first')!==state.rev?'ascending':'descending')+'"':'')+'><button type="button" class="nm-sort" data-sort="'+id+'">'+label+(S===id?(((id==='name'||id==='first')!==state.rev)?' ▲':' ▼'):'')+'</button></th>';
      const many=X.names.filter(e=>e.n>=5).length;
      T={kind:'list',rows};
      root.innerHTML='<p class="lead">The parse tags '+(X.names.length===1?'1 word of the text searched as a name or title':fmt(X.names.length)+' words of the text searched as names or titles, '+fmt(many)+' of them at least 5 times')+'. Choose one to see where it stands and which others stand with it.</p>'+
        form()+missed()+
        '<div class="nm-scroll" tabindex="0" role="group" aria-label="The names"><table class="nm-table"><thead><tr>'+head('name','Name')+head('n','Places','nm-num')+head('chapters','Chapters','nm-num')+head('first','First place')+
        '<td class="nm-where">'+axis()+'</td></tr></thead><tbody>'+
        some.map(e=>'<tr><th scope="row"><button type="button" class="sd-link" data-name="'+esc(e.key)+'">'+esc(e.shown)+'</button>'+(mostly(e)?' <span class="nm-as">mostly '+q(mostly(e).text)+'</span>':'')+'</th><td class="nm-num">'+fmt(e.n)+'</td><td class="nm-num">'+fmt(e.ch.size)+'</td><td>'+esc(ref(e.first))+'</td><td class="nm-where">'+strip(e,null,false)+'</td></tr>').join('')+
        '</tbody></table></div>'+
        (left>0?'<p class="bl-acts"><button type="button" class="ec-more" data-more="1">Show '+fmt(Math.min(STEP,left))+' more of the '+plural(left,'further name','further names')+'</button></p>':'')+
        '<p class="note nm-cap">Each tile is a chapter, from the first of the text searched on the left to the last on the right; a darker tile has the name more often (darkest from '+DARK+' times). A column head sorts the list.</p>'+how();
    }
    function one(){
      const a=X.by.get(state.name),G=together(X,a.key,state.unit),u=shared(state.unit);
      const rows=ordered(G.rows.filter(r=>r.n>=state.least),state.order),some=rows.slice(0,state.more),left=rows.length-some.length;
      T={kind:'one',a,G,rows};
      const lead='<b>'+esc(a.shown)+'</b> is tagged as a name '+times(a.n)+' in the text searched: in '+plural(a.vi.length,'verse','verses')+' of '+plural(a.ch.size,'chapter','chapters')+
        (a.first===a.last?', at '+esc(ref(a.first)):', from '+esc(ref(a.first))+' to '+esc(ref(a.last)))+'.'+
        (a.all>a.n?' The word stands '+times(a.all)+' in all; where the parse tags it otherwise it is not counted.':'');
      const tools='<div class="sd-tools">'+sel('unit',[['verse','verse'],['chapter','chapter']],state.unit,['Together in the same',''])+
        sel('least',LEASTS.map(x=>[x,x]),state.least,['At least',state.least===1?'time':'times'])+
        sel('order',[['score','Highest score first'],['count','Most often together first']],state.order,['Order',''])+'</div>';
      const acts='<p class="nm-acts"><button type="button" class="sd-link" data-all="1">← All names</button>'+
        (lines?'<button type="button" class="sd-link" data-own="1">Read the '+plural(a.n,'line','lines')+'</button>':'')+
        (run?'<button type="button" class="sd-link" data-run="'+esc(a.key)+'">Search '+q(a.shown)+(a.parts?'':' as a name')+'</button>':'')+'</p>';   // a written name is searched as it is written: it has no one dictionary form
      const less=LEASTS.filter(m=>m<state.least).pop();
      const said=rows.length?plural(rows.length,'other name stands','other names stand')+' in the same '+u+' as '+esc(a.shown)+' at least '+times(state.least)+'. '+
          (rows.length>1?(state.order==='count'?'The names most often together with it are on top.':'The highest scores are on top.'):'')
        :'No other name stands in the same '+u+' as '+esc(a.shown)+' at least '+times(state.least)+'.'+(less?' Ask for fewer times':'')+(less&&state.unit==='verse'?' or ':'')+(state.unit==='verse'?(less?'':' Ask ')+'for the same chapter':'')+(less||state.unit==='verse'?'.':'');
      const table='<div class="nm-scroll" tabindex="0" role="group" aria-label="'+esc(a.shown)+' and the names that stand with it"><table class="nm-table nm-one"><thead><tr><th scope="col">Name</th><th scope="col" class="nm-num">Together</th><th scope="col" class="nm-num">Its '+u+'s</th><th scope="col" class="nm-num">Score</th>'+
        '<td class="nm-where">'+axis()+'</td></tr></thead><tbody>'+
        '<tr class="nm-main"><th scope="row">'+esc(a.shown)+'</th><td class="nm-num"></td><td class="nm-num">'+fmt(G.size)+'</td><td class="nm-num"></td><td class="nm-where">'+strip(a,null,true)+'</td></tr>'+
        some.map(r=>'<tr><th scope="row"><button type="button" class="sd-link" data-name="'+esc(r.name.key)+'">'+esc(r.name.shown)+'</button></th>'+
          '<td class="nm-num">'+(lines?'<button type="button" class="sd-link" data-pair="'+esc(r.name.key)+'" aria-label="'+esc(a.shown)+' and '+esc(r.name.shown)+' together: read the '+plural(r.n,u,u+'s')+'">'+fmt(r.n)+'</button>':fmt(r.n))+'</td>'+
          '<td class="nm-num">'+fmt(r.of)+'</td><td class="nm-num">'+two(r.score)+'</td><td class="nm-where">'+strip(r.name,sharedChapters(X,r,state.unit),true)+'</td></tr>').join('')+
        '</tbody></table></div>';
      const cap='<p class="note nm-cap">Each row is a name and each tile a chapter, from the first of the text searched on the left to the last on the right; a darker tile has the name more often (darkest from '+DARK+' times). '+
        (rows.length?'A small bar under a tile marks a chapter where '+(state.unit==='chapter'?'both names stand':'a verse has both names')+'. Together: the '+u+'s that have both names; the number opens them. Its '+u+'s: in how many '+u+'s the name stands at all. ':'')+
        'A name opens its own row; a tile opens the lines of its chapter.</p>';
      root.innerHTML='<p class="lead">'+lead+'</p>'+acts+form()+missed()+tools+'<p class="nm-said">'+said+'</p>'+SAME+parts(a)+asNote(a)+table+
        (left>0?'<p class="bl-acts"><button type="button" class="ec-more" data-more="1">Show '+fmt(Math.min(ROWS,left))+' more of the '+plural(left,'further name','further names')+'</button></p>':'')+cap+how();
    }
    function draw(){
      X=index(input.verses,input.all||input.verses);
      if(!X.names.length){T=null;root.innerHTML='<p class="lead">No word of the text searched is tagged as a name.</p>';return}
      if(state.name&&!X.by.has(state.name)){state.miss=state.name;state.name='';state.more=STEP}
      state.name?one():list();
    }
    // The part of the page that scrolls: the dialog the page puts the view in, or the page itself.
    const scroller=()=>{
      for(let p=root.parentElement;p;p=p.parentElement){
        const o=typeof getComputedStyle==='function'?getComputedStyle(p).overflowY:'';
        if((o==='auto'||o==='scroll')&&p.scrollHeight>p.clientHeight)return p}
      return typeof document==='undefined'?null:document.scrollingElement};
    const rowOf=key=>key?[...(root.querySelectorAll?.('[data-name]')||[])].find(b=>b.dataset.name===key):null;
    const again=sel=>root.querySelector?.(sel)?.focus?.();
    // Leaving the list for a name keeps the list as it stands: how many rows it shows and how far it is scrolled.
    const choose=key=>{
      if(key&&!state.name)state.back={more:state.more,top:scroller()?.scrollTop??null,row:key};
      if(key)state.from=key;
      state.name=key;state.miss='';state.more=key?ROWS:(state.back?state.back.more:STEP)};
    // A name's page is shown from its top, with the keyboard inside it, on the way back.
    const open=key=>{
      choose(key);draw();const s=scroller();
      if(s&&typeof document!=='undefined'&&s!==document.scrollingElement)s.scrollTop=0;else root.scrollIntoView?.({block:'start'});
      root.querySelector?.('[data-all]')?.focus?.({preventScroll:true})};
    // Back in the list: as many rows as before, scrolled as before, the keyboard on the row of the name just read
    // (or, if the list does not show that row, on the row the reader left the list by).
    const back=()=>{
      const b=state.back,from=state.from;choose('');draw();state.back=null;state.from='';
      const s=scroller();if(s&&b&&b.top!=null)s.scrollTop=b.top;
      const row=rowOf(from)||rowOf(b&&b.row);
      if(row){row.scrollIntoView?.({block:'nearest'});row.focus?.({preventScroll:true})}else again('.nm-in')};
    root.addEventListener('click',e=>{
      if(!input)return;const at=s=>e.target.closest?.(s);let b;
      if((b=at('[data-pair]'))){
        if(!lines||!T||T.kind!=='one')return;const r=T.rows.find(r=>r.name.key===b.dataset.pair);
        if(r)lines(pairHits(X,T.a,r,state.unit),'Names: “'+T.a.shown+'” and “'+r.name.shown+'” in the same '+shared(state.unit));
        return}
      if((b=at('[data-ch]'))){
        const e2=X.by.get(b.dataset.k),ci=+b.dataset.ch;
        if(lines&&e2&&X.chapters[ci])lines(e2.hits.filter(h=>X.where.get(h.v).ci===ci),'Names: “'+e2.shown+'” in '+chapterName(ci));
        return}
      if((b=at('[data-own]'))){if(lines&&T&&T.kind==='one')lines(T.a.hits,'Names: “'+T.a.shown+'”');return}
      if((b=at('[data-run]'))){const e2=X.by.get(b.dataset.run);if(run&&e2)run(e2.parts?e2.shown:'lemma:'+e2.key+' pos:PROPN');return}
      if((b=at('[data-all]'))){back();return}
      if((b=at('[data-name]'))){if(X.by.has(b.dataset.name))open(b.dataset.name);return}
      if((b=at('[data-sort]'))){
        if(!SORTS.includes(b.dataset.sort))return;
        if(state.sort===b.dataset.sort)state.rev=!state.rev;else{state.sort=b.dataset.sort;state.rev=false}
        state.more=STEP;draw();again('[data-sort="'+state.sort+'"]');return}
      if((b=at('[data-more]'))){
        const had=state.more;state.more+=state.name?ROWS:STEP;draw();
        // the keyboard goes to the first of the rows just added
        const rows=[...(root.querySelectorAll?.('tbody [data-name]')||[])];(rows[had]||rows[rows.length-1])?.focus?.()}
    });
    root.addEventListener('change',e=>{
      if(!input)return;const s=e.target.closest?.('[data-set]');if(!s)return;
      if(s.dataset.set==='unit'&&UNITS.includes(s.value))state.unit=s.value;
      else if(s.dataset.set==='order'&&ORDERS.includes(s.value))state.order=s.value;
      else if(s.dataset.set==='least'&&LEASTS.includes(+s.value))state.least=+s.value;
      else return;
      state.more=ROWS;draw();again('[data-set="'+s.dataset.set+'"]');
    });
    root.addEventListener('submit',e=>{
      e.preventDefault?.();if(!input)return;
      const typed=String(e.target.elements?.nm?.value??root.querySelector?.('.nm-in')?.value??'').trim();if(!typed)return;
      const k=fold(typed),found=X.by.get(k)||X.names.find(n=>fold(n.shown)===k);
      if(found){open(found.key);return}
      // a name typed with its adjective ("Holy Ghost") opens the name, if the words mean one name only
      const as=X.called.get(k)||[];if(as.length===1){open(as[0].key);return}
      // a part of one written name opens that name; a part of several is told which they are
      const of=X.partOf.get(k)||[];if(of.length===1){open(of[0].key);return}
      state.miss=typed;draw();again('.nm-in');
    });
    return {
      // show({verses,name,unit,order,least,sort,rev,more}): name is a name of the text searched, in any capitals
      show(next){
        const unit=next.unit??'verse',order=next.order??'score',least=next.least??3,sort=next.sort??'n';
        if(!UNITS.includes(unit)||!ORDERS.includes(order)||!LEASTS.includes(least)||!SORTS.includes(sort)){input=null;state=null;X=null;T=null;throw Error(WRONG)}
        input=next;const name=fold(String(next.name||'').trim());
        state={name,unit,order,least,sort,rev:!!next.rev,miss:'',more:Math.max(name?ROWS:STEP,+next.more||0),back:null,from:name};draw();
      },
      reset(){input=null;state=null;X=null;T=null;root.innerHTML=''},
      figures:()=>!input?null:{name:state.name,unit:state.unit,order:state.order,least:state.least,sort:state.sort,rev:state.rev,more:state.more,
        names:X.names.length,rows:T?Math.min(state.more,T.rows.length):0,
        ...(T&&T.kind==='one'?{places:T.a.n,verses:T.a.vi.length,chapters:T.a.ch.size,companions:T.rows.length}:{})},
      // The whole list for a download: the names, or the names that stand with the chosen one.
      table(){
        if(!T)return [];
        if(T.kind==='list')return [['Name','Places','Verses','Chapters','First place','Last place'],...T.rows.map(e=>[e.shown,e.n,e.vi.length,e.ch.size,ref(e.first),ref(e.last)])];
        const u=shared(state.unit);
        return [['Name','Together with '+T.a.shown+' ('+u+'s)','Its '+u+'s','Score'],[T.a.shown,'',T.G.size,''],...T.rows.map(r=>[r.name.shown,r.n,r.of,two(r.score)])];
      }
    };
  }
  return Object.assign(make,{index,together,ordered,pairHits,sharedChapters,UNITS,ORDERS,LEASTS,SORTS,STEP,ROWS,DARK});
})();
if(typeof module!=='undefined')module.exports=makeNames;
