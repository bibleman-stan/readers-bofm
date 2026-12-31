'use strict';
// "Closest verses": find a verse from words half remembered (F210). ClAM, 2026-12-30.
// The reader types what they recall, in any order and any form. Every typed word is read as the dictionary words
// that its spelling has in this text ("smote" is "smite"; "cannot" is "can" and "not"). A verse is scored by the
// typed words it holds, each weighted by how rare its dictionary word is. The weight and the sum are Sparck Jones's
// (Sparck Jones 1972, "A statistical interpretation of term specificity and its application in retrieval",
// Journal of Documentation 28(1), 11-21, section "Weighting by specificity"; read by ClWiki): with f(n) = m such
// that 2^(m-1) < n <= 2^m, a word that stands in n of N documents weighs f(N) - f(n) + 1, and a document's level
// is the sum of the weights of its matching terms. The weights are whole numbers, so the page shows the sum.
// Our own steps: the verse is the document; dictionary words, each typed word counted once (a spelling that
// belongs to several dictionary words stands for all of them, and is weighed by the verses that hold any);
// equal scores are ordered by the longest run of typed words that stands in the
// verse as typed, then by the order of the text; twelve verses are shown. The weights come from the whole text,
// also when one book is searched. Nothing is learned and nothing is guessed: a typed word that the text does not
// print counts for nothing and is named as such.
// The verses that hold the words word for word (same words, same order, nothing between; capitals and punctuation
// ignored) are found apart and marked, so that a near verse is never
// taken for the wording asked for. This ranks shared words, not meaning.
// "Verses like this one" is the same count pointed at a verse: its dictionary words are the question, the verse
// itself is left out of its own list, and words that stand in more than about one verse in six (weight below 4)
// are left out, since a long verse shares "the" and "and" with every other. That cut is our choice.
// makeRecall.rank(verses,text,{book,limit}) and makeRecall.like(verses,verse,{book,limit}) give the figures without drawing.
const makeRecall=(()=>{
  const fold=x=>x.toLowerCase().replace(/[‘’]/g,"'");
  // What was typed, as words: letters, digits, and an apostrophe or hyphen inside a word.
  const typed=text=>(fold(String(text)).match(/[\p{L}\p{N}&]+(?:['-][\p{L}\p{N}]+)*/gu)||[]);
  // f(n) = m such that 2^(m-1) < n <= 2^m, in whole numbers.
  const steps=n=>{let m=0;while(2**m<n)m++;return m};
  const weigh=(n,N)=>steps(N)-steps(n)+1;
  const kept=new WeakMap();
  function index(verses){let ix=kept.get(verses);if(!ix)kept.set(verses,ix=build(verses));return ix}
  function build(verses){
    const forms=new Map(),posts=new Map(),lemmas=[],multi=new Set();
    verses.forEach((v,i)=>{
      const of=v.words.map(()=>[]),seen=new Set();
      for(const t of v.tokens){
        if(t.pos==='PUNCT'||!t.lemma||t.lemma==='_'||!v.words[t.w])continue;
        const l=fold(t.lemma);of[t.w].push(l);
        if(!seen.has(l)){seen.add(l);let p=posts.get(l);if(!p)posts.set(l,p=[]);p.push(i)}
      }
      // forms: for a printed spelling, every set of dictionary words that one printed word of that spelling has:
      // "left" has two sets of one word each (leave; left), "cannot" one set of two (can and not).
      v.words.forEach((w,k)=>{const f=fold(w.form),set=[...new Set(of[k])].sort();let s=forms.get(f);if(!s)forms.set(f,s=new Map());if(set.length)s.set(set.join('\u0001'),set)});
      lemmas.push(of);if(of.some(ls=>new Set(ls).size>1))multi.add(i);    // a printed word of two dictionary words ("cannot")
    });
    const weight=new Map([...posts].map(([l,p])=>[l,weigh(p.length,verses.length)]));
    return {forms,posts,weight,lemmas,multi};
  }
  // The longest run of the typed words that stands in the verse in the order typed, as printed.
  function run(v,words){
    // A final apostrophe is not a letter: "our fathers’ first inheritance" holds "our fathers first" word for word.
    const bare=x=>x.replace(/'$/,''),f=v.words.map(w=>bare(fold(w.form)));words=words.map(bare);let best=0;
    for(let i=0;i<f.length;i++)for(let j=0;j<words.length;j++){
      let n=0;while(i+n<f.length&&j+n<words.length&&f[i+n]===words[j+n])n++;
      if(n>best)best=n;
    }
    return best;
  }
  const part=i=>'part hue'+i%4+' stroke'+(i+Math.floor(i/4))%4+(i>=4?' again':'');
  const spell=typeof makeNear!=='undefined'?makeNear:typeof require!=='undefined'?require('./near.js'):null;
  const floor=4;                      // "verses like this one" counts words of at least this weight
  // near: a typed word that the text does not print is read as its closest printed spelling (near.js), and the
  // result says so (word.read). With near:false such a word counts for nothing.
  function rank(verses,text,{book='',limit=12,near=true}={}){
    const ix=index(verses),all=typed(text);
    // One entry for each different typed word, in the order typed.
    // A spelling can belong to more than one dictionary word ("left": leave, left). The typed word then stands for
    // all of them, and its weight comes from the verses that hold any of them: one weight for a word, in every verse.
    const words=[...new Set(all)].map(w=>{
      let own=ix.forms.get(w),read='';
      if(!own&&!ix.posts.has(w)&&near&&spell){const s=spell.suggest(verses,w,{limit:1})[0];if(s&&ix.forms.has(s.form)){own=ix.forms.get(s.form);read=s.printed}}
      // alts: the readings of the typed word, each the dictionary words of one printed word. A spelling that the text
      // prints as one word of two dictionary words ("cannot", "to-day") is looked for as that one printed word, not
      // as either of its parts (CodWiki, 2026-12-31: "to-day" alone found 3,978 verses, 11 of them with the word).
      const alts=own?[...own.values()]:ix.posts.has(w)?[[w]]:[],ls=[...new Set(alts.flat())].sort();
      const whereOf=a=>a.length===1?ix.posts.get(a[0]):ix.posts.get(a[0]).filter(i=>ix.lemmas[i].some(place=>a.every(l=>place.includes(l))));
      const where=alts.length===1?whereOf(alts[0]):[...new Set(alts.flatMap(whereOf))].sort((a,b)=>a-b);
      return {typed:w,lemmas:ls,alts,known:ls.length>0,read,verses:where.length,where,weight:ls.length?weigh(where.length,verses.length):0};
    });
    // Equal scores are ordered by the longest run of the words in the verse; a misspelt word runs as the spelling
    // it was read as. Only a wording with no such word can stand "as typed".
    const reads=new Map(words.filter(w=>w.read).map(w=>[w.typed,fold(w.read)]));
    // Typed words that are the same dictionary word or words are one question and count once: "smite smote smitten",
    // or a misspelling read as a word that was also typed. (CodWiki, 2026-12-31: three forms of one word gave a verse
    // with one printed "smite" full marks, "3 of your 3 words".) The first of them stands for the rest (word.same).
    // Only equal sets are joined; the words as typed still decide what stands word for word.
    const first=new Map(),asked=[];
    for(const w of words){
      if(!w.known){asked.push(w);continue}
      const key=w.lemmas.join('\u0001'),f=first.get(key);
      if(f){f.same.push({typed:w.typed,read:w.read});continue}
      w.same=[];first.set(key,w);asked.push(w);
    }
    return gather(verses,ix,all,asked,book,limit,-1,reads.size?all.map(w=>reads.get(w)||w):all);
  }
  // The verses that share most with one verse of the text. The verse itself is not among them.
  function like(verses,verse,{book='',limit=12}={}){
    const ix=index(verses),i0=verses.indexOf(verse);if(i0<0)throw Error('The verse is not in this text.');
    const own=[...new Set(ix.lemmas[i0].flat())],left=own.filter(l=>ix.weight.get(l)<floor);
    const words=own.filter(l=>ix.weight.get(l)>=floor).sort((a,b)=>ix.weight.get(b)-ix.weight.get(a)||a.localeCompare(b,'en'))
      .map(l=>({typed:l,lemmas:[l],known:true,verses:ix.posts.get(l).length,where:ix.posts.get(l),weight:ix.weight.get(l)}));
    const out=gather(verses,ix,[],words,book,limit,i0);
    const want=new Set(words.map(w=>w.typed));
    return {...out,verse,left:left.length,at:verse.words.map((w,k)=>ix.lemmas[i0][k].some(l=>want.has(l))?k:-1).filter(k=>k>=0)};
  }
  // For a card of one verse (number i in the text): the verses that share most with it, as like() ranks them, the
  // first limit of them. Each has the other verse, its score (count), the dictionary words counted that both hold,
  // the weightiest first, a sentence, and hits and a label for the page's lines: the two verses, each from its first
  // counted word to its last. This ranks shared words, not meaning, and the sentence says no more than that.
  function about(verses,i,{limit=3}={}){
    const v=verses[i],r=like(verses,v,{limit}),ix=index(verses);
    const span=(u,j,want)=>{const at=u.words.map((w,k)=>ix.lemmas[j][k].some(l=>want.has(l))?k:-1).filter(k=>k>=0),t=u.tokens.find(t=>t.w===at[0])||u.tokens[0];return {v:u,t,last:at[at.length-1],display:t,linked:[]}};
    return r.rows.map(row=>{
      const shared=[...row.parts].sort((a,b)=>b.weight-a.weight||a.typed.localeCompare(b.typed,'en')).map(p=>p.typed),want=new Set(shared),other=row.v.book+' '+row.v.ref;
      return {v:row.v,other,score:row.score,count:row.score,shared,label:v.book+' '+v.ref+' and '+other,hits:()=>[span(v,i,want),span(row.v,row.i,want)],
        say:'Shares counted words with '+other+', score '+row.score+': '+shared.slice(0,6).join(', ')+(shared.length>6?' and '+(shared.length-6)+' more':'')+'.'};
    });
  }
  function gather(verses,ix,all,words,book,limit,skip,runs=all){
    const asTyped=runs===all&&all.length>0;
    const known=words.filter(w=>w.known),score=new Map();
    known.forEach((w,k)=>{
      for(const i of w.where){if(i===skip)continue;let s=score.get(i);if(!s)score.set(i,s={sum:0,parts:[]});s.sum+=w.weight;s.parts.push({typed:w.typed,weight:w.weight,k})}
    });
    for(const w of words)delete w.where;
    // Two typed words cannot both rest on one printed word (CodWiki and CodAM, 2026-12-31): not when their dictionary
    // words overlap ("left" is leave or left, "leave" is leave: 1 Nephi 2:4 has one "left" and scored for both), and not
    // when one printed word is two dictionary words ("can not" on the one word "cannot", 1 Nephi 9:1). Where either can
    // happen, each typed word is given at most one printed word of the verse and each printed word at most one typed
    // word, the weightier typed words first; a typed word left without a place counts as missing there.
    const overlap=known.some((a,i)=>known.some((b,j)=>j>i&&a.lemmas.some(l=>b.lemmas.includes(l))));
    for(const [i,s] of score)if(s.parts.length>1&&(overlap||ix.multi.has(i))){s.parts=seat(ix.lemmas[i],s.parts,known);s.sum=s.parts.reduce((n,p)=>n+p.weight,0)}
    let rows=[];
    for(const [i,s] of score){
      const v=verses[i];if(book&&v.book!==book)continue;
      rows.push({v,i,score:s.sum,parts:s.parts});
    }
    // Sorting by score first keeps the costly run of printed words to the few verses that can still be shown.
    rows.sort((a,b)=>b.score-a.score||a.i-b.i);
    const cut=rows.length>limit?rows[limit-1].score:-1,head=rows.filter(r=>r.score>=cut);
    for(const r of head)r.run=run(r.v,runs);
    head.sort((a,b)=>b.score-a.score||b.run-a.run||a.i-b.i);
    const shown=head.slice(0,limit);
    for(const r of shown){
      const has=new Set(r.parts.map(p=>p.k)),here=new Set(ix.lemmas[r.i].flat());
      r.parts=r.parts.map(p=>({...p,lemmas:known[p.k].lemmas.filter(l=>here.has(l))}));
      const want=new Set(r.parts.flatMap(p=>p.lemmas));
      r.missing=known.filter((w,k)=>!has.has(k)).map(w=>w.typed);
      // spent: missing though the verse holds its dictionary word, because that printed word counts for another typed word.
      r.spent=known.filter((w,k)=>!has.has(k)&&ix.lemmas[r.i].some(place=>fit(w,place))).map(w=>w.typed);
      // under: for each counted typed word, the spent words that share its dictionary word here.
      // word: the printed word they share, where they are not the same dictionary word ("can", "not" on "cannot").
      r.under=[];for(const m of r.spent){
        const w=known.find(x=>x.typed===m),p=r.parts.find(p=>p.at!=null&&fit(w,ix.lemmas[r.i][p.at]));if(!p)continue;
        const word=!joined(w)&&!joined(known[p.k])&&known[p.k].lemmas.some(l=>w.lemmas.includes(l))?'':r.v.words[p.at].form;
        let u=r.under.find(x=>x.counted===p.typed&&x.word===word);if(!u)r.under.push(u={counted:p.typed,spent:[],word});u.spent.push(m)}
      r.at=r.v.words.map((w,k)=>r.parts.some(p=>fit(known[p.k],ix.lemmas[r.i][k]))?k:-1).filter(k=>k>=0);
      r.exact=asTyped&&r.run===all.length;
    }
    // Every verse that holds the words exactly as typed, also beyond the rows shown.
    const exact=asTyped&&known.length===words.length
      ?rows.filter(r=>r.parts.length===known.length&&(r.run??(r.run=run(r.v,runs)))===all.length).map(r=>r.v):[];
    return {typed:all,words,known:known.length,unknown:words.filter(w=>!w.known).map(w=>w.typed),rows:shown,found:rows.length,exact,
      best:known.reduce((n,w)=>n+w.weight,0)};
  }
  // The typed words (parts) that can each have a printed word of the verse of their own. places has, for each printed
  // word, its dictionary words; a place fits a typed word if one of them is among the typed word's own. Taken in order
  // of weight, a typed word is seated if a free place fits it or one can be freed by moving a word seated before.
  // A seated part gets at: the number of its printed word.
  // Whether a printed word (its dictionary words) answers a typed word: it holds all the words of one of its readings.
  const fit=(w,place)=>w.alts?w.alts.some(a=>a.every(l=>place.includes(l))):place.some(l=>w.lemmas.includes(l));
  const joined=w=>!!w.alts?.some(a=>a.length>1);
  function seat(places,parts,known){
    const owner=new Array(places.length).fill(null),fits=(p,o)=>fit(known[p.k],places[o]);
    const tryFor=(p,seen)=>{
      for(let o=0;o<places.length;o++){
        if(seen.has(o)||!fits(p,o))continue;seen.add(o);
        if(owner[o]===null||tryFor(owner[o],seen)){owner[o]=p;return true}
      }
      return false;
    };
    const kept=new Set();
    for(const p of [...parts].sort((a,b)=>b.weight-a.weight||a.k-b.k))if(tryFor(p,new Set()))kept.add(p);
    owner.forEach((p,o)=>{if(p)p.at=o});
    return parts.filter(p=>kept.has(p));
  }
  function make({root,esc,fmt,open}){
    let state=null;
    const one=(n,a,b)=>fmt(n)+' '+(n===1?a:b);
    function draw(s){
      const from=s.verse,r=from?like(s.verses,from,{book:s.scope}):rank(s.verses,s.text,{book:s.scope});state=s;s.result=r;
      const where=s.scope?' in '+esc(s.scope):'';
      // of: for a marked word, which typed word it answers (its number in the order typed). Each typed word has its
      // own colour and underline, the same as the page gives the parts of a search (app.js, the rule of its key).
      const mark=(v,list,of)=>{
        const at=new Set(list);let out='',pos=0;
        v.words.forEach((w,k)=>{out+=esc(v.text.slice(pos,w.start))+(at.has(k)?'<mark'+(of?.has(k)?' class="'+part(of.get(k))+'" title="'+esc(known[of.get(k)].typed)+'"':'')+'>'+esc(v.text.slice(w.start,w.end))+'</mark>':esc(v.text.slice(w.start,w.end)));pos=w.end});
        return out+esc(v.text.slice(pos));
      };
      if(from&&!r.known){root.innerHTML='<p class="lead">'+esc(from.book+' '+from.ref)+' has no word rare enough to be counted.</p><p class="second">Every word of it stands in more than '+fmt(2**(steps(s.verses.length)-floor+1))+' verses.</p>';return}
      if(from&&!r.found){root.innerHTML='<p class="lead">No other verse'+where+' shares a counted word with '+esc(from.book+' '+from.ref)+'.</p>';return}
      if(!from&&!r.typed.length){root.innerHTML='<p class="note">Type the words you remember, then choose this view.</p>';return}
      if(!r.known){root.innerHTML='<p class="lead">None of these words is printed in this text.</p><p class="second">'+r.unknown.map(w=>'“'+esc(w)+'”').join(', ')+'</p>';return}
      if(!r.found){root.innerHTML='<p class="lead">None of these words stands'+where+'.</p>'+(r.unknown.length?'<p class="second">Not printed in this text at all: '+r.unknown.map(w=>'“'+esc(w)+'”').join(', ')+'.</p>':'');return}
      const lead=from
        ?'<p class="lead">Verses'+where+' that share most with <strong>'+esc(from.book+' '+from.ref)+'</strong></p>'
        :r.exact.length
        ?'<p class="lead">These words stand word for word in <strong>'+one(r.exact.length,'verse','verses')+'</strong>'+where+'</p>'
        :'<p class="lead">No verse'+where+' has these words word for word. The closest verses:</p>';
      const second=from
        ?'<blockquote class="rc-from">'+mark(from,r.at)+'</blockquote><p class="second">The marked words are counted: '+one(r.known,'dictionary word','dictionary words')+'. '+
          (r.left?fmt(r.left)+' commoner '+(r.left===1?'word is':'words are')+' left out. ':'')+'A verse stands higher the more of them it holds, and a rarer word counts for more. The verse itself is not in its own list.</p>'
        :'<p class="second">'+(r.exact.length?'They come first, marked “word for word”: the same words in the same order with nothing between, ignoring capital letters and punctuation. After them, the closest other verses. ':'')+
        'A verse stands higher the more of your words it holds, and a rarer word counts for more.'+
        r.words.flatMap(w=>[w,...(w.same||[])]).filter(w=>w.read).map(w=>' “'+esc(w.typed)+'” is not printed in this text; it is read as “'+esc(w.read)+'”.').join('')+
        r.words.filter(w=>w.same?.length).map(w=>' '+w.same.map(x=>'“'+esc(x.typed)+'”').join(', ')+(w.same.length===1?' is':' are')+' counted with “'+esc(w.typed)+'”: the same dictionary word, counted once.').join('')+
        (r.unknown.length?' Not printed in this text, and not counted: '+r.unknown.map(w=>'“'+esc(w)+'”').join(', ')+'.':'')+'</p>';
      const known=r.words.filter(w=>w.known),most=9;
      const verse=row=>{
        if(from)return mark(row.v,row.at);
        const lem=s.ix.lemmas[row.i],of=new Map();
        for(const k of row.at){const p=row.parts.find(p=>p.at===k)||row.parts.find(p=>fit(known[p.k],lem[k]));if(p)of.set(k,p.k)}
        return mark(row.v,row.at,of);
      };
      const rows=r.rows.map((row,n)=>{
        const parts=[...row.parts].sort((a,b)=>b.weight-a.weight);
        return '<li class="rc-row'+(row.exact?' exact':'')+'"><div class="rc-head"><button class="rc-ref" data-n="'+n+'">'+esc(row.v.book+' '+row.v.ref)+'</button>'+
          (row.exact?'<span class="rc-exact">word for word</span>':'')+
          '<span class="rc-has">'+fmt(row.parts.length)+' of '+(from?'the ':'your ')+one(r.known,'word','words')+'</span>'+
          '<span class="rc-bar" title="'+fmt(row.score)+' of '+fmt(r.best)+' possible"><span style="width:'+(100*row.score/r.best).toFixed(1)+'%"></span></span></div>'+
          '<p class="rc-text">'+verse(row)+'</p>'+
          '<p class="rc-parts">'+parts.slice(0,most).map(p=>'<span'+(from?'':' class="'+part(p.k)+'"')+' title="'+(from?'':'Read as '+known[p.k].alts.map(a=>'“'+a.map(esc).join('” with “')+'”'+(a.length>1?' in one printed word':'')).join(', ')+': ')+'in '+one(known[p.k].verses,'verse','verses')+'">'+esc(p.typed)+' <b>'+p.weight+'</b></span>').join('<i>+</i>')+
          (parts.length>most?'<i>+</i><span>'+fmt(parts.length-most)+' lighter '+(parts.length-most===1?'word':'words')+' <b>'+parts.slice(most).reduce((a,p)=>a+p.weight,0)+'</b></span>':'')+
          '<i>=</i><span><b>'+fmt(row.score)+'</b> of '+fmt(r.best)+'</span>'+
          (!from&&row.missing.length>row.spent.length?'<span class="rc-miss">not here: '+row.missing.filter(m=>!row.spent.includes(m)).map(esc).join(', ')+'</span>':'')+
          (!from?row.under.map(u=>' <span class="rc-miss">'+u.spent.map(m=>'“'+esc(m)+'”').join(', ')+(u.spent.length===1?' is':' are')+' counted with “'+esc(u.counted)+'”: '+(u.word?'one printed word, “'+esc(u.word)+'”':'the same dictionary word')+'.</span>').join(''):'')+'</p></li>';
      }).join('');
      root.innerHTML='<div class="recall">'+lead+second+'<ol class="rc-list">'+rows+'</ol>'+
        '<p class="note">'+(r.found>r.rows.length?'The first '+fmt(r.rows.length)+' of '+one(r.found,'verse','verses')+' that hold at least one of '+(from?'the counted':'your')+' words. ':'')+
        'The number beside a word is its weight; a verse’s score is their sum.</p>'+
        '<details class="rc-how"><summary>How this is ranked</summary><p class="note">'+(from?'The dictionary words of the verse are the question, so “smote” in it also finds “smite” and “smitten”. Words that stand in more than '+fmt(2**(steps(s.verses.length)-floor+1))+' verses are left out, because a long verse shares them with every other; that limit is our choice. '
          :'Each word you typed is read as the dictionary word or words that its spelling has in this text, so “smote” also finds “smite” and “smitten”. A spelling that the text prints as one word of two dictionary words, such as “cannot”, is looked for as that one printed word. ')+
        'A word’s weight says how rare it is. Start at 1 and keep doubling until you reach the number of verses that hold the word; do the same for all verses of the text ('+fmt(s.verses.length)+' verses, '+steps(s.verses.length)+' doublings). The weight is the difference between the two counts, plus 1. '+
        'So a word in more than '+fmt(2**(steps(s.verses.length)-1))+' verses weighs 1, and a word in one verse weighs '+weigh(1,s.verses.length)+'. A verse’s score is the sum of the weights of the counted words that it holds. '+
        'The weight and the sum are from Spärck Jones (1972, section “Weighting by specificity”). Our own choices: the verse as the unit; each word counted once, whatever its form; '+(from?'a verse as the question; equal scores in the order of the text':'equal scores ordered by the longest run of your words standing in the verse as you typed them, then by the order of the text')+'; twelve verses shown. '+
        'This ranks shared words. It does not know what a verse means, and a verse that says the same thing in other words is not found. Which spelling belongs to which dictionary word comes from the parse of this text; its accuracy on this text has not been measured.</p></details></div>';
    }
    root.addEventListener?.('click',e=>{
      const b=e.target.closest?.('.rc-ref');if(!b||!state?.result)return;
      const row=state.result.rows[+b.dataset.n];if(row)open?.(row.v,row.at);
    });
    return {
      show(input){draw({verses:input.verses,text:input.text??input.query??'',scope:input.scope||'',ix:index(input.verses)})},
      // The verses that share most with one verse: input.verse is a verse of input.verses.
      like(input){draw({verses:input.verses,verse:input.verse,scope:input.scope||'',ix:index(input.verses)})},
      reset(){state=null;root.innerHTML=''},
      figures(){return state?.result||null}
    };
  }
  return Object.assign(make,{seat,rank,like,about,index,typed,weigh,floor,part});
})();
if(typeof module!=='undefined')module.exports=makeRecall;
