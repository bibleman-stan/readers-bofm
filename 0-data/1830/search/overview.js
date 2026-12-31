'use strict';
// "At a glance": the first view of a search (F210). ClAM, 2026-12-30.
// It draws only counts that the engine already makes, and every mark leads to the verses behind it.
// The page gives three ways on: run(query, book) starts a search, narrow(condition) adds a condition to the
// present one, and lines(hits, label) shows the concordance lines of some of the present hits.
// makeOverview.counts({verses,hits}) gives the figures without drawing; makeOverview.roles names the relations in plain words.
const makeOverview=(()=>{
  const fold=x=>x.toLowerCase().replace(/[‘’]/g,"'");
  // What a relation means for the word that carries it, in plain words. The label of the trees stands beside it.
  const roles={nsubj:'subject','nsubj:pass':'subject of a passive',obj:'object',iobj:'indirect object',
    obl:'in a phrase beside a verb','obl:agent':'doer named beside a passive','obl:unmarked':'bare phrase beside a verb',
    nmod:'attached to another noun','nmod:poss':'possessor',amod:'describing a noun',advmod:'modifying a verb or adjective',
    root:'main word of its sentence',conj:'joined to a word before it',advcl:'heading an adverbial clause',
    'acl:relcl':'heading a relative clause',acl:'heading a clause on a noun',ccomp:'heading a clause that is an object',
    xcomp:'heading an open clause',csubj:'heading a clause that is a subject',appos:'renaming the word before it',
    vocative:'address',compound:'part of a compound',det:'determiner',case:'preposition',mark:'opening a clause',
    cc:'joining word',aux:'helping verb','aux:pass':'helping verb of a passive',cop:'linking verb',
    parataxis:'set beside the sentence',discourse:'call or exclamation',nummod:'number',expl:'filler subject',
    fixed:'part of a fixed phrase',flat:'part of a name',dep:'unclear link',orphan:'left after an omitted verb',
    'advcl:relcl':'heading an adverbial relative clause','nsubj:outer':'outer subject','csubj:pass':'clause as passive subject',
    'det:predet':'word before a determiner','cc:preconj':'first of two joining words',dislocated:'set in front',
    'compound:prt':'particle of a verb',list:'item of a list',goeswith:'part of a split word',reparandum:'corrected word'};
  const short=name=>name.replace('Words of Mormon','W of M').replace('Nephi','Ne').replace('Helaman','Hel').replace('Mosiah','Mos')
    .replace('Mormon','Morm').replace('Moroni','Moro').replace('Jacob','Jac');
  const chapterOf=v=>v.ref.split(':')[0];
  // The text as a line of printed words: where each book and chapter begins.
  function layout(verses){
    const books=[],chapters=[],of=new Map();let words=0;
    for(const v of verses){
      let b=books.at(-1);
      if(!b||b.name!==v.book){b={name:v.book,start:words,words:0,count:0};books.push(b)}
      let c=chapters.at(-1);const ch=chapterOf(v);
      if(!c||c.book!==v.book||c.ch!==ch){c={book:v.book,ch,start:words,words:0,hits:[]};chapters.push(c)}
      of.set(v,c);words+=v.words.length;b.words+=v.words.length;c.words+=v.words.length;
    }
    return {books,chapters,words,of};
  }
  const top=(map,n,min=1)=>[...map].filter(x=>x[1]>=min).sort((a,b)=>b[1]-a[1]||String(a[0]).localeCompare(String(b[0]),'en')).slice(0,n);
  const bump=(map,key,hit)=>{let e=map.get(key);if(!e)map.set(key,e=[]);e.push(hit)};
  // The counting, apart from the drawing: for a whole result here, and for one word in the word panel.
  function counts({verses,hits,query,scope}){
    const L=layout(verses),d=Concordance.dispersion(verses,hits);
    const byName=new Map(L.books.map(b=>[b.name,b]));
    hits.forEach(h=>{L.of.get(h.v).hits.push(h);byName.get(h.v.book).count++});
    const forms=new Map(),before=new Map(),after=new Map(),rel=new Map(),heads=new Map(),deps=new Map();
    for(const h of hits){
      const {v,t,last}=h;
      bump(forms,fold(h.display?.form??t.form),h);
      const l=v.words[t.w-1],r=v.words[last+1];
      if(l)bump(before,fold(l.form),h);if(r)bump(after,fold(r.form),h);
      bump(rel,t.rel,h);
      if(t.parent)bump(heads,t.parent.lemma.toLowerCase()+'\t'+t.rel,h);
      for(const k of t.kids)if(GrammarProfile.labels.has(k.rel)||k.rel==='amod'||k.rel==='nmod:poss')bump(deps,k.rel+'\t'+k.lemma.toLowerCase(),h);
    }
    const size=m=>new Map([...m].map(([k,a])=>[k,a.length]));
    const freq=new Map();
    for(const v of verses)for(const w of v.words){const x=fold(w.form);freq.set(x,1+(freq.get(x)||0))}
    const near=[...Concordance.neighbors(hits,5)].filter(x=>x[1]>=3)
      .map(([w,n])=>[w,n,Concordance.logDice(n,hits.length,freq.get(w))]).sort((a,b)=>b[2]-a[2]||b[1]-a[1]).slice(0,8);
    let groups=[];
    try{groups=Concordance.groups(hits,3,null).filter(g=>g[2]>=2).slice(0,6)}catch{}
    const dense=L.chapters.filter(c=>c.hits.length>=Math.min(3,Math.max(1,hits.length)))
      .sort((a,b)=>b.hits.length/b.words-a.hits.length/a.words||b.hits.length-a.hits.length).slice(0,6);
    return {spread:d.dpNorm,L,d,query,scope,hits,verses,forms,before,after,rel,heads,deps,near,groups,dense,size,
      verseCount:new Set(hits.map(h=>h.v)).size,single:L.books.length===1};
  }
  function make({root,esc,fmt,run,narrow,lines}){
  let state=null;
  // The strip: the whole text from left to right, one mark for each hit.
  function strip(s){
    const {L,d,hits,single}=s,W=1000,H=64,x=p=>p/L.words*W;
    const units=single?L.chapters.map(c=>({name:c.ch,start:c.start,words:c.words})):L.books.map(b=>({name:b.name,start:b.start,words:b.words}));
    let out='<svg class="strip" viewBox="0 0 '+W+' '+(H+18)+'" preserveAspectRatio="none" role="img" aria-label="Where the hits stand, from the first verse to the last">';
    units.forEach((u,i)=>{out+='<rect class="seg'+(i%2?' odd':'')+'" x="'+x(u.start).toFixed(2)+'" y="0" width="'+Math.max(.3,x(u.words)).toFixed(2)+'" height="'+H+'"/>'});
    if(hits.length<=6000){
      const o=hits.length>1500?.35:hits.length>300?.55:.9;
      out+='<g class="ticks" opacity="'+o+'">';
      for(const p of d.positions)out+='<rect x="'+(x(p)-.45).toFixed(2)+'" y="4" width=".9" height="'+(H-8)+'"/>';
      out+='</g>';
    }else{                                 // too many for single marks: how many fall in each of 250 equal stretches
      const n=250,bins=new Array(n).fill(0);for(const p of d.positions)bins[Math.min(n-1,Math.floor(p/L.words*n))]++;
      const max=Math.max(...bins);
      out+='<g class="ticks">';
      bins.forEach((b,i)=>{if(b)out+='<rect x="'+(i*W/n).toFixed(2)+'" y="'+(H-b/max*(H-6)).toFixed(2)+'" width="'+(W/n).toFixed(2)+'" height="'+(b/max*(H-6)).toFixed(2)+'"/>'});
      out+='</g>';
    }
    L.chapters.forEach((c,i)=>{out+='<rect class="zone" data-chapter="'+i+'" x="'+x(c.start).toFixed(2)+'" y="0" width="'+Math.max(.3,x(c.words)).toFixed(2)+'" height="'+H+'"/>'});
    out+='</svg><div class="strip-names" aria-hidden="true">';
    units.forEach(u=>{const w=u.words/L.words*100;out+='<span style="width:'+w.toFixed(3)+'%">'+(w>(single?2.2:4.2)?esc(single?u.name:short(u.name)):'')+'</span>'});
    return out+'</div>';
  }
  const bar=(n,max)=>'<span class="track"><span style="width:'+(max?n/max*100:0).toFixed(1)+'%"></span></span>';
  function list(title,note,rows,kind,empty,wrap){
    if(!rows.length)return empty?'<section class="card"><h3>'+title+'</h3><p class="note">'+empty+'</p></section>':'';
    const max=Math.max(...rows.map(r=>r.n));
    return '<section class="card"><h3>'+title+'</h3>'+(note?'<p class="note">'+note+'</p>':'')+'<div class="rows'+(wrap?' wrap':'')+'">'+
      rows.map(r=>'<button class="row" data-kind="'+kind+'" data-key="'+esc(r.key)+'"><span class="name">'+r.label+'</span>'+bar(r.n,max)+'<span class="num">'+(r.show??fmt(r.n))+'</span></button>').join('')+'</div></section>';
  }
  function draw(s){
    const {L,hits,single}=s,n=hits.length;
    if(!n){root.innerHTML='<p class="note">Nothing was found, so there is nothing to draw.</p>';return}
    const present=L.books.filter(b=>b.count),absent=L.books.filter(b=>!b.count);
    const rate=b=>b.words?1000*b.count/b.words:0;
    // A book is named as the one where the hits are most frequent only if it has at least five of them: two hits in a
    // short book give a high rate that means little. The limit is our choice, and the line says so.
    const best=present.filter(b=>b.count>=5).sort((a,b)=>rate(b)-rate(a))[0];
    // The first line says what the count above the views does not: how the hits are spread (CodAM).
    let lead,second='';
    if(single){
      const with_=L.chapters.filter(c=>c.hits.length),top=s.dense[0]||[...with_].sort((a,b)=>b.hits.length-a.hits.length)[0];
      lead='Found in <strong>'+with_.length+'</strong> of '+L.chapters.length+' chapters of '+esc(L.books[0].name)+(with_.length>1?', most often for its length in <strong>chapter '+esc(top.ch)+'</strong>':'');
      if(with_.length>1)second=fmt(top.hits.length)+' of the '+fmt(n)+' hits stand in chapter '+esc(top.ch)+': '+(1000*top.hits.length/top.words).toFixed(1)+' in every 1,000 words, against '+(1000*n/L.words).toFixed(1)+' in the whole book.';
    }else if(present.length===1)lead='Found in one book only: <strong>'+esc(present[0].name)+'</strong>';
    else{
      lead='Found in <strong>'+present.length+'</strong> of '+L.books.length+' books'+(best?', most often for its length in <strong>'+esc(best.name)+'</strong>':'');
      second=(best?rate(best).toFixed(2)+' in every 1,000 words of '+esc(best.name)+', against '+(1000*n/L.words).toFixed(2)+' in the whole text (books with fewer than five hits are not considered for this). ':'')+
        (absent.length?'Not found in '+(absent.length<=4?absent.map(b=>esc(b.name)).join(', '):absent.length+' books')+'.':'');
    }
    const where='<section class="card wide"><h3>Where it stands</h3><p class="note">'+(single?esc(L.books[0].name)+', chapter by chapter':'The whole text from 1 Nephi to Moroni')+', left to right. Each mark is one hit'+(n>6000?' (drawn as heights: there are too many for single marks)':'')+'. Point at a place to see the chapter; select it to read its lines.</p>'+
      strip(s)+'<p class="strip-say" aria-live="polite">&nbsp;</p></section>';
    const maxRate=Math.max(...L.books.map(rate));
    const books=single?'':'<section class="card"><h3>By book</h3><p class="note">Hits in every 1,000 words, so that long and short books can be compared. Select a book to search in it alone.</p><div class="rows">'+
      L.books.map(b=>'<button class="row" data-kind="book" data-key="'+esc(b.name)+'"><span class="name">'+esc(b.name)+'</span>'+bar(rate(b),maxRate)+'<span class="num">'+fmt(b.count)+' · '+rate(b).toFixed(2)+'</span></button>').join('')+'</div>'+
      (s.spread===null?'':'<p class="note measure">Spread over the books: <strong>'+s.spread.toFixed(2)+'</strong> on a scale from 0 (each book has the share its length would give it) to 1 (all in the shortest book). No line on that scale divides even from uneven. <small>DP: Gries 2008, p.415; scaled as in Lijffijt and Gries 2012, p.148.</small></p>')+'</section>';
    const dense=list('Chapters where it is thickest','Hits for the length of the chapter. Chapters with fewer than three hits are left out; that limit is our choice.',
      s.dense.map(c=>({key:L.chapters.indexOf(c),label:esc((single?'Chapter':c.book)+' '+c.ch),n:1000*c.hits.length/c.words,show:fmt(c.hits.length)+' · '+(1000*c.hits.length/c.words).toFixed(1)})),'chapter');
    const forms=s.forms.size>1?list('Forms found','',top(s.size(s.forms),8).map(([k,c])=>({key:k,label:esc(k),n:c})),'form'):'';
    const phrase=hits.some(h=>h.last>h.t.w);
    const side=(title,m,kind)=>list(title,'',top(s.size(m),6,2).map(([k,c])=>({key:k,label:esc(k),n:c})),kind);
    const near=list('Keeps company with','Words found within five words of it at least three times, ranked by how often the two occur together relative to how often each occurs (logDice, Rychlý 2008, p.9). The window of five and the limit of three are our choices. The bar and the first number count the pairs; the second number is the score.',
      s.near.map(([w,c,score])=>({key:w,label:esc(w),n:c,show:fmt(c)+' · '+score.toFixed(1)})),'near');
    const groups=list('Recurring wording','Three words in a row that hold the hit, found at least twice.',s.groups.map(g=>({key:g[0],label:esc(g[0]),n:g[2]})),'group');
    const rel=list('Its part in the sentence','What the '+(phrase?'first word of the hit':'word')+' is in its sentence, by the trees. The label of the trees is in brackets.',
      top(s.size(s.rel),6).map(([k,c])=>({key:k,label:esc(roles[k]||k)+' <small>['+esc(k)+']</small>',n:c,show:fmt(c)+' · '+Math.round(100*c/n)+'%'})),'rel','',true);
    const heads=list('The words it depends on','The word above it in the tree, with the link between them.',
      top(s.size(s.heads),6,2).map(([k,c])=>{const [lemma,r]=k.split('\t');return {key:k,label:esc(lemma)+' <small>'+esc(roles[r]||r)+'</small>',n:c}}),'head','',true);
    const deps=list('What depends on it','Subjects, objects, describing words and phrases directly under it.',
      top(s.size(s.deps),6,2).map(([k,c])=>{const [r,lemma]=k.split('\t');return {key:k,label:esc(lemma)+' <small>'+esc(roles[r]||r)+'</small>',n:c}}),'dep','',true);
    root.innerHTML='<p class="lead">'+lead+'.</p>'+(second?'<p class="second">'+second+'</p>':'')+
      '<div class="glance flow">'+where+books+dense+forms+side('The word just before',s.before,'before')+side('The word just after',s.after,'after')+near+groups+rel+heads+deps+'</div>'+
      '<p class="note foot">These are counts of what the search found, drawn. They follow the printed words and the trees; a parsing error is counted like any other hit, and a count does not show a cause. Accuracy of the trees on this text has not been measured.</p>';
  }
  root.addEventListener('click',e=>{
    if(!state)return;
    const zone=e.target.closest?.('.zone'),b=e.target.closest?.('button.row'),s=state;
    if(zone){const c=s.L.chapters[+zone.dataset.chapter];if(c.hits.length)lines(c.hits,c.book+' '+c.ch);return}
    if(!b)return;
    const k=b.dataset.key,kind=b.dataset.kind;
    if(kind==='book')return run(s.query,k);
    if(kind==='chapter'){const c=s.L.chapters[+k];return lines(c.hits,c.book+' '+c.ch)}
    if(kind==='group')return lines(Concordance.groups(s.hits,3,null,k),k);
    const pick={form:[s.forms,'the form '+k],before:[s.before,k+' just before'],after:[s.after,k+' just after'],
      rel:[s.rel,roles[k]||k],head:[s.heads,'under '+k.split('\t')[0]],dep:[s.deps,'with '+k.split('\t')[1]]}[kind];
    if(pick)return lines(pick[0].get(k),pick[1]);
    if(kind==='near')return narrow('near5('+k+')');
  });
  root.addEventListener('pointermove',e=>{
    const zone=e.target.closest?.('.zone'),say=root.querySelector('.strip-say');if(!say||!state)return;
    if(!zone){say.innerHTML='&nbsp;';return}
    const c=state.L.chapters[+zone.dataset.chapter],n=c.hits.length;
    say.textContent=c.book+' '+c.ch+' · '+(n?fmt(n)+(n===1?' hit':' hits')+' · select to read':'no hits');
  });
  return {
    show(input){state=counts(input);draw(state);return state},
    reset(){state=null;root.replaceChildren()},
    // For a test or an export: the figures behind the pictures.
    figures:()=>state&&{hits:state.hits.length,verses:state.verseCount,range:state.d.range,dp:state.d.dp,spread:state.spread,
      books:state.L.books.map(b=>[b.name,b.count,b.words]),near:state.near,forms:top(state.size(state.forms),8)}
  };
  }
  return Object.assign(make,{counts,roles,top});
})();
if(typeof module!=='undefined')module.exports=makeOverview;
