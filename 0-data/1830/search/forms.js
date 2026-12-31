'use strict';
// One spelling or every form: a switch for the search box (F210; Stan, 30 Dec 2026: "searching on smite and
// having it only pull that form vs. all forms smote, smitten, etc."). ClAM, 2026-12-30.
// For a search of one word, of lemma:x, or of lemma:x form:y, the page shows the spelling with its count, the
// dictionary word it belongs to with the count of all its forms, and every form found in the text with its
// own count. Each is a button that runs a search in the page's own language (smite · lemma:smite ·
// lemma:smite form:smote), so what a button says is what its search finds.
// Nothing is stored: the forms are counted from the loaded text. Which spellings belong to one dictionary word
// comes from the parse (lemma), and the page says so. A spelling that belongs to two words gets a line for each.
// The page gives run(query). makeForms.family() counts without drawing.
const makeForms=(()=>{
  const word=/^[\p{L}\p{N}’'-]+$/u,low=s=>s.toLowerCase().replaceAll('’',"'");
  const find=(verses,q)=>Concordance.windows(verses,q,false).hits;
  const printed=h=>h.display?.form??h.t.form;
  // What kind of search this is, or null when the switch has nothing to say about it.
  function read(query){
    const q=query.trim().replace(/\s+/g,' ');
    if(word.test(q))return {mode:'word',typed:q};
    const m=/^lemma:([\p{L}\p{N}’'-]+)((?: pos:[A-Z]+)?)(?: (?:form|printed):([\p{L}\p{N}’'-]+))?$/u.exec(q);
    return m?{mode:m[3]?'form':'lemma',lemma:low(m[1]),pos:m[2],typed:m[3]||null}:null;
  }
  // One dictionary word in the text: all its hits, and its forms by count.
  function one(verses,lemma,pos=''){
    const q='lemma:'+lemma+pos,hits=find(verses,q),by=new Map();
    // Split a token spelling only when the full printed word can identify every occurrence.
    const longer=new Set(),inner=new Set();
    for(const {v,t} of hits){
      const w=v.words[t.w];
      if(w.first!==t.i)inner.add(low(t.form));
      else if(w.end!==t.end)longer.add(low(t.form));
    }
    for(const h of hits){
      const token=low(h.t.form),full=longer.has(token)&&!inner.has(token);
      const f=full?h.v.words[h.t.w].form:printed(h),k=low(f);
      let e=by.get(k);if(!e)by.set(k,e={key:k,n:0,spelt:new Map(),full});
      e.n++;e.spelt.set(f,(e.spelt.get(f)||0)+1);
    }
    const forms=[...by.values()].sort((a,b)=>b.n-a.n||a.key.localeCompare(b.key,'en'))
      .map(e=>({form:[...e.spelt].sort((a,b)=>b[1]-a[1]||a[0].localeCompare(b[0],'en'))[0][0],key:e.key,n:e.n,q:q+(e.full?' printed:':' form:')+e.key}));
    // The dictionary word is written as the text prints it (Nephi, not nephi) when the text prints it at all.
    return {lemma,name:forms.find(f=>f.key===lemma)?.form??lemma,q,n:hits.length,forms};
  }
  function family({verses,query,hits}){
    const r=read(query);if(!r)return null;
    if(r.mode==='word'){
      if(!hits.length)return null;
      // The dictionary words this spelling belongs to, the one with most of its hits first.
      const count=new Map();
      for(const h of hits)if(!h.linked?.length){const l=low(h.t.lemma);if(word.test(l))count.set(l,(count.get(l)||0)+1)}
      const words=[...count].sort((a,b)=>b[1]-a[1]||a[0].localeCompare(b[0],'en')).map(([l,n])=>({...one(verses,l),here:n}));
      // A spelling the parse splits into two words (cannot) has no dictionary word of its own: nothing to switch.
      if(!words.length)return null;
      return {mode:'word',typed:r.typed,key:low(r.typed),exact:{q:r.typed,n:hits.length},words};
    }
    const w=one(verses,r.lemma,r.pos);if(!w.n)return null;
    // The way back to one spelling: the dictionary word's own spelling when the text prints it, or the form in use.
    const key=r.typed?low(r.typed):r.lemma,own=w.forms.find(f=>f.key===key);
    if(r.typed&&(!own||own.n!==hits.length))return null;
    const exactQuery=r.typed?query.trim():r.pos?own?.q:own?.key;
    return {mode:r.mode,typed:r.typed,key:r.typed?key:null,exact:own?{q:exactQuery,n:r.typed||r.pos?own.n:find(verses,own.key).length,form:own.form}:null,words:[{...w,here:w.n}]};
  }
  function make({root,esc,fmt,run}){
    root.addEventListener('click',e=>{const b=e.target.closest?.('[data-q]');if(b&&b.getAttribute('aria-pressed')!=='true')run(b.dataset.q)});
    const button=(q,on,inner,title)=>'<button data-q="'+esc(q)+'" aria-pressed="'+on+'"'+(title?' title="'+esc(title)+'"':'')+'>'+inner+'</button>';
    const n=k=>' <span class="n">'+fmt(k)+'</span>';
    return {
      show(input){
        const f=family(input);
        if(!f){root.innerHTML='';root.hidden=true;return}
        root.hidden=false;
        const all=f.mode==='lemma',only=f.exact;
        // A word with a single form in the text has nothing to switch: the page says so in one line.
        if(f.words.length===1&&f.words[0].forms.length===1){
          root.innerHTML='<p class="forms-one">“'+esc(f.words[0].forms[0].form)+'” has no other form in this text.</p>';return;
        }
        let html='<div class="forms-switch" role="group" aria-label="One form or every form">';
        if(only)html+=button(only.q,!all,'Only “'+esc(f.mode==='lemma'?only.form:f.typed)+'”'+n(only.n),'Search this one spelling');
        for(const w of f.words)html+=button(w.q,all,'All forms of “'+esc(w.name)+'”'+n(w.n),'Search every form of the dictionary word '+w.name);
        html+='</div>';
        for(const w of f.words){
          html+='<div class="forms-list"><span class="note">'+(f.words.length>1?'Forms of “'+esc(w.name)+'”:':'Its forms in this text:')+'</span>'+
            w.forms.map(x=>button(x.q,!all&&x.key===f.key&&(f.mode==='form'||f.words.length===1),esc(x.form)+n(x.n),'Search only “'+x.form+'” as a form of '+w.name)).join('')+'</div>';
        }
        if(f.words.length>1)html+='<p class="note">“'+esc(f.typed)+'” is a form of more than one dictionary word: '+f.words.map(w=>fmt(w.here)+' of “'+esc(w.name)+'”').join(', ')+'.</p>';
        html+='<p class="note forms-src">Which forms belong to one dictionary word comes from the parse of this text; its accuracy on this text has not been measured.</p>';
        root.innerHTML=html;
      },
      reset(){root.innerHTML='';root.hidden=true}
    };
  }
  return Object.assign(make,{family,read});
})();
if(typeof module!=='undefined')module.exports=makeForms;
