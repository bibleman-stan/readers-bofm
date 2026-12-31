'use strict';
// Signpost words (F210, round two). ClAM, 2026-12-31.
// "Therefore", "but", "if", "moreover": words that can join one statement to another. The page finds them, in five
// groups, counts them by book and lays out one chapter as the row of its signposts. It does not decide what a word
// does in a verse: a group says what the word can do, and the page says so.
//
// The groups and the words are ClWiki's and CodWiki's (wiki, research/audits/2026-12-31-f210-sources/
// clwiki-signposts.md, section 7): the adverbs after Quirk and others 1985, pp. 634-36, the conjunctions after
// Webber and others 2019, pp. 55-64. Quirk p. 1120, note [a], gives the meaning of "wherefore"; placing it under
// Result is our step, as is the grouping (ClWiki's wording, 2026-12-31).
//
// Where the word stands (CodWiki's test, our step after Quirk p. 643), on the public parse (form, upos, head,
// relation):
//  1. the signpost hangs directly on the head of a clause: root, advcl, ccomp, csubj, xcomp, acl with relatives,
//     parataxis, or a conj that is a verb or has a subject, copula or auxiliary of its own; a signpost of several
//     words is tested as one: every word of it that hangs outside it hangs on that one head;
//  2. "opens its clause": no word of that clause (the head and all that hangs under it) stands before the signpost,
//     except punctuation and a joining word (cc) of the same head;
//  3. "among the opening words": a mark or discourse word of the same head may stand before it as well;
//  4. "anywhere": every place where the word is printed, less what the wording leaves out (below).
// Left out by the wording, in every setting: "yet" after "as" (as yet); "for" that is not tagged a conjunction, and
// "for" before the "to" of an infinitive (for to); "so" where the parse joins a following "that" to it as one
// expression (fixed; it is counted as "so that": CodWiki, 2026-12-31, on 1 Nephi 4:32); and "if" after
// "as" and "though" after "as" (as if, as though: comparisons; ClAM's step, ClWiki's yes 2026-12-31).
// Nothing here reads feats, the Text-Fabric set or any note. The page gives lines(hits,label).
const makeSignposts=(()=>{
  const low=s=>s.toLowerCase();
  // [word, ticked at the start, a remark]
  const GROUPS=[
    {key:'result',name:'Result',words:[['therefore',1],['wherefore',1],['thus',1],['accordingly',1],['so',0,'often manner'],['so that',0,'result or purpose']]},
    {key:'contrast',name:'Contrast',words:[['but',1],['nevertheless',1],['yet',1,'not “as yet”'],['notwithstanding',1],['though',1,'not “as though”'],['although',1],['on the other hand',1]]},
    {key:'reason',name:'Reason',words:[['because',1],['for',1,'as a conjunction; not “for to”'],['since',0,'often time']]},
    {key:'condition',name:'Condition',words:[['if',1,'not “as if”'],['unless',1],['or else',1],['otherwise',0],['lest',0,'what someone seeks to prevent']]},
    {key:'adding',name:'Adding a point or turning to another',short:'Adding or turning',words:[['moreover',1],['also',1],['likewise',1],['in the first place',1],['secondly',1],['finally',1],['now',0,'often “at this time”'],['again',0,'often “once more”'],['then',0,'often time']]}
  ].map((g,i)=>({...g,i,short:g.short||g.name,words:g.words.map(([word,on,say])=>({word,on:!!on,say:say||'',parts:word.split(' ')}))}));
  const WORDS=new Map();for(const g of GROUPS)for(const w of g.words)WORDS.set(w.word,{...w,group:g});
  const SETTINGS=[['opens','Opens its clause'],['among','Among the opening words'],['anywhere','Anywhere']];
  const FLOOR=300; // a chapter of fewer printed words is not named as the one where the words stand thickest
  // by its first word, the signposts that can start there, the longest first
  const STARTS=new Map();
  for(const w of WORDS.values()){const f=w.parts[0];if(!STARTS.has(f))STARTS.set(f,[]);STARTS.get(f).push(w)}
  for(const list of STARTS.values())list.sort((a,b)=>b.parts.length-a.parts.length);

  const kids=t=>t.kids||[];
  const clausal=h=>['root','ccomp','xcomp','parataxis'].includes(h.rel)||/^(acl|advcl|csubj)/.test(h.rel)||
    (h.rel==='conj'&&(h.pos==='VERB'||kids(h).some(k=>/^(nsubj|csubj|cop|aux)/.test(k.rel))));
  // 2: opens its clause; 1: among the opening words only; 0: neither. toks are the words of one signpost, in order.
  function place(toks){
    const inside=new Set(toks);let h=null;
    for(const t of toks){if(inside.has(t.parent))continue;if(!t.parent||(h&&t.parent!==h))return 0;h=t.parent}
    if(!h||!clausal(h))return 0;
    const first=toks[0].i;let grade=2;const todo=[h];
    while(todo.length){
      const k=todo.pop();for(const c of kids(k))todo.push(c);
      if(k.i>=first||inside.has(k)||k.pos==='PUNCT')continue;
      if(k.parent===h&&k.rel==='cc')continue;
      if(k.parent===h&&(k.rel==='mark'||k.rel==='discourse')){grade=1;continue}
      return 0;
    }
    return grade;
  }
  // Whether the wording at token j of the verse is this signpost; the tokens of it, or null.
  function wording(v,j,w){
    const T=v.tokens,toks=[];
    for(let n=0;n<w.parts.length;n++){const t=T[j+n];if(!t||low(t.form)!==w.parts[n]||(n&&t.w!==T[j+n-1].w+1))return null;toks.push(t)}
    const t=T[j],before=T[j-1],after=T[j+1];
    if(w.word==='yet'&&before&&low(before.form)==='as')return null;
    if((w.word==='if'||w.word==='though')&&before&&low(before.form)==='as')return null;
    if(w.word==='so that'&&!(toks[1].rel==='fixed'&&toks[1].parent===t))return null;
    if(w.word==='for'&&(t.pos!=='SCONJ'||(after&&low(after.form)==='to'&&after.pos==='PART')))return null;
    return toks;
  }
  // Every signpost of the verses, in the order of the text: a hit {v,t,last,display,linked} with its word, its
  // group and where it stands (place 2, 1 or 0).
  const kept=new WeakMap();
  function find(verses){
    let all=kept.get(verses);if(all)return all;all=[];
    for(const v of verses){const T=v.tokens;
      for(let j=0;j<T.length;j++){const list=STARTS.get(low(T[j].form));if(!list)continue;
        for(const w of list){const toks=wording(v,j,w);if(!toks)continue;
          all.push({v,t:toks[0],last:toks[toks.length-1].w,display:toks[0],linked:[],word:w.word,group:w.group.key,place:place(toks)});
          j+=toks.length-1;break}
      }
    }
    kept.set(verses,all);return all;
  }
  const stands=(h,setting)=>setting==='opens'?h.place===2:setting==='among'?h.place>=1:true;
  const start=()=>new Set([...WORDS.values()].filter(w=>w.on).map(w=>w.word));
  // For a card of one verse (number i in the whole text): its signpost words under a setting (at the start the page's
  // own: the words ticked at the start, where they open their clause), one entry for each group that has one, in the
  // order of the groups. Each has a number (the places), a sentence, and hits and a label for the page's lines. The
  // sentence names the group as what the words can do, as the page does: it does not say what a word does here.
  const WHERE={opens:'where the word opens its clause',among:'where the word is among the opening words of its clause',anywhere:'wherever the word stands'};
  function about(all,i,setting='opens',words=start()){
    if(!WHERE[setting])throw Error('The setting is opens, among or anywhere.');
    const v=all[i],here=find(all).filter(h=>h.v===v&&stands(h,setting)&&words.has(h.word)),out=[];
    for(const g of GROUPS){
      const hs=here.filter(h=>h.group===g.key);if(!hs.length)continue;
      const names=[...new Set(hs.map(h=>h.word))];
      out.push({group:g.key,name:g.name,words:names,count:hs.length,label:g.name+': '+v.book+' '+v.ref,hits:()=>hs,
        say:'Signpost words of the group “'+g.name+'”: '+names.map(w=>'“'+w+'”').join(', ')+' (counted '+WHERE[setting]+').'});
    }
    return out;
  }
  // For each word its hits under the setting.
  function tally(found,setting){
    const by=new Map([...WORDS.keys()].map(w=>[w,[]]));
    for(const h of found)if(stands(h,setting))by.get(h.word).push(h);
    return by;
  }
  const chapterOf=v=>v.ref.split(':')[0];
  // The books and the chapters of the verses with their printed words.
  const sized=new WeakMap();
  function sizes(verses){
    let s=sized.get(verses);if(s)return s;
    const books=[],chapters=[],bk=new Map(),ch=new Map();let words=0;
    for(const v of verses){
      let b=bk.get(v.book);if(!b){bk.set(v.book,b={book:v.book,words:0});books.push(b)}
      const key=v.book+' '+chapterOf(v);let c=ch.get(key);if(!c){ch.set(key,c={key,book:v.book,chapter:chapterOf(v),words:0});chapters.push(c)}
      b.words+=v.words.length;c.words+=v.words.length;words+=v.words.length;
    }
    sized.set(verses,s={books,chapters,bk,ch,words});return s;
  }
  // The words after a signpost: from its first word on, at most more further words, and no further than the first
  // full stop, question mark, exclamation mark, colon or semicolon.
  function after(h,more=11){
    const v=h.v,W=v.words;let b=h.last,cut=false;
    while(b<W.length-1&&b-h.last<more&&!/[.?!:;]/.test(v.text.slice(W[b].end,W[b+1].start)))b++;
    if(b<W.length-1&&!/[.?!:;]/.test(v.text.slice(W[b].end,W[b+1].start)))cut=true;
    return {own:v.text.slice(W[h.t.w].start,W[h.last].end),rest:v.text.slice(W[h.last].end,W[b].end),cut};
  }

  function make({root,esc,fmt,lines}){
    let input=null,state=null,opens=[],made=null;
    const keep=(hits,label)=>opens.push({hits,label})-1;
    const places=n=>fmt(n)+(n===1?' place':' places');
    const rate=(n,words)=>words?n*10000/words:0;
    const shown=(n,words)=>state.show==='rate'?(words?(Math.round(rate(n,words)*10)/10).toFixed(1):''):fmt(n);
    const where=()=>state.setting==='opens'?'opening its clause':state.setting==='among'?'among the opening words of its clause':'anywhere';
    function compute(){
      const found=find(input.verses),by=tally(found,state.setting),size=sizes(input.verses);
      const on=found.filter(h=>stands(h,state.setting)&&state.on.has(h.word));
      const groups=GROUPS.map(g=>({g,hits:on.filter(h=>h.group===g.key)}));
      // the columns of the table by book: the five groups, or the words of one group
      const one=GROUPS.find(g=>g.key===state.cols);
      const cols=one?one.words.map(w=>({name:w.word,label:'“'+w.word+'”',hits:by.get(w.word),off:!state.on.has(w.word)}))
        :groups.map(x=>({name:x.g.short,label:x.g.name,hits:x.hits,i:x.g.i}));
      const rows=size.books.map(b=>({book:b.book,words:b.words,cells:cols.map(c=>c.hits.filter(h=>h.v.book===b.book)),all:(one?on.filter(h=>h.group===one.key):on).filter(h=>h.v.book===b.book)}));
      // the chapters, each with the ticked signposts in it
      const inCh=new Map();for(const h of on){const k=h.v.book+' '+chapterOf(h.v);if(!inCh.has(k))inCh.set(k,[]);inCh.get(k).push(h)}
      const chapters=size.chapters.map(c=>({...c,hits:inCh.get(c.key)||[]}));
      const fit=chapters.some(c=>c.words>=FLOOR)?chapters.filter(c=>c.words>=FLOOR):chapters;
      const thick=fit.filter(c=>c.hits.length).sort((a,b)=>b.hits.length/b.words-a.hits.length/a.words||a.words-b.words).slice(0,5);
      const chapter=chapters.find(c=>c.key===state.chapter)||thick[0]||chapters[0]||null;
      return {found,by,size,on,groups,one,cols,rows,chapters,thick,chapter,floor:fit.length<chapters.length};
    }
    function draw(){
      opens=[];
      if(!input){root.innerHTML='';made=null;return}
      const m=made=compute(),{by,size,on,groups,one,cols,rows,chapters,thick,chapter}=m;
      const lead='<p class="lead">Words that may signal a conclusion, contrast or other turn in the argument.</p>'+
        '<p class="second">These words can join one statement to another in this way. Whether a word does so in a certain verse is for the reader to judge; the page only finds the words.</p>';
      if(!size.words){root.innerHTML=lead+'<p class="note">There is no text to look in.</p>';return}
      const setting='<div class="sp-tools"><span class="sp-ask">Where the word stands:</span> <span class="tb-show sp-set" role="group" aria-label="Where the word stands">'+
        SETTINGS.map(([k,n])=>'<button data-setting="'+k+'" aria-pressed="'+(state.setting===k)+'">'+n+'</button>').join('')+'</span></div>';
      const count='<p class="sp-count">'+(on.length?'<button class="sp-open" data-n="'+keep(on,'Signpost words, '+where())+'">'+places(on.length)+'</button>':'No place')+' in '+fmt(size.words)+' printed words'+
        (on.length?': about one for every '+fmt(Math.round(size.words/on.length))+' words':'')+'. Counted: the ticked words, '+where()+'.</p>';
      const max=Math.max(1,...[...by.values()].map(a=>a.length));
      const box=({g,hits})=>'<section class="sp-g" data-group="'+g.key+'"><h3>'+
        (hits.length?'<button class="sp-open" data-n="'+keep(hits,g.name+', '+where())+'">'+esc(g.name)+'</button>':esc(g.name))+' <span class="n">'+fmt(hits.length)+'</span></h3><ul>'+
        g.words.map(w=>{const a=by.get(w.word),ticked=state.on.has(w.word);
          return '<li'+(ticked?'':' class="off"')+'><label><input type="checkbox" data-word="'+esc(w.word)+'"'+(ticked?' checked':'')+'> '+esc(w.word)+'</label> '+
            (a.length?'<button class="sp-n" data-n="'+keep(a,'“'+w.word+'”, '+where())+'" aria-label="'+esc(w.word)+': read the '+places(a.length)+'">'+fmt(a.length)+'</button>':'<span class="sp-n none">0</span>')+
            (w.say?' <small>'+esc(w.say)+'</small>':'')+'<div class="sp-track"><div style="width:'+100*a.length/max+'%"></div></div></li>'}).join('')+'</ul></section>';
      // by book
      const cell=(hits,words,label,off)=>'<td'+(off?' class="off"':'')+'>'+(hits.length?'<button class="sp-c" data-n="'+keep(hits,label)+'"'+(state.show==='rate'?' title="'+places(hits.length)+'"':'')+'>'+shown(hits.length,words)+'</button>':state.show==='rate'?'0.0':'0')+'</td>';
      const allCol=one?on.filter(h=>h.group===one.key):on;
      const table='<h3 class="sp-h">By book</h3><div class="sp-tools"><label>Columns: <select data-set="cols"><option value="">The five groups</option>'+
        GROUPS.map(g=>'<option value="'+g.key+'"'+(state.cols===g.key?' selected':'')+'>The words of “'+esc(g.name)+'”</option>').join('')+'</select></label> '+
        '<span class="tb-show" role="group" aria-label="Numbers shown"><button data-show="count" aria-pressed="'+(state.show==='count')+'">Count</button><button data-show="rate" aria-pressed="'+(state.show==='rate')+'">Per 10,000 words</button></span></div>'+
        '<div class="sp-wrap"><table class="sp-books"><thead><tr><th scope="col">Book</th><th scope="col" class="num">Printed words</th>'+
        cols.map(c=>'<th scope="col" class="num'+(c.off?' off':'')+'">'+esc(c.name)+'</th>').join('')+'<th scope="col" class="num">'+(one?'Ticked words':'All')+'</th></tr></thead><tbody>'+
        rows.map(r=>'<tr><th scope="row">'+esc(r.book)+'</th><td>'+fmt(r.words)+'</td>'+r.cells.map((h,k)=>cell(h,r.words,cols[k].label+' in '+r.book+', '+where(),cols[k].off)).join('')+cell(r.all,r.words,(one?'“'+one.name+'”':'Signpost words')+' in '+r.book+', '+where())+'</tr>').join('')+'</tbody>'+
        (rows.length>1?'<tfoot><tr><th scope="row">All books</th><td>'+fmt(size.words)+'</td>'+cols.map(c=>cell(c.hits,size.words,c.label+', '+where(),c.off)).join('')+cell(allCol,size.words,(one?'“'+one.name+'”':'Signpost words')+', '+where())+'</tr></tfoot>':'')+'</table></div>'+
        '<p class="note">'+(state.show==='rate'?'How often the words stand for every 10,000 printed words of each book. ':'')+
        (one?'Every word of the group has its column; a word that is not ticked is shown in grey and is not in the last column.':'Each column counts the ticked words of its group.')+'</p>';
      // one chapter
      let trail='';
      if(chapter){
        const books=[];for(const c of chapters){if(books.at(-1)?.book!==c.book)books.push({book:c.book,list:[]});books.at(-1).list.push(c)}
        const mix=GROUPS.map(g=>[g,chapter.hits.filter(h=>h.group===g.key).length]).filter(x=>x[1]);
        trail='<h3 class="sp-h">Follow a chapter</h3><p class="note">The ticked words of one chapter in the order of the text, each with the words that follow it.</p>'+
          '<div class="sp-tools"><label>Chapter: <select data-set="chapter">'+books.map(b=>'<optgroup label="'+esc(b.book)+'">'+b.list.map(c=>'<option value="'+esc(c.key)+'"'+(c===chapter?' selected':'')+'>'+esc(c.key)+' ('+fmt(c.hits.length)+')</option>').join('')+'</optgroup>').join('')+'</select></label></div>'+
          (thick.length>1?'<p class="sp-thick">Where they stand thickest'+(m.floor?', among chapters of '+fmt(FLOOR)+' printed words or more':'')+': '+thick.map(c=>'<button class="sp-ch" data-chapter="'+esc(c.key)+'"'+(c===chapter?' aria-current="true"':'')+'>'+esc(c.key)+' <span class="n">'+fmt(c.hits.length)+'</span></button>').join(' ')+'</p>':'')+
          '<p class="sp-count"><strong>'+esc(chapter.key)+'</strong>: '+(chapter.hits.length?'<button class="sp-open" data-n="'+keep(chapter.hits,'Signpost words in '+chapter.key+', '+where())+'">'+places(chapter.hits.length)+'</button>':'no place')+' in '+fmt(chapter.words)+' printed words'+
          (mix.length?' ('+mix.map(([g,n])=>esc(g.short)+' '+fmt(n)).join(' · ')+')':'')+'.</p>'+
          '<ol class="sp-trail">'+chapter.hits.map(h=>{const a=after(h),g=WORDS.get(h.word).group;
            return '<li><span class="sp-ref">'+esc(h.v.ref)+'</span><span class="sp-tag">'+esc(g.short)+'</span><button class="sp-line" data-n="'+keep([h],h.v.book+' '+h.v.ref+', “'+h.word+'”')+'"><strong>'+esc(a.own)+'</strong>'+esc(a.rest)+(a.cut?' …':'')+'</button></li>'}).join('')+'</ol>';
      }
      root.innerHTML=lead+setting+count+'<div class="sp-groups">'+groups.map(box).join('')+'</div>'+
        '<p class="note foot">Tick or untick a word to count it or leave it out. A word in grey is offered but often does something else, so it is not ticked at the start. Click a number to read its lines. <button class="sp-reset">Back to the words ticked at the start</button></p>'+
        table+trail+
        '<details class="pt-how"><summary>How this is made</summary>'+
        '<p class="note">A group says what a word can do, not what it does in a verse. The adverbs and their roles follow Quirk, Greenbaum, Leech and Svartvik 1985, <i>A Comprehensive Grammar of the English Language</i>, pp. 634–36; the conjunctions follow Webber, Prasad, Lee and Joshi 2019, <i>The Penn Discourse Treebank 3.0 Annotation Manual</i>, pp. 55–64. “Wherefore” is an old word that Quirk and others (p. 1120, note [a]) explain as “in consequence of which” or “after which”; we place it under Result. The five groups and the choice of words are ours.</p>'+
        '<p class="note">“Opens its clause”: the word hangs on the main word of a clause in the parse, and nothing of that clause stands before it but punctuation and a joining word such as “and”. “Among the opening words” also lets a word such as “behold”, “yea” or “that” of the same clause stand before it. “Anywhere” counts every place where the word is printed, less what is left out below. '+
          'The test by the parse is ours; it follows the remark that the front of the clause is the usual place for such adverbs (Quirk and others, p. 643). A signpost of several words (“on the other hand”) is tested as one.</p>'+
        '<p class="note">Left out in every setting: “yet” in “as yet”, “if” in “as if”, “though” in “as though”, “for” that the parse does not tag as a conjunction, and “for” before an infinitive (“for to get gain”). “So that” is one signpost where the parse joins the two words as one expression; that “so” is not counted as “so”. A preposition such as “because of”, or “notwithstanding” before a noun, usually belongs to a noun inside the clause. Those uses generally appear only under “Anywhere”. '+
          'The test misses some places and lets in others: a “therefore” after an opening clause (1 Nephi 1:1) is not counted as opening, and of two signposts side by side (“And now in the first place”) only the first is. A tag can be wrong in a place: open the lines to judge.</p></details>';
    }
    root.addEventListener('click',e=>{
      const at=s=>e.target.closest?.(s);let b;
      if((b=at('[data-setting]'))){state.setting=b.dataset.setting;draw();root.querySelector?.('[data-setting="'+state.setting+'"]')?.focus();return}
      if((b=at('[data-show]'))){state.show=b.dataset.show;draw();root.querySelector?.('[data-show="'+state.show+'"]')?.focus();return}
      if((b=at('[data-chapter]'))){state.chapter=b.dataset.chapter;draw();root.querySelector?.('[data-set="chapter"]')?.focus();return}
      if(at('.sp-reset')){state.on=start();draw();root.querySelector?.('.sp-reset')?.focus();return}
      if((b=at('[data-n]'))){const o=opens[+b.dataset.n];if(o)lines(o.hits,o.label)}
    });
    root.addEventListener('change',e=>{
      const at=s=>e.target.closest?.(s);let b;
      if((b=at('[data-word]'))){const w=b.dataset.word;if(b.checked)state.on.add(w);else state.on.delete(w);draw();
        for(const x of root.querySelectorAll?.('[data-word]')||[])if(x.dataset.word===w)x.focus?.();return}
      if((b=at('[data-set="cols"]'))){state.cols=b.value;draw();root.querySelector?.('[data-set="cols"]')?.focus();return}
      if((b=at('[data-set="chapter"]'))){state.chapter=b.value;draw();root.querySelector?.('[data-set="chapter"]')?.focus()}
    });
    return {
      // show({verses,setting,on,show,cols,chapter}): verses is the text to look in; on the ticked words (an array).
      show(next){
        const on=next.on?new Set(next.on):start();
        for(const w of on)if(!WORDS.has(w))throw Error('Not a signpost word of this page: '+w);
        state={setting:next.setting||'among',on,show:next.show||'count',cols:next.cols||'',chapter:next.chapter||''};
        if(!SETTINGS.some(s=>s[0]===state.setting))throw Error('The setting is opens, among or anywhere.');
        if(state.show!=='count'&&state.show!=='rate')throw Error('The numbers shown are count or rate.');
        if(state.cols&&!GROUPS.some(g=>g.key===state.cols))throw Error('No such group: '+state.cols);
        input={verses:next.verses};draw();
      },
      reset(){input=null;state=null;made=null;opens=[];root.innerHTML=''},
      // What a link has to carry to show the same page again, and the numbers on it.
      figures:()=>input&&made&&{setting:state.setting,on:[...state.on].sort(),show:state.show,cols:state.cols,chapter:made.chapter?.key||'',
        places:made.on.length,words:made.size.words,groups:made.groups.map(x=>[x.g.key,x.hits.length]),thick:made.thick.map(c=>c.key)},
      // For a download: one row for each book.
      table:()=>input&&made?[['Book','Printed words',...made.cols.map(c=>c.name),made.one?'Ticked words':'All'],
        ...made.rows.map(r=>[r.book,r.words,...r.cells.map(h=>h.length),r.all.length])]:[]
    };
  }
  return Object.assign(make,{GROUPS,WORDS,SETTINGS,FLOOR,clausal,place,wording,find,stands,start,tally,sizes,after,about});
})();
if(typeof module!=='undefined')module.exports=makeSignposts;
