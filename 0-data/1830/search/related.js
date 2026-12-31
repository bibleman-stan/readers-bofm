'use strict';
// Related words: widen a search of one word to words a dictionary ties to it (F210; Stan, 30 Dec 2026: "some
// sort of semantic equivalance search so when i search on faith, i am getting believe, belief, etc.").
// ClAM, 2026-12-30.
// The ties come from WordNet 3.0 alone, through related-data.js (made by related-build.py; the licence is at
// the head of that file and is shown here in full). Nobody and nothing chooses a sense: every sense of the word,
// except those the builder leaves out by its three named steps, is listed in WordNet's order under WordNet's
// definition, with its identifier, and under it the related words
// THAT OCCUR IN THIS TEXT, each with its count: same family, same sense, near in meaning, broader (with the
// broader word's own family), opposite, and narrower (closed until opened).
// Nothing is ticked beforehand and nothing is added unseen: the reader ticks words, the page shows the search it
// would run and how many places it finds, and only then a button runs it.
// The page gives run(query) and data(): the table, or a promise of it, so that it is fetched only when asked for.
// Counts are of dictionary word and class in the verses given (lemma, upos of the public parse).
const makeRelated=(()=>{
  const low=s=>s.toLowerCase(),classes={NOUN:'noun',VERB:'verb',ADJ:'adjective',ADV:'adverb'},shownSenses=5;
  const counted=new WeakMap();
  function counts(verses){
    let m=counted.get(verses);if(m)return m;
    m=new Map();for(const v of verses)for(const t of v.tokens)if(classes[t.pos]){const k=low(t.lemma)+'\t'+t.pos;m.set(k,(m.get(k)||0)+1)}
    counted.set(verses,m);return m;
  }
  // The dictionary words (with class) that a one-word search found, the one with most hits first.
  function subjects(query,hits){
    const q=query.trim().replace(/\s+/g,' ');
    if(!/^[\p{L}\p{N}’'-]+$/u.test(q)&&!/^lemma:[\p{L}\p{N}’'-]+(?: pos:[A-Z]+)?(?: form:[\p{L}\p{N}’'-]+)?$/u.test(q))return [];
    const m=new Map();
    for(const h of hits)if(!h.linked?.length&&classes[h.t.pos]){const k=low(h.t.lemma)+'\t'+h.t.pos;m.set(k,(m.get(k)||0)+1)}
    return [...m].sort((a,b)=>b[1]-a[1]||a[0].localeCompare(b[0],'en')).map(([word,here])=>({word,here}));
  }
  // One sense as the page lists it: only words with a count in these verses, the most frequent first.
  function sense(D,n,row){
    const [id,gloss,family,same,near,broader,opposite,narrower]=row,have=i=>n.get(D.words[i])>0,by=(a,b)=>n.get(D.words[b])-n.get(D.words[a])||a-b;
    const list=x=>x.filter(have).sort(by);
    const s={id,gloss,family:list(family),same:list(same),near:list(near),opposite:list(opposite),narrower:list(narrower),
      broader:broader.filter(([w])=>have(w)).sort((a,b)=>by(a[0],b[0])).map(([w,f])=>[w,list(f)])};
    s.size=s.family.length+s.same.length+s.near.length+s.opposite.length+s.narrower.length+s.broader.length;
    return s;
  }
  function lookup(D,verses,word){
    const i=D.words.indexOf(word),n=counts(verses);
    return (i<0?[]:D.senses[i]||[]).map(r=>sense(D,n,r)).filter(s=>s.size);
  }
  // The widened search, in the page's language: the search as the reader made it comes first and is never
  // rewritten (smote stays smote); then the ticked words, lemma:a|b pos:CLASS, one part per class and a new
  // part whenever the list of words would pass the engine's limit for one value; all joined by OR.
  const valueLimit=128,queryLimit=500;
  function query(base,words){
    const by=new Map(),parts=[base.trim()];
    for(const w of words){const [l,p]=w.split('\t');if(!by.has(p))by.set(p,[]);by.get(p).push(l)}
    for(const [p,ls] of by){
      let part=[];
      for(const l of ls){if(part.length&&[...part,l].join('|').length>valueLimit){parts.push('lemma:'+part.join('|')+' pos:'+p);part=[]}part.push(l)}
      parts.push('lemma:'+part.join('|')+' pos:'+p);
    }
    return parts.join(' OR ');
  }
  function make({root,esc,fmt,run,data}){
    let input=null,D=null,state=null,failed=false;
    const name=(w,base)=>{const [l,p]=w.split('\t');return esc(l)+(base&&p===base.split('\t')[1]&&l!==base.split('\t')[0]?'':' <small>'+classes[p]+'</small>')};
    function draw(){
      if(!input)return;
      const subs=subjects(input.query,input.hits);
      if(!subs.length){root.innerHTML='';root.hidden=true;return}
      root.hidden=false;
      if(!state.open){
        root.innerHTML='<button class="rel-open" data-act="open" aria-expanded="false">Related words for “'+esc(subs[0].word.split('\t')[0])+'” <small>from a dictionary of modern English</small></button>'+
          (failed?'<p class="note">The list of related words could not be loaded. <button data-act="open">Try again</button></p>':'');
        return;
      }
      if(!D){root.innerHTML='<p class="note" role="status">Reading the list of related words…</p>';return}
      const n=counts(input.verses),tick=new Set(state.ticked);
      const box=(i,base)=>'<label class="rel-pick"><input type="checkbox" data-w="'+i+'"'+(tick.has(i)?' checked':'')+'> '+name(D.words[i],base)+' <span class="n">'+fmt(n.get(D.words[i]))+'</span></label>';
      const row=(label,items,cls='')=>items.length?'<div class="rel-row '+cls+'"><span class="rel-kind">'+label+'</span><span class="rel-words">'+items.join('')+'</span></div>':'';
      let html='<div class="rel-head"><h3>Related words</h3><button data-act="close" aria-expanded="true">Close</button></div>'+
        '<p class="note">Choose other words to search for. These suggestions come from WordNet, a dictionary of modern English. Some meanings may not fit this book: charity does not lead to love. '+
        'The numbers count every use of the word in that word class, including its other meanings. Check the verses to see which uses belong together.</p>';
      let any=false;
      for(const sub of subs){
        const senses=lookup(D,input.verses,sub.word);
        html+='<section class="rel-word"><h4>'+name(sub.word)+' <span class="n">'+fmt(n.get(sub.word)||0)+(n.get(sub.word)===1?' place':' places')+'</span></h4>';
        // Meanings the dictionary gives the word that have no related word here are counted, not hidden.
        // "The dictionary does not have this word" is said only when that is so: a word whose senses are all
        // left out, or tie it to nothing here, is in the dictionary.
        const known=D.meanings[D.words.indexOf(sub.word)],bare=(known||0)-senses.length;
        if(!senses.length){html+='<p class="note">'+(known===undefined?'The dictionary does not have this word.':'No related words are available here.')+'</p></section>';continue}
        any=true;
        const one=s=>'<div class="rel-sense"><p class="rel-def">'+esc(s.gloss)+' <small title="The identifier of this sense in WordNet 3.0">'+esc(s.id)+'</small></p>'+
          row('Same family',s.family.map(i=>box(i,sub.word)))+row('Same dictionary meaning',s.same.map(i=>box(i,sub.word)))+row('Near in meaning',s.near.map(i=>box(i,sub.word)))+
          row('Broader',s.broader.map(([w,f])=>'<span class="rel-broad">'+box(w,sub.word)+(f.length?'<span class="rel-fam">its family: '+f.map(i=>box(i,sub.word)).join('')+'</span>':'')+'</span>'))+
          row('Opposite',s.opposite.map(i=>box(i,sub.word)),'opposite')+
          (s.narrower.length?'<details class="rel-narrow"'+(state.wide.has(sub.word+s.id)?' open':'')+' data-id="'+esc(sub.word+s.id)+'"><summary>Narrower words · '+fmt(s.narrower.length)+'</summary>'+row('Narrower',s.narrower.map(i=>box(i,sub.word)))+'</details>':'')+'</div>';
        html+=senses.slice(0,shownSenses).map(one).join('');
        if(senses.length>shownSenses)html+='<details class="rel-more"'+(state.wide.has(sub.word)?' open':'')+' data-id="'+esc(sub.word)+'"><summary>'+fmt(senses.length-shownSenses)+' more '+(senses.length-shownSenses===1?'meaning':'meanings')+' of “'+esc(sub.word.split('\t')[0])+'”</summary>'+senses.slice(shownSenses).map(one).join('')+'</details>';
        if(bare>0)html+='<p class="note rel-bare">'+fmt(bare)+(bare===1?' more meaning has':' more meanings have')+' no related words here.</p>';
        html+='</section>';
      }
      // The search that would run, shown before it runs: the reader's own search, then the ticked words. Its
      // number of places is what the engine finds for exactly this search, not a sum of the counts above.
      const picked=[...tick].map(i=>D.words[i]),q=query(input.query,picked);
      let total=input.hits.length,problem='';
      if(picked.length){
        if(q.length>queryLimit)problem='This search is '+fmt(q.length)+' characters long and the page allows '+queryLimit+'. Untick some words.';
        else try{total=Concordance.windows(input.verses,q,false).hits.length}catch(e){problem=e.message}
      }
      // Only the search shown, and only when it can run, is ever run: the button's own state is not relied on.
      state.runnable=any&&picked.length&&!problem?q:null;
      if(any)html+='<div class="rel-run"><span class="note">'+(picked.length?'This search would run:':'Tick words above to widen the search. Now:')+'</span> <code>'+esc(q)+'</code> '+
        (problem?'<span class="rel-warn" role="status">'+esc(problem)+'</span> ':'<span class="n">'+fmt(total)+(total===1?' place':' places')+'</span> ')+
        '<button data-act="run" data-q="'+esc(q)+'"'+(picked.length&&!problem?'':' disabled')+'>Search '+(picked.length?'with '+fmt(picked.length)+(picked.length===1?' related word':' related words'):'')+'</button>'+
        (picked.length?' <button data-act="clear">Untick all</button>':'')+'</div>';
      html+='<details class="rel-how"'+(state.wide.has('how')?' open':'')+' data-id="how"><summary>How this list is made</summary>'+
        '<p class="note">We show dictionary meanings that have related words available in this text, in the dictionary’s own order and under its own definitions. No one has chosen which meaning fits this text. '+
          '“Same dictionary meaning” are words the dictionary puts in one set as “synonymous word forms that are interchangeable in some context”; “same family” are words related by their formation or by what they describe; “near in meaning” is for adjectives only; '+
          '“broader” and “narrower” are one step up or down in the dictionary’s order of kinds; “opposite” is the dictionary’s own pairing.</p>'+
        '<p class="note">Your own search stays as you made it, and each word you tick is searched in all its forms. Our choices: phrases of two or more words are left out; not suggested are the '+fmt(D.left.auxiliary.length)+' words the parse of this text uses as helping verbs ('+esc(D.left.auxiliary.join(', '))+') and the '+fmt(D.left.senses.length)+' words with more than '+D.many+' meanings of their class in the dictionary; names are not looked up. '+
          'Senses unsuitable for this reader’s audience are left out; the list is in the program. The number beside a word comes from the parse of this text, whose accuracy has not been measured.</p></details>'+
        '<div class="note rel-credit">Related words from '+esc(D.notice)+'. <details class="rel-licence"'+(state.wide.has('licence')?' open':'')+' data-id="licence"><summary>License</summary><pre>'+esc(D.licence)+'</pre><p>'+esc(D.cite)+'</p></details></div>';
      root.innerHTML=html;
    }
    async function open(){
      if(!state)return;
      const mine=state;state.open=true;failed=false;draw();
      if(D)return;
      let got=null;
      try{got=await data()}catch(e){got=null}
      if(got)D=got;                 // a table that arrives is good for every later search
      if(state!==mine)return;       // reset, or a new search, while it was on its way: that panel is left as it is
      if(!got){failed=true;state.open=false}
      draw();
    }
    root.addEventListener('click',e=>{
      const b=e.target.closest?.('[data-act]');if(!b)return;
      const act=b.dataset.act;
      if(act==='open')return open();
      if(act==='close'){state.open=false;draw();root.querySelector?.('.rel-open')?.focus();return}
      if(act==='clear'){state.ticked=[];state.runnable=null;draw();return}
      if(act==='run'&&state.runnable)run(state.runnable);
    });
    root.addEventListener('change',e=>{
      const c=e.target.closest?.('input[data-w]');if(!c)return;
      const i=+c.dataset.w;state.ticked=c.checked?[...new Set([...state.ticked,i])]:state.ticked.filter(x=>x!==i);
      draw();root.querySelector?.('input[data-w="'+i+'"]')?.focus();
    });
    // An opened list stays open when the panel is drawn again after a tick.
    root.addEventListener('toggle',e=>{const d=e.target;if(d?.dataset?.id!==undefined&&state){if(d.open)state.wide.add(d.dataset.id);else state.wide.delete(d.dataset.id)}},true);
    return {
      // A new search closes the panel and unticks everything: nothing carries over unseen.
      show(next){input=next;failed=false;state={open:false,ticked:[],wide:new Set()};draw()},
      reset(){input=null;state=null;root.innerHTML='';root.hidden=true},
      open,
      figures:()=>state&&{open:state.open,ticked:state.ticked.map(i=>D.words[i])}
    };
  }
  return Object.assign(make,{subjects,lookup,query,counts,valueLimit,queryLimit});
})();
if(typeof module!=='undefined')module.exports=makeRelated;
