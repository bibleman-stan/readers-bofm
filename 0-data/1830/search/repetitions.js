'use strict';
// Repetitions: openings, closings, words in reverse order (F210, round two). ClAM, 2026-12-31.
// Three lists made by rule from the public parse (form, lemma, upos): sentences one after another that open with the
// same words, sentences that close with the same words, and words that return in reverse order (A ... B ... B ... A).
// The page finds and counts; it never says that a repetition was meant.
//
// Source (ClWiki read it and cleared it, CC BY; wiki research/audits/2026-12-31-f210-sources/clwiki-first-views.md):
// Dubremetz and Nivre 2018, "Rhetorical Figure Detection: Chiasmus, Epanaphora, Epiphora", Frontiers in Digital
// Humanities 5, article 10, doi 10.3389/fdigh.2018.00010. Theirs: "only successive sentences, with one identical
// initial lemma for epanaphora, final lemma for epiphora, are considered as candidates"; for openings "at least two
// repeated words"; "every criss-cross pattern that has an identity of lemmas within a window of 30 tokens". They rank
// and never classify.
// Ours (said on the page): a sentence by its printed stop (. ? !); two words at the least for closings too; nine
// words passed over at the front of a unit (PASS: a closed list by the printed word, not by the parse's class, so
// that "wo" is never passed over whatever its tag); verses as the unit when chosen; only nouns, names, verbs,
// adjectives and numbers for the reverse order; a pair is two places of one dictionary word with no other place of
// it between them; the window counted in printed words and offered wider; sequences of three words or more; one
// sequence for each outer pair; every order of the list (CodWiki, 2026-12-31: four distinct places and two distinct
// dictionary words; show the words between and the distance; a stricter setting of three or more).
// After CodWiki's reading of the lists (wiki research/audits/2026-12-31-f210-samples/round2.md) and ClWiki's rulings:
// a row prints every printed form where the forms of one dictionary word differ ("blessed are/art/is"); the words
// passed over at the front are named under the row; no limit on the words alike (there was a silent one of 12);
// passing over is a setting; openings whose first two words open more than COMMON units are left out while a box is
// ticked; a content word that the parse ties as case or mark is not a word for the reverse order; a compound counts
// by all its dictionary words ("sabbath-day" is not "sabbath"). CodAM: a link can name a row (from), and the page
// then shows that row, marks it and gives it the keyboard.
// CodWiki on the forms (wiki f0f9b21e, round2b.md): each spelling once, in the order of first appearance, capitals
// aside, and the download's column says so ("Distinct forms, ignoring capitals").
// Names (ClWiki): "Repetitions"; no heading says figure or chiasm. The page gives lines(hits,label).
const makeRepetitions=(()=>{
  const low=s=>String(s||'').toLowerCase();
  const WORD=/[\p{L}\p{N}]+(?:['’-][\p{L}\p{N}]+)*/u,END=/[.?!][^\p{L}\p{N}]*$/u;
  const PASS=new Set(['and','but','or','nor','yea','behold','o','oh','now']),CONTENT=new Set(['NOUN','PROPN','VERB','ADJ','NUM']);
  const KINDS=[['open','Opening alike'],['close','Closing alike'],['cross','Words in reverse order']];
  const UNITS=[['sentence','Sentences'],['verse','Verses']],WINDOWS=[30,60,100],LEAST=[2,3];
  const ORDERS={open:[['run','Most in a row first'],['rare','Rarest wording first'],['text','In the order of the text']],
    cross:[['long','Most words first'],['rare','Rarest words first'],['near','Closest together first'],['text','In the order of the text']]};
  ORDERS.close=ORDERS.open;
  const MIN=2,COMMON=100,TAIL=8,STEP=20,KEY=4096,TIED=new Set(['case','mark']);
  const chapterOf=v=>v.ref.split(':')[0];
  const span=(book,first,last)=>{if(first===last)return book+' '+first;const [c1]=first.split(':'),[c2,v2]=last.split(':');return book+' '+first+'–'+(c1===c2?v2:last)};

  // The printed words of a text in one row, once: {i verse, k printed word, text, key (the dictionary word of its
  // first token; the word in small letters where the parse has none), fold (the printed word in small letters), pos, end (the word closes a sentence), turn
  // (its word for the reverse order, or null)}; chap names each verse's chapter, so that nothing runs from one
  // chapter into the next. A printed word of more than one token (a compound, a word with 's, "cannot") has the
  // dictionary words of all its tokens, joined, as its key; 's and "not" (PART) and punctuation are left out of it, so
  // that "man's" still counts with "man" and "sabbath-day" does not count with "sabbath". Class and relation are those
  // of its first token. turn: the dictionary word of a content word that is not tied as case or mark ("according to",
  // "concerning" are verbs in the parse, tied as prepositions); and an adverb in -ly counts as its adjective
  // when the text has that adjective (justly with just, happily with happy: our step, for Alma 41:13-14, where the
  // text returns through "merciful ... justly ... righteously ... good").
  const kept=new WeakMap(),STOP=/[.?!]/;
  // what the text prints between a word and the next (or the verse's end); and of that, the marks that cling to the word
  const after=(v,k)=>v.text.slice(v.words[k].end,k+1<v.words.length?v.words[k+1].start:v.text.length),cling=(v,k)=>after(v,k).match(/^\S*/)[0];
  function read(all){
    let R=kept.get(all);if(R)return R;
    const W=[],chap=all.map(v=>v.book+'\u0001'+chapterOf(v)),adj=new Set();
    for(const v of all)for(const t of v.tokens)if(t.pos==='ADJ'&&t.lemma)adj.add(low(t.lemma));
    const turn=(key,pos,rel)=>{if(CONTENT.has(pos))return TIED.has(rel)?null:key;if(pos!=='ADV'||!key.endsWith('ly'))return null;
      const a=key.slice(0,-2),b=key.endsWith('ily')?key.slice(0,-3)+'y':null;return adj.has(a)?a:b&&adj.has(b)?b:null};
    all.forEach((v,i)=>{
      const by=new Map();for(const t of v.tokens){if(t.pos==='PUNCT')continue;const l=by.get(t.w);if(l)l.push(t);else by.set(t.w,[t])}
      const lemmas=ts=>{const core=ts.length>1?ts.filter(t=>t.pos!=='PART'):ts,use=core.length?core:ts;
        return use.every(t=>t.lemma&&t.lemma!=='_')?use.map(t=>low(t.lemma).replace(/^-+|-+$/g,'')).join('-'):''};
      // the stop that closes a sentence stands after the word: in the page's text between this word and the next
      // (a printed word's place there holds its letters only), in a made-up text sometimes inside the word's place
      v.words.forEach((w,k)=>{const text=v.text.slice(w.start,w.end),m=text.match(WORD);if(!m)return;const ts=by.get(k)||null,t=ts?ts[0]:null;
        const key=(ts&&lemmas(ts))||low(m[0]),pos=t?t.pos:'';W.push({i,k,text,key,fold:low(m[0]),pos,end:END.test(text)||STOP.test(after(v,k)),t,turn:turn(key,pos,t?t.rel:'')})});
    });
    kept.set(all,R={all,W,chap,units:new Map(),series:new Map(),cross:new Map()});return R;
  }
  const edge=(R,x)=>x===R.W.length-1||R.chap[R.W[x+1].i]!==R.chap[R.W[x].i];
  // The units: sentences (to a word that closes with . ? or !) or verses; a chapter's end closes a unit. {a,b}: the
  // first and last word of the unit in the row.
  function units(R,by){
    let U=R.units.get(by);if(U)return U;U=[];let a=0;const W=R.W;
    for(let x=0;x<W.length;x++)if(edge(R,x)||(by==='verse'?W[x+1].i!==W[x].i:W[x].end)){U.push({a,b:x});a=x+1}
    R.units.set(by,U);return U;
  }
  // Rows of units, one after another in one chapter, that all open (side 'open') or close ('close') with the same MIN
  // dictionary words or more: {side,by,u0,u1,n (the words alike),units,marks (for each unit the places of those
  // words in the row),freq (the units of the whole text that open or close with the first MIN of them)}. Taken from
  // the front: a row is lengthened while the next unit still has MIN words in common with all before it; the next
  // row begins after it. At the front of a unit the words of PASS are passed over unless skip is false; passed has,
  // for each unit of a row, the places of the words passed over. There is no limit on the words alike.
  function series(R,by,side,skip=true){
    const id=by+' '+side+(skip?'':' all');let S=R.series.get(id);if(S)return S;S=[];
    const W=R.W,U=units(R,by);
    const sig=U.map(u=>{const o=[];
      if(side==='open'){let x=u.a;if(skip)while(x<=u.b&&PASS.has(W[x].fold))x++;for(;x<=u.b;x++)o.push(x)}
      else for(let x=u.b;x>=u.a;x--)o.push(x);
      return o});
    const same=(p,q,n)=>{let c=0;while(c<n&&c<q.length&&W[p[c]].key===W[q[c]].key)c++;return c};
    const name=s=>W[s[0]].key+'\u0001'+W[s[1]].key,freq=new Map();
    for(const s of sig)if(s.length>=MIN)freq.set(name(s),1+(freq.get(name(s))||0));
    let i=0;
    while(i<U.length){
      let j=i,n=sig[i].length;
      while(j+1<U.length&&R.chap[W[U[j+1].a].i]===R.chap[W[U[i].a].i]){const c=same(sig[i],sig[j+1],n);if(c<MIN)break;n=c;j++}
      if(j>i){S.push({side,by,u0:i,u1:j,n,units:U.slice(i,j+1),marks:sig.slice(i,j+1).map(s=>s.slice(0,n).sort((p,q)=>p-q)),freq:freq.get(name(sig[i])),
        passed:U.slice(i,j+1).map((u,q)=>{const o=[];if(side==='open')for(let x=u.a;x<sig[i+q][0];x++)o.push(x);return o})});i=j+1}else i++;
    }
    R.series.set(id,S);return S;
  }
  // Words in reverse order within win printed words. A pair is two places of one dictionary word (a content word) in
  // one chapter, with no other place of it between them and no more than win words from the first to the second. A
  // sequence is a pair with a pair inside it, which can have a pair inside it again: A B .. B A. Inside a pair no word
  // of the pair stands, so the words of a sequence all differ. For each pair the longest sequence is kept (among
  // equals the one whose next word is rarer in the text, then the earlier); a sequence that is the inner part of
  // another is not listed again. -> {pairs:[{a,b,key}] from the outer one in,a,b,n,span,rare (the places in the text
  // of its commonest word)}
  function crossings(R,win){
    let X=R.cross.get(win);if(X)return X;X=[];
    const W=R.W,freq=new Map(),last=new Map(),pairs=[];
    for(let x=0;x<W.length;x++){
      const key=W[x].turn;if(key===null)continue;const k=R.chap[W[x].i]+'\u0001'+key,p=last.get(k);
      freq.set(key,1+(freq.get(key)||0));if(p!==undefined&&x-p<win)pairs.push({a:p,b:x,key,depth:1,child:null,inner:false});last.set(k,x);
    }
    const byA=[...pairs].sort((p,q)=>p.a-q.a||p.b-q.b),starts=byA.map(p=>p.a);
    const from=a=>{let lo=0,hi=starts.length;while(lo<hi){const mid=(lo+hi)>>1;if(starts[mid]<a)lo=mid+1;else hi=mid}return lo};
    const better=(q,c)=>!c||q.depth>c.depth||(q.depth===c.depth&&(freq.get(q.key)<freq.get(c.key)||(freq.get(q.key)===freq.get(c.key)&&q.a<c.a)));
    // the narrower pairs first: what lies inside a pair is narrower than it
    for(const P of [...pairs].sort((p,q)=>(p.b-p.a)-(q.b-q.a)||p.a-q.a)){
      for(let n=from(P.a+1);n<byA.length&&byA[n].a<P.b;n++){const Q=byA[n];if(Q.b<P.b&&better(Q,P.child))P.child=Q}
      if(P.child)P.depth=1+P.child.depth;
    }
    for(const P of pairs)if(P.child)P.child.inner=true;
    for(const P of byA){
      if(P.inner||P.depth<2)continue;const chain=[];for(let q=P;q;q=q.child)chain.push({a:q.a,b:q.b,key:q.key});
      X.push({pairs:chain,a:P.a,b:P.b,n:chain.length,span:P.b-P.a+1,rare:Math.max(...chain.map(q=>freq.get(q.key)))});
    }
    R.cross.set(win,X);return X;
  }
  // A stretch of the row, words x0 to x1, as printed, each verse with its number; marks: place in the row -> a letter
  // ('' for none). Marked words side by side with no letter are one mark.
  function stretch(R,x0,x1,marks,esc){
    const W=R.W,all=R.all,by=new Map();let out='';
    for(const [x,l] of marks)by.set(W[x].i*KEY+W[x].k,l);
    for(let i=W[x0].i;i<=W[x1].i;i++){
      const v=all[i],k0=i===W[x0].i?W[x0].k:0,k1=i===W[x1].i?W[x1].k:v.words.length-1;if(k1<k0)continue;
      out+=(out?' ':'')+'<sup>'+esc(v.ref)+'</sup> ';let at=v.words[k0].start;
      for(let k=k0;k<=k1;k++){
        const l=by.get(i*KEY+k);if(l===undefined)continue;let r=k;while(l===''&&r<k1&&by.get(i*KEY+r+1)===l)r++;
        out+=esc(v.text.slice(at,v.words[k].start))+'<mark class="rv-w"'+(l?' data-l="'+esc(l)+'"':'')+'>'+esc(v.text.slice(v.words[k].start,v.words[r].end))+'</mark>';at=v.words[r].end;k=r;
      }
      out+=esc(v.text.slice(at,v.words[k1].end)+cling(v,k1));
    }
    return out;
  }
  const hit=(R,x,x1=x)=>{const w=R.W[x],v=R.all[w.i],t=w.t||v.tokens[0];return {v,t,last:R.W[x1].i===w.i?R.W[x1].k:w.k,display:t,linked:[]}};
  const ref=(R,x0,x1)=>{const a=R.all[R.W[x0].i],b=R.all[R.W[x1].i];return span(a.book,a.ref,b.ref)};
  const LETTERS='ABCDEFGHIJKLMNOPQRSTUVWXYZ';
  const word=(R,x)=>R.W[x].text.match(WORD)[0];
  // each printed word once (capitals aside), as first printed, in the order given
  const once=(R,xs)=>{const had=new Set(),out=[];for(const x of xs){const f=R.W[x].fold;if(!had.has(f)){had.add(f);out.push(word(R,x))}}return out};
  // The words alike of a row of units as printed in its first unit; and where the units have other printed forms of
  // a dictionary word, every form at that word, in the order of the row: "blessed are/art/is".
  const wording=(R,s)=>s.marks[0].map((x,c)=>once(R,s.marks.map(m=>m[c])).join('/')).join(' ');
  const wordingFirst=(R,s)=>s.marks[0].map(x=>word(R,x)).join(' ');
  // What was passed over at the front of a row's units, as a sentence (ClWiki's words); '' when nothing was.
  const passed=(R,s)=>{const w=once(R,(s.passed||[]).flat()).map(x=>'“'+x+'”');if(!w.length)return '';
    return 'Before these words, '+(w.length===1?w[0]+' is':w.slice(0,-1).join(', ')+' and '+w[w.length-1]+' are')+' passed over.'};

  // For a card of one verse (number i in the whole text): the rows of sentences that open or close alike in which
  // the verse stands, then the places where words return in reverse order that touch it (within win printed words,
  // least words or more; the card starts with the page's first window and three words). count is the size of the
  // place: its sentences, or its words. Each has a sentence, and hits and a label for the page's lines.
  function about(all,i,{window:win=WINDOWS[0],least=LEAST[LEAST.length-1]}={}){
    if(!WINDOWS.includes(win)||!LEAST.includes(least))throw Error('The window is '+WINDOWS.join(', ')+' and the least number of words '+LEAST.join(' or ')+'.');
    const R=read(all),W=R.W,out=[];
    for(const side of ['open','close'])for(const s of series(R,'sentence',side)){
      const a=s.units[0].a,b=s.units[s.units.length-1].b;if(W[a].i>i||W[b].i<i)continue;
      const where=ref(R,a,b);
      out.push({kind:side,count:s.units.length,label:where+', '+(side==='open'?'opening':'closing')+' alike',hits:()=>s.marks.map(m=>hit(R,m[0],m[m.length-1])),
        say:s.units.length+' sentences in a row '+(side==='open'?'open':'close')+' with “'+wording(R,s)+'” ('+where+').',more:passed(R,s)});
    }
    for(const c of crossings(R,win)){
      if(c.n<least||W[c.a].i>i||W[c.b].i<i)continue;
      const where=ref(R,c.a,c.b),marks=c.pairs.flatMap(p=>[p.a,p.b]).sort((p,q)=>p-q);
      out.push({kind:'cross',count:c.n,label:where+', words in reverse order',hits:()=>marks.map(x=>hit(R,x)),
        say:c.n+' words return in reverse order within '+c.span+' printed words: '+c.pairs.map(p=>word(R,p.a)).join(', ')+' ('+where+').',more:''});
    }
    return out;
  }

  function make({root,esc,fmt,lines}){
    let input=null,state=null,made=null,opens=[];
    const keep=(hits,label)=>opens.push({hits,label})-1;
    const count=(n,one,many)=>fmt(n)+' '+(n===1?one:many);
    const unitName=(n=2)=>state.unit==='verse'?(n===1?'verse':'verses'):(n===1?'sentence':'sentences');
    function compute1(){
      const {all,verses}=input,R=read(all),W=R.W,scope=new Set(verses),inScope=(x0,x1)=>{for(let i=W[x0].i;i<=W[x1].i;i++)if(scope.has(all[i]))return true;return false};
      const whole=scope.size===all.length,lies=(x0,x1)=>whole||inScope(x0,x1);
      const every=series(R,state.unit,'open',state.skip),found=every.filter(s=>lies(s.units[0].a,s.units[s.units.length-1].b)),close=series(R,state.unit,'close').filter(s=>lies(s.units[0].a,s.units[s.units.length-1].b));
      // the commonest openings: left out while the box is ticked. The example in the box's words is from the whole
      // text: the first two words that most of the rows left out share, with the words after them that all those rows share.
      const isCommon=s=>s.freq>COMMON,open=state.common?found.filter(s=>!isCommon(s)):found,left=found.filter(isCommon).length;
      let eg='';{const g=new Map();for(const s of every)if(isCommon(s)){const k=W[s.marks[0][0]].key+' '+W[s.marks[0][1]].key;if(!g.has(k))g.set(k,[]);g.get(k).push(s)}
        const top=[...g.values()].sort((p,q)=>q.length-p.length||p[0].u0-q[0].u0)[0];
        if(top){let n=Math.min(...top.map(s=>s.n));const f=top[0];while(n>MIN&&!top.every(s=>{for(let c=0;c<n;c++)if(W[s.marks[0][c]].key!==W[f.marks[0][c]].key)return false;return true}))n--;
          eg=f.marks[0].slice(0,n).map(x=>word(R,x)).join(' ')}}
      const cross=crossings(R,state.window).filter(c=>c.n>=state.least&&lies(c.a,c.b));
      const by={open,close,cross};let list=[...by[state.kind]];const o=state.order;
      if(state.kind==='cross'){
        if(o==='long')list.sort((p,q)=>q.n-p.n||p.rare-q.rare||p.span-q.span||p.a-q.a);
        else if(o==='rare')list.sort((p,q)=>p.rare-q.rare||q.n-p.n||p.span-q.span||p.a-q.a);
        else if(o==='near')list.sort((p,q)=>p.span-q.span||q.n-p.n||p.a-q.a);
      }else{
        const size=s=>s.units.length;
        if(o==='run')list.sort((p,q)=>size(q)-size(p)||q.n-p.n||p.u0-q.u0);
        else if(o==='rare')list.sort((p,q)=>p.freq-q.freq||size(q)-size(p)||q.n-p.n||p.u0-q.u0);
      }
      // the row a link names: a row of units by the first word of its first unit, a crossing by its first word
      let at=-1;if(state.from){const [i,k]=state.from,first=x=>state.kind==='cross'?x.a:x.units[0].a;at=list.findIndex(x=>W[first(x)].i===i&&W[first(x)].k===k)}
      return {R,by,list,left,eg,at,found};
    }
    // The row of a link is shown: where the box of the commonest openings leaves it out, the box is unticked; the
    // list is opened as far as the row.
    function compute(){
      let m=compute1();
      if(state.from&&m.at<0&&state.kind==='open'&&state.common&&m.left){state.common=false;const n=compute1();if(n.at>=0)m=n;else state.common=true}
      if(m.at>=state.more)state.more=STEP*Math.ceil((m.at+1)/STEP);
      return m;
    }
    const liOpen=here=>'<li class="ec-row'+(here?' at-row" data-at="1" tabindex="-1':'')+'">';
    function rowSeries(R,s,here){
      const W=R.W,first=s.units[0],lastU=s.units[s.units.length-1],hits=s.marks.map(m=>hit(R,m[0],m[m.length-1])),where=ref(R,first.a,lastU.b);
      const n=keep(hits,where+', '+(s.side==='open'?'opening':'closing')+' alike');
      const body=s.units.map((u,q)=>{const m=s.marks[q],marks=new Map(m.map(x=>[x,''])),lo=m[0],hi=m[m.length-1];
        const x0=s.side==='open'?u.a:Math.max(u.a,lo-TAIL),x1=s.side==='open'?Math.min(u.b,hi+TAIL):u.b;
        return '<li>'+(x0>u.a?'… ':'')+stretch(R,x0,x1,marks,esc)+(x1<u.b?' …':'')+'</li>'}).join('');
      const more=passed(R,s);
      return liOpen(here)+'<div class="ec-head"><button class="ec-ref" data-n="'+n+'">'+esc(where)+'</button>'+
        '<span class="ec-size">'+count(s.units.length,unitName(1),unitName())+' in a row '+(s.side==='open'?'open':'close')+' with “'+esc(wording(R,s))+'” · '+
        (s.side==='open'?'the first two of these words open ':'the last two of these words close ')+count(s.freq,unitName(1),unitName())+' of this text in all</span></div>'+
        (more?'<p class="note rv-passed">'+esc(more)+'</p>':'')+'<ol class="rv-units">'+body+'</ol></li>';
    }
    function rowCross(R,c,here){
      const W=R.W,marks=new Map(),hits=[];c.pairs.forEach((p,q)=>{marks.set(p.a,LETTERS[q]||'?');marks.set(p.b,LETTERS[q]||'?')});
      for(const x of [...marks.keys()].sort((p,q)=>p-q))hits.push(hit(R,x));
      const where=ref(R,c.a,c.b),n=keep(hits,where+', words in reverse order');
      return liOpen(here)+'<div class="ec-head"><button class="ec-ref" data-n="'+n+'">'+esc(where)+'</button>'+
        '<span class="ec-size">'+count(c.n,'word','words')+' in reverse order: '+c.pairs.map((p,q)=>(LETTERS[q]||'?')+' '+esc(word(R,p.a))).join(' · ')+' · '+fmt(c.span)+' printed words from the first to the last</span></div>'+
        '<p class="rv-text">'+(W[c.a].k>0?'… ':'')+stretch(R,c.a,c.b,marks,esc)+(W[c.b].k<R.all[W[c.b].i].words.length-1?' …':'')+'</p></li>';
    }
    function draw(){
      opens=[];
      if(!input){root.innerHTML='';made=null;return}
      const m=made=compute(),{R,by,list}=m,k=state.kind;
      const box=(name,on,text)=>'<label class="rv-box"><input type="checkbox" data-set="'+name+'"'+(on?' checked':'')+'> '+text+'</label>';
      const lead='<p class="lead">Repetitions: sentences that open alike, that close alike, and words that return in reverse order</p>'+
        '<p class="second">The page finds repeated words by rule. Whether a repetition was meant is for the reader to judge.</p>';
      if(!R.W.length){root.innerHTML=lead+'<p class="note">There is no text to look in.</p>';return}
      const kinds='<div class="ec-books"><span class="ec-ask">Show:</span> '+KINDS.map(([key,name])=>'<button class="ec-book" data-kind="'+key+'"'+(key===k?' aria-current="true"':'')+'>'+name+' <span class="n">'+fmt(by[key].length)+'</span></button>').join(' ')+'</div>';
      const press=(attr,list,now,label)=>'<span class="tb-show" role="group" aria-label="'+label+'">'+list.map(([v,n])=>'<button data-'+attr+'="'+v+'" aria-pressed="'+(String(now)===String(v))+'">'+n+'</button>').join('')+'</span>';
      const order='<label>Order: <select data-set="order">'+ORDERS[k].map(([v,n])=>'<option value="'+v+'"'+(state.order===v?' selected':'')+'>'+n+'</option>').join('')+'</select></label>';
      const tools='<div class="ec-tools">'+(k==='cross'?
        '<span class="ec-ask">Printed words from the first to the last, at most:</span> '+press('window',WINDOWS.map(w=>[w,fmt(w)]),state.window,'Printed words from the first to the last, at most')+' '+press('least',[[2,'Two words or more'],[3,'Three words or more']],state.least,'How many words')+' ':
        '<span class="ec-ask">One after another:</span> '+press('unit',UNITS,state.unit,'Unit')+' ')+order+'</div>'+
        (k==='open'?'<div class="ec-tools rv-boxes">'+
          box('common',state.common,'Leave out openings that open more than '+fmt(COMMON)+' '+unitName()+' of this text'+(m.eg?', such as “'+esc(m.eg)+'”':'')+' ('+(m.left?count(m.left,'place','places')+(state.common?' left out':''):'none here')+')')+
          box('skip',state.skip,'Pass over And, Yea, Behold and the like at the front')+'</div>':'');
      const lost=state.from&&m.at<0?'<p class="note rv-lost">The place that the link names is not in this list with these settings.</p>':'';
      const said=k==='cross'?
        '<p class="ec-count"><strong>'+count(list.length,'place','places')+'</strong> where '+(state.least===2?'two':'three')+' words or more return in reverse order within '+fmt(state.window)+' printed words: A … B … B … A. Such a place is called a crossing.</p>'+
        '<p class="note rv-warn">Most crossings are chance. In one book of 150,000 words the authors of the method counted 66,000 crossings and one real chiasmus. This list does not say which ones were meant.</p>':
        '<p class="ec-count"><strong>'+count(list.length,'place','places')+'</strong> where two '+unitName()+' or more, one after another, '+(k==='open'?'open':'close')+' with the same two words or more.</p>'+
        '<p class="note rv-warn">Most of these are chance or habit too. When the authors looked at 100 openings and 100 closings that their rule had found in other texts, about 1 and about 4 were meant as figures of speech.</p>';
      const shown=list.slice(0,state.more),rest=list.length-shown.length;
      const rows=shown.length?'<ol class="ec-list">'+shown.map((x,q)=>k==='cross'?rowCross(R,x,q===m.at):rowSeries(R,x,q===m.at)).join('')+'</ol>'+
        (rest>0?'<p><button class="ec-more" data-more="1">Show '+fmt(Math.min(STEP,rest))+' more</button> <span class="note">'+fmt(rest)+' not shown.</span></p>':''):
        '<p class="note">Nothing is found with these settings.</p>';
      root.innerHTML=lead+kinds+tools+said+lost+rows+
        '<p class="note foot">The marked words are the ones the rule found; a letter names the two places of one word. Click a reference to read the place in this text.</p>'+
        '<details class="pt-how"><summary>How this is made</summary>'+
        '<p class="note">The rules are from Dubremetz and Nivre (2018), “Rhetorical Figure Detection: Chiasmus, Epanaphora, Epiphora”, Frontiers in Digital Humanities 5, article 10, <a href="https://doi.org/10.3389/fdigh.2018.00010">doi 10.3389/fdigh.2018.00010</a>. '+
          'For openings and closings they take “only successive sentences, with one identical initial lemma for epanaphora, final lemma for epiphora”, and for openings “at least two repeated words”. '+
          'For the reverse order they take “every criss-cross pattern that has an identity of lemmas within a window of 30 tokens”. They put their findings in an order and do not say which are figures of speech; neither does this page.</p>'+
        '<p class="note">Opening and closing: a sentence here runs to a word that closes with a full stop, a question mark or an exclamation mark, and a chapter’s end closes it too. The stops are those of the 1830 printing. The verse numbers were added to the book later. Two sentences open alike when their first two words or more are the same dictionary words in the same order. Where the printed forms differ, all are shown: “are/art/is”. Each spelling is shown once, in the order in which it first comes, and capitals are not told apart. '+
          'These words at the front of a sentence are passed over while their box is ticked: '+[...PASS].map(w=>w==='o'?'O':w).join(', ')+'. A place is a row of sentences, one after another, that all share those words; the next place begins after it. '+
          'An opening whose first two words open more than '+fmt(COMMON)+' sentences of this text is left out while its box is ticked. '+
          'Ours are: the sentence by its printed stop, two words at the least for closings too, passing over those words at the front, leaving out the commonest openings, verses in place of sentences when chosen, and every order of the list.</p>'+
        '<p class="note">Words in reverse order: only nouns, names, verbs, adjectives and numbers are looked at, as the parse tags them. A word that the parse ties to another as a preposition or a conjunction (case, mark) is not counted, whatever its class. An adverb in -ly counts as its adjective when the text has that adjective (“justly” with “just”). A pair is two places of one dictionary word in one chapter with no other place of that word between them. '+
          'A crossing is a pair with another pair inside it; where a third pair lies inside the second, three words return in reverse order, and so on. From the first word to the last there are no more printed words than the number chosen; 30 is the authors’ number, counted by them in tokens. A wider window can lengthen a sequence as well as add new ones. '+
          'For each outer pair the longest sequence is listed, and among equals the one whose next word is rarer in this text. Ours are: the classes of words, leaving out words tied as case or mark, the adverb counted as its adjective, the pair without the same word between, the wider windows, the longer sequences, one sequence for each outer pair, and every order of the list.</p>'+
        '<p class="note">“Rarest” counts places in the whole text: for an opening or closing, the '+unitName()+' that open or close with the same two words; for words in reverse order, the places of the commonest word of the sequence. A compound such as “sabbath-day” counts as a word of its own and does not match “sabbath”. Dictionary form and class are the parser’s and can be wrong.</p></details>';
    }
    root.addEventListener('click',e=>{
      const at=s=>e.target.closest?.(s);let b;
      if((b=at('[data-kind]'))){state.from=null;if(b.dataset.kind!==state.kind){state.kind=b.dataset.kind;state.order=ORDERS[state.kind][0][0];state.more=STEP}draw();root.querySelector?.('[data-kind="'+state.kind+'"]')?.focus();return}
      if((b=at('[data-unit]'))){state.from=null;state.unit=b.dataset.unit;state.more=STEP;draw();root.querySelector?.('[data-unit="'+state.unit+'"]')?.focus();return}
      if((b=at('[data-window]'))){state.from=null;state.window=+b.dataset.window;state.more=STEP;draw();root.querySelector?.('[data-window="'+state.window+'"]')?.focus();return}
      if((b=at('[data-least]'))){state.from=null;state.least=+b.dataset.least;state.more=STEP;draw();root.querySelector?.('[data-least="'+state.least+'"]')?.focus();return}
      if(at('[data-more]')){state.more+=STEP;draw();root.querySelector?.('[data-more]')?.focus();return}
      if((b=at('[data-n]'))){const o=opens[+b.dataset.n];if(o)lines(o.hits,o.label)}
    });
    root.addEventListener('change',e=>{
      const b=e.target.closest?.('[data-set="order"]');if(b){state.from=null;state.order=b.value;state.more=STEP;draw();root.querySelector?.('[data-set="order"]')?.focus();return}
      const c=e.target.closest?.('[data-set="common"],[data-set="skip"]');if(c){const name=c.dataset.set;state.from=null;state[name]=!!c.checked;state.more=STEP;draw();root.querySelector?.('[data-set="'+name+'"]')?.focus()}
    });
    // The row that a link names is brought into sight and given the keyboard; the page calls this again when it has
    // shown the view after show(). Motion is left out for a reader who asked for less of it.
    function land(){
      const el=root.querySelector?.('[data-at]');if(!el)return false;
      const calm=typeof matchMedia==='function'&&matchMedia('(prefers-reduced-motion: reduce)').matches;
      el.scrollIntoView?.({block:'center',behavior:calm?'auto':'smooth'});el.focus?.({preventScroll:true});return true;
    }
    return {
      // show({verses,all,kind,unit,window,least,order,more,common,skip,from}): verses is the part of the text chosen, all
      // the whole text (verses itself when left out). A place is listed when one of its verses lies in the part chosen.
      // common (true at the start) leaves out the commonest openings, skip (true at the start) passes over the words of
      // PASS at the front. from:[verse,word] names a row by its first word (the number of the verse in the whole text,
      // the number of the printed word in it): the row is shown, marked and given the keyboard.
      show(next){
        if(!next.verses)throw Error('The verses are missing.');
        const s={kind:next.kind||'open',unit:next.unit||'sentence',window:next.window===undefined?WINDOWS[0]:+next.window,least:next.least===undefined?LEAST[0]:+next.least,more:next.more===undefined?STEP:+next.more};
        if(!KINDS.some(x=>x[0]===s.kind))throw Error('The list is open, close or cross.');
        if(!UNITS.some(x=>x[0]===s.unit))throw Error('The unit is sentence or verse.');
        if(!WINDOWS.includes(s.window))throw Error('The window is '+WINDOWS.join(', ')+'.');
        if(!LEAST.includes(s.least))throw Error('The least number of words is 2 or 3.');
        if(!Number.isInteger(s.more)||s.more<STEP)throw Error('The number of rows shown is '+STEP+' or more.');
        s.order=next.order||ORDERS[s.kind][0][0];
        if(!ORDERS[s.kind].some(x=>x[0]===s.order))throw Error('No such order for this list: '+s.order);
        s.common=next.common===undefined?true:!!next.common;s.skip=next.skip===undefined?true:!!next.skip;s.from=null;
        if(next.from!==undefined&&next.from!==null){const f=next.from;if(!Array.isArray(f)||f.length!==2||!f.every(n=>Number.isInteger(n)&&n>=0))throw Error('A row is named by two numbers: its verse and its word.');s.from=[f[0],f[1]]}
        state=s;input={verses:next.verses,all:next.all||next.verses};draw();land();
      },
      land,
      reset(){input=null;state=null;made=null;opens=[];root.innerHTML=''},
      // What a link has to carry to show the same page again, and the numbers on it.
      // left: the openings that the box of the commonest openings leaves out (or would); at: the place in the list of
      // the row that the link names, from 0, or -1.
      figures:()=>input&&made?{kind:state.kind,unit:state.unit,window:state.window,least:state.least,order:state.order,more:state.more,common:state.common,skip:state.skip,
        open:made.by.open.length,close:made.by.close.length,cross:made.by.cross.length,listed:made.list.length,left:made.left,example:made.eg,from:state.from?[...state.from]:null,at:made.at}:null,
      // For a download: one row for each place of the list shown, in its order.
      table(){
        if(!input||!made)return [];const {R,list}=made;
        if(state.kind==='cross')return [['Where','Words in reverse order','Printed words from first to last','Places of the commonest word in the text'],
          ...list.map(c=>[ref(R,c.a,c.b),c.pairs.map(p=>word(R,p.a)).join(', '),c.span,c.rare])];
        return [['Where',state.unit==='verse'?'Verses in a row':'Sentences in a row','Wording in the first example','Distinct forms, ignoring capitals',state.kind==='open'?'Units of the text that open with the first two':'Units of the text that close with the last two',...(state.kind==='open'?['Passed over at the front']:[])],
          ...list.map(s=>[ref(R,s.units[0].a,s.units[s.units.length-1].b),s.units.length,wordingFirst(R,s),wording(R,s),s.freq,...(state.kind==='open'?[once(R,s.passed.flat()).join(', ')]:[])])];
      }
    };
  }
  return Object.assign(make,{read,units,series,crossings,about,stretch,hit,ref,wording,wordingFirst,passed,KINDS,UNITS,WINDOWS,LEAST,ORDERS,MIN,COMMON,TAIL,STEP,PASS,CONTENT,TIED,WORD,END});
})();
if(typeof module!=='undefined')module.exports=makeRepetitions;
