'use strict';
// Two passages set word beside word (F210). ClAM, 2026-12-31.
// One aligner for three uses (CodAM and CodWiki, 2026-12-31): "show only what differs" in a row of repeated wording
// or of wording shared with the King James Bible; a screen where a reader picks two passages; and a list of pairs by
// what changed between them.
//
// It draws nothing by itself and holds no state. Every word keeps its place (verse, printed word, letters in the
// verse's text) on both sides, matched or not, so that each difference can open its passage.
//
// The rule, all of it repeatable by hand:
//  - a word is its letters in small letters (as in echoes-build.cjs); a printed word with no letter is passed over;
//  - two words can be set beside each other when they are spelled alike (worth 3), or, where both have a parse, when
//    lemma and class are the same and the spelling is not (worth 2). A printed word of more than one token ("cannot")
//    is another form only of a word with the same tokens, lemma and class one for one, so that "cannot" is never a
//    form of "can" (CodWiki). The public parse gives lemma and class; a second text with no parse (King James) can
//    only match by spelling;
//  - the pairing with the highest worth is taken that keeps the order of both passages (the longest common
//    subsequence, with weights). Among pairings of equal worth the one with the fewest breaks is taken (ClWiki,
//    2026-12-31): a break is a stretch of unpaired words with a paired word before it and after it, so unpaired words
//    before the first pair or after the last are no break. ("put on thy strength, O Zion; put on thy beautiful
//    garments" beside "put on thy beautiful garments": the second "put on thy" is paired, in one piece.) Among those
//    still equal: going from the beginning, two words are paired as soon as that loses nothing; otherwise a word of
//    the first passage is passed over before a word of the second;
//  - what lies between paired words is one difference: words on both sides ("other": one stretch in place of the
//    other), on the first side only ("first"), on the second only ("second"). A stretch is not split into word pairs.
// Words that say no (NEG) are marked wherever they stand in a difference.
const makeCompare=(()=>{
  const WORD=/\p{L}+(?:['’-]\p{L}+)*/u,NEG=['not','no','nor','neither','never','none','nothing','nay','cannot'],neg=new Set(NEG),LIMIT=4e6;
  const fold=x=>x.toLowerCase().replace(/[‘’]/g,"'"),low=s=>String(s||'').toLowerCase();
  const item=(p,k,text,start,end,toks)=>{const m=text.match(WORD);if(!m)return null;const f=fold(m[0]),t=toks[0]||null;
    return {p,k,start,end,text,fold:f,lemma:t?low(t.lemma):null,pos:t?t.pos:null,t,toks,key:toks.length?toks.map(u=>low(u.lemma)+'/'+u.pos).join('+'):null,neg:neg.has(f)||toks.some(u=>neg.has(low(u.lemma)))}};
  // A passage of this text: verses v0 to v1 of all, from printed word k0 of the first to printed word k1 of the last.
  // -> {verses:[{ref,text,book,n}],items}; an item: p the verse's number in the passage, k its printed word, start and
  // end in the verse's text, text, fold, lemma and pos (of its first token t), toks all its tokens, key their lemmas and
  // classes, neg.
  function ours(all,v0,k0,v1,k1){
    const verses=[],items=[];
    for(let i=v0;i<=v1;i++){
      const v=all[i],from=i===v0?k0:0,to=i===v1?k1:v.words.length-1,by=new Map();
      for(const t of v.tokens){let a=by.get(t.w);if(!a)by.set(t.w,a=[]);a.push(t)}
      verses.push({ref:v.ref,text:v.text,book:v.book,n:i});
      for(let k=from;k<=to;k++){const w=v.words[k],x=item(i-v0,k,v.text.slice(w.start,w.end),w.start,w.end,by.get(k)||[]);if(x)items.push(x)}
    }
    return {verses,items};
  }
  // A passage of a text with no parse: list of [reference, text], from word k0 of the first to word k1 of the last
  // (words counted as echoes.js counts them).
  function plain(list,k0=0,k1=Infinity){
    const verses=[],items=[],G=new RegExp(WORD.source,'gu');
    list.forEach(([ref,text],p)=>{
      verses.push({ref,text});let k=0;
      for(const m of text.matchAll(G)){const here=k++;if((p===0&&here<k0)||(p===list.length-1&&here>k1))continue;
        items.push(item(p,here,m[0],m.index,m.index+m[0].length,[]))}
    });
    return {verses,items};
  }
  const worth=(a,b)=>a.fold===b.fold?3:(a.key&&a.key===b.key?2:0);
  // -> the differences and likenesses in order: [{op,a:[numbers of items of A],b:[of B]}], op 'same' (spelled alike;
  // words in a row are one entry), 'form' (one word each: same lemma and class, another spelling), 'other', 'first',
  // 'second'. null when the two passages are too long to be set beside each other here.
  function align(A,B){
    const n=A.length,m=B.length,W=m+1;if((n+1)*W>LIMIT)return null;
    // The best that can still be had from word i of A and word j of B on: its worth times K, less its breaks (K is more
    // than any number of breaks, so worth comes first). Three tables, by what came before: g0 nothing is paired yet;
    // g1 the last step paired two words; g2 words have been passed over since the last pair. Pairing after g2 closes a
    // break and costs 1; words passed over before the first pair or after the last cost nothing.
    const K=n+m+2,g0=new Int32Array((n+1)*W),g1=new Int32Array((n+1)*W),g2=new Int32Array((n+1)*W),G=[g0,g1,g2];
    for(let i=n-1;i>=0;i--)for(let j=m-1;j>=0;j--){
      const s=worth(A[i],B[j]),x=i*W+j,d=(i+1)*W+j,r=x+1;
      let b0=g0[d]>g0[r]?g0[d]:g0[r],b2=g2[d]>g2[r]?g2[d]:g2[r],b1=b2;
      if(s){const p=s*K+g1[d+1];if(p>b0)b0=p;if(p>b1)b1=p;if(p-1>b2)b2=p-1}
      g0[x]=b0;g1[x]=b1;g2[x]=b2;
    }
    const ops=[];let i=0,j=0,st=0,ga=[],gb=[];
    const flush=()=>{if(ga.length||gb.length)ops.push({op:ga.length&&gb.length?'other':ga.length?'first':'second',a:ga,b:gb});ga=[];gb=[]};
    while(i<n||j<m){
      if(i<n&&j<m){
        const s=worth(A[i],B[j]),x=i*W+j;
        if(s&&G[st][x]===s*K-(st===2?1:0)+g1[(i+1)*W+j+1]){
          flush();const last=ops[ops.length-1];
          if(s===3&&last&&last.op==='same'){last.a.push(i);last.b.push(j)}else ops.push({op:s===3?'same':'form',a:[i],b:[j]});
          i++;j++;st=1;continue;
        }
        st=st===0?0:2;const g=G[st];
        if(g[(i+1)*W+j]>=g[x+1])ga.push(i++);else gb.push(j++);
        continue;
      }
      if(i<n)ga.push(i++);else gb.push(j++);
    }
    flush();return ops;
  }
  // What a pair of passages differs in. places: the number of differences; same: words spelled alike; kinds:
  //  form      a word in another form (same lemma and class)
  //  name      one name in place of another (both PROPN)
  //  pronoun   one pronoun in place of another (both PRON)
  //  verb      one verb in place of another (both VERB or AUX)
  //  class     one word in place of another of the same class, none of the three above
  //  word      one word in place of another of another class, or with no parse on a side
  //  stretch   more than one word on a side in place of the other side's
  //  more      words on one side only
  //  negative  the two sides differ in the number of words that say no, among all words not spelled alike
  //  order     the words left unpaired are the same words on both sides, in another order (a word in another form
  //            can stand beside them: that is its own kind)
  const KINDS=['form','name','pronoun','verb','class','word','stretch','more','negative','order'],VERBS=new Set(['VERB','AUX']);
  // The kind of one difference by itself (one entry of align that is not 'same'): form, more, stretch, name, pronoun,
  // verb, class or word. negative and order are said of a pair as a whole, in sum.
  function kind(A,B,o){
    if(o.op==='same')return null;if(o.op==='form')return 'form';if(o.op!=='other')return 'more';
    if(o.a.length>1||o.b.length>1)return 'stretch';
    const a=A[o.a[0]],b=B[o.b[0]];
    return !a.pos||!b.pos?'word':a.pos==='PROPN'&&b.pos==='PROPN'?'name':a.pos==='PRON'&&b.pos==='PRON'?'pronoun':VERBS.has(a.pos)&&VERBS.has(b.pos)?'verb':a.pos===b.pos?'class':'word';
  }
  function sum(A,B,ops){
    const kinds=new Set(),ca=[],cb=[];let same=0,places=0,na=0,nb=0;
    for(const o of ops){
      if(o.op==='same'){same+=o.a.length;continue}
      places++;
      for(const x of o.a)if(A[x].neg)na++;for(const x of o.b)if(B[x].neg)nb++;
      if(o.op==='form'){kinds.add('form');continue}
      for(const x of o.a)ca.push(A[x]);for(const x of o.b)cb.push(B[x]);
      kinds.add(kind(A,B,o));
    }
    if(na!==nb)kinds.add('negative');
    if(ca.length&&ca.length===cb.length){const s=L=>L.map(x=>x.fold).sort().join(' ');if(s(ca)===s(cb))kinds.add('order')}
    return {places,same,first:A.length,second:B.length,kinds:KINDS.filter(k=>kinds.has(k))};
  }
  // Where one verb stands on both sides and the trees give it another subject or object. Only a verb whose lemma
  // stands once on each side is looked at (class VERB), so that it is plain which two are compared; the pairing of
  // the words is not used, since two passages with subject and object exchanged can pair the names instead of the verb.
  // -> for each such verb, in the order of the first passage: {kind:'subject'|'object'|'exchanged',verb:[item of A,
  // item of B],a:[tokens],b:[tokens]}. A subject is a dependent with the relation nsubj or nsubj:pass, an object one
  // with obj, and only one that lies inside the passage compared (CodWiki: a subject in the sentence around it would
  // be a difference outside the words set beside each other); the first of each is taken; two are alike when their
  // lemmas are. exchanged: the subject of each side is
  // the object of the other. The tokens are given so that a page can show the words and the relations, and a reader
  // can turn down a wrong tree.
  function roles(A,B){
    const verbs=S=>{const m=new Map();S.forEach((it,x)=>{if(it.t&&it.pos==='VERB'){let a=m.get(it.lemma);if(!a)m.set(it.lemma,a=[]);a.push(x)}});return m};
    const out=[],vb=verbs(B),inA=new Set(A.flatMap(it=>it.toks)),inB=new Set(B.flatMap(it=>it.toks)),L=t=>low(t.lemma);
    const one=(t,rels,inside)=>t.kids.filter(u=>rels.includes(u.rel)&&inside.has(u)).sort((x,y)=>x.i-y.i)[0]||null;
    for(const [lemma,xs] of verbs(A)){
      const ys=vb.get(lemma);if(xs.length!==1||!ys||ys.length!==1)continue;
      const x=xs[0],y=ys[0],a=A[x].t,b=B[y].t;
      const sa=one(a,['nsubj','nsubj:pass'],inA),sb=one(b,['nsubj','nsubj:pass'],inB),oa=one(a,['obj'],inA),ob=one(b,['obj'],inB);
      if(sa&&sb&&oa&&ob&&L(sa)===L(ob)&&L(oa)===L(sb)&&L(sa)!==L(oa)){out.push({kind:'exchanged',verb:[x,y],a:[sa,oa],b:[sb,ob]});continue}
      if(sa&&sb&&L(sa)!==L(sb))out.push({kind:'subject',verb:[x,y],a:[sa],b:[sb]});
      if(oa&&ob&&L(oa)!==L(ob))out.push({kind:'object',verb:[x,y],a:[oa],b:[ob]});
    }
    return out.sort((p,q)=>p.verb[0]-q.verb[0]);
  }
  // The text of one side: each verse of the passage whole. The stretch that is compared (from the passage's first
  // word to its last) stands in <span class="df-in">, the words of a difference inside it in <mark class="df-OP"> (and
  // df-neg on a word that says no), and what lies outside the stretch in <span class="df-out">: those words are not
  // compared (CodWiki: a reader must see where the comparison starts and stops). side 'a' or 'b'. esc escapes; ref(v)
  // gives the small number before a verse.
  function marked(P,ops,side,esc,ref=v=>v.ref){
    const cls=new Map();for(const o of ops)if(o.op!=='same')for(const x of o[side])cls.set(x,o.op);
    const by=P.verses.map(()=>[]),last=P.verses.length-1;P.items.forEach((it,x)=>by[it.p].push([it,x]));
    return P.verses.map((v,p)=>{
      const its=by[p],head='<span class="ec-v"><sup>'+esc(ref(v))+'</sup> ',out=s=>s?'<span class="df-out">'+esc(s)+'</span>':'';
      if(!its.length)return head+out(v.text)+'</span>';
      // the first verse is compared from its first word of the passage, the last verse to its last; verses between whole
      const from=p===0?its[0][0].start:0,to=p===last?its[its.length-1][0].end:v.text.length;let at=from,inner='';
      for(const [it,x] of its){const c=cls.get(x);if(!c)continue;
        inner+=esc(v.text.slice(at,it.start))+'<mark class="df-'+c+(it.neg?' df-neg':'')+'">'+esc(v.text.slice(it.start,it.end))+'</mark>';at=it.end}
      return head+out(v.text.slice(0,from))+'<span class="df-in">'+inner+esc(v.text.slice(at,to))+'</span>'+out(v.text.slice(to))+'</span>';
    }).join(' ');
  }
  // The differences alone, for a table with one row each: {op,before,first,second,after,a,b}; first and second are the
  // words of the two sides as printed, before and after up to around paired words on each side of the difference
  // (taken from the first passage). a and b: the items, for opening the passage.
  function rows(A,B,ops,around=3){
    const out=[],txt=(S,xs)=>xs.map(x=>S[x].text).join(' ');
    ops.forEach((o,n)=>{
      if(o.op==='same')return;
      const prev=ops[n-1],next=ops[n+1],ctx=(q,end)=>!q||q.op==='other'||q.op==='first'||q.op==='second'?'':txt(A,end?q.a.slice(-around):q.a.slice(0,around));
      out.push({op:o.op,before:ctx(prev,true),first:txt(A,o.a),second:txt(B,o.b),after:ctx(next,false),a:o.a.map(x=>A[x]),b:o.b.map(x=>B[x]),
        neg:o.a.some(x=>A[x].neg)||o.b.some(x=>B[x].neg)});
    });
    return out;
  }
  return {ours,plain,align,sum,kind,roles,marked,rows,worth,fold,NEG,KINDS,LIMIT};
})();
if(typeof module!=='undefined')module.exports=makeCompare;
