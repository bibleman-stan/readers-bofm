'use strict';
// A word tree: what follows the found words, or what comes before them, drawn as branches (F210). ClAM, 2026-12-30.
// Every hit is one path: its own matched words, then the next printed words one by one. Paths that begin alike
// share a branch, and the number on a branch is the number of hits that run through it. A click on any branch
// opens exactly those lines. Only printed words are used: no dictionary forms, no classes, no trees.
//
// After Wattenberg and Viégas, "The Word Tree, an Interactive Visual Concordance", IEEE Transactions on
// Visualization and Computer Graphics 14(6), 2008, pp. 1221-1228 (ClWiki read it whole: definition p. 1221,
// type size by the square root of the count and the stop at a period p. 1222, order p. 1223, their 1% cut and its
// cost p. 1224).
// Our own choices, all said on the page: capital letters are not told apart; punctuation is passed over; a path
// stops at the end of its verse (or of its book, when the search itself runs across verses: the page gives the
// engine's own at()); a branch needs a least number of hits to be drawn, and the others are gathered in one
// line under their fork; a fork draws at most 12 branches.
// The page gives lines(hits,label). makeWordTree.build() and .shown() count without drawing.
const makeWordTree=(()=>{
  const fold=s=>s.toLowerCase(),most=12,depths=[2,3,4,5,6,8],leasts=[1,2,3,5,10,20,50];
  const blank=(key,level)=>({key,level,count:0,hits:[],forms:new Map(),kids:new Map(),ends:[]});
  const step=(node,key,form,h)=>{
    let k=node.kids.get(key);if(!k)node.kids.set(key,k=blank(key,node.level+1));
    k.count++;k.hits.push(h);k.forms.set(form,(k.forms.get(form)||0)+1);return k;
  };
  // The root holds every hit. Level 0 is the matched wording itself, level k the k-th word beyond its edge.
  function build({hits,side='after',depth=5,at=null}){
    const root=blank('',-1);root.count=hits.length;root.hits=hits;root.side=side;root.depth=depth;
    for(const h of hits){
      const v=h.v,own=[];
      for(let i=h.t.w;i<=h.last;i++)own.push(v.words[i].form);
      let node=step(root,fold(own.join(' ')),own.join(' '),h);
      for(let k=1;k<=depth;k++){
        const i=side==='after'?h.last+k:h.t.w-k,word=v.words[i]||at?.(v,i)?.word;
        if(!word){node.ends.push(h);break}
        node=step(node,fold(word.form),word.form,h);
      }
    }
    return root;
  }
  const label=node=>[...node.forms].sort((a,b)=>b[1]-a[1]||a[0].localeCompare(b[0],'en'))[0][0];
  // What a fork draws: its branches with at least `least` hits, most first, and never more than 12; the rest
  // of its hits in two heaps, those whose wording goes on in some rarer way and those where the text stops.
  function shown(node,least){
    const all=[...node.kids.values()].sort((a,b)=>b.count-a.count||a.key.localeCompare(b.key,'en'));
    const branches=all.filter(k=>k.count>=least).slice(0,most),rest=all.filter(k=>!branches.includes(k));
    return {branches,rest,restHits:rest.flatMap(k=>k.hits),ends:node.ends};
  }
  // A stretch without a fork is one piece: while all of a node's hits go on with the same next word.
  function run(node){
    const nodes=[node];
    while(node.kids.size===1&&!node.ends.length){node=node.kids.values().next().value;nodes.push(node)}
    return nodes;
  }
  const floorFor=n=>n<20?1:Math.max(2,Math.round(n/300));
  function make({root,esc,fmt,lines}){
    let state={side:'after',depth:5,least:null},input=null,nodes=[];
    const places=n=>fmt(n)+(n===1?' place':' places');
    const say=(path,side)=>(side==='after'?path:[...path].reverse()).join(' ');
    function draw(){
      const {hits,query}=input,{side,depth}=state;
      if(!hits.length){root.innerHTML='<p class="note">Nothing was found, so there is nothing to branch from.</p>';return}
      const tree=build({hits,side,depth,at:input.at}),auto=floorFor(hits.length),least=state.least??leasts.filter(x=>x<=auto).at(-1);
      nodes=[];
      const size=n=>(13+15*Math.sqrt(n/hits.length)).toFixed(1);
      const keep=(hits,text)=>nodes.push({hits,text})-1;
      const edge=(input.at?'the book':'the verse')+(side==='after'?' ends':' begins');
      // What becomes of a leaf's hits, since nothing is drawn under it: some go on in ways not drawn, some reach the edge.
      const tail=s=>{const on=s.restHits.length,end=s.ends.length;return on||end?'; '+[on?fmt(on)+(on===1?' goes':' go')+' on in ways not drawn':'',end?fmt(end)+' at the place where '+edge:''].filter(Boolean).join(', '):''};
      const leaf=(cls,hits,words,text)=>'<li><button class="'+cls+'" data-n="'+keep(hits,text)+'">'+words+' <span class="n">'+fmt(hits.length)+'</span></button></li>';
      // One piece of the tree: a stretch of words, then its fork.
      const piece=(first,path)=>{
        const stretch=run(first),last=stretch.at(-1),words=stretch.map(label),full=[...path,...words];
        const text='“'+say(full,side)+'”';
        const parts=words.map((w,i)=>stretch[i].level===0?'<b>'+esc(w)+'</b>':esc(w));
        const s=shown(last,least),fork=s.branches.length>0;
        let kids=s.branches.map(k=>piece(k,full)).join('');
        // A fork says what it leaves out. A branch that only goes on in rarer ways is a leaf, marked with dots.
        const more=!fork&&s.rest.length>0;
        if(fork){
          if(s.rest.length)kids+=leaf('wt-rest',s.restHits,fmt(s.rest.length)+(s.rest.length===1?' other wording':' other wordings'),
            (side==='after'?'Other wordings after ':'Other wordings before ')+text);
          if(s.ends.length)kids+=leaf('wt-rest',s.ends,edge,text+(side==='after'?' at the end of ':' at the start of ')+(input.at?'a book':'a verse'));
        }
        return '<li'+(kids?' class="fork"':'')+'><span class="wt-row">'+
          (kids?'<button class="wt-fold" aria-expanded="true" title="Hide or show these branches" aria-label="Branches of '+esc(text)+'">−</button>':'')+
          '<button class="wt-word" data-n="'+keep(last.hits,text)+'" style="font-size:'+size(last.count)+'px" title="'+esc(text)+': '+places(last.count)+(fork?'':tail(s))+'. Click to read them.">'+
          (more&&side==='before'?'<span class="more">… </span>':'')+(side==='after'?parts:[...parts].reverse()).join(' ')+(more&&side==='after'?'<span class="more"> …</span>':'')+' <span class="n">'+fmt(last.count)+'</span></button></span>'+
          (kids?'<ul class="wt-kids">'+kids+'</ul>':'')+'</li>';
      };
      const top=shown(tree,least);
      let body;
      if(tree.kids.size===1)body=piece(tree.kids.values().next().value,[]);
      else{
        // Several wordings were found (a dictionary form, a pattern): the search itself is the root.
        let kids=top.branches.map(k=>piece(k,[])).join('');
        if(top.rest.length)kids+=leaf('wt-rest',top.restHits,fmt(top.rest.length)+(top.rest.length===1?' other wording':' other wordings')+' found','Other wordings found by '+query);
        body='<li class="fork"><span class="wt-row"><button class="wt-word" data-n="'+keep(hits,query)+'" style="font-size:'+size(hits.length)+'px"><code>'+esc(query)+'</code> <span class="n">'+fmt(hits.length)+'</span></button></span><ul class="wt-kids">'+kids+'</ul></li>';
      }
      // The first line says what the tree shows: the commonest next word, and the longest wording that returns.
      const firsts=new Map();
      for(const own of tree.kids.values())for(const k of own.kids.values()){const e=firsts.get(k.key)||{key:k.key,count:0,forms:new Map()};e.count+=k.count;for(const [f,c] of k.forms)e.forms.set(f,(e.forms.get(f)||0)+c);firsts.set(k.key,e)}
      const first=[...firsts.values()].sort((a,b)=>b.count-a.count||a.key.localeCompare(b.key,'en'))[0];
      let long=null;
      const walk=(node,path)=>{const p=[...path,label(node)];if(node.count>=2&&node.level>=2&&(!long||node.level>long.node.level||node.level===long.node.level&&node.count>long.node.count))long={node,path:p};if(node.count>=2)for(const k of node.kids.values())walk(k,p)};
      for(const own of tree.kids.values())walk(own,[]);
      const lead=first?'<p class="lead">The commonest '+(side==='after'?'next word':'word before')+' is <strong>“'+esc(label(first))+'”</strong></p><p class="second"><strong>'+fmt(first.count)+'</strong> of '+places(hits.length)+'.'+
        (long?' Looking up to '+depth+' words '+(side==='after'?'ahead':'back')+', one of the longest repeated phrases is <button class="wt-long" data-n="'+keep(long.node.hits,'“'+say(long.path,side)+'”')+'">“'+esc(say(long.path,side))+'”</button> ('+places(long.node.count)+').':'')+'</p>':
        '<p class="lead">'+(side==='after'?'Nothing follows':'Nothing comes before')+' in the same '+(input.at?'book':'verse')+'.</p>';
      const pick=(name,list,now,word)=>'<label>'+word+' <select data-set="'+name+'">'+list.map(x=>'<option value="'+x+'"'+(x===now?' selected':'')+'>'+x+'</option>').join('')+'</select></label>';
      root.innerHTML=lead+
        '<div class="wt-tools"><span class="wt-sides" role="group" aria-label="Direction">'+
          [['after','What follows'],['before','What comes before']].map(([k,w])=>'<button data-side="'+k+'" aria-pressed="'+(side===k)+'">'+w+'</button>').join('')+'</span>'+
          pick('depth',depths,depth,'How many words to show '+(side==='after'?'after':'before')+' the search')+pick('least',leasts,least,'A branch needs at least')+'<span class="note">'+(least===1?'place':'places')+'</span></div>'+
        '<div class="wt-scroll"><ul class="wt '+side+'">'+body+'</ul></div>'+
        '<p class="note foot">Each branch is a wording; its number is how many of the '+places(hits.length)+' run through it. Click one to read its lines.</p>'+
        '<details class="wt-how"><summary>How this is counted</summary>'+
        '<p class="note">At each split we show up to '+most+' of the most frequent continuations. “Other wordings” groups the rest'+(least>1?', that is those found in fewer than '+places(least)+' and any beyond the twelfth':'')+', with their number and their places. '+
          'Dots mean there are continuations we have not shown. Click the phrase to read every occurrence. A larger word stands for more places. Capital letters are not told apart, and a phrase stops at the end of its '+(input.at?'book':'verse')+'. '+
          'The depth, the least number and the '+most+' are our choices. The '+most+' is fixed; the two boxes above change the other two. Use the arrow keys to move through the tree.</p>'+
        '<p class="note">Adapted from Wattenberg and Viégas (2008, pp. 1221–1223). Like them, we use a square-root scale to make frequent phrases larger. We add a minimum size for readability and ignore punctuation, periods too, '+
          'so phrases that differ only in punctuation share a branch and a phrase can run into the next sentence. They keep the order of the text unless told otherwise; ours stand by count. A tree shows how words are arranged, not what they mean.</p></details>';
      if(side==='before'){const box=root.querySelector?.('.wt-scroll');if(box)box.scrollLeft=box.scrollWidth}
    }
    root.addEventListener('click',e=>{
      const at=s=>e.target.closest?.(s);
      const side=at('[data-side]');if(side){state.side=side.dataset.side;draw();root.querySelector?.('[data-side="'+state.side+'"]')?.focus();return}
      const fold=at('.wt-fold');
      if(fold){const li=fold.closest('li'),shut=li.classList.toggle('shut');fold.setAttribute('aria-expanded',String(!shut));fold.textContent=shut?'+':'−';return}
      const b=at('[data-n]');if(b){const n=nodes[+b.dataset.n];lines(n.hits,n.text)}
    });
    root.addEventListener('change',e=>{
      const s=e.target.closest?.('[data-set]');if(!s)return;
      state[s.dataset.set]=+s.value;draw();root.querySelector?.('[data-set="'+s.dataset.set+'"]')?.focus();
    });
    // Arrow keys: up and down through the branches in sight; toward the branches opens a fork or steps into it,
    // away from them closes it or steps back to the fork it grew from.
    root.addEventListener('keydown',e=>{
      const b=e.target.closest?.('.wt [data-n]');if(!b||!/^Arrow/.test(e.key))return;
      const all=[...root.querySelectorAll('.wt [data-n]')].filter(x=>x.offsetParent!==null),i=all.indexOf(b),li=b.closest('li');
      const inward=state.side==='after'?'ArrowRight':'ArrowLeft',outward=state.side==='after'?'ArrowLeft':'ArrowRight';
      let go=null;
      if(e.key==='ArrowDown')go=all[i+1];else if(e.key==='ArrowUp')go=all[i-1];
      else if(e.key===inward){if(li.classList.contains('shut'))li.querySelector('.wt-fold').click();else go=li.querySelector(':scope > ul [data-n]')}
      else if(e.key===outward){if(li.classList.contains('fork')&&!li.classList.contains('shut')&&b.classList.contains('wt-word'))li.querySelector('.wt-fold').click();else go=li.parentElement.closest('li')?.querySelector('[data-n]')}
      if(go)go.focus();e.preventDefault();
    });
    return {
      show(next){
        input=next;
        state={side:next.side??'after',depth:next.depth??5,least:next.least??null};
        if(!['before','after'].includes(state.side)||!depths.includes(state.depth)||
            (state.least!==null&&!leasts.includes(state.least)))throw Error('Check the word tree direction, depth and minimum.');
        draw();
      },
      reset(){input=null;nodes=[];root.innerHTML=''},
      figures:()=>input&&{side:state.side,depth:state.depth,least:state.least??leasts.filter(x=>x<=floorFor(input.hits.length)).at(-1),nodes:nodes.map(n=>[n.text,n.hits.length])}
    };
  }
  return Object.assign(make,{build,shown,run,label,floorFor,depths,leasts,most});
})();
if(typeof module!=='undefined')module.exports=makeWordTree;
