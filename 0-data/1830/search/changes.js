'use strict';
// Repeated wording that differs in a few places (F210; CodWiki's proposal "the same sentence, with one thing changed").
// ClAM, 2026-12-31.
// The pairs are those of repeats.js (the table of repeats-build.cjs). Each pair is set word beside word by compare.js,
// from its first repeated word to its last, and the page lists the pairs by what differs between the two places:
// nothing, one place, a name, a pronoun, a verb, another form of a word, a word such as "not", the order, or the
// subject or object of a verb. A row prints the differences alone, side by side; the two passages whole are one
// click away, with the differing words marked.
//
// Nothing here says that a place was changed, or which: "first" and "second" are the order in the text. Lemma, class
// and the relations subject and object are the public parse's, and the page says that they can be wrong.
//
// Our own steps, said on the page: the pairing of words (compare.js); the kinds of difference; the limit of MOST
// differences for the buttons that name a kind.
//
// Each button's hover text gives an example (ClWiki and CodAM, 2026-12-31): the first pair of the button's list at
// "Most words alike first", with its first difference of the kind named. It is taken from the table, never written by hand.
const makeChanges=(()=>{
  const STEP=20,MOST=3;
  // what a button lists: the name on the page, and the test on a pair's differences
  const WHAT=[
    ['one','One place',d=>d.sum.places===1],
    ['name','A name',d=>few(d)&&d.sum.kinds.includes('name')],
    ['pronoun','A pronoun',d=>few(d)&&d.sum.kinds.includes('pronoun')],
    ['verb','A verb',d=>few(d)&&d.sum.kinds.includes('verb')],
    ['form','Another form of a word',d=>few(d)&&d.sum.kinds.includes('form')],
    ['negative','A word such as “not”',d=>few(d)&&d.sum.kinds.includes('negative')],
    ['order','The order of the words',d=>few(d)&&d.sum.kinds.includes('order')],
    ['role','The subject or object of a verb',d=>few(d)&&d.roles.length>0],
    ['none','Nothing: word for word alike',d=>d.sum.places===0]
  ];
  function few(d){return d.sum.places>=1&&d.sum.places<=MOST}
  // ClWiki, from CodWiki's samples: the stretch can leave out a "not" that stands right beside it
  const NEGSAY='A word such as “not” stands in one marked stretch and not in the other. It can stand just outside the stretch: read the whole verse.',AROUND=3;
  // the plain word before a relation's label (ClWiki: a lay reader needs no table, a linguist has the label)
  const PLAIN={nsubj:'subject','nsubj:pass':'subject of a passive verb',obj:'object'};
  const OPS={other:'in place of each other',form:'another form of the same word',first:'in the first passage only',second:'in the second passage only'};

  // send (optional): a function that takes a pair to a screen where the two passages are compared; when it is given
  // each row has a button for it, and the function gets repeats.handed(pair).
  // Kept for the page and not for one opening: the page makes the view anew each time it is opened, and setting the
  // pairs word beside word is the long step. A pair is the object repeats.read() keeps for the table, so it is found again.
  const diffs=new WeakMap();
  function make({root,esc,fmt,lines,compare,repeats,send}){
    const C=compare,R=repeats;
    let input=null,state=null,made=null,opens=[];
    const keep=m=>opens.push(m)-1,count=(n,one,many)=>fmt(n)+' '+(n===1?one:many);
    // a pair set word beside word, once (see diffs above): the two passages, the differences, their kinds, the verbs with another subject or object
    function diff(m,all){
      let d=diffs.get(m);if(d&&d.all===all)return d;
      const A=C.ours(all,m.a0,m.ak0,m.a1,m.ak1),B=C.ours(all,m.b0,m.bk0,m.b1,m.bk1),ops=C.align(A.items,B.items);
      d=ops?{all,A,B,ops,sum:C.sum(A.items,B.items,ops),roles:C.roles(A.items,B.items)}:{all,A,B,ops:null};
      diffs.set(m,d);return d;
    }
    function compute(){
      const {data,all,verses}=input,read=R.read(data,all),inScope=new Set(verses);
      const lies=(v0,v1)=>{for(let i=v0;i<=v1;i++)if(inScope.has(all[i]))return true;return false};
      const scope=inScope.size===all.length?read.matches:read.matches.filter(m=>lies(m.a0,m.a1)||lies(m.b0,m.b1));
      const shown0=scope.filter(m=>!(state.chapters&&m.whole)),set=[];let long=0;
      for(const m of shown0){const d=diff(m,all);if(d.ops)set.push([m,d]);else long++}
      const by=new Map(WHAT.map(w=>[w[0],set.filter(x=>w[2](x[1])).length]));
      // the pairs with most words alike first; among equals the order of the text
      const sorted=[...set].sort((x,y)=>y[1].sum.same-x[1].sum.same||x[0].i-y[0].i);
      const test=WHAT.find(w=>w[0]===state.what)[2],list=(state.order==='text'?[...set].sort((x,y)=>x[0].i-y[0].i):sorted).filter(x=>test(x[1]));
      // an example for each button: the first pair of its list at "Most words alike first"
      const eg=new Map();for(const x of sorted){for(const w of WHAT)if(!eg.has(w[0])&&w[2](x[1]))eg.set(w[0],x);if(eg.size===WHAT.length)break}
      // the pair a link names: the eight numbers of its two passages (first verse, word, last verse, word, twice)
      const p=state.pair,at=p?list.findIndex(([m])=>m.a0===p[0]&&m.ak0===p[1]&&m.a1===p[2]&&m.ak1===p[3]&&m.b0===p[4]&&m.bk0===p[5]&&m.b1===p[6]&&m.bk1===p[7]):-1;
      if(at>=state.shown)state.shown=STEP*Math.ceil((at+1)/STEP);
      return {scope,shown0,set,long,by,list,eg,at};
    }
    // The example of a button, in words: the pair, and its first difference of the kind the button names.
    function example(w,[m,d]){
      const all=input.all,where=R.first(m,all)+' and '+R.second(m,all),A=d.A.items,B=d.B.items;
      if(w==='none')return where+': '+count(d.sum.same,'word','words')+', word for word alike.';
      if(w==='role'){const r=d.roles[0];return where+': '+(r.kind==='exchanged'?'the verb “'+A[r.verb[0]].text+'” has subject and object exchanged':'the '+r.kind+' of “'+A[r.verb[0]].text+'” is another word: “'+r.a[0].form+'” in the first passage'+pass(r.a[0])+', “'+r.b[0].form+'” in the second'+pass(r.b[0]))+'.'}
      const ops=d.ops.filter(o=>o.op!=='same'),rows=C.rows(A,B,d.ops);
      const say=q=>q.first&&q.second?'“'+q.first+'” in the first passage, “'+q.second+'” in the second':q.first?'“'+q.first+'” in the first passage only':'“'+q.second+'” in the second passage only';
      // the order of the words: every difference that is not another form of a word, since only together do they show it
      if(w==='order')return where+': '+rows.filter((q,x)=>ops[x].op!=='form').map(say).join('; ')+'.';
      let x=w==='one'?0:w==='negative'?rows.findIndex(q=>q.neg):ops.findIndex(o=>C.kind(A,B,o)===w);if(x<0)x=0;
      return where+': '+say(rows[x])+'.'+(w==='negative'?' '+NEGSAY:'');
    }
    // one side of a tree can have the word as the subject of a passive verb: said, since it is not the doer there
    const pass=t=>t.rel==='nsubj:pass'?' (subject of a passive verb)':'';
    // the three words on each side of a stretch, in its own verses; a word that says no in bold
    function edge(all,v0,k0,v1,k1){
      const put=(v,from,to,none)=>from>to?none:'“'+C.ours(all,v,from,v,to).items.map(it=>it.neg?'<b>'+esc(it.text)+'</b>':esc(it.text)).join(' ')+'”';
      return 'before it '+put(v0,Math.max(0,k0-AROUND),k0-1,'the verse begins')+', after it '+put(v1,k1+1,Math.min(all[v1].words.length-1,k1+AROUND),'the verse ends');
    }
    const words=(S,its)=>its.map(it=>'<mark class="df-word'+(it.neg?' df-neg':'')+'">'+esc(it.text)+'</mark>').join(' ');
    function row([m,d],q){
      const all=input.all,A=d.A,B=d.B,s=d.sum,n=keep(m);
      const table=s.places?'<table class="df-table"><thead><tr><th scope="col">Before</th><th scope="col">First passage</th><th scope="col">Second passage</th><th scope="col">After</th><th scope="col">What differs</th></tr></thead><tbody>'+
        C.rows(A.items,B.items,d.ops).map(q=>'<tr><td class="df-ctx">'+(q.before?'… '+esc(q.before):'')+'</td><td>'+(q.a.length?words(A,q.a):'<span class="df-none">— nothing</span>')+'</td><td>'+(q.b.length?words(B,q.b):'<span class="df-none">— nothing</span>')+
          '</td><td class="df-ctx">'+(q.after?esc(q.after)+' …':'')+'</td><td class="df-what">'+OPS[q.op]+'</td></tr>').join('')+'</tbody></table>':'';
      const role=d.roles.map(r=>{
        // ClWiki: no relation code in the sentence; it is the hover text of the word
        const verb=esc(A.items[r.verb[0]].text),t=x=>'<span class="df-rel" title="'+esc(x.rel)+'">'+esc(x.form)+'</span>';
        return '<p class="df-role">'+(r.kind==='exchanged'?'The verb “'+verb+'” has subject and object exchanged. First passage: subject '+t(r.a[0])+', object '+t(r.a[1])+'. Second passage: subject '+t(r.b[0])+', object '+t(r.b[1])+'.':
          'The '+r.kind+' of “'+verb+'” is another word: “'+t(r.a[0])+'” in the first passage'+pass(r.a[0])+', “'+t(r.b[0])+'” in the second'+pass(r.b[0])+'.')+'</p>'}).join('');
      // ClWiki: a phone has no hover, so the relations are printed too, where the row is opened
      const rels=d.roles.map(r=>{const list=a=>a.map(x=>esc(x.form)+' ('+(PLAIN[x.rel]||'relation')+', '+esc(x.rel)+')').join(', ');
        return '<p class="note df-note">The relations in the parse, for “'+esc(A.items[r.verb[0]].text)+'”. First passage: '+list(r.a)+'. Second passage: '+list(r.b)+'.</p>'}).join('');
      const out=s.kinds.includes('negative')?'<p class="note df-edge">Just outside the marked stretch. First passage: '+edge(all,m.a0,m.ak0,m.a1,m.ak1)+'. Second passage: '+edge(all,m.b0,m.bk0,m.b1,m.bk1)+'.</p>':'';
      return '<li class="ec-row'+(q===made.at?' at-row" data-at="1" tabindex="-1':'')+'"><div class="ec-head"><button class="ec-ref" data-n="'+n+'">'+esc(R.first(m,all))+' <span class="ec-and">and</span> '+esc(R.second(m,all))+'</button>'+
        '<span class="ec-size">'+count(s.same,'word alike','words alike')+' · '+(s.places?count(s.places,'place differs','places differ'):'word for word alike')+' in the marked stretch</span></div>'+
        table+role+out+
        '<details class="df-whole"><summary>Both passages</summary><div class="ec-pair"><p class="ec-ours"><span class="ec-name">First passage</span> '+C.marked(A,d.ops,'a',esc)+'</p>'+
        '<p class="ec-theirs"><span class="ec-name">Second passage</span> '+C.marked(B,d.ops,'b',esc)+'</p></div>'+
        '<p class="note df-note">Compared: the marked stretch. The words outside it are not compared and may differ too.</p>'+rels+'</details>'+
        (send?'<p class="rp-acts"><button class="ec-more" data-send="'+n+'">Compare the two passages</button></p>':'')+'</li>';
    }
    function draw(){
      opens=[];
      if(!input){root.innerHTML='';made=null;return}
      const {data}=input,m=made=compute(),{scope,shown0,by,list,long,eg}=m;
      const lead='<p class="lead">Repeated wording that differs in a few places</p><p class="second">A difference does not show that either passage was changed.</p>';
      if(!scope.length){root.innerHTML=lead+'<p class="note">No repeated wording was found in the part of the text chosen.</p>';return}
      const mostly=()=>count(data.whole.length,'chapter that mostly matches a King James chapter','chapters that mostly match King James chapters');
      const name=WHAT.find(w=>w[0]===state.what)[1];
      const tools='<div class="ec-books"><span class="ec-ask">What differs between the two passages:</span> '+
        WHAT.map(([w,label])=>'<button class="ec-book" data-what="'+w+'"'+(state.what===w?' aria-current="true"':'')+(eg.has(w)?' title="'+esc('For example, '+example(w,eg.get(w)))+'"':'')+'>'+esc(label)+' <span class="n">'+fmt(by.get(w))+'</span></button>').join(' ')+'</div>'+
        '<p class="note">A pair can be counted under more than one button.</p>'+
        // the example of the button chosen is printed, since a phone has no hover (ClWiki)
        (eg.has(state.what)?'<p class="note df-eg">'+esc('For example, '+example(state.what,eg.get(state.what)))+'</p>':'')+
        '<div class="ec-tools">'+(data.whole.length?'<label><input type="checkbox" data-set="chapters"'+(state.chapters?' checked':'')+'> Leave out pairs inside the '+mostly()+'</label> ':'')+
        '<label>Order: <select data-set="order"><option value="long"'+(state.order==='long'?' selected':'')+'>Most words alike first</option><option value="text"'+(state.order==='text'?' selected':'')+'>In the order of this text</option></select></label></div>';
      const leftWhole=scope.length-shown0.length;
      const line='<p class="ec-count"><strong>'+count(list.length,'pair','pairs')+' of passages</strong> (what differs: '+esc(name.toLowerCase())+') of '+count(shown0.length,'pair','pairs')+' with repeated wording'+
        (leftWhole?'. Left out: '+count(leftWhole,'pair','pairs')+' inside the '+mostly():'')+'.</p>';
      const first=list.slice(0,state.shown);
      root.innerHTML=lead+tools+line+
        (state.pair&&m.at<0?'<p class="note rv-lost">The pair that the link names is not in this list with these settings.</p>':'')+
        (list.length?'<ol class="ec-list">'+first.map(row).join('')+'</ol>':'<p class="note">Nothing is left with these settings.</p>')+
        (list.length>first.length?'<p><button class="ec-more" data-set="more">Show '+fmt(Math.min(STEP,list.length-first.length))+' more of '+fmt(list.length)+'</button></p>':'')+
        '<p class="note foot">Each pair is compared from its first repeated word to its last. A “place” is one stretch of words that differ, with words alike on both sides of it. '+
          'Dictionary form, class, subject and object are the parser’s and can be wrong: read both passages before you draw a conclusion. “First” and “second” are the order of the two passages in this text. Click a pair to read both passages in this text.</p>'+
        '<details class="pt-how"><summary>How this is made</summary>'+
        '<p class="note">The pairs are those of the page “Wording that stands in two or more places of this text”, where the rule that finds them is given.</p>'+
        '<p class="note">Two words are set beside each other when they are spelled alike, or when the parse gives both the same dictionary form and class (“another form of a word”). '+
          'Setting the words beside each other in this way is a standard method, the minimum edit distance without substitutions (Jurafsky and Martin, Speech and Language Processing, section 2.9). '+
          'Ours are: whole words instead of letters; pairing two forms of one dictionary word; three points for a pair spelled alike and two for a pair of forms, the pairing with the most points being taken; '+
          'where two pairings have as many points, the one with the fewest breaks between paired words; and after that the choice of the earlier words. '+
          'Whatever lies between paired words is one place that differs: words in place of each other, or words in one passage only.</p>'+
        '<p class="note">The buttons: “One place” lists pairs with exactly one place that differs, “Nothing” the pairs that are alike word for word from the first repeated word to the last. '+
          'The others list pairs with '+fmt(MOST)+' places or fewer, one of which is of the kind named; that limit is ours. A name, a pronoun and a verb are one word in place of one word, both of that class in the parse. '+
          'A word such as “not” is one of these: '+C.NEG.map(esc).join(', ')+'; the pair is listed when the two passages differ in how many of them they have among the words not spelled alike. '+
          'The order of the words: the words left unpaired are the same in both passages, so they stand in another order; such a pair can also have a word in another form. '+
          'The subject or object of a verb: for a verb whose dictionary form stands once in each passage, the two parses give another word as its subject or as its object, and both words lie inside the passages compared. The two words can still name the same person or thing. Hover over a word to see its relation; it is also printed where “Both passages” is opened.</p>'+
        '<p class="note">The example shown for a button is the first pair of its list under “Most words alike first”, with its first difference of that kind.</p>'+
        (long?'<p class="note">'+count(long,'pair is','pairs are')+' too long to be compared here and '+(long===1?'is':'are')+' not listed.</p>':'')+'</details>';
    }
    root.addEventListener('click',e=>{
      const at=s=>e.target.closest?.(s);let b;
      if((b=at('[data-what]'))){state.pair=null;state.what=b.dataset.what;state.shown=STEP;draw();root.querySelector?.('[data-what="'+state.what+'"]')?.focus();return}
      if((b=at('[data-set="more"]'))){state.shown+=STEP;draw();return}
      if((b=at('[data-send]'))){const m=opens[+b.dataset.send];if(m&&send)send(R.handed(m,input.all));return}
      if((b=at('[data-n]'))){const m=opens[+b.dataset.n];if(m)lines(R.hits(m,input.all),R.label(m,input.all))}
    });
    root.addEventListener('change',e=>{
      const at=s=>e.target.closest?.(s);let b;
      if((b=at('[data-set="chapters"]'))){state.pair=null;state.chapters=!!b.checked;state.shown=STEP;draw();root.querySelector?.('[data-set="chapters"]')?.focus();return}
      if((b=at('[data-set="order"]'))){state.pair=null;state.order=b.value==='text'?'text':'long';state.shown=STEP;draw();root.querySelector?.('[data-set="order"]')?.focus()}
    });
    // The row that a link names is brought into sight and given the keyboard; the page calls this again when it has
    // shown the view after show(). Motion is left out for a reader who asked for less of it.
    function land(){
      const el=root.querySelector?.('[data-at]');if(!el)return false;
      const calm=typeof matchMedia==='function'&&matchMedia('(prefers-reduced-motion: reduce)').matches;
      el.scrollIntoView?.({block:'center',behavior:calm?'auto':'smooth'});el.focus?.({preventScroll:true});return true;
    }

    return {
      // show({data,verses,all,what,chapters,order}): data the table of repeated wording, verses the part of the text
      // chosen, all the whole text; what one of WHAT's names ('one' at the start). pair names a row by the eight
      // numbers of its two passages (first verse, word, last verse, word, for the first passage and for the second;
      // verses numbered through the whole text): the row is shown, marked and given the keyboard.
      show(next){
        if(!next.data||!Array.isArray(next.data.matches)||!next.data.settings)throw Error('The table of repeated wording is missing.');
        const s={what:next.what||'one',chapters:next.chapters??true,order:next.order||'long',shown:STEP,pair:null};
        if(next.pair!==undefined&&next.pair!==null){const p=next.pair;if(!Array.isArray(p)||p.length!==8||!p.every(n=>Number.isInteger(n)&&n>=0))throw Error('A pair is named by eight numbers.');s.pair=[...p]}
        if(!WHAT.some(w=>w[0]===s.what))throw Error('What differs is one of: '+WHAT.map(w=>w[0]).join(', ')+'.');
        if(s.order!=='long'&&s.order!=='text')throw Error('The order is long or text.');
        const was=[state,input];state=s;input={data:next.data,verses:next.verses,all:next.all||next.verses};
        try{draw()}catch(e){[state,input]=was;draw();throw e}
        land();
      },
      land,
      reset(){input=null;state=null;made=null;opens=[];root.innerHTML=''},
      figures:()=>input&&made&&{pair:state.pair,at:made.at,what:state.what,chapters:state.chapters,order:state.order,found:made.scope.length,kept:made.shown0.length,compared:made.set.length,long:made.long,
        listed:made.list.length,shown:Math.min(state.shown,made.list.length),by:WHAT.map(w=>[w[0],made.by.get(w[0])]),
        examples:WHAT.filter(w=>made.eg.has(w[0])).map(w=>[w[0],'For example, '+example(w[0],made.eg.get(w[0]))])},
      // For a download: one row for each pair listed, with its differences written out.
      table:()=>input&&made?[['First passage','Second passage','Words alike','Places that differ','Kinds','The differences'],...made.list.map(([m,d])=>[R.first(m,input.all),R.second(m,input.all),d.sum.same,d.sum.places,
        [...d.sum.kinds,...new Set(d.roles.map(r=>r.kind))].join(', '),C.rows(d.A.items,d.B.items,d.ops).map(q=>(q.first||'(nothing)')+' | '+(q.second||'(nothing)')).join('; ')])]:[]
    };
  }
  return Object.assign(make,{STEP,MOST,WHAT:WHAT.map(w=>[w[0],w[1]]),OPS});
})();
if(typeof module!=='undefined')module.exports=makeChanges;
