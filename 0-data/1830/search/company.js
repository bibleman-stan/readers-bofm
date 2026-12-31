'use strict';
// "The company it keeps": the words that stand near the found words, drawn around them (F210). ClAM, 2026-12-31.
// The Neighbors table lists the words near a search, one row each. This view draws the strongest of them around
// the found words, and adds what a list cannot show: which of those words also come together at the same hit
// ("faith" with "hope" and with "charity": do the two stand near the same "faith"?).
// Everything is a count from the hits of the search:
//  - A word counts each time it stands within so many printed words before or after a hit, inside the verse. The
//    words of the hit itself are not counted. These are the pairs of the Neighbors table, with the same windows.
//  - The score is the one of that table: logDice = 14 + log2(2 x pairs / (hits + the word's count in the text
//    searched)), Rychly 2008, p. 9. The words drawn are those with the highest score among the words with at least
//    so many pairs; equal scores go by pairs, then by the alphabet.
//  - "Mostly before" and "mostly after": at least two of three of a word's pairs lie on that side.
//  - A line between two words counts the hits that have both in their window. It says nothing of how the two stand
//    to each other elsewhere in the text. A line is drawn from the same least number as a word.
//  - A printed form that the search itself finds as a hit of one word is not drawn (the "faith" beside another
//    "faith"), wherever it stands: with a search by grammar (pos:PROPN) that also leaves out a "king" that is no
//    hit where it stands, because "King" is a hit elsewhere. The page says how many pairs are left out and offers
//    to draw these words too (CodWiki's run, wiki f61cc65f).
//  - The page says "hits", not "places": hits are not merged, as in the Neighbors table, so a printed word that the
//    search finds twice counts twice (CodWiki).
// In the picture the distance from the middle follows the score and nothing else: the rings carry the numbers. A
// word that stands more often after the found words is on the right, the others on the left; the word that keeps
// most to its side lies on the level of the middle. The size of a dot follows the pairs.
// The picture follows the collocation graph described by Brezina (Statistics in Corpus Linguistics, 2018, section
// 3.3): the searched word in the middle, the nearer the stronger, left and right for before and after (ClWiki's
// reading, 2026-12-31). Ours: the size of the dots (there the shade of the color shows the collocate's frequency),
// the lines between two words, and the limit of two times of three. This is not a collocation network: there a net
// goes on from a neighbor to that neighbor's own collocates; here a line joins two neighbors near the same hit.
// The page gives lines(hits,label) and run(query). makeCompany.count() counts without drawing, makeCompany.place()
// lays out; figures() is what the address keeps.
const makeCompany=(()=>{
  const SPANS=[2,5,10],MINS=[2,3,5,10],TOPS=[8,12,16,24];   // SPANS: the window sizes of the page's own lines
  const W=540,NEAR=72,FAR=118,RIM=136,GAP=22;   // sizes for names of 19 units, which a phone shows at 12 px
  const WRONG='Check the number of words each side, the least number of times and the number of words drawn.';
  const fold=s=>String(s).toLowerCase().replace(/[‘’]/g,"'");
  const score=(pairs,hits,all)=>14+Math.log2(2*pairs/(hits+all));
  const kept=new WeakMap();
  const textOf=verses=>{let m=kept.get(verses);if(m)return m;
    const all=new Map();for(const v of verses)for(const w of v.words){const k=fold(w.form);all.set(k,(all.get(k)||0)+1)}
    kept.set(verses,m={all,has:new Set(verses)});return m};
  // count({verses,hits,span,min,top}) -> {span,min,top,hits,outside,companions,shown,ties,self}
  // shown: the words drawn, strongest first: {key,shown,pairs,before,after,side,all,score,hits}
  // ties: {a,b,n,hits} for two drawn words with at least min hits that have both, most first
  // self: the pairs of printed forms that the search itself finds (drawn only with own:true)
  function count({verses,hits,span=5,min=3,top=12,own:too=false}){
    const {all,has}=textOf(verses),C=new Map(),own=new Set(),counted=[];let outside=0;
    for(const h of hits){if(!has.has(h.v)){outside++;continue}counted.push(h);if(h.last===h.t.w)own.add(fold(h.v.words[h.t.w].form))}
    const around=(h,f)=>{const {v,t,last}=h;for(let i=Math.max(0,t.w-span);i<=Math.min(last+span,v.words.length-1);i++)if(i<t.w||i>last)f(v.words[i],i<t.w)};
    for(const h of counted)around(h,(w,before)=>{
      const k=fold(w.form);let c=C.get(k);if(!c)C.set(k,c={key:k,pairs:0,before:0,after:0,hits:[],forms:new Map()});
      c.pairs++;before?c.before++:c.after++;if(c.hits[c.hits.length-1]!==h)c.hits.push(h);c.forms.set(w.form,(c.forms.get(w.form)||0)+1);
    });
    let self=0;const rows=[];
    for(const c of C.values()){
      if(own.has(c.key)){self+=c.pairs;if(!too)continue}
      if(c.pairs<min)continue;
      c.all=all.get(c.key);c.score=score(c.pairs,counted.length,c.all);
      c.shown=[...c.forms].reduce((a,b)=>b[1]>a[1]?b:a)[0];
      c.side=c.before*3>=c.pairs*2?'before':c.after*3>=c.pairs*2?'after':'';
      rows.push(c);
    }
    rows.sort((a,b)=>b.score-a.score||b.pairs-a.pairs||(a.key<b.key?-1:a.key>b.key?1:0));
    const shown=rows.slice(0,top),at=new Map(shown.map((c,i)=>[c.key,i])),T=new Map();
    for(const h of counted){
      const got=new Set();around(h,w=>{const j=at.get(fold(w.form));if(j!=null)got.add(j)});
      const g=[...got].sort((a,b)=>a-b);
      for(let x=0;x<g.length;x++)for(let y=x+1;y<g.length;y++){const id=g[x]*64+g[y];let t=T.get(id);if(!t)T.set(id,t={a:shown[g[x]],b:shown[g[y]],hits:[]});t.hits.push(h)}
    }
    const ties=[...T.values()].filter(t=>t.hits.length>=min).map(t=>({...t,n:t.hits.length}))
      .sort((x,y)=>y.n-x.n||at.get(x.a.key)-at.get(y.a.key)||at.get(x.b.key)-at.get(y.b.key));
    return {span,min,top,hits:counted.length,outside,companions:rows.length,shown,ties,self};
  }
  // place(shown) -> {nodes:[{c,right,turn,x,y,r,lx,ly}],rings:[{score,r}],w,h,cx,cy}
  // The distance from the middle follows the score and nothing else. A word that stands after the found words more
  // often than before goes to the right, the others to the left (equal: by turns). On each side the word with the
  // largest share on that side lies on the level of the middle, and the shares fall toward the top and the bottom.
  // The names stand in a column outside the rings, a line's height apart; the picture grows when a side is full.
  function place(shown){
    const n=shown.length;if(!n)return {nodes:[],rings:[],w:W,h:400,cx:W/2,cy:200};
    const hi=shown[0].score,lo=shown[n-1].score,most=shown.reduce((a,c)=>Math.max(a,c.pairs),0);
    const far=s=>hi>lo?NEAR+(hi-s)/(hi-lo)*(FAR-NEAR):(NEAR+FAR)/2;
    const sides=[[],[]];let even=0;
    for(const c of shown)sides[c.after>c.before?1:c.after<c.before?0:even++%2].push(c);
    const nodes=[];
    sides.forEach((list,right)=>{
      const share=c=>(right?c.after:c.before)/c.pairs,m=list.length;
      const by=list.slice().sort((a,b)=>share(b)-share(a)||b.score-a.score||(a.key<b.key?-1:1));
      // the slots from top to bottom; the middle one is filled first, then by turns the one above and the one below
      const mid=Math.floor((m-1)/2),slot=[];for(let k=0;slot.length<m;k++){if(k===0)slot.push(mid);else{if(mid-k>=0)slot.push(mid-k);if(mid+k<m)slot.push(mid+k)}}
      const step=m>1?Math.min(20,(m>14?160:140)/(m-1))*Math.PI/180:0,rows=new Array(m);
      by.forEach((c,i)=>{const j=slot[i],up=(j-(m-1)/2)*step,d=far(c.score);
        rows[j]={c,right:!!right,turn:right?up:Math.PI-up,dx:(right?1:-1)*d*Math.cos(up),dy:d*Math.sin(up),r:5+8*Math.sqrt(c.pairs/most),ly:RIM*Math.sin(up)}});
      for(let j=mid-1;j>=0;j--)rows[j].ly=Math.min(rows[j].ly,rows[j+1].ly-GAP);
      for(let j=mid+1;j<m;j++)rows[j].ly=Math.max(rows[j].ly,rows[j-1].ly+GAP);
      nodes.push(...rows);
    });
    const h=Math.max(400,2*Math.ceil(nodes.reduce((a,x)=>Math.max(a,Math.abs(x.ly)),0))+48),cx=W/2,cy=h/2;
    for(const x of nodes){x.x=cx+x.dx;x.y=cy+x.dy;x.lx=cx+(x.right?1:-1)*Math.sqrt(Math.max(RIM*RIM-x.ly*x.ly,3600));x.ly=cy+x.ly;delete x.dx;delete x.dy}
    const rings=[];
    if(hi>lo){rings.push({score:hi,r:NEAR});for(let s=Math.ceil(hi)-1;s>lo;s--)if(hi-s>(hi-lo)*0.22&&s-lo>(hi-lo)*0.22)rings.push({score:s,r:far(s)});rings.push({score:lo,r:FAR})}
    else rings.push({score:hi,r:(NEAR+FAR)/2});
    return {nodes,rings,w:W,h,cx,cy};
  }

  function make({root,esc,fmt,lines=null,run=null}){
    let input=null,state=null,C=null;
    const q=s=>'“'+esc(s)+'”';
    const times=n=>n===1?'once':n===2?'twice':fmt(n)+' times';
    const plural=(n,one,many)=>fmt(n)+' '+(n===1?one:many);
    const two=x=>x.toFixed(1);
    const what=()=>input.query?q(input.query):'the found words';
    const pick=key=>C.shown.find(c=>c.key===key)||null;
    const tieOf=id=>{const [a,b]=String(id).split('|');return C.ties.find(t=>t.a.key===a&&t.b.key===b)||null};
    const id=t=>t.a.key+'|'+t.b.key;
    function picture(drawn){
      const P=place(C.shown),{cx,cy}=P,at=new Map(P.nodes.map(n=>[n.c.key,n])),most=C.ties.reduce((a,t)=>Math.max(a,t.n),0);
      const f=x=>(Math.round(x*10)/10).toString();
      // every ring is drawn; a ring between the first and the last has its number only where there is room for it
      const last=P.rings[P.rings.length-1];let room=P.rings[0].r;
      const rings=P.rings.map((r,i)=>{const named=i===0||r===last||(r.r-room>=18&&last.r-r.r>=18);if(named)room=r.r;
        return '<circle class="cy-ring" cx="'+cx+'" cy="'+cy+'" r="'+f(r.r)+'"/>'+(named?'<text class="cy-rl" x="'+cx+'" y="'+f(cy-r.r-3)+'" text-anchor="middle">'+(Number.isInteger(r.score)?r.score:two(r.score))+'</text>':'')}).join('');
      // from the middle to the dot, and on to the name
      const spokes=P.nodes.map(n=>'<polyline class="cy-spoke" points="'+cx+','+cy+' '+f(n.x)+','+f(n.y)+' '+f(n.lx+(n.right?-4:4))+','+f(n.ly)+'"/>').join('');
      const tiesHTML=drawn.map(t=>{const a=at.get(t.a.key),b=at.get(t.b.key),on=state.tie===id(t)||state.pick===t.a.key||state.pick===t.b.key,xy='x1="'+f(a.x)+'" y1="'+f(a.y)+'" x2="'+f(b.x)+'" y2="'+f(b.y)+'"';
        const say=esc(t.a.shown)+' and '+esc(t.b.shown)+': both near '+plural(t.n,'hit','hits');
        return '<g class="cy-tie'+(on?' cy-on':'')+'" data-tie="'+esc(id(t))+'" tabindex="0" role="button" aria-pressed="'+(state.tie===id(t))+'" aria-label="'+say+'"><title>'+say+'</title>'+
          '<line class="cy-hit" '+xy+'/><line class="cy-line" '+xy+' stroke-width="'+f(1+4*t.n/most)+'"/></g>'}).join('');
      const nodes=P.nodes.map(n=>{const c=n.c;
        const label=(c.side==='before'?'◂ ':'')+esc(c.shown)+(c.side==='after'?' ▸':'');
        const say=esc(c.shown)+': '+times(c.pairs)+' together at '+plural(c.hits.length,'hit','hits')+', '+fmt(c.before)+' before and '+fmt(c.after)+' after, score '+two(c.score);
        return '<g class="cy-node" data-word="'+esc(c.key)+'" tabindex="0" role="button" aria-pressed="'+(state.pick===c.key)+'" aria-label="'+say+'"><title>'+say+'</title>'+
          '<circle cx="'+f(n.x)+'" cy="'+f(n.y)+'" r="'+f(n.r)+'"/><text x="'+f(n.lx)+'" y="'+f(n.ly+5)+'" text-anchor="'+(n.right?'start':'end')+'">'+label+'</text></g>'}).join('');
      // the found words in the middle, on one line or two
      const name=input.query||'found words',cut=s=>s.length>12?s.slice(0,11)+'…':s;let rows=[name];
      if(name.length>12){const words=name.split(' ');let a='';while(words.length>1&&(a+' '+words[0]).trim().length<=12)a=(a+' '+words.shift()).trim();rows=a?[a,words.join(' ')]:[name]}
      rows=rows.map(cut);const wide=Math.max(44,Math.max(...rows.map(s=>s.length))*9+16),tall=rows.length*19+10;
      const mid='<g class="cy-mid"><rect x="'+f(cx-wide/2)+'" y="'+f(cy-tall/2)+'" width="'+f(wide)+'" height="'+tall+'" rx="14"/>'+
        rows.map((s,i)=>'<text x="'+cx+'" y="'+f(cy+5+(i-(rows.length-1)/2)*19)+'" text-anchor="middle">'+esc(s)+'</text>').join('')+'</g>';
      return '<svg class="cy-map" viewBox="0 0 '+P.w+' '+P.h+'" role="group" aria-label="The '+plural(C.shown.length,'word','words')+' drawn around '+(input.query?esc(input.query):'the found words')+'">'+rings+spokes+tiesHTML+nodes+mid+'</svg>';
    }
    function panel(){
      const t=state.tie?tieOf(state.tie):null,c=state.pick?pick(state.pick):null;
      if(t)return '<p><b>'+esc(t.a.shown)+'</b> and <b>'+esc(t.b.shown)+'</b> both stand within '+C.span+' words of '+fmt(t.n)+' of the '+plural(C.hits,'hit','hits')+' of '+what()+'.</p>'+
        (lines?'<p><button type="button" class="sd-link" data-lines="tie">Read the '+plural(t.n,'line','lines')+'</button></p>':'');
      if(c){
        const mine=C.ties.filter(t=>t.a===c||t.b===c);
        return '<p><b>'+esc(c.shown)+'</b> stands within '+C.span+' words of '+what()+' '+times(c.pairs)+': '+fmt(c.before)+' before and '+fmt(c.after)+' after, at '+fmt(c.hits.length)+' of the '+plural(C.hits,'hit','hits')+'. '+
          'It is in the text searched '+times(c.all)+'. Score '+two(c.score)+'.</p>'+
          (mine.length?'<p>Near the same hit as: '+mine.map(t=>{const o=t.a===c?t.b:t.a;return '<button type="button" class="sd-link" data-tie="'+esc(id(t))+'">'+esc(o.shown)+' ('+fmt(t.n)+')</button>'}).join(', ')+'</p>':'')+
          '<p class="cy-acts">'+(lines?'<button type="button" class="sd-link" data-lines="word">Read the '+plural(c.hits.length,'line','lines')+'</button>':'')+
          (run?'<button type="button" class="sd-link" data-run="'+esc(c.key)+'">Search '+q(c.shown)+'</button>':'')+'</p>';
      }
      return '<p class="note">Choose a word or a line in the picture to see its numbers and its lines.</p>';
    }
    function draw(){
      if(!C)C=count({verses:input.verses,hits:input.hits,span:state.span,min:state.min,top:state.top,own:state.own});
      if(state.pick&&!pick(state.pick))state.pick='';
      if(state.tie&&!tieOf(state.tie))state.tie='';
      const sel=(name,list,now,label)=>'<label>'+label[0]+' <select data-set="'+name+'">'+list.map(x=>'<option value="'+x+'"'+(x===now?' selected':'')+'>'+x+'</option>').join('')+'</select>'+(label[1]?' '+label[1]:'')+'</label>';
      const tools='<div class="sd-tools">'+sel('span',SPANS,state.span,['Within','words'])+sel('min',MINS,state.min,['At least','times'])+sel('top',TOPS,state.top,['Draw','words'])+
        (C.self||state.own?'<label class="sd-box"><input type="checkbox" data-set="own"'+(state.own?' checked':'')+'> Also draw words that the search itself finds</label>':'')+'</div>';
      if(!C.hits){root.innerHTML='<p class="lead">The search found nothing, so there is nothing to draw.</p>';return}
      if(!C.shown.length){
        const less=MINS.filter(m=>m<state.min).pop(),wider=SPANS.find(s=>s>state.span);
        root.innerHTML='<p class="lead">No word stands within '+state.span+' words of '+what()+' at least '+times(state.min)+'.</p>'+tools+
          '<p class="note">'+(less?'Ask for fewer times':'')+(less&&wider?' or ':'')+(wider?(less?'':'Ask for ')+'more words each side':'')+(less||wider?'.':'With '+plural(C.hits,'hit','hits')+' there is too little to count.')+'</p>';return}
      const k=C.shown.length,some=C.companions>k;
      const lead='Around '+what()+': '+(some?'the '+fmt(k)+' most strongly tied of the '+fmt(C.companions)+' words':k===1?'the one word':'the '+fmt(k)+' words')+
        ' that stand'+(k===1&&!some?'s':'')+' within '+C.span+' words of its '+plural(C.hits,'hit','hits')+' at least '+times(C.min)+'.';
      const drawn=state.all?C.ties:C.ties.slice(0,C.top);
      const cap='Nearer the middle: more strongly tied; the rings give the score. A larger dot: more often together. ◂ mostly before '+what()+', ▸ mostly after. '+
        (C.ties.length?'A line joins two words that stand near the same hit'+(C.ties.length>drawn.length?'; the '+fmt(drawn.length)+' lines with the most hits are drawn, of '+fmt(C.ties.length)+'. <button type="button" class="sd-link" data-all="1">Draw all '+fmt(C.ties.length)+'</button>':
          state.all&&C.ties.length>C.top?'; all '+fmt(C.ties.length)+' are drawn. <button type="button" class="sd-link" data-all="">Draw the '+fmt(C.top)+' with the most hits</button>':'.'):'No two of these words stand together near '+fmt(C.min)+' hits.')+
        ' Left of the middle: the words that stand before '+what()+' more often than after; right: more often after. The nearer a word is to the top or the bottom, the more it stands on both sides; words that stand as often before as after go left and right by turns.';
      const list='<details class="cy-list"><summary>The same as a list</summary><div class="cy-rows" role="table" aria-label="The words drawn">'+
        '<div role="row" class="cy-row cy-head"><span role="columnheader">Word</span><span role="columnheader">Together</span><span role="columnheader">At hits</span><span role="columnheader">Before</span><span role="columnheader">After</span><span role="columnheader">In the text</span><span role="columnheader">Score</span></div>'+
        C.shown.map(c=>'<div role="row" class="cy-row"><span role="cell"><button type="button" class="sd-link" data-word="'+esc(c.key)+'">'+esc(c.shown)+'</button></span><span role="cell">'+fmt(c.pairs)+'</span><span role="cell">'+fmt(c.hits.length)+'</span><span role="cell">'+fmt(c.before)+'</span><span role="cell">'+fmt(c.after)+'</span><span role="cell">'+fmt(c.all)+'</span><span role="cell">'+two(c.score)+'</span></div>').join('')+'</div>'+
        (C.ties.length?'<p class="note">Two words near the same hit: '+C.ties.map(t=>'<button type="button" class="sd-link" data-tie="'+esc(id(t))+'">'+esc(t.a.shown)+' and '+esc(t.b.shown)+' ('+fmt(t.n)+')</button>').join(', ')+'</p>':'')+'</details>';
      const how='<details class="cy-how"><summary>How this is counted</summary><p class="note">A word counts each time it stands within '+C.span+' printed words before or after a hit, inside the verse; the words of the hit itself are not counted. '+
        'The score is logDice = 14 + log₂(2 × times together / (hits + the word’s count in the text searched)) (Rychlý 2008, p. 9): it rises with the times together and falls as either of the two counts grows, so a very common word must be near much more often to score as high. '+
        'Words are counted as printed, without regard to capital letters: “claim” and “claimeth” are two words. '+
        'The words drawn are those with the highest score among the words that are near at least '+times(C.min)+'. “Mostly before” and “mostly after” mean at least two times of three. '+
        'A line counts the hits that have both words within '+C.span+' words; it does not say how the two stand to each other elsewhere in the text. '+
        (C.self?(state.own?'Words that the search itself finds are drawn too (near a hit '+times(C.self)+'). ':'A spelling that the search finds as a single word is not drawn, even where it stands near a hit without being one ('+times(C.self)+' here); the box above draws these words too. '):'')+
        (C.outside?plural(C.outside,'hit lies','hits lie')+' outside the text searched and '+(C.outside===1?'is':'are')+' not counted. ':'')+
        'The pairs and scores are those of the Neighbors table.</p>'+
        '<p class="note">The picture follows the collocation graph described by Brezina (Statistics in Corpus Linguistics, 2018, section 3.3): the nearer, the stronger; left and right for before and after. '+
        'The size of the dots, the lines between two words and the limit of two times of three are ours.</p></details>';
      root.innerHTML='<p class="lead">'+lead+'</p>'+tools+'<div class="cy-wrap">'+picture(drawn)+'<div class="cy-panel" aria-live="polite">'+panel()+'</div></div>'+
        '<p class="note cy-cap">'+cap+'</p>'+list+how;
    }
    const choose=(b)=>{
      if(b.dataset.word!=null){state.pick=state.pick===b.dataset.word&&!state.tie?'':b.dataset.word;state.tie='';return true}
      if(b.dataset.tie!=null){state.tie=state.tie===b.dataset.tie?'':b.dataset.tie;state.pick='';return true}
      return false;
    };
    root.addEventListener('click',e=>{
      if(!input)return;const at=s=>e.target.closest?.(s);let b;
      if((b=at('[data-lines]'))&&lines){
        const t=state.tie?tieOf(state.tie):null,c=state.pick?pick(state.pick):null,near=' within '+C.span+' words of '+(input.query?'“'+input.query+'”':'the found words');
        if(b.dataset.lines==='tie'&&t)lines(t.hits,'The company it keeps: “'+t.a.shown+'” and “'+t.b.shown+'”'+near);
        else if(b.dataset.lines==='word'&&c)lines(c.hits,'The company it keeps: “'+c.shown+'”'+near);
        return}
      if((b=at('[data-run]'))&&run){run(b.dataset.run);return}
      if((b=at('[data-all]'))){state.all=!!b.dataset.all;draw();return}
      if((b=at('[data-word],[data-tie]'))&&choose(b))draw();
    });
    root.addEventListener('keydown',e=>{
      if(!input||(e.key!=='Enter'&&e.key!==' '))return;const b=e.target.closest?.('g[data-word],g[data-tie]');
      if(b&&choose(b)){e.preventDefault?.();draw()}
    });
    root.addEventListener('change',e=>{
      if(!input)return;const s=e.target.closest?.('[data-set]');if(!s)return;const x=+s.value;
      if(s.dataset.set==='own')state.own=!!s.checked;
      else if(s.dataset.set==='span'&&SPANS.includes(x))state.span=x;
      else if(s.dataset.set==='min'&&MINS.includes(x))state.min=x;
      else if(s.dataset.set==='top'&&TOPS.includes(x))state.top=x;
      else return;
      C=null;draw();
    });
    return {
      // show({verses,hits,query,span,min,top,own,all,pick,tie}): pick is a word drawn, tie two of them ("hope|charity")
      show(next){
        const span=next.span??5,min=next.min??3,top=next.top??12;
        if(!SPANS.includes(span)||!MINS.includes(min)||!TOPS.includes(top)){input=null;state=null;C=null;throw Error(WRONG)}
        input=next;C=null;state={span,min,top,own:!!next.own,all:!!next.all,pick:next.tie?'':fold(next.pick||''),tie:next.tie||''};draw();
      },
      reset(){input=null;state=null;C=null;root.innerHTML=''},
      figures:()=>input?{span:state.span,min:state.min,top:state.top,own:state.own,all:state.all,pick:state.pick,tie:state.tie,hits:C.hits,outside:C.outside,companions:C.companions,
        shown:C.shown.length,ties:C.ties.length,drawn:state.all?C.ties.length:Math.min(C.ties.length,C.top),self:C.self}:null
    };
  }
  return Object.assign(make,{count,place,SPANS,MINS,TOPS});
})();
if(typeof module!=='undefined')module.exports=makeCompany;
