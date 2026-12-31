'use strict';
// The start page's first row: a few questions a reader of this book might ask, each answered by a small
// picture drawn from the text itself and opened in full by one click (F210). ClAM, 2026-12-30.
// Every picture is counted from the text with the same functions as the full views, so a card cannot disagree
// with the view it opens. Four are counted when the page opens. The third needs the links of every word of the
// text, which takes a slow device seconds to count; its few figures (six words, one link, two wordings) are counted
// when the site is built, by facts() below, and kept in start-data.js (start-build.cjs). The page gives them with
// the `kept` option. They are used only if they were counted for this card from a text of as many verses and parsed
// words; else the card counts them here, when alike.js is loaded, or shows no picture.
// The page gives open({query,against,view,book,ref}); the views named here must be loaded before show({verses}).
const makeStart=(()=>{
  const cards=[
    {id:'pair',ask:'Wherefore or therefore?',say:'Some books prefer one word, some the other. Which?',query:'wherefore',against:'therefore',view:'A or B?'},
    {id:'where',ask:'Where does the word “faith” appear?',say:'Every place, from the first page to the last.',query:'faith',view:'At a glance'},
    {id:'alike',ask:'Which nouns are used like “sword”?',say:'Nouns that often have the same grammatical links.',query:'lemma:sword pos:NOUN',why:'famine',view:'Words like it'},
    {id:'company',ask:'What do people harden or soften?',say:'How often is it the heart?',query:'lemma:harden pos:VERB',against:'lemma:soften pos:VERB',view:'Compare grammar'},
    {id:'tree',ask:'How is this sentence built?',say:'Start with “fell” and see how the other words connect.',book:'2 Nephi',ref:'2:25',query:'lemma:fall',view:'Sentence'}
  ];
  const find=(verses,q)=>Concordance.windows(verses,q,false).hits;
  // One lane or two over the whole text, each in bins: how many hits fall in each of 160 equal stretches.
  // Two lanes share one scale, so that equal heights mean equal numbers.
  function lanes(verses,sets){
    const starts=new Map();let words=0;const edges=[];let book=null;
    for(const v of verses){if(v.book!==book){book=v.book;edges.push(words)}starts.set(v,words);words+=v.words.length}
    const n=160,W=320,h=sets.length>1?17:30,H=sets.length>1?40:34;
    let out='<svg class="mini" viewBox="0 0 '+W+' '+H+'" preserveAspectRatio="none" aria-hidden="true"><rect class="seg" width="'+W+'" height="'+H+'"/>';
    for(const e of edges.slice(1))out+='<rect class="edge" x="'+(e/words*W).toFixed(1)+'" width=".8" height="'+H+'"/>';
    const binned=sets.map(hits=>{const bins=new Array(n).fill(0);for(const x of hits)bins[Math.min(n-1,Math.floor((starts.get(x.v)+x.t.w)/words*n))]++;return bins});
    const max=Math.max(1,...binned.flat());
    binned.forEach((bins,k)=>{
      const y=k?H-h-2:2;
      out+='<g class="ticks '+(sets.length>1?k?'b':'a':'')+'">';
      bins.forEach((b,i)=>{if(b)out+='<rect x="'+(i*W/n).toFixed(1)+'" y="'+(y+h-b/max*h).toFixed(1)+'" width="'+(W/n).toFixed(1)+'" height="'+(b/max*h).toFixed(1)+'"/>'});
      out+='</g>';
    });
    return out+'</svg>';
  }
  // The third card's figures, counted from the text: the words used most like the card's word, and one real link.
  function alikeFacts(verses,c){
    const ix=makeAlike.index(verses),who=makeAlike.subject(find(verses,c.query)),list=who&&makeAlike.like(ix,who.word,6);
    if(!list?.length)return null;
    // One real link for the word a newcomer would not expect in the list: of those the two share with a noun,
    // verb, adjective or adverb (a shared "with" or "the" explains nothing), the one with the most places for
    // both (the smaller of the two counts), then the heavier.
    const name=w=>w.split('\t')[0],odd=list.find(o=>name(o.word)===c.why),mine=ix.places.get(who.word),theirs=odd&&ix.places.get(odd.word);
    const least=f=>Math.min(mine.get(f),theirs.get(f)),link=odd&&odd.shared.filter(([f])=>/^(NOUN|PROPN|VERB|ADJ|ADV)$/.test(f.split('\t')[2])).sort((p,q)=>least(q[0])-least(p[0])||q[1]-p[1])[0];
    let why=null;
    if(link){
      // The link is shown, not named: for each of the two words the shortest wording in the text that holds
      // it, from the one word to the other as printed. The counts are of this one kind of link.
      const f=link[0],[rel,lemma]=f.slice(1).split('\t');
      const shortest=w=>find(verses,makeAlike.query(w,f)).map(x=>{
        const t=x.t,o=f[0]==='>'?t.parent:t.kids.find(k=>k.rel===rel&&k.lemma.toLowerCase()===lemma);if(!o)return null;
        const lo=t.i<o.i?t:o,hi=t.i<o.i?o:t;return {size:hi.i-lo.i,text:x.v.text.slice(lo.start,hi.end)};
      }).filter(Boolean).sort((p,q)=>p.size-q.size)[0];
      const a=shortest(who.word),b=shortest(odd.word);
      why={lemma,a:a?a.text:'',b:b?b.text:'',na:mine.get(f),nb:theirs.get(f)};
    }
    return {query:c.query,ask:c.why,word:name(who.word),list:list.map(o=>name(o.word)),why};
  }
  const parsed=verses=>verses.reduce((n,v)=>n+v.tokens.length,0);
  // What a build keeps: the third card's figures, with the size of the text they were counted from.
  const facts=verses=>({verses:verses.length,tokens:parsed(verses),alike:alikeFacts(verses,cards.find(c=>c.id==='alike'))});
  // The kept figures, if they are this card's and this text's and of the shape drawn below; else nothing.
  function read(kept,verses,c){
    const f=kept?.alike,y=f?.why,text=x=>typeof x==='string',count=x=>Number.isInteger(x)&&x>0;
    if(!f||kept.verses!==verses.length||kept.tokens!==parsed(verses)||f.query!==c.query||f.ask!==c.why||!text(f.word)||!Array.isArray(f.list)||!f.list.length||!f.list.every(text))return null;
    if(y!==null&&!(y&&text(y.lemma)&&text(y.a)&&text(y.b)&&count(y.na)&&count(y.nb)))return null;
    return f;
  }
  const pictures={
    pair({verses,esc,fmt},c){
      const a=find(verses,c.query),b=find(verses,c.against),by=new Map();
      for(const [hits,k] of [[a,0],[b,1]])for(const x of hits){let e=by.get(x.v.book);if(!e)by.set(x.v.book,e=[0,0]);e[k]++}
      // The two books with the most hits of both, where the first word has its largest and its smallest share.
      const big=[...by].filter(([,e])=>e[0]+e[1]>=50).sort((p,q)=>q[1][0]/(q[1][0]+q[1][1])-p[1][0]/(p[1][0]+p[1][1]));
      const tell=([name,e])=>esc(name)+' '+fmt(e[0])+' : '+fmt(e[1]);
      return lanes(verses,[a,b])+'<p class="got"><span class="swatch a"></span>'+esc(c.query)+' '+fmt(a.length)+' <span class="swatch b"></span>'+esc(c.against)+' '+fmt(b.length)+
        (big.length>1?'<br>'+tell(big[0])+' · '+tell(big.at(-1))+' <small>(of books with 50 or more of the two)</small>':'')+'</p>';
    },
    where({verses,esc,fmt},c){
      const hits=find(verses,c.query),s=makeOverview.counts({verses,hits,query:c.query}),top=s.dense[0];
      return lanes(verses,[hits])+'<p class="got">'+fmt(hits.length)+' places in '+s.L.books.filter(b=>b.count).length+' of '+s.L.books.length+' books'+
        (top?'<br>thickest in '+esc(top.book+' '+top.ch)+' ('+fmt(top.hits.length)+' places, '+(1000*top.hits.length/top.words).toFixed(0)+' in every 1,000 words)':'')+'</p>';
    },
    alike({verses,esc,fmt,kept},c){
      const f=read(kept,verses,c)||(typeof makeAlike==='undefined'?null:alikeFacts(verses,c));if(!f)return '';
      const n=k=>fmt(k)+(k===1?' place':' places'),y=f.why;
      return '<p class="chips">'+f.list.map(w=>'<span>'+esc(w)+'</span>').join(' ')+'</p>'+(y?'<p class="got">Why '+esc(c.why)+'? Both stand with “'+esc(y.lemma)+'” in the same way'+(y.a&&y.b?': “'+esc(y.a)+'”, “'+esc(y.b)+'”':'')+
        ' <small>('+(y.na===y.nb?n(y.na)+' each':esc(f.word)+' in '+n(y.na)+', '+esc(c.why)+' in '+n(y.nb))+')</small></p>':'');
    },
    company({verses,esc,fmt},c){
      const s=makeSketch.counts({a:{query:c.query,hits:find(verses,c.query)},b:{query:c.against,hits:find(verses,c.against)}});
      const r=s.slots.find(x=>x.slot==='obj')?.rows[0];if(!r)return '';
      const word=q=>(/lemma:(\S+)/.exec(q)||[,q])[1];
      // Only objects in the grammar are counted: in "their hearts were hardened" the heart is the subject.
      return '<p class="got">“'+esc(r.label)+'”: <span class="pair"><span class="swatch a"></span>'+esc(word(c.query))+' '+fmt(r.a.length)+' of '+fmt(s.na)+'</span> · <span class="pair"><span class="swatch b"></span>'+esc(word(c.against))+' '+fmt(r.b.length)+' of '+fmt(s.nb)+'</span>'+
        '<br><small>Counted where it is the object in the grammar. In “their hearts were hardened” it is the subject, and is not among these.</small></p>';
    },
    tree({verses,esc},c){
      const v=verses.find(x=>x.book===c.book&&x.ref===c.ref);if(!v)return '';
      const first=v.tokens[0].s,words=v.tokens.filter(t=>t.s===first&&t.pos!=='PUNCT');
      // The first sentence of the verse in small: the main word, and the words that depend on it directly.
      const root=words.find(t=>!t.parent||t.parent.s!==first)||words[0],kids=words.filter(t=>t.parent===root);
      return '<p class="got">'+esc(v.book+' '+v.ref)+': “'+esc(words.map(t=>t.form).join(' '))+'”<br>main word <strong>'+esc(root.form)+'</strong>'+
        (kids.length?'; '+kids.map(t=>'<em>'+esc(t.form)+'</em>').join(', ')+' depend on it':'')+'</p>';
    }
  };
  // kept: the page's way to the build's figures, a function that gives the content of start-data.js, or nothing.
  function make({root,esc,fmt,open,kept=null}){
    const draw=input=>{
      root.innerHTML='<div class="starts">'+cards.map((c,i)=>{
        let picture='';
        if(input?.verses)try{picture=pictures[c.id]({...input,esc,fmt,kept:c.id==='alike'&&kept?kept():null},c)}catch(e){picture=''}
        return '<button class="start-card" data-i="'+i+'"><span class="ask">'+esc(c.ask)+'</span><span class="say">'+esc(c.say)+'</span>'+
          '<span class="pic">'+(picture||(input?.verses?'':'<span class="wait">reading the text…</span>'))+'</span>'+
          '<span class="go"><code>'+esc(c.query+(c.against?'  ·  '+c.against:''))+'</code> <span>'+esc(c.view)+' →</span></span></button>';
      }).join('')+'</div><p class="note">Cards 3 to 5 rest on the grammar trees; how accurate these are on this text has not been measured.</p>';
    };
    root.addEventListener('click',e=>{const b=e.target.closest?.('.start-card');if(b)open({...cards[+b.dataset.i]})});
    draw(null);
    return {show:draw,cards};
  }
  return Object.assign(make,{cards,pictures,lanes,facts,read});
})();
if(typeof module!=='undefined')module.exports=makeStart;
