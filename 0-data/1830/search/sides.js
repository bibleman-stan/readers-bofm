'use strict';
// "On either side": the words that stand before and after the found words, place by place (F210). ClAM, 2026-12-31.
// For every place a search found, the view looks at the printed words of the same verse one, two, three ... words
// before the found wording and after it, and counts for each of these places which words stand there. A reader
// sees the usual wording around a word at a glance: one column for each place, the commonest word on top.
//
// Three things go beyond a plain table of counts, and each is said on the page:
//  - A column can count the printed words, their dictionary forms, or the kind of word (noun, verb ...). The last two
//    are read from the parse, and the page says that the parse's accuracy on this text has not been measured.
//  - A column can be put in another order: by how much more often a word stands at this place than its share of the
//    whole text would give. That is the share of the words standing at the place divided by the share of all printed
//    words: observed over expected, a known measure (Brezina 2018, section 3.2, Table 3.3). A word needs LEAST places
//    in the column to be ranked so. The floor and the base (the words that stand at the place) are ours. The opening
//    sentence gives plain counts, never the multiple, and a column the reader has fixed gets no multiple.
//  - "only these" beside a word keeps the places that have this word at this place, and every column is counted again
//    for those places alone. The columns of the full table are counted each by itself: the top words of two columns
//    need not stand together anywhere. With "only these" the reader sees what does stand together.
//  - A condition travels in an address as "place:word", for example -2:faith (pinText, readPins).
// Every word and every number opens exactly its lines. A place beyond the first or last word of the verse is
// counted as "the verse begins" or "the verse ends"; with the box ticked, a place beyond one of the marks . ? ! : ;
// is counted as "beyond a mark" and its word is not counted.
// A place is a printed place. A search by tags can find one printed word twice (the parse reads "cannot" as two
// words): the found wording is then counted once, and so is each printed word beside it, so that a word's number
// in a column is never more than the times the word stands in the text.
// A table of the commonest words at each place beside a search word is an old view of concordance programs; no
// program's help file or wording is used here, and the steps are ours.
// The page gives lines(hits,label). makeSides.build() counts without drawing; figures() is what the address keeps.
const makeSides=(()=>{
  const B=typeof makeBlank!=='undefined'?makeBlank:require('./blank.js');
  const SPANS=[1,2,3,4,5],ROWS=8,STEP=8,LEAST=5,MARKS=B.MARKS;
  const BY=[['form','Words as printed'],['lemma','Dictionary forms'],['class','Kinds of word']];
  const ORDERS=[['count','Commonest first'],['lift','More often here than in the whole text']];
  const KIND={NOUN:'noun',PROPN:'name',PRON:'pronoun',VERB:'verb',AUX:'helping verb',ADJ:'adjective',ADV:'adverb',ADP:'preposition',
    CCONJ:'joining word',SCONJ:'clause opener',DET:'determiner (the, a, this)',NUM:'number',PART:'particle',INTJ:'exclamation',X:'other',SYM:'symbol'};
  const fold=s=>String(s).toLowerCase().replace(/[‘’]/g,"'");
  const where=new WeakMap(),totals=new WeakMap();
  const whereOf=verses=>{let m=where.get(verses);if(!m)where.set(verses,m=new Map(verses.map((v,i)=>[v,i])));return m};
  // what a place is counted as: the printed word, its dictionary form, or its class
  const keyAt=(w,i,by)=>by==='form'?w.f[i]:by==='lemma'?B.lemmaOf(w,i):(w.first[i]&&w.first[i].pos)||'X';
  // how often each key stands anywhere in the text, and how many printed words the text has
  function totalOf(verses,by){
    let t=totals.get(verses);if(!t)totals.set(verses,t={});
    if(!t[by]){const m=new Map();let n=0;for(const w of B.index(verses).V)for(let i=0;i<w.f.length;i++){const k=keyAt(w,i,by);m.set(k,(m.get(k)||0)+1);n++}t[by]={m,n}}
    return t[by];
  }
  const offsets=span=>{const o=[];for(let k=span;k>=1;k--)o.push(-k);for(let k=1;k<=span;k++)o.push(k);return o};
  // The place `off` words before (below 0) or after the found wording of one hit:
  // {type:'word',key,p} | {type:'edge'} beyond the verse | {type:'stop'} beyond a mark, when stops is asked
  function look(ix,at,h,off,by,stops){
    const i=at.get(h.v);if(i==null)return {type:'none'};
    const w=ix.V[i],a=h.t.w,b=h.last,p=off<0?a+off:b+off;
    if(p<0||p>=w.f.length)return {type:'edge'};
    if(stops){if(off<0){for(let j=p;j<a;j++)if(w.gap[j])return {type:'stop'}}else for(let j=b;j<p;j++)if(w.gap[j])return {type:'stop'}}
    return {type:'word',key:keyAt(w,p,by),p};
  }
  const printed=(v,k)=>v.text.slice(v.words[k].start,v.words[k].end);
  // the printing shown for a word: the commonest; at a tie the one without a capital, then the first in order
  const top=forms=>[...forms].sort((a,b)=>b[1]-a[1]||(a[0]!==fold(a[0]))-(b[0]!==fold(b[0]))||(a[0]<b[0]?-1:1))[0][0];
  // The table. hits: what the search found, each {v,t,last}; verses: the verses searched; all: the whole text, for
  // the shares that "lift" compares with. pins: [{off,key}], the places a hit must have to be counted.
  function build({verses,all=verses,hits,span=3,by='form',stops=false,order='count',pins=[]}){
    // one printed wording found twice is one place
    const spans=new Map(),uniq=[];
    for(const h of hits){let u=spans.get(h.v);if(!u)spans.set(h.v,u=new Set());const id=h.t.w*65536+h.last;if(!u.has(id)){u.add(id);uniq.push(h)}}
    const ix=B.index(verses),at=whereOf(verses),inside=uniq.filter(h=>at.has(h.v));
    const kept=inside.filter(h=>pins.every(p=>{const x=look(ix,at,h,p.off,by,stops);return x.type==='word'&&x.key===p.key}));
    const T=order==='lift'?totalOf(all,by):null;
    const cols=offsets(span).map(off=>{
      const fixed=pins.some(p=>p.off===off);   // the reader chose this column's word: its share is whole by construction
      const m=new Map(),seen=new Set();let words=0,edge=0,stop=0,again=0;const edges=[],stopped=[];
      for(const h of kept){
        // two found wordings that begin (before) or end (after) at one printed word have the same words on that side
        const id=at.get(h.v)*65536+(off<0?h.t.w:h.last);if(seen.has(id)){again++;continue}seen.add(id);
        const x=look(ix,at,h,off,by,stops);
        if(x.type==='edge'){edge++;edges.push(h);continue}
        if(x.type==='stop'){stop++;stopped.push(h);continue}
        words++;let c=m.get(x.key);if(!c)m.set(x.key,c={key:x.key,n:0,hits:[],forms:new Map()});
        c.n++;c.hits.push(h);const f=printed(h.v,x.p);c.forms.set(f,(c.forms.get(f)||0)+1);
      }
      const cells=[...m.values()];
      for(const c of cells){
        c.shown=by==='form'?top(c.forms):by==='lemma'?(fold(top(c.forms))===c.key?top(c.forms):c.key):(KIND[c.key]||c.key.toLowerCase());   // a dictionary form keeps the capital of its commonest printing when the two are one word
        c.share=words?c.n/words:0;
        c.inText=T?T.m.get(c.key)||0:null;
        c.lift=T&&!fixed&&c.n>=LEAST&&c.inText?c.share/(c.inText/T.n):null;
      }
      const byCount=(a,b)=>b.n-a.n||(a.key<b.key?-1:a.key>b.key?1:0);
      const common=cells.slice().sort(byCount)[0]||null;   // the commonest word of the place, whatever the order shown
      if(order==='lift')cells.sort((a,b)=>(b.lift!==null)-(a.lift!==null)||(a.lift!==null?b.lift-a.lift:0)||byCount(a,b));else cells.sort(byCount);
      return {off,cells,common,words,edge,stop,edges,stopped,kinds:cells.length,fixed,places:seen.size,again};
    });
    // the found wording itself, by its printed words
    const own=new Map();
    for(const h of kept){const ws=[];for(let k=h.t.w;k<=h.last;k++)ws.push(printed(h.v,k));const s=ws.join(' '),key=fold(s);
      let c=own.get(key);if(!c)own.set(key,c={key,n:0,hits:[],forms:new Map()});c.n++;c.hits.push(h);c.forms.set(s,(c.forms.get(s)||0)+1)}
    const mine=[...own.values()].sort((a,b)=>b.n-a.n||(a.key<b.key?-1:1));for(const c of mine)c.shown=top(c.forms);
    return {span,by,stops,order,pins,total:uniq.length,twice:hits.length-uniq.length,outside:uniq.length-inside.length,kept:kept.length,hits:kept,cols,own:mine,textWords:T?T.n:null};
  }
  const name=off=>Math.abs(off)===1?(off<0?'right before':'right after'):Math.abs(off)+(off<0?' before':' after');
  // A condition in an address: "-2:faith" is the word "faith" two places before. readPins takes the values of the
  // repeated parameter and the number of places shown; a place of 0, a place beyond the span, two conditions for one
  // place or a value of another shape is refused.
  const WRONG='Check the number of places, what a column counts, its order and the conditions.';
  const pinText=p=>p.off+':'+p.key;
  function readPins(values,span=3){
    const out=[];
    for(const v of values||[]){
      const m=/^(-?[1-9]\d?):(.+)$/s.exec(String(v)),off=m?+m[1]:0;
      if(!m||Math.abs(off)>span||out.some(p=>p.off===off))throw Error(WRONG);
      out.push({off,key:m[2]});
    }
    return out;
  }

  function make({root,esc,fmt,lines}){
    let input=null,state=null,table=null,opens=[];
    const places=n=>fmt(n)+(n===1?' place':' places');
    const q=s=>'“'+esc(s)+'”';
    const said=c=>state.by==='class'?(/^[aeiou]/.test(c.shown)?'an ':'a ')+esc(c.shown):q(c.shown);
    function draw(){
      opens=[];const keep=(hits,label)=>opens.push({hits,label})-1;
      const before=root.querySelector?.('.sd-scroll'),left=before&&before.dataset.span===String(state.span)?before.scrollLeft:null;
      const {verses,all=verses,hits}=input;
      table=build({verses,all,hits,span:state.span,by:state.by,stops:state.stops,order:state.order,pins:state.pins});
      const T=table,what=input.query?q(input.query):'the found words';
      if(!hits.length){root.innerHTML='<p class="sd-none">The search found no place, so there is nothing on either side.</p>';return}
      // The opening sentence gives plain counts. By count it names the commonest word of the place right before and
      // right after. In the other order it names the word ranked first there and says how many of the word's places
      // in the whole text stand at this place; the multiple stays in the table. A side with no word of LEAST places
      // is told by count, and so is every side while a condition is set (the counts are then of the places kept).
      // A place the reader has fixed is not told as a finding.
      const times=x=>x>=10?fmt(Math.round(x)):x.toFixed(1);
      const strong=c=>state.by==='class'?said(c):'<strong>'+q(c.shown)+'</strong>';
      const thing=state.by==='form'?'word':state.by==='lemma'?'dictionary form':'kind of word';
      const isFixed=off=>state.pins.some(p=>p.off===off);
      let named=false,counted=false,ranked=0;
      const side=off=>{
        if(isFixed(off))return null;
        const col=T.cols.find(c=>c.off===off),r=!state.pins.length&&col.cells[0]&&col.cells[0].lift!==null?col.cells[0]:null,c=r||col.common;
        if(!c)return null;
        const at=name(off)+' '+(named?'it':what);named=true;
        if(r)return {r:true,s:fmt(r.n)+' of the '+fmt(r.inText)+(ranked++?'':' places')+' with '+(state.by==='lemma'&&ranked===1?'the dictionary form ':'')+strong(r)+(all!==verses&&ranked===1?' in the whole text':'')+' come '+at};
        const of=counted?fmt(col.places):places(col.places);counted=true;
        return {r:false,s:'The '+thing+' most often '+at+' is '+strong(c)+' ('+fmt(c.n)+' of '+of+')'};
      };
      const sides=[side(-1),side(1)].filter(Boolean);
      const lead=!sides.length?'':(sides.length===2&&sides[0].r&&sides[1].r?sides[0].s+'; '+sides[1].s+'.':sides.map(x=>x.s+'.').join(' '))+(ranked?' This order favors rare words.':'');
      const pinned=state.pins.length?'<p class="sd-pins">Only the places with '+state.pins.map((p,i)=>'<span class="sd-chip">'+(state.by==='class'?esc(KIND[p.key]||p.key):q(p.key))+' '+name(p.off)+
          ' <button type="button" data-unpin="'+i+'" aria-label="Remove this condition">×</button></span>').join(' and ')+
          ': <strong>'+places(T.kept)+'</strong> of '+fmt(T.total-T.outside)+'. '+(T.kept?'<button type="button" class="sd-link" data-n="'+keep(T.hits,'On either side: the places kept')+'">Read these lines</button> ':'')+
          '<button type="button" class="sd-link" data-clear="1">Show all places again</button></p>':'';
      const pick='<label>Places on each side <select data-set="span">'+SPANS.map(x=>'<option value="'+x+'"'+(x===state.span?' selected':'')+'>'+x+'</option>').join('')+'</select></label>';
      const group=(attr,list,now,label)=>'<span class="sd-group" role="group" aria-label="'+label+'">'+list.map(([k,w])=>'<button type="button" data-'+attr+'="'+k+'" aria-pressed="'+(k===now)+'">'+w+'</button>').join('')+'</span>';
      const box='<label class="sd-box"><input type="checkbox" data-set="stops"'+(state.stops?' checked':'')+'> Do not look beyond . ? ! : or ;</label>';
      const shade=(n,of)=>of?Math.round(40*n/of):0;
      const cell=(c,col)=>{
        const label=(state.by==='class'?(KIND[c.key]||c.key):'“'+c.shown+'”')+' '+name(col.off),already=state.pins.some(p=>p.off===col.off&&p.key===c.key);
        return '<li><button type="button" class="sd-w" data-n="'+keep(c.hits,label)+'" style="background:color-mix(in srgb,var(--blue) '+shade(c.n,col.places)+'%,transparent)" aria-label="'+esc(label)+': '+places(c.n)+' of '+fmt(col.places)+'. '+(c.lift!==null?'The whole text has it '+fmt(c.inText)+' times; its share here is '+times(c.lift)+' times its share of the text. ':'')+'Read the lines.">'+
          '<span class="sd-t">'+esc(c.shown)+'</span><span class="sd-n">'+fmt(c.n)+(c.lift!==null?' of '+fmt(c.inText)+' <i>×'+times(c.lift)+'</i>':'')+'</span></button>'+
          (already?'':'<button type="button" class="sd-only" data-pin="'+col.off+'" data-key="'+esc(c.key)+'" aria-label="Keep only the places with '+esc(label)+'">only these</button>')+'</li>'};
      const column=col=>{
        const rest=col.kinds-Math.min(col.kinds,state.rows),end=col.off<0?'the verse begins':'the verse ends';
        return '<div class="sd-col"><h3>'+name(col.off)+'</h3><ol>'+col.cells.slice(0,state.rows).map(c=>cell(c,col)).join('')+'</ol>'+
          '<p class="sd-foot">'+[rest>0?'and '+fmt(rest)+' more':'',
            state.order==='lift'&&!col.fixed&&col.words?fmt(col.words)+(col.words===1?' word':' words')+' here':'',
            col.edge?'<button type="button" class="sd-link" data-n="'+keep(col.edges,'On either side: '+end+' '+name(col.off))+'">'+end+': '+fmt(col.edge)+'</button>':'',
            col.stop?'<button type="button" class="sd-link" data-n="'+keep(col.stopped,'On either side: beyond a mark '+name(col.off))+'">beyond a mark: '+fmt(col.stop)+'</button>':''].filter(Boolean).join('<br>')+'</p></div>'};
      const mid='<div class="sd-col sd-mid"><h3>'+(T.own.length===1?'found':'found words')+'</h3><ol>'+T.own.slice(0,state.rows).map(c=>'<li><button type="button" class="sd-w" data-n="'+keep(c.hits,'“'+c.shown+'”')+'" aria-label="'+esc('“'+c.shown+'”')+': '+places(c.n)+'. Read the lines.">'+
          '<span class="sd-t">'+esc(c.shown)+'</span><span class="sd-n">'+fmt(c.n)+'</span></button></li>').join('')+'</ol>'+
          (T.own.length>state.rows?'<p class="sd-foot">and '+fmt(T.own.length-state.rows)+' more</p>':'')+'</div>';
      const more=T.cols.some(c=>c.kinds>state.rows)||T.own.length>state.rows;
      // in the second order the multiple is worked out once in words, for the ranked word nearest the found words
      const first=T.cols.filter(c=>c.cells[0]&&c.cells[0].lift!==null).sort((a,b)=>Math.abs(a.off)-Math.abs(b.off)||a.off-b.off)[0],fx=first&&first.cells[0];
      const example=fx?'Here, '+(state.by==='class'?esc(fx.shown):q(fx.shown))+' '+name(first.off)+' is '+fmt(fx.n)+' of the '+fmt(first.words)+' words there and '+fmt(fx.inText)+' of the '+fmt(T.textWords)+' words of the text, which gives ×'+times(fx.lift)+'. ':'';
      const twice=T.twice?'<p class="note sd-twice">The search found '+fmt(T.total+T.twice)+' tagged words in '+fmt(T.total)+' printed '+(T.total===1?'place':'places')+' (the parse reads a printed word such as “cannot” as two words). Each printed place is counted once here.</p>':'';
      const parse=state.by!=='form'?'<p class="note sd-parse">'+(state.by==='lemma'?'Dictionary forms':'Kinds of word')+' are read from the parse. Accuracy of the parse on this text has not been measured.</p>':'';
      root.innerHTML=(lead?'<p class="lead">'+lead+'</p>':isFixed(-1)||isFixed(1)?'':'<p class="lead">No word stands right before or right after '+what+' in the same verse.</p>')+
        '<div class="sd-tools">'+pick+group('by',BY,state.by,'What a column counts')+group('order',ORDERS,state.order,'Order of a column')+box+'</div>'+twice+parse+pinned+
        (T.kept?'<div class="sd-scroll" data-span="'+state.span+'" tabindex="0" role="group" aria-label="The words on either side, one column for each place"><div class="sd-table">'+T.cols.filter(c=>c.off<0).map(column).join('')+mid+T.cols.filter(c=>c.off>0).map(column).join('')+'</div></div>'+
          (more?'<p><button type="button" class="sd-link" data-more="1">Show more words in each column</button></p>':''):
          '<p class="sd-none">No place is left with these conditions.</p>')+
        '<p class="note foot">Each column is one place beside '+what+'; a word’s number is how many of the '+places(T.kept)+' have it there. '+
          (state.order==='lift'?'In this order the number after “of” is how often the word stands in the whole text, and the number after × is how many times its share of the words here is its share of the '+fmt(T.textWords)+' words of the text. ':'')+
          'A click on a word opens its lines; “only these” keeps the places that have it and counts every column again.</p>'+
        '<details class="sd-how"><summary>How this is counted</summary>'+
        '<p class="note">For each place the search found we look at the printed words of the same verse, up to '+state.span+' before the found words and '+state.span+' after them. Capital letters are not told apart. '+
          'Each column is counted by itself: the words on top of two columns need not stand together in any place. “only these” shows what stands together. '+
          'A place beyond the first or last word of the verse is counted under “the verse begins” or “the verse ends”. '+
          'A printed place that the search found twice is counted once, and so is each printed word beside it. '+
          (state.stops?'With the box ticked, a place beyond one of the marks '+MARKS+' is counted under “beyond a mark” and its word is not counted. ':'Marks between words are passed over unless the box is ticked. ')+
          (T.outside?fmt(T.outside)+(T.outside===1?' place of the search lies':' places of the search lie')+' outside the verses shown and '+(T.outside===1?'is':'are')+' not counted. ':'')+'</p>'+
        '<p class="note">“More often here than in the whole text” puts first the words whose share of the words at this place is the largest multiple of their share of all the printed words of the text (the number after ×). '+example+
          'The multiple is a known measure, observed over expected: Brezina (2018), section 3.2, Table 3.3. A word needs at least '+LEAST+' places in the column to be ranked so; the others follow by count. '+
          'The floor of '+LEAST+' is ours, and so is the base: the words that stand at the place, so a verse that ends there adds none. A column fixed with “only these” gets no multiple. '+
          'This order favors rare words. A high multiple says that a word is found here more than its count in the text would give; it does not say why.</p>'+
        '<p class="note">The table and the floor of '+LEAST+' are ours; the multiple is a known measure (source above). They count places and say nothing about why words stand together.</p></details>';
      // a table wider than the page opens with the found words in the middle, and keeps its place when it is drawn again
      const sc=root.querySelector?.('.sd-scroll'),mid2=sc&&sc.querySelector('.sd-mid');
      if(sc&&mid2)sc.scrollLeft=left!==null?left:Math.max(0,sc.scrollLeft+mid2.getBoundingClientRect().left-sc.getBoundingClientRect().left-(sc.clientWidth-mid2.offsetWidth)/2);
    }
    root.addEventListener('click',e=>{
      const at=s=>e.target.closest?.(s);let b;
      if((b=at('[data-by]'))){state.by=b.dataset.by;state.pins=[];draw();return}
      if((b=at('[data-order]'))){state.order=b.dataset.order;draw();return}
      if((b=at('[data-pin]'))){state.pins=[...state.pins.filter(p=>p.off!==+b.dataset.pin),{off:+b.dataset.pin,key:b.dataset.key}];draw();return}
      if((b=at('[data-unpin]'))){state.pins=state.pins.filter((p,i)=>i!==+b.dataset.unpin);draw();return}
      if(at('[data-clear]')){state.pins=[];draw();return}
      if(at('[data-more]')){state.rows+=STEP;draw();return}
      if((b=at('[data-n]'))){const o=opens[+b.dataset.n];if(o)lines(o.hits,o.label)}
    });
    root.addEventListener('change',e=>{
      const s=e.target.closest?.('[data-set]');if(!s)return;
      if(s.dataset.set==='span'){const n=+s.value;if(!SPANS.includes(n))return;state.span=n;state.pins=state.pins.filter(p=>Math.abs(p.off)<=n)}
      else if(s.dataset.set==='stops')state.stops=!!s.checked;
      draw();
    });
    return {
      // show({verses,all,hits,query,span,by,order,stops,rows,pins}): pins is [{off,key}]
      show(next){
        const s={span:next.span??3,by:next.by??'form',order:next.order??'count',stops:!!next.stops,rows:next.rows??ROWS,pins:(next.pins??[]).map(p=>({off:+p.off,key:String(p.key)}))};
        if(!SPANS.includes(s.span)||!BY.some(x=>x[0]===s.by)||!ORDERS.some(x=>x[0]===s.order)||!(Number.isInteger(s.rows)&&s.rows>=1)||
           s.pins.some(p=>!Number.isInteger(p.off)||p.off===0||Math.abs(p.off)>s.span)||new Set(s.pins.map(p=>p.off)).size!==s.pins.length)
          throw Error(WRONG);
        input=next;state=s;draw();
      },
      reset(){input=null;state=null;table=null;opens=[];root.innerHTML=''},
      figures:()=>input&&{span:state.span,by:state.by,order:state.order,stops:state.stops,rows:state.rows,pins:state.pins.map(p=>({off:p.off,key:p.key})),
        total:table.total,twice:table.twice,outside:table.outside,kept:table.kept,
        cols:table.cols.map(c=>({off:c.off,words:c.words,edge:c.edge,stop:c.stop,kinds:c.kinds,common:c.common&&[c.common.shown,c.common.n],top:c.cells.slice(0,3).map(x=>[x.shown,x.n])}))},
      // The whole table as rows for a download. Beside each count stand the numbers the multiple is made of: the words
      // at the place, the word's count in the whole text and the words of the text. The multiple itself is given for a
      // word of at least LEAST places in a column the reader has not fixed, whatever the order on the page.
      table:()=>{
        if(!input)return [];
        const t=totalOf(input.all||input.verses,state.by);
        return [['place','word','places','words at the place','in the whole text','words of the text','times its share of the text'],
          ...table.cols.flatMap(c=>c.cells.map(x=>{const inText=t.m.get(x.key)||0;
            return [name(c.off),x.shown,x.n,c.words,inText,t.n,!c.fixed&&x.n>=LEAST&&inText?+((x.n/c.words)/(inText/t.n)).toFixed(2):'']}))];
      }
    };
  }
  return Object.assign(make,{build,place:name,pinText,readPins,SPANS,ROWS,STEP,LEAST,BY,ORDERS,KIND});
})();
if(typeof module!=='undefined')module.exports=makeSides;
