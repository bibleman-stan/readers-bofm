'use strict';
// The start page: kinds of question, each with searches to run.
// [the question, when to ask it, what to keep in mind, [[query, view to open], ...]]. Questions 17 to 28 of the search design are ClWiki's.
const guide=[
['Words and phrases',[
  ['One word','To see every place it is printed.','',[['smite'],['charity']]],
  ['Which books use these words more often?','Compare war and peace across two groups. Assign books to A or B, or omit them, then select Compare.','The score depends on the books you choose. Select a hit count to read the passages.',[['war|peace','Compare books']]],
  ['A word near an adjective','Find commanded within five printed words of any adjective. Change the distance or try the verb in all its forms.','Each target counts once per position. The window stops at the verse boundary by default.',[['commanded near5(pos:ADJ)'],['lemma:command near5(pos:ADJ)']]],
  ['A word in all its forms','When tense or number should not matter: smite, smote, smitten.','',[['lemma:smite']]],
  ['A phrase','When the words must stand next to each other, in this order.','',[['it came to pass that'],['plain and precious']]],
  ['Part of a word','For spellings and endings. * stands for any letters, ? for one letter.','*eth also finds words that are not verbs.',[['smit*|smot*'],['*eth']]],
  ['Any of several words','When a few words count as one. Put | between them.','',[['heart|hearts'],['flocks|herds']]]
]],
['Two things in one verse',[
  ['Which verses have both?','To see whether two ideas are treated together.','They need not belong to one thought, and the idea may stand elsewhere in other words.',[['faith AND works'],['faith AND hope AND charity']]],
  ['Which have one without the other?','To separate a common pair from the word alone.','The next verse may bring the missing word.',[['repent NOT baptized'],['heart|hearts NOT hard*']]],
  ['Which comes first?','To follow a promise and its condition in both orders.','Order is not dependence. BEFORE and AFTER mean anywhere in the verse, even in another sentence.',[['inasmuch BEFORE prosper'],['inasmuch AFTER prosper']]],
  ['Which stand close together?','For pairs and echoes. NEAR means within five words on either side; WITHIN sets your own distance.','Two words can stand close and still belong to different comparisons. In a long verse they can stand far apart: BEFORE sets no distance.',[['as WITHIN 20 WORDS even so'],['as BEFORE even so'],['heart|hearts NEAR hard*']]],
  ['Is a pair ever turned round?','To test whether a wording is fixed.','A turned order is not always the same pair. Read the verse: “flocks of herds, and flocks” is found too. The last search also finds “flocks and our herds”.',[['signs and wonders OR wonders and signs','Forms'],['flocks and herds OR herds and flocks','Forms'],['flocks WITHIN 3 WORDS herds']]],
  ['Several conditions at once','Parentheses show what belongs together.','',[['(faith OR hope) AND charity'],['faith AND (hope BEFORE charity)']]]
]],
['A word and its company',[
  ['What kinds of heart are there?','To learn about a thing from the words that describe it.','The first search finds only adjectives that stand under “heart” in the tree. It misses “broken heart”, “pure in heart” and “hardened their hearts”.',[['pos:ADJ rel:amod head(lemma:heart)','Lemmas'],['broken NEAR heart|hearts'],['pure in heart']]],
  ['What gets hardened, and what softened?','To compare two opposite verbs by their objects.','This does not show who does it.',[['rel:obj|nsubj:pass head(lemma:harden)','Lemmas'],['rel:obj|nsubj:pass head(lemma:soften)','Lemmas']]],
  ['Which words stand around it?','To find a word’s usual neighbors. Grammar plays no part here.','It does not show why they stand together.',[['lemma:covenant','Neighbors'],['wisdom','Neighbors']]],
  ['What depends on a verb?','Profile groups its subjects, objects and phrases.','',[['lemma:give pos:VERB','Profile']]],
  ['Wherefore or therefore, by book?','To see how a habit of wording is spread. Compare hits for every 10,000 tokens, not bare counts.','Counts don’t show the cause: author, translator, scribe or subject.',[['wherefore','Books'],['therefore','Books']]]
]],
['Subjects, objects and passives',[
  ['One word as subject and as object','To compare the two uses of a word.','Subject and object are grammar here, not who acts in the story.',[['form:ye rel:nsubj|nsubj:pass'],['form:ye rel:obj|iobj']]],
  ['Which verbs have this subject?','To gather what a name is said to do or be.','Places with “he” or “I” are not found, nor a second verb that shares the subject, as in “he arose and went”.',[['pos:VERB child(rel:nsubj form:Nephi)','Lemmas'],['pos:VERB child(rel:nsubj form:God)','Lemmas']]],
  ['Passives that name a doer','For “taught by” and “led of”.','A phrase with by or of can be read wrongly by the parser.',[['child(rel:aux:pass) child(rel:obl:agent child(rel:case form:by))'],['child(rel:aux:pass) child(rel:obl:agent child(rel:case form:of))']]]
]],
['Grammar of the 1830 text',[
  ['Denials with and without do','To place the language in the history of English: knew not, did not know.','Both ways stand side by side, so this does not date the text.',[['pos:VERB !lemma:be childAfter(lemma:not) !child(rel:aux)','Books'],['pos:VERB child(lemma:not) child(rel:aux lemma:do)','Books']]],
  ['Did where no question or denial needs it','For “they did go”.','The search can’t show whether “did” adds weight.',[['form:did rel:aux head(pos:VERB !child(lemma:not))']]],
  ['-eth with they, we or ye','For “they hath” and the like.','Other plural subjects are not found, because the public trees do not mark number.',[['pos:VERB|AUX form:*eth child(rel:nsubj|nsubj:pass form:they|we|ye)']]],
  ['Exceeding or exceedingly?','To study words that strengthen others. These list the word that follows.','',[['left1(printed:exceeding)','Forms'],['left1(printed:exceedingly)','Forms']]],
  ['Older turns of phrase','To find wordings a modern reader stumbles over.','This does not show whether a turn was already old in 1830. “For to” also stands in “for to morrow”.',[['the which'],['for to'],['save it were']]],
  ['Object before its verb','To study word order.','The search can’t show whether the order adds weight or follows a biblical model.',[['pos:NOUN|PROPN rel:obj headAfter(pos:VERB)']]],
  ['Describing word first','For “great was the joy”.','The search can’t show whether the order adds weight or follows a biblical model.',[['pos:ADJ rel:root childAfter(rel:cop) childAfter(rel:nsubj)']]]
]],
['How clauses are joined',[
  ['If first, main clause after','To study conditions.','',[['rel:advcl headAfter(form:*) child(rel:mark form:if)']]],
  ['Lest','To find what is feared or to be avoided.','The public trees do not mark commands, so “beware lest” is not kept apart.',[['child(rel:mark form:lest)'],['child(rel:mark form:lest) AND God']]],
  ['After that, or after alone','To compare two ways of opening a time clause.','',[['child(rel:mark form:after) child(rel:mark form:that)','Books'],['child(rel:mark form:after) !child(rel:mark form:that)','Books']]],
  ['Several actions under one subject','To see how a story moves: he arose and went and told.','Actions that go on into the next verse are not counted.',[['pos:VERB child(rel:nsubj|nsubj:pass) child2(rel:conj pos:VERB !child(rel:nsubj|nsubj:pass))']]]
]]
];
if(catalog.tf)guide.push(['Number, person and tense (private edition)',[
  ['-eth with a plural subject','Number comes from the Text-Fabric package.','Words without a mark for number are not found.',[['pos:VERB form:*eth child(rel:nsubj|nsubj:pass number:Plur)']]],
  ['Past tense in the passive','The helping verb carries the tense.','',[['tense:Past rel:aux:pass']]]
]]);
