'use strict';
// The builder and the page use the same list. Only declared options travel in links.
const Studies=(()=>{
  // Keep the loader identity stable so reopening the dialog can reuse its list.
  const offered=async()=>{await script('blank-data');return BlankData};
  const views=[
    {id:'pairs',title:'Word pairs',make:o=>makePairs(o),
      fields:{tab:'text',pair:'text',list:'text',kind:'text',join:'text',least:'number',sort:'text',rev:'flag',more:'number',word:'text'}},
    {id:'names',title:'Names',make:o=>makeNames(o),
      fields:{name:'text',unit:'text',order:'text',least:'number',sort:'text',rev:'flag',more:'number'}},
    {id:'repeats',title:'Repeated passages',needs:['compare'],make:o=>makeRepeats(o),
      fields:{places:'number',chapters:'flag',where:'text',order:'text',group:'flag'}},
    {id:'changes',title:'What changed?',needs:['compare','repeats'],make:o=>makeChanges({...o,compare:makeCompare,repeats:makeRepeats}),
      fields:{what:'text',chapters:'flag',order:'text',pair:'passages'}},
    {id:'repetitions',title:'Repetitions',make:options=>makeRepetitions(options),
      fields:{kind:'text',unit:'text',window:'number',least:'number',order:'text',more:'number',
        common:'flag',skip:'flag',from:'pair'}},
    {id:'blank',title:'Fill the gap',make:options=>makeBlank({...options,offered}),
      fields:{frame:'text',other:'text',cls:'text',by:'text',order:'text',more:'number',
        found:'flag',shown:'number',stops:'flag',books:'flag',cell:'text'},
      table:v=>v.figures().books?v.bookTable():v.table()}
  ];
  const context={span:'number',by:'text',order:'text',stops:'flag',rows:'number'};
  const results=[
    {id:'sides',title:'On either side',needs:['blank'],make:o=>makeSides(o),fields:context},
    {id:'usual',title:'Words in common',needs:['blank','sides'],make:o=>makeUsual(o),fields:{...context,numbers:'flag'}},
    {id:'lit',title:'Places in the chapter',make:o=>makeLit(o),fields:{book:'text',chapter:'text',verse:'text',only:'flag'}},
    {id:'company',title:'The company it keeps (graph)',make:o=>makeCompany(o),
      fields:{span:'number',min:'number',top:'number',own:'flag',all:'flag',pick:'text',tie:'text'}}
  ];
  function read(view,params){
    const options={};
    for(const [key,type] of Object.entries(view.fields)){
      if(!params.has(key))continue;
      const raw=params.get(key);
      if(type==='text'){options[key]=raw;continue}
      if(type==='flag'&&/^[01]$/.test(raw)){options[key]=raw==='1';continue}
      if(type==='number'&&/^\d+$/.test(raw)&&Number.isSafeInteger(+raw)){options[key]=+raw;continue}
      if((type==='pair'||type==='passages')&&raw.split(',').length===(type==='pair'?2:8)
          &&raw.split(',').every(x=>/^\d+$/.test(x)&&Number.isSafeInteger(+x))){
        options[key]=raw.split(',').map(Number);continue;
      }
      throw Error('Invalid '+key+' in this link.');
    }
    return options;
  }
  function link(view,state,book,edition,mode){
    const p=new URLSearchParams({study:view.id,book,edition,mode});
    for(const key of Object.keys(view.fields)){
      const value=state[key];
      if(value!=null)p.set(key,typeof value==='boolean'?Number(value):String(value));
    }
    return '#'+p;
  }
  // Namespace result settings so book and order do not overwrite search scope or sorting.
  function resultLink(spec,state,search){
    const p=new URLSearchParams(search.slice(1));
    p.set('study',spec.id);
    for(const k of Object.keys(spec.fields)){
      const v=state[k];
      if(v!=null)p.set('r.'+k,typeof v==='boolean'?Number(v):v);
    }
    if(spec.id==='sides')for(const pin of state.pins)p.append('r.pin',makeSides.pinText(pin));
    return '#'+p;
  }
  function resultOptions(spec,params){
    const p=new URLSearchParams();
    for(const [k,v] of params)if(k.startsWith('r.'))p.append(k.slice(2),v);
    const options=read(spec,p);
    if(spec.id==='sides')options.pins=makeSides.readPins(p.getAll('pin'),options.span);
    return options;
  }
  return {views,results,read,link,resultLink,resultOptions};
})();
if(typeof module!=='undefined')module.exports=Studies;
