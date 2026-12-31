'use strict';
// "A or B?": two searches side by side, book by book (F210). ClAM, 2026-12-30.
// For each book it gives how often each was found and the share of the first among the hits of both, with the
// Wilson score interval at 95% (Brown-2001: formula p.107, recommended for small counts p.102) so that a share
// resting on few hits is seen to be loose.
// The page gives run(query, book) and lines(hits, label, which) with which = 'a' or 'b'.
function makeVersus({root,esc,fmt,run,lines}){
  const short=name=>name.replace('Words of Mormon','W of M').replace('Nephi','Ne').replace('Helaman','Hel').replace('Mosiah','Mos')
    .replace('Mormon','Morm').replace('Moroni','Moro').replace('Jacob','Jac');
  const z=1.959964;                        // the normal quantile for 95%
  function wilson(k,n){
    if(!n)return null;
    const p=k/n,d=1+z*z/n,mid=(p+z*z/(2*n))/d,half=z*Math.sqrt(p*(1-p)/n+z*z/(4*n*n))/d;
    return [Math.max(0,mid-half),Math.min(1,mid+half)];
  }
  let state=null;
  function compute({verses,a,b,scope}){
    const books=[],chapters=[],of=new Map();let words=0;
    for(const v of verses){
      let k=books.at(-1);
      if(!k||k.name!==v.book){k={name:v.book,start:words,words:0,a:[],b:[]};books.push(k)}
      let c=chapters.at(-1);const ch=v.ref.split(':')[0];
      if(!c||c.book!==v.book||c.ch!==ch){c={book:v.book,ch,start:words,words:0,a:[],b:[]};chapters.push(c)}
      of.set(v,[k,c,words]);words+=v.words.length;k.words+=v.words.length;c.words+=v.words.length;
    }
    const place=(hits,key)=>hits.map(h=>{const [k,c,start]=of.get(h.v);k[key].push(h);c[key].push(h);return start+h.t.w});
    const pa=place(a.hits,'a'),pb=place(b.hits,'b');
    for(const k of books){k.n=k.a.length+k.b.length;k.share=k.n?k.a.length/k.n:null;k.interval=wilson(k.a.length,k.n)}
    const n=a.hits.length+b.hits.length;
    return {a,b,scope,books,chapters,words,pa,pb,n,share:n?a.hits.length/n:null,interval:wilson(a.hits.length,n),single:books.length===1};
  }
  // Two lanes over the whole text: the first search above, the second below.
  function strip(s){
    const W=1000,H=72,lane=30,x=p=>p/s.words*W;
    const units=s.single?s.chapters.map(c=>({name:c.ch,start:c.start,words:c.words})):s.books;
    let out='<svg class="strip two" viewBox="0 0 '+W+' '+(H+18)+'" preserveAspectRatio="none" role="img" aria-label="Where each of the two stands, from the first verse to the last">';
    units.forEach((u,i)=>{out+='<rect class="seg'+(i%2?' odd':'')+'" x="'+x(u.start).toFixed(2)+'" y="0" width="'+Math.max(.3,x(u.words)).toFixed(2)+'" height="'+H+'"/>'});
    const marks=(positions,cls,y)=>{
      const o=positions.length>1500?.4:positions.length>300?.6:.9;
      let g='<g class="ticks '+cls+'" opacity="'+o+'">';
      if(positions.length<=6000)for(const p of positions)g+='<rect x="'+(x(p)-.45).toFixed(2)+'" y="'+y+'" width=".9" height="'+lane+'"/>';
      else{
        const n=250,bins=new Array(n).fill(0);for(const p of positions)bins[Math.min(n-1,Math.floor(p/s.words*n))]++;
        const max=Math.max(...bins);
        bins.forEach((v,i)=>{if(v)g+='<rect x="'+(i*W/n).toFixed(2)+'" y="'+(y+lane-v/max*lane).toFixed(2)+'" width="'+(W/n).toFixed(2)+'" height="'+(v/max*lane).toFixed(2)+'"/>'});
      }
      return g+'</g>';
    };
    out+=marks(s.pa,'a',4)+marks(s.pb,'b',38);
    s.chapters.forEach((c,i)=>{
      const at='x="'+x(c.start).toFixed(2)+'" width="'+Math.max(.3,x(c.words)).toFixed(2)+'"';
      out+='<rect class="zone" data-chapter="'+i+'" data-which="a" '+at+' y="0" height="36"/><rect class="zone" data-chapter="'+i+'" data-which="b" '+at+' y="36" height="36"/>';
    });
    out+='</svg><div class="strip-names" aria-hidden="true">';
    units.forEach(u=>{const w=u.words/s.words*100;out+='<span style="width:'+w.toFixed(3)+'%">'+(w>(s.single?2.2:4.2)?esc(s.single?u.name:short(u.name)):'')+'</span>'});
    return out+'</div>';
  }
  const pct=x=>Math.round(100*x)+'%';
  function draw(s){
    const A=esc(s.a.query),B=esc(s.b.query),na=s.a.hits.length,nb=s.b.hits.length;
    const key='<p class="vs-key"><span class="swatch a"></span><code>'+A+'</code> '+fmt(na)+' <span class="swatch b"></span><code>'+B+'</code> '+fmt(nb)+'</p>';
    if(!s.n){root.innerHTML=key+'<p class="note">Neither was found'+(s.scope?' in '+esc(s.scope):'')+'.</p>';return}
    let lead='Of the <strong>'+fmt(s.n)+'</strong> hits of the two together, <strong>'+pct(s.share)+'</strong> are <code>'+A+'</code>.';
    const where='<section class="card wide"><h3>Where each stands</h3><p class="note">'+(s.single?esc(s.books[0].name)+', chapter by chapter':'The whole text from 1 Nephi to Moroni')+', left to right; <code>'+A+'</code> in the upper lane, <code>'+B+'</code> in the lower. Point at a place to see the chapter; select it to read its lines.</p>'+
      strip(s)+'<p class="strip-say" aria-live="polite">&nbsp;</p></section>';
    const units=s.single?[]:s.books;
    const rows=units.map((k,i)=>{
      if(!k.n)return '<div class="vs-row none"><span class="name">'+esc(k.name)+'</span><span class="vs-bar"></span><span class="num">neither</span></div>';
      const [lo,hi]=k.interval;
      return '<div class="vs-row"><span class="name">'+esc(k.name)+'</span><span class="vs-bar" title="'+esc(k.name+': '+pct(k.share)+' '+s.a.query+'; Wilson interval at 95%: '+pct(lo)+' to '+pct(hi))+'">'+
        (k.a.length?'<button class="part a" data-book="'+i+'" data-which="a" style="width:'+(100*k.share).toFixed(2)+'%" aria-label="'+esc(k.a.length+' '+s.a.query+' in '+k.name)+'"></button>':'')+
        (k.b.length?'<button class="part b" data-book="'+i+'" data-which="b" style="width:'+(100*(1-k.share)).toFixed(2)+'%" aria-label="'+esc(k.b.length+' '+s.b.query+' in '+k.name)+'"></button>':'')+
        '<span class="whisker" style="left:'+(100*lo).toFixed(2)+'%;width:'+(100*(hi-lo)).toFixed(2)+'%"></span></span>'+
        '<span class="num">'+fmt(k.a.length)+' : '+fmt(k.b.length)+' · '+pct(k.share)+' <small>('+pct(lo)+'–'+pct(hi)+')</small></span></div>';
    }).join('');
    const byBook=s.single?'':'<section class="card wide"><h3>Book by book</h3><p class="note">Each bar is that book’s hits of the two together; the left part is the share of <code>'+A+'</code>. The dark line is the Wilson interval at 95%: the fewer the hits, the wider the line. The intervals show how much uncertainty small counts would introduce if the occurrences were independent; whether two lines overlap proves nothing by itself. Select a part of a bar to read its lines.</p>'+
      '<div class="vs-rows">'+rows+'</div><p class="note measure">Interval: Wilson score (Brown, Cai and DasGupta 2001: formula p.107, recommended for small counts p.102). It treats each hit as a separate draw, which neighboring verses are not, and a finished text is not a random sample; the true uncertainty is probably larger.</p></section>';
    root.innerHTML=key+'<p class="lead">'+lead+'</p><div class="glance">'+where+byBook+'</div>'+
      '<p class="note foot">The two searches are counted apart: a place that both find is counted twice. Whether they are two ways of saying one thing is for the reader to judge from the lines. A difference between books shows that they differ, not why. Counts follow the printed words and the trees; accuracy of the trees on this text has not been measured.</p>';
  }
  root.addEventListener('click',e=>{
    if(!state)return;
    const zone=e.target.closest?.('.zone'),part=e.target.closest?.('.part');
    const from=zone?state.chapters[+zone.dataset.chapter]:part?state.books[+part.dataset.book]:null;
    if(!from)return;
    const which=(zone||part).dataset.which,hits=from[which];
    if(hits.length)lines(hits,(zone?from.book+' '+from.ch:from.name)+' · '+state[which].query,which);
  });
  root.addEventListener('pointermove',e=>{
    const zone=e.target.closest?.('.zone'),say=root.querySelector('.strip-say');if(!say||!state)return;
    if(!zone){say.innerHTML='&nbsp;';return}
    const c=state.chapters[+zone.dataset.chapter];
    say.textContent=c.book+' '+c.ch+' · '+state.a.query+' '+c.a.length+' · '+state.b.query+' '+c.b.length;
  });
  return {
    show(input){state=compute(input);draw(state);return state},
    reset(){state=null;root.replaceChildren()},
    wilson,
    figures:()=>state&&{n:state.n,share:state.share,interval:state.interval,books:state.books.map(k=>[k.name,k.a.length,k.b.length,k.share,k.interval])}
  };
}
if(typeof module!=='undefined')module.exports=makeVersus;
