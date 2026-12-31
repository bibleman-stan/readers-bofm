'use strict';
// Tables that sort, filter, and switch between counts and rates (F210). ClAM, 2026-12-31.
// The same tools in every table of the page; what a table shows first is the plainest form, and the further tools
// are there for a reader who wants them.
//
// What a reader meets first: every column head sorts (once: the natural order of that column; again: the other
// way; a third time: the table's own order), and one switch shows counts or a rate. Everything else waits
// behind one closed line, "Table options": a filter, the base of the rate, further columns.
//
// Rules, from CodWiki's reading (2026-12-31):
//  - A rate is per so many PRINTED words (10,000 unless chosen), and the number it was divided by is always shown.
//  - A filter hides rows; it never changes a total, a share or a denominator. Those stay the whole search's.
//  - A book without a hit stays in every count "of books".
//  - No figure reads as nothing when it is something ("fewer than 0.01", never "0.00").
// Nothing here touches the page. The page keeps a state, calls order() and keep() on its rows, and draws with
// head(), toggle(), options() and cell(); next() and change() give the next state for an event's data.
const makeTables=(()=>{
  const BASES=[1000,10000,100000,1000000],BASE=10000;
  const fold=x=>String(x).toLowerCase().replace(/[‘’]/g,"'");
  const chapter=v=>v.book+' '+String(v.ref).split(':')[0];
  const rate=(n,size,base=BASE)=>size>0?n*base/size:null;
  // A rate for the reader.
  function figure(x,fmt=String){
    if(x==null||Number.isNaN(x))return '';
    if(!(x>0))return '0';
    if(x<0.005)return 'fewer than 0.01';
    if(x<9.995)return x.toFixed(2);
    if(x<99.95)return x.toFixed(1);
    return fmt(Math.round(x));
  }
  function share(n,total){
    if(!(total>0))return '';
    if(!n)return '0%';
    const p=100*n/total;return p<0.05?'under 0.1%':p.toFixed(1)+'%';
  }
  const per=(base,fmt=String)=>'Per '+fmt(base)+' words';

  // ---- the figures -------------------------------------------------------------------------------------------
  // One row for each book of the verses searched, in the order of the text, also when it has no hit.
  function byBook(verses,hits){
    const rows=[],at=new Map();
    for(const v of verses){
      let r=at.get(v.book);
      if(!r){at.set(v.book,r={name:v.book,n:0,words:0,tokens:0,verses:0,ch:new Set(),hv:new Set(),hc:new Set()});rows.push(r)}
      r.words+=v.words.length;r.tokens+=v.tokens.length;r.verses++;r.ch.add(chapter(v));
    }
    for(const h of hits){const r=at.get(h.v.book);if(!r)throw Error('A hit lies outside the verses searched.');r.n++;r.hv.add(h.v);r.hc.add(chapter(h.v))}
    return rows.map(({ch,hv,hc,...r})=>({...r,chapters:ch.size,inVerses:hv.size,inChapters:hc.size}));
  }
  // What was searched, as the denominators of every table: they do not change when rows are hidden.
  function scope(verses,hits){
    const books=new Set(),chapters=new Set();let words=0,tokens=0;
    for(const v of verses){books.add(v.book);chapters.add(chapter(v));words+=v.words.length;tokens+=v.tokens.length}
    // same: the matches beyond the first in a printed word ("cannot" is two words to the parse), so hits less same
    // is the number of printed words that hold a match.
    const seen=new Map();let same=0;
    for(const h of hits){const s=seen.get(h.v)||seen.set(h.v,new Set()).get(h.v);if(s.has(h.t.w))same++;else s.add(h.t.w)}
    return {hits:hits.length,words,tokens,verses:verses.length,books:books.size,chapters:chapters.size,same};
  }
  // One row for each value of key(hit) (a spelling, a dictionary word): how often, in how many books, chapters and
  // verses, and under which tags of the parse. Most frequent first; equal counts by name.
  function byItem(hits,key,verses){
    const at=new Map(),sizes=new Map();
    if(verses)for(const v of verses)sizes.set(v.book,(sizes.get(v.book)||0)+v.words.length);
    for(const h of hits){
      const k=key(h);if(k==null||k==='')continue;
      let r=at.get(k);if(!r)at.set(k,r={name:k,n:0,b:new Map(),c:new Set(),v:new Set(),t:new Map()});
      r.n++;r.b.set(h.v.book,1+(r.b.get(h.v.book)||0));r.c.add(chapter(h.v));r.v.add(h.v);
      const pos=h.t?.pos;if(pos)r.t.set(pos,1+(r.t.get(pos)||0));
    }
    return [...at.values()].map(r=>({name:r.name,n:r.n,books:r.b.size,chapters:r.c.size,verses:r.v.size,
      tags:[...r.t].sort((a,b)=>b[1]-a[1]||(a[0]<b[0]?-1:1)),
      spread:sizes.size>1?spread([...sizes].map(([b,size])=>({n:r.b.get(b)||0,size})))?.norm??null:null}))
      .sort((a,b)=>b.n-a.n||a.name.localeCompare(b.name,'en'));
  }
  // How a count is spread over parts of unequal size (ClWiki's ruling, 2026-12-31). dp: for each part, its share
  // of the hits less its share of the text; the differences, taken without their sign, are added up and halved
  // (Gries 2008, p. 415). norm divides that by 1 minus the smallest part's share of the text (Lijffijt and Gries
  // 2012, pp. 147-149), which is the right division when the parts are not equally large, as the books are not.
  // Every part counts, also one without a hit. Near 0: spread as the sizes of the parts would lead one to expect;
  // the higher, the more the hits gather in few or small parts (ClWiki: all hits in Alma alone give 0.68). With few hits the value is high of itself. No line is drawn between even and
  // uneven. The unit is part of the number: by book here, and the heading says so.
  function spread(parts){
    const total=parts.reduce((a,p)=>a+p.n,0),size=parts.reduce((a,p)=>a+p.size,0);
    if(parts.length<2||!(total>0)||!(size>0))return null;
    const dp=parts.reduce((a,p)=>a+Math.abs(p.n/total-p.size/size),0)/2,least=Math.min(...parts.map(p=>p.size/size));
    return {dp,norm:least<1?dp/(1-least):null};
  }

  // ---- columns -----------------------------------------------------------------------------------------------
  // {id,label,first,value(row,ctx,state),text(row,ctx,state,fmt),title?,more?}: first is the order of a first
  // click ('up': A to Z, small to large); more marks a column that shows only when ticked under Table options.
  const name={id:'name',label:'Name',first:'up',value:r=>fold(r.name),text:r=>r.name};
  const hitsCol={id:'n',label:'Hits',first:'down',value:r=>r.n,text:(r,c,s,fmt)=>fmt(r.n)};
  const shareCol={id:'share',label:'Share of all hits',first:'down',more:true,value:r=>r.n,text:(r,c)=>share(r.n,c.hits),
    title:(r,c,s,fmt)=>fmt(r.n)+' of '+fmt(c.hits)+' hits of the whole search'};
  const sets={
    // A book's rate is by its own printed words.
    Books:[{...name,label:'Book'},hitsCol,
      {id:'rate',label:s=>per(s.per),first:'down',value:(r,c,s)=>rate(r.n,r.words,s.per),text:(r,c,s,fmt)=>figure(rate(r.n,r.words,s.per),fmt),
        title:(r,c,s,fmt)=>fmt(r.n)+(r.n===1?' hit':' hits')+' in '+fmt(r.words)+' printed words of '+r.name},
      {id:'words',label:'Printed words',first:'down',more:true,value:r=>r.words,text:(r,c,s,fmt)=>fmt(r.words)},
      shareCol,
      {id:'inVerses',label:'Verses with a hit',first:'down',more:true,value:r=>r.inVerses,text:(r,c,s,fmt)=>fmt(r.inVerses)+' of '+fmt(r.verses)},
      {id:'inChapters',label:'Chapters with a hit',first:'down',more:true,value:r=>r.inChapters,text:(r,c,s,fmt)=>fmt(r.inChapters)+' of '+fmt(r.chapters)}],
    // A spelling's or a dictionary word's rate is by the printed words of everything searched.
    Items:[name,hitsCol,
      {id:'rate',label:s=>per(s.per),first:'down',value:(r,c,s)=>rate(r.n,c.words,s.per),text:(r,c,s,fmt)=>figure(rate(r.n,c.words,s.per),fmt),
        title:(r,c,s,fmt)=>fmt(r.n)+(r.n===1?' hit':' hits')+' in the '+fmt(c.words)+' printed words searched'},
      shareCol,
      {id:'books',label:'Books',first:'down',more:true,value:r=>r.books,text:(r,c,s,fmt)=>fmt(r.books)+' of '+fmt(c.books)},
      {id:'chapters',label:'Chapters',first:'down',more:true,value:r=>r.chapters,text:(r,c,s,fmt)=>fmt(r.chapters)+' of '+fmt(c.chapters)},
      {id:'tags',label:'Tags in the parse',first:'up',more:true,value:r=>r.tags.map(t=>t[0]).join(' '),text:(r,c,s,fmt)=>r.tags.map(t=>t[0]+' '+fmt(t[1])).join(', ')},
      {id:'spread',label:'Spread by book',first:'up',more:true,value:r=>r.spread,text:r=>r.spread==null?'':r.spread.toFixed(2),
        title:(r,c,s,fmt)=>r.spread==null?'':'From '+fmt(r.n)+(r.n===1?' hit':' hits')+' over '+fmt(c.books)+' books. Near 0: spread as the sizes of the books would lead one to expect. The higher the value, the more the hits gather in few or small books. With few hits the value is high of itself.'}]
  };
  // The columns of a table as the state has them: the plain ones, and the ticked ones of "more". With rates
  // switched on, a table of books also shows what each rate was divided by.
  function columns(kind,state,all=sets[kind]){
    if(!all)throw Error('No such table: '+kind);
    const on=new Set(state.cols);
    return all.filter(c=>c.id==='rate'?state.show==='rate'||kind==='Books':!c.more||on.has(c.id)||(kind==='Books'&&c.id==='words'&&state.show==='rate'));
  }
  // A column of the page's own, for a table whose rows are not made here (pairs, verses, a score).
  const column=(id,label,value,{first='down',text,more=false,title}={})=>({id,label,first,more,title,value,text:text||((r,c,s,fmt)=>{const x=value(r,c,s);return typeof x==='number'?fmt(x):String(x??'')})});
  // What the page prints where it explains the spread column.
  const about={spread:'Spread by book: for each book, its share of the hits less its share of the printed words; the differences, taken without their sign, are added up, halved, and divided by 1 minus the smallest book’s share of the words (Gries 2008, p. 415; Lijffijt and Gries 2012, pp. 147–149). Near 0, the hits are spread as the sizes of the books would lead one to expect; the higher the value, the more they gather in few or small books. With few hits the value is high of itself, so read it beside the number of hits. Books without a hit are counted. Another unit than the book gives another number.'};

  // ---- the state ---------------------------------------------------------------------------------------------
  const blank=()=>({by:'',dir:'',show:'count',per:BASE,only:'',least:0,zeros:true,tags:[],cols:[]});
  // A click on a column head: its own order, then the other way, then the table's own order again.
  function next(state,id,all){
    const c=all.find(c=>c.id===id);if(!c)return state;
    if(state.by!==id)return {...state,by:id,dir:c.first};
    if(state.dir===c.first)return {...state,dir:c.first==='up'?'down':'up'};
    return {...state,by:'',dir:''};
  }
  // Rows in the order asked for. Rows equal in that column keep the order they came in, so the table's own
  // order decides between them; a row without a value stands last whichever way the column runs.
  function order(rows,state,all,ctx){
    const c=all.find(c=>c.id===state.by);if(!c)return rows.slice();
    const sign=state.dir==='down'?-1:1;
    return rows.map((r,i)=>[r,i,c.value(r,ctx,state)]).sort((a,b)=>{
      const x=a[2],y=b[2],nx=x==null||x==='',ny=y==null||y==='';
      if(nx||ny)return nx-ny||a[1]-b[1];
      return sign*(typeof x==='string'?x.localeCompare(y,'en'):x-y)||a[1]-b[1];
    }).map(x=>x[0]);
  }
  // "Only rows with…": letters are looked for anywhere in the name; with * (any letters) or ? (one letter) the
  // whole name must fit, as in the search box.
  function fits(text){
    const t=fold(text).trim();if(!t)return ()=>true;
    if(!/[*?]/.test(t))return name=>fold(name).includes(t);
    const re=new RegExp('^'+t.split('').map(ch=>ch==='*'?'.*':ch==='?'?'.':ch.replace(/[.+^${}()|[\]\\\/]/g,'\\$&')).join('')+'$','u');
    return name=>re.test(fold(name));
  }
  // The rows left by the filter, and how many it hides. Totals and denominators are not its business.
  function keep(rows,state){
    const ok=fits(state.only),tags=new Set(state.tags);
    const out=rows.filter(r=>ok(r.name)&&(r.n??0)>=state.least&&(state.zeros||(r.n??0)>0)&&(!tags.size||(r.tags||[]).some(t=>tags.has(t[0]))));
    return {rows:out,hidden:rows.length-out.length};
  }
  const filtered=state=>!!(state.only.trim()||state.least>0||!state.zeros||state.tags.length);

  // The state from a link and into one. Only what differs from a blank state is written; anything unknown or
  // out of range in a link is dropped, not guessed at.
  function read(params,all){
    const s=blank(),ids=new Set((all||[]).map(c=>c.id)),get=k=>params.get(k)||'';
    if(ids.has(get('by'))&&/^(up|down)$/.test(get('dir'))){s.by=get('by');s.dir=get('dir')}
    if(get('show')==='rate')s.show='rate';
    if(BASES.includes(+get('per')))s.per=+get('per');
    s.only=get('only').slice(0,60);
    if(/^\d{1,7}$/.test(get('least')))s.least=+get('least');
    if(get('zeros')==='0')s.zeros=false;
    s.tags=get('tags').split(',').filter(t=>/^[A-Z]{1,6}$/.test(t));
    s.cols=get('cols').split(',').filter(c=>ids.has(c)&&all.find(x=>x.id===c).more);
    return s;
  }
  function write(state,params){
    const b=blank(),put=(k,v,on)=>{if(on)params.set(k,v);else params.delete(k)};
    put('by',state.by,!!state.by);put('dir',state.dir,!!state.by);
    put('show','rate',state.show==='rate');put('per',String(state.per),state.per!==b.per);
    put('only',state.only.trim(),!!state.only.trim());put('least',String(state.least),state.least>0);
    put('zeros','0',!state.zeros);put('tags',state.tags.join(','),state.tags.length>0);put('cols',state.cols.join(','),state.cols.length>0);
    return params;
  }
  // The next state for a control that was changed: {t,value,checked} are the control's data-t, value and checked.
  function change(state,{t,value,checked}){
    const flip=(list,v)=>checked?[...new Set([...list,v])]:list.filter(x=>x!==v);
    if(t==='only')return {...state,only:String(value).slice(0,60)};
    if(t==='least')return {...state,least:/^\d{1,7}$/.test(String(value))?+value:0};
    if(t==='zeros')return {...state,zeros:!!checked};
    if(t==='per')return BASES.includes(+value)?{...state,per:+value}:state;
    if(t==='col')return {...state,cols:flip(state.cols,String(value))};
    if(t==='tag')return {...state,tags:flip(state.tags,String(value))};
    if(t==='show')return {...state,show:value==='rate'?'rate':'count'};
    if(t==='reset')return blank();
    return state;
  }

  // ---- what the page draws -----------------------------------------------------------------------------------
  const arrow=(c,state)=>state.by!==c.id?'':state.dir==='up'?' ▲':' ▼';
  const sorted=(c,state)=>state.by!==c.id?'none':state.dir==='up'?'ascending':'descending';
  function head(cols,state,esc,fmt=String){
    return cols.map(c=>{
      const l=typeof c.label==='function'?per(state.per,fmt):c.label;
      return '<span role="columnheader" aria-sort="'+sorted(c,state)+'"><button class="tb-h" data-by="'+esc(c.id)+'" title="Sort by '+esc(l.toLowerCase())+'">'+esc(l)+
        '<span class="tb-a" aria-hidden="true">'+arrow(c,state)+'</span></button></span>';
    }).join('');
  }
  // One cell: the text, and for a rate or a share what it was reckoned from.
  function cell(c,row,ctx,state,esc,fmt=String){
    const t=c.text(row,ctx,state,fmt),tip=c.title?c.title(row,ctx,state,fmt):'';
    return '<span class="tb-c'+(c.id==='name'?' name':'')+'"'+(tip?' title="'+esc(tip)+'"':'')+'>'+esc(t)+'</span>';
  }
  // The switch every reader sees.
  function toggle(state,esc,fmt=String){
    const b=(v,l)=>'<button data-t="show" value="'+v+'" aria-pressed="'+(state.show===v)+'">'+esc(l)+'</button>';
    return '<span class="tb-show" role="group" aria-label="Numbers shown">'+b('count','Count')+b('rate',per(state.per,fmt))+'</span>';
  }
  // The measure that the bar of a row follows, between 0 and 1 of the largest row shown.
  function bar(row,rows,kind,ctx,state){
    const of=r=>state.show==='rate'?(rate(r.n,kind==='Books'?r.words:ctx.words,state.per)||0):r.n;
    const max=rows.reduce((m,r)=>Math.max(m,of(r)),0);return max>0?of(row)/max:0;
  }
  // The closed line with the power features. tags: the tags that occur in this table, for the tag filter.
  function options(kind,state,esc,fmt=String,{tags=[]}={}){
    const all=sets[kind]||[],more=all.filter(c=>c.more),on=new Set(state.cols),picked=new Set(state.tags);
    return '<details class="tb-more"'+(filtered(state)||state.cols.length||state.per!==BASE?' open':'')+'><summary>Table options</summary><div class="tb-opts">'+
      '<label>Only rows with <input data-t="only" type="search" maxlength="60" value="'+esc(state.only)+'" placeholder="letters, * for any" aria-label="Only rows whose name has these letters"></label>'+
      '<label>At least <input data-t="least" type="number" min="0" step="1" value="'+(state.least||'')+'" aria-label="Fewest hits a row must have"> hits</label>'+
      (kind==='Books'?'<label><input data-t="zeros" type="checkbox"'+(state.zeros?' checked':'')+'> Show books without a hit</label>':'')+
      '<label>Rate per <select data-t="per" aria-label="Printed words a rate is reckoned for">'+BASES.map(b=>'<option value="'+b+'"'+(b===state.per?' selected':'')+'>'+esc(fmt(b))+'</option>').join('')+'</select> printed words</label>'+
      (more.length?'<fieldset><legend>More columns</legend>'+more.map(c=>'<label><input data-t="col" type="checkbox" value="'+esc(c.id)+'"'+(on.has(c.id)?' checked':'')+'> '+esc(c.label)+'</label>').join('')+'</fieldset>':'')+
      (tags.length>1?'<fieldset><legend>Show rows containing these tags</legend>'+tags.map(t=>'<label><input data-t="tag" type="checkbox" value="'+esc(t)+'"'+(picked.has(t)?' checked':'')+'> '+esc(t)+'</label>').join('')+' <span class="tb-say">Counts include every tag in the row.</span></fieldset>':'')+
      '</div></details>'+(changed(state)?' <button class="tb-reset" data-t="reset">Reset table</button>':'');
  }
  const changed=state=>JSON.stringify(state)!==JSON.stringify(blank());
  // Why a table is empty: the search found nothing, or the filter hides every row. The two must not look alike.
  function empty(all,shown){return shown?'':all?'The filter hides all '+all+(all===1?' row':' rows')+'. Change it under Table options, or reset the table.':'Nothing to list: the search has no hits here.'}
  // What stands under a table when rows are hidden, so that nobody takes a part for the whole.
  function note(kind,shown,hidden,ctx,state,fmt=String){
    const base=fmt(state.per||BASE);
    const what=(kind==='Books'?'How often the search matches for every '+base+' printed words of each book.':'How often each row is matched for every '+base+' of the '+fmt(ctx.words)+' printed words searched.')
      ,many=ctx.same>0?'Some printed words contain several matches. Counting each such word once would reduce the total by '+fmt(ctx.same)+'.':'';
    // The rate is explained wherever its column shows: in Books always, elsewhere when rates are asked for.
    return [hidden?fmt(shown)+' of '+fmt(shown+hidden)+' rows shown. Hidden rows still count in every total and share.':'',kind==='Books'||state.show==='rate'?what:'',many].filter(Boolean).join(' ');
  }
  const tagsOf=rows=>[...new Set(rows.flatMap(r=>(r.tags||[]).map(t=>t[0])))].sort();
  // The explanation of the spread column. For a search of the whole text, books (rows of byBook) adds what the
  // value would be with every hit in the longest book and in the shortest, reckoned here from their sizes.
  function explain(books){
    const cut='gather in few or small books.';if(!books||books.length<2)return about.spread;
    const by=[...books].sort((a,b)=>b.words-a.words),long=by[0],short=by[by.length-1];
    const alone=k=>spread(books.map(b=>({n:b===k?1:0,size:b.words}))).norm,two=x=>x>=0.995?'1':x.toFixed(2);
    return about.spread.replace(cut,cut+' If every hit stood in '+long.name+', the longest book, the value would be '+two(alone(long))+'; if every hit stood in '+short.name+', the shortest, it would be '+two(alone(short))+'.');
  }
  return {BASES,BASE,sets,about,explain,blank,changed,rate,figure,share,per,byBook,byItem,scope,spread,column,columns,next,order,fits,keep,filtered,empty,read,write,change,head,cell,toggle,bar,options,note,tagsOf};
})();
if(typeof module!=='undefined')module.exports=makeTables;
