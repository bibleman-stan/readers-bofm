'use strict';
// Grammar profile, definition 262ae29. No inference beyond the sentence's direct edges.
const GrammarProfile=(()=>{
  const labels=new Map([
    ['nsubj','Nominal subject'],['nsubj:pass','Passive subject · acted on'],
    ['obj','Direct object'],['iobj','Indirect object'],
    ['ccomp','Clause as object'],['xcomp','Open clause'],
    ['obl','Oblique'],['obl:unmarked','Unmarked oblique'],
    ['obl:agent','Agent label · check in context'],['advmod','Adverbial modifier']
  ]);
  const fold=x=>x.toLowerCase().replace(/[‘’]/g,"'");
  function pair(hit,d){
    const markers=new Set();
    if(d.rel.startsWith('obl'))for(const c of d.kids)if(c.rel==='case'){
      markers.add(c);
      for(const f of c.kids)if(f.rel==='fixed')markers.add(f);
    }
    const words=[...markers].sort((a,b)=>a.id-b.id);
    const marker=words.map(x=>fold(x.form)).join(' ');
    const form=fold(d.form),lemma=!d.lemma||d.lemma==='_'||['that','which','whom'].includes(form)?form:fold(d.lemma);
    return {hit,d,words,key:[d.rel,marker,d.pos,lemma]};
  }
  function group(key){return {key,pairs:[],anchors:new Set()}}
  function build(hits){
    const bins=new Map([...labels.keys()].map(k=>[k,group([k])])),groups=new Map(),empty=[],pairs=[];
    for(const hit of hits){
      const before=pairs.length;
      for(const d of hit.t.kids){
        const bin=bins.get(d.rel);if(!bin)continue;
        const p=pair(hit,d),k=JSON.stringify(p.key);
        if(!groups.has(k))groups.set(k,group(p.key));
        pairs.push(p);
        for(const g of [bin,groups.get(k)]){g.pairs.push(p);g.anchors.add(hit)}
      }
      if(pairs.length===before)empty.push(hit);
    }
    return {bins,groups,empty,pairs};
  }
  function evidence(group,unit){
    if(unit==='pairs')return group.pairs.map(p=>({hit:p.hit,links:[p]}));
    const byHit=new Map();
    for(const p of group.pairs){
      if(!byHit.has(p.hit))byHit.set(p.hit,[]);
      byHit.get(p.hit).push(p);
    }
    return Array.from(byHit,([hit,links])=>({hit,links}));
  }
  const id=h=>[h.v.book,h.v.ref,h.t.s,h.t.id];
  return {build,labels,evidence,id};
})();
if(typeof module!=='undefined')module.exports=GrammarProfile;
