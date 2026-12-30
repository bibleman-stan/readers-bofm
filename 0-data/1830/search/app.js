'use strict';
const $=id=>document.getElementById(id), esc=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;'),
 fmt=x=>x.toLocaleString('en-US'),opt=(v,k=v)=>'<option value="'+esc(v)+'">'+esc(k)+'</option>';
const local=location.protocol==='file:',base=local?'https://bomreader.com/1830/':'../';
$('home').href=base;
for(const x of document.querySelectorAll('[data-name]'))x.textContent=catalog[x.dataset.name];
$('edition').textContent=catalog.tf?'Private study · UD + Text-Fabric':'1830 edition · Universal Dependencies';
const note=catalog.tf?'Morphology comes from corrected Text-Fabric nodes. Try tense:Past, number:Plur or person:3. Tokens without that feature cannot satisfy a positive test.':'The public parse has no number, person or tense fields. Forms such as they, we and ye are only a proxy for plural subjects.';
$('book').innerHTML+=catalog.files.map(([book])=>opt(book)).join('');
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
$('boundary').onclick=()=>follow(boundary.plain+(boundary.across?'':' ACROSS VERSES'),scope);
const comparison='Compare books';
const tabs=['Concordance','Forms','Lemmas','Books','Profile','Neighbors','Word groups',comparison,'Matching words'],size=40;
const profile=makeProfileView({root:$('profile'),esc,fmt,base:()=>url(active,scope)});
let selected=[],frequencies=null;
const folded=x=>x.toLowerCase().replace(/[‘’]/g,"'");
$('tabs').innerHTML=tabs.map(x=>'<button>'+x+'</button>').join('');
function hideResults(hidden){$('results').hidden=$('jump-results').hidden=hidden}
$('jump-results').onclick=()=>$('tabs').querySelector('[aria-pressed="true"]').focus();
for(const b of $('tabs').children)b.onclick=()=>{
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
async function search(q,book=$('book').value,record=true,view=''){
  const ticket=++rev;
  if(record)$('older').hidden=true;
  comparisonData=null;detail=null;
  profile.reset();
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
    const corpus=data.flat(),result=Concordance.windows(corpus,q,catalog.tf);
    boundary=result.boundary;
    selected=corpus;frequencies=null;
    $('agentNote').hidden=!/obl:agent/i.test(q);
    nearby=Concordance.matchingWords(q,result.hits,catalog.tf);
    $('tabs').lastElementChild.hidden=!nearby;
    active=q;scope=book;hits=result.hits;tab='Concordance';$('sort').value='ref';
    for(const item of Concordance.suggestions(corpus,q,hits)){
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
    $('status').innerHTML='<strong>'+fmt(hits.length)+' hits</strong> in '+fmt(new Set(hits.map(h=>h.v)).size)+' verses &nbsp; · &nbsp; Searched '+fmt(result.total)+' tokens in '+fmt(corpus.length)+' verses &nbsp; · &nbsp; 0 verses skipped'+(unknown.size?'<br>'+[...unknown].join(' · '):'')+(hits.length?'':'<br>Try a shorter phrase, a wildcard (*) or all books.');
    if(boundary){
      const {within,both,across}=boundary;
      $('boundary').hidden=false;
      $('boundary').textContent=across?'Limit to one verse':'Include nearby verses in the same book';
      $('status').append(' · '+fmt(within)+' within one verse · '+fmt(both)+' allowing verse crossings');
    }
    if(!record&&new URLSearchParams(location.hash.slice(1)).has('profile'))tab='Profile';
    if(!record&&new URLSearchParams(location.hash.slice(1)).has('compare'))tab=comparison;
    if(view&&view!=='Profile')tab=view;
    if(record&&location.hash!==url(q,book)){
      history.pushState(hits.length?viewState(0,'',null):null,'',url(q,book));
    }
    hideResults(!hits.length);
    if(record||!restoreView())arrange();
    if(view==='Profile'&&hits.length)location.hash=profile.href();
  }catch(e){if(ticket===rev)$('status').textContent=e.message}
}
// The whole hit: a phrase, or the longest way a combined search matches, runs to its last word.
const hitEnd=({v,t,last,display})=>last>t.w?v.words[last].end:display.end;
const hitText=h=>h.last>h.t.w?h.v.text.slice(h.t.start,hitEnd(h)):h.display.form;
function adjacent(h,offset){
  const v=h.v,w=(offset>0?h.last:h.t.w)+offset;
  return boundary?.across?boundary.at(v,w):v.words[w]?{v,w,word:v.words[w]}:null;
}
function context(h){
  const {v,t}=h,n=+$('window').value,words=v.words;
  const a=words[Math.max(0,t.w-n)].start,b=words[h.last+n+1]?.start??v.text.length;
  const parts=[v.text.slice(a,t.start),hitText(h),v.text.slice(hitEnd(h),b)];
  for(const side of [-1,1]){
    let prior=v;
    for(let i=1;i<=n&&boundary?.across;i++){
      const item=adjacent(h,side*i);if(!item)break;
      if(item.v===v)continue;
      const text=item.word.form;
      if(side<0)parts[0]=text+' '+(prior!==item.v?'| ':'')+parts[0];
      else parts[2]+=(prior!==item.v?' | ':' ')+text;
      prior=item.v;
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
  $('export').disabled=!rows.length;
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
const showingLines=()=>tab==='Concordance'||(tab==='Word groups'&&!!groupName)||(tab===comparison&&!!detail);
$('length').onchange=()=>arrange();
$('all-groups').onclick=backToList;
// Keep display choices in the history entry. Shared query URLs still work
// without a session, and only opening supporting lines adds a drill-down step.
const controls=['sort','window','rank','length'];
function viewState(page,groupName,detail){
  const settings=Object.fromEntries(controls.map(id=>[id,$(id).value]));
  return {concordance:true,active,scope,tab,page,settings,groupName,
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
  for(const id of controls)$(id).value=s.settings[id];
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
  groupName='';
  $('export').disabled=false;
  $('compare').hidden=tab!==comparison;
  $('group-tools').hidden=tab!=='Word groups';$('all-groups').hidden=true;
  page=0;const kw=tab===tabs[0],sort=$('sort').value;
  const profiling=tab==='Profile';
  $('list').hidden=$('prev').parentElement.hidden=profiling;
  $('options').hidden=profiling||tab===comparison;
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
    const offset=(sort.startsWith('left')?-1:1)*Number(sort.slice(-1).match(/[23]/)?.[0]||1);
    const key=h=>sort==='form'?folded(h.display.form):folded(adjacent(h,offset)?.word.form||'');
    rows=sort==='ref'?hits:hits.map(h=>[key(h),h])
      .sort((a,b)=>Number(!a[0])-Number(!b[0])||a[0].localeCompare(b[0],'en')).map(x=>x[1]);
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
  const start=page*size,chunk=rows.slice(start,start+size),max=showingLines()||tab===comparison?1:rows.reduce((m,x)=>Math.max(m,x[1]),1);
  if(showingLines())$('list').style.setProperty('--kw',Math.max(4,...chunk.map(h=>hitText(h).length))+'ch');
  const summary=tab==='Matching words'||(tab==='Word groups'&&!groupName);
  const heading=summary?'<div class="match-row"><strong>'+(tab==='Word groups'?'Group':'Form')+'</strong><strong>Pairs</strong><strong>Hits</strong></div>':tab==='Neighbors'?'<div class="group neighbor"><strong>Neighbor</strong><strong>Pairs</strong><strong>In scope</strong><strong>logDice</strong></div>':'';
  if(tab===comparison&&!detail)comparisonRows(start,chunk);
  else $('list').innerHTML=heading+chunk.map((h,i)=>{
    if(showingLines()){
      const [l,x,r]=context(h);
      return '<button class="hit" data-i="'+(start+i)+'"><span class="ref">'+esc(h.v.book+' '+h.v.ref+(h.outside?' / '+[...new Set(h.outside.map(x=>x.v.ref))].join(', '):''))+'</span><span class="before"><bdi>'+esc(l)+'</bdi></span> <mark>'+esc(x)+'</mark> <span class="after">'+esc(r)+'</span></button>';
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
$('sort').onchange=$('window').onchange=$('rank').onchange=()=>{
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
$('close').onclick=()=>dialog.close();
$('help').onclick=$('guide').onclick=e=>{
  e.preventDefault();article.replaceChildren($('manual').content.cloneNode(true));$('coverage').textContent=note;dialog.showModal();dialog.scrollTop=0;
};
function inspect(h){
  const {v,t,linked}=h;
  const related=new Set(linked);let last=0,line='';
  for(const u of v.tokens){
    if(u.start<last||t!==u&&!related.has(u.i))continue;
    line+=esc(v.text.slice(last,u.start))+'<mark class="'+(u===t?'':'related')+'">'+esc(u===t?hitText(h):u.form)+'</mark>';
    last=u===t?hitEnd(h):u.end;
  }
  const href=base+v.book.toLowerCase().replaceAll(' ','-')+'.html#v'+v.ref.replace(':','-');
  const tokens=v.tokens.filter(u=>t.s===u.s||related.has(u.i));
  article.innerHTML='<h2>'+esc(v.book+' '+v.ref)+'</h2><a href="'+href+'" target="_blank" rel="noopener">Open in Analysis ↗</a><p class="verse">'+line+esc(v.text.slice(last))+'</p><small>Gold marks your hit. Blue marks related tokens. Select a lemma to search it.</small><div class="scroll"><table><thead><tr><th>Sent.ID</th><th>Word</th><th>Lemma</th><th>POS</th><th>Relation</th><th>Head</th>'+(catalog.tf?'<th>TF node</th><th>Morphology</th>':'')+'</tr></thead><tbody>'+
  tokens.map(u=>'<tr class="'+(t===u||related.has(u.i)?'related':'')+'"><td>'+u.s+'.'+u.id+'</td><td>'+esc(u.form)+'</td><td><button data-lemma="'+esc(u.lemma)+'">'+esc(u.lemma)+'</button></td><td>'+esc(u.pos)+'</td><td>'+esc(u.rel)+'</td><td>'+esc(u.parent?u.parent.form+' · '+u.head:'ROOT')+'</td>'+(catalog.tf?'<td>'+u.node+'</td><td>'+esc(u.feat.replaceAll('|',' ')||'—')+'</td>':'')+'</tr>').join('')+'</tbody></table></div>';
  for(const {v:b,t:u} of h.outside||[]){
    const line=document.createElement('p');
    line.innerHTML='<strong>'+esc(b.book+' '+b.ref)+'</strong> '+esc(b.text.slice(0,u.start))+'<mark class="related">'+esc(u.form)+'</mark>'+esc(b.text.slice(u.end));
    article.querySelector('.scroll').before(line);
  }
  dialog.showModal();dialog.scrollTop=0;
}
article.onclick=e=>{if(e.target.dataset.lemma){dialog.close();follow('lemma:'+e.target.dataset.lemma,scope)}};
$('export').onclick=()=>{
  const data=showingLines()?[['Book','Verse','Sentence','ID','Left','Match','Right','Lemma','POS','Relation','Head ID','Related sentence.ID','TF node','Features'],
    ...rows.map(h=>[h.v.book,h.v.ref,h.t.s,h.t.id,...context(h),h.t.lemma,h.t.pos,h.t.rel,h.t.head,h.linked.map(i=>h.v.tokens[i].s+'.'+h.v.tokens[i].id).concat((h.outside||[]).map(x=>x.v.ref+'/'+x.t.s+'.'+x.t.id)).join(' '),h.t.node||'',h.t.feat])]:
    tab===comparison?comparisonTable():tab==='Word groups'?[['Group','Pairs','Hits'],...rows]:tab==='Matching words'?[['Form','Pairs','Hits'],...rows]:tab==='Profile'?profile.table():tab==='Neighbors'?neighborTable():[[tab,'Hits','Per 10k tokens'],...rows.map(([k,n])=>[k,n,tab==='Books'?10000*n/books.get(k):''])];
  if(tab===comparison&&detail)data.forEach((r,i)=>r.push(i?detail.key:'Entry',i?comparisonData.groups[detail.side].books.join(', '):'Books'));
  if(tab==='Word groups'&&groupName)data.forEach((r,i)=>r.push(i?groupName:'Group'));
  const cell=x=>String(x).replace(/[\t\r\n]/g,' ').replace(/^[=+\-@]/,"'$&");
  const blob=new Blob([data.map((r,i)=>[...r,i?active:'Query',i?scope||'All':'Scope',i?catalog.parse:'Parse SHA256'].map(cell).join('\t')).join('\n')],{type:'text/tab-separated-values;charset=utf-8'});
  const a=document.createElement('a');a.download='analysis-'+tab+'.tsv';a.href=URL.createObjectURL(blob);a.click();setTimeout(()=>URL.revokeObjectURL(a.href),30000);
};
$('link').onclick=async()=>{
  const link=(tab==='Profile'||tab===comparison)&&!$('results').hidden?location.href:location.href.split('#')[0]+url($('q').value,$('book').value);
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
    rev++;$('boundary').hidden=true;panel('');$('q').value=active='';$('book').value=scope='';$('status').textContent='';
    $('start').hidden=false;$('examples').setAttribute('aria-expanded','true');$('suggestions').hidden=$('limits').hidden=true;hideResults(true);
    return;
  }
  if(q!==active||b!==scope||$('results').hidden)return search(q,b,false);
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
refresh();restore();
