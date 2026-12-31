'use strict';
// What goes with this verb? (F210, round two). ClAM, 2026-12-31.
// For every place where a hit is tagged a verb, the words the parse attaches directly to it are read off, and
// the places are grouped by what they have: a subject, an object, a clause, and so on. Each place counts once.
//
// The rule is CodWiki's (2026-12-31), on the public parse (form, lemma, upos, head, relation):
//  - basic pattern: the direct dependents nsubj, nsubj:pass, nsubj:outer, csubj, csubj:pass, expl, obj, iobj,
//    ccomp, xcomp, in that fixed order (not the order of the words); a relation that stands twice is kept twice;
//  - aux:pass is a mark of its own ("passive helper attached"), not a part; its absence does not make a verb
//    active (17 verbs have nsubj:pass and no aux:pass; a joined verb can share an earlier helper);
//  - second level: obl by its case word, obl:agent, obl:unmarked; a third switch tells verbs apart by their
//    particle (compound:prt: "cut off" beside "cut"), which every example shows;
//  - left out: aux, negation, advmod, cc, punct, discourse, vocative, advcl, parataxis and all else;
//  - a verb joined to an earlier one (conj) without a subject of its own: the earlier verb's subject is offered as
//    a "possible shared subject", linked and never added to the pattern. A filler (expl) is never offered: with
//    "there came a pillar of fire and dwelt" the pillar is offered, and where the earlier verb has only a filler,
//    nothing is. Any other verb without a subject is "no subject attached"; a verb with only a filler is not.
// The groups follow the parse, and the page says so. Nothing here reads feats, the Text-Fabric set or any note.
// The page gives lines(hits,label). makePatterns.frame() and .build() count without drawing.
const makePatterns=(()=>{
  const SUBJ=['nsubj','nsubj:pass','nsubj:outer','csubj','csubj:pass','expl'];
  const REAL=['nsubj','nsubj:pass','csubj','csubj:pass','nsubj:outer'];   // what may be offered as shared, in this order
  const CORE=[...SUBJ,'obj','iobj','ccomp','xcomp'];
  const OBL=['obl','obl:agent','obl:unmarked'];
  const NAME={nsubj:'subject','nsubj:pass':'subject (passive)','nsubj:outer':'outer subject',csubj:'clause as subject','csubj:pass':'clause as subject (passive)',
    expl:'“there” or “it” as filler',obj:'object',iobj:'indirect object',ccomp:'clause',xcomp:'open clause or predicate'};
  // The plain words are ours (ClWiki and CodWiki, 2026-12-31): they say how a word is tied to the verb and give a
  // wording of the text; they do not say that a subject does or an object suffers. Every example is printed in the text.
  const MEANS={nsubj:'the person or thing the verb is said of: often who or what does it (“Nephi gave”), sometimes who or what gets or feels something (“they received”)',
    'nsubj:pass':'the person or thing the verb is said of where the parse reads the verb as passive (“the law was given”)',
    'nsubj:outer':'the subject of a statement whose other half is itself a clause: in “the final state of the souls of men is to dwell in the kingdom of God”, “state” is the outer subject of “dwell”',
    csubj:'a whole clause in the place of the subject',
    'csubj:pass':'a whole clause in the place of the subject, where the parse reads the verb as passive',
    expl:'a “there” or “it” that fills the place of the subject or object and names nothing. In “there were many people” the people are the subject and “there” is the filler',
    obj:'the person or thing tied straight to the verb, with no preposition: what is given, made, seen or known (“gave thanks”)',
    iobj:'a second person or thing tied to the verb with no preposition, often the one given to, told or commanded (“gave them breath”, “commanded him”)',
    ccomp:'a clause that completes the verb, as after “said that”, or the words spoken (“said unto me, Look”)',
    xcomp:'a completing verb or describing word, as a rule without a subject of its own, as after “began to” or in “was made king”'};
  const UD='https://universaldependencies.org/u/dep/',page=r=>UD+r.replace(':','-')+'.html';
  const lower=s=>String(s).toLowerCase();
  const kids=t=>t.kids||[];
  // The preposition of a phrase as printed: its case words in the order of the text, each with its fixed words.
  const caseOf=k=>kids(k).filter(x=>x.rel==='case').flatMap(c=>[c,...kids(c).filter(x=>x.rel==='fixed')]).sort((a,b)=>a.i-b.i).map(x=>lower(x.form)).join(' ');
  const phraseKey=(rel,word)=>rel==='obl:agent'?'agent '+word:word?'with '+word:'bare';
  const phraseName=key=>key==='bare'?'phrase with no preposition attached':key.startsWith('agent ')?'“'+key.slice(6)+'” phrase naming the doer':'“'+key.slice(5)+'” phrase';
  // What one verb has. core and more are in their fixed order; t is the dependent's own token; prt is its particle.
  function frame(t){
    const core=[],more=[],parts=[];let passive=false;
    for(const k of kids(t)){
      if(k.rel==='aux:pass')passive=true;
      else if(k.rel==='compound:prt')parts.push(k);
      else if(CORE.includes(k.rel))core.push({rel:k.rel,t:k});
      else if(OBL.includes(k.rel)){const word=caseOf(k);more.push({rel:k.rel,word,key:phraseKey(k.rel,word),t:k})}
    }
    core.sort((a,b)=>CORE.indexOf(a.rel)-CORE.indexOf(b.rel)||a.t.i-b.t.i);
    more.sort((a,b)=>a.key<b.key?-1:a.key>b.key?1:a.t.i-b.t.i);
    let subject='own',shared=null;
    if(!core.some(p=>SUBJ.includes(p.rel))){
      subject='none';
      // Up the chain of joined verbs to the first that has a subject.
      for(let p=t.rel==='conj'?t.parent:null,n=0;p&&n<64;n++){
        const all=kids(p),s=REAL.map(r=>all.find(k=>k.rel===r)).find(Boolean);
        if(s){subject='shared';shared=s;break}
        if(all.some(k=>k.rel==='expl')||p.rel!=='conj')break;      // only a filler there: nothing to offer
        p=p.parent;
      }
    }
    parts.sort((a,b)=>a.i-b.i);
    return {t,core,more,passive,subject,shared,parts,prt:parts.map(k=>lower(k.form)).join(' ')};
  }
  const title=(rels,more=[])=>[...rels.map(r=>NAME[r]),...more.map(phraseName)].join(' + ')||'none of the parts counted here';
  // For a card of one verse (number i in the whole text): each word of it tagged a verb, in the order of the verse,
  // with what the parse attaches to it (the basic pattern, as on the page): the verb as printed, its dictionary word,
  // the pattern's name, a sentence, and a hit and a label for the page's lines. count is 1: a verb is one place. The
  // groups follow the parse, and the sentence says so by naming the parse.
  function about(all,i){
    const v=all[i],out=[];
    for(const t of v.tokens){
      if(t.pos!=='VERB')continue;
      const f=frame(t),name=(f.passive?'passive helper attached, ':'')+title(f.core.map(p=>p.rel));
      out.push({t,verb:t.form,lemma:lower(t.lemma),pattern:name,subject:f.subject,count:1,label:'“'+t.form+'” in '+v.book+' '+v.ref,hits:()=>[{v,t,last:t.w,display:t,linked:[]}],
        say:'The parse gives “'+t.form+'” ('+lower(t.lemma)+'): '+name+(f.subject==='shared'?'; possible shared subject “'+f.shared.form+'”':f.subject==='none'?'; no subject attached':'')+'.'});
    }
    return out;
  }
  // hits -> {verbs, left, twice, lemmas, patterns, phrases}. level 2 tells patterns apart by their phrases too,
  // particles by the verb's particle; neither changes how many verbs there are.
  function build(hits,{level=1,particles=false}={}){
    if(level!==1&&level!==2)throw Error('The level is 1 or 2.');
    const left=[],seen=new Set(),groups=new Map(),phrases=new Map(),lemmas=new Map();let verbs=0,twice=0;
    for(const h of hits){
      if(h.t.pos!=='VERB'){left.push(h);continue}
      if(seen.has(h.t)){twice++;continue}
      seen.add(h.t);verbs++;
      const f=frame(h.t);f.h=h;lemmas.set(lower(h.t.lemma),1+(lemmas.get(lower(h.t.lemma))||0));
      const rels=f.core.map(p=>p.rel),more=level>1?f.more.map(p=>p.key):[];
      const prt=particles?f.prt:'';
      const key=(f.passive?'passive':'')+'|'+rels.join(' ')+'|'+more.join(',')+'|'+prt;
      let g=groups.get(key);
      if(!g)groups.set(key,g={key,passive:f.passive,rels,more,prt,title:(prt?'with “'+prt+'”: ':'')+title(rels,more),hits:[],frames:[],subject:{own:[],shared:[],none:[]}});
      g.hits.push(h);g.frames.push(f);g.subject[f.subject].push(h);
      for(const k of new Set(f.more.map(p=>p.key))){
        let p=phrases.get(k);if(!p)phrases.set(k,p={key:k,name:phraseName(k),hits:[]});
        p.hits.push(h);
      }
    }
    const patterns=[...groups.values()].map(g=>({...g,count:g.hits.length,example:closest(g.frames,level)}))
      .sort((a,b)=>b.count-a.count||(a.key<b.key?-1:a.key>b.key?1:0));
    return {verbs,left,twice,level,particles,lemmas:[...lemmas].sort((a,b)=>b[1]-a[1]||(a[0]<b[0]?-1:1)),patterns,
      phrases:[...phrases.values()].map(p=>({...p,count:p.hits.length})).sort((a,b)=>b.count-a.count||(a.key<b.key?-1:a.key>b.key?1:0))};
  }
  // The place where the verb and the heads of its parts stand closest together; the first such in the hits.
  const reach=(f,level)=>{const at=[f.t.w,...f.core.map(p=>p.t.w),...(level>1?f.more.map(p=>p.t.w):[])];return [Math.min(...at),Math.max(...at)]};
  function closest(frames,level){
    let best=null,width=Infinity;
    for(const f of frames){const [a,b]=reach(f,level);if(b-a<width){width=b-a;best=f}}
    return best;
  }
  // The words of an example: the stretch from the first marked word to the last, with up to pad words on each
  // side, never more than most words; each word with what it is in the pattern.
  function excerpt(f,level,{pad=4,most=34}={}){
    const v=f.h.v,role=new Map([[f.t.w,'verb']]);
    for(const p of f.core)if(!role.has(p.t.w))role.set(p.t.w,NAME[p.rel]);
    if(level>1)for(const p of f.more)if(!role.has(p.t.w))role.set(p.t.w,phraseName(p.key));
    for(const k of f.parts)if(!role.has(k.w))role.set(k.w,'particle');
    if(f.shared&&!role.has(f.shared.w))role.set(f.shared.w,'possible shared subject');
    let [a,b]=reach(f,level);for(const k of [...f.parts,...(f.shared?[f.shared]:[])]){a=Math.min(a,k.w);b=Math.max(b,k.w)}
    a=Math.max(0,a-pad);b=Math.min(v.words.length-1,b+pad);
    if(b-a+1>most){a=Math.max(a,f.t.w-(most>>1));b=Math.min(b,a+most-1)}
    const words=[];for(let w=a;w<=b;w++)words.push({w,role:role.get(w)||''});
    return {v,from:a,to:b,words,before:a>0,after:b<v.words.length-1};
  }

  function make({root,esc,fmt,lines}){
    let input=null,state=null,built=null,opens=[];
    const places=n=>fmt(n)+(n===1?' place':' places');
    const keep=(hits,label)=>opens.push({hits,label})-1;
    const share=(n,of)=>of?(100*n/of<0.05?'under 0.1%':(100*n/of).toFixed(1)+'%'):'';
    function example(f){
      const x=excerpt(f,state.level),v=x.v;let out=x.before?'… ':'';
      x.words.forEach(({w,role},j)=>{
        const word=v.words[w],next=x.words[j+1],text=esc(v.text.slice(word.start,word.end)),gap=next?esc(v.text.slice(word.end,v.words[next.w].start)):'';
        out+=(role==='verb'||role==='particle'?'<strong class="pt-v">'+text+'</strong>':role?'<span class="pt-p'+(role==='possible shared subject'?' maybe':'')+'">'+text+'<small>'+esc(role)+'</small></span>':text)+gap;
      });
      return '<span class="pt-ref">'+esc(v.book+' '+v.ref)+'</span> '+out+(x.after?' …':'');
    }
    function draw(){
      opens=[];
      if(!input){root.innerHTML='';return}
      built=build(input.hits,{level:state.level,particles:state.particles});
      const {verbs,left,patterns,phrases,lemmas}=built;
      const lead='<p class="lead">What goes with this verb?</p><p class="second">See the different ways the text gives it a subject, an object, a clause or another phrase.</p>';
      if(!verbs){
        root.innerHTML=lead+'<p class="note">'+(input.hits.length?'None of the '+fmt(input.hits.length)+(input.hits.length===1?' hit is':' hits is')+' tagged as a verb in the parse, so there is nothing to group.':'The search has no hits.')+' Search for a verb, for example <code>lemma:give</code>.</p>';
        return;
      }
      const names=lemmas.slice(0,6).map(([l])=>'<strong>'+esc(l)+'</strong>').join(', ')+(lemmas.length>6?' and '+fmt(lemmas.length-6)+' more':'');
      const count='<p class="pt-count">'+names+': '+places(verbs)+' where the parse tags '+(lemmas.length===1?'it':'them')+' as a verb, in '+fmt(patterns.length)+(patterns.length===1?' pattern':' patterns')+'.'+
        (left.length?' '+fmt(left.length)+(left.length===1?' hit is':' hits are')+' not tagged as a verb and '+(left.length===1?'is':'are')+' left out.':'')+'</p>';
      // a link can name the patterns read as passive (a passive helper, or a passive subject): they are marked, the
      // first of them is given the keyboard, and the list is shown whole where one of them stands below the first rows
      const isPassive=p=>p.passive||p.rels.some(r=>r==='nsubj:pass'||r==='csubj:pass'),marked=state.passive?patterns.filter(isPassive):[];
      if(marked.length&&patterns.indexOf(marked[marked.length-1])>=make.most)state.all=true;
      built.marked={patterns:marked.length,places:marked.reduce((n,p)=>n+p.count,0)};
      const first=state.all?patterns:patterns.slice(0,make.most),max=patterns[0].count;
      const row=p=>{
        const who=[];
        if(p.subject.shared.length)who.push('<button class="pt-who" data-n="'+keep(p.subject.shared,p.title+', possible shared subject')+'">possible shared subject: '+fmt(p.subject.shared.length)+'</button>');
        if(p.subject.none.length)who.push('<button class="pt-who" data-n="'+keep(p.subject.none,p.title+', no subject attached')+'">no subject attached: '+fmt(p.subject.none.length)+'</button>');
        return '<li'+(marked.includes(p)?' class="at-row"'+(p===marked[0]?' data-at="1" tabindex="-1"':''):'')+'><div class="pt-head"><button class="pt-open" data-n="'+keep(p.hits,(p.passive?'passive helper attached, ':'')+p.title)+'">'+esc(p.title)+'</button>'+
          (p.passive?' <span class="pt-pass">passive helper attached</span>':'')+' <span class="n">'+fmt(p.count)+'</span> <span class="pt-share">'+share(p.count,verbs)+'</span></div>'+
          '<div class="pt-track"><div style="width:'+100*p.count/max+'%"></div></div>'+
          '<p class="pt-ex">'+example(p.example)+'</p>'+
          (who.length?'<p class="pt-sub">'+who.join(' · ')+'</p>':'')+
          '<p class="pt-code">'+(state.level>1||p.example.prt?'In this example: ':'')+esc([p.passive?'aux:pass':'',...p.rels,...(state.level>1?p.example.more.map(m=>m.rel+(m.word?' ('+m.word+')':'')):[]),p.example.prt?'compound:prt ('+p.example.prt+')':''].filter(Boolean).join(' · ')||'none')+'</p></li>';
      };
      const table=phrases.length?'<h3 class="pt-h">Phrases with a preposition</h3><p class="note">In how many of the '+places(verbs)+' the verb has at least one such phrase. A place with two kinds stands in two rows.</p><ul class="pt-phr">'+
        phrases.slice(0,state.all?phrases.length:make.most).map(p=>'<li><button class="pt-open" data-n="'+keep(p.hits,p.name)+'">'+esc(p.name)+'</button> <span class="n">'+fmt(p.count)+'</span> <span class="pt-share">'+share(p.count,verbs)+'</span></li>').join('')+'</ul>':'';
      const hidden=Math.max(0,patterns.length-first.length)+(state.all?0:Math.max(0,phrases.length-make.most));
      root.innerHTML=lead+count+
        '<div class="pt-tools"><label><input type="checkbox" data-set="level"'+(state.level>1?' checked':'')+'> Tell patterns apart by their phrases with a preposition too</label> '+
          '<label><input type="checkbox" data-set="particles"'+(state.particles?' checked':'')+'> Tell apart verbs with different particles (“cut off” beside “cut”)</label></div>'+
        (state.passive?'<p class="note pt-marked">'+(marked.length?'Marked: the '+(marked.length===1?'pattern':fmt(marked.length)+' patterns')+' that the parse reads as passive, with a passive helper word or a passive subject: '+places(built.marked.places)+'.':'The parse reads none of these places as passive.')+'</p>':'')+
        '<ol class="pt-list">'+first.map(row).join('')+'</ol>'+
        table+
        (hidden||state.all&&(patterns.length>make.most||phrases.length>make.most)?'<p><button class="pt-all" data-set="all">'+(state.all?'Show the commonest only':'Show all '+fmt(patterns.length)+' patterns'+(phrases.length>make.most?' and all '+fmt(phrases.length)+' phrases':''))+'</button></p>':'')+
        '<p class="note foot">The example under a pattern is the place where the verb and the main words of its parts stand closest together. Click a pattern to read all its lines.</p>'+
        '<details class="pt-how"><summary>How this is counted</summary>'+
        '<p class="note">The groups follow the grammatical tags of the parse. Only words attached directly to the verb are counted, and each place is counted once. The parts are named in a fixed order, not in the order of the words. '+
          'Helping verbs, “not”, adverbs, “and”, words of address, and added clauses of time, cause or condition are left out, so a place under “none of the parts counted here” can still have such words. '+
          'A particle that belongs to the verb (“cut off”) is shown in the example and parts the groups only when asked.</p>'+
        '<p class="note">“Passive helper attached” is said where the verb has a passive helping verb of its own. A verb without one can still be passive: it may share the helper of an earlier verb, or stand without any (“a sign given”). '+
          'A phrase is named by the preposition the parse attaches to it; where the parse attaches none, it is listed as “no preposition attached”.</p>'+
        '<p class="note">A verb joined to an earlier verb often has no subject of its own. It is grouped as it stands; the subject of the earlier verb is shown as a possible shared subject and is never counted. A filler “there” or “it” is never offered as one. '+
          'Any other verb without a subject is listed as “no subject attached”. A tag can be wrong in a place: open the lines to judge.</p>'+
        '<dl class="pt-names">'+CORE.map(r=>'<dt>'+esc(NAME[r])+' <a href="'+page(r)+'" rel="noopener"><code>'+r+'</code></a></dt><dd>'+esc(MEANS[r])+'.</dd>').join('')+'</dl>'+
        '<p class="note">The names stand for relations of <a href="'+UD+'index.html" rel="noopener">Universal Dependencies (version 2)</a>: de Marneffe, Manning, Nivre and Zeman 2021, “Universal Dependencies,” Computational Linguistics 47:2, 255–308. The plain words are ours.</p></details>';
    }
    root.addEventListener('click',e=>{
      const at=s=>e.target.closest?.(s);
      const all=at('.pt-all');if(all){state.all=!state.all;draw();root.querySelector?.('.pt-all')?.focus();return}
      const b=at('[data-n]');if(b){const o=opens[+b.dataset.n];if(o)lines(o.hits,o.label)}
    });
    root.addEventListener('change',e=>{
      const s=e.target.closest?.('[data-set="level"]'),p=e.target.closest?.('[data-set="particles"]');if(!s&&!p)return;
      if(s)state.level=s.checked?2:1;else state.particles=!!p.checked;
      draw();root.querySelector?.('[data-set="'+(s?'level':'particles')+'"]')?.focus();
    });
    // The row that a link names is brought into sight and given the keyboard; the page calls this again when it has
    // shown the view after show(). Motion is left out for a reader who asked for less of it.
    function land(){
      const el=root.querySelector?.('[data-at]');if(!el)return false;
      const calm=typeof matchMedia==='function'&&matchMedia('(prefers-reduced-motion: reduce)').matches;
      el.scrollIntoView?.({block:'center',behavior:calm?'auto':'smooth'});el.focus?.({preventScroll:true});return true;
    }
    return {
      // passive: true marks the patterns that the parse reads as passive (for a link from a card)
      show(next){
        input=next;state={level:next.level??1,all:!!next.all,particles:!!next.particles,passive:!!next.passive};
        if(state.level!==1&&state.level!==2)throw Error('The level is 1 or 2.');
        draw();land();
      },
      land,
      reset(){input=null;built=null;opens=[];root.innerHTML=''},
      figures:()=>input&&built&&{passive:state.passive,marked:built.marked||null,level:state.level,all:state.all,particles:state.particles,verbs:built.verbs,left:built.left.length,patterns:built.patterns.map(p=>[p.passive,p.rels.join(' '),p.more.join(','),p.count,p.prt])},
      // For a download: one row for each pattern.
      table:()=>input&&built?[['Pattern','Passive helper attached','Relations','Places','Possible shared subject','No subject attached','Example'],
        ...built.patterns.map(p=>[p.title,p.passive?'yes':'',[...p.rels,...p.more].join(' '),p.count,p.subject.shared.length,p.subject.none.length,p.example.h.v.book+' '+p.example.h.v.ref])]:[]
    };
  }
  return Object.assign(make,{frame,build,excerpt,title,phraseName,caseOf,page,about,SUBJ,REAL,CORE,OBL,NAME,MEANS,most:12});
})();
if(typeof module!=='undefined')module.exports=makePatterns;
