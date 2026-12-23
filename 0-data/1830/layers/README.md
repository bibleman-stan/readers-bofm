# Line-break tables of the 1830 text

One row per word of `../text/words.tsv`; `break` 1 opens a line.

## layer-stan.tsv (d5dd3146)

Stan's own lines, divided by hand, for the chapters he has finished and frozen; exported from his page by the
wiki (atu-nlp-wiki `admin/gold-study/export_lines.py`). Only the verses of those chapters, each whole. For text 6
the rows carry text 6's word numbers; the words of its 127 verses are unchanged, and the file is the wiki's
text 6 export byte for byte. The reader's
Lines view shows them there and Cola elsewhere (w378, w379); no Analysis view is made from it. `editions/layers.json`
pins its SHA-256, and `make_reader.py` refuses any other file. Beside the pin stands the list of the chapters Stan has
finished; the commit check and `make_reader.py` refuse the table if it holds a chapter not on the list or lacks one
that is (F68). The list grows only from a table ClWiki hands over with the chapter names and SHA-256 of its export's
`summary.json`; list, table and pin change in one commit that names ClWiki's message.

## layer-clause_relative.tsv (4924f4db)

The Clauses and Tags views (w388, w389): the v2 clause lines with one rule of the colometric tradition (Marschall
2024, §6.1.2; Louw 1973, p. 105). A noun phrase and the relative clause inside it share a line, up to 30 syllables,
and a relative clause keeps its relative word (or the preposition just before it). Built by CodPipe (settings
1.7.2-r2) from the text 6 parse as corrected under the written UD rules (UD42; parse manifest 587f1a4d). Line
breaks only: 37,343 lines.

## layer-iu.tsv (8e1fb6f7): Speech, version 6

The Speech view: breaks where speech would pause, under the written rules (atu-nlp-wiki
`admin/layer-rules/speech.md`), built by CodPipe from the same corrected parse. 32,259 lines. Version 6 makes four
changes to version 5, found by ClAM, who read every Speech break that moves between the raw parse and UD42:

1. *whence* and *what* count as relative words, like *which* and *whom* (*from whence we came*, 2 Nephi 9:5).
2. A clause that hangs on a relative word is not split from it (*whithersoever they were led*, Alma 21:16).
3. A cleft is not split (*it is God that hath shewn unto you*, Helaman 5:26). Croft's nearest figure, 29% (8 of
   28, Table 2, p. 849), is for a mixed group of "other complex constructions" (clefts, conditionals and others),
   not for clefts alone.
4. A comparison with *as* answering an earlier *as* or *so* is joined, as *than* already was (Quirk and others
   1985, §7.86).

Known to read worse than in version 5, 14 places (ClAM read all 262 joined lines; no tree is wrong): a cleft
whose focus is a pair of nouns breaks before the last noun (*it was the faith of Alma / and Amulek that caused the
prison to tumble*, Ether 12:13; 12 places); *as plain / that ye may know … as the daylight is* (Moroni 7:15); one
line of 44 words (Mosiah 25:2). A rule that closes such a pair is left for the next release.

## layer-clause.tsv (v2)

The earlier Clauses lines, without that rule. No view reads it; it is kept beside the new table (w388).
`checks/private_wall.py` clears it by name.

## layer-edu_trained.tsv (38fd95bb)

EDU breaks predicted by the segmenter of IsaNLP RST Parser v3 (model gumrrg) by Elena Chistova, CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/). Applied to the amended 1830 text; breaks moved to word starts.
A joining word such as "and" that would stand alone is put at the head of the next line; that step is ours, not the parser's.

License: CC BY-NC 4.0, credit required, noncommercial use only. This also applies to the pages made from it,
`../pages/edu-trained/`. If the site ever carries ads, sales or donations, this view comes down first.
