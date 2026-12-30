'use strict';
const Concordance=(()=>{
const lower=s=>s.toLowerCase().replace(/[‘’]/g,"'");
function normalize(q){
  q=q.trim();
  if(!q||q.length>500)throw Error('Enter a query up to 500 characters.');
  const quotes={'"':'"','“':'”',"'":"'","‘":"’"};
  if(q.length>1&&quotes[q[0]]===q.at(-1))q=q.slice(1,-1).trim();
  // Keep grammar operators, internal apostrophes and hyphens intact.
  q=q.replace(/[,.;“”"…—–]+/g,' ').replace(/([^\s])!(?=\s|$)/g,'$1').trim();
  if(!q)throw Error('Enter a word or grammar condition.');
  return q;
}
function suggestions(verses,q,hits){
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
function compile(q,tf=false){
  if(/^\s*(pattern|without)\s*\{/.test(q)){
    
    throw Error('Sentence patterns are unavailable in this edition. Use Build a query.');
  }
  q=normalize(q);
  const items=q.match(/[()]|[^\s()]+/g);let cursor=0;
  let budget=0,printed=false,span=1;
  function group(depth){
    if(depth>5)throw Error('Use at most five nested relationships.');
    const tests=[],phrase=[];
    while(cursor<items.length&&items[cursor]!==')'){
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
          const last=t.w+Math.max(1,phrase.length)-1;
          const lo=tok?Math.max(0,t.i-n):v.words[Math.max(0,t.w-n)].first;
          const hi=tok?Math.min(v.tokens.length,t.i+n+1):(v.words[last+n+1]?.first??v.tokens.length);
          for(let i=lo;i<hi;i++){
            if(!tok&&v.tokens[i].w>=t.w&&v.tokens[i].w<=last||op.startsWith('left')&&i>=t.i||op.startsWith('right')&&i<=t.i)continue;
            if(check(v.tokens[i]))return true;
          }
          return false;
        };
      }else if(/[:=]/.test(term)){
        const k=term.search(/[:=]/),key=lower(term.slice(0,k)),test=pattern(term.slice(k+1));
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
    if(!depth&&phrase.length){printed=true;span=phrase.length}
    if(phrase.length)tests.unshift((t,v,path)=>{
      if(v.words[t.w].first!==t.i)return false;
      for(let a=0;a<phrase.length;a++)if(!v.words[t.w+a]||!phrase[a](v.words[t.w+a].form))return false;
      for(let i=t.i+1;i<v.tokens.length&&v.tokens[i].w<t.w+phrase.length;i++)path.push(i);
      return true;
    });
    if(!tests.length)throw Error('Empty condition.');
    return (t,v,path)=>tests.every(test=>test(t,v,path));
  }
  const fn=group(0);if(cursor!==items.length)throw Error('Unexpected closing parenthesis.');
  const match=(t,v,path)=>{if(t.i===0)budget=0;return fn(t,v,path)};
  match.printed=printed;match.span=span;return match;
}
function run(verses,query,tf=false){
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
return {unpack,compile,run,suggestions,logDice,neighbors};
})();
if(typeof module!=='undefined')module.exports=Concordance;
