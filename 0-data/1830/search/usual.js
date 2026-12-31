'use strict';
// "Words in common" (the name is ClWiki's ruling, 2026-12-31): the found lines in the order of how much of their wording they share with the
// other found lines (F210). ClAM, 2026-12-31. The name "Shared wording" belongs to the view of the two texts (echoes.js).
// A list of found lines in the order of the text shows a reader the first chapters, not the ways a word is used.
// This view puts the lines in another order. For every place the search found it looks at the printed words of the
// same verse beside the found wording, up to so many before and after, exactly as "On either side" does. Each of
// these positions gets one number: how many OTHER found places have the same word at the same position. A line's
// number is the sum over the positions beside it. The reader can have the lines with the highest number first (the
// wording that comes back most often), the lowest first (the places that say it in their own way), or the order of
// the text.
//
// What the reader can check:
//  - Every word beside the found wording is shaded by its count, and the count is the count in the table of
//    "On either side" with the same settings (this file takes it from that table: makeSides.build). A click on a
//    word opens the lines of that count; a click on a reference opens the line.
//  - Only words are counted. A position beyond the first or last word of the verse has no word and adds nothing, and
//    with the box ticked neither does a position beyond one of the marks . ? ! : ; So "shares no word" is true of
//    a line whose number is 0, also when it opens its verse as other lines do (ClWiki's reading, 2026-12-31).
//  - A printed place that the search found twice is one line. Found wordings that overlap (faith OR their faith) are
//    counted as in "On either side": each distinct first word once on the left, each distinct last word once on the
//    right (CodWiki's run, wiki 141eec76, which also found the fault of counting the verse's ends as shared).
// The number counts shared words. A high number can come from common small words alone, and it does not say which
// line is the best example; the page says both.
// Putting examples in the order of a stated score is known from dictionary makers' programs; the score here (shared
// words, position by position) and its steps are ours.
// The page gives lines(hits,label). makeUsual.rank() counts without drawing; figures() is what the address keeps.
const makeUsual=(()=>{
  const S=typeof makeSides!=='undefined'?makeSides:require('./sides.js');
  const SPANS=S.SPANS,PAGE=25,STEP=25;
  const BY=[['form','Words as printed'],['lemma','Dictionary forms']];
  const ORDERS=[['shared','Most words in common first'],['own','Fewest words in common first'],['text','Order of the text']];
  const WRONG='Check the number of places, what is compared, the order and the number of lines.';
  const order=new WeakMap();
  const orderOf=verses=>{let m=order.get(verses);if(!m)order.set(verses,m=new Map(verses.map((v,i)=>[v,i])));return m};
  // rank({verses,all,hits,span,by,stops,order}) -> {table,rows,zero,max}
  // rows: one for each printed place found, {h,parts,sum}; parts: one for each position beside it,
  // {off,type:'word'|'edge'|'stop',n,cell}: n places of the search have the same there (this one counted).
  // sum: over the positions that hold a word, the other places with the same word there.
  // count() does the counting; inOrder() puts counted lines in an order without counting again.
  function count({verses,all=verses,hits,span=3,by='form',stops=false}){
    const T=S.build({verses,all,hits,span,by,stops,order:'count'});
    // for each column: what stands there for the found wording that begins (before) or ends (after) at a printed word
    const cols=T.cols.map(col=>{
      const m=new Map(),put=(h,part)=>{let u=m.get(h.v);if(!u)m.set(h.v,u=new Map());u.set(col.off<0?h.t.w:h.last,part)};
      for(const c of col.cells){const part={off:col.off,type:'word',n:c.n,cell:c};for(const h of c.hits)put(h,part)}
      const edge={off:col.off,type:'edge',n:col.edge,cell:null},stop={off:col.off,type:'stop',n:col.stop,cell:null};
      for(const h of col.edges)put(h,edge);for(const h of col.stopped)put(h,stop);
      return {col,m};
    });
    const rows=T.hits.map(h=>{
      const parts=cols.map(({col,m})=>m.get(h.v).get(col.off<0?h.t.w:h.last));
      return {h,parts,sum:parts.reduce((a,p)=>a+(p.type==='word'?p.n-1:0),0)};
    });
    return {verses,table:T,rows,span,by,stops};
  }
  function inOrder(C,order='shared'){
    const at=orderOf(C.verses),inText=(a,b)=>at.get(a.h.v)-at.get(b.h.v)||a.h.t.w-b.h.t.w||a.h.last-b.h.last;
    const rows=C.rows.slice().sort(order==='shared'?(a,b)=>b.sum-a.sum||inText(a,b):order==='own'?(a,b)=>a.sum-b.sum||inText(a,b):inText);
    return {table:C.table,rows,zero:rows.filter(r=>r.sum===0),max:rows.reduce((a,r)=>Math.max(a,r.sum),0),span:C.span,by:C.by,stops:C.stops,order};
  }
  const rank=o=>inOrder(count(o),o.order);

  function make({root,esc,fmt,lines}){
    let input=null,state=null,R=null,opens=[],kept=null;   // kept: the last counting, used again while only the order or the look changes
    const places=n=>fmt(n)+(n===1?' place':' places');
    const q=s=>'“'+esc(s)+'”';
    const refOf=h=>h.v.book+' '+h.v.ref;
    function draw(){
      opens=[];const keep=(hits,label)=>opens.push({hits,label})-1;
      const {verses,all=verses,hits}=input;
      if(!kept||kept.hits!==hits||kept.verses!==verses||kept.all!==all||kept.span!==state.span||kept.by!==state.by||kept.stops!==state.stops)
        kept={hits,verses,all,span:state.span,by:state.by,stops:state.stops,C:count({verses,all,hits,span:state.span,by:state.by,stops:state.stops})};
      R=inOrder(kept.C,state.order);
      const T=R.table,N=T.kept,what=input.query?q(input.query):'the found words';
      if(!hits.length){root.innerHTML='<p class="sd-none">The search found no place, so there is no wording to compare.</p>';return}
      const group=(attr,list,now,label)=>'<span class="sd-group" role="group" aria-label="'+label+'">'+list.map(([k,w])=>'<button type="button" data-'+attr+'="'+k+'" aria-pressed="'+(k===now)+'">'+w+'</button>').join('')+'</span>';
      const pick='<label>Places on each side <select data-set="span">'+SPANS.map(x=>'<option value="'+x+'"'+(x===state.span?' selected':'')+'>'+x+'</option>').join('')+'</select></label>';
      const box='<label class="sd-box"><input type="checkbox" data-set="stops"'+(state.stops?' checked':'')+'> Do not look beyond . ? ! : or ;</label>';
      const nums='<label class="sd-box"><input type="checkbox" data-set="numbers"'+(state.numbers?' checked':'')+'> Show the count under each word</label>';
      const tools='<div class="sd-tools">'+group('order',ORDERS,state.order,'Order of the lines')+pick+group('by',BY,state.by,'What is compared')+box+nums+'</div>';
      // The opening sentence gives plain counts: how many places there are and how many of them share no word at
      // any position with another place.
      const one=N===1,none=R.zero.length,top=R.rows[0];
      const lead=one?'The search found one place, so there is no other wording to compare it with.':
        'Of the '+places(N)+' with '+what+', '+(none===0?'every one shares':none===N?'none shares':fmt(N-none)+(N-none===1?' shares':' share'))+' at least one neighboring word with another place'+
        (none&&none<N?', and '+fmt(none)+(none===1?' shares':' share')+' none':'')+'.'+
        (state.order==='text'?'':' The line with the '+(state.order==='shared'?'most':'fewest')+' words in common is on top.');
      const shade=n=>N>1&&n>1?Math.round(40*(n-1)/(N-1)):0;
      const row=r=>{
        const h=r.h,v=h.v,a=h.t.w,b=h.last,from=Math.max(0,a-state.span),to=Math.min(v.words.length-1,b+state.span);
        let s='';
        for(let k=from;k<=to;k++){
          const w=v.words[k],text=esc(v.text.slice(w.start,w.end));
          if(k>from)s+=esc(v.text.slice(v.words[k-1].end,w.start));
          if(k>=a&&k<=b){s+=(k===a?'<b>':'')+text+(k===b?'</b>':'');continue}
          const p=r.parts.find(x=>x.off===(k<a?k-a:k-b));
          if(!p||p.type!=='word'){s+='<span class="us-x">'+text+'</span>';continue}
          const label='“'+p.cell.shown+'” '+S.place(p.off);
          s+='<button type="button" class="us-w" data-n="'+keep(p.cell.hits,label)+'" style="background:color-mix(in srgb,var(--blue) '+shade(p.n)+'%,transparent)" aria-label="'+esc(label)+': '+places(p.n)+' of '+fmt(N)+'. Read the lines.">'+
            text+(state.numbers?'<sub>'+fmt(p.n)+'</sub>':'')+'</button>';
        }
        return '<li><button type="button" class="us-ref sd-link" data-n="'+keep([h],refOf(h))+'">'+esc(refOf(h))+'</button> <span class="us-line">'+(from>0?'… ':'')+s+(to<v.words.length-1?' …':'')+'</span>'+
          ' <span class="us-sum" title="Added up over the positions beside it: how many other places have the same word there">'+fmt(r.sum)+'</span></li>'};
      const shown=R.rows.slice(0,state.rows),rest=R.rows.length-shown.length;
      const twice=T.twice?'<p class="note sd-twice">The search found '+fmt(T.total+T.twice)+' tagged words in '+fmt(T.total)+' printed '+(T.total===1?'place':'places')+' (the parse reads a printed word such as “cannot” as two words). Each printed place is one line here.</p>':'';
      const parse=state.by!=='form'?'<p class="note sd-parse">Dictionary forms are read from the parse. Accuracy of the parse on this text has not been measured.</p>':'';
      const alone=none&&!one?'<p class="us-alone"><button type="button" class="sd-link" data-n="'+keep(R.zero.map(r=>r.h),'Words in common: places that share no neighboring word')+'">Read the '+places(none)+' that '+(none===1?'shares':'share')+' no neighboring word with another</button></p>':'';
      root.innerHTML='<p class="lead">'+lead+'</p>'+tools+twice+parse+
        '<ol class="us-list">'+shown.map(row).join('')+'</ol>'+
        (rest>0?'<p><button type="button" class="sd-link" data-more="1">Show '+fmt(Math.min(STEP,rest))+' more of the '+fmt(rest)+' further lines</button></p>':'')+alone+
        '<p class="note foot">A word is shaded darker the more of the '+places(N)+' have the same word at the same position beside '+what+'. The number at the end of a line adds up, over the positions beside it, how many other places have the same word there. '+
          'Common small words count like any other word. A click on a word opens the lines that share it; a click on a reference opens the line.</p>'+
        '<details class="sd-how"><summary>How this is counted</summary>'+
        '<p class="note">For each place the search found we look at the printed words of the same verse, up to '+state.span+' before the found words and '+state.span+' after them. Capital letters are not told apart. '+
          'For each of these positions we count the other found places that have the same '+(state.by==='lemma'?'dictionary form':'word')+' at the same position. These are the counts of the table “On either side”, less the line itself. '+
          'A position beyond the first or last word of the verse has no word and adds nothing. '+
          (state.stops?'With the box ticked, a position beyond one of the marks . ? ! : ; adds nothing either. ':'Marks between words are passed over unless the box is ticked. ')+
          'Each position is counted by itself: the words beside a line need not stand together in any other place. '+
          'A printed place that the search found twice is one line. When two found wordings begin at the same printed word, the words before them are counted once, and when two end at the same printed word, the words after them are counted once. '+
          (T.outside?fmt(T.outside)+(T.outside===1?' place of the search lies':' places of the search lie')+' outside the verses shown and '+(T.outside===1?'is':'are')+' not counted. ':'')+'</p>'+
        '<p class="note">Lines with the same number stay in the order of the text. A high number says that the words beside '+what+' in this line are found at the same positions in many other places. It does not say that the line is the best example, and it does not say why the words stand together. '+
          'Common small words (and, of, the) count like any other word: a line can stand high because one very common word keeps coming at the same position. The order and its steps are ours.</p></details>';
    }
    root.addEventListener('click',e=>{
      const at=s=>e.target.closest?.(s);let b;
      if((b=at('[data-by]'))){state.by=b.dataset.by;state.rows=PAGE;draw();return}
      if((b=at('[data-order]'))){state.order=b.dataset.order;state.rows=PAGE;draw();return}
      if(at('[data-more]')){state.rows+=STEP;draw();return}
      if((b=at('[data-n]'))){const o=opens[+b.dataset.n];if(o)lines(o.hits,o.label)}
    });
    root.addEventListener('change',e=>{
      const s=e.target.closest?.('[data-set]');if(!s)return;
      if(s.dataset.set==='span'){const n=+s.value;if(!SPANS.includes(n))return;state.span=n}
      else if(s.dataset.set==='stops')state.stops=!!s.checked;
      else if(s.dataset.set==='numbers')state.numbers=!!s.checked;
      else return;
      draw();
    });
    return {
      // show({verses,all,hits,query,span,by,order,stops,rows,numbers})
      show(next){
        const s={span:next.span??3,by:next.by??'form',order:next.order??'shared',stops:!!next.stops,numbers:!!next.numbers,rows:next.rows??PAGE};
        if(!SPANS.includes(s.span)||!BY.some(x=>x[0]===s.by)||!ORDERS.some(x=>x[0]===s.order)||!(Number.isInteger(s.rows)&&s.rows>=1))throw Error(WRONG);
        input=next;state=s;draw();
      },
      reset(){input=null;state=null;R=null;opens=[];kept=null;root.innerHTML=''},
      figures:()=>input&&{span:state.span,by:state.by,order:state.order,stops:state.stops,numbers:state.numbers,rows:state.rows,
        total:R.table.total,twice:R.table.twice,outside:R.table.outside,kept:R.table.kept,max:R.max,zero:R.zero.length,
        top:R.rows.slice(0,3).map(r=>[refOf(r.h),r.sum])},
      // Every line as a row for a download: the reference, the number, and for each position beside it what stands
      // there and, for a word, in how many places of the search.
      table:()=>{
        if(!input)return [];
        const offs=R.table.cols.map(c=>c.off);
        return [['reference','words shared with other places (sum)',...offs.flatMap(o=>[S.place(o),'places with the same'])],
          ...R.rows.map(r=>[refOf(r.h),r.sum,...r.parts.flatMap(p=>[p.type==='word'?p.cell.shown:p.type==='edge'?(p.off<0?'(the verse begins)':'(the verse ends)'):'(beyond a mark)',p.type==='word'?p.n:''])])];
      }
    };
  }
  return Object.assign(make,{rank,count,inOrder,SPANS,PAGE,STEP,BY,ORDERS});
})();
if(typeof module!=='undefined')module.exports=makeUsual;
