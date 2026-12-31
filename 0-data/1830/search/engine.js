'use strict';
const Concordance=(()=>{
const lower=s=>s.toLowerCase().replace(/[‘’]/g,"'");
function normalize(q,operators=false){
  q=q.trim();
  if(!q||q.length>500)throw Error('Enter a query up to 500 characters.');
  if(operators)q=expandNear(q);
  const quotes={'"':'"','“':'”',"'":"'","‘":"’"};
  if(q.length>1&&quotes[q[0]]===q.at(-1))q=q.slice(1,-1).trim();
  // Keep grammar operators, internal apostrophes and hyphens intact.
  q=q.replace(/[,.;“”"…—–]+/g,' ').replace(/([^\s])!(?=\s|$)/g,'$1').trim();
  if(!q)throw Error('Enter a word or grammar condition.');
  return q;
}
// Capital words that combine searches inside one verse. A query with no small letter is plain text: AND IT CAME TO PASS.
const joins=['AND','OR','NOT','BEFORE','AFTER','NEAR','WITHIN'],place=['BEFORE','AFTER','NEAR','WITHIN'];
// NEAR9 is unambiguous even between capitalized words. Keep near9(...) as a grammar condition.
const numberedNear=/(^|[\s)])NEAR([+-]?\d[\w.+-]*)(?=\s|\)|$)/g;
function expandNear(q){
  return q.replace(numberedNear,(_,space,distance)=>{
    if(!/^[1-9]\d?$/.test(distance)||Number(distance)>50)throw Error('Choose a whole distance from NEAR1 to NEAR50. NEAR alone means NEAR5.');
    return space+'WITHIN '+distance+' WORDS';
  });
}
function combined(q){
  if(/^\s*(pattern|without)\s*\{/.test(q)||!/[a-z]/.test(q)&&!q.match(numberedNear))return false;
  let depth=0;
  for(const x of q.match(/[\p{L}\p{N}_]*\(|\)|[^\s()]+/gu)||[]){
    // A bracket of a grammar relation, such as child(, holds plain words. A bare bracket holds a search.
    if(x.endsWith('(')){if(x.length>1||depth)depth++}
    else if(x===')'){if(depth)depth--}
    else if(!depth&&(joins.includes(x.replace(/^[^A-Z]+|[^A-Z]+$/g,''))||x.match(numberedNear)))return true;
  }
  return false;
}
function narrow(q,condition){return (combined(q)?'('+q+')':q)+' '+condition}
function suggestions(verses,q,hits){
  if(combined(q))return [];
  const words=normalize(q).split(/\s+/);
  if(!words.every(x=>/^[\p{L}\p{N}’'-]+$/u.test(x)))return [];
  if(!hits.length&&words.length>1){
    const options=[];
    for(const joined of [words.join(''),words.join('-')]){
      if(joined.length>128)continue;
      const n=run(verses,joined).hits.length;
      if(n)options.push({q:joined,label:'Try '+joined,n});
    }
    return options;
  }
  if(words.length!==1||!hits.length)return [];
  const lemmas=new Set(hits.filter(h=>!h.linked.length).map(h=>lower(h.t.lemma)));
  const more=[];
  for(const lemma of lemmas){
    if(!/^[\p{L}\p{N}’'-]+$/u.test(lemma))continue;
    const q='lemma:'+lemma,n=run(verses,q).hits.length;
    if(n>hits.length||lemma!==lower(words[0]))more.push({q,label:'All forms of '+lemma,n});
  }
  return more;
}
function unpack(book,[dict,rows,node]){
  return rows.map(([ref,text,sentences])=>{
    const v={book,ref,text,tokens:[],words:[]};
    let end=0,s=0;
    for(const data of sentences){
      const byId=new Map();s++;
      for(let j=0;j<data.length;){
        const id=data[j++],head=data[j++],rel=dict[data[j++]],pos=dict[data[j++]],lemma=dict[data[j++]];
        const start=end+data[j++];end=start+data[j++];
        const feat=node?dict[data[j++]]:'',form=text.slice(start,end);
        const prior=v.words.at(-1);
        if(prior&&(start===prior.end||text.slice(prior.end,start)==='-')){
          prior.form=text.slice(prior.start,end);prior.end=end;
        }else v.words.push({start,end,form,first:v.tokens.length});
        const t={s,id,head,rel,pos,lemma,form,feat,node:node?node++:0,start,end,i:v.tokens.length,w:v.words.length-1,kids:[],parent:null};
        t.sentenceOffset=byId.size;byId.set(id,t);v.tokens.push(t);
      }
      for(const t of byId.values())if(t.head){t.parent=byId.get(t.head);t.parent.kids.push(t)}
    }
    // Text 13 leaves the terminal possessive apostrophe outside the parser's
    // last token. Extend only the printed span, after joining token pieces.
    for(const w of v.words){
      if(/s$/i.test(w.form)&&/['’]/.test(text[w.end])&&!/[\p{L}\p{N}]/u.test(text[w.end+1]||'')){
        w.end++;w.form=text.slice(w.start,w.end);
      }
    }
    return v;
  });
}
function pattern(value){
  if(!value||value.length>128||value.split('|').some(x=>!x))throw Error('Supply one or more values separated by |.');
  const choices=lower(value).split('|');
  if(!/[*?]/.test(value))return x=>choices.includes(lower(x));
  // Glob matching with one remembered star. Never execute a user regex.
  return x=>choices.some(p=>{
    x=lower(x);let i=0,j=0,star=-1,from=0;
    while(i<x.length){
      if(p[j]==='*'){star=j++;from=i}
      else if(p[j]==='?'||p[j]===x[i]){j++;i++}
      else if(star>=0){j=star+1;i=++from}
      else return false;
    }
    while(p[j]==='*')j++;
    return j===p.length;
  });
}
const morph='case number person tense gender mood voice verbform degree prontype polarity definite possessive reflex numtype poss'.split(' ');
const queryFields=new Set(['rel','deprel','lemma','pos','upos','form','printed',...morph]);
function compile(q,tf=false,labels=null){
  if(/^\s*(pattern|without)\s*\{/.test(q)){
    
    throw Error('Sentence patterns are unavailable in this edition. Use Build a query.');
  }
  const joined=combined(q);
  q=normalize(q,joined);
  const items=q.match(/[()]|[^\s()]+/g);let cursor=0;
  let budget=0,printed=false,bare=false,span=1,wide=()=>1;
  function group(depth){
    if(depth>5)throw Error('Use at most five nested relationships.');
    const tests=[],phrase=[],size=wide;
    while(cursor<items.length&&items[cursor]!==')'&&!(joined&&!depth&&joins.includes(items[cursor]))){
      let term=items[cursor++],negative=term.startsWith('!');
      if(negative)term=term.slice(1);
      let fn;
      if(items[cursor]==='('){
        const match=/^(child|head|headbefore|headafter|childbefore|childafter|(?:near|left|right)(?:token)?)(\d*)$/i.exec(term);
        if(!match)throw Error('Unknown relationship '+term);
        const op=lower(match[1]),n=Number(match[2]||1);
        if(n<1||n>50||op.startsWith('head')&&n>1)throw Error('Use a distance or count of 1 to 50 and a single head.');
        cursor++;const inner=group(depth+1);
        if(items[cursor++]!==')')throw Error('Missing closing parenthesis.');
        fn=(t,v,path)=>{
          let found=0;
          function check(u){
            if(++budget>12000000)throw Error('That relationship covers too many combinations. Narrow the book or put a specific form first.');
            if(!u||u===t||op.endsWith('before')&&u.i>=t.i||op.endsWith('after')&&u.i<=t.i)return false;
            const mark=path.length;
            if(!inner(u,v,path)){path.length=mark;return false}
            path.push(u.i);return true;
          }
          if(op.startsWith('head'))return check(t.parent);
          if(op.startsWith('child')){
            for(const u of t.kids)if(check(u))found++;
            return found>=n;
          }
          const tok=op.endsWith('token');
          const last=t.w+Math.max(1,phrase.length,depth?1:size())-1;
          const lo=tok?Math.max(0,t.i-n):v.words[Math.max(0,t.w-n)].first;
          const hi=tok?Math.min(v.tokens.length,t.i+n+1):(v.words[last+n+1]?.first??v.tokens.length);
          for(let i=lo;i<hi;i++){
            if(!tok&&v.tokens[i].w>=t.w&&v.tokens[i].w<=last||op.startsWith('left')&&i>=t.i||op.startsWith('right')&&i<=t.i)continue;
            if(check(v.tokens[i]))return true;
          }
          return false;
        };
      }else if(/[:=]/.test(term)){
        const k=term.search(/[:=]/),key=lower(term.slice(0,k)),value=term.slice(k+1);
        // A subtype such as aux:pass is a single dependency label.
        const relation=key==='rel'||key==='deprel';
        if(value.includes('|')&&value.split('|').some(part=>part.includes('=')||
          (part.includes(':')&&(!relation||queryFields.has(lower(part.split(':')[0].replace(/^!/,'')))))))
          throw Error('Use | between values of one field, as in lemma:faith|believe. Use OR between complete searches, as in lemma:faith OR lemma:believe.');
        const test=pattern(value);
        if(key==='printed'){
          if(!depth&&!negative)printed=true;
          fn=(t,v)=>v.words[t.w].first===t.i&&test(v.words[t.w].form);
        }else if(['pos','lemma','form','rel','upos','deprel'].includes(key)){
          const field=key==='upos'?'pos':key==='deprel'?'rel':key;
          fn=t=>test(t[field]);
        }else if(morph.includes(key)){
          if(!tf)throw Error('Morphology needs the local Text-Fabric edition.');
          const prefix=(key==='possessive'?'poss':key)+'=';
          fn=t=>t.feat.split('|').some(a=>lower(a).startsWith(prefix)&&test(a.slice(prefix.length)));
        }else throw Error('Unknown field '+key+'. See query help.');
      }else{
        if(!term||negative||term==='(')throw Error('Use ! before a field or relationship.');
        phrase.push(pattern(term));continue;
      }
      tests.push(negative?(t,v,path)=>{const m=path.length,ok=fn(t,v,path);path.length=m;return !ok}:fn);
    }
    if(!depth&&phrase.length){printed=bare=true;span=phrase.length}
    if(phrase.length)tests.unshift((t,v,path)=>{
      if(v.words[t.w].first!==t.i)return false;
      for(let a=0;a<phrase.length;a++)if(!v.words[t.w+a]||!phrase[a](v.words[t.w+a].form))return false;
      for(let i=t.i+1;i<v.tokens.length&&v.tokens[i].w<t.w+phrase.length;i++)path.push(i);
      return true;
    });
    if(!tests.length)throw Error('Empty condition.');
    return (t,v,path)=>tests.every(test=>test(t,v,path));
  }
  // A combined search keeps every way it can match at a word, {printed,span,path}: of (it OR it came to pass) either may fit what stands beside it.
  function operand(after,positive){
    let inner=null;
    if(items[cursor]==='('){
      cursor++;inner=expression(positive);
      if(items[cursor++]!==')')throw Error('Missing closing parenthesis.');
    }
    if(cursor>=items.length||items[cursor]===')'||joins.includes(items[cursor])){
      if(inner)return inner;
      throw Error('Put a word or a condition '+(after?'after '+after:'before '+(items[cursor]||'the parenthesis'))+'.');
    }
    let width=1;
    printed=bare=false;span=1;wide=inner?()=>width:()=>1;
    const start=cursor,test=group(0),own={printed,span};wide=()=>1;
    const part=labels&&positive&&!inner?labels.push(items.slice(start,cursor).join(' ').replace(/\( /g,'(').replace(/ \)/g,')'))-1:-1;
    if(inner&&bare)throw Error('Put AND, OR, NOT, BEFORE, AFTER or NEAR between the parenthesis and the next word.');
    return (t,v)=>(inner?inner(t,v):[{...own,path:[]}]).flatMap(m=>{
      const path=m.path.slice();width=m.span;
      if(!test(t,v,path))return [];
      if(part>=0)return [{...m,path,marks:[{part,start:t.start,end:m.printed?v.words[t.w+m.span-1].end:t.end}]}];
      return [{...m,path}];
    });
  }
  function expression(positive=true){
    let left=operand('',positive);const used=[];
    while(cursor<items.length&&items[cursor]!==')'){
      const op=items[cursor++];let n=5;
      if(!joins.includes(op))throw Error('Put AND, OR, NOT, BEFORE, AFTER or NEAR between two searches.');
      if(op==='WITHIN'){
        n=Number(items[cursor++]);
        if(!/^WORDS?$/.test(items[cursor++]||'')||!Number.isInteger(n)||n<1||n>50)throw Error('Write a distance as WITHIN 3 WORDS, from 1 to 50.');
      }
      // Nothing is guessed: a mixed order needs parentheses.
      if(used.length&&(used.includes('OR')!==(op==='OR')||place.includes(op)))throw Error('Use parentheses to show what belongs together, such as '+(op==='OR'||used.includes('OR')?'(heart OR mind) AND soul.':'heart AND (hard BEFORE blind).'));
      used.push(op);
      const right=operand(op,positive&&op!=='NOT');
      // A nested right side can recur at the same token for many anchors in a verse.
      // Reuse its immutable witnesses only while explaining the displayed results.
      if(labels&&op!=='OR'){
        const saved=new WeakMap();
        left=join(left,op,n,(t,v)=>{
          if(!saved.has(t))saved.set(t,right(t,v));
          return saved.get(t);
        });
      }else left=join(left,op,n,right);
    }
    return left;
  }
  function join(a,op,n,b){
    if(op==='OR')return (t,v)=>{
      const all=a(t,v);
      for(const m of b(t,v)){
        const same=all.find(x=>x.span===m.span&&x.printed===m.printed);
        if(!same)all.push(m);
        else if(m.marks)same.marks=same.marks.concat(m.marks);
      }
      return all;
    };
    return (t,v)=>a(t,v).flatMap(m=>{
      const end=t.w+m.span-1;
      let witnesses;
      for(const u of v.tokens){
        if(++budget>12000000)throw Error('That search covers too many combinations. Narrow the book or put a specific word first.');
        if(op==='NOT'){if(b(u,v).length)return [];continue}
        if(u===t||op==='BEFORE'&&u.i<t.i||op==='AFTER'&&u.i>t.i)continue;
        if((op==='NEAR'||op==='WITHIN')&&u.w>end+n)break;
        for(const o of b(u,v)){
          const last=u.w+o.span-1,gap=u.w>end?u.w-end:last<t.w?t.w-last:0;
          // Two places are needed. Parts of one printed word, such as can and not, count as two only when both sides are grammar conditions.
          if(!gap&&(m.printed||o.printed||u.w!==t.w)||(op==='NEAR'||op==='WITHIN')&&gap>n)continue;
          if(!m.marks)return [{...m,path:[...m.path,...o.path,u.i]}];
          // Only the optional display pass gathers all qualifying occurrences.
          witnesses??=new Set(m.marks);
          for(const mark of o.marks)witnesses.add(mark);
        }
      }
      return witnesses?[{...m,marks:[...witnesses]}]:op==='NOT'?[m]:[];
    });
  }
  let match;
  if(joined){
    const all=expression();if(cursor!==items.length)throw Error('Unexpected closing parenthesis.');
    match=(t,v,path)=>{
      if(t.i===0)budget=0;
      const found=all(t,v);if(!found.length)return false;
      // The longest match is the one shown.
      const best=found.reduce((x,y)=>y.span>x.span?y:x);
      path.push(...best.path);match.printed=best.printed;match.span=best.span;return true;
    };
    if(labels)match.explain=(t,v)=>{budget=0;return all(t,v).flatMap(m=>m.marks)};
    return match;
  }
  const fn=group(0);if(cursor!==items.length)throw Error('Unexpected closing parenthesis.');
  match=(t,v,path)=>{if(t.i===0)budget=0;return fn(t,v,path)};
  match.printed=printed;match.span=span;return match;
}
function run(verses,query,tf=false){
  if(/\s+ACROSS VERSES$/.test(query))return windows(verses,query,tf);
  const match=compile(query,tf),hits=[],path=[];
  let total=0,words=0;
  for(const v of verses){
    words+=v.words.length;total+=v.tokens.length;
    for(const t of v.tokens){
      path.length=0;
      if(match(t,v,path))hits.push({v,t,last:t.w+(match.span||1)-1,display:match.printed?v.words[t.w]:t,linked:path.slice()});
    }
  }
  return {hits,total,words};
}
function logDice(pairs,x,y){
  if(![pairs,x,y].every(n=>Number.isSafeInteger(n)&&n>0))throw Error('Expected positive occurrence counts.');
  return 14+Math.log2(2*pairs/(x+y));
}
function neighbors(hits,radius){
  const counts=new Map();
  for(const {v,t,last} of hits){
    for(let i=Math.max(0,t.w-radius);i<=Math.min(last+radius,v.words.length-1);i++){
      if(i>=t.w&&i<=last)continue;
      const key=lower(v.words[i].form);
      counts.set(key,1+(counts.get(key)||0));
    }
  }
  return counts;
}
// A single printed-word window, with a one-token filter on its right.
function windowSpec(query){
  if(/^\s*(pattern|without)\s*\{/.test(query))return null;
  const q=normalize(query),joined=combined(query);
  let dir='near',n,filter,base,refine;
  if(joined){
    const m=/^([^()]+?)\s+(?:NEAR|WITHIN\s+(\d+)\s+WORDS?)\s+([^()]+)$/.exec(expandNear(q));
    if(!m||m[1].trim().split(/\s+/).some(x=>joins.includes(x))||combined(m[3]))return null;
    base=m[1];n=Number(m[2]||5);filter=m[3];refine=x=>q+' form:'+x;
  }else{
    const m=/(?:^|\s)(near|left|right)(\d*)\(([^()]+)\)$/i.exec(q);
    if(!m||/[()]/.test(q.slice(0,m.index)))return null;
    base=q.slice(0,m.index).trim()||'form:*';
    dir=lower(m[1]);n=Number(m[2]||1);filter=m[3];refine=x=>q.slice(0,-1)+' form:'+x+')';
  }
  const terms=filter.trim().split(/\s+/);
  if(terms.some(x=>!/^!?[a-z]+[:=]/i.test(x))&&terms.length!==1)return null;
  return {base,dir,n,filter,refine,joined};
}
// Explain displayed rows only. The normal search and its exports keep the original hit and path.
function explainer(query,tf=false){
  const plain=query.replace(/\s+ACROSS VERSES$/,''),spec=windowSpec(plain),labels=[];
  if(/^[\p{L}’'-]+(?:\|[\p{L}’'-]+)+$/u.test(plain)){
    labels.push(...plain.split('|'));
    const parts=labels.map(lower);
    return {labels,places:({v})=>v.words.flatMap(w=>{
      const part=parts.indexOf(lower(w.form));
      return part<0?[]:[{part,start:w.start,end:w.end}];
    })};
  }
  if(spec&&!spec.joined){
    const test=compile(spec.filter,tf);
    labels.push(spec.base,spec.filter);
    return {labels,places({v,t,last,display}){
      const marks=[{part:0,start:t.start,end:last>t.w?v.words[last].end:display.end}];
      for(const u of v.tokens){
        const d=u.w<t.w?u.w-t.w:u.w>last?u.w-last:0;
        if(!d||Math.abs(d)>spec.n||spec.dir==='left'&&d>0||spec.dir==='right'&&d<0)continue;
        if(test(u,v,[]))marks.push({part:1,start:u.start,end:test.printed?v.words[u.w].end:u.end});
      }
      return marks;
    }};
  }
  if(!combined(plain))return null;
  const test=compile(plain,tf,labels);
  if(labels.length<2)return null;
  const whole=!/\b(?:BEFORE|AFTER|NEAR\d*|WITHIN)\b/.test(plain),cache=new WeakMap();
  return {labels,places({v,t,last,display}){
    if(!whole){
      const marks=test.explain(t,v);
      return marks.length?marks:[{part:0,start:t.start,end:last>t.w?v.words[last].end:display.end}];
    }
    if(!cache.has(v)){
      const unique=new Map();
      for(const u of v.tokens)for(const m of test.explain(u,v))unique.set(m.part+':'+m.start+':'+m.end,m);
      cache.set(v,[...unique.values()].sort((a,b)=>a.start-b.start||b.end-a.end));
    }
    return cache.get(v);
  }};
}
// Traverse adjacent verses without changing the verse-local UD graph or IDs.
function surrounding(verses){
  const index=new Map(verses.map((v,i)=>[v,i]));
  return (v,w)=>{
    let i=index.get(v),other=v;
    while(w<0){
      other=verses[--i];if(other?.book!==v.book)return null;
      w+=other.words.length;
    }
    while(w>=other.words.length){
      w-=other.words.length;
      other=verses[++i];if(other?.book!==v.book)return null;
    }
    return {v:other,w,word:other.words[w]};
  };
}
function windows(verses,query,tf=false){
  const plain=query.replace(/\s+ACROSS VERSES$/,'');
  const across=plain!==query;
  const spec=windowSpec(plain);
  if(across&&!spec)throw Error('Use one proximity window before ACROSS VERSES.');
  const result=run(verses,plain,tf);
  if(!spec)return result;
  const {base,dir,n,filter}=spec,test=compile(filter,tf),anchor=compile(base,tf);
  const at=surrounding(verses),local=new Map(result.hits.map(h=>[h.t,h]));
  const path=[],extended=[];
  let extraHits=0;
  for(const v of verses)for(const t of v.tokens){
    if(t.w>=n&&t.w+anchor.span+n<=v.words.length)continue;
    path.length=0;if(!anchor(t,v,path))continue;
    const existing=local.get(t),last=t.w+anchor.span-1;
    const h=existing||{v,t,last,display:anchor.printed?v.words[t.w]:t,linked:path.slice()};
    const outside=[];
    for(const side of [-1,1]){
      if(side<0&&dir==='right'||side>0&&dir==='left')continue;
      const edge=side<0?t.w:last;
      for(let k=side<0?edge+1:v.words.length-edge;k<=n;k++){
        const other=at(v,edge+side*k);if(!other)break;
        const {v:b,word,w}=other;
        for(let i=word.first;i<(b.words[w+1]?.first??b.tokens.length);i++){
          path.length=0;if(test(b.tokens[i],b,path))outside.push({v:b,t:b.tokens[i]});
        }
      }
    }
    if(outside.length){
      if(!existing)extraHits++;
      if(across){h.outside=outside;local.set(t,h)}
    }
  }
  result.boundary={across,within:result.hits.length,both:result.hits.length+extraHits,plain,at};
  if(across){
    for(const v of verses)for(const t of v.tokens)if(local.has(t))extended.push(local.get(t));
    result.hits=extended;
  }
  return result;
}
function matchingWords(query,hits,tf=false){
  if(!hits.length)return null;
  const suffix=query.match(/\s+ACROSS VERSES$/)?.[0]||'';
  const spec=windowSpec(suffix?query.slice(0,-suffix.length):query);
  if(!spec||!/(?:^|\s)(?:pos|upos|lemma|form)[:=]/i.test(spec.filter))return null;
  const {dir,n,filter,joined}=spec,refine=x=>spec.refine(x)+suffix;
  const test=compile(filter,tf),counts=new Map(),path=[];
  for(const h of hits){
    const {v,t,last}=h,seen=new Set();
    const lo=v.words[Math.max(0,t.w-n)].first,hi=v.words[last+n+1]?.first??v.tokens.length;
    for(let i=lo;i<hi;i++){
      const u=v.tokens[i];
      if(dir==='left'&&u.w>=t.w||dir==='right'&&u.w<=last)continue;
      if(u.w>=t.w&&u.w<=last&&(!joined||t===u||h.display!==t||test.printed))continue;
      path.length=0;if(!test(u,v,path))continue;
      add(u);
    }
    for(const {t:u} of h.outside||[])add(u);
    function add(u){
      const word=lower(u.form);
      if(!counts.has(word))counts.set(word,[word,0,0]);
      const row=counts.get(word);row[1]++;
      if(!seen.has(word)){row[2]++;seen.add(word)}
    }
    if(!seen.size)return null;
  }
  return {rows:[...counts.values()].sort((a,b)=>b[1]-a[1]||a[0].localeCompare(b[0],'en')),refine};
}
// One pair per (target, start of group). A target supports a form once
// even when the same group occurs at multiple offsets around that target.
function groups(hits,n,at,selected){
  if(!Number.isInteger(n)||n<2||n>5)throw Error('Choose a length from 2 to 5 words.');
  const counts=new Map(),lines=[];
  for(const h of hits){
    const seen=new Set();
    for(let start=h.last-n+1;start<=h.t.w;start++){
      const words=[];
      for(let i=start;i<start+n;i++){
        const word=h.v.words[i]||at?.(h.v,i)?.word;
        if(!word)break;
        words.push(lower(word.form));
      }
      if(words.length!==n)continue;
      const key=words.join(' ');
      if(selected!==undefined){
        if(key===selected){lines.push(h);break}
        continue;
      }
      if(!counts.has(key))counts.set(key,[key,0,0]);
      const row=counts.get(key);row[1]++;
      if(!seen.has(key)){seen.add(key);row[2]++}
    }
  }
  return selected!==undefined?lines:[...counts.values()].sort((a,b)=>b[1]-a[1]||a[0].localeCompare(b[0],'en'));
}
// Kilgarriff (2009), simple maths. Use every printed word in each group
// as the denominator, including books with no occurrences of the query.
// Sample anchors without replacement before sorting. Keep ties in corpus order.
function concordanceRows(hits,adjacent,keys=[],size=0,seed=1){
  if(!Number.isSafeInteger(size)||size<0||!Number.isInteger(seed)||seed<0||seed>4294967295)
    throw Error('Check sample size and seed.');
  let rows=hits;
  if(size&&size<hits.length){
    // Partial Fisher-Yates with a reproducible Mulberry32 stream.
    const pool=hits.map((_,i)=>i);
    for(let i=0;i<size;i++){
      let z=seed=(seed+0x6d2b79f5)>>>0;
      z=Math.imul(z^(z>>>15),z|1);
      z^=z+Math.imul(z^(z>>>7),z|61);
      const j=i+Math.floor(((z^(z>>>14))>>>0)/4294967296*(hits.length-i));
      [pool[i],pool[j]]=[pool[j],pool[i]];
    }
    rows=pool.slice(0,size).sort((a,b)=>a-b).map(i=>hits[i]);
  }
  if(!keys.length)return rows;
  const read=keys.map(key=>{
    if(key==='form')return h=>lower(h.display.form);
    const m=/^(left|right)([23]?)$/.exec(key);
    if(!m)throw Error('Unknown sort position.');
    const offset=(m[1]==='left'?-1:1)*Number(m[2]||1);
    return h=>lower(adjacent(h,offset)?.word.form||'');
  });
  return rows.map(h=>({h,k:read.map(f=>f(h))})).sort((a,b)=>{
    for(let i=0;i<read.length;i++){
      const d=Number(!a.k[i])-Number(!b.k[i])||a.k[i].localeCompare(b.k[i],'en');
      if(d)return d;
    }
    return 0;
  }).map(r=>r.h);
}
// Positions index the original hit list. Multiple UD hits can share one printed word.
// Raw DP by book, Lijffijt & Gries (2012), p. 147, doi:10.1075/ijcl.17.1.08lij.
function dispersion(verses,hits){
  const starts=new Map(),byBook=new Map();
  let words=0,range=0;
  for(const v of verses){
    if(!byBook.has(v.book))byBook.set(v.book,{book:v.book,start:words,words:0,count:0});
    const b=byBook.get(v.book);
    if(starts.has(v)||b.start+b.words!==words)throw Error('Expected unique verses grouped by book.');
    starts.set(v,words);
    words+=v.words.length;b.words+=v.words.length;
  }
  const positions=hits.map(({v,t})=>{
    if(!starts.has(v)||!Number.isInteger(t.w)||t.w<0||t.w>=v.words.length)
      throw Error('Hit outside the selected text.');
    const b=byBook.get(v.book);
    if(++b.count===1)range++;
    return starts.get(v)+t.w;
  });
  const books=[...byBook.values()];
  for(const b of books)b.per1000=b.words?1000*b.count/b.words:null;
  const sizes=books.filter(b=>b.words).map(b=>b.words);
  const dp=hits.length&&sizes.length>1
    ?books.reduce((sum,b)=>sum+Math.abs(b.count/hits.length-b.words/words),0)/2:null;
  // Lijffijt & Gries (2012), pp. 148–149. Bound floating-point overshoot.
  const smallest=Math.min(...sizes);
  const dpNorm=dp===null?null:books.some(b=>b.words===smallest&&b.count===hits.length)
    ?1:Math.min(1,dp/(1-smallest/words));
  return {words,positions,books,range,dp,dpNorm};
}
function compareBooks(verses,hits,assignment,k=100,by='form',min=1){
  if(!Number.isSafeInteger(min)||min<1)throw Error('Choose a positive whole number for minimum hits.');
  if(!Number.isFinite(k)||k<=0)throw Error('Choose a positive smoothing value.');
  if(!['form','lemma'].includes(by))throw Error('Choose forms or lemmas.');
  const sizes=new Map();
  for(const v of verses)sizes.set(v.book,(sizes.get(v.book)||0)+v.words.length);
  if(assignment.length!==sizes.size||/[^AB-]/.test(assignment))throw Error('Check the book selection.');
  const groups=['A','B'].map(name=>({name,books:[],words:0})),side=new Map();
  let i=0;
  for(const [book,words] of sizes){
    const s='AB'.indexOf(assignment[i++]);
    if(s<0)continue;
    groups[s].words+=words;groups[s].books.push(book);side.set(book,s);
  }
  if(groups.some(g=>!g.words))throw Error('Choose at least one book in each group.');
  const map=new Map();
  for(const h of hits){
    const s=side.get(h.v.book);if(s===undefined)continue;
    const key=lower(by==='lemma'?h.t.lemma:h.last>h.t.w?
      h.v.words.slice(h.t.w,h.last+1).map(w=>w.form).join(' '):h.display.form);
    if(!map.has(key))map.set(key,{key,lines:[[],[]]});
    map.get(key).lines[s].push(h);
  }
  const rows=[...map.values()].filter(r=>r.lines[0].length+r.lines[1].length>=min);
  for(const row of rows){
    row.rates=row.lines.map((ls,s)=>1e6*ls.length/groups[s].words);
    row.books=row.lines.map(ls=>new Set(ls.map(h=>h.v.book)).size);
    row.score=(row.rates[0]+k)/(row.rates[1]+k);
    if(!Number.isFinite(row.score)||row.score<=0)throw Error('Choose a larger smoothing value.');
  }
  rows.sort((a,b)=>b.score-a.score||a.key.localeCompare(b.key,'en'));
  return {groups,rows,k,by,min,excluded:map.size-rows.length};
}
return {unpack,compile,run,suggestions,combined,narrow,logDice,neighbors,matchingWords,windows,windowSpec,groups,compareBooks,dispersion,concordanceRows,explainer};
})();
if(typeof module!=='undefined')module.exports=Concordance;
