'use strict';
// Wording that stands in two or more places of this text (F210, idea A). ClAM, 2026-12-31.
// The page for the table that repeats-build.cjs makes: every pair of passages of this text with the same wording by the
// rule of Olsen, Horton and Roe (2011), set on the text against itself. The page lists the pairs, the longest first,
// the two passages side by side with the repeated stretch marked.
//
// The words on the page are ClWiki's ruling (2026-12-31): "repeated wording" (not "shared", which is for two texts),
// the sentence "Repetition alone does not show why the wording is repeated.", and no word that says which place had
// the wording first: the two places are named by their order in the text only.
//
// Our own steps, said on the page:
//  - setting the text beside itself, a passage never with itself, each pair once (the builder);
//  - a run that stands in more than data.settings.most places is not counted (the builder), and those runs are printed;
//  - one setting, "leave out wording that stands in more than N places of this text": a pair is kept when its rarest
//    repeated run stands in N places or fewer;
//  - a switch that leaves out the pairs inside the chapters that mostly match King James chapters (both passages lie
//    there: Isaiah's own refrains in 2 Nephi 12 to 24, say). The chapters come from the King James table.
//  - where the two places stand: in one chapter, in one book, in different books;
//  - rows (CodAM, 2026-12-31): pairs with a verse in common in their first passages and a verse in common in their
//    second passages are one row, each stretch with its number; the pairs of a row are kept, one by one, on the page
//    and in the download.
// The table: {text,settings,stop,whole:[[book,chapter]],left:[[run,places]],matches:[[first place: first verse, word,
// last verse, word; second place: the same; repeated runs; places of the rarest run]]}; verses are numbered through
// the whole text. The page gives lines(hits,label).
//
// The marks (ClWiki, 2026-12-31): a stretch has a pale ground from its first repeated word to its last, and only the
// words that both passages have carry the strong mark, so that "bread" and "wine" in the two prayers do not look
// repeated. Which words those are is compare.js's pairing of the two stretches (matched below); compare.js must be
// loaded before this file.
const makeRepeats=(()=>{
  const C=typeof makeCompare!=='undefined'?makeCompare:typeof require!=='undefined'?require('./compare.js'):null;
  const PLACES=[2,3,5,0],STEP=20,WHERE=[['','Anywhere'],['chapter','In one chapter'],['book','In one book, different chapters'],['books','In different books']];
  const chapterOf=v=>v.ref.split(':')[0];
  // A short mark of a text, as the builder makes it: a table made for another text is refused.
  const stamps=new WeakMap();
  function stamp(verses){
    if(stamps.has(verses))return stamps.get(verses);
    let h=2166136261;const eat=s=>{for(let i=0;i<s.length;i++){h^=s.charCodeAt(i);h=Math.imul(h,16777619)}};
    for(const v of verses){eat(v.book);eat(' ');eat(v.ref);eat('\n');eat(v.text);eat('\n')}
    const s=verses.length+':'+(h>>>0).toString(16);stamps.set(verses,s);return s;
  }
  // The pairs as objects, once for a table and a text.
  const kept=new WeakMap(),commons=new WeakMap(),NONE=new Set();
  function read(data,all){
    let R=kept.get(data);if(R&&R.all===all)return R;
    const other='The table of repeated wording was made for another text.';
    if(data.text!==stamp(all))throw Error(other);
    const whole=new Set(data.whole.map(c=>c[0]+' '+c[1])),common=new Set(data.stop||[]);
    const mostly=(v0,v1)=>{let n=0;for(let v=v0;v<=v1;v++)if(whole.has(all[v].book+' '+chapterOf(all[v])))n++;return n*2>v1-v0+1};
    const word=(v,k)=>Number.isInteger(k)&&k>=0&&k<all[v].words.length;
    const matches=data.matches.map((m,i)=>{
      const [a0,ak0,a1,ak1,b0,bk0,b1,bk1,runs,rarest]=m;
      if(![a0,a1,b0,b1].every(v=>all[v])||!word(a0,ak0)||!word(a1,ak1)||!word(b0,bk0)||!word(b1,bk1))throw Error(other);
      // a passage is never set beside itself: the first place ends before the second begins
      if(a0>a1||b0>b1||(a0===a1&&ak0>ak1)||(b0===b1&&bk0>bk1)||a1>b0||(a1===b0&&ak1>=bk0))throw Error('The table of repeated wording is out of order.');
      const where=all[a0].book!==all[b0].book?'books':chapterOf(all[a0])===chapterOf(all[b0])?'chapter':'book';
      const o={i,a0,ak0,a1,ak1,b0,bk0,b1,bk1,runs,rarest,where,whole:mostly(a0,a1)&&mostly(b0,b1)};commons.set(o,common);return o;
    });
    kept.set(data,R={all,matches,whole});return R;
  }
  // A reference for verses first to last of one book: "2 Nephi 12:2–4", "2 Nephi 7:1–8:25", "Enos 1:2".
  const span=(book,first,last)=>{
    if(first===last)return book+' '+first;
    const [c1]=first.split(':'),[c2,v2]=last.split(':');
    return book+' '+first+'–'+(c1===c2?v2:last);
  };
  const first=(m,all)=>span(all[m.a0].book,all[m.a0].ref,all[m.a1].ref),second=(m,all)=>span(all[m.b0].book,all[m.b0].ref,all[m.b1].ref);
  const label=(m,all)=>first(m,all)+' and '+second(m,all);
  // The hits of a pair for the page's lines: one for each verse of each place, from its first repeated word to its last.
  function hits(m,all){
    const out=[];
    for(const [v0,k0,v1,k1] of [[m.a0,m.ak0,m.a1,m.ak1],[m.b0,m.bk0,m.b1,m.bk1]])for(let i=v0;i<=v1;i++){
      const v=all[i],from=i===v0?k0:0,to=i===v1?k1:v.words.length-1,t=v.tokens.find(t=>t.w===from)||v.tokens[0];
      out.push({v,t,last:to,display:t,linked:[]});
    }
    return out;
  }
  // For a card of one verse (number i in the whole text): the pairs with a place that holds the verse, the longest
  // first, each with the reference of the other place, a number (its repeated runs), a sentence, and hits and a label
  // for the page's lines, so that the card can take the reader to both passages.
  function about(data,all,i){
    const out=[];
    for(const m of read(data,all).matches){
      const inA=m.a0<=i&&i<=m.a1,inB=m.b0<=i&&i<=m.b1;if(!inA&&!inB)continue;
      // a verse that holds both places (wording said twice in one verse) names the second place
      const other=inA?second(m,all):first(m,all);
      // for a card: a number, a sentence, and where the reader is taken (the two passages in the lines)
      out.push({m,here:inA?'first':'second',other,runs:m.runs,rarest:m.rarest,count:m.runs,label:label(m,all),hits:()=>hits(m,all),
        say:'Repeated wording with '+other+': '+m.runs+' repeated runs; '+(m.rarest===2?'at least one stands in these two passages only':'the rarest stands in '+m.rarest+' places of this text')+'.'});
    }
    return out.sort((x,y)=>y.runs-x.runs||x.m.i-y.m.i);
  }

  // The words of a pair that both passages have: the two stretches are set word beside word (compare.js); a word
  // paired with a word spelled alike is one, and so is a word left unpaired in both passages (the same word at another
  // place: as many of them as both sides have, the first ones). A word in another form is not, and it is not looked
  // for at another place either: it is paired (CodWiki). One of the table's commonest words (data.stop) left unpaired
  // counts only where it stands beside a word paired with a word spelled alike, on each side (ClWiki: "and" or "not"
  // somewhere in both stretches is chance, and a mark on two "not" would say that two denials match).
  // -> {a,b}: for each passage the set of verse*1000+printed word; null when the stretches are too long to be set
  // beside each other.
  const sets=new WeakMap();
  function matched(m,all){
    const had=sets.get(m);if(had&&had.all===all)return had.out;
    const A=C.ours(all,m.a0,m.ak0,m.a1,m.ak1),B=C.ours(all,m.b0,m.bk0,m.b1,m.bk1),ops=C.align(A.items,B.items);let out=null;
    if(ops){
      const key=(P,it)=>P.verses[it.p].n*1000+it.k,a=new Set(),b=new Set(),pa=new Set(),pb=new Set(),ua=[],ub=[],common=commons.get(m)||NONE;
      for(const o of ops){
        if(o.op==='same'){for(const x of o.a){pa.add(x);a.add(key(A,A.items[x]))}for(const x of o.b){pb.add(x);b.add(key(B,B.items[x]))}continue}
        if(o.op==='form')continue;
        ua.push(...o.a);ub.push(...o.b);
      }
      const may=(P,paired,x)=>!common.has(P.items[x].fold)||paired.has(x-1)||paired.has(x+1);
      const la=ua.filter(x=>may(A,pa,x)).map(x=>A.items[x]),lb=ub.filter(x=>may(B,pb,x)).map(x=>B.items[x]);
      const tally=list=>{const n=new Map();for(const it of list)n.set(it.fold,1+(n.get(it.fold)||0));return n},na=tally(la),nb=tally(lb);
      const take=(list,P,set)=>{const left=new Map();for(const it of list){
        const n=left.has(it.fold)?left.get(it.fold):Math.min(na.get(it.fold)||0,nb.get(it.fold)||0);if(n>0)set.add(key(P,it));left.set(it.fold,n-1)}};
      take(la,A,a);take(lb,B,b);out={a,b};
    }
    sets.set(m,{all,out});return out;
  }
  // Rows of the page. Pairs that have a verse in common in their first passages and a verse in common in their second
  // passages are one row, and so on from pair to pair (the two prayers of Moroni 4:3 and 5:2 are four pairs of the
  // table). A row keeps its pairs: nothing of the table is lost.
  //  -> {i,pairs (the longest first),num (a numbered pair -> its number),a0,ak0,a1,ak1,b0,bk0,b1,bk1,runs,rarest}
  // Numbered are the pairs whose stretches lie clear, in both passages, of every numbered pair before them, taken the
  // longest first; the numbers follow the first passage. A pair that overlaps a numbered one has no number.
  const lt=(v,k,w,j)=>v<w||(v===w&&k<j);
  const clear=(m,o)=>(lt(m.a1,m.ak1,o.a0,o.ak0)||lt(o.a1,o.ak1,m.a0,m.ak0))&&(lt(m.b1,m.bk1,o.b0,o.bk0)||lt(o.b1,o.bk1,m.b0,m.bk0));
  function group(pairs){
    const ps=[...pairs].sort((x,y)=>y.runs-x.runs||x.i-y.i),lead=[];
    for(const m of ps)if(lead.every(o=>clear(m,o)))lead.push(m);
    lead.sort((x,y)=>x.a0-y.a0||x.ak0-y.ak0);
    const g={i:ps.reduce((n,m)=>Math.min(n,m.i),Infinity),pairs:ps,num:new Map(lead.map((m,n)=>[m,n+1])),runs:ps[0].runs,rarest:ps.reduce((n,m)=>Math.min(n,m.rarest),Infinity),where:ps[0].where};
    for(const s of ['a','b']){
      const from=ps.reduce((x,m)=>lt(m[s+'0'],m[s+'k0'],x[s+'0'],x[s+'k0'])?m:x),to=ps.reduce((x,m)=>lt(x[s+'1'],x[s+'k1'],m[s+'1'],m[s+'k1'])?m:x);
      g[s+'0']=from[s+'0'];g[s+'k0']=from[s+'k0'];g[s+'1']=to[s+'1'];g[s+'k1']=to[s+'k1'];
    }
    return g;
  }
  // list: pairs (of read). join false: every pair is its own row.
  function groups(list,join=true){
    if(!join)return list.map(m=>group([m]));
    const parent=list.map((_,x)=>x),find=x=>{while(parent[x]!==x)x=parent[x]=parent[parent[x]];return x},at=new Map();
    list.forEach((m,x)=>{for(let v=m.a0;v<=m.a1;v++){let a=at.get(v);if(!a)at.set(v,a=[]);a.push(x)}});
    for(const xs of at.values())for(let p=0;p<xs.length;p++)for(let q=p+1;q<xs.length;q++){
      const m=list[xs[p]],o=list[xs[q]];
      if(m.b0<=o.b1&&o.b0<=m.b1){const r=find(xs[p]),s=find(xs[q]);if(r!==s)parent[Math.max(r,s)]=Math.min(r,s)}
    }
    const by=new Map();list.forEach((m,x)=>{const r=find(x);let g=by.get(r);if(!g)by.set(r,g=[]);g.push(m)});
    return [...by.values()].map(group);
  }
  // One passage of a row (s 'a' the first, 'b' the second), word by word: the number of the pair whose stretch holds
  // the word, -1 for a word that only pairs with no number hold, 0 for a word outside every stretch; and strong: 1
  // for a word that both passages of that pair have (matched), for a word of pairs with no number when one of them has it.
  // -> {v0,v1,off (where each verse's words begin in paint),paint,strong}
  function painted(all,g,s){
    const v0=g[s+'0'],v1=g[s+'1'],off=[0];for(let v=v0;v<=v1;v++)off.push(off[off.length-1]+all[v].words.length);
    const paint=new Int16Array(off[off.length-1]),strong=new Uint8Array(paint.length);
    const put=(m,p)=>{
      const set=(matched(m,all)||{})[s];
      for(let v=m[s+'0'];v<=m[s+'1'];v++){
        const o=off[v-v0],k0=v===m[s+'0']?m[s+'k0']:0,k1=v===m[s+'1']?m[s+'k1']:all[v].words.length-1;
        for(let k=k0;k<=k1;k++){const x=o+k;if(!paint[x])paint[x]=p;if(paint[x]===p&&set&&set.has(v*1000+k))strong[x]=1}
      }
    };
    for(const [m,n] of g.num)put(m,n);
    for(const m of g.pairs)if(!g.num.has(m))put(m,-1);
    return {v0,v1,off,paint,strong};
  }
  // The hits of a row for the page's lines: for a row of one pair those of the pair; otherwise one for each marked
  // stretch of each verse of each passage, so that the words between two stretches are not shown as repeated (CodWiki).
  function rowHits(g,all){
    if(g.pairs.length===1)return hits(g.pairs[0],all);
    const out=[];
    for(const s of ['a','b']){
      const {v0,v1,off,paint}=painted(all,g,s);
      for(let i=v0;i<=v1;i++){
        const v=all[i],o=off[i-v0],len=v.words.length;
        for(let k=0;k<len;){
          const p=paint[o+k];if(!p){k++;continue}
          let e=k;while(e+1<len&&paint[o+e+1]===p)e++;
          const t=v.tokens.find(t=>t.w===k)||v.tokens[0];out.push({v,t,last:e,display:t,linked:[]});k=e+1;
        }
      }
    }
    return out;
  }
  // What a page hands to a screen that sets two passages beside each other (the callback send): the two passages as
  // verses of the whole text and printed words, with their references. x: a pair or a row.
  const handed=(x,all)=>({first:{v0:x.a0,k0:x.ak0,v1:x.a1,k1:x.ak1,ref:first(x,all)},second:{v0:x.b0,k0:x.bk0,v1:x.b1,k1:x.bk1,ref:second(x,all)},label:label(x,all),pairs:x.pairs?x.pairs.length:1});

  // send (optional): a function that takes a row to a screen where the two passages are compared; when it is given
  // each row has a button for it, and the function gets handed(row).
  function make({root,esc,fmt,lines,send}){
    let input=null,state=null,made=null,opens=[];
    const keep=m=>opens.push(m)-1;
    const count=(n,one,many)=>fmt(n)+' '+(n===1?one:many);
    function compute(){
      const {data,all,verses}=input,R=read(data,all),inScope=new Set(verses);
      // a pair belongs to the part chosen when a verse of either place lies there
      const lies=(v0,v1)=>{for(let i=v0;i<=v1;i++)if(inScope.has(all[i]))return true;return false};
      const scope=inScope.size===all.length?R.matches:R.matches.filter(m=>lies(m.a0,m.a1)||lies(m.b0,m.b1));
      const rare=scope.filter(m=>!state.places||m.rarest<=state.places);
      const shown0=rare.filter(m=>!(state.chapters&&m.whole));
      const by=new Map(WHERE.map(w=>[w[0],0]));for(const m of shown0){by.set(m.where,1+by.get(m.where));by.set('',1+by.get(''))}
      const list=shown0.filter(m=>state.where===''||m.where===state.where);
      const rows=groups(list,state.group);
      rows.sort(state.order==='text'?(a,b)=>a.i-b.i:(a,b)=>b.runs-a.runs||a.i-b.i);
      return {R,scope,rare,shown0,by,list,rows};
    }
    // A passage of a row (s 'a' the first, 'b' the second). Each stretch of a numbered pair stands in <span class="rp-in">,
    // the pale ground from its first repeated word to its last, and inside it the words that both passages have are in
    // <mark>, run by run. In a row of more than one pair the span has its number (data-k, where the stretch begins) and
    // span and marks one of four grounds (rp-k1 to rp-k4); of a pair with no number only the words that both passages
    // have are drawn, in <mark class="rp-k0">. At most most verses are printed: the first ones and the last.
    function stretches(g,s,most=g.pairs.length>1?6:3){
      const all=input.all,{v0,v1,off,paint,strong}=painted(all,g,s),n=v1-v0+1,cutAt=n>most?most-1:n,many=g.pairs.length>1;let out='';
      for(let x=0;x<n;x++){
        if(x>=cutAt&&x<n-1)continue;
        if(x===n-1&&n>most)out+='<span class="ec-gap">… '+count(n-most,'verse','verses')+' between …</span> ';
        const v=all[v0+x],W=v.words,text=v.text,o=off[x],len=W.length;let at=0,body='';
        for(let k=0;k<len;){
          const p=paint[o+k];if(!p){k++;continue}
          let e=k;while(e+1<len&&paint[o+e+1]===p)e++;
          // a stretch that comes from the verse before, or goes on into the next, is marked with the verse's stops
          const begins=!(k===0&&o>0&&paint[o-1]===p),ends=!(e===len-1&&o+len<paint.length&&paint[o+len]===p);
          const a=begins?W[k].start:0,b=ends?W[e].end:text.length,hue=many?' rp-k'+(p<0?0:(p-1)%4+1):'';
          let inner='',pos=a;
          for(let j=k;j<=e;){
            if(!strong[o+j]){j++;continue}
            let r=j;while(r<e&&strong[o+r+1])r++;
            inner+=esc(text.slice(pos,W[j].start))+'<mark'+(hue?' class="'+hue.slice(1)+'"':'')+'>'+esc(text.slice(W[j].start,W[r].end))+'</mark>';pos=W[r].end;j=r+1;
          }
          inner+=esc(text.slice(pos,b));
          body+=esc(text.slice(at,a))+(p>0?'<span class="rp-in'+hue+'"'+(many&&begins?' data-k="'+p+'"':'')+'>'+inner+'</span>':inner);
          at=b;k=e+1;
        }
        out+='<span class="ec-v"><sup>'+esc(v.ref)+'</sup> '+body+esc(text.slice(at))+'</span> ';
      }
      return out;
    }
    function draw(){
      opens=[];
      if(!input){root.innerHTML='';made=null;return}
      const {data,all}=input,m=made=compute(),{scope,rare,shown0,by,list,rows}=m,most=data.settings.most;
      const lead='<p class="lead">Wording that stands in two or more places of this text</p><p class="second">Repetition alone does not show why the wording is repeated.</p>';
      if(!scope.length){root.innerHTML=lead+'<p class="note">No repeated wording was found in the part of the text chosen.</p>';return}
      const place=n=>fmt(n||most)+' places';
      const mostly=()=>count(data.whole.length,'chapter that mostly matches a King James chapter','chapters that mostly match King James chapters');
      const tools='<div class="ec-tools"><span class="ec-ask">Leave out wording that stands in more than</span> <span class="tb-show" role="group" aria-label="Places in this text">'+
        PLACES.filter(n=>!n||n<most).map(n=>'<button data-places="'+n+'" aria-pressed="'+(state.places===n)+'">'+place(n)+'</button>').join('')+'</span> <span class="ec-ask">of this text</span></div>'+
        '<div class="ec-tools">'+(data.whole.length?'<label><input type="checkbox" data-set="chapters"'+(state.chapters?' checked':'')+'> Leave out pairs inside the '+mostly()+'</label> ':'')+
        '<label>Order: <select data-set="order"><option value="long"'+(state.order==='long'?' selected':'')+'>Longest first</option><option value="text"'+(state.order==='text'?' selected':'')+'>In the order of this text</option></select></label> '+
        '<label><input type="checkbox" data-set="group"'+(state.group?' checked':'')+'> Show pairs linked by shared verses as one row</label></div>';
      const leftRare=scope.length-rare.length,leftWhole=rare.length-shown0.length;
      const pairs=n=>count(n,'pair','pairs'),whereName=WHERE.find(w=>w[0]===state.where)[1];
      const line='<p class="ec-count"><strong>'+pairs(list.length)+' of passages with repeated wording</strong>'+(state.where?' ('+esc(whereName.toLowerCase())+')':'')+(rows.length<list.length?', in '+count(rows.length,'row','rows'):'')+
        (leftRare||leftWhole?'. Left out: '+[leftRare?pairs(leftRare)+' whose wording stands in more than '+place(state.places)+' of this text':'',leftWhole?pairs(leftWhole)+' inside the '+mostly():''].filter(Boolean).join(', and '):'')+'.</p>';
      const byWhere='<div class="ec-books"><span class="ec-ask">Where the two passages stand:</span> '+
        WHERE.map(([w,name])=>'<button class="ec-book" data-where="'+w+'"'+(state.where===w?' aria-current="true"':'')+'>'+esc(name)+' <span class="n">'+fmt(by.get(w))+'</span></button>').join(' ')+'</div>';
      const shownRows=rows.slice(0,state.shown);
      // in the head of a row of several pairs "one" could be a pair, so the run is named there (ClWiki)
      const size=(x,run='')=>x.rarest===2?'at least one'+run+' stands in these two passages only':'the rarest'+run+' stands in '+fmt(x.rarest)+' places of this text';
      const both=g=>'<div class="ec-pair"><p class="ec-ours"><span class="ec-name">First passage</span> '+stretches(g,'a')+'</p>'+
          '<p class="ec-theirs"><span class="ec-name">Second passage</span> '+stretches(g,'b')+'</p></div>';
      const act=n=>send?'<p class="rp-acts"><button class="ec-more" data-send="'+n+'">Compare the two passages</button></p>':'';
      const row=g=>{
        const n=keep(g),head='<div class="ec-head"><button class="ec-ref" data-n="'+n+'">'+esc(first(g,all))+' <span class="ec-and">and</span> '+esc(second(g,all))+'</button>';
        if(g.pairs.length===1){const x=g.pairs[0];return '<li class="ec-row">'+head+'<span class="ec-size">'+count(x.runs,'repeated run','repeated runs')+' · '+size(x)+'</span></div>'+both(g)+act(n)+'</li>'}
        // the pairs of the row one by one: the numbered ones by their numbers, then the others, the longest first
        const no=x=>g.num.get(x)||Infinity,each=[...g.pairs].sort((x,y)=>(no(x)===no(y)?0:no(x)<no(y)?-1:1)||y.runs-x.runs||x.i-y.i);
        return '<li class="ec-row rp-group">'+head+'<span class="ec-size">'+count(g.pairs.length,'pair','pairs')+' in these verses · the longest has '+count(g.runs,'repeated run','repeated runs')+' · '+size(g,' run')+'</span></div>'+both(g)+
          '<details class="rp-each"><summary>The '+fmt(g.pairs.length)+' pairs one by one</summary>'+each.map(x=>'<div class="rp-one"><p class="rp-of">'+
            (g.num.has(x)?'<span class="rp-tag rp-k'+((g.num.get(x)-1)%4+1)+'">'+g.num.get(x)+'</span> ':'')+esc(first(x,all))+' <span class="ec-and">and</span> '+esc(second(x,all))+
            ' <span class="rp-size">'+count(x.runs,'repeated run','repeated runs')+' · '+size(x)+(g.num.has(x)?'':' · no number: it overlaps a longer pair')+'</span></p>'+both(group([x]))+'</div>').join('')+'</details>'+act(n)+'</li>';
      };
      const leftAll=data.left||[],theRuns=leftAll.length===1?'the run':'the '+fmt(leftAll.length)+' runs';
      root.innerHTML=lead+tools+line+byWhere+
        (list.length?'<ol class="ec-list">'+shownRows.map(row).join('')+'</ol>':'<p class="note">Nothing is left with these settings.</p>')+
        (rows.length>shownRows.length?'<p><button class="ec-more" data-set="more">Show '+fmt(Math.min(STEP,rows.length-shownRows.length))+' more of '+fmt(rows.length)+'</button></p>':'')+
        '<p class="note foot">The pale ground runs from the first repeated word to the last. The strong mark is on the words that both passages have in that stretch. A word on the pale ground alone is not matched there, or stands in another form'+
          (data.stop.includes('not')?'; it can even be a “not”':'')+
          '. Read both passages before you draw a conclusion. “First” and “second” are the order of the two passages in this text. '+
          'A “repeated run” is '+fmt(data.settings.n)+' words in a row that stand in both passages, after the commonest words are taken out. Click a pair to read both passages in this text.'+
          (rows.length<list.length?' Pairs linked by shared verses in both passages are one row. The same number in both passages marks one pair. A line under the words, without a number, marks a pair that overlaps a longer one.':'')+'</p>'+
        (data.whole.length?'<details class="pt-how"><summary>The chapters that mostly match King James chapters</summary>'+
          '<p class="note">'+data.whole.map(c=>esc(c[0]+' '+c[1])).join('; ')+'.</p>'+
          '<p class="note">A pair is inside these chapters when both of its passages lie there, each with more than half of its verses. A pair with one passage there and one elsewhere is not left out. '+
          'The list is the one of the page “Wording that this text shares with the King James Bible”, where the rule that makes it is given.</p></details>':'')+
        '<details class="pt-how"><summary>How this is made</summary>'+
        '<p class="note">The text is compared with itself, as printed, in small letters; another spelling breaks a repeated run.</p>'+
        '<p class="note">The rule is from Olsen, Horton and Roe (2011), “Something Borrowed: Sequence Alignment and the Identification of Similar Passages in Large Text Collections”, Digital Studies / Le champ numérique 2(1). '+
          'The authors compare texts with each other. Using their rule on one text against itself is our step, and so is all that keeps a passage from matching itself: '+
          'the second place of a run begins after the first has ended, the first passage of a pair ends before the second begins, and each pair is listed once. Passages next to each other can match.</p>'+
        '<p class="note">The '+fmt(data.settings.stop)+' commonest words of this text are taken out ('+data.stop.map(esc).join(', ')+'). '+
          'Every '+fmt(data.settings.n)+' words in a row of what is left are a run. '+
          'Two passages match when at least '+fmt(data.settings.span)+' runs stand in both, with no more than '+fmt(data.settings.gap)+' other runs in a row between them on either side. '+
          'These numbers are the ones the authors used in one of their tests; they say that setting them is, “to a certain degree, a matter of trial and error”. '+
          'Their method can also take out short words and even out spellings; ours does neither.</p>'+
        '<p class="note">A run that stands in more than '+fmt(most)+' places of this text is not counted: it neither begins a pair nor lengthens one. That step is ours. Because such a run cannot lengthen a pair, a long repetition can be listed as two shorter pairs. '+
          (leftAll.length?count(leftAll.length,'run is','runs are')+' left out in this way. <button class="ec-more" data-set="allLeft">'+(state.allLeft?'Hide ':'Show ')+theRuns+'</button>'+
            (state.allLeft?' The commonest first, each with the number of its places: '+leftAll.map(x=>esc(x[0])+' '+fmt(x[1])).join('; ')+'.':''):'No run stands in so many places.')+'</p>'+
        '<p class="note">Which words both passages have: the two stretches are set word beside word, as on the page “Repeated wording that differs in a few places”. A word paired with a word spelled alike has the strong mark, '+
          'and so has a word left unpaired in both passages of the stretch, which is the same word at another place. One of the '+fmt(data.settings.stop)+' commonest words has it in that way only when it stands beside a matched word in both passages; that limit is ours. Where two pairings are as good, the one with the fewest breaks between paired words is taken, and after that the one with the earlier words. A word in another form has not. In a row of several pairs, two pairs can be linked through a third without sharing a verse themselves.</p>'+
        '<p class="note">A short repeated wording can be ordinary English of the time, or a set phrase of this text. '+
          'The setting “leave out wording that stands in more than … places” is ours: it looks at the rarest repeated run of a pair and counts its places in this text.</p></details>';
    }
    root.addEventListener('click',e=>{
      const at=s=>e.target.closest?.(s);let b;
      if((b=at('[data-places]'))){state.places=+b.dataset.places;state.shown=STEP;draw();root.querySelector?.('[data-places="'+state.places+'"]')?.focus();return}
      if((b=at('[data-where]'))){state.where=b.dataset.where;state.shown=STEP;draw();root.querySelector?.('[data-where="'+state.where+'"]')?.focus();return}
      if((b=at('[data-set="more"]'))){state.shown+=STEP;draw();return}
      if((b=at('[data-set="allLeft"]'))){state.allLeft=!state.allLeft;draw();root.querySelector?.('[data-set="allLeft"]')?.focus();return}
      if((b=at('[data-send]'))){const g=opens[+b.dataset.send];if(g&&send)send(handed(g,input.all));return}
      if((b=at('[data-n]'))){const g=opens[+b.dataset.n];if(g)lines(rowHits(g,input.all),label(g,input.all))}
    });
    root.addEventListener('change',e=>{
      const at=s=>e.target.closest?.(s);let b;
      if((b=at('[data-set="chapters"]'))){state.chapters=!!b.checked;state.shown=STEP;draw();root.querySelector?.('[data-set="chapters"]')?.focus();return}
      if((b=at('[data-set="group"]'))){state.group=!!b.checked;state.shown=STEP;draw();root.querySelector?.('[data-set="group"]')?.focus();return}
      if((b=at('[data-set="order"]'))){state.order=b.value==='text'?'text':'long';state.shown=STEP;draw();root.querySelector?.('[data-set="order"]')?.focus()}
    });
    return {
      // show({data,verses,all,places,chapters,where,order,group}): data the table, verses the part of the text chosen, all the
      // whole text (verses when left out); places 2, 3, 5 or 0 for all; chapters true to leave out the pairs inside
      // the chapters that mostly match King James chapters; where '', 'chapter', 'book' or 'books'; group false for
      // one row for each pair (at the start pairs that share verses in both passages are one row).
      show(next){
        if(!next.data||!Array.isArray(next.data.matches)||!next.data.settings)throw Error('The table of repeated wording is missing.');
        // a call that is refused leaves the page as it was
        const s={places:next.places??3,chapters:next.chapters??true,where:next.where||'',order:next.order||'long',group:next.group??true,shown:STEP,allLeft:false};
        if(!PLACES.includes(s.places)||(s.places&&s.places>=next.data.settings.most))throw Error('The places are 2, 3, 5 or 0 for all.');
        if(s.order!=='long'&&s.order!=='text')throw Error('The order is long or text.');
        if(!WHERE.some(w=>w[0]===s.where))throw Error('Where is chapter, book, books or nothing.');
        const was=[state,input];state=s;input={data:next.data,verses:next.verses,all:next.all||next.verses};
        try{draw()}catch(e){[state,input]=was;draw();throw e}
      },
      reset(){input=null;state=null;made=null;opens=[];root.innerHTML=''},
      figures:()=>input&&made&&{places:state.places,chapters:state.chapters,where:state.where,order:state.order,found:made.scope.length,rare:made.rare.length,
        kept:made.shown0.length,listed:made.list.length,group:state.group,rows:made.rows.length,shown:Math.min(state.shown,made.rows.length),where4:WHERE.map(w=>[w[0],made.by.get(w[0])])},
      // For a download: one row for each pair listed, in the order of the page, the last column the number of its row there.
      table:()=>input&&made?[['First passage','Second passage','Repeated runs','Places of the rarest run','Where','Row on the page'],
        ...made.rows.flatMap((g,r)=>g.pairs.map(m=>[first(m,input.all),second(m,input.all),m.runs,m.rarest,WHERE.find(w=>w[0]===m.where)[1],r+1]))]:[],
      // For a download: the runs that are not counted.
      left:()=>input?[['Run','Places in this text'],...(input.data.left||[])]:[]
    };
  }
  return Object.assign(make,{read,span,first,second,label,hits,about,stamp,matched,group,groups,painted,rowHits,handed,PLACES,STEP,WHERE});
})();
if(typeof module!=='undefined')module.exports=makeRepeats;
