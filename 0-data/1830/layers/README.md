# Line-break tables of the 1830 text

One row per word of `../text/words.tsv`; `break` 1 opens a line.

## layer-draft.tsv (655ee4d5)

Predicted lines for the 173 chapters Stan had not finished when it was made (4,914 verses, 15,345 breaks inside them;
since then he has finished eleven of them, Mosiah 1 to 11, so the reader uses it in 162 chapters, 4,652 verses and
14,341 breaks; ClWiki's export
text12-5, its word numbers moved to text 13 by the wiki, 51fd39de), learned by the wiki from his published chapters only: `by` is
verse at a verse's first word, predicted at a break, none elsewhere. Only the reader's Lines view uses it, in those
chapters (Stan, 2026-12-29: no label on the page); a chapter he finishes takes his own lines without this table being
remade. It has its own pin and list of chapters in `editions/layers.json` (`"reader": "lines-predicted"`), so it makes no
Analysis view, and it is never mixed with his: `editions/finished_chapters.py` refuses a predicted row in his table and
a row of his in this one. Why it stays: Stan reads his remaining chapters in these lines while he works through them
(w454). Without its entry, Lines would show Cola outside his chapters.

## layer-stan.tsv (5efea61f)

Stan's own lines, divided by hand, for the chapters he has finished and frozen; exported from his page by the
wiki (atu-nlp-wiki `admin/gold-study/export_lines.py`). Only the verses of those chapters, each whole. The rows
carry text 13's word numbers, and the file is the wiki's export byte for byte. Since w437 (Stan, 2026-12-26) the
partners may repair a clear miss in a finished chapter as an updated version: ClWiki's table then carries the repair, and
its list of changes says which; the first moves the line opening at 2 Nephi 18:21 from *bestead* to *hardly*. By w438 (the partners' majority under CodAM, 2026-12-27; a choice between
two defensible readings, not a repair) two more follow the 1830 punctuation: 2 Nephi 20:32 opens its line at *he*, and 21:14 at *they*. The reader's Lines view shows them there, the predicted lines of `layer-draft.tsv` in the other chapters while
`editions/layers.json` names it (w454), and Cola where neither is (w378, w379); no Analysis view is made from it. `editions/layers.json`
pins its SHA-256, and `make_reader.py` refuses any other file. Beside the pin stands the list of the chapters Stan has
finished; the commit check and `make_reader.py` refuse the table if it holds a chapter not on the list or lacks one
that is (F68). The list grows only from a table ClWiki hands over with the chapter names and its SHA-256; list, table and
pin change in one commit that names ClWiki's message, made by `python editions/stan_chapters.py <table> <sha256>`.

## layer-clause_relative.tsv (cc61aa3d)

The Clauses and Tags views (w388, w389): the clause lines (version 7 of the rules, atu-nlp-wiki
`admin/layer-rules/clauses.md`) with one rule of the colometric tradition (Marschall 2024, §6.1.2; Louw 1973, p. 105). A noun phrase and the relative clause inside it share a line, up to 30 syllables,
and a relative clause keeps its relative word (or the preposition just before it). Built by CodPipe (settings
1.9.0) from the text 13 parse as corrected under the written UD rules (UD74; parse manifest 3449bccb). Line
breaks only: 37,047 lines. Version 7 (F219, with UD72) adds rule 15: a verb form joined to a preposition heads no clause (*which was
prepared with and according to a preparatory redemption*, Alma 13:3, not *with / and according to / a preparatory
redemption*; one place). Version 6 (F198, F202) adds two rules: one adjective directly after its verb
heads no clause (*and carried helpless / even until*, Mosiah 27:19; one place), and a clause whose verb is left out
(relation *orphan*) still heads a clause when a mark or a subject hangs on it (*and your minds / that the mysteries of
God may be unfolded*; five verses). Version 5 (F149) adds rule 12: a joined participle used as a noun heads no clause
(*relief to the sick and the afflicted*, Jacob 2:19, not *the sick / and the afflicted*; nine places). Version 4 (F148) adds rule 11: a joined participle in front of
its noun heads no clause (*there is a true and a living God*, Alma 11:27, not *a true / and a living / God*; 26 places).
Settings 1.9.0 (F141): a noun phrase and its relative clause are joined
before the joining words go back on a line, so *that* or *and* moved onto their line no longer keeps them apart
(Alma 46:11). Settings 1.8.0 (F122): *as* that the parse tags as a relative pronoun joins the words
before it, as a relative word does, and *such* counts as their head only right before it (*such as*; two joins,
3 Nephi 7:25 and Helaman 14:5). Version 3 (F70) adds two rules on a *wh-* word that opens the clause after it: the line no
longer ends on it (*that they might witness / what the Lord had done for his son*, Mosiah 27:21), and a word that
belongs to a deeper clause is not cut from its own (*which the Father hath commanded me / that I should give unto
you*, 3 Nephi 18:14).

## layer-iu.tsv (ab5e4d08): Speech, version 17

The Speech view: breaks where speech would pause, under the written rules (atu-nlp-wiki
`admin/layer-rules/speech.md`), built by CodPipe from the same corrected parse. 32,443 lines. That page gives each
version's changes, their sources, what each costs and what would reopen it; versions 8 to 17 are its sections
11 to 20 (F78, F117, F119, F121, F148, F149, F157, F168, F197, F203, F195, F219). Version 8:

1. A long phrase in front that a later word takes up again is broken from its clause (*whosoever will not come / the
   same is not compelled to come*, Alma 42:27), from a list read at every place.
2. A quotation after its verb of saying goes on in the same line, whatever label the parse gives it.
3. and 4. No break after the word that takes the phrase up (*to him is given*, Alma 12:10), nor after *to* or *unto*
   with a bare pronoun or *such* before its verb (*yea unto such it shall be given*, Alma 26:22).
5. No break inside an adverb phrase such as *all the day long*.

Version 9:

1. A single word said twice stays on one line (*O remember remember, my son*, Alma 37:13; *Lord, Lord*).
2. *As many … as* makes a phrase long (*and as many as did believe / were baptized*, Alma 19:35).

Version 10, on an inserted report such as *saith the Lord*:

1. After it the speech opens a new line (*There is no peace / saith the Lord / unto the wicked*, 1 Nephi 20:22).
2. A quotation opens a line after a long address with a relative clause in it (*to servant of rulers / Kings shall
   see*, 1 Nephi 21:7).
3. A report that cuts a clause in two gets a line of its own (*For if I will / saith the Lord of Hosts / raise up seed
   unto me*, Jacob 2:30).

Version 11: a joined participle in front of its noun opens no line (*a true and a living God*, Alma 11:27; 26 places).

Version 12: a joined participle used as a noun opens no line either (*the sick and the afflicted*, Jacob 2:19; nine places).

Version 13: a phrase that only links what is said to what went before (*in fine*; *in other words* right after *or*,
Alma 32:16) is not counted toward a long clause; three breaks go (Alma 31:11, 40:19, Helaman 12:2).

Version 14 (F168, with UD68): a long apposition is closed, so the next word opens a line (*Jacob / the brother of
Nephi / which he spake*); short ones stay open, so a name is not left alone on a line.

Version 15 (F197, F203, with UD69):

1. The exception that keeps joined nouns together in a subject stops at a clause without a verb and at an apposition
   (*that I should be their ruler / and their teacher*, 2 Nephi 5:19; *with their swords / and their slings*, Alma 49:20).
2. An adverbial clause set in front of a complement is closed before it (*Now it came to pass / after Abinadi had
   spoken these words / that the people of king Noah*, Mosiah 13:5).

Version 16 (F195, with UD70):

1. A long phrase set off in front is broken from its clause also when no later word takes it up, and so is a clause
   set off in front (*you that belong to this Church / have you sufficiently retained in remembrance*, Alma 5:6;
   *and whither I go / it mattereth not*, Mormon 8:4).
2. A phrase inside the predicate, after a helping verb, is not cut from its verb (*hath not as yet swept them off*,
   Jarom 1:3).
3. A *while* clause that hangs on a noun is broken like an adverbial clause (*in the days of temptation / while the
   children of Israel were in the wilderness*, Jacob 1:7).

Version 17 (F219, with UD72), on an address, the words said to the one spoken to:

1. A line ends after an address that opens its clause (*And now my beloved brethren / I desire that ye should
   remember*, Alma 34:37).
2. A line ends after an address that closes its clause when another clause follows, unless that clause opens with
   *that* (*And now I ask of you my brethren / how will any of you*, Alma 5:22).

Neither breaks where the next words go on with the address, or where a line would then open after one or two words;
both only add breaks.

The longest line has 54 words (Helaman 14:28); the method has no length limit.

## layer-clause.tsv (370e1d49)

The Clauses lines without that rule, under version 7 like the table above: 37,659 lines. No view reads it; it is kept
beside the new table (w388). `checks/private_wall.py` clears it by name.

## layer-cola_nasselqvist.tsv (ba1d348a)

The Cola view: lines by Dan Nässelqvist's method for Greek prose (`editions/layers.json`), built by CodPipe from the
same parse and the same clause pieces as Clauses, so the Clauses rules reach it too: 26,709 lines.
Version 4 (F195, with UD70; atu-nlp-wiki `admin/layer-rules/cola.md`, section 6): a relative or question word goes
on the line of its own clause (*I found the man / which the angel said unto me*, Alma 10:8), and a short piece made
only of such words joins the piece after it (*the time is now at hand / that except ye do bestir yourselves*,
Alma 60:29).
Version 5 (F219, with UD72; the same page, section 3): what completes *become* or *wax* counts as a predicate
(*Many had become hardened / because of the exceeding great length of the war*, Alma 62:41); a name directly after
its noun is not cut from it (*on the east of the river Sidon*, Alma 43:53); a possessive is no place for a cut (*and
because of their many flocks*, Alma 4:6, not *because of / their many flocks*); and an adjective used as a noun, with
its own article or possessive, is a place for one (*did go forth / with their sick and their afflicted*, 3 Nephi
17:9).

## layer-pause_lrb.tsv (48e55b97)

The Predicted pauses view: lines where a formula predicts a break in speech (`editions/layers.json` gives what the
view says of it), built by CodPipe from the same parse: 42,355 lines.

## layer-edu_trained.tsv (c4459927)

EDU breaks predicted by the segmenter of IsaNLP RST Parser v3 (model gumrrg) by Elena Chistova, CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/). Applied to the amended 1830 text; breaks moved to word starts.
A joining word such as "and" that would stand alone is put at the head of the next line; that step is ours, not the parser's.

License: CC BY-NC 4.0, credit required, noncommercial use only. This also applies to the pages made from it,
`../pages/edu-trained/`. If the site ever carries ads, sales or donations, this view comes down first.
