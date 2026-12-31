// Run on an assembled site or the committed reader and concordance directories.
// Derive expected spellings and positions from the printed text, never from parse tokens.
import {readFileSync as read, existsSync} from 'node:fs';
import {join} from 'node:path';
import {runInNewContext} from 'node:vm';
import {gunzipSync} from 'node:zlib';
import assert from 'node:assert/strict';

const [dir='0-data/1830/reader', mode='both'] = process.argv.slice(2);
assert(['reader','analysis','both'].includes(mode),'use [site] [reader|analysis|both]');
const search=existsSync(join(dir,'analysis/search'))?join(dir,'analysis/search'):join(dir,'../search');
const text = (base,file)=>read(join(base,file),'utf8');
const index=JSON.parse(text(dir,'data/search_index.json'));
const norm=s=>s.toLowerCase().replace(/[’‘]/g,"'");
const ref=v=>index.books[v.b]+' '+v.c+':'+v.v;
const forms=new Map(), specials=new Set();
let compounds=0, possessives=0;
for(const v of index.verses){
  for(const m of v.t.matchAll(/[a-z]+(?:[-'’][a-z]+)*['’]?/gi)){
    const w=norm(m[0]);
    if(!forms.has(w)) forms.set(w,[]);
    forms.get(w).push([ref(v),m.index]);
    if(w.includes('-')){compounds++; specials.add(w)}
    if(w.endsWith("'")){possessives++; specials.add(w)}
  }
}
console.log(index.verses.length,'verses,',compounds,'compounds,',possessives,'final apostrophes');
// Text 13. Recheck against the edition when its text changes.
assert.deepEqual([index.verses.length,compounds,possessives],[6604,142,15]);
let failures=0;
function check(name,actual,expected){
  if(JSON.stringify(actual)===JSON.stringify(expected))return;
  failures++;
  const i=actual.findIndex((x,j)=>JSON.stringify(x)!==JSON.stringify(expected[j]));
  const j=i<0?actual.length:i;
  console.log('FAIL',name,'got',actual.length,'expected',expected.length,'first difference',actual[j],expected[j]);
}
const queries=[...specials,'lehi','nephi','anti','day','king','men','seventy','six',"king's",'fathers'];
const expected=q=>forms.get(norm(q))||[];
const spellings=q=>q.includes("'")?[q,q.replaceAll("'","’")]:[q];
if(mode!=='reader'){
  const E=runInNewContext(text(search,'engine.js')+'\nConcordance');
  const catalog=JSON.parse(text(search,'catalog.js').trim().slice('const catalog='.length,-1));
  const vs=catalog.files.flatMap(([book,file],i)=>{
    const src=text(search,file).trim(), prefix='SearchBook('+i+',"';
    assert(src.startsWith(prefix)&&src.endsWith('");'));
    return E.unpack(book,JSON.parse(gunzipSync(Buffer.from(src.slice(prefix.length,-3),'base64'))));
  });
  assert.equal(vs.length,index.verses.length);
  for(const q of queries) for(const spelling of spellings(q)){
    const hits=E.run(vs,spelling).hits;
    check('Analysis '+spelling,hits.map(h=>[h.v.book+' '+h.v.ref,h.display.start,h.display.end,norm(h.display.form)]),
      expected(q).map(([r,i])=>[r,i,i+q.length,q]));
  }
  for(const q of ['lehi','nephi','day']){
    check('token form '+q,E.run(vs,'form:'+q).hits.map(h=>[h.v.book,h.v.ref,h.t.start]),
      vs.flatMap(v=>v.tokens.filter(t=>norm(t.form)===q).map(t=>[v.book,v.ref,t.start])));
  }
  console.log('Analysis failures',failures);
}
if(mode!=='analysis'){
  // Use the actual page functions with storage, rendering, and the corpus filter disabled.
  const html=text(dir,'index.html');
  function part(a,b){
    const i=html.indexOf(a),j=html.indexOf(b,i+1);
    assert(i>=0&&j>i,'reader code moved: '+a);
    return html.slice(i,j);
  }
  const api=runInNewContext(part('var porterStem =','function getFilteredHits(')
    +part('function highlightText(','function escapeHtml(')
    +'\n({find(q){runSearch(q);return lastHits},mark:highlightText})',{
    searchIndex:index,stemIndex:JSON.parse(text(dir,'data/stem_index.json')),
    saveRecentSearch(){},renderAll(){},getCorpusAllowedBookIdx(){return null},
    escapeHtml:s=>s.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;')
  });
  for(const q of queries)for(const spelling of spellings(q)){
    const exact='"'+spelling+'"', hits=api.find(exact);
    check('reader '+exact,hits.map(ref),[...new Set(expected(q).map(([r])=>r))]);
    const marks=[];
    for(const v of hits){
      let offset=0;
      const marked=api.mark(v.t,exact).replaceAll('&amp;','&').replaceAll('&lt;','<').replaceAll('&gt;','>');
      const restored=marked.replace(/<span class="search-highlight">([^<]*)<\/span>/g,(all,value,at)=>{
        marks.push([ref(v),at-offset,norm(value)]);
        offset+=all.length-value.length;
        return value;
      });
      assert.equal(restored,v.t,'highlight changed verse text at '+ref(v));
    }
    check('marks '+exact,marks,expected(q).map(([r,i])=>[r,i,q]));
  }
  for(const [q,book,chapter,verse,want] of [
    ['seventy-six','Mosiah',6,4,true],['seventy','Mosiah',6,4,false],['six','Mosiah',6,4,false],
    ['"seventy six"','Mosiah',6,4,false],['"seventy and six"','Mosiah',6,4,false],
    ['Lehi','Mosiah',7,1,false],['Lehi-Nephi','Mosiah',7,1,true],
    ['Lehi AND city','Mosiah',7,1,false],['"Lehi" AND city','Mosiah',7,1,false],
    ['"land of Lehi"','Mosiah',7,1,false],['"land ? Lehi"','Mosiah',7,1,false],
    ['"land ? Lehi-Nephi"','Mosiah',7,1,true],['"land * Lehi"','Mosiah',7,1,false],
    ['Lehi-Nephi NEAR3 city','Mosiah',7,1,true],
    ["fathers' NEAR2 nativity",'Alma',21,1,true],
    // a plain word finds its other forms, a possessive among them; in quotes, only that spelling (CodBM, CodAM 2026-12-31)
    ['day','Helaman',4,7,true],['"day"','Helaman',4,7,false],['"day\'s"','Helaman',4,7,true],['"day’s"','Helaman',4,7,true],
    ['men','Ether',10,5,true],['"men"','Ether',10,5,false],['"men\'s"','Ether',10,5,true],['"men’s"','Ether',10,5,true]
  ]){
    const key=book+' '+chapter+':'+verse;
    check('reader '+q,api.find(q).filter(v=>ref(v)===key).map(ref),want?[key]:[]);
  }
}
console.log(failures?failures+' FAILED':'all passed');
if(failures)process.exitCode=1;
