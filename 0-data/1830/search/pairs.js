'use strict';
// "Word pairs": words joined by and, or, nor, and which comes first (F210). ClAM, 2027-01-01.
// A reader knows "gold and silver" and "sons and daughters" and has never seen how often each stands, nor whether
// it is ever turned round. This view counts that from the parse's own links and from nothing else:
//  - A pair is two words of one kind (two nouns, two adjectives, two names, two adverbs, two verbs) that the parse
//    joins (conj), the second having "and", "or" or "nor" as its one joining word (cc) between the two. Biber et al.
//    1999, section 13.5, p. 1030: "Binomial phrases consist of two words from the same grammatical category,
//    coordinated by and or or." Counting "nor" as well is our own step (sources read by ClWiki).
//  - The rules below are CodWiki's, from its run on UD73 (wiki 9056ace4, research/audits/2027-01-01-pairs):
//    two verbs count only side by side, with nothing between them but the joining word, "to" and helping verbs of
//    the second (the rule says nothing on whether verbs further apart are two clauses); two nouns, adjectives, names or adverbs may have
//    other words between them, but a second word with a subject or a linking verb of its own begins a clause and
//    is left out; a word joined with itself has no other order and is left out; a hyphenated word is one word
//    ("breast-plates"); the same two words with another joining word are another pair.
//  - A pair is counted by dictionary form and labeled by its commonest printed forms. Which of its two orders is
//    the usual one is settled on the whole text, also when one book is searched; the counts are of the text searched.
//  - The share of the usual order has the Wilson score interval at 95%, as "A or B?" gives it (Brown 2001: formula
//    p. 107): 5 of 5 still leaves an interval that starts near 57%, so the page never says "fixed" or "never".
//  - A longer list is three or more nouns, adjectives, names or adverbs joined in a chain (the links are followed
//    from word to word), with "and", "or" or "nor" before the last. A pair inside a longer list is a pair as well,
//    and its page says how often it stands so; no pair is made up from two words of a list that the parse does
//    not join to each other.
// A count does not show why a pair stands one way.
// The idea is number 13 of the scout report of 2026-12-30. The counting is ours.
// The page gives lines(hits,label). makePairs.whole(), .index(), .pairsIn() and .listsIn() count without drawing;
// figures() is what the address keeps; table() is the list for a download.
const makePairs=(()=>{
  const KINDS=[['NOUN','noun','nouns'],['ADJ','adjective','adjectives'],['PROPN','name','names'],['ADV','adverb','adverbs'],['VERB','verb','verbs']];
  const KIND=new Map(KINDS.map(k=>[k[0],k])),KIND_IDS=['words',...KINDS.map(k=>k[1])];   // 'words': every kind but verbs
  const JOINS=['and','or','nor'],JOIN_IDS=['any',...JOINS],LEASTS=[1,2,3,5,10,20],SORTS=['n','name','other','share','first'],TABS=['pairs','lists'];
  const STEP=30,ROWS=8,DARK=3,NARROW=3,LEAST={pairs:5,lists:2};
  const WRONG='Check the tab, the kind of word, the joining word, the least number of times and the column to sort by.';
  const fold=s=>String(s).toLowerCase().replace(/[‘’]/g,"'");
  const cmp=(a,b)=>a.localeCompare(b,'en');
  const chapterOf=v=>String(v.ref).split(':')[0];
  const counted=(v,t)=>t.lemma&&t.lemma!=='_'&&v.words[t.w];
  const z=1.959964;                        // the normal quantile for 95%
  function wilson(k,n){
    if(!n)return null;
    const p=k/n,d=1+z*z/n,mid=(p+z*z/(2*n))/d,half=z*Math.sqrt(p*(1-p)/n+z*z/(4*n*n))/d;
    return [Math.max(0,mid-half),Math.min(1,mid+half)];
  }
  const top=m=>[...m].sort((a,b)=>b[1]-a[1]||cmp(a[0],b[0]))[0][0];
  const bump=(m,k)=>m.set(k,(m.get(k)||0)+1);
    const keptAll=new WeakMap(),kept=new WeakMap();
  // whole(all) -> {pairs:Map id->pair,lists:Map id->list,occ:[...],locc:[...],left:{join,same,clause,apart},stats:{links,two}}:
  // every pair and longer list of the whole text.
  // a pair: {id,kind,cc,k:[its two words' keys, in the order of the alphabet],n:[times with k[0] first, with k[1] first],
  //   u: which of the two orders is the usual one (0 or 1; with equal counts the order that stands first in the text),
  //   f:[Map,Map] for each order, its two words as printed together (joined by a tab) -> times}
  // a place of a pair: {p,v,A,B,cc,dir,inner,list}: A before B in the verse; dir 0 if A is k[0]; inner: the parse joins the pair to
  //   more words; list: and that joining is one of the longer lists kept here (CodWiki's run of 868d8bd: 170 of 277 on UD73)
  // a list: {id,kind,k:[its words' keys in the order of the alphabet],orders:Map keys in order->{seq,n,f:Map its words as printed together->times,cc:Map},n}
  // a place of a list: {l,o,v,A,B,cc,ms}: A its first word, B its last, ms all its words
  const conj=t=>(t.kids||[]).filter(k=>k.rel==='conj');
  const clause=t=>(t.kids||[]).some(x=>x.rel==='cop'||/^(nsubj|csubj)(:|$)/.test(x.rel));
  // The one joining word of B, standing between the word before it and B: "and", "or", "nor", or nothing that counts.
  const joiner=(prev,B)=>{const cc=(B.kids||[]).filter(c=>c.rel==='cc');return cc.length===1&&cc[0].i>prev.i&&cc[0].i<B.i?fold(cc[0].lemma&&cc[0].lemma!=='_'?cc[0].lemma:cc[0].form):''};
  // A word of a pair: its key, its printed form and the words it is found by. A hyphenated word that the parse holds
  // in parts is one word, found by each of its parts as well.
  const KINDLY=new Set(['manner','kind','sort']);
  function member(v,t){
    const ts=v.tokens,w=v.words[t.w],word=v.text.slice(w.start,w.end);
    if(word.includes('-')&&((ts[t.i-1]&&ts[t.i-1].w===t.w)||(ts[t.i+1]&&ts[t.i+1].w===t.w))){
      const clean=word.replace(/^[^\p{L}\p{N}]+|[^\p{L}\p{N}]+$/gu,'');
      const parts=ts.filter(x=>x.w===t.w),key=parts.map(x=>fold(x.lemma)).join('-');
      return [key,t.pos==='PROPN'?clean:clean.toLowerCase(),[key,fold(clean),...parts.flatMap(x=>[fold(x.lemma),fold(x.form).replace(/^-+|-+$/g,'')])]]}
    // "all manner of riches": the joined word is "manner" and the sense is in its "of" phrase, which differs from place to
    // place; the shown form says that a phrase follows, the key stays the word (ClWiki's idea on a4d7b24)
    const of=KINDLY.has(fold(t.lemma))&&(t.kids||[]).some(k=>k.i>t.i&&/^nmod/.test(k.rel)&&(k.kids||[]).some(c=>c.rel==='case'&&fold(c.lemma)==='of'));
    return [fold(t.lemma),(t.pos==='PROPN'?t.form:t.form.toLowerCase())+(of?' of\u00a0…':''),[fold(t.lemma),fold(t.form)]];
  }
  const sideBySide=(v,A,B)=>v.tokens.every(x=>x.i<=A.i||x.i>=B.i||x.pos==='PUNCT'||(x.parent===B&&(x.rel==='cc'||/^aux(:|$)/.test(x.rel)||(x.rel==='mark'&&fold(x.lemma)==='to'))));
  const chain=t=>[t,...conj(t).flatMap(chain)];
  function whole(all){
    let W=keptAll.get(all);if(W)return W;
    const pairs=new Map(),lists=new Map(),occ=[],locc=[],left={join:0,same:0,clause:0,apart:0},stats={links:0,two:0};
    for(const v of all)for(const h of v.tokens){
      const ks=conj(h);if(!ks.length)continue;
      stats.links+=ks.length;
      const kind=KIND.has(h.pos)?KIND.get(h.pos)[1]:'';
      if(ks.length===1&&kind&&ks[0].pos===h.pos&&ks[0].i>h.i){
        stats.two++;
        const A=h,B=ks[0],cc=joiner(A,B);
        if(!JOINS.includes(cc))left.join++;
        else if(counted(v,A)&&counted(v,B)){
          const [ka,sa,fa]=member(v,A),[kb,sb,fb]=member(v,B);
          if(A.w===B.w||ka===kb)left.same++;
          else if(h.pos==='VERB'&&!sideBySide(v,A,B))left.apart++;
          else if(h.pos!=='VERB'&&clause(B))left.clause++;
          else{
            const k=[ka,kb].sort(cmp),id=k.join(' ')+' '+cc+' '+kind,dir=ka===k[0]?0:1;
            let p=pairs.get(id);if(!p)pairs.set(id,p={id,kind:h.pos,cc,k,n:[0,0],d0:dir,f:[new Map(),new Map()],words:new Set(k)});
            p.n[dir]++;bump(p.f[dir],sa+'\t'+sb);for(const x of [...fa,...fb])p.words.add(x);
            occ.push({p,v,A,B,cc,dir,inner:h.rel==='conj'||conj(B).length>0});
          }
        }
      }
      // a longer list: the whole chain from a word that is not itself joined to one before it
      if(h.rel==='conj'||!kind||h.pos==='VERB')continue;
      const ms=chain(h).sort((a,b)=>a.i-b.i);
      if(ms.length<3||!ms.every(m=>m.pos===h.pos&&counted(v,m))||ms.slice(1).some(clause))continue;
      const B=ms[ms.length-1],cc=joiner(ms[ms.length-2],B);if(!JOINS.includes(cc))continue;
      const mem=ms.map(m=>member(v,m)),keys=mem.map(m=>m[0]);
      if(new Set(keys).size<keys.length||new Set(ms.map(m=>m.w)).size<ms.length)continue;
      const k=keys.slice().sort(cmp),id=k.join(' ')+' '+kind,seq=keys.join(' ');
      let l=lists.get(id);if(!l)lists.set(id,l={id,kind:h.pos,k,orders:new Map(),n:0,words:new Set(k)});
      let o=l.orders.get(seq);if(!o)l.orders.set(seq,o={seq:keys,n:0,f:new Map(),cc:new Map()});
      l.n++;o.n++;bump(o.f,mem.map(m=>m[1]).join('\t'));for(const m of mem)for(const x of m[2])l.words.add(x);bump(o.cc,cc);
      locc.push({l,o,v,A:ms[0],B,cc,ms});
    }
    for(const p of pairs.values())p.u=p.n[0]>p.n[1]?0:p.n[1]>p.n[0]?1:p.d0;
    const inList=new Map();for(const o of locc)for(const m of o.ms)inList.set(m,o);
    for(const o of occ)o.list=inList.has(o.A)&&inList.get(o.A)===inList.get(o.B);
    keptAll.set(all,W={pairs,lists,occ,locc,left,stats});return W;
  }
  // The two words of a pair as most often printed, in its usual order (d = 0) or in the other (d = 1).
  function words(p,d){const dir=d?1-p.u:p.u;return p.n[dir]?top(p.f[dir]).split('\t'):top(p.f[1-dir]).split('\t').reverse()}
  const label=(p,d)=>{const w=words(p,d);return w[0]+' '+p.cc+' '+w[1]};
  const orderLabel=o=>{const w=top(o.f).split('\t'),j=top(o.cc);return w.slice(0,-1).join(', ')+' '+j+' '+w[w.length-1]};
  const listLabel=l=>orderLabel([...l.orders.values()].sort((a,b)=>b.n-a.n||cmp(a.seq.join(' '),b.seq.join(' ')))[0]);
  // index(verses,all) -> {verses,all,W,books,chapters,where,occ,locc}: verses is the text searched, all the whole text.
  function index(verses,all=verses){
    let X=kept.get(verses);if(X&&X.all===all)return X;
    const W=whole(all),books=[],chapters=[],where=new Map();
    verses.forEach((v,vi)=>{
      let b=books[books.length-1];if(!b||b.name!==v.book){b={name:v.book,first:chapters.length,n:0};books.push(b)}
      let c=chapters[chapters.length-1];const ch=chapterOf(v);
      if(!c||c.book!==v.book||c.ch!==ch){c={book:v.book,ch,i:chapters.length};chapters.push(c);b.n++}
      where.set(v,{vi,ci:c.i});
    });
    kept.set(verses,X={verses,all,W,books,chapters,where,occ:W.occ.filter(o=>where.has(o.v)),locc:W.locc.filter(o=>where.has(o.v))});return X;
  }
  const ofKind=kind=>kind==='words'?x=>x.kind!=='VERB':x=>KIND.get(x.kind)[1]===kind;
  // pairsIn(X,kind,join,word) -> [{p,n:[usual order, other order],inner: how many joined to more words,listed: how many of those in one of the longer lists,total,share,interval,ch:Map chapter->[usual,other],occ:[[...],[...]],first}]
  function pairsIn(X,kind='words',join='any',word=''){
    const want=ofKind(kind),w=fold(word).trim(),by=new Map();
    for(const o of X.occ){
      const p=o.p;if(!want(p)||(join!=='any'&&p.cc!==join)||(w&&!p.words.has(w)))continue;
      let r=by.get(p);if(!r)by.set(p,r={p,n:[0,0],inner:0,listed:0,ch:new Map(),occ:[[],[]],first:o});if(o.inner)r.inner++;if(o.list)r.listed++;
      const d=o.dir===p.u?0:1,ci=X.where.get(o.v).ci;r.n[d]++;r.occ[d].push(o);
      let c=r.ch.get(ci);if(!c)r.ch.set(ci,c=[0,0]);c[d]++;
    }
    const rows=[...by.values()];
    for(const r of rows){r.total=r.n[0]+r.n[1];r.share=r.n[0]/r.total;r.interval=wilson(r.n[0],r.total);r.label=label(r.p,0)}
    return rows;
  }
  // listsIn(X,kind,join,word) -> [{l,total,orders:[{o,n,occ}] most frequent first,ch:Map chapter->[times,0],occ,first,label}]
  function listsIn(X,kind='words',join='any',word=''){
    const want=ofKind(kind),w=fold(word).trim(),by=new Map();
    for(const o of X.locc){
      const l=o.l;if(!want(l)||(join!=='any'&&o.cc!==join)||(w&&!l.words.has(w)))continue;
      let r=by.get(l);if(!r)by.set(l,r={l,total:0,orders:new Map(),ch:new Map(),occ:[],first:o});
      r.total++;r.occ.push(o);let q=r.orders.get(o.o);if(!q)r.orders.set(o.o,q={o:o.o,n:0,occ:[]});q.n++;q.occ.push(o);
      const ci=X.where.get(o.v).ci;let c=r.ch.get(ci);if(!c)r.ch.set(ci,c=[0,0]);c[0]++;
    }
    const rows=[...by.values()];
    for(const r of rows){r.orders=[...r.orders.values()].sort((a,b)=>b.n-a.n||cmp(a.o.seq.join(' '),b.o.seq.join(' ')));r.label=orderLabel(r.orders[0].o)}
    return rows;
  }
  const place=(X,o)=>[X.where.get(o.v).vi,o.A.i];
  const byText=X=>(a,b)=>{const p=place(X,a.first),q=place(X,b.first);return p[0]-q[0]||p[1]-q[1]};
  function sorted(X,rows,sort,rev){
    const dir=rev?-1:1,t=byText(X),name=(a,b)=>cmp(a.label,b.label)||cmp((a.p||a.l).id,(b.p||b.l).id);
    const other=r=>r.n?r.n[1]:r.orders.length,share=r=>r.n?r.share:1;
    return rows.slice().sort((a,b)=>dir*(sort==='name'?name(a,b):sort==='first'?t(a,b):sort==='other'?other(b)-other(a)||b.total-a.total:
      sort==='share'?share(b)-share(a)||b.total-a.total:b.total-a.total||share(b)-share(a))||name(a,b));
  }
  const hit=o=>({v:o.v,t:o.A,last:o.B.w});

  function make({root,esc,fmt,lines=null}){
    let input=null,state=null,X=null,T=null;
    const q=s=>'“'+esc(s)+'”';
    const times=n=>n===1?'once':n===2?'twice':fmt(n)+' times';
    const plural=(n,one,many)=>fmt(n)+' '+(n===1?one:many);
    const pct=x=>Math.round(x*100)+'%';
    const ref=v=>v.book+' '+v.ref;
    const chapterName=ci=>X.chapters[ci].book+' '+X.chapters[ci].ch;
    const tone=k=>(0.45+0.55*Math.min(1,k/DARK)).toFixed(2);
    const PHRASE=new Set(['nmod','nmod:poss','amod','det','case','compound','nummod','flat','fixed']);
    const phraseEnd=t=>{let w=t.w;for(const k of t.kids)if(PHRASE.has(k.rel)){const e=phraseEnd(k);if(e>w)w=e}return w};
    // a list as printed: from its first word to the end of its last word's own phrase (at most 6 words further), commas kept
    const printedList=o=>{const e=phraseEnd(o.B),end=e-o.B.w<=6?e:o.B.w;return o.v.text.slice(o.v.words[o.A.w].start,o.v.words[end].end).replace(/[^\p{L}\p{N}'’, -]+/gu,'').replace(/\s+/g,' ').replace(/ ,/g,',').trim()};
    const printed=o=>o.v.text.slice(o.v.words[o.A.w].start,o.v.words[o.B.w].end).replace(/[^\p{L}\p{N}'’ -]+/gu,'').replace(/\s+/g,' ').trim();
    // One line of tiles: a tile for each chapter, the usual order in the upper row and the other order in the lower.
    function strip(r,big,id,said){
      const n=X.chapters.length,h=big?16:10,half=h/2-0.5;
      let s='<svg class="nm-strip'+(big?' nm-big':'')+'" viewBox="0 0 '+n+' '+h+'" preserveAspectRatio="none" role="img" aria-label="'+esc(said)+': in '+fmt(r.ch.size)+' of the '+plural(n,'chapter','chapters')+'">';
      s+=X.books.slice(1).map(b=>'<line class="nm-edge" x1="'+b.first+'" x2="'+b.first+'" y1="0" y2="'+h+'"/>').join('');
      for(const [ci,k] of r.ch){
        const two=r.n&&k[0]&&k[1]?', '+times(k[0])+' in the usual order and '+times(k[1])+' in the other':r.n&&k[1]?' in the other order':'';
        const title='<title>'+esc(chapterName(ci))+': '+esc(said)+' '+times(k[0]+k[1])+two+'</title>';
        if(!r.n)s+='<rect class="nm-tile" data-ch="'+ci+'" data-of="'+esc(id)+'" x="'+ci+'" y="0" width="1" height="'+h+'" fill-opacity="'+tone(k[0])+'">'+title+'</rect>';
        else{
          if(k[0])s+='<rect class="nm-tile" data-ch="'+ci+'" data-of="'+esc(id)+'" x="'+ci+'" y="0" width="1" height="'+half+'" fill-opacity="'+tone(k[0])+'">'+title+'</rect>';
          if(k[1])s+='<rect class="nm-tile wp-other" data-ch="'+ci+'" data-of="'+esc(id)+'" x="'+ci+'" y="'+(half+1)+'" width="1" height="'+half+'" fill-opacity="'+tone(k[1])+'">'+title+'</rect>';
        }
      }
      return s+'</svg>';
    }
    const axis=()=>'<div class="nm-axis" aria-hidden="true">'+X.books.map(b=>'<span style="flex:'+b.n+' 0 0" title="'+esc(b.name)+'">'+
      (X.books.length===1||b.n*NARROW*2>=b.name.length*13?esc(b.name):'')+'</span>').join('')+'</div>';
    const sel=(name,list,now,label)=>'<label>'+label[0]+' <select data-set="'+name+'">'+list.map(([x,say])=>'<option value="'+x+'"'+(x===now?' selected':'')+'>'+say+'</option>').join('')+'</select>'+(label[1]?' '+label[1]:'')+'</label>';
    // The share of the usual order as a bar of two parts, with the counts beside it in words.
    const bar=r=>'<span class="wp-bar" aria-hidden="true"><span class="wp-usual" style="flex:'+r.n[0]+' 0 0"></span>'+(r.n[1]?'<span class="wp-rest" style="flex:'+r.n[1]+' 0 0"></span>':'')+'</span>';
    const share=r=>r.n[0]===r.n[1]?'both orders alike':fmt(r.n[0])+' of '+fmt(r.total);
    const interval=r=>'Wilson interval at 95%: '+pct(r.interval[0])+' to '+pct(r.interval[1]);
    const tabs=()=>'<p class="wp-tabs" role="group" aria-label="What to list">'+[['pairs','Pairs'],['lists','Longer lists']].map(([id,say])=>
      '<button type="button" class="wp-tab" data-tab="'+id+'" aria-pressed="'+(state.tab===id)+'">'+say+'</button>').join('')+'</p>';
    const form=()=>'<form class="nm-form sd-tools"><label>Find a word <input class="nm-in" name="nm" type="text" value="'+esc(state.word)+'" autocomplete="off" autocapitalize="off" spellcheck="false"></label><button class="nm-go">Show</button>'+
      (state.word?'<button type="button" class="sd-link" data-clear="1">All words</button>':'')+'</form>';
    const tools=()=>'<div class="sd-tools">'+sel('kind',[['words','Nouns, adjectives, names, adverbs'],...KINDS.map(k=>[k[1],k[2][0].toUpperCase()+k[2].slice(1)])],state.kind,['Kind of word',''])+
      sel('join',[['any','and, or, nor'],...JOINS.map(j=>[j,j])],state.join,['Joined by',''])+
      sel('least',LEASTS.map(x=>[x,x]),state.least,['At least',state.least===1?'time':'times'])+'</div>';
    const verbs=()=>state.kind==='verb'?'<p class="note">With go and come the first verb often only gives the direction, as in “go and see” (Biber et al. 1999, p. 1032: “the first verb serves primarily to mark the direction of the action”). That is another thing than two verbs of equal weight, as in “see and hear”. The parse does not tell the two apart, so both are listed here.</p>':'';
    const how=()=>{const L=X.W.left;return '<details class="nm-how"><summary>How this is counted</summary>'+
      '<p class="note">A pair here is two words of the same kind (two nouns, two adjectives, two names, two adverbs or two verbs) that the parse of this text joins, with “and”, “or” or “nor” as the one joining word. '+
      'Biber et al. (1999, section 13.5, p. 1030) define it so: “Binomial phrases consist of two words from the same grammatical category, coordinated by and or or.” Counting “nor” as well is our own step. '+
      'Two nouns, adjectives, names or adverbs may have other words between them: “the learning of the Jews and the language of the Egyptians” is a place of “learning and language”. '+
      'Two verbs count only side by side, with nothing between them but the joining word, “to” and helping verbs, as in “see and hear”. '+
      'Which words are joined is the parse’s link; its accuracy on this text has not been measured.</p>'+
      '<p class="note">A pair is counted by its dictionary forms, so “son and daughter” and “sons and daughters” are one row; the label is the commonest printed form. The same two words with another joining word are another row. '+
      'The usual order is the commoner one in the whole text. A longer list is three or more nouns, adjectives, names or adverbs joined in a chain, with “and”, “or” or “nor” before the last; two words that the parse joins to more words are counted as a pair as well; the pair’s page says how often, and how many of those places are among the longer lists. '+
      'Left out in the whole text: '+fmt(L.join)+' joinings of two words by another joining word, by none or by more than one; '+fmt(L.same)+' of a word with itself, which has no other order; '+fmt(L.clause)+' where the second word begins a clause of its own; and '+fmt(L.apart)+' of two verbs with other words between them.</p>'+
      '<p class="note">Most pairs of this kind are rare in any text (Biber et al. 1999, p. 1031: “Most binomial phrases occur too infrequently to be considered part of recurrent lexical bundles”). A pair found once or twice says little about its order, so the list starts at 5 times; that number is our own choice. The interval is the Wilson score interval (Brown, Cai and DasGupta 2001: formula p. 107, recommended for small counts p. 102). It treats each place as a separate draw, which neighboring verses are not, and a finished text is not a random sample.</p>'+
      '<p class="note">Some pairs are “virtually in an irreversible order” (Quirk et al. 1985, section 13.86, p. 971). This is one book: a pair that always stands one way here may stand the other way elsewhere, and pairs held to be frozen have been found in reverse (Benor and Levy 2006, section 6.2, p. 270). '+
      'A pair can also come from translation: “milk and honey” and “flesh and blood” are “likely translations of the Biblical Hebrew” (Benor and Levy 2006, section 6, p. 269). '+
      'In early modern English such pairs seem to have been “a more-or-less automatic feature” of several formal registers, for example “Ayde and Comfort” in an indictment of 1554 (Nevalainen, in The Cambridge History of the English Language III, p. 364). A count does not show why a pair stands one way.</p></details>'};
    const head=(id,say,cls,up)=>'<th scope="col"'+(cls?' class="'+cls+'"':'')+(state.sort===id?' aria-sort="'+(up!==state.rev?'ascending':'descending')+'"':'')+'><button type="button" class="nm-sort" data-sort="'+id+'">'+say+(state.sort===id?(up!==state.rev?' ▲':' ▼'):'')+'</button></th>';
    const more=(left,one,many,step)=>left>0?'<p class="bl-acts"><button type="button" class="ec-more" data-more="1">Show '+fmt(Math.min(step,left))+' more of the '+plural(left,one,many)+'</button></p>':'';
    const none=what=>'<p class="nm-said" role="status">No '+what+(state.word?' with '+q(state.word):'')+' is found at least '+times(state.least)+' in the text searched'+
      (state.join!=='any'?' joined by '+q(state.join):'')+'.'+(LEASTS.some(m=>m<state.least)?' Ask for fewer times.':'')+'</p>';

    function listPairs(){
      const all=pairsIn(X,state.kind,state.join,state.word),rows=sorted(X,all.filter(r=>r.total>=state.least),state.sort,state.rev);
      const some=rows.slice(0,state.more),left=rows.length-some.length,dup=new Map();for(const r of rows)bump(dup,r.label);
      T={kind:'pairs',rows};
      const what=state.kind==='words'?'words':KIND.get(KINDS.find(k=>k[1]===state.kind)[0])[2];
      root.innerHTML='<p class="lead">Words joined by and, or, nor, and which comes first.</p>'+tabs()+form()+tools()+verbs()+
        (rows.length?'<p class="nm-said">'+plural(rows.length,'pair','pairs')+' of '+what+(state.word?' with '+q(state.word):'')+' '+(rows.length===1?'is joined':'are joined')+' at least '+times(state.least)+' in the text searched'+
          (all.length>rows.length?' ('+fmt(all.length)+' in all; most only once or twice)':'')+'. Choose one to see both orders and where they stand.</p>'+
        '<div class="nm-scroll" tabindex="0" role="group" aria-label="The pairs"><table class="nm-table wp-table"><thead><tr>'+head('name','Pair, in its usual order','',true)+head('n','Times','nm-num',false)+head('other','The other order','nm-num',false)+head('share','In the usual order','',false)+
        '<td class="nm-where">'+axis()+'</td></tr></thead><tbody>'+
        some.map(r=>'<tr><th scope="row"><button type="button" class="sd-link" data-pair="'+esc(r.p.id)+'">'+esc(r.label)+'</button>'+(dup.get(r.label)>1?' <span class="note">('+KIND.get(r.p.kind)[2]+')</span>':'')+'</th>'+
          '<td class="nm-num">'+fmt(r.total)+'</td><td class="nm-num">'+fmt(r.n[1])+'</td><td class="wp-share" title="'+esc(interval(r))+'">'+bar(r)+' '+share(r)+'</td>'+
          '<td class="nm-where">'+strip(r,false,r.p.id,r.label)+'</td></tr>').join('')+
        '</tbody></table></div>'+more(left,'further pair','further pairs',STEP)+
        '<p class="note nm-cap">A row counts the places where the parse joins the two words, whatever stands between them; its label is the two words as most often printed, and its page shows each wording as printed. Each tile is a chapter, from the first of the text searched on the left to the last on the right. The upper row of tiles is the usual order and the lower row the other order; a darker tile has it more often (darkest from '+DARK+' times). A column head sorts the list.</p>'
        :none('pair'))+how();
    }
    function onePair(){
      const all=pairsIn(X,T0.kind==='VERB'?'verb':'words'),r=all.find(r=>r.p===T0);
      const p=T0,a=label(p,0),b=label(p,1),[wa,wb]=words(p,0),by=' by '+q(p.cc)+' ',acts=['<button type="button" class="sd-link" data-all="1">← All pairs</button>'];
      if(!r){T={kind:'pair',p,r:null,rows:[]};root.innerHTML='<p class="lead">'+q(wa)+' and '+q(wb)+' are not joined'+by+'in the text searched.</p><p class="nm-acts">'+acts[0]+'</p>'+how();return}
      const joined=q(wa)+' and '+q(wb)+' are joined'+by+times(r.total)+' in the text searched',other=q(words(p,1)[0]);
      const lead=r.n[0]===0?joined+', '+(r.total>1?'each time ':'')+'with '+other+' first; the usual order in the whole text, '+q(a)+', does not stand here (0 of '+fmt(r.total)+'; '+interval(r)+').'
        :r.n[1]===0?joined+', always in this order here ('+fmt(r.n[0])+' of '+fmt(r.total)+'; '+interval(r)+').'
        :r.n[0]===r.n[1]?joined+', '+times(r.n[0])+' in each order: both orders alike ('+interval(r)+').'
        :joined+': '+times(r.n[0])+' in this order, the usual one ('+pct(r.share)+'; '+interval(r)+'), and '+times(r.n[1])+' with '+other+' first.';
      const wholeN=[p.n[p.u],p.n[1-p.u]],part=X.verses!==X.all&&(wholeN[0]!==r.n[0]||wholeN[1]!==r.n[1])?' In the whole text: '+fmt(wholeN[0])+' and '+fmt(wholeN[1])+'.':'';
      if(lines){if(r.n[0])acts.push('<button type="button" class="sd-link" data-read="0">Read the '+plural(r.n[0],'line','lines')+' with '+q(a)+'</button>');
        if(r.n[1])acts.push('<button type="button" class="sd-link" data-read="1">Read the '+plural(r.n[1],'line','lines')+' with '+q(b)+'</button>')}
      // as printed: the stretch from the first word to the second, punctuation left out
      const wording=new Map(),say=new Map();for(const o of [...r.occ[0],...r.occ[1]]){const s=printed(o),k=fold(s);bump(wording,k);if(!say.has(k))say.set(k,s)}
      const ws=[...wording].sort((x,y)=>y[1]-x[1]||cmp(x[0],y[0]));
      const as='<p class="note">As printed: '+ws.slice(0,6).map(([k,n])=>q(say.get(k))+' '+fmt(n)).join('; ')+(ws.length>6?'; and '+plural(ws.length-6,'other wording','other wordings'):'')+'.'+
        (r.inner&&p.kind!=='VERB'?' In '+(r.inner===r.total?(r.total===1?'its one place':'all its places'):fmt(r.inner)+' of the '+fmt(r.total)+' places')+' the parse joins this pair to more words'+(!r.listed?'':r.inner===1?'; that place is among the longer lists':r.listed===r.inner?'; all of these places are among the longer lists':'; '+fmt(r.listed)+' of these places are among the longer lists')+'.'+(lines&&r.inner<r.total?' <button type="button" class="sd-link" data-inner="1">Read '+(r.inner===1?'it':'them')+'</button>':''):'')+'</p>';
      // the longer lists that have both words
      const [ka,kb]=p.u?[p.k[1],p.k[0]]:p.k,own=new Set([...r.occ[0],...r.occ[1]].map(o=>o.A)),inl=X.locc.filter(o=>o.l.kind===p.kind&&o.o.seq.includes(ka)&&o.o.seq.includes(kb)&&!o.ms.some(m=>own.has(m)));
      const fwd=inl.filter(o=>o.o.seq.indexOf(ka)<o.o.seq.indexOf(kb)).length;
      const inlists=inl.length?'<p class="note">Longer lists have both words '+(r.listed?'a further ':'')+times(inl.length)+': '+q(wa)+' before '+q(wb)+' in '+fmt(fwd)+', after it in '+fmt(inl.length-fwd)+'. '+
        (lines?'<button type="button" class="sd-link" data-inlists="1">Read '+(inl.length===1?'it':'them')+'</button>':'')+'</p>':'';
      // what else each of the two words is joined with
      const others=k=>sorted(X,all.filter(x=>x.p!==p&&x.p.k.includes(k)),'n',false);
      const rows=[[wa,others(ka)],[wb,others(kb)]];
      const block=([word,list],i)=>list.length?'<section class="wp-also"><h4>'+q(word)+' is also joined with</h4><ul>'+list.slice(0,state.more).map(x=>
        '<li><button type="button" class="sd-link" data-pair="'+esc(x.p.id)+'">'+esc(x.label)+'</button> <span class="note">'+fmt(x.total)+(x.n[1]?', '+fmt(x.n[1])+' of them in the other order':'')+'</span></li>').join('')+'</ul>'+
        (list.length>state.more?'<p class="note">and '+plural(list.length-state.more,'further pair','further pairs')+'.</p>':'')+'</section>':'';
      const most=Math.max(rows[0][1].length,rows[1][1].length);
      T={kind:'pair',p,r,rows:[r],inl,also:rows};
      root.innerHTML='<p class="lead">'+lead+part+'</p><p class="nm-acts">'+acts.join('')+'</p>'+
        '<div class="nm-scroll" tabindex="0" role="group" aria-label="'+esc(a)+' along the text"><table class="nm-table nm-one wp-table"><thead><tr><th scope="col">Order</th><th scope="col" class="nm-num">Times</th><td class="nm-where">'+axis()+'</td></tr></thead><tbody>'+
        '<tr class="nm-main"><th scope="row">'+(r.n[1]?'<span class="wp-key wp-usual"></span>':'')+esc(a)+(r.n[1]?'<br><span class="wp-key wp-rest"></span>'+esc(b):'')+'</th><td class="nm-num">'+fmt(r.n[0])+(r.n[1]?'<br>'+fmt(r.n[1]):'')+'</td><td class="nm-where">'+strip(r,true,p.id,a)+'</td></tr></tbody></table></div>'+
        '<p class="note nm-cap">Each tile is a chapter, from the first of the text searched on the left to the last on the right'+(r.n[1]?'; the upper row of tiles is '+q(a)+' and the lower row '+q(b):'')+'. A tile opens the lines of its chapter.</p>'+
        as+inlists+'<div class="wp-alsos">'+rows.map(block).join('')+'</div>'+
        (most>state.more?'<p class="bl-acts"><button type="button" class="ec-more" data-more="1">Show more of the pairs of each word</button></p>':'')+
        '<p class="note">A count does not show why a pair stands one way.</p>'+how();
    }
    function listLists(){
      const all=listsIn(X,state.kind,state.join,state.word),rows=sorted(X,all.filter(r=>r.total>=state.least),state.sort,state.rev);
      const some=rows.slice(0,state.more),left=rows.length-some.length;
      T={kind:'lists',rows};
      root.innerHTML='<p class="lead">Words joined by and, or, nor, and which comes first.</p>'+tabs()+form()+tools()+
        (state.kind==='verb'?'<p class="nm-said" role="status">Longer lists of verbs are not counted. Choose another kind of word.</p>':rows.length?'<p class="nm-said">'+plural(rows.length,'longer list','longer lists')+(state.word?' with '+q(state.word):'')+' '+(rows.length===1?'is found':'are found')+' at least '+times(state.least)+' in the text searched'+
          (all.length>rows.length?' ('+fmt(all.length)+' in all)':'')+'. A list is the same list in whatever order its words stand; a row counts joined words, whatever stands between them.</p>'+
        '<div class="nm-scroll" tabindex="0" role="group" aria-label="The longer lists"><table class="nm-table wp-table wp-long"><thead><tr>'+head('name','List, commonest order','',true)+head('n','Times','nm-num',false)+head('other','Orders','nm-num',false)+head('first','First place','',true)+
        '<td class="nm-where">'+axis()+'</td></tr></thead><tbody>'+
        some.map(r=>'<tr><th scope="row"><button type="button" class="sd-link" data-list="'+esc(r.l.id)+'">'+esc(r.label)+'</button></th>'+
          '<td class="nm-num">'+fmt(r.total)+'</td><td class="nm-num">'+fmt(r.orders.length)+'</td><td>'+esc(ref(r.first.v))+'</td>'+
          '<td class="nm-where">'+strip(r,false,r.l.id,r.label)+'</td></tr>').join('')+
        '</tbody></table></div>'+more(left,'further list','further lists',STEP)+
        '<p class="note nm-cap">Each tile is a chapter, from the first of the text searched on the left to the last on the right; a darker tile has the list more often (darkest from '+DARK+' times). The label gives each word as it is most often printed; the lines show what else stands in the list. A column head sorts the list.</p>'
        :none('longer list'))+how();
    }
    function oneList(){
      const l=T0,r=listsIn(X,'words').find(r=>r.l===l),back='<p class="nm-acts"><button type="button" class="sd-link" data-all="1">← All longer lists</button></p>';
      if(!r){T={kind:'list',l,r:null,rows:[]};root.innerHTML='<p class="lead">'+q(listLabel(l))+' does not stand in the text searched.</p>'+back+how();return}
      T={kind:'list',l,r,rows:r.orders};
      const wording=new Map(),say=new Map();for(const o of r.occ){const s=printedList(o),k=fold(s);bump(wording,k);if(!say.has(k))say.set(k,s)}
      const ws=[...wording].sort((x,y)=>y[1]-x[1]||cmp(x[0],y[0]));
      const as='<p class="note">As printed: '+ws.slice(0,4).map(([k,n])=>q(say.get(k))+' '+fmt(n)).join('; ')+(ws.length>4?'; and '+plural(ws.length-4,'other wording','other wordings'):'')+'.</p>';
      const lead='The words '+q(r.label)+' are joined in this order '+times(r.orders[0].n)+' in the text searched'+(r.orders.length>1?'; the same words are joined in '+plural(r.orders.length-1,'other order','other orders')+', '+times(r.total-r.orders[0].n)+' in all':'')+'.';
      root.innerHTML='<p class="lead">'+lead+'</p>'+back+
        '<div class="nm-scroll" tabindex="0" role="group" aria-label="The orders of the list"><table class="nm-table nm-one wp-table"><thead><tr><th scope="col">Order</th><th scope="col" class="nm-num">Times</th><th scope="col">First place</th></tr></thead><tbody>'+
        r.orders.map((x,i)=>'<tr><th scope="row">'+esc(orderLabel(x.o))+'</th><td class="nm-num">'+(lines?'<button type="button" class="sd-link" data-order="'+i+'" aria-label="'+esc(orderLabel(x.o))+': read the '+plural(x.n,'line','lines')+'">'+fmt(x.n)+'</button>':fmt(x.n))+'</td><td>'+esc(ref(x.occ[0].v))+'</td></tr>').join('')+
        '</tbody></table></div>'+
        '<div class="nm-where wp-lone">'+axis()+strip(r,true,l.id,r.label)+'</div>'+
        '<p class="note nm-cap">Each tile is a chapter with the list in any of its orders; a tile opens the lines of its chapter. The words are given as they are most often printed; the lines show what else stands in the list.</p>'+as+
        '<p class="note">A count does not show why a list stands one way.</p>'+how();
    }
    let T0=null;
    function draw(){
      X=index(input.verses,input.all||input.verses);T0=null;
      if(state.pair){T0=X.W.pairs.get(state.pair);if(!T0){state.miss=state.pair;state.pair=''}}
      if(state.list){T0=X.W.lists.get(state.list);if(!T0){state.miss=state.list;state.list=''}}
      if(state.pair)onePair();else if(state.list)oneList();else if(state.tab==='lists')listLists();else listPairs();
    }
    // The part of the page that scrolls: the dialog the page puts the view in, or the page itself.
    const scroller=()=>{
      for(let p=root.parentElement;p;p=p.parentElement){
        const o=typeof getComputedStyle==='function'?getComputedStyle(p).overflowY:'';
        if((o==='auto'||o==='scroll')&&p.scrollHeight>p.clientHeight)return p}
      return typeof document==='undefined'?null:document.scrollingElement};
    const rowOf=id=>id?[...(root.querySelectorAll?.('tbody [data-pair],tbody [data-list]')||[])].find(b=>(b.dataset.pair||b.dataset.list)===id):null;
    const again=sel=>root.querySelector?.(sel)?.focus?.();
    const detail=()=>state.pair||state.list;
    // Leaving a list for a pair keeps the list as it stands: how many rows it shows and how far it is scrolled.
    const open=(what,id)=>{
      if(!detail())state.back={more:state.more,top:scroller()?.scrollTop??null,row:id};
      state.from=id;state.pair=what==='pair'?id:'';state.list=what==='list'?id:'';state.miss='';state.more=ROWS;draw();
      const s=scroller();if(s&&typeof document!=='undefined'&&s!==document.scrollingElement)s.scrollTop=0;else root.scrollIntoView?.({block:'start'});
      root.querySelector?.('[data-all]')?.focus?.({preventScroll:true})};
    // Back in the list: as many rows as before, scrolled as before, the keyboard on the row just read (or on the
    // row the reader left the list by, if the list does not show that one).
    const back=()=>{
      const b=state.back,from=state.from;state.pair='';state.list='';state.more=b?b.more:STEP;draw();state.back=null;state.from='';
      const s=scroller();if(s&&b&&b.top!=null)s.scrollTop=b.top;
      const row=rowOf(from)||rowOf(b&&b.row);
      if(row){row.scrollIntoView?.({block:'nearest'});row.focus?.({preventScroll:true})}else again('.nm-in')};
    root.addEventListener('click',e=>{
      if(!input)return;const at=s=>e.target.closest?.(s);let b;
      if((b=at('[data-ch]'))){
        const ci=+b.dataset.ch;if(!lines||!T||!T.r||!X.chapters[ci])return;
        const occ=(T.r.n?[...T.r.occ[0],...T.r.occ[1]]:T.r.occ).filter(o=>X.where.get(o.v).ci===ci).sort((x,y)=>place(X,x)[0]-place(X,y)[0]||place(X,x)[1]-place(X,y)[1]);
        if(b.dataset.of!==(T.p||T.l).id)return;
        lines(occ.map(hit),'Word pairs: “'+T.r.label+'” in '+chapterName(ci));return}
      if((b=at('[data-read]'))){if(lines&&T&&T.kind==='pair'&&T.r){const d=+b.dataset.read?1:0;lines(T.r.occ[d].map(hit),'Word pairs: “'+label(T.p,d)+'”')}return}
      if((b=at('[data-inner]'))){if(lines&&T&&T.kind==='pair'&&T.r)lines([...T.r.occ[0],...T.r.occ[1]].filter(o=>o.inner).sort((x,y)=>place(X,x)[0]-place(X,y)[0]||place(X,x)[1]-place(X,y)[1]).map(hit),'Word pairs: “'+T.r.label+'” joined to more words');return}
      if((b=at('[data-inlists]'))){if(lines&&T&&T.kind==='pair'&&T.inl)lines(T.inl.map(hit),'Word pairs: longer lists with “'+T.also[0][0]+'” and “'+T.also[1][0]+'”');return}
      if((b=at('[data-order]'))){if(lines&&T&&T.kind==='list'&&T.rows[+b.dataset.order]){const x=T.rows[+b.dataset.order];lines(x.occ.map(hit),'Word pairs: “'+orderLabel(x.o)+'”')}return}
      if((b=at('[data-all]'))){back();return}
      if((b=at('[data-pair]'))){if(X.W.pairs.has(b.dataset.pair))open('pair',b.dataset.pair);return}
      if((b=at('[data-list]'))){if(X.W.lists.has(b.dataset.list))open('list',b.dataset.list);return}
      if((b=at('[data-clear]'))){state.word='';state.least=LEAST[state.tab];state.more=STEP;draw();again('.nm-in');return}
      if((b=at('[data-tab]'))){
        if(!TABS.includes(b.dataset.tab)||state.tab===b.dataset.tab)return;
        state.tab=b.dataset.tab;state.least=LEAST[state.tab];state.sort='n';state.rev=false;state.more=STEP;draw();again('[data-tab="'+state.tab+'"]');return}
      if((b=at('[data-sort]'))){
        if(!SORTS.includes(b.dataset.sort))return;
        if(state.sort===b.dataset.sort)state.rev=!state.rev;else{state.sort=b.dataset.sort;state.rev=false}
        state.more=STEP;draw();again('[data-sort="'+state.sort+'"]');return}
      if((b=at('[data-more]'))){
        const had=state.more;state.more+=detail()?ROWS:STEP;draw();
        // the keyboard goes to the first of the rows just added
        if(detail()){const ls=[...(root.querySelectorAll?.('.wp-also')||[])].map(s=>[...s.querySelectorAll('[data-pair]')][had]).filter(Boolean);(ls[0]||root.querySelector?.('[data-all]'))?.focus?.()}
        else{const rows=[...(root.querySelectorAll?.('tbody [data-pair],tbody [data-list]')||[])];(rows[had]||rows[rows.length-1])?.focus?.()}}
    });
    root.addEventListener('change',e=>{
      if(!input)return;const s=e.target.closest?.('[data-set]');if(!s)return;
      if(s.dataset.set==='kind'&&KIND_IDS.includes(s.value))state.kind=s.value;
      else if(s.dataset.set==='join'&&JOIN_IDS.includes(s.value))state.join=s.value;
      else if(s.dataset.set==='least'&&LEASTS.includes(+s.value))state.least=+s.value;
      else return;
      state.more=STEP;draw();again('[data-set="'+s.dataset.set+'"]');
    });
    root.addEventListener('submit',e=>{
      e.preventDefault?.();if(!input)return;
      // a word asked for is shown with all it is joined with, also what stands once
      state.word=String(e.target.elements?.nm?.value??root.querySelector?.('.nm-in')?.value??'').trim();state.least=state.word?1:LEAST[state.tab];state.more=STEP;draw();again('.nm-in');
    });
    return {
      // show({verses,all,tab,pair,list,kind,join,least,sort,rev,more,word}): pair and list are the ids a link keeps
      show(next){
        const tab=next.tab??'pairs',kind=next.kind??'words',join=next.join??'any',least=next.least??LEAST[tab],sort=next.sort??'n';
        if(!TABS.includes(tab)||!KIND_IDS.includes(kind)||!JOIN_IDS.includes(join)||!LEASTS.includes(least)||!SORTS.includes(sort)){input=null;state=null;X=null;T=null;throw Error(WRONG)}
        input=next;const pair=fold(String(next.pair||'').trim()),list=pair?'':fold(String(next.list||'').trim());
        state={tab:list?'lists':tab,pair,list,kind,join,least,sort,rev:!!next.rev,word:String(next.word||'').trim(),miss:'',more:Math.max(pair||list?ROWS:STEP,+next.more||0),back:null,from:pair||list};draw();
      },
      reset(){input=null;state=null;X=null;T=null;root.innerHTML=''},
      figures:()=>!input?null:{tab:state.tab,pair:state.pair,list:state.list,kind:state.kind,join:state.join,least:state.least,sort:state.sort,rev:state.rev,more:state.more,word:state.word,
        rows:T?(T.kind==='pairs'||T.kind==='lists'?Math.min(state.more,T.rows.length):T.rows.length):0,of:T&&(T.kind==='pairs'||T.kind==='lists')?T.rows.length:0,
        ...(T&&T.kind==='pair'&&T.r?{usual:T.r.n[0],other:T.r.n[1],inner:T.r.inner,listed:T.r.listed,chapters:T.r.ch.size,lists:T.inl.length}:{}),
        ...(T&&T.kind==='list'&&T.r?{times:T.r.total,orders:T.r.orders.length,chapters:T.r.ch.size}:{})},
      // The whole list for a download.
      table(){
        if(!T)return [];
        if(T.kind==='pairs')return [['Pair, in its usual order','Kind of word','Times','In the usual order','In the other order','Interval from','Interval to','First place'],
          ...T.rows.map(r=>[r.label,KIND.get(r.p.kind)[1],r.total,r.n[0],r.n[1],pct(r.interval[0]),pct(r.interval[1]),ref(r.first.v)])];
        if(T.kind==='lists')return [['List, in its commonest order','Kind of word','Times','Orders','First place'],...T.rows.map(r=>[r.label,KIND.get(r.l.kind)[1],r.total,r.orders.length,ref(r.first.v)])];
        if(T.kind==='pair'&&T.r)return [['Order','Times'],[label(T.p,0),T.r.n[0]],[label(T.p,1),T.r.n[1]]];
        if(T.kind==='list'&&T.r)return [['Order','Times','First place'],...T.rows.map(x=>[orderLabel(x.o),x.n,ref(x.occ[0].v)])];
        return [];
      }
    };
  }
  return Object.assign(make,{whole,index,pairsIn,listsIn,sorted,label,words,orderLabel,listLabel,wilson,KIND_IDS,JOIN_IDS,LEASTS,SORTS,TABS,STEP,ROWS,DARK,LEAST});
})();
if(typeof module!=='undefined')module.exports=makePairs;
