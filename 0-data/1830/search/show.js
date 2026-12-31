'use strict';
// "Show me something" (F210, idea D). ClAM, 2026-12-31.
// One button: a press draws one finding from the lists that the other views already make, and shows it as a card
// with its numbers, the rule of its list, its name, and a way into the full view. Nothing new is counted here.
//
// The partners' limits:
//  - ClWiki: each finding shows its number, the rule that made its list and a way to the full table; the card never
//    calls a finding important, surprising or meaningful, and says nothing of who wrote what; a list's own warning
//    comes with it; nothing from the Lines view or any gold layer (w391).
//  - CodAM (after round two): "Open the full list at this row" has to land on the row. Every list's open names its row
//    (pair, from, their, word, passive), and the view shows that row, marks it and gives it the keyboard.
//  - CodWiki read the lists (wiki research/audits/2026-12-31-f210-samples/round2.md): an opening shows every printed
//    form where they differ and names the words passed over (more: a small line under the card's sentence); the
//    King James card shows the longest stretch the two passages share word for word, from this text (ClWiki); of a
//    stretch of more than MOST words the first FIRST are shown, and the card says how many words it has.
//  - CodAM: a finding has a name tied to the release of text and parse, and a link made on another release never
//    shows another finding without saying so; only lists with rows are drawn from; no finding comes twice in one
//    visit until its list is used up; a list is made only when it is drawn, so the page stays light; plain wording
//    ("Chosen at random from 82 examples ..."), the warning in sight.
//
// A list: {id,name,needs (a table the page must give, or ''),rule (what its rows are, with its floor),warn,
// rows(input) -> [{key,say,more (a small second line, or none),open,hits(),label}]}. key names the row by places of the text (book, verse, printed
// word), so that it means the same row as long as the text and its tables stand. open is what the page needs to
// show the full view at that row; hits() and label are for the page's lines. More lists are added here; a list's
// id and the form of its keys never change once published.
// Load compare.js, repeats.js and repetitions.js before this file. The page gives open(what) and lines(hits,label).
// Three lists use a view of their own (chapter.js, echoes.js, patterns.js) and are left out where that file is not loaded.
// The King James list needs the table of shared wording, which is large: the page gives it when it has already
// loaded it in the visit, so that a chance card does not make every reader fetch it (CodAM: the page stays light).
// A link is a request for its finding: makeShow.needs(id) names the table the link's list needs ('repeats', 'echoes'
// or ''), so that the page can load it before it calls show with that id.
const makeShow=(()=>{
  const need=(g,file)=>typeof g!=='undefined'&&g?g:typeof require!=='undefined'?require(file):null;
  const C=need(typeof makeCompare!=='undefined'?makeCompare:null,'./compare.js'),R=need(typeof makeRepeats!=='undefined'?makeRepeats:null,'./repeats.js'),
    Rp=need(typeof makeRepetitions!=='undefined'?makeRepetitions:null,'./repetitions.js');
  const lazy=(get,file)=>{let v;return ()=>v===undefined?(v=need(get(),file)):v};
  const Ch=lazy(()=>typeof makeChapter!=='undefined'?makeChapter:null,'./chapter.js'),E=lazy(()=>typeof makeEchoes!=='undefined'?makeEchoes:null,'./echoes.js'),
    P=lazy(()=>typeof makePatterns!=='undefined'?makePatterns:null,'./patterns.js');
  const FLOOR={one:12,open:3,cross:3,kjv:5,passive:10},WINDOW=30,PLACES=3,EG=12,COMMON=Rp.COMMON,LONG=3,MOST=30,FIRST=20,KINDS=new Set(['NOUN','VERB','ADJ']);
  const fold=x=>x.toLowerCase().replace(/[‘’]/g,"'"),times=n=>n===1?'once':n===2?'twice':n.toLocaleString('en-US')+' times';
  // a small generator with a seed (mulberry32), so that a check can draw the same cards again
  const rand=seed=>{let a=seed>>>0;return ()=>{a=(a+0x6D2B79F5)>>>0;let t=a;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return ((t^(t>>>14))>>>0)/4294967296}};
  const at=(all,i,k)=>all[i].book+' '+all[i].ref+'.'+k;
  const LISTS=[
    {id:'one',name:'Repeated wording that differs in one place',needs:'repeats',
      rule:'pairs of passages with repeated wording that differ in exactly one place and have at least '+FLOOR.one+' words alike, outside the chapters that mostly match King James chapters',
      warn:'A difference does not show that either passage was changed. Read both places: words outside the compared stretch can differ too.',
      rows({all,repeats}){
        const out=[];
        for(const m of R.read(repeats,all).matches){
          if(m.whole)continue;
          const A=C.ours(all,m.a0,m.ak0,m.a1,m.ak1),B=C.ours(all,m.b0,m.bk0,m.b1,m.bk1),ops=C.align(A.items,B.items);if(!ops)continue;
          const s=C.sum(A.items,B.items,ops);if(s.places!==1||s.same<FLOOR.one)continue;
          const q=C.rows(A.items,B.items,ops)[0],label=R.label(m,all);
          out.push({key:at(all,m.a0,m.ak0)+'-'+at(all,m.a1,m.ak1)+'~'+at(all,m.b0,m.bk0)+'-'+at(all,m.b1,m.bk1),label,hits:()=>R.hits(m,all),
            say:label+': '+s.same+' words alike, and one place differs: '+(q.first&&q.second?'“'+q.first+'” in the first passage, “'+q.second+'” in the second':q.first?'“'+q.first+'” in the first passage only':'“'+q.second+'” in the second passage only')+'.',
            open:{view:'changes',what:'one',pair:[m.a0,m.ak0,m.a1,m.ak1,m.b0,m.bk0,m.b1,m.bk1]}});
        }
        return out;
      }},
    {id:'open',name:'Sentences that open alike',needs:'',
      // On the first count 111 of the 149 rows opened with "it came to pass" in some form: an opening whose first two words open more
      // than COMMON sentences of the text is passed over here; the full list leaves them out too while its box is ticked (the same number).
      rule:'rows of '+FLOOR.open+' sentences or more, one after another, that open with the same two words or more; an opening whose first two words open more than '+COMMON+' sentences of this text is passed over, and that choice is ours',
      warn:'Most of these are chance or habit. Whether a repetition was meant is for the reader to judge.',
      rows({all}){
        const T=Rp.read(all),W=T.W;
        return Rp.series(T,'sentence','open').filter(s=>s.units.length>=FLOOR.open&&s.freq<=COMMON).map(s=>{
          const a=s.units[0].a,b=s.units[s.units.length-1].b,where=Rp.ref(T,a,b);
          return {key:at(all,W[a].i,W[a].k)+'-'+at(all,W[b].i,W[b].k),label:where+', opening alike',hits:()=>s.marks.map(m=>Rp.hit(T,m[0],m[m.length-1])),
            say:where+': '+s.units.length+' sentences in a row open with “'+Rp.wording(T,s)+'”.',more:Rp.passed(T,s),
            open:{view:'repetitions',kind:'open',unit:'sentence',from:[W[a].i,W[a].k]}}});
      }},
    {id:'cross',name:'Words in reverse order',needs:'',
      rule:'places where '+FLOOR.cross+' words or more return in reverse order within '+WINDOW+' printed words',
      warn:'Most such places are chance. In one book of 150,000 words the authors of the method counted 66,000 of them and one real chiasmus. This list does not say which ones were meant.',
      rows({all}){
        const T=Rp.read(all),W=T.W;
        return Rp.crossings(T,WINDOW).filter(c=>c.n>=FLOOR.cross).map(c=>{
          const where=Rp.ref(T,c.a,c.b),marks=c.pairs.flatMap(p=>[p.a,p.b]).sort((p,q)=>p-q);
          return {key:at(all,W[c.a].i,W[c.a].k)+'-'+at(all,W[c.b].i,W[c.b].k),label:where+', words in reverse order',hits:()=>marks.map(x=>Rp.hit(T,x)),
            say:where+': '+c.n+' words return in reverse order within '+c.span+' printed words: '+c.pairs.map(p=>W[p.a].text.match(Rp.WORD)[0]).join(', ')+'.',
            open:{view:'repetitions',kind:'cross',window:WINDOW,least:FLOOR.cross,from:[W[c.a].i,W[c.a].k]}}});
      }},
    // The word that marks a chapter most, by the chapter page's own score and floors. A word that the parse tags as a
    // name in more than half of its places in the chapter is passed over, as the chapter page lists names apart; and so
    // is a word that the parse does not most often tag as a noun, verb or adjective in the whole text (ClWiki: on the
    // first count 56 of 227 chapters drew a word such as "we", "shall" or "wherefore", and such a card says little).
    {id:'chapter',name:'A word that marks a chapter',needs:'',lib:Ch,
      rule:()=>'for each chapter of '+Ch().SHORT+' printed words or more, the noun, verb or adjective that marks it most by the score of the chapter page ('+Ch().FLOOR+' or more), used at least '+Ch().MIN+' times there; words mostly tagged as names in the chapter, and other kinds of word, are passed over, and that choice is ours',
      warn:'A count shows which word a chapter uses often. It does not show what the chapter is about.',
      rows({all}){
        const M=Ch(),L=M.layout(all),out=[],tags=new Map();
        for(const v of all)for(const t of v.tokens){if(t.pos==='PUNCT'||!t.lemma||t.lemma==='_'||!v.words[t.w])continue;const l=fold(t.lemma);let m=tags.get(l);if(!m)tags.set(l,m=new Map());m.set(t.pos,1+(m.get(t.pos)||0))}
        const kind=l=>[...tags.get(l)].sort((a,b)=>b[1]-a[1]||(a[0]<b[0]?-1:1))[0][0];
        for(const c of L.chapters){
          if(c.words<M.SHORT)continue;
          const names=new Map();for(const v of c.verses)for(const t of v.tokens)if(t.pos==='PROPN'&&t.lemma&&v.words[t.w]){const l=fold(t.lemma);names.set(l,1+(names.get(l)||0))}
          const m=M.marked(L,c,{limit:Infinity}).find(m=>(names.get(m.lemma)||0)*2<=m.n&&KINDS.has(kind(m.lemma)));if(!m)continue;
          const where=c.book+' '+c.ch,rest=m.all-m.n;
          out.push({key:where+'.'+m.lemma,label:where+', “'+m.lemma+'”',
            hits:()=>c.verses.flatMap(v=>v.tokens.filter(t=>t.pos!=='PUNCT'&&t.lemma&&v.words[t.w]&&fold(t.lemma)===m.lemma).map(t=>({v,t,last:t.w,display:t,linked:[]}))),
            say:where+': the dictionary word “'+m.lemma+'” stands '+times(m.n)+' in this chapter and '+(rest?times(rest)+' in the rest of the text':'nowhere else in the text')+'.',
            open:{view:'chapter',book:c.book,chapter:c.ch,word:m.lemma}});
        }
        return out;
      }},
    // Wording shared with the King James Bible, with the settings the King James page starts with (the chapters that
    // mostly match left out; the rarest shared run in PLACES places or fewer) and a floor of shared runs.
    {id:'kjv',name:'Wording shared with the King James Bible',needs:'echoes',lib:E,
      rule:'passages that share wording with the King James Bible: at least '+FLOOR.kjv+' shared runs, the rarest of them in '+PLACES+' places of the King James Bible or fewer, outside the chapters that mostly match King James chapters',
      warn:'Shared wording does not show how it came about.',
      rows({all,echoes}){
        const M=E(),kj=(i,k)=>echoes.books[echoes.verses[i][0]]+' '+echoes.verses[i][1]+'.'+k;
        return M.read(echoes,all).matches.filter(m=>!m.whole&&m.rarest<=PLACES&&m.runs>=FLOOR.kjv).map(m=>{
          const label=M.ours(m,all)+' and '+M.theirs(m,echoes);
          // the longest stretch is found when the card is drawn, not for every row of the list. ClWiki: the card's
          // sentence ends with the quotation, which is the finding; the counts stand in the small line under it
          // (in the sentence itself only where the two passages share no stretch of LONG words).
          const counts=m.runs+' shared runs; '+(m.rarest===1?'at least one stands nowhere else in the King James Bible':'the rarest stands in '+m.rarest+' places of the King James Bible')+'.';
          let L=null;const long=()=>{if(!L){L=M.longest(m,echoes,all);if(L.n>MOST)L=M.longest(m,echoes,all,FIRST)}return L};
          return {key:at(all,m.a0,m.ak0)+'-'+at(all,m.a1,m.ak1)+'~'+kj(m.b0,m.bk0)+'-'+kj(m.b1,m.bk1),label,hits:()=>M.hits(m,all),
            get say(){const L=long();return label+' in the King James Bible'+(L.n<LONG?': '+counts:L.shown<L.n?'. The longest stretch they share word for word has '+L.n+' words and begins: “'+L.text+' …”':'. The longest stretch they share word for word: “'+L.text+'”.')},
            get more(){return long().n<LONG?'':counts[0].toUpperCase()+counts.slice(1)},
            open:{view:'echoes',places:PLACES,chapters:true,from:[m.a0,m.ak0],their:[m.b0,m.bk0]}}});
      }},
    // A verb that the parse mostly reads as passive: of the places where its dictionary word is tagged a verb, more
    // than half have a passive subject (nsubj:pass, csubj:pass) or a passive helper (aux:pass) attached, as the
    // "What goes with this verb?" page reads them. The rows stand in the order in which the verbs first come in the text.
    // ClWiki: a place with no helper word rests on the parser alone, so a verb counts only when its places with a
    // helper are by themselves more than half; and the row shows what passive means by the words of the first place
    // that has a helper: from the helper to the verb, with the whole subject when that keeps it to EG words.
    {id:'passive',name:'A verb mostly read as passive',needs:'',lib:P,
      rule:'verbs that stand in at least '+FLOOR.passive+' places and that the parse reads as passive in more than half of them (a passive subject or a passive helper word attached to the verb); a verb that passes the half only through places with no helper word is left out',
      warn:'This follows the parse, and the parse can be wrong at a place.',
      rows({all}){
        const M=P(),by=new Map();
        for(const v of all)for(const t of v.tokens){
          if(t.pos!=='VERB'||!t.lemma||t.lemma==='_'||!v.words[t.w])continue;
          const l=fold(t.lemma);let e=by.get(l);if(!e)by.set(l,e={lemma:l,n:0,helped:0,eg:null,hits:[]});e.n++;
          const f=M.frame(t);if(!f.passive&&!f.core.some(p=>p.rel==='nsubj:pass'||p.rel==='csubj:pass'))continue;
          e.hits.push({v,t,last:t.w,display:t,linked:[]});if(f.passive){e.helped++;if(!e.eg)e.eg={v,t,f}}
        }
        const words=({v,t,f})=>{
          const h=(t.kids||[]).find(k=>k.rel==='aux:pass'&&v.words[k.w]),s=f.core.find(p=>p.rel==='nsubj:pass');let a=Math.min(h?h.w:t.w,t.w),b=Math.max(h?h.w:t.w,t.w);
          if(s&&v.words[s.t.w]){let lo=s.t.w,hi=s.t.w;const walk=(x,d)=>{if(d<40)for(const k of x.kids||[]){if(v.words[k.w]){lo=Math.min(lo,k.w);hi=Math.max(hi,k.w)}walk(k,d+1)}};walk(s.t,0);
            if(Math.max(b,hi)-Math.min(a,lo)<EG){a=Math.min(a,lo);b=Math.max(b,hi)}}
          return v.text.slice(v.words[a].start,v.words[b].end).replace(/[^\p{L}\p{N}]+$/u,'');
        };
        return [...by.values()].filter(e=>e.n>=FLOOR.passive&&e.helped*2>e.n).map(e=>({key:e.lemma,label:'“'+e.lemma+'”, places read as passive',hits:()=>e.hits,parts:{passive:e.hits.length,helped:e.helped,all:e.n},
          say:'The verb “'+e.lemma+'”: the parse reads '+e.hits.length+' of its '+e.n+' places as passive, as in “'+words(e.eg)+'” ('+e.eg.v.book+' '+e.eg.v.ref+').',open:{view:'patterns',verb:e.lemma,passive:true}}));
      }}
  ];
  const ruleOf=l=>typeof l.rule==='function'?l.rule():l.rule;
  const BY=new Map(LISTS.map(l=>[l.id,l]));
  // A finding's name: the release of text and parse, the list, the row's key. The release has no "/" in it.
  const name=(release,list,key)=>release+'/'+list+'/'+key;
  function parse(id){const s=String(id),a=s.indexOf('/'),b=s.indexOf('/',a+1);return a<1||b<0?null:{release:s.slice(0,a),list:s.slice(a+1,b),key:s.slice(b+1)}}

  function make({root,esc,fmt,open,lines}){
    let input=null,state=null,rng=null;const made=new Map(),seen=new Map();
    const rows=l=>{if(!made.has(l.id))made.set(l.id,l.rows(input));return made.get(l.id)};
    const can=l=>(!l.needs||!!input[l.needs])&&(!l.lib||!!l.lib());
    // one finding not yet seen in this visit, from a list that has rows: first the list, then the row, each with
    // equal chance; null when no list has a row. The finding on the card never comes again at once (ClWiki): a list
    // that is used up starts again with another row, and a list whose only row is on the card is passed over; only
    // when that row is the one finding there is does it come again.
    function pick(){
      const live=LISTS.filter(can),now=state&&state.at?state.at.list:null,key=now?rows(now)[state.at.i].key:'';
      let only=null;
      while(live.length){
        const x=Math.floor(rng()*live.length),l=live[x],all=rows(l);
        if(!all.length){live.splice(x,1);continue}
        if(l===now&&all.length===1){only={list:l,i:0};live.splice(x,1);continue}
        let had=seen.get(l.id);if(!had)seen.set(l.id,had=new Set());if(had.size>=all.length)had.clear();
        const fresh=[];all.forEach((r,i)=>{if(!had.has(r.key)&&!(l===now&&r.key===key))fresh.push(i)});
        const i=fresh[Math.floor(rng()*fresh.length)];had.add(all[i].key);return {list:l,i};
      }
      return only;
    }
    function draw(){
      const lead='<p class="lead">Show me something</p><p class="second">One finding from the lists that this page makes by rule, chosen at random.</p>';
      if(!input){root.innerHTML='';return}
      const again='<button class="ec-more" data-next="1">'+(state.at?'Another':'Show me something')+'</button>';
      const stale=state.other?'<p class="note sh-stale">This link was made on another release of the text and parse ('+esc(state.other)+'); this page has '+esc(input.release)+'. '+
        (state.at?'The finding with the same name on this release is shown; it can differ from the one the link was made for.':'')+'</p>':'';
      if(!state.at){root.innerHTML=lead+stale+(state.lost?'<p class="note sh-lost">The finding of this link is not in the lists of this release.</p>':'')+
        (state.none?'<p class="note">No list has a row for this text.</p>':'')+'<p class="sh-acts">'+again+'</p>';return}
      const {list:l,i}=state.at,all=rows(l),r=all[i];
      root.innerHTML=lead+stale+'<section class="sh-card"><p class="sh-kind">'+esc(l.name)+'</p><p class="sh-say">'+esc(r.say)+'</p>'+(r.more?'<p class="note sh-more">'+esc(r.more)+'</p>':'')+
        '<p class="note rv-warn">'+esc(l.warn)+'</p>'+
        '<p class="note sh-rule">Chosen at random from '+fmt(all.length)+' '+(all.length===1?'example':'examples')+': '+esc(ruleOf(l))+'. This is number '+fmt(i+1)+' of them in the order of the text.</p>'+
        '<p class="sh-acts"><button class="ec-more" data-read="1">Read it in the text</button> <button class="ec-more" data-open="1">Open the full list at this row</button> '+again+'</p>'+
        '<p class="sh-id">Finding '+esc(name(input.release,l.id,r.key))+'</p></section>';
    }
    root.addEventListener('click',e=>{
      const on=s=>e.target.closest?.(s);
      if(on('[data-next]')){api.next();root.querySelector?.('[data-next]')?.focus();return}
      if(!state?.at)return;const {list:l,i}=state.at,r=rows(l)[i];
      if(on('[data-read]')){lines(r.hits(),r.label);return}
      if(on('[data-open]'))open({...r.open,finding:name(input.release,l.id,r.key)});
    });
    const api={
      // show({verses,repeats,echoes,release,id,seed}): verses is the whole text; repeats the table of repeated wording,
      // echoes the table of wording shared with the King James Bible, given when the page has it loaded (a
      // list that needs a table the page did not give is left out); release names text and parse (as in the page's
      // foot); id a finding's name from a link; seed a number for the draws (the page gives the clock's).
      // With no id nothing is drawn until the button is pressed.
      show(next){
        if(!next.verses)throw Error('The verses are missing.');
        const release=String(next.release||'');if(!release||release.includes('/'))throw Error('The release of text and parse is missing.');
        let want=null;if(next.id!==undefined&&next.id!==''){want=parse(next.id);if(!want||!BY.has(want.list))throw Error('Not the name of a finding: '+next.id)}
        input={all:next.verses,repeats:next.repeats||null,echoes:next.echoes||null,release};made.clear();seen.clear();rng=rand(next.seed===undefined?1:+next.seed);
        state={at:null,other:'',lost:false,none:false};
        if(want){
          const l=BY.get(want.list);if(want.release!==release)state.other=want.release;
          const i=can(l)?rows(l).findIndex(r=>r.key===want.key):-1;
          if(i<0)state.lost=true;else{state.at={list:l,i};seen.set(l.id,new Set([want.key]))}
        }
        draw();
      },
      next(){if(!input)return;const p=pick();state={at:p,other:'',lost:false,none:!p};draw()},
      reset(){input=null;state=null;made.clear();seen.clear();root.innerHTML=''},
      // What a link has to carry to show the same card again (id), and the numbers on the card.
      figures(){
        if(!input||!state)return null;if(!state.at)return {id:'',release:input.release,lost:state.lost,other:state.other};
        const {list:l,i}=state.at,all=rows(l);return {id:name(input.release,l.id,all[i].key),release:input.release,list:l.id,number:i+1,of:all.length,lost:false,other:state.other};
      }
    };
    return api;
  }
  return Object.assign(make,{LISTS:LISTS.map(l=>({id:l.id,name:l.name,needs:l.needs,get rule(){return ruleOf(l)},warn:l.warn})),rows:(id,input)=>BY.get(id).rows(input),needs:id=>{const w=parse(id);return w&&BY.has(w.list)?BY.get(w.list).needs:''},FLOOR,WINDOW,PLACES,COMMON,rand,nameOf:name,parse});
})();
if(typeof module!=='undefined')module.exports=makeShow;
