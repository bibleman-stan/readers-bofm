'use strict';
// "Fill the gap": a wording with one or more open places, and every word that the text puts there (F210). ClAM, 2026-12-31.
// A reader types "the _ of the Lord"
// and sees every word that stands in the open place, the commonest first, each opening its lines. No search language
// is needed: an underscore is the open place.
// The idea of a phrase with an open slot and a list of what fills it is an old one in concordance programs (AntConc 4's
// N-Gram tool has open slots and a view of a slot's variants; its help file was read for the scout report). Every step
// below is ours:
//  - the wording is looked for among the printed words of one verse, one after another; capitals and the marks between
//    words are ignored, and it does not run from one verse into the next;
//  - an open place holds exactly one printed word (a word joined by a hyphen is one word);
//  - an open place may ask for a word class ("_noun"): the class that the parse gives the word in that place;
//  - forms of a word are counted together only when the reader asks, by the dictionary form that the parse gives;
//  - two wordings side by side ("the _ of the Lord" beside "the _ of God"): the words that stand in both open places,
//    and those that stand in one only, by plain counts;
//  - wordings that come back often with a different word in the open place: every run of 3 to 5 printed words inside
//    a verse with one inner word left open and none of the marks . ? ! : ; between its words, kept when it stands in
//    at least 20 places with at least 5 different words in the open place, one of its fixed words is tagged as a
//    noun, name, verb, adjective, adverb or number in more than half of all its places in the text, and the open word
//    is so tagged in more than half of the wording's places; a word that the parse ties to another as a case or mark
//    word ("according" in "according to") does not count as such a word. A wording is left out when one that is a
//    word longer at an end has at least four fifths of its places; of those that remain, one is left out when it is a
//    word longer at an end than another that remains. The most varied come first.
// After the first reading by CodWiki and ClWiki (2026-12-31): a box leaves out the places where one of the marks
// . ? ! : ; stands between the words, and the number of such places is always said; side by side the forms of a word
// are counted together unless the reader says no; "not" stays in the dictionary form of "cannot"; a table by book.
// Sources for the idea, by name and page: Wray 2002, p. 58, quoting Nattinger and DeCarrico 1992, pp. 12-13 ("the
// lexical phrase frame if I were ____"; read on the page); Biber and others 1999, pp. 990 and 992 (unbroken runs,
// "lexical bundles"; ClWiki's reading), a neighbour and not our rule.
// The list of wordings offered takes most of a second to count on a slow phone, so a build counts it once
// (blank-build.cjs writes blank-data.js with offeredData) and the page hands it over on request (the `offered`
// option). The view takes the file only when it was counted with the same two floors from a text of as many verses
// and printed words; else, and when the file cannot be read, it counts here as before.
const makeBlank=(()=>{
  const fold=x=>String(x).toLowerCase().replace(/[‘’]/g,"'");
  // A word as it is matched, typed or printed: capitals folded, the marks around it dropped; an "&" before it stays
  // ("&c." is "&c"), and so does an apostrophe after a final s ("fathers'").
  const bare=x=>{let w=fold(x).replace(/^[^\p{L}\p{N}&]+/u,'').replace(/[^\p{L}\p{N}']+$/u,'');if(/'$/.test(w)&&!/s'$/.test(w))w=w.replace(/'+$/,'');return w};
  const MOST=8,STEP=25,LEAST=20,KINDS=5,LONG=5,COVER=0.8,SHOWN=30,TOP=3;
  // the marks that a reader may ask not to have inside a wording, and the relations of a word that only ties another in
  const STOPS=/[.?!:;]/,MARKS='. ? ! : ;',TIED=new Set(['case','mark']),FEW=10;   // FEW: under so many places in a book no share is given
  const START={frame:'the _ of the Lord',other:'the _ of God'};   // drawn when the view is opened with nothing asked
  // word classes an open place may ask for: [name typed after the underscore, words for the page, classes of the parse]
  const CLASSES=[['','any word',null],['noun','a noun',['NOUN']],['name','a name',['PROPN']],['verb','a verb',['VERB']],['adj','an adjective',['ADJ']],['adv','an adverb',['ADV']],['num','a number',['NUM']],['pron','a pronoun',['PRON']]];
  const ALIAS={noun:'noun',nouns:'noun',name:'name',names:'name',verb:'verb',verbs:'verb',adj:'adj',adjective:'adj',adjectives:'adj',adv:'adv',adverb:'adv',adverbs:'adv',num:'num',number:'num',numbers:'num',pron:'pron',pronoun:'pron',pronouns:'pron'};
  const CONTENT=new Set(['NOUN','PROPN','VERB','ADJ','ADV','NUM']);
  const isContent=t=>!!t&&CONTENT.has(t.pos)&&!TIED.has(t.rel);
  const ORDERS=[['count','Most places first'],['abc','A to Z'],['books','In most books first'],['text','As they first come in the text']];
  const EXAMPLES=['the _ of the Lord','_ of heart','great and _','O ye _','wars and _','exceeding _adj','the land of _name'];
  const classOf=c=>CLASSES.find(x=>x[0]===c)||CLASSES[0];

  // What was typed, read as fixed words and open places. An open place is an underscore (or several), a star or
  // three dots, with a word class after it if wanted: "_noun". cls is the class of an open place that names none.
  function read(typed,cls=''){
    const pieces=String(typed==null?'':typed).trim().split(/\s+/).filter(Boolean),parts=[],as=[];
    const done=error=>({parts,as,error,text:parts.map(p=>p.open?'_'+p.cls:p.word).join(' '),opens:parts.filter(p=>p.open).length});
    for(const p of pieces){
      const m=/^["'“‘(\[]*(?:_+|\*|…|\.{3})([a-z]*)[.,;:!?"'”’)\]]*$/i.exec(p);   // marks around the sign are dropped as around a word
      if(m){
        const name=m[1]?ALIAS[m[1].toLowerCase()]:(classOf(cls)[0]);
        if(m[1]&&!name)return done('The word class “'+m[1]+'” is not known. These are: noun, name, verb, adj, adv, num, pron.');
        parts.push({open:true,cls:name||''});as.push('');continue;
      }
      // the marks around a typed word are dropped; an apostrophe after a final s stays ("fathers'")
      const w=bare(p);
      if(w){parts.push({word:w});as.push(p.replace(/^[^\p{L}\p{N}&]+/u,'').slice(0,w.length))}
    }
    if(!parts.length)return done('');
    if(parts.length>MOST)return done('A wording of at most '+MOST+' words and open places is read; this one has '+parts.length+'.');
    if(!parts.some(p=>p.open))return done('Put an underscore where the open place is, as in “the _ of the Lord”.');
    if(!parts.some(p=>!p.open))return done('Give at least one word beside the open place.');
    return done('');
  }
  // The wording as the page shows it: the fixed words with the capitals that were typed, three underscores for an
  // open place, with its class in brackets.
  const shown=frame=>frame.parts.map((p,k)=>p.open?'___'+(p.cls?' ('+classOf(p.cls)[1].replace(/^an? /,'')+')':''):(frame.as&&frame.as[k])||p.word).join(' ');

  // The printed words of every verse, read once: folded spelling, the first token that is no mark, and all such tokens.
  const kept=new WeakMap();
  function index(verses){
    let ix=kept.get(verses);if(ix)return ix;
    const books=[],seen=new Set(),V=[];
    for(const v of verses){
      if(!seen.has(v.book)){seen.add(v.book);books.push(v.book)}
      const n=v.words.length,first=new Array(n).fill(null),toks=Array.from({length:n},()=>[]);
      for(const t of v.tokens){if(t.pos==='PUNCT'||!(t.w>=0&&t.w<n))continue;toks[t.w].push(t);if(!first[t.w])first[t.w]=t}
      V.push({f:v.words.map(w=>bare(w.form)||fold(w.form)),first,toks,gap:v.words.map((w,k)=>k+1<n&&STOPS.test(v.text.slice(w.end,v.words[k+1].start)))});
    }
    kept.set(verses,ix={books,V});return ix;
  }
  // The dictionary form of a printed word: the dictionary forms of its tokens joined by a hyphen ("sabbath-day"); a
  // particle beside another token is left out (a possessive 's), but "not" stays ("cannot" is "can-not"). A word with no token keeps its spelling.
  function lemmaOf(w,k){
    const ts=w.toks[k];if(!ts.length)return w.f[k];
    const some=ts.length>1?ts.filter(t=>t.pos!=='PART'||fold(t.lemma||t.form)==='not'):ts,use=some.length?some:ts;
    return use.map(t=>fold(t.lemma||t.form).replace(/^-+|-+$/g,'')).join('-');
  }
  const printedWord=(v,k)=>v.text.slice(v.words[k].start,v.words[k].end);

  // Every place of the wording, gathered by what stands in the open places.
  // by: 'form' (the printed word, capitals ignored) or 'lemma' (the dictionary form). stops: leave out the places with
  // one of the marks . ? ! : ; between the words; crossing is their number either way.
  function fill(verses,frame,{by='form',stops=false}={}){
    const ix=index(verses),P=frame.parts,n=P.length,rows=new Map();let places=0,crossing=0;
    const want=P.map(p=>p.open?classOf(p.cls)[2]:null);
    for(let i=0;i<verses.length;i++){
      const w=ix.V[i],f=w.f;
      scan:for(let a=0;a+n<=f.length;a++){
        for(let k=0;k<n;k++){
          if(P[k].open){if(want[k]&&!(w.first[a+k]&&want[k].includes(w.first[a+k].pos)))continue scan}
          else if(f[a+k]!==P[k].word)continue scan;
        }
        // a place with one of the marks . ? ! : ; between its words is counted apart, and left out when asked
        let cross=false;for(let k=0;k+1<n;k++)if(w.gap[a+k]){cross=true;break}
        if(cross){crossing++;if(stops)continue}
        const fills=[];for(let k=0;k<n;k++)if(P[k].open)fills.push(by==='lemma'?lemmaOf(w,a+k):f[a+k]);
        const key=fills.join('\u0001');let r=rows.get(key);
        if(!r)rows.set(key,r={key,fills,n:0,at:[],books:new Map(),first:places});
        places++;r.n++;r.at.push([i,a]);const b=verses[i].book;r.books.set(b,1+(r.books.get(b)||0));
      }
    }
    const list=[...rows.values()];let H=0;
    for(const r of list){const p=r.n/places;H-=p*Math.log2(p)}
    const kinds=list.length,most=kinds>1?Math.log2(kinds):0;
    return {frame,by,stops,crossing,places,kinds,once:list.filter(r=>r.n===1).length,rows:list,entropy:H,most,even:most?H/most:null,ttr:places?kinds/places:null,books:ix.books,size:n};
  }
  // A row as the page prints it: the wording as it is most often printed in the row's places (the first among equals),
  // word by word; and for each open place every spelling that stands there, in the order of the text.
  function wording(verses,F,r){
    const n=F.size,seen=new Map();let best=null;
    const opens=[];F.frame.parts.forEach((p,k)=>{if(p.open)opens.push(k)});
    const forms=opens.map(()=>new Map());
    for(const [i,a] of r.at){
      const v=verses[i],words=[];for(let k=0;k<n;k++)words.push(printedWord(v,a+k));
      const id=words.join(' ');let e=seen.get(id);if(!e)seen.set(id,e={words,n:0,first:seen.size});e.n++;
      if(!best||e.n>best.n||(e.n===best.n&&e.first<best.first))best=e;
      opens.forEach((k,j)=>{const f=fold(words[k]);if(!forms[j].has(f))forms[j].set(f,words[k])});
    }
    return {words:best.words,opens,forms:forms.map(m=>[...m.values()])};
  }
  const hits=(verses,F,r)=>{const ix=index(verses);return r.at.map(([i,a])=>{const v=verses[i],t=ix.V[i].first[a]||v.tokens.find(t=>t.w===a)||v.tokens[0];return {v,t,last:a+F.size-1,display:t,linked:[]}})};
  const sorted=(F,order)=>{
    const rows=F.rows.slice(),abc=(a,b)=>a.key<b.key?-1:a.key>b.key?1:0;
    if(order==='abc')return rows.sort(abc);
    if(order==='books')return rows.sort((a,b)=>b.books.size-a.books.size||b.n-a.n||a.first-b.first);
    if(order==='text')return rows.sort((a,b)=>a.first-b.first);
    return rows.sort((a,b)=>b.n-a.n||a.first-b.first);
  };

  // Two results of fill() with as many open places, side by side: what stands in both, and in one only. In both, the
  // rows with most places in the two together come first; in the others, the rows with most places; then A to Z.
  function versus(A,B){
    const rows=new Map();
    for(const r of A.rows)rows.set(r.key,{key:r.key,a:r,b:null});
    for(const r of B.rows){const e=rows.get(r.key);if(e)e.b=r;else rows.set(r.key,{key:r.key,a:null,b:r})}
    const all=[...rows.values()],by=f=>(p,q)=>f(q)-f(p)||(p.key<q.key?-1:p.key>q.key?1:0);
    return {both:all.filter(e=>e.a&&e.b).sort(by(e=>e.a.n+e.b.n)),onlyA:all.filter(e=>!e.b).sort(by(e=>e.a.n)),onlyB:all.filter(e=>!e.a).sort(by(e=>e.b.n))};
  }

  // Wordings with one open place that the text is fond of (the rule is at the head of this file).
  const framesKept=new WeakMap();
  function frames(verses,{least=LEAST,kinds=KINDS}={}){
    const memo=framesKept.get(verses),id0=least+' '+kinds;if(memo&&memo.id===id0)return memo.list;
    const ix=index(verses),id=new Map(),name=[],as=[];
    const S=ix.V.map((w,i)=>w.f.map((x,k)=>{let c=id.get(x);if(c===undefined){id.set(x,c=name.length);name.push(x);as.push(new Map())}const p=printedWord(verses[i],k),m=as[c];m.set(p,1+(m.get(p)||0));return c}));
    const tot=new Int32Array(name.length),con=new Int32Array(name.length);
    ix.V.forEach((w,i)=>w.first.forEach((t,k)=>{const c=S[i][k];tot[c]++;if(isContent(t))con[c]++}));
    const content=c=>con[c]*2>tot[c];
    // word groups of 1, 2 and 3 words that stand in at least `least` places, found length by length
    const G=[null,null,new Map(),new Map()];
    for(const s of S)for(let j=0;j+1<s.length;j++)if(tot[s[j]]>=least&&tot[s[j+1]]>=least){const k=s[j]+','+s[j+1];G[2].set(k,1+(G[2].get(k)||0))}
    for(const [k,c] of G[2])if(c<least)G[2].delete(k);
    for(const s of S)for(let j=0;j+2<s.length;j++){const p=s[j]+','+s[j+1],q=s[j+1]+','+s[j+2];if(G[2].has(p)&&G[2].has(q)){const k=p+','+s[j+2];G[3].set(k,1+(G[3].get(k)||0))}}
    for(const [k,c] of G[3])if(c<least)G[3].delete(k);
    // the group of a words that begins at j, when it is a frequent one
    const gram=(s,j,a)=>{if(j<0||j+a>s.length)return null;if(a===1)return tot[s[j]]>=least?''+s[j]:null;const k=a===2?s[j]+','+s[j+1]:s[j]+','+s[j+1]+','+s[j+2];return G[a].has(k)?k:null};
    const shapes=[];for(let a=1;a<=3;a++)for(let b=1;b<=3;b++)if(a+b<=LONG-1)shapes.push([a,b]);
    // a place counts only when none of the marks . ? ! : ; stands between its words
    const each=f=>{S.forEach((s,i)=>{const g=ix.V[i].gap;for(let j=1;j+1<s.length;j++)for(const [a,b] of shapes){
      const L=gram(s,j-a,a);if(L===null)continue;const R=gram(s,j+1,b);if(R===null)continue;
      let cross=false;for(let q=j-a;q<j+b;q++)if(g[q]){cross=true;break}
      if(!cross)f(L+'|'+R,s[j],i,j)}})};
    const count=new Map();each(k=>count.set(k,1+(count.get(k)||0)));
    const cand=new Map();
    for(const [k,c] of count){
      if(c<least)continue;
      const [L,R]=k.split('|').map(x=>x.split(',').map(Number));
      if(![...L,...R].some(content))continue;
      cand.set(k,{key:k,L,R,places:c,full:0,fill:new Map(),as:new Map()});
    }
    each((k,x,i,j)=>{const c=cand.get(k);if(!c)return;c.fill.set(x,1+(c.fill.get(x)||0));const t=ix.V[i].first[j];if(isContent(t))c.full++;
      let m=c.as.get(x);if(!m)c.as.set(x,m=new Map());const p=printedWord(verses[i],j);m.set(p,1+(m.get(p)||0))});
    // an open word is shown as the wording's own places most often print it ("Son" in "the ___ of God")
    const within=(c,x)=>[...c.as.get(x)].sort((a,b)=>b[1]-a[1]||(a[0]<b[0]?-1:1))[0][0];
    for(const [k,c] of cand)if(c.fill.size<kinds||c.full*2<=c.places)cand.delete(k);
    // A wording is left out when one that is a word longer at an end has at least four fifths of its places; of those
    // that remain, one is left out when it is a word longer at an end than another that remains.
    const shorterOf=c=>{const out=[];if(c.L.length>1)out.push(c.L.slice(1).join(',')+'|'+c.R.join(','));if(c.R.length>1)out.push(c.L.join(',')+'|'+c.R.slice(0,-1).join(','));return out};
    const taken=new Set();
    for(const c of cand.values())for(const k of shorterOf(c)){const p=cand.get(k);if(p&&c.places>=COVER*p.places)taken.add(k)}
    const hidden=new Set(taken);
    for(const c of cand.values())if(!taken.has(c.key)&&shorterOf(c).some(k=>cand.has(k)&&!taken.has(k)))hidden.add(c.key);
    const pr=c=>[...as[c]].sort((a,b)=>b[1]-a[1]||(a[0]<b[0]?-1:1))[0][0];
    const list=[...cand.values()].filter(c=>!hidden.has(c.key)).map(c=>({
      text:[...c.L.map(x=>name[x]),'_',...c.R.map(x=>name[x])].join(' '),
      shown:[...c.L.map(pr),'___',...c.R.map(pr)].join(' '),
      places:c.places,kinds:c.fill.size,
      top:[...c.fill].sort((a,b)=>b[1]-a[1]||(name[a[0]]<name[b[0]]?-1:1)).slice(0,TOP).map(([x,n])=>[within(c,x),n])
    })).sort((a,b)=>b.kinds-a.kinds||b.places-a.places||(a.text<b.text?-1:1));
    framesKept.set(verses,{id:id0,list});return list;
  }

  // The offered wordings as a build keeps them, and the list out of such a file: null when it was counted with other
  // floors or from another text.
  const size=verses=>index(verses).V.reduce((a,w)=>a+w.f.length,0);
  function offeredData(verses){return {least:LEAST,kinds:KINDS,verses:verses.length,words:size(verses),list:frames(verses)}}
  function readOffered(data,verses){
    if(!data||data.least!==LEAST||data.kinds!==KINDS||!Array.isArray(data.list)||data.verses!==verses.length||data.words!==size(verses))return null;
    return data.list.every(f=>f&&typeof f.text==='string'&&typeof f.shown==='string'&&Number.isInteger(f.places)&&Number.isInteger(f.kinds)&&Array.isArray(f.top))?data.list:null;
  }

  // The view. show({verses,all,frame,cls,by,order,more,found}): verses is the part searched, all the whole text
  // (verses when left out). The page gives lines(hits,label). figures() is what the address of the page keeps.
  // offered: the page's way to the build's list, a function that gives the content of blank-data.js or a promise of it.
  // The list that a way to the file (an `offered` function) has given for a text. A view that is made again with the
  // same function on the same text has the list at once: it does not ask again and does not draw twice.
  const settled=new WeakMap();
  function make({root,esc,fmt,lines,offered=null}){
    let input=null,state=null,made=null,opens=[],pending=null;
    // The wordings offered for a text: the build's list when the page can give it, else counted here. While the
    // file is read the list is null and the page says that it is reading; the view draws again when it has come.
    const given=new WeakMap();
    function offeredList(){
      const {all}=input;let g=given.get(all);
      if(g===undefined){
        const had=offered?settled.get(offered)?.get(all):null;
        if(had)given.set(all,g=had);
        else if(!offered)given.set(all,g=frames(all));
        else{
          g=pending=Promise.resolve().then(offered).then(d=>readOffered(d,all)).catch(()=>null).then(list=>{
            given.set(all,list||frames(all));
            if(!settled.has(offered))settled.set(offered,new WeakMap());settled.get(offered).set(all,given.get(all));
            if(!input||input.all!==all||!state.found)return;
            draw();const a=typeof document!=='undefined'?document.activeElement:null;
            if(!a||a===document.body||root.contains?.(a))root.querySelector?.('.bl-frame')?.focus();
          });
          given.set(all,g);
        }
      }
      return Array.isArray(g)?g:null;
    }
    const keep=(h,label)=>opens.push({hits:h,label})-1;
    const count=(n,one,many)=>fmt(n)+' '+(n===1?one:many);
    const quote=s=>'“'+esc(s)+'”';
    function compute(){
      const {verses,all}=input,frame=read(state.frame,state.cls),typed=state.other.trim()?read(state.other,state.cls):null;
      // a second wording is set beside the first when it reads and has as many open places
      const pair=!!typed&&!typed.error&&typed.parts.length>0&&!frame.error&&typed.opens===frame.opens;
      // forms are counted together when the reader asks, and side by side unless the reader says no: there "only in
      // the first" should mean the word and not a spelling of it
      const by=state.by||(pair?'lemma':'form');
      if(frame.error||!frame.parts.length)return made={frame,F:null,rows:[],by};
      const F=fill(verses,frame,{by,stops:state.stops}),rows=sorted(F,state.order);
      // fixed words that the whole text never prints: said when nothing is found
      let missing=[];
      if(!F.places){const has=new Set();for(const w of index(all).V)for(const x of w.f)has.add(x);missing=[...new Set(frame.parts.filter(p=>!p.open&&!has.has(p.word)).map(p=>p.word))]}
      const O=F.places?typed:null,F2=O&&pair?fill(verses,O,{by,stops:state.stops}):null;
      return made={frame,F,rows,missing,O,F2,by};
    }
    // what is said of the places with a mark between the words
    const marks=Fx=>!Fx||!Fx.crossing?'':state.stops?count(Fx.crossing,'place is','places are')+' left out, because one of the marks '+MARKS+' stands between the words.':'In '+fmt(Fx.crossing)+' of the '+fmt(Fx.places)+' places one of the marks '+MARKS+' stands between the words.';
    // The rows of the list, book by book: the places, or the part of the book's places of the wording that the word fills.
    function bookHtml(list){
      if(!state.books)return '<p class="bl-acts"><button class="ec-more" data-books="1">Show these words book by book</button></p>';
      const {verses}=input,F=made.F,tot=new Map();
      for(const r of F.rows)for(const [b,n] of r.books)tot.set(b,n+(tot.get(b)||0));
      const here=index(verses).books,books=here.filter(b=>tot.has(b)),none=here.filter(b=>!tot.has(b)),share=state.cell==='share';
      const val=(r,b)=>{const n=r.books.get(b)||0;return share?n/tot.get(b):n},pct=x=>{const r=Math.round(100*x);return x>0&&r===0?'under 1%':x<1&&r===100?'over 99%':r+'%'};   // a place is never shown as 0%, nor less than all as 100%
      const few=b=>share&&tot.get(b)<FEW;   // such a book's cells give the places, without colour
      let max=0;for(const r of list)for(const b of books)if(!few(b))max=Math.max(max,val(r,b));
      const cell=(r,W,b)=>{
        const n=r.books.get(b)||0;if(!n)return '<td></td>';
        const label='“'+W.words.join(' ')+'” in '+b+': '+count(n,'place','places'),id=keep(hits(verses,F,r).filter(h=>h.v.book===b),label);
        if(few(b))return '<td><button class="bl-cell" data-n="'+id+'" aria-label="'+esc(label)+'">'+fmt(n)+'</button></td>';
        return '<td><button class="bl-cell" data-n="'+id+'" style="background:color-mix(in srgb,var(--blue) '+Math.round(40*val(r,b)/max)+'%,transparent)" aria-label="'+esc(label+(share?', '+pct(n/tot.get(b))+' of the '+fmt(tot.get(b))+' there':''))+'">'+(share?pct(n/tot.get(b)):fmt(n))+'</button></td>';
      };
      return '<h3 class="bl-h">Book by book</h3>'+
        '<p class="bl-acts bl-switch">Show <button class="ec-book" data-cell="count" aria-pressed="'+!share+'">the places</button> <button class="ec-book" data-cell="share" aria-pressed="'+share+'">the share of the book’s places</button></p>'+
        '<div class="bl-bkwrap"><table class="bl-bk"><thead><tr><th scope="col">'+(made.frame.opens===1?'Word in the open place':'Words in the open places')+'</th>'+books.map(b=>'<th scope="col"><span>'+esc(b)+'</span></th>').join('')+'</tr></thead><tbody>'+
        '<tr><th scope="row">Places of the wording</th>'+books.map(b=>'<td class="bl-tot">'+fmt(tot.get(b))+'</td>').join('')+'</tr>'+
        list.map(r=>{const W=wording(verses,F,r);return '<tr><th scope="row">'+esc(W.opens.map((k,j)=>made.by==='lemma'&&W.forms[j].length>1?W.forms[j].join('/'):W.words[k]).join(' … '))+'</th>'+books.map(b=>cell(r,W,b)).join('')+'</tr>'}).join('')+
        '</tbody></table></div>'+
        '<p class="note">'+(share?'A cell is the part of that book’s places of the wording that the word fills. Where a book has fewer than '+FEW+' places of the wording, the cell gives the number of places instead, without colour; that floor is ours. ':'A cell is the number of places in that book. ')+'A click on a cell opens its lines. The rows are those of the list above.'+(none.length?' No place in: '+none.map(esc).join(', ')+'.':'')+'</p>';
    }
    function rowHtml(r,top,books){
      const {verses}=input,F=made.F,W=wording(verses,F,r);
      const text=W.words.map((w,k)=>{const j=W.opens.indexOf(k);return j<0?esc(w):'<mark>'+esc(made.by==='lemma'&&W.forms[j].length>1?W.forms[j].join('/'):w)+'</mark>'}).join(' ');
      const plain=W.words.join(' '),n=keep(hits(verses,F,r),'“'+plain+'”: '+count(r.n,'place','places'));
      const where=books.filter(b=>r.books.has(b)).map(b=>b+' '+fmt(r.books.get(b))).join(', ');
      return '<li class="bl-row"><button class="bl-open" data-n="'+n+'">'+text+'</button><span class="bl-n">'+fmt(r.n)+'</span>'+
        '<span class="bl-bar"><i style="width:'+(100*r.n/top).toFixed(1)+'%"></i></span>'+
        '<span class="bl-books" role="img" title="'+esc(where)+'" aria-label="In '+count(r.books.size,'book','books')+': '+esc(where)+'">'+books.map(b=>'<i'+(r.books.has(b)?' class="on"':'')+'></i>').join('')+'</span></li>';
    }
    const names=n=>n===1?['word','words']:n===2?['pair of words','pairs of words']:['set of words','sets of words'];
    // The two wordings side by side: three lists. A word opens its lines; in the middle list each number opens the lines of its wording.
    function cmpHtml(){
      const {verses}=input,{frame,F,O,F2}=made,V=versus(F,F2),n=frame.opens,what=names(n);
      const word=(Fx,r)=>{const W=wording(verses,Fx,r);return W.opens.map((k,j)=>made.by==='lemma'&&W.forms[j].length>1?W.forms[j].join('/'):W.words[k]).join(' … ')};
      const slash=x=>x.replace(/\//g,'/<wbr>');   // a row of several spellings may break after a stroke
      const label=(Fx,r)=>'“'+wording(verses,Fx,r).words.join(' ')+'”: '+count(r.n,'place','places');
      const one=(Fx,side)=>e=>{const r=e[side];return '<li class="bl-one"><button class="bl-open" data-n="'+keep(hits(verses,Fx,r),label(Fx,r))+'">'+slash(esc(word(Fx,r)))+'</button> <span class="bl-n">'+fmt(r.n)+'</span></li>'};
      const num=(Fx,r)=>'<button class="bl-num" data-n="'+keep(hits(verses,Fx,r),label(Fx,r))+'" aria-label="'+esc(label(Fx,r))+'">'+fmt(r.n)+'</button>';
      const two=e=>'<li class="bl-one"><span class="bl-w">'+slash(esc(word(F,e.a)))+'</span> '+num(F,e.a)+' <span class="bl-and">and</span> '+num(F2,e.b)+'</li>';
      const col=(title,list,f)=>'<section class="bl-col"><h3 class="bl-h">'+title+' <span class="bl-n">'+fmt(list.length)+'</span></h3>'+
        (list.length?'<ol class="bl-list">'+list.slice(0,state.more).map(f).join('')+'</ol>'+(list.length>state.more?'<p class="note">'+fmt(list.length-state.more)+' not shown</p>':''):'<p class="note">None.</p>')+'</section>';
      const longest=Math.max(V.both.length,V.onlyA.length,V.onlyB.length);
      return '<p class="bl-lead"><b>'+quote(shown(frame))+'</b> ('+count(F.places,'place','places')+') beside <b>'+quote(shown(O))+'</b> ('+count(F2.places,'place','places')+'): '+
        fmt(V.both.length)+' '+(V.both.length===1?what[0]+' stands':what[1]+' stand')+' in both open '+(n===1?'places':'sets of places')+', '+fmt(V.onlyA.length)+' only in the first, '+fmt(V.onlyB.length)+' only in the second.</p>'+
        '<div class="bl-cols">'+col('Only in the first',V.onlyA,one(F,'a'))+col('In both',V.both,two)+col('Only in the second',V.onlyB,one(F2,'b'))+'</div>'+
        (longest>state.more?'<p class="bl-acts"><button class="ec-more" data-more="1">Show '+fmt(Math.min(STEP,longest-state.more))+' more in each list</button></p>':'')+
        '<p class="note">In the middle list the first number counts the places in the first wording and the second those in the second. A click on a word or a number opens its lines. The lists count places; they do not say why a word stands with one wording and not with the other. They are about these two wordings alone: a word in one list only may stand beside the other wording’s words in a different wording of the text.'+(made.by==='lemma'?' Forms and spellings are joined only where the parse gives them one dictionary form.':'')+'</p>'+
        (F.crossing||F2.crossing?'<p class="note">Places with one of the marks '+MARKS+' between the words, '+(state.stops?'left out':'counted in')+': '+fmt(F.crossing)+' in the first wording, '+fmt(F2.crossing)+' in the second.</p>':'');
    }
    function draw(){
      opens=[];compute();
      const {frame,F,rows}=made,{verses,all}=input,part=verses!==all&&verses.length!==all.length;
      const form='<form class="bl-form"><label class="bl-label">A wording with an open place <input class="bl-in" name="frame" type="text" value="'+esc(state.frame)+'" placeholder="the _ of the Lord" autocomplete="off" autocapitalize="off" spellcheck="false"></label><button class="bl-go">Fill the gap</button></form>'+
        '<p class="note">Type an underscore where a word is left open. Every word that the text puts there is listed.</p>'+
        '<p class="bl-egs">Try: '+EXAMPLES.map(x=>'<button class="ec-book" data-eg="'+esc(x)+'">'+esc(shown(read(x)))+'</button>').join(' ')+'</p>';
      const tools='<div class="bl-tools"><label>The open place holds <select data-set="cls">'+CLASSES.map(c=>'<option value="'+c[0]+'"'+(state.cls===c[0]?' selected':'')+'>'+c[1]+'</option>').join('')+'</select></label>'+
        '<label class="rv-box"><input type="checkbox" data-set="by"'+(made.by==='lemma'?' checked':'')+'> Count the forms of a word together, as “commandment” with “commandments”</label>'+
        '<label class="rv-box"><input type="checkbox" data-set="stops"'+(state.stops?' checked':'')+'> Leave out places where '+MARKS.replace(/ (.)$/,' or $1')+' stands between the words</label>'+
        '<label>Order: <select data-set="order">'+ORDERS.map(([v,n])=>'<option value="'+v+'"'+(state.order===v?' selected':'')+'>'+n+'</option>').join('')+'</select></label></div>';
      let body='';
      if(frame.error)body='<p class="bl-none">'+esc(frame.error)+'</p>';
      else if(F&&!F.places){
        body='<p class="bl-none">'+(F.crossing?'No place of '+quote(shown(frame))+' remains with the box ticked.':'No place in '+(part?'the part searched':'this text')+' has '+quote(shown(frame))+'.')+'</p>'+
          (made.missing.length?'<p class="note">'+made.missing.map(w=>'The text does not print '+quote(w)+'.').join(' ')+'</p>':'')+(marks(F)?'<p class="note">'+marks(F)+'</p>':'');
      }else if(F){
        const n=frame.opens,what=names(n),top=rows.reduce((m,r)=>Math.max(m,r.n),0),O=made.O,cmp=made.F2&&made.F2.places?cmpHtml():'';
        const lead=F.rows.slice().sort((a,b)=>b.n-a.n||a.first-b.first)[0],W=wording(verses,F,lead),leadWords=W.opens.map(k=>W.words[k]).join(' … ');
        const list=rows.slice(0,state.more),left=rows.length-list.length;
        body='<p class="bl-lead"><b>'+quote(shown(frame))+'</b>: '+count(F.places,'place','places')+(part?' in the part searched':'')+', with '+fmt(F.kinds)+' different '+(F.kinds===1?what[0]:what[1])+' in the open '+(n===1?'place':'places')+'.</p>'+
          (F.kinds>1?'<p class="note">'+(F.once?count(F.once,'of them stands','of them stand')+' there once only. ':'')+'The commonest, '+quote(leadWords)+', fills '+fmt(lead.n)+' of the '+fmt(F.places)+' places.</p>':'')+
          (marks(F)?'<p class="note">'+marks(F)+'</p>':'')+
          '<ol class="bl-list">'+list.map(r=>rowHtml(r,top,index(all).books)).join('')+'</ol>'+
          (left>0?'<p class="bl-acts"><button class="ec-more" data-more="1">Show '+fmt(Math.min(STEP,left))+' more</button> <span class="note">'+fmt(left)+' not shown</span></p>':'')+
          '<p class="note">A click on a wording opens its lines. The small squares are the books in the order of the text; a filled square is a book in which the wording stands.</p>'+bookHtml(list)+
          (F.kinds>1?'<p class="note measure">Different words for each place: '+F.ttr.toFixed(2)+'. Evenness: '+F.even.toFixed(2)+', where 1 would be every word equally often (entropy '+F.entropy.toFixed(2)+' of '+F.most.toFixed(2)+' bits).</p>':'');
        if(cmp)body=cmp;
        // the second wording's own box, and why it is not compared when it is not
        const why=O&&!cmp?(O.error||(!O.parts.length?'':O.opens!==frame.opens?'The two wordings need the same number of open places.':(made.F2&&made.F2.crossing?'No place of “'+shown(O)+'” remains with the box ticked. '+marks(made.F2):'No place in '+(part?'the part searched':'this text')+' has “'+shown(O)+'”.'))):'';
        body+='<form class="bl-form bl-two"><label class="bl-label">Set a second wording beside it <input class="bl-in" name="other" type="text" value="'+esc(state.other)+'" placeholder="the _ of God" autocomplete="off" autocapitalize="off" spellcheck="false"></label><button class="bl-go">Compare</button>'+
          (state.other.trim()?'<button type="button" class="ec-more" data-single="1">Show the first wording alone</button>':'')+'</form>'+(why?'<p class="bl-none">'+esc(why)+'</p>':'');
      }
      let found='';
      if(state.found){
        const list=offeredList();
        if(!list)found='<p class="note bl-wait" role="status">Reading the wordings…</p>';
        else{const some=list.slice(0,state.shown),left=list.length-some.length;
        found='<h3 class="bl-h">Wordings that come back often with a different word in the open place</h3><p class="note">Runs of '+3+' to '+LONG+' printed words with one inner word left open, in at least '+LEAST+' places and with at least '+KINDS+' different words there. A place is counted only when none of the marks '+MARKS+' stands between its words. One of the fixed words is tagged by the parse as a noun, name, verb, adjective, adverb or number in more than half of all its places in the text, and the open word is so tagged in more than half of the wording’s places; a word that the parse ties to another as a case or mark word, as “according” in “according to”, does not count as one. A wording is left out when one that is a word longer at an end has at least four fifths of its places; of those that remain, one is left out when it is a word longer at an end than another that remains. The most varied come first. The numbers are for the whole text. A click opens the wording alone, for any word and with the box for the marks ticked; over the whole text its count is then the one given here.</p>'+
          '<ol class="bl-frames">'+some.map(f=>'<li><button class="bl-frame" data-eg="'+esc(f.text)+'" data-stops="1">'+esc(f.shown)+'</button> <span class="note">'+count(f.places,'place','places')+', '+fmt(f.kinds)+' different words: '+f.top.map(([w,n])=>esc(w)+' '+fmt(n)).join(', ')+'</span></li>').join('')+'</ol>'+
          (left>0?'<p class="bl-acts"><button class="ec-more" data-shown="1">Show '+fmt(Math.min(SHOWN,left))+' more</button> <span class="note">'+fmt(left)+' not shown</span></p>':'')}
      }else found='<p class="bl-acts"><button class="ec-more" data-found="1">Show wordings with an open place that come back often</button></p>';
      const how='<details class="bl-how"><summary>How this is made</summary>'+
        '<p class="note">The wording is looked for among the printed words of a verse, one after another. Capitals are ignored, and so are the marks between words unless the box for the marks '+MARKS+' is ticked. A wording does not run from one verse into the next. An open place holds exactly one printed word; a word joined by a hyphen is one word.</p>'+
        '<p class="note">A word class can be asked of an open place: choose it above, or type it after the underscore, as in “exceeding _adj” (noun, name, verb, adj, adv, num, pron). The class is the one that the parse gives the word in that place; where a printed word is two words for the parse, as “cannot”, it is the class of the first. Accuracy of the parse on this text has not been measured.</p>'+
        '<p class="note">With the box ticked, the forms of a word are counted together by the dictionary form that the parse gives, and every spelling found is shown. A printed word that is two words for the parse has both dictionary forms, as “can” with “not” for “cannot”; a possessive ’s is left out. Two spellings are joined only where the parse gives them one dictionary form: “judgment” and “judgement” stay apart. When two wordings are set side by side the forms are counted together unless the box is cleared. Evenness is the entropy of the counts divided by the highest value it could have with as many different words.</p>'+
        '<p class="note">A wording with an open place is an old idea: Wray 2002, p. 58, quotes Nattinger and DeCarrico 1992, pp. 12–13, on “the lexical phrase frame if I were ____”. Biber and others 1999, pp. 990 and 992, set a least number of occurrences for an unbroken run of words; the wordings here have an open place, and the numbers asked of them are ours.</p>'+
        '<p class="note">These steps are ours. They count places and say nothing about why a wording returns.</p></details>';
      // beside the boxes, whenever a count rests on the parse
      const cls=[frame,made.O].some(x=>x&&!x.error&&x.parts.some(p=>p.open&&p.cls));
      const parse=F&&!frame.error&&(cls||made.by==='lemma')?'<p class="note bl-parse">'+(cls?'The word class is the one that the parse gives the word in that place. ':'')+(made.by==='lemma'?'Forms are counted together by the dictionary form that the parse gives. ':'')+'Accuracy of the parse on this text has not been measured.</p>':'';
      root.innerHTML='<div class="bl">'+form+tools+parse+body+found+how+'</div>';
    }
    // Opened with neither wording given, the view draws the two of START side by side. by: 'form', 'lemma', or '' for
    // the forms apart in one wording and together side by side.
    function show({verses,all=verses,frame,other,cls='',by='',order='count',more=STEP,found=false,shown:sh=SHOWN,stops=false,books=false,cell='count'}){
      input={verses,all};const start=frame===undefined&&other===undefined;
      state={frame:start?START.frame:String(frame||''),other:start?START.other:String(other||''),cls:classOf(cls)[0],by:by==='lemma'||by==='form'?by:'',stops:!!stops,books:!!books,cell:cell==='share'?'share':'count',order:ORDERS.some(o=>o[0]===order)?order:'count',more:Math.max(STEP,+more||STEP),found:!!found,shown:Math.max(SHOWN,+sh||SHOWN)};
      draw();return made.F?made.F.places:0;
    }
    const again=sel=>{draw();root.querySelector?.(sel)?.focus()};
    root.addEventListener?.('submit',e=>{
      if(!state||!e.target.closest?.('.bl-form'))return;e.preventDefault?.();
      if(e.target.closest?.('.bl-two')){state.other=String(e.target.elements?.other?.value??state.other);state.more=STEP;again('.bl-two .bl-in');return}
      state.frame=String(e.target.elements?.frame?.value??root.querySelector?.('.bl-in')?.value??state.frame);state.more=STEP;again('.bl-in');
    });
    root.addEventListener?.('click',e=>{
      if(!state)return;const at=s=>e.target.closest?.(s);let b;
      if((b=at('[data-eg]'))){state.frame=b.dataset.eg;state.other='';if(b.dataset.stops){state.stops=true;state.cls='';state.by=''}   /* an offered wording opens as the list counted it */state.more=STEP;again('.bl-open');return}   // the first row, not the box: on a phone the box would call the keyboard up
      if(at('[data-more]')){state.more+=STEP;again('[data-more]');return}
      if(at('[data-single]')){state.other='';state.more=STEP;again('.bl-two .bl-in');return}
      if(at('[data-found]')){state.found=true;again('.bl-frame');return}
      if(at('[data-books]')){state.books=true;again('.bl-cell');return}
      if((b=at('[data-cell]'))){state.cell=b.dataset.cell==='share'?'share':'count';again('[data-cell="'+state.cell+'"]');return}
      if(at('[data-shown]')){state.shown+=SHOWN;again('[data-shown]');return}
      if((b=at('[data-n]'))){const o=opens[+b.dataset.n];if(o)lines(o.hits,o.label)}
    });
    root.addEventListener?.('change',e=>{
      if(!state)return;const b=e.target.closest?.('[data-set]');if(!b)return;const name=b.dataset.set;
      if(name==='cls')state.cls=classOf(b.value)[0];else if(name==='by')state.by=b.checked?'lemma':'form';else if(name==='order')state.order=b.value;else if(name==='stops')state.stops=b.checked;else return;
      state.more=STEP;again('[data-set="'+name+'"]');
    });
    return {show,reset(){input=state=made=null;opens=[];root.innerHTML=''},
      // settles when a list that was asked of the page has come and is drawn
      ready:()=>pending||Promise.resolve(),
      figures(){
        if(!state)return null;const F=made&&made.F,lead=F&&F.rows.length?F.rows.slice().sort((a,b)=>b.n-a.n||a.first-b.first)[0]:null;
        const V=made.F2&&made.F2.places?versus(F,made.F2):null;
        // the two wordings as they were typed, so that a link draws the capitals again; the count reads them anew
        return {frame:state.frame.trim(),other:state.other.trim(),cls:state.cls,by:state.by,forms:made.by==='lemma',stops:state.stops,books:state.books,cell:state.cell,order:state.order,more:state.more,found:state.found,shown:state.shown,error:made.frame.error,
          places:F?F.places:0,kinds:F?F.kinds:0,once:F?F.once:0,crossing:F?F.crossing:0,top:lead?{fills:lead.fills,n:lead.n}:null,
          beside:V?{places:made.F2.places,both:V.both.length,first:V.onlyA.length,second:V.onlyB.length}:null};
      },
      // The whole list for a download: a column for each open place, then the places, their share, the books, and the wording as most often printed.
      table(){
        const F=made&&made.F;if(!F)return [];const {verses}=input,n=made.frame.opens;
        if(made.F2&&made.F2.places){
          // two wordings: every word of either open place with its places and its share in each
          const F2=made.F2,V=versus(F,F2),w=(Fx,r)=>{const W=wording(verses,Fx,r);return W.forms.map((f,j)=>made.by==='lemma'?f.join('/'):W.words[W.opens[j]])};
          return [[...Array.from({length:n},(_,j)=>n===1?'Word in the open place':'Open place '+(j+1)),'Places in the first wording','Places in the second wording','Share in the first','Share in the second'],
            ...[...V.both,...V.onlyA,...V.onlyB].map(e=>[...(e.a?w(F,e.a):w(F2,e.b)),e.a?e.a.n:0,e.b?e.b.n:0,((e.a?e.a.n:0)/F.places).toFixed(4),((e.b?e.b.n:0)/F2.places).toFixed(4)])];
        }
        const head=[...Array.from({length:n},(_,j)=>n===1?'Word in the open place':'Open place '+(j+1)),'Places','Share of the places','Books','Wording as most often printed'];
        return [head,...made.rows.map(r=>{const W=wording(verses,F,r);return [...W.forms.map((f,j)=>made.by==='lemma'?f.join('/'):W.words[W.opens[j]]),r.n,(r.n/F.places).toFixed(4),r.books.size,W.words.join(' ')]})];
      },
      // The words against the books, for a download: the places of every row in each book of the whole text, under a
      // row for the wording's own places.
      bookTable(){
        const F=made&&made.F;if(!F||!F.places)return [];const {verses,all}=input,books=index(all).books,n=made.frame.opens;
        return [[...Array.from({length:n},(_,j)=>n===1?'Word in the open place':'Open place '+(j+1)),'Places',...books],
          [...Array.from({length:n},()=>'(every word)'),F.places,...books.map(b=>F.rows.reduce((t,r)=>t+(r.books.get(b)||0),0))],
          ...made.rows.map(r=>{const W=wording(verses,F,r);return [...W.forms.map((f,j)=>made.by==='lemma'?f.join('/'):W.words[W.opens[j]]),r.n,...books.map(b=>r.books.get(b)||0)]})];
      }};
  }
  return Object.assign(make,{START,MARKS,FEW,read,shown,fill,wording,hits,sorted,versus,frames,offeredData,readOffered,index,lemmaOf,CLASSES,ORDERS,EXAMPLES,MOST,STEP,LEAST,KINDS,LONG,COVER,SHOWN});
})();
if(typeof module!=='undefined')module.exports=makeBlank;
