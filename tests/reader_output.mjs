// F19. Check the generated release, including both reader layouts. No browser needed.
import {readFileSync} from 'node:fs'
import {join} from 'node:path'
import assert from 'node:assert/strict'

const site=process.argv[2]
if(!site) throw Error('node tests/reader_output.mjs <assembled site>')
const read=path=>readFileSync(join(site,path),'utf8')
const plain=s=>s.replace(/<[^>]*>/g,'').replace(/\s+/g,' ').trim()
function modern(html) {
  return plain(html.replace(/<span class="punct">([^<]*)<\/span>/g,'$1')
    .replace(/<span class="swap[^"]*" data-orig="[^"]*" data-mod="([^"]*)">[^<]*<\/span>/g,'$1'))
}
for(const [book,ref,expected] of [
  ['1nephi','16:28',/ball, that they (?:did )?work/],
  ['alma','5:51',/except you repent you can/],
  ['alma','22:6',/if you will repent you shall/],
  ['helaman','9:12',/you say you have sent/]
]){
  const page=read('text/'+book+'.html')
  const verse=page.split('class="verse-num">'+ref+'</span>')[1]?.split('</div>')[0]
  assert(verse,book+' '+ref+' missing')
  const parts=verse.split(/<span class="line">/)
  assert(parts.length>1&&parts[0].includes('class="line-para"'),book+' '+ref+' missing layout')
  for(const layout of [parts[0],parts.slice(1).join(' ')]){
    assert.match(modern(layout),expected,book+' '+ref+' '+modern(layout))
    assert.doesNotMatch(layout,/data-orig="[^"]+ " data-mod="[^"]+ "/,book+' '+ref+' space inside swap')
  }
}
console.log('ok   that, pronouns and word boundaries in both layouts')

// The comma must stay after "record" even when the break falls before "that".
const layers=['clauses','cola','discourse-units','edu-trained','predicted-pauses','printers-marks','speech-units']
for(const layer of layers){
  const verse=read('analysis/'+layer+'/3-nephi.html').split('id="v11-15"')[1]?.split('</p>')[0]
  assert(verse,layer+' missing 3 Nephi 11:15')
  const lines=verse.split('<span class="l">').slice(1).map(s=>plain(
    s.replace(/<u class="sw[^"]*" data-m="([^"]*)">.*?<\/u>/gs,'$1')))
  assert(lines.some(l=>l.includes('bore record,'))&&!lines.some(l=>l.startsWith(',')),layer+' '+lines.join(' / '))
}
console.log('ok   3 Nephi 11:15 comma on the right line in seven views')

// Pin the reviewed qualifications independently of layers.json. Review intentional changes in both places.
const captions={
  clauses:'Lines at the edges of clauses. Some short clauses that describe a noun stay with it.',
  'speech-units':"Lines from William Croft's counts of where English speakers, retelling a film, broke their sentences."
}
const books='1-nephi 2-nephi jacob enos jarom omni words-of-mormon mosiah alma helaman 3-nephi 4-nephi mormon ether moroni'.split(' ')
for(const book of books){
  const compare=read('analysis/compare/'+book+'.html')
  for(const [layer,text] of Object.entries(captions)){
    const label=read('analysis/'+layer+'/'+book+'.html').match(/<div class="label">([^<]*)<\/div>/)?.[1]
    const tip=compare.match(new RegExp('<button [^>]*data-k="'+layer+'"[^>]*title="([^"]*)"'))?.[1]
    assert.equal(label?.split(' \u00b0')[0],text,book+' '+layer+' caption')
    assert.equal(tip?.replaceAll('&#x27;',"'"),text,book+' '+layer+' tooltip')
  }
}
console.log('ok   Clauses and Speech captions and Compare tooltips in all 15 books')
console.log('all passed')
