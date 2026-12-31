'use strict';
// "Did you mean": the printed spellings closest to a word that the text does not print (F210). ClAM, 2026-12-30.
// Stan, 2026-12-30: "some sort of fuzzy search, maybe...?" A reader who types "wikedness" or "Nefi" should not get
// an empty page. Two plain measures, both our own steps:
//  - letters: how many single changes turn one spelling into the other (a letter added, left out or changed, or two
//    neighbours swapped). One change is allowed for a word of up to 4 letters, two for a longer word.
//  - sound: a rough key of how the word sounds (ph as f, c and k alike, a doubled letter once, vowels after the
//    first letter left out). Words with the same key are offered when at most three changes apart.
// The closest come first; among equally close spellings, the one printed more often. Nothing is corrected silently:
// the page always says which spelling was read for which typed word.
const makeNear=(()=>{
  const fold=x=>String(x).toLowerCase().replace(/[‘’]/g,"'");
  const kept=new WeakMap();
  // Every printed spelling with its count and the way it is most often printed.
  function index(verses){
    let ix=kept.get(verses);if(ix)return ix;
    const forms=new Map();
    for(const v of verses)for(const w of v.words){const f=fold(w.form);let e=forms.get(f);if(!e)forms.set(f,e={form:f,n:0,as:new Map()});e.n++;e.as.set(w.form,1+(e.as.get(w.form)||0))}
    const list=[...forms.values()].map(e=>({form:e.form,n:e.n,printed:[...e.as].sort((a,b)=>b[1]-a[1]||(a[0]<b[0]?-1:1))[0][0],key:sound(e.form)}));
    kept.set(verses,ix={forms:new Map(list.map(e=>[e.form,e])),list});return ix;
  }
  // The number of single changes between two spellings, or more than max when it is more than max.
  function changes(a,b,max=3){
    if(Math.abs(a.length-b.length)>max)return max+1;
    let two=null,one=Array.from({length:b.length+1},(_,j)=>j);
    for(let i=1;i<=a.length;i++){
      const cur=[i];let low=i;
      for(let j=1;j<=b.length;j++){
        let d=Math.min(one[j]+1,cur[j-1]+1,one[j-1]+(a[i-1]===b[j-1]?0:1));
        if(two&&i>1&&j>1&&a[i-1]===b[j-2]&&a[i-2]===b[j-1])d=Math.min(d,two[j-2]+1);
        cur.push(d);if(d<low)low=d;
      }
      if(low>max)return max+1;
      two=one;one=cur;
    }
    return one[b.length];
  }
  // A rough key of the sound. Our own; it is not a published scheme.
  function sound(w){
    let s=fold(w).replace(/[^a-z]/g,'');if(!s)return '';
    s=s.replace(/ph/g,'f').replace(/ck/g,'k').replace(/[cq]/g,'k').replace(/z/g,'s').replace(/[wy]/g,'').replace(/(.)\1+/g,'$1');
    const head=s[0]||'';
    return head+s.slice(1).replace(/[aeiouh]/g,'').replace(/(.)\1+/g,'$1');
  }
  // The printed spellings closest to a word. A word that is printed has none: it needs no other reading.
  function suggest(verses,word,{limit=5}={}){
    const ix=index(verses),w=fold(word).trim();
    if(w.length<3||ix.forms.has(w)||/\s/.test(w))return [];   // one or two letters are too few to guess from
    const allow=w.length<=4?1:2,key=sound(w),out=[];
    for(const e of ix.list){
      const same=key.length>1&&e.key===key,d=changes(w,e.form,same?3:allow);
      if(d<=(same?3:allow))out.push({form:e.form,printed:e.printed,n:e.n,changes:d,sound:same});
    }
    return out.sort((a,b)=>a.changes-b.changes||(b.sound-a.sound)||b.n-a.n||(a.form<b.form?-1:1)).slice(0,limit);
  }
  // A small panel for a search that found nothing: for each word of it that the text does not print, the closest
  // spellings as buttons. open({query}) runs the search with the chosen spelling in the place of the typed word.
  // A search inside one book (CodWiki, 2026-12-31: "charity" in 1 Nephi was called "not printed in this text" and
  // "cavity" offered). The spelling is first looked for in the whole text. A word that the book does not print but
  // another book does is no misspelling: the panel says where it stands and offers the search in all books. Only a
  // word that no book prints gets closest spellings, and they are taken from the whole text.
  // show({verses,query,all,scope}): verses is what was searched, all the whole text (verses when left out), scope
  // the name of the book searched ('' for all books). open({query,all}): all is true when all books are to be searched.
  function make({root,esc,fmt,open}){
    let state=null;
    const words=q=>String(q).match(/[\p{L}]+(?:['’-][\p{L}]+)*/gu)||[];
    function show({verses,query,all=verses,scope=''}){
      const plain=/^[\p{L}\s'’-]+$/u.test(String(query).trim()),rows=[],here=index(verses),whole=index(all);
      if(plain)for(const w of [...new Set(words(query))]){
        const f=fold(w);if(here.forms.has(f))continue;
        if(whole.forms.has(f)){rows.push({typed:w,elsewhere:whole.forms.get(f).n,list:[]});continue}
        const list=suggest(all,w).map(x=>({...x,here:here.forms.get(x.form)?.n||0}));if(list.length)rows.push({typed:w,list});
      }
      state={query:String(query),rows,scope};
      const guesses=rows.some(r=>r.list.length),inBook=scope&&all!==verses;
      root.innerHTML=rows.length?'<div class="near">'+(guesses?'<p class="near-lead">Did you mean</p>':'')+rows.map((r,i)=>r.elsewhere
        ?'<p class="near-row"><span class="near-typed">“'+esc(r.typed)+'” is not printed in '+esc(scope||'the part searched')+'. It is printed '+fmt(r.elsewhere)+(r.elsewhere===1?' time':' times')+' in the other books.</span> <button class="near-all">Search all books</button></p>'
        :'<p class="near-row"><span class="near-typed">“'+esc(r.typed)+'” is not printed in this text. Closest spellings:</span> '+
        r.list.map((s,k)=>'<button class="near-pick" data-i="'+i+'" data-k="'+k+'">'+esc(s.printed)+' <span class="n">'+fmt(s.n)+'</span></button>').join(' ')+'</p>').join('')+
        (guesses?'<p class="note">Spellings one or two letters away, or that sound alike by a rough rule of our own. The number is how often the spelling is printed'+(inBook?' in the whole text; a spelling that '+esc(scope)+' does not print is searched in all books':'')+'.</p>':'')+'</div>':'';
      return rows.length;
    }
    root.addEventListener?.('click',e=>{
      if(!state)return;
      if(e.target.closest?.('.near-all'))return open?.({query:state.query,all:true});
      const b=e.target.closest?.('.near-pick');if(!b)return;
      const r=state.rows[+b.dataset.i],s=r?.list[+b.dataset.k];if(!s)return;
      // the chosen spelling in the place of the typed word, wherever it stands as a whole word
      const at=new RegExp('(?<![\\p{L}\'’-])'+r.typed.replace(/[.*+?^${}()|[\]\\]/g,'\\$&')+'(?![\\p{L}\'’-])','gu');
      open?.({query:state.query.replace(at,s.printed),all:!!state.scope&&!s.here});
    });
    return {show,reset(){state=null;root.innerHTML=''},figures:()=>state};
  }
  return Object.assign(make,{suggest,changes,sound,index});
})();
if(typeof module!=='undefined')module.exports=makeNear;
