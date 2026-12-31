'use strict';
// The sentence drawn: every word with the link to the word it depends on (F210). ClAM, 2026-12-30.
// Two forms of the same tree: arcs over the words, and an outline that reads from the main word down.
// A click on a word opens the ways on from it; the page supplies run(query) and, if it wants, mark(token).
function makeArcs({esc,run,roles=typeof makeOverview==='undefined'?{}:makeOverview.roles,mark=null}){
  const classes={NOUN:'Noun',PROPN:'Name',PRON:'Pronoun',VERB:'Verb',AUX:'Helping verb',ADJ:'Adjective',ADV:'Adverb',ADP:'Preposition',
    CCONJ:'Joining word',SCONJ:'Clause opener',DET:'Determiner',NUM:'Number',PART:'Particle',INTJ:'Exclamation',X:'Other',SYM:'Sign',PUNCT:'Mark'};
  const NS='http://www.w3.org/2000/svg';
  let ruler;
  const width=(text,font)=>{ruler??=document.createElement('canvas').getContext('2d');ruler.font=font;return ruler.measureText(text).width};
  // Heights: an arc stands one step above the highest arc that lies inside its span.
  function levels(arcs){
    const done=[];
    for(const a of [...arcs].sort((x,y)=>(x.r-x.l)-(y.r-y.l)||x.l-y.l)){
      let h=0;
      for(const b of done)if(b.l>=a.l&&b.r<=a.r)h=Math.max(h,b.level);
      a.level=h+1;done.push(a);
    }
    return Math.max(0,...arcs.map(a=>a.level));
  }
  function diagram(tokens,hit,related){
    const font='17px Georgia, serif',small='11px system-ui, sans-serif',gap=18,pad=14;
    const at=new Map();let x=pad;
    const slots=tokens.map((t,i)=>{
      const w=Math.max(width(t.form,font),width(t.pos,small),26),slot={t,i,x:x+w/2,w};
      at.set(t,slot);x+=w+gap;return slot;
    });
    const arcs=[];
    for(const s of slots){const p=at.get(s.t.parent);if(p)arcs.push({from:p,to:s,l:Math.min(p.i,s.i),r:Math.max(p.i,s.i),rel:s.t.rel})}
    const top=levels(arcs),step=24,base=top*step+34,W=x-gap+pad,H=base+50;
    let out='<svg xmlns="'+NS+'" class="arcs" width="'+Math.ceil(W)+'" height="'+H+'" viewBox="0 0 '+Math.ceil(W)+' '+H+'" role="img" aria-label="The sentence with the link from each word to the word it depends on">';
    out+='<defs><marker id="arc-end" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L8,4 L0,8 z"/></marker></defs>';
    for(const a of arcs){
      // The two ends of an arc stand a little apart on each word, so that arcs into and out of one word do not cover each other.
      const dir=a.to.i>a.from.i?1:-1,x1=a.from.x+dir*Math.min(7,a.from.w/4),x2=a.to.x-dir*Math.min(7,a.to.w/4),y=base-a.level*step;
      const r=Math.min(12,Math.abs(x2-x1)/2),on=a.to.t===hit||a.from.t===hit||related.has(a.to.t)&&related.has(a.from.t);
      out+='<g class="arc'+(on?' on':'')+'" data-to="'+a.to.i+'"><path marker-end="url(#arc-end)" d="M'+x1.toFixed(1)+','+(base-2)+' L'+x1.toFixed(1)+','+(y+r).toFixed(1)+' Q'+x1.toFixed(1)+','+y+' '+(x1+dir*r).toFixed(1)+','+y+' L'+(x2-dir*r).toFixed(1)+','+y+' Q'+x2.toFixed(1)+','+y+' '+x2.toFixed(1)+','+(y+r).toFixed(1)+' L'+x2.toFixed(1)+','+(base-3)+'"/>'+
        '<text class="rel" x="'+((x1+x2)/2).toFixed(1)+'" y="'+(y-4)+'" text-anchor="middle">'+esc(a.rel)+'<title>'+esc(roles[a.rel]||a.rel)+'</title></text></g>';
    }
    for(const s of slots){
      if(!s.t.parent)out+='<g class="arc root"><path marker-end="url(#arc-end)" d="M'+s.x.toFixed(1)+',6 L'+s.x.toFixed(1)+','+(base-3)+'"/><text class="rel" x="'+(s.x+5).toFixed(1)+'" y="15">root</text></g>';
      out+='<g class="word pos-'+esc(s.t.pos)+(s.t===hit?' found':related.has(s.t)?' tied':'')+'" data-i="'+s.i+'" tabindex="0" role="button" aria-label="'+esc(s.t.form+', '+(classes[s.t.pos]||s.t.pos))+'">'+
        '<rect x="'+(s.x-s.w/2-5).toFixed(1)+'" y="'+(base+2)+'" width="'+(s.w+10).toFixed(1)+'" height="42" rx="4"/>'+
        '<line class="bar" x1="'+(s.x-s.w/2-5).toFixed(1)+'" x2="'+(s.x+s.w/2+5).toFixed(1)+'" y1="'+(base+44.5)+'" y2="'+(base+44.5)+'"/>'+
        '<text class="form" x="'+s.x.toFixed(1)+'" y="'+(base+22)+'" text-anchor="middle">'+esc(s.t.form)+'</text>'+
        '<text class="tag" x="'+s.x.toFixed(1)+'" y="'+(base+38)+'" text-anchor="middle">'+esc(s.t.pos)+'<title>'+esc(classes[s.t.pos]||s.t.pos)+'</title></text></g>';
    }
    return out+'</svg>';
  }
  function outline(tokens,hit,related){
    const index=new Map(tokens.map((t,i)=>[t,i])),inside=new Set(tokens);
    const said=(role,cls)=>role===cls?role:role+' · '+cls;   // "determiner · determiner" says nothing twice
    const branch=t=>{
      const kids=t.kids.filter(k=>inside.has(k)).sort((a,b)=>a.i-b.i);
      return '<li><button class="word pos-'+esc(t.pos)+(t===hit?' found':related.has(t)?' tied':'')+'" data-i="'+index.get(t)+'">'+esc(t.form)+'</button> <small>'+
        esc(said(t.parent&&inside.has(t.parent)?(roles[t.rel]||t.rel):'main word of the sentence',(classes[t.pos]||t.pos).toLowerCase()))+'</small>'+
        (kids.length?'<ul>'+kids.map(branch).join('')+'</ul>':'')+'</li>';
    };
    return '<ul class="outline">'+tokens.filter(t=>!t.parent||!inside.has(t.parent)).map(branch).join('')+'</ul>';
  }
  // The ways on from one word. Each is a search the reader could have typed; the query is shown, so that it can be learned.
  function ways(t){
    const lemma=t.lemma.toLowerCase(),form=t.form.toLowerCase(),list=[
      ['Every form of “'+lemma+'”','lemma:'+lemma],
      ['Only the form “'+form+'”','form:'+form],
      ['“'+lemma+'” in this part: '+(roles[t.rel]||t.rel),'lemma:'+lemma+' rel:'+t.rel]];
    if(t.parent)list.push(['“'+lemma+'” under “'+t.parent.lemma.toLowerCase()+'”, as here','lemma:'+lemma+' rel:'+t.rel+' head(lemma:'+t.parent.lemma.toLowerCase()+')']);
    if(t.parent)list.push(['Whatever stands in this place under “'+t.parent.lemma.toLowerCase()+'”','rel:'+t.rel+' head(lemma:'+t.parent.lemma.toLowerCase()+')','Lemmas']);
    return list;
  }
  function show(root,tokens,{hit=null,related=new Set()}={}){
    const order=Object.keys(classes),legend=[...new Set(tokens.map(t=>t.pos))].filter(p=>p!=='PUNCT').sort((a,b)=>order.indexOf(a)-order.indexOf(b)).map(p=>'<span class="word pos-'+esc(p)+'">'+esc(classes[p]||p)+'</span>').join(' ');
    root.innerHTML='<div class="arcs-tools" role="group" aria-label="How to draw the sentence"><button data-view="arcs" aria-pressed="true">Diagram</button><button data-view="outline" aria-pressed="false">Outline</button>'+
      '<span class="legend">'+legend+'</span></div><div class="arcs-scroll">'+diagram(tokens,hit,related)+'</div><div class="arcs-outline" hidden>'+outline(tokens,hit,related)+'</div>'+
      '<p class="note">An arrow runs from a word to the word that depends on it, with the name of the link. Select a word for searches that start from it. The links come from a parser and from later corrections; any of them can be wrong, and their accuracy on this text has not been measured.</p><div class="ways" hidden></div>';
    const scroll=root.querySelector('.arcs-scroll'),mine=root.querySelector('.word.found');
    if(mine&&scroll.scrollWidth>scroll.clientWidth){const b=mine.getBBox?.();if(b)scroll.scrollLeft=Math.max(0,b.x-scroll.clientWidth/2)}
    const pick=el=>{
      const t=tokens[+el.dataset.i],box=root.querySelector('.ways');
      for(const w of root.querySelectorAll('.word.picked'))w.classList.remove('picked');
      for(const w of root.querySelectorAll('.word[data-i="'+el.dataset.i+'"]'))w.classList.add('picked');
      for(const a of root.querySelectorAll('.arc'))a.classList.toggle('near',a.dataset.to===el.dataset.i||tokens[+a.dataset.to]?.parent===t);
      box.hidden=false;
      box.innerHTML='<strong>'+esc(t.form)+'</strong> <small>'+esc((classes[t.pos]||t.pos).toLowerCase())+' · dictionary form '+esc(t.lemma.toLowerCase())+' · '+esc(roles[t.rel]||t.rel)+(t.parent?' of “'+esc(t.parent.form)+'”':'')+'</small><div class="rows">'+
        ways(t).map(([label,q,view],i)=>'<button class="row" data-way="'+i+'"><span class="name">'+esc(label)+'</span><code>'+esc(q)+'</code></button>').join('')+
        (mark?'<button class="row" data-mark="1"><span class="name">Use this word in “sentences built like this”</span></button>':'')+'</div>';
      box.onclick=e=>{
        const b=e.target.closest('button');if(!b)return;
        if(b.dataset.mark)return mark(t);
        const [,q,view]=ways(t)[+b.dataset.way];run(q,view);
      };
    };
    root.onclick=e=>{
      const v=e.target.closest('[data-view]');
      if(v){
        const arcs=v.dataset.view==='arcs';
        root.querySelector('.arcs-scroll').hidden=!arcs;root.querySelector('.arcs-outline').hidden=arcs;
        for(const b of root.querySelectorAll('[data-view]'))b.setAttribute('aria-pressed',String(b===v));
        return;
      }
      const w=e.target.closest('.word[data-i]');if(w)pick(w);
    };
    root.onkeydown=e=>{if((e.key==='Enter'||e.key===' ')&&e.target.matches?.('g.word')){e.preventDefault();pick(e.target)}};
  }
  return {show,levels,classes};
}
if(typeof module!=='undefined')module.exports=makeArcs;
