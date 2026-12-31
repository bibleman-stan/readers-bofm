'use strict';
// "Words used like this one": other words that stand in the same places of the tree (F210). ClAM, 2026-12-30.
// The measure is Lin's (Lin-1998, "Automatic retrieval and clustering of similar words"): every link of a word
// is a feature (the kind of link, its direction, and the word at the other end); a feature counts for a word by
// how much more often the two stand together than the kind of link alone would give; two words are alike by the
// share of that weight which lies on features they have in common (Lin-1998, pp.769-770; ClWiki checked this file
// against the page at 3aac95d). Nothing is learned. Our own choices: words are compared only with words of the same
// class, adjectives apart from adverbs; a word needs at least 10 links; two words need at least three shared features;
// below 100 links the page warns (Lin compared words found at least 100 times in 64 million words, p.770).
// Words are told apart by dictionary form and word class. Every shared feature opens as a search that can be read.
const makeAlike=(()=>{
  const open=new Set(['NOUN','PROPN','VERB','ADJ','ADV']);
  const least=10,firm=100;                 // compared only from `least` links; warned as weak below `firm`
  const word=t=>t.lemma.toLowerCase()+'\t'+t.pos;
  // The index of one loaded text is made once and kept for as long as that text is.
  const kept=new WeakMap();
  function index(verses){let ix=kept.get(verses);if(!ix)kept.set(verses,ix=build(verses));return ix}
  function build(verses){
    const WF=new Map(),F=new Map(),R=new Map(),WR=new Map(),total=new Map(),AN=new Map(),had=new Map();
    const bump=(m,k)=>m.set(k,(m.get(k)||0)+1);
    // Links are counted for the measure. Beside them, the places a reader will find: a word with two like links
    // under it (two objects of one dictionary form) is two links but one place, and a search finds it once.
    const add=(w,dr,other,anchor)=>{
      const f=dr+'\t'+other;
      let m=WF.get(w);if(!m)WF.set(w,m=new Map());
      bump(m,f);bump(F,f);bump(R,dr);bump(WR,w+'\n'+dr);bump(total,w);
      let seen=had.get(anchor);if(!seen)had.set(anchor,seen=new Set());
      if(!seen.has(f)){seen.add(f);let a=AN.get(w);if(!a)AN.set(w,a=new Map());bump(a,f)}
    };
    for(const v of verses)for(const t of v.tokens){
      const p=t.parent;
      if(!p||t.pos==='PUNCT'||p.pos==='PUNCT'||!t.lemma||t.lemma==='_'||!p.lemma||p.lemma==='_')continue;
      if(open.has(t.pos))add(word(t),'>'+t.rel,word(p),t);     // the word hangs on p
      if(open.has(p.pos))add(word(p),'<'+t.rel,word(t),p);     // t hangs on the word
    }
    // The weight of each feature for each word; only features that stand with the word more often than the link alone gives.
    const I=new Map();
    for(const [w,m] of WF){
      const x=new Map();let sum=0;
      for(const [f,c] of m){
        const dr=f.slice(0,f.indexOf('\t')),i=Math.log(c*R.get(dr)/(WR.get(w+'\n'+dr)*F.get(f)));
        if(i>0){x.set(f,i);sum+=i}
      }
      I.set(w,{x,sum});
    }
    return {I,WF,total,places:AN};
  }
  // The words most like one word, with the features they share.
  function like(ix,w,n=12){
    const mine=ix.I.get(w);if(!mine||(ix.total.get(w)||0)<least)return null;
    const pos=w.split('\t')[1],out=[];
    for(const [u,theirs] of ix.I){
      if(u===w||u.split('\t')[1]!==pos||ix.total.get(u)<least)continue;
      let s=0;const shared=[];
      for(const [f,i] of mine.x){const j=theirs.x.get(f);if(j){s+=i+j;shared.push([f,i+j])}}
      if(shared.length>=3)out.push({word:u,score:s/(mine.sum+theirs.sum),shared,links:ix.total.get(u)});
    }
    out.sort((a,b)=>b.score-a.score||a.word.localeCompare(b.word,'en'));
    for(const o of out.slice(0,n))o.shared.sort((a,b)=>b[1]-a[1]);
    return out.slice(0,n);
  }
  // A feature as a search in the page's own language, for one word.
  function query(w,f){
    const [lemma,pos]=w.split('\t'),[dr,otherLemma,otherPos]=f.split('\t'),rel=dr.slice(1);
    return dr[0]==='>'?'lemma:'+lemma+' pos:'+pos+' rel:'+rel+' head(lemma:'+otherLemma+' pos:'+otherPos+')'
      :'lemma:'+lemma+' pos:'+pos+' child(rel:'+rel+' lemma:'+otherLemma+' pos:'+otherPos+')';
  }
  // The word a result is about: the dictionary form and class that most of its hits have.
  function subject(hits){
    const n=new Map();for(const h of hits)if(open.has(h.t.pos)&&h.t.lemma&&h.t.lemma!=='_')n.set(word(h.t),(n.get(word(h.t))||0)+1);
    const best=[...n].sort((a,b)=>b[1]-a[1])[0];
    return best?{word:best[0],share:best[1]/hits.length}:null;
  }
  function make({root,esc,fmt,run,compare=null,roles=typeof makeOverview==='undefined'?{}:makeOverview.roles}){
    const classes={NOUN:'noun',PROPN:'name',VERB:'verb',ADJ:'adjective',ADV:'adverb'};
    let state=null,cache=null;
    const say=f=>{
      const [dr,other]=f.split('\t'),rel=dr.slice(1),role=roles[rel]||rel;
      return (dr[0]==='>'?esc(role)+', under “'+esc(other)+'”':'has “'+esc(other)+'” under it: '+esc(role))+' <small>['+esc(rel)+']</small>';
    };
    function draw(s){
      const [lemma,pos]=s.word.split('\t'),name='<strong>'+esc(lemma)+'</strong> <small>'+esc(classes[pos])+'</small>';
      if(!s.list){root.innerHTML='<p class="note">'+name+' has too few links in the trees to be compared (fewer than '+least+').</p>';return}
      if(!s.list.length){root.innerHTML='<p class="note">No other '+esc(classes[pos])+' shares at least three of the places where '+name+' stands.</p>';return}
      const max=s.list[0].score,weak=n=>n<firm?' · <strong class="weak">few links</strong>':'';
      root.innerHTML='<p class="lead">Words used like '+name+'</p>'+
        '<p class="second">'+(s.share<1?'Most hits of this search are this word ('+Math.round(100*s.share)+'%). ':'')+'These '+esc(classes[pos])+'s stand in the same places of the sentence most often: under the same words, and with the same words under them. Select one to see what the two share.</p>'+
        '<p class="note">'+name+' has '+fmt(s.links)+' links in the trees.'+(s.links<firm?' <strong class="weak">That is few: the whole list is weak.</strong>':'')+' Each row gives the likeness, the other word’s links, and how many places the two share.</p>'+
        '<div class="alike">'+s.list.map((o,i)=>{
          const other=o.word.split('\t')[0];
          return '<details class="card" data-i="'+i+'"><summary><span class="name">'+esc(other)+'</span><span class="track"><span style="width:'+(o.score/max*100).toFixed(1)+'%"></span></span><span class="num">'+o.score.toFixed(2)+' · '+fmt(o.links)+' links'+weak(o.links)+' · '+fmt(o.shared.length)+' shared</span></summary><div class="why"></div></details>';
        }).join('')+'</div>'+
        '<p class="note foot">Likeness here is of grammatical surroundings, not of meaning: opposites often stand in the same places and come out alike, as in Lin’s own list (p.774). The number runs from 0 to 1 and is Lin’s measure (Lin 1998, pp.769–770) on the links of the trees. Our own choices: words are told apart by dictionary form and word class and compared only within one class; a word with fewer than '+least+' links is left out; two words must share at least three places; a word with fewer than '+firm+' links is marked, because a likeness resting on few links is weak. Lin compared only words found at least 100 times in 64 million words (p.770); this text has about 268,000. A parsing error is counted like any other link, and accuracy of the trees on this text has not been measured.</p>';
    }
    root.addEventListener('toggle',e=>{
      const d=e.target;if(!state?.list||!d.matches?.('details.card')||!d.open)return;
      const box=d.querySelector('.why');if(box.dataset.ready)return;box.dataset.ready='1';
      const o=state.list[+d.dataset.i],a=state.word,b=o.word,A=a.split('\t')[0],B=b.split('\t')[0];
      box.innerHTML='<p class="note">What they share, the strongest first. The numbers are the places where each stands so; select one to read the verses.</p><div class="rows">'+
        o.shared.slice(0,8).map(([f],k)=>'<div class="row3"><span class="name">'+say(f)+'</span>'+
          '<button data-k="'+k+'" data-which="a">'+esc(A)+' '+fmt(state.ix.places.get(a).get(f))+'</button><button data-k="'+k+'" data-which="b">'+esc(B)+' '+fmt(state.ix.places.get(b).get(f))+'</button></div>').join('')+'</div>'+
        (o.shared.length>8?'<p class="note">and '+fmt(o.shared.length-8)+' more.</p>':'')+
        '<p><button data-go="word">Search “'+esc(B)+'”</button>'+(compare?' <button data-go="compare">Set the two side by side</button>':'')+'</p>';
      box.onclick=ev=>{
        const btn=ev.target.closest('button');if(!btn)return;
        const q=w=>'lemma:'+w.split('\t')[0]+' pos:'+w.split('\t')[1];
        if(btn.dataset.go==='word')return run(q(b));
        if(btn.dataset.go==='compare')return compare(q(a),q(b));
        run(query(btn.dataset.which==='a'?a:b,o.shared[+btn.dataset.k][0]));
      };
    },true);
    return {
      // verses = the whole text as loaded (the comparison is always made over all of it); hits = the present result.
      show({verses,hits}){
        cache={verses,ix:index(verses)};
        const who=subject(hits);
        if(!who){state=null;root.innerHTML='<p class="note">This view needs a search for a noun, name, verb, adjective or adverb.</p>';return null}
        state={...who,ix:cache.ix,links:cache.ix.total.get(who.word)||0,list:like(cache.ix,who.word)};draw(state);return state;
      },
      reset(){state=null;root.replaceChildren()},
      figures:()=>state&&{word:state.word,links:state.links,list:(state.list||[]).map(o=>[o.word,o.score,o.links,o.shared.length])}
    };
  }
  return Object.assign(make,{index,like,query,subject});
})();
if(typeof module!=='undefined')module.exports=makeAlike;
