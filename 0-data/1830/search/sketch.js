'use strict';
// Two words by the company they keep in the tree (F210). ClAM, 2026-12-30.
// For each kind of link (subject, object, phrase ...) it lists the words found under each of the two searches,
// side by side. The comparison is the "sketch difference" of Kilgarriff-2004, p.112; that paper gives no formula
// for it, so what is listed and in what order is our own step, and the page says so.
// The links under a hit are counted by GrammarProfile.build, as in the Profile view; the word above a hit is counted here.
// The page gives lines(hits, label, which) with which = 'a' or 'b'.
const makeSketch=(()=>{
  const least=2,most=8;                    // a word is listed when the two searches have it at least twice together
  // What the page shows of one list: all of a short one; of a longer one up to four that lean to the first search
  // (from the top) and up to four that lean to the second (from the bottom). A word found evenly is never among them.
  function shown(rows){
    if(rows.length<=most)return rows;
    const first=rows.filter(r=>r.ra>r.rb).slice(0,most/2),second=rows.filter(r=>r.ra<r.rb).slice(-most/2);
    return [...first,...second];
  }
  function side(hits){
    const model=GrammarProfile.build(hits),slots=new Map();
    const put=(slot,key,label,hit)=>{
      let s=slots.get(slot);if(!s)slots.set(slot,s=new Map());
      let g=s.get(key);if(!g)s.set(key,g={label,hits:new Set()});
      g.hits.add(hit);
    };
    for(const g of model.groups.values()){
      const [rel,marker,pos,lemma]=g.key;
      for(const hit of g.anchors)put(rel,JSON.stringify([marker,lemma]),(marker?marker+' ':'')+lemma,hit);
    }
    for(const hit of hits){
      const p=hit.t.parent;
      if(p&&p.lemma&&p.lemma!=='_')put('^'+hit.t.rel,p.lemma.toLowerCase(),p.lemma.toLowerCase(),hit);
    }
    return slots;
  }
  function counts({a,b}){
    const A=side(a.hits),B=side(b.hits),na=a.hits.length,nb=b.hits.length,slots=[];
    for(const slot of new Set([...A.keys(),...B.keys()])){
      const x=A.get(slot)||new Map(),y=B.get(slot)||new Map(),rows=[];
      for(const key of new Set([...x.keys(),...y.keys()])){
        const ha=x.get(key)?.hits||new Set(),hb=y.get(key)?.hits||new Set();
        if(ha.size+hb.size<least)continue;
        rows.push({key,label:(x.get(key)||y.get(key)).label,a:[...ha],b:[...hb],ra:na?100*ha.size/na:0,rb:nb?100*hb.size/nb:0});
      }
      if(!rows.length)continue;
      // Order: by the difference of the two shares, from the words that lean most to the first search down to those
      // that lean most to the second; ties by the count. Of a longer list the page shows, at each end, up to four
      // words that really lean to that side (shown(), below); nothing is filled up from the middle.
      rows.sort((p,q)=>(q.ra-q.rb)-(p.ra-p.rb)||q.a.length+q.b.length-p.a.length-p.b.length||p.label.localeCompare(q.label,'en'));
      const total=rows.reduce((n,r)=>n+r.a.length+r.b.length,0);
      slots.push({slot,rows,total,more:rows.length-shown(rows).length});
    }
    slots.sort((p,q)=>q.total-p.total);
    return {a,b,na,nb,slots};
  }
  function make({root,esc,fmt,lines,roles=typeof makeOverview==='undefined'?{}:makeOverview.roles}){
    let state=null;
    const name=slot=>slot[0]==='^'?'Depends on these, '+(roles[slot.slice(1)]||slot.slice(1)):({nsubj:'Its subjects','nsubj:pass':'Its subjects when passive',obj:'Its objects',iobj:'Its indirect objects',
      ccomp:'Clauses as its object',xcomp:'Open clauses under it',obl:'Phrases beside it','obl:unmarked':'Bare phrases beside it','obl:agent':'Doers named beside it',advmod:'Its adverbs'}[slot]||slot);
    const label=slot=>slot.replace('^','');
    function draw(s){
      const A=esc(s.a.query),B=esc(s.b.query);
      const key='<p class="vs-key"><span class="swatch a"></span><code>'+A+'</code> '+fmt(s.na)+' <span class="swatch b"></span><code>'+B+'</code> '+fmt(s.nb)+'</p>';
      if(!s.na||!s.nb){root.innerHTML=key+'<p class="note">Both searches must find something to be compared.</p>';return}
      const cards=s.slots.map((slot,i)=>{
        const rows=shown(slot.rows),max=Math.max(...rows.map(r=>Math.max(r.ra,r.rb)));
        const half=(r,which,n,rate)=>'<button class="sk-half '+which+'" data-slot="'+i+'" data-key="'+esc(r.key)+'" data-which="'+which+'"'+(n?'':' disabled')+' aria-label="'+esc(n+' of '+s[which].query+' with '+r.label)+'">'+
          '<span class="num">'+(n?fmt(n):'')+'</span><span class="sk-track"><span style="width:'+(max?rate/max*100:0).toFixed(1)+'%"></span></span></button>';
        return '<section class="card"><h3>'+esc(name(slot.slot))+' <small>['+esc(label(slot.slot))+']</small></h3><div class="sk-rows">'+
          rows.map(r=>'<div class="sk-row">'+half(r,'a',r.a.length,r.ra)+'<span class="name">'+esc(r.label)+'</span>'+half(r,'b',r.b.length,r.rb)+'</div>').join('')+
          '</div>'+(slot.more?'<p class="note">and '+fmt(slot.more)+' more.</p>':'')+'</section>';
      }).join('');
      root.innerHTML=key+'<p class="lead">The company each keeps in the tree, side by side.</p>'+
        '<p class="second">Bars to the left belong to <code>'+A+'</code>, to the right to <code>'+B+'</code>. A bar’s length is the share of that search’s hits that have the word in that place, so that a rare and a common word can be compared; the number is the count. Select a bar to read its lines.</p>'+
        (cards?'<div class="glance">'+cards+'</div>':'<p class="note">No word stands in the same place under both at least '+least+' times.</p>')+
        '<p class="note foot">The side-by-side comparison follows Kilgarriff, Rychlý, Smrž and Tugwell 2004, p.112, who give no formula for it and compare by salience. Ours: the share of each search’s hits; a word is listed when the two searches have it in that place at least '+least+' times together; the order is by the difference of the two shares, ties by count, and of a longer list, up to four that lean most to each side are shown. Only direct links in the tree count, as in the Profile view; a pronoun or a shared subject is not traced to its noun. A parsing error is counted like any other link, and accuracy of the trees on this text has not been measured.</p>';
    }
    root.addEventListener('click',e=>{
      const b=e.target.closest?.('.sk-half');if(!b||!state)return;
      const slot=state.slots[+b.dataset.slot],r=slot.rows.find(x=>x.key===b.dataset.key),which=b.dataset.which;
      if(r&&r[which].length)lines(r[which],state[which].query+' · '+name(slot.slot)+' · '+r.label,which);
    });
    return {
      show(input){state=counts(input);draw(state);return state},
      reset(){state=null;root.replaceChildren()},
      figures:()=>state&&state.slots.map(s=>[s.slot,shown(s.rows).map(r=>[r.label,r.a.length,r.b.length])])
    };
  }
  return Object.assign(make,{counts,shown});
})();
if(typeof module!=='undefined')module.exports=makeSketch;
