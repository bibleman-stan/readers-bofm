'use strict';
const $=id=>document.getElementById(id), esc=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;'),
 fmt=x=>x.toLocaleString('en-US'),opt=(v,k=v)=>'<option value="'+esc(v)+'">'+esc(k)+'</option>';
const local=location.protocol==='file:',base=local?'https://bomreader.com/analysis/':'../';
$('analysis-home').href=base;
if(local)for(const link of document.querySelectorAll('.home-link'))link.href='https://bomreader.com/';
for(const x of document.querySelectorAll('[data-name]'))x.textContent=catalog[x.dataset.name];
$('edition').textContent=catalog.tf?'Private study · UD + Text-Fabric':'1830 edition · Universal Dependencies';
const note=catalog.tf?'Morphology comes from corrected Text-Fabric nodes. Try tense:Past, number:Plur or person:3. Tokens without that feature cannot satisfy a positive test.':'The public parse has no number, person or tense fields. Forms such as they, we and ye are only a proxy for plural subjects.';
$('book').innerHTML+=catalog.files.map(([book])=>opt(book)).join('');
$('near-distance').innerHTML=Array.from({length:10},(_,i)=>opt(String(i+1))).join('');
$('near-distance').value='5';
$('q').addEventListener('input',()=>$('op-help').textContent='');
$('operators').onclick=e=>{
  const button=e.target.closest('button');if(!button)return;
  const q=$('q'),s=q.value,op=button.textContent;
  let a=q.selectionStart,b=q.selectionEnd,insert,back=0,hint='';
  q.focus();
  if(op==='( )'||op==='" "'){
    insert=op[0]+s.slice(a,b)+op[2];back=a===b?1:0;
  }else if(op==='Any form'){
    if(a===b){
      while(a>0&&!/[\s()"]/.test(s[a-1]))a--;
      while(b<s.length&&!/[\s()"]/.test(s[b]))b++;
    }
    const word=s.slice(a,b).replace(/^lemma:/,'');
    if(word&&!/^[\p{L}\p{N}’'-]+$/u.test(word)){
      $('op-help').textContent='Select one dictionary word, such as smite.';return;
    }
    insert='lemma:'+word;
    hint='Use the dictionary form, such as smite for smote or smitten.';
  }else{
    const name=op==='NEAR'?'NEAR'+$('near-distance').value:op;
    if(/\s/.test(s[b]||''))b++;
    insert=(a&&!/\s/.test(s[a-1])?' ':'')+name+' ';
  }
  if(s.length+insert.length-(b-a)>q.maxLength){$('op-help').textContent='The search can contain up to 500 characters.';return}
  q.setRangeText(insert,a,b,'end');
  const caret=a+insert.length-back;
  q.setSelectionRange(caret,caret);
  q.dispatchEvent(new Event('input',{bubbles:true}));
  $('op-help').textContent=hint;
};
for(const [title,items] of guide){
  const box=document.createElement('section'),h=document.createElement('h3');h.textContent=title;box.append(h);
  for(const [what,why,limit,queries] of items){
    const row=document.createElement('div');row.className='ask';
    row.innerHTML='<div><strong>'+esc(what)+'</strong><small>'+esc(why)+'</small>'+(limit?'<small><em>Keep in mind:</em> '+esc(limit)+'</small>':'')+'</div><div class="tries">'+queries.map(([q,view])=>'<button data-view="'+(view||'')+'" data-q="'+esc(q)+'"><code>'+esc(q)+'</code>'+(view?' <span>'+view+'</span>':'')+'</button>').join('')+'</div>';
    box.append(row);
  }
  $('samples').append(box);
}
$('samples').onclick=e=>{const b=e.target.closest('button');if(b)follow(b.dataset.q,$('book').value,true,b.dataset.view)};
$('examples').onclick=()=>{$('start').hidden=!$('start').hidden;$('examples').setAttribute('aria-expanded',String(!$('start').hidden));if(!$('start').hidden)$('start').scrollIntoView({block:'nearest'})};
const choices={
 pos:['VERB','NOUN','PROPN','PRON','AUX','ADJ','ADV','ADP','INTJ','SCONJ','CCONJ','DET','PART','NUM'],
 rel:['nsubj|nsubj:pass','obj','iobj','nsubj','nsubj:pass','obl:agent','aux','aux:pass','mark','advcl','conj','case','root','acl:relcl'],
 number:['Plur','Sing'],tense:['Past','Pres'],person:['1','2','3'],voice:['Pass','Act'],verbform:['Fin','Inf','Part','Ger']
};
const relations={'':'Target word',near:'Either side',left:'To the left',right:'To the right',child:'Has dependent',head:'Depends on',headAfter:'Head comes later',headBefore:'Head comes first',childBefore:'Earlier dependent',childAfter:'Later dependent'};
const tags={ADJ:'Adjective',ADV:'Adverb',NOUN:'Noun',PROPN:'Proper noun',VERB:'Verb',AUX:'Auxiliary',PRON:'Pronoun',ADP:'Adposition',CCONJ:'Coordinating conjunction',SCONJ:'Subordinating conjunction',DET:'Determiner',INTJ:'Interjection',NUM:'Numeral',PART:'Particle'};
const fields={printed:'Printed word',form:'Token form',lemma:'Lemma',pos:'Part of speech',rel:'Dependency'};
if(catalog.tf)Object.assign(fields,{number:'Number',person:'Person',tense:'Tense',voice:'Voice',verbform:'Verb form',mood:'Mood',case:'Case'});
const options=obj=>Object.entries(obj).map(([v,k])=>opt(v,k)).join('');
let serial=0;
function add(relation='',kind='printed',value=''){
  const div=document.createElement('div'),id='choices'+serial++;
  div.className='rule';
  div.innerHTML='<select aria-label="Relationship">'+options(relations)+'</select><select aria-label="Field">'+options(fields)+'</select><select aria-label="Match"><option value="">matches</option><option value="!">excludes</option></select><input placeholder="Value or pattern" list="'+id+'" aria-label="Value"><datalist id="'+id+'"></datalist><button aria-label="Delete condition">×</button>';
  $('rules').append(div);
  const [op,field,,input,list,remove]=div.children;
  const distance=document.createElement('select');
  distance.setAttribute('aria-label','Maximum distance in printed words');
  distance.innerHTML=Array.from({length:50},(_,i)=>opt(i+1,'Within '+(i+1)+(i?' words':' word'))).join('');
  distance.value='5';
  op.after(distance);
  op.onchange=()=>{distance.hidden=!['near','left','right'].includes(op.value)};
  op.value=relation;op.onchange();
  const tag=document.createElement('select');
  tag.setAttribute('aria-label','Part of speech');
  tag.innerHTML=opt('','Choose a class')+Object.entries(tags).map(([k,v])=>opt(k,v+' ('+k+')')).join('')+opt('custom','Other or multiple tags');
  tag.onchange=()=>{input.hidden=tag.value!=='custom';if(!input.hidden)input.focus()};
  input.before(tag);
  if(div.previousElementSibling)div.firstElementChild.insertAdjacentHTML('beforeend',opt('same','Same related word'));
  field.onchange=()=>{
    input.value='';list.innerHTML=(choices[field.value]||[]).map(x=>opt(x)).join('');
    tag.value='';tag.hidden=field.value!=='pos';input.hidden=!tag.hidden;
  };
  field.value=kind;field.onchange();
  if(kind==='pos')tag.value=value;else input.value=value;
  remove.onclick=()=>div.remove();
}
add();$('add').onclick=()=>add();$('clear').onclick=()=>{$('rules').replaceChildren();add()};
$('proximity').onclick=()=>{
  $('rules').replaceChildren();add('','printed','commanded');add('near','pos','ADJ');
  $('rules').querySelector('input').focus();
};
function panel(id){
  for(const [p,b] of [['builder','build']]){
    $(p).hidden=p!==id;$(b).setAttribute('aria-expanded',String(p===id));
  }
}
$('build').onclick=()=>panel($('builder').hidden?'builder':'');

$('apply').onclick=()=>{
  const terms=[];
  for(const row of $('rules').children){
    const [op,distance,f,neg,tag,input]=row.children;
    const val=input.hidden?tag:input,x=val.value.trim();
    const relation=op.value+(distance.hidden?'':distance.value);
    if(!x||/[\s()]/.test(x)){val.focus();$('status').textContent='Each row needs one value. Separate alternatives with |.';return}
    const term=f.value+':'+x;
    if(op.value==='same'){
      if(!terms.at(-1)?.endsWith(')')){$('status').textContent='Choose a related word on the preceding row first.';return}
      terms[terms.length-1]=terms.at(-1).slice(0,-1)+' '+neg.value+term+')';
    }else terms.push(neg.value+(relation?relation+'('+term+')':term));
  }
  if(!terms.length){add();return}
  follow(terms.join(' '));
};
const cache=new Map(),pending=new Map();
async function SearchBook(i,payload){
  const [resolve,reject]=pending.get(i);
  try{
    const bin=Uint8Array.from(atob(payload),x=>x.charCodeAt(0));
    const stream=new Blob([bin]).stream().pipeThrough(new DecompressionStream('gzip'));
    resolve(Concordance.unpack(catalog.files[i][0],await new Response(stream).json()));
  }catch(e){reject(e)}
  finally{pending.delete(i)}
}
function load(i){
  if(!cache.has(i))cache.set(i,new Promise((resolve,reject)=>{
    pending.set(i,[resolve,reject]);
    const s=document.createElement('script');s.src=catalog.files[i][1];
    s.onerror=()=>{pending.delete(i);reject(Error('Could not load '+catalog.files[i][0]+'. Check the book files.'))};
    document.head.append(s);
  }).catch(e=>{cache.delete(i);throw e}));
  return cache.get(i);
}
let rev=0,active='',scope='',hits=[],books,rows=[],tab='Concordance',page=0;
let nearby=null,boundary=null;
$('boundary').onclick=()=>follow(boundary.plain+(boundary.across?'':' ACROSS VERSES'),scope,true,
  tab===treeTab?treeTab:'','',tab===treeTab?wordTreeView?.figures():null);
const comparison='Compare books';
const glance='At a glance',versus='A or B?',sketch='Compare grammar';
const treeTab='Word tree';
const charts=new Map([[glance,'overview'],[treeTab,'wordtree'],[versus,'versus'],[sketch,'sketch']]);
const extraCharts=new Map();
charts.set('On one map','map');
let mapView;
extraCharts.set('map',async ticket=>{
  await script('map');
  if(ticket!==chartRev)return;
  mapView??=makeMap({root:$('map'),esc,fmt,find:q=>Concordance.windows(selected,q,catalog.tf).hits,
    lines:(list,label)=>supportingLines(list,label,'map')});
  const separate=/^[\p{L}’'-]+(?: AND [\p{L}’'-]+){1,2}$/u.test(active)&&Concordance.combined(active);
  const [query,...others]=separate?active.split(' AND '):[active];
  await mapView.show({verses:selected,query,scope,others,hits:separate?Concordance.run(selected,query,catalog.tf).hits:hits});
  if(ticket===chartRev)$('visual-status').textContent=separate?'Each row counts its word independently, including verses without the other words.':'';
});
let wordTreeView;
function saveTreeControls(){
  const hash=chartHash(treeTab,'',wordTreeView.figures());
  $('repeat').href=hash;
  history.replaceState(history.state,'',hash);
}
extraCharts.set('wordtree',async ticket=>{
  await script('wordtree');
  if(ticket!==chartRev)return;
  const root=$('wordtree');
  if(!wordTreeView){
    wordTreeView=makeWordTree({root,esc,fmt,lines:supportingLines});
    root.addEventListener('change',e=>{if(e.target.closest('[data-set]'))saveTreeControls()});
    root.addEventListener('click',e=>{if(e.target.closest('[data-side]'))saveTreeControls()});
  }
  const p=new URLSearchParams(location.hash.slice(1));
  wordTreeView.show({verses:selected,hits,query:active,scope,at:boundary?.across?boundary.at:null,
    side:p.get('side')??undefined,depth:p.has('depth')?Number(p.get('depth')):undefined,
    least:p.has('least')?Number(p.get('least')):undefined});
  $('repeat').href=location.hash;
  $('visual-status').textContent='';
  $('csv').disabled=$('export').disabled=false;
});
charts.set('Words like it','alike');
const alikeRoot=document.createElement('div');
alikeRoot.id='alike';alikeRoot.hidden=true;$('back-chart').before(alikeRoot);
let alikeView,allVerses;
async function wholeText(){
  if(!allVerses){
    const parts=await Promise.all(catalog.files.map((_,i)=>load(i)));
    allVerses??=parts.flat();
  }
  return allVerses;
}
extraCharts.set('alike',async ticket=>{
  alikeView?.reset();
  $('visual-status').textContent='Checking the selected word…';
  await Promise.all([script('alike'),script('overview')]);
  if(ticket!==chartRev)return;
  const who=makeAlike.subject(hits);
  if(!who||who.share<=.5){
    $('visual-status').textContent='Choose one noun, name, verb, adjective or adverb. Its dictionary form and word class must account for more than half the hits.';
    return;
  }
  $('visual-status').textContent='Loading all 15 books for comparison…';
  await wholeText();
  if(ticket!==chartRev)return;
  const run=q=>follow(q,'');
  alikeView??=makeAlike({root:alikeRoot,esc,fmt,run,compare:async(a,b)=>{
    const next=rev+1;
    await run(a);
    if(next===rev&&!$('results').hidden){
      visitChart(sketch,b);
      $('tabs').querySelector('[aria-pressed="true"]').focus();
    }
  }});
  alikeView.show({verses:allVerses,hits});
  $('visual-status').textContent='The search in '+(scope||'all books')+' selects the word. Similarity, counts and following links use all 15 books. Similar usage can include opposites.';
});
const tabs=['Concordance','Forms','Lemmas','Books','Profile',...charts.keys(),'Neighbors','Word groups',comparison,'Matching words'],size=40;
const visualTab=()=>charts.has(tab);
const scripts=new Map();
function script(name){
  if(!scripts.has(name))scripts.set(name,new Promise((resolve,reject)=>{
    const el=document.createElement('script');el.src=name+'.js';
    el.onload=()=>resolve();
    el.onerror=()=>{scripts.delete(name);el.remove();reject(Error('Could not load '+name+'. Select the view again to retry.'))};
    document.head.append(el);
  }));
  return scripts.get(name);
}
let overviewView,versusView,sketchView,secondSearch,chartRev=0,chartLines=null,chartData=null,chartFocus=null;
function chartHash(name,against='',settings=null){
  const p=new URLSearchParams(url(active,scope).slice(1));
  p.set('view',charts.get(name));
  if(name===treeTab&&settings)for(const key of ['side','depth','least'])p.set(key,settings[key]);
  if((name===sketch||name===versus)&&against)p.set('against',against);
  return '#'+p;
}
function visitChart(name,against=''){
  const link=chartHash(name,against);
  if(link!==location.hash)history.pushState(null,'',link);
  tab=name;arrange();
}
$('versus-form').onsubmit=e=>{
  e.preventDefault();
  if($('against').value.trim())visitChart(tab,$('against').value.trim());
};
function supportingLines(list,label,side){
  if(!list?.length)return;
  chartFocus=document.activeElement;
  chartLines={label,side};rows=list;page=0;
  $('visual-status').textContent=label+' · '+fmt(rows.length)+' hits';
  if(side==='map'){
    const v=list[0].v,chapter=v.ref.split(':')[0];
    if(list.every(h=>h.v.book===v.book&&h.v.ref.split(':')[0]===chapter)){
      const button=document.createElement('button');button.textContent='Explore '+v.book+' '+chapter;
      button.onclick=()=>chapterPage(v);$('visual-status').append(' ',button);
    }
  }
  $(charts.get(tab)).hidden=$('versus-form').hidden=true;
  $('back-chart').hidden=$('list').hidden=$('prev').parentElement.hidden=false;
  draw();$('back-chart').focus();
}
$('back-chart').onclick=()=>{
  chartLines=null;rows=[];legend.replaceChildren();explanation=null;$('list').replaceChildren();
  $('back-chart').hidden=$('list').hidden=$('prev').parentElement.hidden=true;
  $(charts.get(tab)).hidden=false;$('versus-form').hidden=tab!==versus&&tab!==sketch;
  $('visual-status').textContent='';
  (chartFocus?.isConnected&&chartFocus.closest('#visual')?chartFocus:$('tabs').querySelector('[aria-pressed="true"]')).focus();
  rememberView();
};
async function drawChart(ticket){
  const first=tab===glance,name=charts.get(tab),root=$(name);
  const other=new URLSearchParams(location.hash.slice(1)).get('against')||'';
  $('first-query').textContent=active;$('against').value=other;
  $('versus-form').querySelector('small').textContent=tab===sketch
    ?'Each side uses its own hits. The chart shows up to eight words per relation. Export includes every qualifying row. A link in the tree does not establish meaning.'
    :'A place matching both searches counts on both sides. The shares do not tell us why usage differs.';
  $('versus-form').hidden=first||extraCharts.has(name);$('back-chart').hidden=true;
  for(const id of charts.values())$(id).hidden=id!==name;
  $('csv').disabled=$('export').disabled=true;
  $('list').replaceChildren();rows=[];
  $('repeat').href=chartHash(tab,other);rememberView();
  if(!first&&!other&&!extraCharts.has(name)){$('visual-status').textContent='Enter a second search to compare the two.';return}
  $('visual-status').textContent='Preparing the chart…';
  try{
    if(extraCharts.has(name)){
      await extraCharts.get(name)(ticket);
      return;
    }
    await Promise.all(tab===sketch?[script(name),script('overview')]:[script(name)]);
    if(ticket!==chartRev)return;
    const common={root,esc,fmt,run:(q,book=scope)=>follow(q,book),lines:supportingLines};
    if(first){
      overviewView??=makeOverview({...common,narrow:condition=>follow(Concordance.narrow(active,condition),scope)});
      chartData=overviewView.show({verses:selected,hits,query:active,scope});
    }else{
      if(other.length>500)throw Error('The second query is too long.');
      if(secondSearch?.query!==other){
        const b=Concordance.windows(selected,other,catalog.tf);
        secondSearch={query:other,hits:b.hits,boundary:b.boundary};
      }
      const view=tab===sketch?(sketchView??=makeSketch(common)):(versusView??=makeVersus(common));
      chartData=view.show({verses:selected,scope,a:{query:active,hits},b:secondSearch});
      if(tab===sketch&&(!chartData.na||!chartData.nb)){$('visual-status').textContent='';return}
    }
    $('csv').disabled=$('export').disabled=false;
    $('visual-status').textContent='';
  }catch(e){if(ticket===chartRev)$('visual-status').textContent=e.message}
}
const profile=makeProfileView({root:$('profile'),esc,fmt,base:()=>url(active,scope)});
const spelling=makeForms({root:$('spelling'),esc,fmt,run:q=>follow(q,scope)});
const lessons=makeSteps({root:$('walk-content'),esc,fmt,
  find:async q=>Concordance.windows(await wholeText(),q,catalog.tf),
  parts:q=>Concordance.explainer(q,catalog.tf)?.labels||[],
  open:({query,view})=>follow(query,'',true,view)});
function walk(show){
  $('learn').setAttribute('aria-expanded',String(show));$('walk').hidden=!show;
  if(show)lessons.show();else lessons.reset();
}
$('learn').onclick=()=>walk($('walk').hidden);
const corrections=makeNear({root:$('spelling-hints'),esc,fmt,open:({query,all})=>follow(query,all?'':scope)});
function clearSuggestions(){
  corrections.reset();$('try-recall').hidden=true;
}
const relatedWords=makeRelated({root:$('related-words'),esc,fmt,run:q=>follow(q,scope),
  data:async()=>{await script('related-data');return RelatedData}});
let selected=[],frequencies=null;
const folded=x=>x.toLowerCase().replace(/[‘’]/g,"'");
$('tabs').innerHTML=tabs.map(x=>'<button>'+x+'</button>').join('');
function hideResults(hidden){
  $('results').hidden=$('jump-results').hidden=hidden;
  if(hidden){spelling.reset();relatedWords.reset()}
}
$('jump-results').onclick=()=>$('tabs').querySelector('[aria-pressed="true"]').focus();
for(const b of $('tabs').children)b.onclick=()=>{
  if(charts.has(b.textContent))return visitChart(b.textContent,$('against').value.trim());
  if(visualTab()&&b.textContent!=='Profile')history.pushState(null,'',url(active,scope));
  if(b.textContent===comparison){
    if(scope)return follow(active,'',true,comparison);
    if(tab==='Profile')history.pushState(null,'',url(active,scope));
    tab=comparison;arrange();return;
  }
  if(b.textContent==='Profile'){location.hash=profile.href();return}
  if(tab==='Profile'||tab===comparison)history.pushState(null,'',url(active,scope));
  tab=b.textContent;arrange();
};
const mode=catalog.tf?'tf':'ud',edition=catalog.parse.slice(0,8);
function url(q,book){return '#'+new URLSearchParams({q,book,edition,mode})}
// A search started from a button that disappears with it: go to the results, or back to the query if there are none.
async function follow(...args){
  const ticket=rev+1;
  await search(...args);
  if(rev!==ticket)return;
  if($('results').hidden)return $('q').focus();
  $('status').scrollIntoView({block:'start'});
  $('tabs').querySelector('[aria-pressed="true"]').focus({preventScroll:true});
}
async function search(q,book=$('book').value,record=true,view='',against='',treeSettings=null){
  clearSuggestions();walk(false);
  $('op-help').textContent='';
  const ticket=++rev;
  if(record)$('older').hidden=true;
  comparisonData=null;detail=null;
  profile.reset();chartRev++;overviewView?.reset();versusView?.reset();sketchView?.reset();secondSearch=chartData=chartLines=chartFocus=null;$('against').value='';
  panel('');
  
  $('start').hidden=true;$('examples').setAttribute('aria-expanded','false');$('suggestions').hidden=true;$('suggestions').replaceChildren();
  $('boundary').hidden=true;$('limits').hidden=true;
  $('list').replaceChildren();hits=[];rows=[];
  $('q').value=q;$('book').value=book;hideResults(true);
  $('status').textContent='Reading the selected books…';
  try{
    if($('book').value!==book)throw Error('Unknown book.');
    Concordance.compile(q,catalog.tf);
    const data=await Promise.all(catalog.files.map(([name],i)=>!book||name===book?load(i):[]));
    if(rev!==ticket)return;
    const corpus=book?data.flat():(allVerses??=data.flat()),result=Concordance.windows(corpus,q,catalog.tf);
    boundary=result.boundary;
    selected=corpus;frequencies=null;
    $('agentNote').hidden=!/obl:agent/i.test(q);
    nearby=Concordance.matchingWords(q,result.hits,catalog.tf);
    $('tabs').lastElementChild.hidden=!nearby;
    active=q;scope=book;hits=result.hits;tab='Concordance';
    readLines(record?new URLSearchParams():new URLSearchParams(location.hash.slice(1)));
    if(hits.length){
      const input={verses:corpus,query:q,hits};
      spelling.show(input);relatedWords.show(input);
    }else if(!Concordance.combined(q)&&/^[\p{L}\p{N}’'“”"\s-]+$/u.test(q)){
      let all=corpus;
      if(book){
        try{all=await wholeText()}catch{
          all=null;
          if(ticket===rev)$('spelling-hints').textContent='Could not check spelling in the other books. Try the search again.';
        }
        if(ticket!==rev)return;
      }
      if(all)corrections.show({verses:corpus,query:q,all,scope:book});
      $('try-recall').hidden=false;
    }
    for(const item of hits.length?[]:Concordance.suggestions(corpus,q,hits)){
      const b=document.createElement('button');b.textContent=item.label+' · '+fmt(item.n);
      b.onclick=()=>follow(item.q,book);$('suggestions').append(b);$('suggestions').hidden=false;
    }
    $('repeat').href=url(q,book);$('limits').hidden=false;
    books=new Map(data.filter(x=>x.length).map(x=>[x[0].book,x.reduce((n,v)=>n+v.tokens.length,0)]));
    const unknown=new Set();
    if(catalog.tf)for(const m of q.matchAll(/\b(tense|number|person|case|voice|mood|verbform|gender|degree|prontype|polarity|definite|numtype|poss|reflex)[:=]/gi)){
      const f=m[1].toLowerCase();let count=0;
      for(const v of corpus)for(const t of v.tokens)if(!('|'+t.feat.toLowerCase()).includes('|'+f+'='))count++;
      unknown.add(fmt(count)+' tokens lack '+f);
    }
    const verseCount=new Set(hits.map(h=>h.v)).size;
    const counted=hits.length&&/^[\p{L}’'-]+(?: AND [\p{L}’'-]+)+$/u.test(q)&&Concordance.combined(q)?' for “'+esc(q.split(' AND ')[0])+'”':'';
    $('status').innerHTML='<strong>'+fmt(hits.length)+' hits'+counted+'</strong> in '+fmt(verseCount)+(verseCount===1?' verse':' verses')+' &nbsp; · &nbsp; Searched '+fmt(result.total)+' tokens in '+fmt(corpus.length)+' verses &nbsp; · &nbsp; 0 verses skipped'+(unknown.size?'<br>'+[...unknown].join(' · '):'')+(hits.length?'':'<br>Try a shorter phrase, a wildcard (*) or all books.');
    if(boundary){
      const {within,both,across}=boundary;
      $('boundary').hidden=false;
      $('boundary').textContent=across?'Limit to one verse':'Include nearby verses in the same book';
      $('status').append(' · '+fmt(within)+' within one verse · '+fmt(both)+' allowing verse crossings');
    }
    if(!record){
      const name=new URLSearchParams(location.hash.slice(1)).get('view');
      for(const [title,id] of charts)if(name===id)tab=title;
    }
    if(!record&&new URLSearchParams(location.hash.slice(1)).has('profile'))tab='Profile';
    if(!record&&new URLSearchParams(location.hash.slice(1)).has('compare'))tab=comparison;
    if(view&&view!=='Profile')tab=view;
    const address=visualTab()?chartHash(tab,against,treeSettings):url(q,book);
    if(record&&location.hash!==address){
      history.pushState(hits.length?viewState(0,'',null):null,'',address);
    }
    hideResults(!hits.length);
    if(record||!restoreView())arrange();
    if(view==='Profile'&&hits.length)location.hash=profile.href();
  }catch(e){if(ticket===rev)$('status').textContent=e.message}
}
// The whole hit: a phrase, or the longest way a combined search matches, runs to its last word.
const hitEnd=({v,t,last,display})=>last>t.w?v.words[last].end:display.end;
const hitText=h=>h.last>h.t.w?h.v.text.slice(h.t.start,hitEnd(h)):h.display.form;
const lineBoundary=()=>chartLines?.side==='map'?null:chartLines?.side==='b'?chartData.b.boundary:boundary;
function adjacent(h,offset){
  const v=h.v,w=(offset>0?h.last:h.t.w)+offset;
  return lineBoundary()?.across?lineBoundary().at(v,w):v.words[w]?{v,w,word:v.words[w]}:null;
}
const legend=document.createElement('div');
legend.id='match-key';$('list').before(legend);
let explanation=null;
function partStyle(i){
  return 'part hue'+i%4+' stroke'+(i+Math.floor(i/4))%4+(i>=4?' again':'');
}
function partLabel(i){return (i+1)+'. '+explanation.labels[i]}
function keyHTML(){
  return explanation.labels.map((label,i)=>'<span class="'+partStyle(i)+'">'+esc(partLabel(i))+'</span>').join(' ');
}
function evidenceFor(h){
  if(!explanation)return null;
  const end=hitEnd(h),marks=explanation.places(h);
  const anchor=marks.find(m=>m.start===h.t.start&&m.end===end);
  if(!anchor)return null;
  return {anchor,marks:marks.slice().sort((a,b)=>a.start-b.start||b.end-a.end)};
}
function shade(text,m,center=false){
  const tag=center?'mark':'span';
  return '<'+tag+' class="'+partStyle(m.part)+(center?' anchor':'')+'" title="'+esc(partLabel(m.part))+'">'+esc(text)+'</'+tag+'>';
}
function painted(text,from,to,marks){
  let out='',p=from;
  for(const m of marks){
    if(m.end<=p||m.start>=to)continue;
    const a=Math.max(p,m.start),b=Math.min(to,m.end);
    out+=esc(text.slice(p,a))+shade(text.slice(a,b),m);p=b;
  }
  return out+esc(text.slice(p,to));
}
function context(h,paint=null){
  const {v,t}=h,n=+$('window').value,words=v.words;
  const a=words[Math.max(0,t.w-n)].start,b=words[h.last+n+1]?.start??v.text.length;
  const parts=[v.text.slice(a,t.start),hitText(h),v.text.slice(hitEnd(h),b)];
  if(paint){
    const {anchor,marks}=paint;
    const extra=m=>shade(v.text.slice(m.start,m.end),m);
    const earlier=marks.filter(m=>m.end<=a),later=marks.filter(m=>m.start>=b);
    parts[0]=(earlier.length?earlier.map(extra).join(' … ')+' … ':'')+painted(v.text,a,t.start,marks);
    parts[1]=shade(parts[1],anchor,true);
    parts[2]=painted(v.text,hitEnd(h),b,marks)+(later.length?' … '+later.map(extra).join(' … '):'');
  }
  for(const side of [-1,1]){
    let prior=v;
    const seen=new Set();
    for(let i=1;i<=n&&lineBoundary()?.across;i++){
      const item=adjacent(h,side*i);if(!item)break;
      if(item.v===v)continue;
      seen.add(item.word);
      let text=item.word.form;
      if(paint)text=h.outside?.some(x=>x.v===item.v&&x.t.w===item.w)?shade(text,{part:1}):esc(text);
      if(side<0)parts[0]=text+' '+(prior!==item.v?'| ':'')+parts[0];
      else parts[2]+=(prior!==item.v?' | ':' ')+text;
      prior=item.v;
    }
    if(paint&&h.outside){
      const other=h.outside.filter(x=>!seen.has(x.v.words[x.t.w])&&Math.sign(selected.indexOf(x.v)-selected.indexOf(v))===side);
      if(other.length){
        const extra=other.sort((a,b)=>selected.indexOf(a.v)-selected.indexOf(b.v)||a.t.w-b.t.w).map(x=>shade(x.t.form,{part:1})).join(' … ');
        if(side<0)parts[0]=extra+' … '+parts[0];else parts[2]+=' … '+extra;
      }
    }
  }
  return parts;
}
let comparisonData,detail;
const bookNames=catalog.files.map(([name])=>name);
$('assignments').innerHTML=bookNames.map(book=>'<label>'+esc(book)+'<select aria-label="'+esc(book)+'"><option>A</option><option>B</option><option value="-">Omit</option></select></label>').join('');
const selectors=[...$('assignments').querySelectorAll('select')];
const assignment=()=>selectors.map(x=>x.value).join('');
const initial=bookNames.map((_,i)=>i===0?'A':'B').join('');
function comparisonHash(books,k,by,min){
  const p=new URLSearchParams(url(active,'').slice(1));
  p.set('compare',books);p.set('k',k);p.set('by',by);
  if(String(min)!=='1')p.set('min',min);
  return '#'+p;
}
function applyComparison(){
  const hash=comparisonHash(assignment(),$('smoothing').value,$('compare-by').value,$('minimum').value);
  if(hash!==location.hash)history.pushState(null,'',hash);
  arrange();
}
$('compare-form').onsubmit=e=>{e.preventDefault();applyComparison()};
$('swap').onclick=()=>{
  for(const s of selectors)if(s.value!=='-')s.value=s.value==='A'?'B':'A';
  applyComparison();
};
$('vocabulary').onclick=async()=>{
  const config=[assignment(),$('smoothing').value,$('compare-by').value,$('minimum').value];
  const ticket=rev+1;
  await search('printed:*','');
  if(ticket!==rev||$('results').hidden)return;
  history.replaceState(null,'',comparisonHash(...config));tab=comparison;arrange();
};
function showComparison(){
  const p=new URLSearchParams(location.hash.slice(1));
  const config=p.get('compare')??initial,k=Number(p.get('k')??100),by=p.get('by')??'form',min=Number(p.get('min')??1);
  $('minimum').value=String(min);
  selectors.forEach((s,i)=>s.value=config[i]||'-');
  $('compare-by').value=by;$('smoothing').value=String(k);
  $('compare-back').hidden=true;detail=null;comparisonData=null;
  $('repeat').href=comparisonHash(config,k,by,min);
  if(!p.has('compare'))history.replaceState(null,'',$('repeat').hash);
  try{
    if(scope)throw Error('Select all books before comparing.');
    comparisonData=Concordance.compareBooks(selected,hits,config,k,by,min);
    rows=comparisonData.rows;
    const included=rows.reduce((n,r)=>n+r.lines[0].length+r.lines[1].length,0);
    $('comparison-summary').textContent=comparisonData.groups.map(g=>g.name+' ('+fmt(g.words)+' words) '+g.books.join(', ')).join(' / ')+
      ' · k = '+k+' · '+fmt(included)+' hits in '+fmt(rows.length)+' entries · '+fmt(hits.length-included)+' hits not shown (books outside A and B or entries below the minimum).'+
      ' Minimum total hits: '+fmt(min)+'. Entries below minimum: '+fmt(comparisonData.excluded)+'.'+
      comparisonData.groups.filter(g=>g.words<10000).map(g=>' In group '+g.name+', one hit alone amounts to '+(1e6/g.words).toFixed(2)+' per million. Treat rare results with care.').join('')+
      (rows.length?' Select a count to read its lines.':'');
  }catch(e){rows=[];$('comparison-summary').textContent=e.message}
  $('csv').disabled=$('export').disabled=!rows.length;
  draw();
}
function comparisonRows(start,chunk){
  $('list').innerHTML=chunk.map(({key,score,lines,rates,books},i)=>
    '<div class="contrast"><strong>'+esc(key)+'</strong><strong>A/B '+score.toFixed(2)+'</strong>'+
    lines.map((ls,s)=>'<div><b>'+('AB'[s])+'</b> <button data-i="'+(start+i)+'" data-side="'+s+'" aria-label="'+esc(key)+' in '+('AB'[s])+', '+ls.length+' hits"'+(ls.length?'':' disabled')+'>'+fmt(ls.length)+'</button> hits · '+rates[s].toFixed(2)+'/million · '+books[s]+'/'+comparisonData.groups[s].books.length+' books</div>').join('')+'</div>'
  ).join('');
}
function backToList(){history.back()}
$('compare-back').onclick=backToList;
function comparisonTable(){
  const {groups,k,by}=comparisonData;
  return [[by,'A hits','A per million','A books with hits','B hits','B per million','B books with hits','A/B','k','A books','A words','B books','B words','Minimum total hits','Entries below minimum'],
    ...rows.map(r=>[r.key,...r.lines.flatMap((ls,i)=>[ls.length,r.rates[i],r.books[i]]),r.score,k,...groups.flatMap(g=>[g.books.join(', '),g.words]),comparisonData.min,comparisonData.excluded])];
}
let groupName;
const showingLines=()=>!!chartLines||tab==='Concordance'||(tab==='Word groups'&&!!groupName)||(tab===comparison&&!!detail);
$('length').onchange=()=>arrange();
$('all-groups').onclick=backToList;
// Keep display choices in the history entry. Shared query URLs still work
// without a session, and only opening supporting lines adds a drill-down step.
const controls=['sort','sort2','sort3','window','rank','length'];
let sampleSize=0,sampleSeed=1;
for(const id of ['sort2','sort3']){
  $(id).innerHTML=$('sort').innerHTML;
  $(id).options[0].textContent='No further sort';
}
function readLines(p){
  const keys=p.get('order')?.split(',')||[];
  if(keys.length>3||keys.some(k=>![...$('sort').options].some(o=>o.value===k&&k!=='ref')))
    throw Error('Invalid sort order in this link.');
  ['sort','sort2','sort3'].forEach((id,i)=>$(id).value=keys[i]||'ref');
  if(p.has('context')){
    if(!['2','5','10'].includes(p.get('context')))throw Error('Invalid context in this link.');
    $('window').value=p.get('context');
  }
  sampleSize=p.has('sample')?Number(p.get('sample')):0;
  sampleSeed=p.has('seed')?Number(p.get('seed')):1;
  if((p.has('sample')&&(!Number.isInteger(sampleSize)||sampleSize<1||sampleSize>1000000))||
    !Number.isInteger(sampleSeed)||sampleSeed<0||sampleSeed>4294967295)
    throw Error('Invalid sample size or seed in this link.');
  $('sample').value=sampleSize||'';$('seed').value=sampleSeed;
}
function lineKeys(){
  if($('sort').value==='ref')$('sort2').value='ref';
  if($('sort2').value==='ref')$('sort3').value='ref';
  $('sort2').disabled=$('sort').value==='ref';
  $('sort3').disabled=$('sort2').value==='ref';
  return ['sort','sort2','sort3'].map(id=>$(id).value).filter(k=>k!=='ref');
}
$('sample-form').onsubmit=e=>{
  e.preventDefault();
  sampleSize=Number($('sample').value);sampleSeed=Number($('seed').value);
  arrange();
};
$('unsample').onclick=()=>{sampleSize=0;$('sample').value='';arrange()};
function viewState(page,groupName,detail){
  const settings=Object.fromEntries(controls.map(id=>[id,$(id).value]));
  return {concordance:true,active,scope,tab,page,settings,groupName,sampleSize,sampleSeed,
    detail:tab===comparison?detail:null};
}
function rememberView(returnTo){
  if($('results').hidden||tab==='Profile')return;
  const state=viewState(page,groupName,detail);
  if(returnTo)state.returnTo=returnTo;
  if(JSON.stringify(history.state)!==JSON.stringify(state))history.replaceState(state,'');
}
function restoreView(){
  const s=history.state;
  if(!s?.concordance||s.active!==active||s.scope!==scope||!tabs.includes(s.tab))return false;
  if(s.tab==='Matching words'&&!nearby)return false;
  for(const id of controls)if(s.settings[id]!=null)$(id).value=s.settings[id];
  sampleSize=s.sampleSize||0;sampleSeed=s.sampleSeed??1;
  $('sample').value=sampleSize||'';$('seed').value=sampleSeed;
  tab=s.tab;
  arrange();
  if(tab===comparison&&s.detail){
    const row=rows.find(r=>r.key===s.detail.key);
    if(row?.lines[s.detail.side]?.length)openLines(row,s.detail.side);
  }else if(tab==='Word groups'&&s.groupName){
    const row=rows.find(r=>r[0]===s.groupName);
    if(row)openLines(row);
  }
  if(s.page>0&&s.page*size<rows.length){page=s.page;draw()}
  if(s.returnTo)rememberView(s.returnTo);
  return true;
}
function arrange(){
  legend.replaceChildren();explanation=null;
  chartRev++;chartLines=chartData=chartFocus=null;overviewView?.reset();versusView?.reset();sketchView?.reset();wordTreeView?.reset();
  $('visual').hidden=!visualTab();
  groupName='';
  $('csv').disabled=$('export').disabled=false;
  $('compare').hidden=tab!==comparison;
  $('group-tools').hidden=tab!=='Word groups';$('all-groups').hidden=true;
  page=0;const kw=tab==='Concordance';
  $('line-tools').hidden=!kw;
  const profiling=tab==='Profile';
  $('list').hidden=$('prev').parentElement.hidden=profiling||visualTab();
  $('options').hidden=profiling||tab===comparison||visualTab();
  $('profile').hidden=!profiling;
  $('repeat').href=profiling?location.hash:url(active,scope);
  $('association').hidden=tab!=='Neighbors';
  $('sort').hidden=!kw;$('window').parentElement.hidden=!kw&&tab!=='Neighbors';
  const advanced=/^\s*pattern\s*\{/.test(active);
  $('hint').textContent=kw?'Select a hit for its verse and grammar':tab==='Books'?'Hits · per 10,000 tokens':tab==='Neighbors'?fmt(hits.length)+' query hits · ±'+$('window').value+' printed words within each verse · '+(scope||'all books'):advanced?'Counts by anchor':'Select a value to narrow';
  if(tab==='Neighbors'&&!frequencies){
    frequencies=new Map();
    for(const v of selected)for(const word of v.words){
      const x=folded(word.form);frequencies.set(x,1+(frequencies.get(x)||0));
    }
  }
  for(const b of $('tabs').children)b.setAttribute('aria-pressed',String(b.textContent===tab));
  if(visualTab())return drawChart(chartRev);
  if(tab===comparison)return showComparison();
  if(profiling){profile.show(hits,new URLSearchParams(location.hash.slice(1)));return}
  if(tab==='Word groups'){
    const n=+$('length').value;
    rows=Concordance.groups(hits,n,boundary?.across?boundary.at:null);
    const tooLong=hits.filter(h=>h.last-h.t.w+1>n).length;
    $('hint').textContent=(rows.length?'Select a group for its lines. Each placement containing the entire hit counts as a pair.':'No groups of this length contain a complete hit.')+
      (tooLong?' '+fmt(tooLong)+' hits are longer than this group.':'')+(boundary?.across?' Within books.':' Within verses.');
  }else if(tab==='Matching words'){
    rows=nearby.rows;
    $('hint').textContent=fmt(rows.reduce((s,r)=>s+r[1],0))+' pairs across '+fmt(hits.length)+' hits. Each matching token counts once per hit. Select a row for its lines.';
  }else if(kw){
    const keys=lineKeys(),p=new URLSearchParams(url(active,scope).slice(1));
    if(keys.some(k=>k.endsWith('3'))&&+$('window').value<3)$('window').value='5';
    if(keys.length)p.set('order',keys.join(','));
    if($('window').value!=='5'||keys.length||sampleSize)p.set('context',$('window').value);
    if(sampleSize){p.set('sample',sampleSize);p.set('seed',sampleSeed)}
    $('repeat').href='#'+p;
    rows=Concordance.concordanceRows(hits,adjacent,keys,sampleSize,sampleSeed);
    $('sample-note').textContent=sampleSize?'Showing '+fmt(rows.length)+' of '+fmt(hits.length)+' hits, seed '+sampleSeed+'. Other views use all hits. A sample can miss rare patterns.':'';
  }else{
    const counts=tab==='Neighbors'?Concordance.neighbors(hits,+$('window').value):new Map(),inc=x=>counts.set(x,1+(counts.get(x)||0));
    if(tab==='Books')for(const name of books.keys())counts.set(name,0);
    if(tab!=='Neighbors')for(const {v,t,display} of hits){
      if(tab==='Books')inc(v.book);
      else inc(folded(tab==='Forms'?display.form:t.lemma));
    }
    rows=[...counts];
    if(tab==='Neighbors')for(const r of rows)r.push(Concordance.logDice(r[1],hits.length,frequencies.get(r[0])));
    const rank=tab==='Neighbors'&&$('rank').value==='score'?2:1;
    if(tab!=='Books')rows.sort((a,b)=>b[rank]-a[rank]||b[1]-a[1]||a[0].localeCompare(b[0],'en'));
  }
  draw();
}
function draw(){
  const lineQuery=chartLines?.side==='map'?'':chartLines?.side==='b'?secondSearch.query:active;
  explanation=showingLines()&&lineQuery?Concordance.explainer(lineQuery,catalog.tf):null;
  legend.innerHTML=explanation?keyHTML():'';
  const start=page*size,chunk=rows.slice(start,start+size),max=showingLines()||tab===comparison?1:rows.reduce((m,x)=>Math.max(m,x[1]),1);
  if(showingLines())$('list').style.setProperty('--kw',Math.max(4,...chunk.map(h=>hitText(h).length))+'ch');
  const summary=tab==='Matching words'||(tab==='Word groups'&&!groupName);
  const heading=summary?'<div class="match-row"><strong>'+(tab==='Word groups'?'Group':'Form')+'</strong><strong>Pairs</strong><strong>Hits</strong></div>':tab==='Neighbors'?'<div class="group neighbor"><strong>Neighbor</strong><strong>Pairs</strong><strong>In scope</strong><strong>logDice</strong></div>':'';
  if(tab===comparison&&!detail)comparisonRows(start,chunk);
  else $('list').innerHTML=heading+chunk.map((h,i)=>{
    if(showingLines()){
      const paint=evidenceFor(h),[l,x,r]=context(h,paint);
      return '<button class="hit" data-i="'+(start+i)+'"><span class="ref">'+esc(h.v.book+' '+h.v.ref+(h.outside?' / '+[...new Set(h.outside.map(x=>x.v.ref))].join(', '):''))+'</span><span class="before"><bdi>'+(paint?l:esc(l))+'</bdi></span> '+(paint?x:'<mark>'+esc(x)+'</mark>')+' <span class="after">'+(paint?r:esc(r))+'</span></button>';
    }
    const [name,n]=h;
    if(summary)return '<button class="match-row" data-i="'+(start+i)+'"><span>'+esc(name)+'</span><span>'+fmt(n)+'</span><span>'+fmt(h[2])+'</span></button>';
    const label=(tab==='Neighbors'&&boundary?.across||tab!=='Books'&&/^\s*pattern\s*\{/.test(active))?'<span>'+esc(name)+'</span>':'<button data-i="'+(start+i)+'">'+esc(name)+'</button>';
    if(tab==='Neighbors')return '<div class="group neighbor">'+label+'<span>'+fmt(n)+'</span><span>'+fmt(frequencies.get(name))+'</span><strong>'+h[2].toFixed(2)+'</strong></div>';
    return '<div class="group">'+label+'<div class="track"><div style="width:'+n/max*100+'%"></div></div><span>'+fmt(n)+'</span><span>'+(tab==='Books'?(10000*n/books.get(name)).toFixed(2):'')+'</span></div>';
  }).join('');
  $('page').textContent=!rows.length?'0':fmt(start+1)+'–'+fmt(start+chunk.length)+' of '+fmt(rows.length);
  $('prev').disabled=!page;$('next').disabled=start+size>=rows.length;
  rememberView();
}
$('sort').onchange=$('sort2').onchange=$('sort3').onchange=$('window').onchange=$('rank').onchange=()=>{
  if($('sort').value.endsWith('3')&&+$('window').value<3)$('window').value='5';
  arrange();
};
for(const name of ['prev','next'])$(name).onclick=()=>{page+=name==='next'?1:-1;draw();$('tabs').scrollIntoView()};
function openLines(h,side){
  page=0;
  if(tab===comparison){
    detail={key:h.key,side};
    rows=h.lines[detail.side];
    $('comparison-summary').textContent=h.key+' · '+fmt(rows.length)+' hits in '+comparisonData.groups[detail.side].books.join(', ');
    $('compare-back').hidden=false;
  }else{
    groupName=h[0];
    rows=Concordance.groups(hits,+$('length').value,boundary?.across?boundary.at:null,groupName);
    $('hint').textContent=groupName+' / '+fmt(rows.length)+' supporting hits';
    $('all-groups').hidden=false;
    if(+$('window').value<4)$('window').value='5';
  }
  draw();
}
$('list').onclick=e=>{
  const b=e.target.closest('button');if(!b)return;
  const h=rows[+b.dataset.i];if(showingLines())return inspect(h);
  if(tab===comparison||tab==='Word groups'||tab==='Matching words'){
    rememberView({key:tab===comparison?h.key:h[0],side:b.dataset.side});
  }
  if(tab===comparison||tab==='Word groups'){
    history.pushState(null,'');
    openLines(h,+b.dataset.side);
    $('list').querySelector('button')?.focus();return;
  }
  const x=h[0];
  if(tab==='Matching words')return follow(nearby.refine(x),scope);
  if(tab==='Books')return follow(active,x);
  const field=tab==='Forms'?(hits[0].display===hits[0].t?'form:':'printed:'):'lemma:';
  if(boundary?.across){
    return follow(field+x+' '+active,scope);
  }
  follow(Concordance.narrow(active,tab==='Neighbors'?'near'+$('window').value+'('+x+')':field+x),scope);
};
const dialog=document.querySelector('dialog'),article=dialog.querySelector('article');
// Keep exploratory readings separate from the exact search and its export.
const study=document.createElement('dialog');
study.id='study';study.setAttribute('aria-label','Explore passages');document.body.append(study);
study.addEventListener('close',()=>{if(!study.open)study.replaceChildren()});
function studyPage(title){
  const previous=[...study.children],focus=document.activeElement,scroll=study.scrollTop;
  const controls=document.createElement('div'),root=document.createElement('div');
  controls.className='tools';
  if(study.open){
    const back=document.createElement('button');back.textContent='Back';
    back.onclick=()=>{study.replaceChildren(...previous);study.scrollTop=scroll;focus.focus({preventScroll:true})};
    controls.append(back);
  }
  const close=document.createElement('button');close.textContent='Close';close.onclick=()=>study.close();controls.append(close);
  const home=$('home').cloneNode(true);home.removeAttribute('id');controls.prepend(home);
  const h=document.createElement('h2');h.textContent=title;
  study.replaceChildren(controls,h,root);
  if(!study.open)study.showModal();
  study.scrollTop=0;controls.querySelector('button').focus();
  return root;
}
function passageActions(v){
  const box=document.createElement('div');box.className='tools';
  const like=document.createElement('button'),chapter=document.createElement('button');
  like.textContent='Verses like this one';like.onclick=()=>recall(v);
  chapter.textContent='Explore this chapter';chapter.onclick=()=>chapterPage(v);
  box.append(like,chapter);return box;
}
function passage(v,indexes=[]){
  const root=studyPage(v.book+' '+v.ref),line=document.createElement('p');
  line.className='verse';
  let last=0;const chosen=new Set(indexes);
  v.words.forEach((word,i)=>{
    if(!chosen.has(i))return;
    const mark=document.createElement('mark');mark.textContent=v.text.slice(word.start,word.end);
    line.append(v.text.slice(last,word.start),mark);last=word.end;
  });
  line.append(v.text.slice(last));root.append(line,passageActions(v));
}
async function chapterPage(v){
  const root=studyPage('Explore a chapter');root.textContent='Reading the chapters…';
  try{
    const [verses]=await Promise.all([wholeText(),script('chapter')]);
    if(!root.isConnected)return;
    const book=v?.book||$('book').value||verses[0].book;
    makeChapter({root,esc,fmt,find:q=>Concordance.run(verses,q,catalog.tf),open:passage,
      lines:(list,label)=>{
        const page=studyPage(label);
        for(const h of list){
          const b=document.createElement('button');b.className='chapter-line';
          b.textContent=h.v.book+' '+h.v.ref+' · '+context(h).join('');
          b.onclick=()=>passage(h.v,Array.from({length:h.last-h.t.w+1},(_,i)=>h.t.w+i));page.append(b);
        }
      }}).show({verses,book,chapter:v?.ref.split(':')[0]||'1'});
  }catch(e){root.textContent=e.message}
}
async function recall(verse=null,text=$('q').value,book=$('book').value){
  const root=studyPage(verse?'Verses like this one':'Closest verses');
  root.textContent='Reading the verses…';
  try{
    const [verses]=await Promise.all([wholeText(),script('recall')]);
    if(!root.isConnected)return;
    const result=document.createElement('div');
    root.replaceChildren(result);
    const panel=makeRecall({root:result,esc,fmt,open:passage});
    if(verse)panel.like({verses,verse,scope:book===verse.book?book:''});
    else{
      const form=document.createElement('form');form.className='tools';
      form.innerHTML='<input type="search" required maxlength="500" aria-label="Words you remember" placeholder="Words you remember"><button>Find closest verses</button>';
      const input=form.querySelector('input');
      input.value=text;result.before(form);
      const find=()=>panel.show({verses,text:input.value.trim(),scope:book});
      form.onsubmit=e=>{e.preventDefault();find()};
      if(text.trim())find();else input.focus();
    }
  }catch(e){root.textContent=e.message}
}
$('remember').onclick=()=>recall();
$('try-recall').onclick=()=>recall(null,active,scope);
$('browse-chapter').onclick=()=>chapterPage();
$('close').onclick=()=>dialog.close();
function renderManual(root){
  root.replaceChildren($('manual').content.cloneNode(true));
  $('coverage').textContent=note;
}
$('help').onclick=$('guide').onclick=e=>{
  e.preventDefault();renderManual(article);dialog.showModal();dialog.scrollTop=0;
};
function inspect(h){
  const {v,t,linked}=h;
  const related=new Set(linked),paint=evidenceFor(h);let last=0,line='';
  if(paint){
    last=hitEnd(h);
    line=painted(v.text,0,t.start,paint.marks)+shade(hitText(h),paint.anchor,true)+painted(v.text,last,v.text.length,paint.marks);
    last=v.text.length;
  }else for(const u of v.tokens){
    if(u.start<last||t!==u&&!related.has(u.i))continue;
    line+=esc(v.text.slice(last,u.start))+'<mark class="'+(u===t?'':'related')+'">'+esc(u===t?hitText(h):u.form)+'</mark>';
    last=u===t?hitEnd(h):u.end;
  }
  const href=base+v.book.toLowerCase().replaceAll(' ','-')+'.html#v'+v.ref.replace(':','-');
  const tokens=v.tokens.filter(u=>t.s===u.s||related.has(u.i));
  article.innerHTML='<h2>'+esc(v.book+' '+v.ref)+'</h2><a href="'+href+'" target="_blank" rel="noopener">Open in Analysis ↗</a><p class="verse">'+line+esc(v.text.slice(last))+'</p>'+(paint?'<div class="match-key">'+keyHTML()+'</div><small>The bold word or phrase is this line’s hit. ':'<small>Gold marks your hit. Blue marks related tokens. ')+'Select a lemma to search it.</small><div class="scroll"><table><thead><tr><th>Sent.ID</th><th>Word</th><th>Lemma</th><th>POS</th><th>Relation</th><th>Head</th>'+(catalog.tf?'<th>TF node</th><th>Morphology</th>':'')+'</tr></thead><tbody>'+
  tokens.map(u=>'<tr class="'+(t===u||related.has(u.i)?'related':'')+'"><td>'+u.s+'.'+u.id+'</td><td>'+esc(u.form)+'</td><td><button data-lemma="'+esc(u.lemma)+'">'+esc(u.lemma)+'</button></td><td>'+esc(u.pos)+'</td><td>'+esc(u.rel)+'</td><td>'+esc(u.parent?u.parent.form+' · '+u.head:'ROOT')+'</td>'+(catalog.tf?'<td>'+u.node+'</td><td>'+esc(u.feat.replaceAll('|',' ')||'—')+'</td>':'')+'</tr>').join('')+'</tbody></table></div>';
  for(const {v:b,t:u} of h.outside||[]){
    const line=document.createElement('p');
    line.innerHTML='<strong>'+esc(b.book+' '+b.ref)+'</strong> '+esc(b.text.slice(0,u.start))+'<mark class="related'+(paint?' '+partStyle(1):'')+'">'+esc(u.form)+'</mark>'+esc(b.text.slice(u.end));
    article.querySelector('.scroll').before(line);
  }
  article.querySelector('.scroll').before(passageActions(v));
  const diagram=document.createElement('details'),title=document.createElement('summary'),root=document.createElement('div');
  title.textContent='Explore this sentence · diagram and outline';
  diagram.append(title,root);article.querySelector('.scroll').before(diagram);
  diagram.ontoggle=async()=>{
    if(!diagram.open||root.dataset.ready)return;
    root.textContent='Loading sentence…';
    try{
      await Promise.all([script('arcs'),script('overview')]);
      if(!root.isConnected)return;
      makeArcs({esc,roles:makeOverview.roles,run:(q,view)=>{dialog.close();follow(q,scope,true,view)}})
        .show(root,tokens.filter(u=>u.s===t.s),{hit:t,related:new Set(linked.map(i=>v.tokens[i]))});
      root.dataset.ready='1';
    }catch(e){root.textContent=e.message}
  };
  dialog.showModal();dialog.scrollTop=0;
  return diagram;
}
article.onclick=e=>{if(e.target.dataset.lemma){dialog.close();follow('lemma:'+e.target.dataset.lemma,scope)}};
function chartTable(){
  if(tab===treeTab){
    const {side,depth,least,nodes}=wordTreeView.figures();
    return [['Branch','Hits','Direction','Depth','Minimum','Boundary'],
      ...nodes.map(([label,n])=>[label,n,side,depth,least,boundary?.across?'book':'verse'])];
  }
  if(tab===sketch)return [['Relation','Direction','Word','Hits A','Hits B','% A','% B','All A','All B','Query B'],
    ...chartData.slots.flatMap(s=>s.rows.map(r=>[s.slot.replace(/^\^/,''),s.slot.startsWith('^')?'Parent':'Child',r.label,
      r.a.length,r.b.length,r.ra,r.rb,chartData.na,chartData.nb,chartData.b.query]))];
  if(tab===glance)return [['Book','Printed words','Hits','Per 1000 printed words','Scope DP','Scope normalized DP'],
    ...chartData.d.books.map(b=>[b.book,b.words,b.count,b.per1000,chartData.d.dp??'',chartData.d.dpNorm??''])];
  return [['Book','Printed words','Hits A','Hits B','Share A','Wilson low','Wilson high','Query B'],
    ...chartData.books.map(b=>[b.name,b.words,b.a.length,b.b.length,b.share??'',...(b.interval||['','']),chartData.b.query])];
}
$('export').onclick=$('csv').onclick=e=>{
  const csv=e.currentTarget.id==='csv';
  const data=showingLines()?[['Book','Verse','Sentence','ID','Left','Match','Right','Lemma','POS','Relation','Head ID','Related sentence.ID','TF node','Features'],
    ...rows.map(h=>[h.v.book,h.v.ref,h.t.s,h.t.id,...context(h),h.t.lemma,h.t.pos,h.t.rel,h.t.head,h.linked.map(i=>h.v.tokens[i].s+'.'+h.v.tokens[i].id).concat((h.outside||[]).map(x=>x.v.ref+'/'+x.t.s+'.'+x.t.id)).join(' '),h.t.node||'',h.t.feat])]:
    visualTab()?chartTable():tab===comparison?comparisonTable():tab==='Word groups'?[['Group','Pairs','Hits'],...rows]:tab==='Matching words'?[['Form','Pairs','Hits'],...rows]:tab==='Profile'?profile.table():tab==='Neighbors'?neighborTable():[[tab,'Hits','Per 10k tokens'],...rows.map(([k,n])=>[k,n,tab==='Books'?10000*n/books.get(k):''])];
  if(chartLines)data.forEach((r,i)=>r.push(i?chartLines.label:'Selection'));
  if(tab===comparison&&detail)data.forEach((r,i)=>r.push(i?detail.key:'Entry',i?comparisonData.groups[detail.side].books.join(', '):'Books'));
  if(tab==='Word groups'&&groupName)data.forEach((r,i)=>r.push(i?groupName:'Group'));
  if(tab==='Concordance'&&sampleSize)data.forEach((r,i)=>r.push(...(i?[sampleSize,sampleSeed,hits.length]:['Requested sample','Seed','All hits'])));
  const cell=x=>{
    const value=String(x).replace(/[\t\r\n]/g,' ').replace(/^\s*[=+\-@]/,"'$&");
    return csv?'"'+value.replaceAll('"','""')+'"':value;
  };
  const query=chartLines?.side==='b'?chartData.b.query:active;
  const body=data.map((r,i)=>[...r,i?query:'Query',i?scope||'All':'Scope',i?catalog.parse:'Parse SHA256'].map(cell).join(csv?',':'\t')).join(csv?'\r\n':'\n');
  const blob=new Blob([csv?'\ufeff':'',body],{type:csv?'text/csv;charset=utf-8':'text/tab-separated-values;charset=utf-8'});
  const a=document.createElement('a');a.download='analysis-'+tab+(csv?'.csv':'.tsv');a.href=URL.createObjectURL(blob);a.click();setTimeout(()=>URL.revokeObjectURL(a.href),30000);
};
$('link').onclick=async()=>{
  const link=!$('results').hidden&&$('q').value===active&&$('book').value===scope?$('repeat').href:location.href.split('#')[0]+url($('q').value,$('book').value);
  try{await navigator.clipboard.writeText(link);$('link').textContent='Copied';setTimeout(()=>$('link').textContent='Copy link',1600)}
  catch{prompt('Copy this query link',link)}
};
// Saved queries outlive a new text or parse. Earlier versions kept them under the parse's checksum: moved here once.
const storeKey='concordance-'+mode;
try{
  const old=Object.keys(localStorage).filter(k=>/^concordance-[0-9a-f]{64}-(true|false)$/.test(k)&&k.endsWith('-'+catalog.tf));
  if(old.length){
    const list=[...saved(),...old.flatMap(k=>JSON.parse(localStorage.getItem(k)))];
    localStorage.setItem(storeKey,JSON.stringify(list.filter(([q,b],i)=>list.findIndex(([x,y])=>x===q&&y===b)===i).slice(0,30)));
    for(const k of old)localStorage.removeItem(k);
  }
}catch{}
function saved(){
  try{return JSON.parse(localStorage.getItem(storeKey)||'[]')}catch{return []}
}
function refresh(){
  const list=saved();$('saved').hidden=!list.length;
  $('saved').innerHTML=opt('','Saved queries')+list.map(([q,b],i)=>opt(i,(b||'All')+' · '+q)).join('');
}
$('save').onclick=()=>{
  const q=$('q').value,b=$('book').value;
  try{Concordance.compile(q,catalog.tf);localStorage.setItem(storeKey,JSON.stringify([[q,b],...saved().filter(([x,y])=>x!==q||y!==b)].slice(0,30)));refresh()}
  catch(e){$('status').textContent=e.message}
};
$('saved').onchange=e=>{if(e.target.value)search(...saved()[+e.target.value]);e.target.value=''};
$('search').onsubmit=e=>{e.preventDefault();search($('q').value)};
function neighborTable(){
  return [['Neighbor','Pairs','Query hits','Neighbor in scope','Printed words each side','Boundary','logDice','Counting'],
    ...rows.map(([k,n,score])=>[k,n,hits.length,frequencies.get(k),+$('window').value,'verse',score,'one pair per hit and neighbor position'])];
}
function restore(){
  const p=new URLSearchParams(location.hash.slice(1));
  $('older').hidden=true;
  if(p.has('edition')&&p.get('mode')!==mode){
    rev++;$('limits').hidden=true;$('status').textContent='This link uses a different dataset. Check the edition before repeating it.';hideResults(true);return;
  }
  if(p.has('edition')&&p.get('edition')!==edition){
    p.set('edition',edition);history.replaceState(null,'','#'+p);$('older').hidden=false;
  }
  const q=p.get('q')||'',b=p.get('book')||'';
  if(!q){
    clearSuggestions();rev++;$('boundary').hidden=true;panel('');$('q').value=active='';$('book').value=scope='';$('status').textContent='';
    $('start').hidden=false;$('examples').setAttribute('aria-expanded','true');$('suggestions').hidden=$('limits').hidden=true;hideResults(true);
    return;
  }
  if(q!==active||b!==scope||$('results').hidden||(!history.state?.concordance&&!p.has('profile')&&!p.has('compare')))return search(q,b,false);
  else if(restoreView())return;
  else if(p.has('profile')||tab==='Profile'||p.has('compare')||tab===comparison){
    tab=p.has('profile')?'Profile':p.has('compare')?comparison:'Concordance';arrange();
    $('tabs').scrollIntoView({block:'start'});
  }
}
// Same-address entries for supporting lines fire popstate without hashchange.
window.onpopstate=async e=>{
  const s=e.state;
  if(!s?.concordance)return;
  await restore();
  // Only history navigation returns focus. Opening or reloading a link leaves it alone.
  if(!s.returnTo||$('results').hidden||s.tab!==tab||s.active!==active||s.scope!==scope)return;
  const enabled=[...$('list').querySelectorAll('button:enabled')];
  const target=enabled.find(b=>{
    const row=rows[+b.dataset.i];
    return (tab===comparison?row.key:row[0])===s.returnTo.key&&b.dataset.side===s.returnTo.side;
  });
  (target||enabled[0])?.focus();
};
window.onhashchange=e=>{if(e.newURL===location.href&&!history.state?.concordance)restore()};
async function openQuestion({query,against,view,book='',ref}){
  if(view!=='Sentence')return follow(query,book,true,view,against);
  const ticket=rev+1;
  await follow(query,book);
  if(ticket!==rev||$('results').hidden)return;
  const hit=hits.find(h=>h.v.book===book&&h.v.ref===ref);
  if(hit)inspect(hit).open=true;
  else $('status').append(' The example was not found in '+book+' '+ref+'.');
}
const questions=makeStart({root:$('questions'),esc,fmt,open:openQuestion});
const previewButton=$('previews'),previewStatus=$('preview-status');
for(const el of $('questions').querySelectorAll('.wait'))el.remove();
let previewBusy=false,previewReady=false;
function fillPictures(verses){
  const failures=[];
  $('questions').querySelectorAll('.pic').forEach((el,i)=>{
    const card=questions.cards[i];
    try{
      const html=makeStart.pictures[card.id]({verses,esc,fmt},card);
      if(!html?.trim())throw Error('Empty picture');
      el.innerHTML=html;
    }catch(e){
      failures.push(card.id);
      el.textContent='Preview unavailable. Select this question to run the search.';
    }
  });
  return failures;
}
async function previews(manual=false){
  if(previewReady||previewBusy||$('start').hidden)return;
  const idlePage=()=>!document.hidden&&!$('start').hidden&&!$('book').value&&!$('q').value;
  if(!manual&&!idlePage())return;
  previewBusy=true;previewButton.setAttribute('aria-disabled','true');previewStatus.textContent='Reading the 15 books…';
  try{
    // Each picture can still draw if a different view script fails to load.
    await Promise.allSettled(['overview','alike','sketch'].map(script));
    if(!manual&&!idlePage())return;
    const verses=await wholeText();
    if($('start').hidden||(!manual&&!idlePage()))return;
    // Update only pictures so keyboard focus stays on the same question.
    const missing=fillPictures(verses);
    if(missing.length){
      previewButton.textContent='Retry previews';
      previewStatus.textContent=(questions.cards.length-missing.length)+' of '+questions.cards.length+' previews ready. You can still open every question.';
      return;
    }
    previewReady=true;
    if(document.activeElement===previewButton)$('questions').querySelector('button').focus();
    previewButton.hidden=true;
  }catch(e){previewStatus.textContent='Previews unavailable. '+e.message;return}
  finally{
    previewBusy=false;previewButton.removeAttribute('aria-disabled');
    if(previewStatus.textContent==='Reading the 15 books…')previewStatus.textContent='';
  }
}
previewButton.onclick=()=>previews(true);
const connection=navigator.connection;
const guidePage=new URLSearchParams(location.search).has('guide');
if(!guidePage&&!location.hash&&!connection?.saveData&&!['slow-2g','2g','3g'].includes(connection?.effectiveType)){
  setTimeout(()=>{
    if('requestIdleCallback' in window)requestIdleCallback(()=>previews());
    else previews();
  },2000);
}
if(guidePage){
  const main=document.querySelector('main');
  renderManual(main);
  main.classList.add('guide-page');
  const heading=document.createElement('h1');
  heading.textContent=document.title='Query guide';
  main.querySelector('h2').replaceWith(heading);
  const link=$('guide-tab');
  link.textContent='Open the search';link.href=location.href.split('?')[0];
  window.onhashchange=window.onpopstate=null;
}else{refresh();restore()}
