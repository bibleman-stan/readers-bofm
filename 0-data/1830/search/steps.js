'use strict';
// "Build a search, step by step": how a search is made, one piece at a time (F210). ClAM, 2026-12-30.
// Stan, 2026-12-31 01:00Z: "a few "guided examples of how to build interesting searches" could spur some follow-on
// creativity". The guide lists finished searches; here each path starts small and changes one piece, says in a
// sentence what the piece does, and shows the count the page's own search gives at that step. Nothing is stored:
// every count is made when the step is opened. At the end of a path the reader is asked to change something.
// The line with blanks makes "A NEARn B" from two words and a distance.
// The page gives find(query) -> hits (or a promise of them) and open({query,view}) to run a search in the page.
// It may also give parts(query) -> the parts of a search in order, to colour them as the lines do.
const makeSteps=(()=>{
  // add: the piece that is new at this step, as it stands in the search (shown in bold).
  const paths=[
    {id:'pattern',title:'From one word to a pattern',steps:[
      {query:'heart',add:'heart',say:'One word finds that spelling, and nothing else.'},
      {query:'lemma:heart',add:'lemma:',say:'“lemma:” asks for the dictionary word, so “hearts” is found too.'},
      {query:'lemma:heart NEAR hard*',add:'NEAR hard*',say:'NEAR keeps the places with a second word within five words. The star lets “hard” end in any way: hardened, hardness.'},
      {query:'lemma:heart NEAR hard*|soft*',add:'|soft*',say:'The bar means “or”: hard or soft.'}],
      end:'Now change something. Put “stiff*” where “soft*” stands, or “neck” where “heart” stands.'},
    {id:'both',title:'Together, or one without the other',steps:[
      {query:'faith',add:'faith',say:'Start with one word.'},
      {query:'faith AND works',add:'AND works',say:'AND keeps the verses that hold both words, anywhere in the verse.'},
      {query:'faith NOT works',add:'NOT works',say:'NOT keeps the verses that hold the first word and not the second. Together with the step before, these are all the verses with “faith”.'}],
      end:'Now change something. Put “hope” where “works” stands, or turn the two words round.'},
    {id:'close',title:'How close is close?',steps:[
      {query:'heaven NEAR10 earth',add:'NEAR10',say:'NEAR10 means within ten words, on either side. It reaches as far as “heaven above … the earth beneath”.'},
      {query:'heaven NEAR5 earth',add:'NEAR5',say:'Five words. NEAR without a number means the same. Wordings like “in heaven and in earth” stay.'},
      {query:'heaven NEAR2 earth',add:'NEAR2',say:'Two words: one word at most may stand between. What is left is “heaven and earth”.'}],
      end:'Now change something. Try NEAR1, side by side, or put “day” and “night” in the two places.'},
    {id:'order',title:'Which comes first?',steps:[
      {query:'inasmuch AND prosper',add:'AND prosper',say:'Both words in one verse, in either order.'},
      {query:'inasmuch BEFORE prosper',add:'BEFORE',say:'BEFORE keeps the verses where the first word stands before the second.'},
      {query:'inasmuch AFTER prosper',add:'AFTER',say:'AFTER is the other order. A verse can be in both lists when a word stands in it twice.'}],
      end:'Now change something. Try “if” and “then”, or “first” and “last”.'},
    {id:'kind',title:'A word beside a kind of word',steps:[
      {query:'commanded',add:'commanded',say:'Start with one word.'},
      {query:'commanded near5(pos:ADJ)',add:'near5(pos:ADJ)',say:'near5( ) asks for something within five words. “pos:ADJ” is any adjective, by the parse of this text.'},
      {query:'commanded near5(pos:ADJ)',add:'',view:'Matching words',say:'See which adjectives stand nearby, and how often. Standing near does not say what an adjective describes: open a line to see.'}],
      end:'Now change something. Put NOUN where ADJ stands, or 2 where 5 stands.'}
  ];
  const distances=[1,2,3,4,5,6,7,8,9,10];
  // One word for a blank: the first word typed, in small letters (so that it is never read as AND or NOT),
  // and only letters, apostrophes, hyphens and the star.
  const word=x=>(String(x??'').trim().split(/\s+/)[0]||'').replace(/[^\p{L}’'*-]/gu,'').toLowerCase();
  const blank=(a,n,b)=>{const x=word(a),y=word(b);return x&&y&&distances.includes(+n)?x+' NEAR'+(+n)+' '+y:''};

  const part=i=>'part hue'+i%4+' stroke'+(i+Math.floor(i/4))%4+(i>=4?' again':'');
  function make({root,esc,fmt,find,open,parts}){
    let state=null;
    const count=async(s,query)=>{
      if(s.counts.has(query))return;
      try{
        const r=await find(query),hits=Array.isArray(r)?r:r?.hits||[];
        s.counts.set(query,{n:hits.length,verses:new Set(hits.map(h=>h.v)).size});
      }catch(err){s.counts.set(query,{error:String(err?.message||err)})}
    };
    const figure=c=>!c?'<span class="st-n">counting…</span>':c.error?'<span class="st-n st-bad" role="alert">This search could not be read: '+esc(c.error)+'</span>'
      :'<span class="st-n"><strong>'+fmt(c.n)+'</strong> '+(c.n===1?'place':'places')+' in '+fmt(c.verses)+' '+(c.verses===1?'verse':'verses')+'</span>';
    // The search as written, with each of its parts in the colour the page gives that part in the lines
    // (parts(query) gives the parts in order; the rule of colours is the page's, app.js), and the new piece in bold.
    const shownQuery=st=>{
      const q=st.query,n=q.length,of=new Array(n).fill(-1),fresh=new Array(n).fill(false);
      let labels=[];try{labels=parts?.(q)||[]}catch{}
      let from=0;
      labels.forEach((l,i)=>{let at=q.indexOf(l,from);if(at<0)at=q.indexOf(l);if(at<0||!l)return;of.fill(i,at,at+l.length);from=at+l.length});
      const a=st.add?q.indexOf(st.add):-1;if(a>=0)fresh.fill(true,a,a+st.add.length);
      let out='',bold=false;
      for(let i=0;i<n;){
        let j=i;while(j<n&&of[j]===of[i]&&fresh[j]===fresh[i])j++;
        if(fresh[i]!==bold){out+=bold?'</b>':'<b>';bold=!bold}
        const x=esc(q.slice(i,j));
        out+=of[i]>=0?'<span class="'+part(of[i])+'" title="Part '+(of[i]+1)+' of this search">'+x+'</span>':x;i=j;
      }
      return out+(bold?'</b>':'');
    };
    function draw(s){
      state=s;
      const p=s.path===null?null:paths[s.path];
      const list=p?'<ol class="st-list">'+p.steps.slice(0,s.shown).map((st,k)=>'<li><code class="st-q">'+shownQuery(st)+'</code>'+(st.view?'<span class="st-view">shown as '+esc(st.view)+'</span>':'')+
        '<p class="st-say">'+esc(st.say)+'</p><p class="st-foot">'+figure(s.counts.get(st.query))+'<button class="st-run" data-k="'+k+'">Open this search</button></p></li>').join('')+'</ol>'+
        (s.shown<p.steps.length?'<button class="st-next">Add the next piece</button>'
          :'<p class="st-end">'+esc(p.end)+' <button class="st-run" data-k="'+(p.steps.length-1)+'">Open the last search</button></p>'):'';
      const b=s.blank,bq=blank(b.a,b.n,b.b);
      root.innerHTML='<section class="steps"><h3>Build a search, step by step</h3><p class="note">Each path starts small and changes one piece at a time. The count is made by the search itself, as you go.</p>'+
        '<div class="st-paths" role="group" aria-label="Paths">'+paths.map((x,i)=>'<button data-path="'+i+'" aria-pressed="'+(s.path===i)+'">'+esc(x.title)+'</button>').join('')+'</div>'+list+
        '<form class="st-blank"><span>Or fill the blanks: find</span><input name="a" value="'+esc(b.a)+'" aria-label="First word" placeholder="flocks" autocomplete="off" spellcheck="false"><span>within</span>'+
        '<select name="n" aria-label="How many words">'+distances.map(d=>'<option'+(d===+b.n?' selected':'')+'>'+d+'</option>').join('')+'</select><span>'+(+b.n===1?'word':'words')+' of</span>'+
        '<input name="b" value="'+esc(b.b)+'" aria-label="Second word" placeholder="herds" autocomplete="off" spellcheck="false"><button>Count</button>'+
        (b.query?'<span class="st-made"><code class="st-q">'+esc(b.query)+'</code> '+figure(s.counts.get(b.query))+'<button type="button" class="st-run" data-blank="1">Open this search</button></span>':
          b.tried?'<span class="st-n st-bad">Put one word in each blank.</span>':'')+'</form></section>';
    }
    // Shows a step and counts it; the count is drawn when it arrives, unless the reader has moved on.
    async function reveal(s){
      draw(s);
      const p=paths[s.path],q=p.steps[s.shown-1].query;
      if(!s.counts.has(q)){await count(s,q);if(state===s&&s.path!==null&&paths[s.path]===p)draw(s)}
    }
    root.addEventListener?.('click',e=>{
      const s=state;if(!s)return;const t=e.target.closest?.bind(e.target);if(!t)return;
      let b;
      if((b=t('[data-path]'))){const i=+b.dataset.path;if(s.path===i){s.path=null;draw(s);return}s.path=i;s.shown=1;return reveal(s)}
      if((b=t('.st-next'))){if(s.path===null||s.shown>=paths[s.path].steps.length)return;s.shown++;return reveal(s)}
      if((b=t('.st-run'))){
        if(b.dataset.blank){if(s.blank.query)open?.({query:s.blank.query});return}
        if(s.path===null)return;const st=paths[s.path].steps[+b.dataset.k];if(st)open?.({query:st.query,view:st.view});
      }
    });
    const read=f=>({a:String(f.a?.value??''),n:+(f.n?.value??5),b:String(f.b?.value??'')});
    root.addEventListener?.('submit',e=>{
      const f=e.target.closest?.('.st-blank');if(!f)return;e.preventDefault?.();
      api.fill(read(f));
    });
    const api={
      show(){draw({path:null,shown:0,counts:new Map(),blank:{a:'',n:5,b:'',query:'',tried:false}})},
      // Fills the blanks and counts the search they make.
      async fill({a,n,b}){
        const s=state;if(!s)return;
        const query=blank(a,n,b);s.blank={a:word(a),n:+n||5,b:word(b),query,tried:true};draw(s);
        if(query&&!s.counts.has(query)){await count(s,query);if(state===s&&s.blank.query===query)draw(s)}
      },
      reset(){state=null;root.innerHTML=''},
      figures:()=>state&&{path:state.path===null?null:paths[state.path].id,shown:state.shown,blank:state.blank.query,
        counts:Object.fromEntries([...state.counts].map(([q,c])=>[q,c.error?c.error:[c.n,c.verses]]))}
    };
    return api;
  }
  return Object.assign(make,{paths,blank,word,distances,part});
})();
if(typeof module!=='undefined')module.exports=makeSteps;
