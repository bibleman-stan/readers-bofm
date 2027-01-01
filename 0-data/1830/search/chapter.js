'use strict';
// "A page for a chapter": what one chapter holds, set beside the rest of the text (F210). ClAM, 2026-12-30.
// For a reader who starts from a place and not from a word. Everything on the page is a count that the reader can
// repeat with the page's own searches, and every word and wording on it opens its lines in the chapter.
//  - Words that mark the chapter: the score of the page's "Compare books", (rate here + k) / (rate elsewhere + k),
//    from Kilgarriff (2009), "Simple maths for keywords". A chapter is short, so k is 1,000 and a word must stand
//    at least 3 times here with a score of 2 or more; a chapter of fewer than 300 printed words gets no such list.
//    These numbers are our choice (ClWiki, 2026-12-31: with a floor of 2 a short chapter gets a short list).
//  - Words that stand only here; wordings said more than once here; the verses by length; the names;
//    chapters marked by the same words. These are plain counts and our own steps; no source is claimed for them.
// The page gives lines(hits,label) to show places, find(query) -> hits, and open(verse) to open a verse.
const makeChapter=(()=>{
  const fold=x=>x.toLowerCase().replace(/[‘’]/g,"'");
  const cmp=(a,b)=>a.localeCompare(b,'en');
  const K=1000,MIN=3,TOP=20,SHORT=300,FLOOR=2;
  const CONTENT=new Set(['NOUN','VERB','ADJ','ADV','PROPN']);
  const kept=new WeakMap();
  // Every chapter with its verses, its printed words, and how often each dictionary word stands in it.
  function layout(verses){
    let L=kept.get(verses);if(L)return L;
    const chapters=[],at=new Map(),total=new Map(),books=[],tags=new Map();let words=0;
    for(const v of verses){
      const ch=v.ref.split(':')[0],key=v.book+' '+ch;let c=at.get(key);
      if(!c){at.set(key,c={i:chapters.length,book:v.book,ch,verses:[],words:0,lemmas:new Map()});chapters.push(c);if(books[books.length-1]!==v.book)books.push(v.book)}
      c.verses.push(v);c.words+=v.words.length;words+=v.words.length;
      for(const t of v.tokens){
        if(t.pos==='PUNCT'||!t.lemma||t.lemma==='_'||!v.words[t.w])continue;
        const l=fold(t.lemma);c.lemmas.set(l,1+(c.lemmas.get(l)||0));total.set(l,1+(total.get(l)||0));
        let m=tags.get(l);if(!m)tags.set(l,m=new Map());m.set(t.pos,1+(m.get(t.pos)||0));
      }
    }
    // A word of content: one that the parse most often tags as a noun, verb, adjective, adverb or name.
    const content=new Set([...tags].filter(([l,m])=>CONTENT.has([...m].sort((a,b)=>b[1]-a[1]||(a[0]<b[0]?-1:1))[0][0])).map(x=>x[0]));
    kept.set(verses,L={chapters,at,total,words,books,content,tops:new Map(),forms:null,counted:new Map()});return L;
  }
  // The printed words of every verse as they are compared (small letters, one kind of apostrophe): made once for a
  // text, when a chapter's repeated wordings are first counted, and kept with its layout.
  function folded(verses){const L=layout(verses);if(!L.forms){L.forms=new Map();for(const v of verses)L.forms.set(v,v.words.map(w=>fold(w.form)))}return L.forms}
  // The dictionary words used more often in the chapter than in all the other chapters, the most marked first.
  function marked(L,c,{k=K,min=MIN,limit=TOP}={}){
    const rest=L.words-c.words,out=[];
    for(const [lemma,n] of c.lemmas){
      if(n<min)continue;
      const all=L.total.get(lemma),here=n*1e6/c.words,else_=rest?(all-n)*1e6/rest:0,score=(here+k)/(else_+k);
      if(score>=FLOOR)out.push({lemma,n,all,here,rest:else_,score});
    }
    return out.sort((x,y)=>y.score-x.score||y.n-x.n||cmp(x.lemma,y.lemma)).slice(0,limit);
  }
  // Runs of printed words, inside one verse, that stand at least twice in the chapter.
  function repeated(verses,c,{least=3,most=12,limit=12}={}){
    const forms=folded(verses),seqs=c.verses.map(v=>forms.get(v)||v.words.map(w=>fold(w.form))),all=new Map();
    for(let len=most;len>=least;len--){
      const m=new Map();
      seqs.forEach((f,vi)=>{for(let i=0;i+len<=f.length;i++){
        const key=f.slice(i,i+len).join(' ');let e=m.get(key);if(!e)m.set(key,e=[]);
        const last=e[e.length-1];if(last&&last[0]===vi&&i<last[1]+len)continue;   // a run is not counted over itself
        e.push([vi,i]);
      }});
      for(const [run,at] of m)if(at.length>=2)all.set(run,{run,len,n:at.length,at,all:0});
    }
    // A run inside a longer run that stands as often says nothing new.
    const drop=new Set();
    for(const r of all.values()){
      if(r.len===least)continue;const w=r.run.split(' ');
      for(const sub of [w.slice(1).join(' '),w.slice(0,-1).join(' ')]){const s=all.get(sub);if(s&&s.n===r.n)drop.add(sub)}
    }
    // Of a wording and a longer wording that holds it, only the longer one is listed.
    const shown=[];
    for(const r of [...all.values()].filter(r=>!drop.has(r.run)).sort((a,b)=>b.len-a.len))if(!shown.some(x=>(' '+x.run+' ').includes(' '+r.run+' ')))shown.push(r);
    // How often each stands in the whole text.
    const byLen=new Map(),firsts=new Set();
    for(const r of shown){let s=byLen.get(r.len);if(!s)byLen.set(r.len,s=new Map());s.set(r.run,r);firsts.add(r.run.slice(0,r.run.indexOf(' ')))}
    if(shown.length)for(const v of verses){
      const f=forms.get(v);
      for(let i=0;i<f.length;i++){
        if(!firsts.has(f[i]))continue;
        for(const [len,s] of byLen){if(i+len>f.length)continue;const r=s.get(f.slice(i,i+len).join(' '));if(r)r.all++}
      }
    }
    for(const r of shown){const [vi,i]=r.at[0],v=c.verses[vi];r.text=v.words.slice(i,i+r.len).map(w=>w.form).join(' ')}
    shown.sort((a,b)=>b.n/b.all-a.n/a.all||b.len-a.len||b.n-a.n||a.at[0][0]-b.at[0][0]||a.at[0][1]-b.at[0][1]);
    return {runs:shown.slice(0,limit),found:shown.length};
  }
  // The other chapters whose own marked words are most often this chapter's too. Only words of content count here,
  // or every chapter spoken in the first person would be like every other.
  function alike(L,c,opts={}){
    if(c.words<SHORT)return [];
    const key=(opts.k??K)+' '+(opts.min??MIN)+' '+(opts.limit??TOP);let tops=L.tops.get(key);
    if(!tops)L.tops.set(key,tops=L.chapters.map(x=>x.words<SHORT?[]:marked(L,x,{...opts,limit:Infinity}).filter(m=>L.content.has(m.lemma)).slice(0,opts.limit??TOP).map(m=>m.lemma)));
    const out=[];
    for(const x of L.chapters){
      if(x===c)continue;const theirs=new Set(tops[x.i]),shared=tops[c.i].filter(l=>theirs.has(l));
      if(shared.length>=2)out.push({c:x,shared});
    }
    return out.sort((a,b)=>b.shared.length-a.shared.length||a.c.i-b.c.i).slice(0,6);
  }
  // What is counted for a chapter is kept with the text's layout, for each choice of the numbers that can be
  // chosen: a chapter opened again is not counted again. The view draws from a copy, so nothing it adds stays here.
  function counts(verses,book,ch,opts={}){
    const L=layout(verses),c=L.at.get(book+' '+ch);if(!c)throw Error('There is no '+book+' '+ch+' in this text.');
    const key=c.i+' '+(opts.k??K)+' '+(opts.min??MIN)+' '+(opts.limit??TOP);let r=L.counted.get(key);
    if(!r)L.counted.set(key,r=count(verses,L,c,opts));
    return r;
  }
  function count(verses,L,c,opts){
    const short=c.words<SHORT,marks=short?[]:marked(L,c,opts),own=[],once=[];
    for(const [lemma,n] of c.lemmas)if(L.total.get(lemma)===n)(n===1?once:own).push({lemma,n});
    own.sort((a,b)=>b.n-a.n||cmp(a.lemma,b.lemma));once.sort((a,b)=>cmp(a.lemma,b.lemma));
    // Names: dictionary words that the parse tags as proper nouns, with the spelling most often printed. A name written
    // as one word with hyphens, every part of it tagged as a name ("Anti-Nephi-Lehi", "Maher-shalal-hash-baz"), is one
    // name by its written word and is not counted for its parts: the rule of the Names view (names.js, wholes).
    // tagged: by dictionary word, for the words passed over above; shown: what the list shows.
    const tagged=new Map(),shown=new Map(),isName=t=>t.pos==='PROPN'&&t.lemma&&t.lemma!=='_';
    const add=(M,l,form,whole)=>{let e=M.get(l);if(!e)M.set(l,e={lemma:l,n:0,forms:new Map(),whole});e.n++;e.forms.set(form,1+(e.forms.get(form)||0))};
    for(const v of c.verses){
      const ts=v.tokens;
      for(let i=0;i<ts.length;){
        let j=i+1;while(j<ts.length&&ts[j].w===ts[i].w)j++;
        const at=v.words[ts[i].w],part=ts.slice(i,j);i=j;if(!at)continue;
        for(const t of part)if(isName(t))add(tagged,fold(t.lemma),t.form,false);
        const word=typeof v.text==='string'?v.text.slice(at.start,at.end).replace(/^[^\p{L}\p{N}]+|[^\p{L}\p{N}]+$/gu,''):'';
        if(word.includes('-')&&part.every(isName))add(shown,fold(word),word,true);
        else for(const t of part)if(isName(t))add(shown,fold(t.lemma),t.form,false);
      }
    }
    const names=[...shown.values()].map(e=>({lemma:e.lemma,n:e.n,form:[...e.forms].sort((a,b)=>b[1]-a[1]||cmp(a[0],b[0]))[0][0],whole:e.whole})).sort((a,b)=>b.n-a.n||cmp(a.lemma,b.lemma));
    const proper=new Set([...tagged.values()].filter(x=>x.n*2>c.lemmas.get(x.lemma)).map(x=>x.lemma));
    const openers=new Map();
    for(const v of c.verses){const w=v.words[0];if(w){const f=fold(w.form);openers.set(f,1+(openers.get(f)||0))}}
    const lengths=c.verses.map(v=>v.words.length);
    const longest=c.verses[lengths.indexOf(Math.max(...lengths))],shortest=c.verses[lengths.indexOf(Math.min(...lengths))];
    return {L,c,marks,short,own,once,names,proper,longer:L.chapters.filter(x=>x.words>c.words).length,
      openers:[...openers].sort((a,b)=>b[1]-a[1]||cmp(a[0],b[0])),longest,shortest,
      ...repeated(verses,c),alike:alike(L,c,opts),k:opts.k??K,min:opts.min??MIN};
  }

  function make({root,esc,fmt,lines,find,open}){
    let state=null;
    const one=(n,a,b)=>fmt(n)+' '+(n===1?a:b);
    function draw(s){
      const r={...counts(s.verses,s.book,s.chapter)};state=s;s.r=r;
      // the word a link names: its row in the list of marked words is marked; where the word stands below the rows
      // the page starts with, the list is shown as far as that word
      r.at=-1;r.word=s.word||'';
      if(s.word&&!r.short){r.at=r.marks.findIndex(m=>m.lemma===s.word);
        if(r.at<0){const all=marked(r.L,r.c,{limit:Infinity}),x=all.findIndex(m=>m.lemma===s.word);if(x>=0){r.marks=all.slice(0,x+1);r.at=x;r.longer_list=true}}}
      const {L,c}=r,name=c.book+' '+c.ch,cap=l=>l==='i'?'I':r.proper.has(l)?l[0].toUpperCase()+l.slice(1):l;
      const inBook=L.chapters.filter(x=>x.book===c.book),mean=x=>(Math.round(x*10)/10).toFixed(1);
      const pick='<form class="cp-pick"><label>Book <select name="book">'+L.books.map(b=>'<option'+(b===c.book?' selected':'')+'>'+esc(b)+'</option>').join('')+'</select></label>'+
        '<label>Chapter <select name="chapter">'+inBook.map(x=>'<option'+(x===c?' selected':'')+'>'+esc(x.ch)+'</option>').join('')+'</select></label>'+
        '<button type="button" data-go="'+(c.i-1)+'"'+(c.i?'':' disabled')+'>← The chapter before</button>'+
        '<button type="button" data-go="'+(c.i+1)+'"'+(c.i<L.chapters.length-1?'':' disabled')+'>The chapter after →</button></form>';
      const lead='<p class="lead"><strong>'+esc(name)+'</strong> has '+one(c.words,'printed word','printed words')+' in '+one(c.verses.length,'verse','verses')+'</p>'+
        '<p class="second">'+(r.longer?one(r.longer,'chapter is','chapters are')+' longer':'No chapter is longer')+', of '+fmt(L.chapters.length)+'. Its verses have '+mean(c.words/c.verses.length)+' words on average; in the whole text a verse has '+mean(L.words/s.verses.length)+'.</p>';
      const marks=r.marks.length
        ?(r.longer_list?'<p class="note">The list is shown as far as “'+esc(r.word)+'”: '+one(r.marks.length,'word','words')+'.</p>':'')+
          '<ol class="cp-marks">'+r.marks.map((m,q)=>'<li'+(q===r.at?' class="at-row" data-at="1" tabindex="-1"':'')+'><button class="cp-word" data-l="'+esc(m.lemma)+'">'+esc(cap(m.lemma))+'</button><span class="cp-n">'+fmt(m.n)+' here</span>'+
          '<span class="cp-bar" title="'+fmt(m.n)+' of '+fmt(m.all)+'"><span style="width:'+(100*m.n/m.all).toFixed(1)+'%"></span></span><span class="cp-of">of '+fmt(m.all)+' in the whole text</span></li>').join('')+'</ol>'+
          '<p class="note">The bar is the share of all the word’s uses that stand in this chapter. The order is by how much more often the word is used here than in the other chapters, for the chapter’s length. Only words with a score of '+FLOOR+' or more are listed; that limit is our choice.</p>'
        :'<p class="note">'+(r.short?'This chapter has '+fmt(c.words)+' printed words. That is too few for such a list to mean much, so none is made for a chapter of fewer than '+SHORT+' words.':'No word stands at least '+r.min+' times here with a score of '+FLOOR+' or more.')+'</p>';
      const few=(list,most,draw)=>list.slice(0,most).map(draw).join(' ')+(list.length>most?' <span class="cp-more">and '+fmt(list.length-most)+' more</span>':'');
      const word=(x,n)=>'<button class="cp-word" data-l="'+esc(x.lemma)+'">'+esc(cap(x.lemma))+(n?' <span class="n">'+fmt(x.n)+'</span>':'')+'</button>';
      const only=(r.own.length||r.once.length)?'<section><h3>Only in this chapter</h3>'+
        (r.own.length?'<p class="cp-words"><span class="cp-label">Used more than once, and nowhere else:</span> '+few(r.own,40,x=>word(x,true))+'</p>':'')+
        (r.once.length?'<p class="cp-words"><span class="cp-label">Standing once in the whole text, and here:</span> '+few(r.once,60,x=>word(x,false))+'</p>':'')+'</section>':'';
      const runs=r.runs.length?'<section><h3>Said more than once here</h3><ol class="cp-runs">'+r.runs.map((x,k)=>'<li><button class="cp-run" data-k="'+k+'">“'+esc(x.text)+'”</button> '+
        '<span class="cp-n">'+one(x.n,'time','times')+' here</span><span class="cp-of">'+(x.all===x.n?'and nowhere else':fmt(x.all)+' in the whole text')+'</span></li>').join('')+'</ol>'+
        '<p class="note">'+(r.found>r.runs.length?'The first '+fmt(r.runs.length)+' of '+fmt(r.found)+'. ':'')+'Wordings of 3 to 12 words, inside one verse, that stand at least twice in the chapter; of a wording and a longer one that holds it, the longer. First those that belong most to this chapter; a wording at home everywhere in the text comes last.</p></section>':'';
      const top=Math.max(...c.verses.map(v=>v.words.length)),and=r.openers[0];
      const strip='<section><h3>Verse by verse</h3><div class="cp-strip" role="group" aria-label="The verses by length">'+c.verses.map((v,k)=>'<button class="cp-v" data-v="'+k+'" title="'+esc(v.ref)+' · '+one(v.words.length,'word','words')+'" aria-label="'+esc(name.replace(/ \S+$/,'')+' '+v.ref)+', '+one(v.words.length,'word','words')+'">'+
        '<span style="height:'+Math.max(4,Math.round(100*v.words.length/top))+'%"></span></button>').join('')+'</div>'+
        '<p class="note">A bar for each verse; its height is the verse’s length. The longest is '+esc(r.longest.ref)+' ('+one(r.longest.words.length,'word','words')+'), the shortest '+esc(r.shortest.ref)+' ('+fmt(r.shortest.words.length)+'). '+
        (and&&c.verses.length>1?one(and[1],'verse begins','verses begin')+' with “'+esc(and[0][0].toUpperCase()+and[0].slice(1))+'”'+(r.openers[1]?', '+fmt(r.openers[1][1])+' with “'+esc(r.openers[1][0][0].toUpperCase()+r.openers[1][0].slice(1))+'”':'')+'.':'')+'</p></section>';
      const names=r.names.length?'<section><h3>Names and titles</h3><p class="cp-words">'+few(r.names,40,x=>'<button class="cp-word" data-l="'+esc(x.lemma)+'"'+(x.whole?' data-w="'+esc(x.form)+'"':' data-p="PROPN"')+'>'+esc(x.form)+' <span class="n">'+fmt(x.n)+'</span></button>')+'</p>'+
        '<p class="note">Words that the parse of this text tags as proper nouns: names, and titles such as “Lord”. A word is counted only where it is tagged so; the same word can be a common noun or a verb elsewhere. The accuracy of the parse on this text has not been measured.</p></section>':'';
      const alikeList=r.alike.length?'<section><h3>Chapters marked by the same words</h3><ol class="cp-alike">'+r.alike.map(a=>'<li><button class="cp-go" data-go="'+a.c.i+'">'+esc(a.c.book+' '+a.c.ch)+'</button> '+
        '<span class="cp-n">'+fmt(a.shared.length)+' shared</span><span class="cp-of">'+a.shared.map(l=>esc(cap(l))).join(', ')+'</span></li>').join('')+'</ol>'+
        '<p class="note">Every chapter has its own list of marked words, made as above. Here are the chapters whose lists share most with this one, counting nouns, verbs, adjectives, adverbs and names only. A word is taken as one of these by its commonest tag in the whole text, so “will”, mostly a helping verb, is left out even where it is a noun. Shared words are a place to start reading; they do not show that one chapter draws on another.</p></section>':'';
      const table=r.marks.length?'<details class="cp-table"><summary>The numbers as a table</summary><table><thead><tr><th>Word</th><th>Here</th><th>Per million here</th><th>Elsewhere</th><th>Per million elsewhere</th><th>Score</th></tr></thead><tbody>'+
        r.marks.map(m=>'<tr><th>'+esc(cap(m.lemma))+'</th><td>'+fmt(m.n)+'</td><td>'+fmt(Math.round(m.here))+'</td><td>'+fmt(m.all-m.n)+'</td><td>'+fmt(Math.round(m.rest))+'</td><td>'+m.score.toFixed(2)+'</td></tr>').join('')+'</tbody></table></details>':'';
      const how='<details class="cp-how"><summary>How this is made</summary><p class="note">A word here is a dictionary word: “seeds” is counted with “seed”. A word marks the chapter when its rate here is higher than its rate in the rest of the text. '+
        'For each word that stands at least '+r.min+' times here, its rate here (uses for every million printed words) is set beside its rate elsewhere, and the score divides (rate here + '+fmt(r.k)+') by (rate elsewhere + '+fmt(r.k)+'). '+
        'This is the score of “Compare books” on this page, from Kilgarriff (2009), “Simple maths for keywords”. A chapter is short, so one use is already a high rate; for that reason the added number is '+fmt(r.k)+' and not 100, and a word must stand '+r.min+' times; a chapter of fewer than '+SHORT+' printed words gets no list; only words with a score of '+FLOOR+' or more are listed. These numbers are our choice, and other numbers give another order. '+
        'The score describes a difference. It is not a test, and it does not say why a word is frequent here. The other parts of this page are plain counts and our own steps: words that stand nowhere else, wordings said twice or more, the verses by length, the names, and chapters whose marked words overlap. '+
        'Which spelling belongs to which dictionary word comes from the parse of this text; its accuracy on this text has not been measured.</p></details>';
      root.innerHTML='<div class="chapter">'+pick+lead+'<section><h3>Words that mark this chapter</h3>'+(r.word&&r.at<0?'<p class="note rv-lost">The word that the link names, “'+esc(r.word)+'”, is not in this chapter’s list.</p>':'')+marks+'</section>'+only+runs+strip+names+alikeList+
        '<p class="cp-say" aria-live="polite">'+esc(s.say||'')+'</p>'+table+how+'</div>';
    }
    // The row that a link names is brought into sight and given the keyboard; the page calls this again when it has
    // shown the view after show(). Motion is left out for a reader who asked for less of it.
    function land(){
      const el=root.querySelector?.('[data-at]');if(!el)return false;
      const calm=typeof matchMedia==='function'&&matchMedia('(prefers-reduced-motion: reduce)').matches;
      el.scrollIntoView?.({block:'center',behavior:calm?'auto':'smooth'});el.focus?.({preventScroll:true});return true;
    }
    const inChapter=(hits,c)=>{const set=new Set(c.verses);return hits.filter(h=>set.has(h.v))};
    async function show(query,label){
      const s=state;if(!s)return;s.say='';
      try{
        const got=await find(query),hits=inChapter(Array.isArray(got)?got:got?.hits||[],s.r.c);
        if(state!==s)return;
        if(hits.length)lines?.(hits,label);else{s.say='The search “'+query+'” finds nothing in this chapter.';draw(s)}
      }catch(err){if(state!==s)return;s.say='This could not be searched: '+String(err?.message||err);draw(s)}
    }
    root.addEventListener?.('click',e=>{
      const s=state;if(!s)return;const t=e.target.closest?.bind(e.target);if(!t)return;
      const c=s.r.c,name=c.book+' '+c.ch;let b;
      if((b=t('[data-go]'))){const x=s.r.L.chapters[+b.dataset.go];if(x)draw({verses:s.verses,book:x.book,chapter:x.ch});return}
      // a name opens only the places tagged as a name, so the lines are as many as the number beside it
      // a name written as one word with hyphens is searched as it is written: it has no one dictionary form
      if((b=t('.cp-word[data-w]')))return show(b.dataset.w,b.dataset.w+' in '+name);
      if((b=t('.cp-word')))return show('lemma:'+b.dataset.l+(b.dataset.p?' pos:'+b.dataset.p:''),b.dataset.l+(b.dataset.p?' as a name':'')+' in '+name);
      if((b=t('.cp-run'))){const x=s.r.runs[+b.dataset.k];if(x)return show(x.text,'“'+x.text+'” in '+name);return}
      if((b=t('.cp-v'))){const v=c.verses[+b.dataset.v];if(v)open?.(v)}
    });
    root.addEventListener?.('change',e=>{
      const s=state;if(!s)return;const b=e.target.closest?.('select');if(!b)return;
      if(b.name==='book'){const x=s.r.L.chapters.find(c=>c.book===b.value);if(x)draw({verses:s.verses,book:x.book,chapter:x.ch})}
      else if(b.name==='chapter'&&s.r.L.at.has(s.book+' '+b.value))draw({verses:s.verses,book:s.book,chapter:b.value});
    });
    return {
      // verses: the whole text. book and chapter: the chapter to show; without them, the first chapter. word: a
      // dictionary word of the chapter's list of marked words, named by a link: its row is shown, marked and given the keyboard.
      show(input){const L=layout(input.verses),first=L.chapters[0];draw({verses:input.verses,book:input.book||first.book,chapter:String(input.chapter||(input.book?L.chapters.find(c=>c.book===input.book)?.ch:first.ch)),word:input.word?String(input.word).toLowerCase():''});land()},
      land,
      reset(){state=null;root.innerHTML=''},
      figures(){return state?.r||null}
    };
  }
  return Object.assign(make,{layout,marked,repeated,alike,counts,K,MIN,TOP,SHORT,FLOOR});
})();
if(typeof module!=='undefined')module.exports=makeChapter;
