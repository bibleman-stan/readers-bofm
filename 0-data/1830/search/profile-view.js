'use strict';
// Profile routes keep the original search and scope, including on reload.
function makeProfileView({root,esc,fmt,base}){
  const P=GrammarProfile,limit=30;
  let source,model,exportRows,viewLink;
  const names=P.labels;
  const href=(key=[],unit='',p=0)=>base()+'&'+new URLSearchParams({profile:JSON.stringify(key),unit,p});
  const link=(title,key,unit='',page=0)=>'<a href="'+esc(href(key,unit,page))+'">'+title+'</a>';
  const count=(n,key,unit)=>n?link(fmt(n),key,unit):'<span>0</span>';
  const note='<small>Only direct dependents count. Coordinated words and predicates inherit no links. Which, whom and that stand for themselves. Direct speech attached by parataxis is excluded. Agent labels can be mistaken.</small>';
  const heading='<div class="pr-row pr-head"><span>Relation or word</span><span>Pairs</span><span>Anchors</span></div>';
  function title(key){
    if(!key.length)return 'Grammatical profile';
    if(key[0]==='none')return 'No listed dependent';
    const [r,m,pos,k]=key;
    const tail=k?' · '+[m||(r.startsWith('obl')?'no overt marker':''),k,pos].filter(Boolean).join(' '):'';
    return names.get(r)+tail;
  }
  function tableRow(g){
    const [r,m,pos,k]=g.key;
    const label=k?[m||(r.startsWith('obl')?'(no overt marker)':''),k].filter(Boolean).join(' '):names.get(r);
    const display=esc(label)+' <small>'+esc(pos||r)+'</small>';
    return '<div class="pr-row">'+(g.pairs.length?link(display,g.key,k?'pairs':''):'<span>'+display+'</span>')+count(g.pairs.length,g.key,'pairs')+count(g.anchors.size,g.key,'anchors')+'</div>';
  }
  function line({hit,links}){
    const {v,t}=hit;
    const marks=new Map([[t,'anchor']]);
    for(const p of links){marks.set(p.d,'dependent');for(const w of p.words)marks.set(w,'marker')}
    const tokens=[...marks.keys()].sort((a,b)=>a.i-b.i);
    const first=v.words[Math.max(tokens[0].w-4,0)].start;
    const end=v.words[tokens.at(-1).w+5]?.start??v.text.length;
    let text=first?'… ':'',i=first;
    for(const u of tokens){
      text+=esc(v.text.slice(i,u.start))+'<mark class="'+marks.get(u)+'">'+esc(u.form)+'</mark>';i=u.end;
    }
    text+=esc(v.text.slice(i,end))+(end<v.text.length?' …':'');
    const ref=v.book+' '+v.ref,addr=v.book.toLowerCase().replaceAll(' ','-')+'.html#v'+v.ref.replace(':','-');
    return '<div class="pr-line"><a href="'+(location.protocol==='file:'?'https://bomreader.com/1830/':'../')+addr+'" target="_blank" rel="noopener">'+esc(ref)+' ↗</a> <small>'+esc(t.s+'.'+t.id+' → '+(links.map(p=>p.d.id).join(', ')||'—'))+'</small><p>'+text+'</p></div>';
  }
  function show(hits,params){
    if(hits!==source){source=hits;model=P.build(hits)}
    const {bins,groups,empty,pairs}=model;
    const raw=params.get('profile')||'[]',unit=params.get('unit')||'',p=Number(params.get('p')||0);
    const bin=[...bins.values()].find(g=>JSON.stringify(g.key)===raw);
    const g=bin||groups.get(raw),none=raw==='["none"]',all=raw==='[]';
    const key=g?g.key:none?['none']:[];
    const summary=!unit;
    if(!(g||all||none)||!(summary?all||bin:none?unit==='anchors':['anchors','pairs'].includes(unit))||!Number.isSafeInteger(p)||p<0){
      root.innerHTML='Unknown profile selection. '+link('Open the profile');exportRows=[];return;
    }
    viewLink=href(key,unit,p);
    const prefix=all&&summary?'':link('All relations')+(g&&!summary?' &nbsp; / &nbsp; '+link(esc(names.get(key[0])),[key[0]]):'');
    let html='<div class="pr-body">'+prefix+'<h2>'+esc(title(key))+'</h2>';
    let list,render;
    if(summary){
      const total=all?pairs.length:bin.pairs.length,distinct=all?hits.length-empty.length:bin.anchors.size;
      html+='<p>'+count(total,key,'pairs')+' pairs from '+count(distinct,key,'anchors')+' distinct anchors';
      if(all)html+=' · '+count(empty.length,['none'],'anchors')+' hits with no listed dependent';
      html+='</p>'+note;
      list=all?[...bins.values()]:[...groups.values()].filter(x=>x.key[0]===key[0]).sort((a,b)=>b.pairs.length-a.pairs.length||a.key.join(' ').localeCompare(b.key.join(' '),'en'));
      html+='<p>Choose a relation to see its words or a count to see its lines.</p>'+heading;
      render=tableRow;
      exportRows=()=>[['Relation','Marker','POS','Key','Pairs','Distinct anchors'],...list.map(x=>[...x.key,...Array(4-x.key.length).fill(''),x.pairs.length,x.anchors.size]),...(all?[['none','','','',0,empty.length]]:[])];
    }else{
      list=none?empty.map(hit=>({hit,links:[]})):P.evidence(g||model,unit);
      html+='<p>'+fmt(list.length)+' '+unit+' · <mark>Anchor</mark> <mark class="dependent">Dependent</mark> <mark class="marker">Marker</mark></p>';
      render=line;
      exportRows=()=>[['Book','Verse','Sentence','Anchor ID','Dependent IDs','Relations','Markers','POS','Keys','Marker IDs','Verse text'],...list.map(({hit,links})=>[
        ...P.id(hit),links.map(x=>x.d.id).join('|'),...[0,1,2,3].map(j=>links.map(x=>x.key[j]).join('|')),
        links.map(x=>x.words.map(u=>u.id).join(',')).join('|'),hit.v.text])];
    }
    const start=p*limit;
    if(start>=list.length&&p){root.innerHTML='Page outside the results. '+link('Open the profile');exportRows=[];return}
    html+=list.slice(start,start+limit).map(render).join('');
    if(list.length>limit)html+='<div class="pager">'+(p?link('‹ Previous',key,unit,p-1):'')+' '+fmt(start+1)+'–'+fmt(Math.min(start+limit,list.length))+' of '+fmt(list.length)+' '+(start+limit<list.length?link('Next ›',key,unit,p+1):'')+'</div>';
    root.innerHTML=html+'</div>';
  }
  return {show,href,table:()=>typeof exportRows==='function'?exportRows().map((r,i)=>[...r,i?viewLink:'Profile link']):[['Unavailable']],reset(){model=source=exportRows=null;root.replaceChildren()}};
}
