# Line-break tables of the 1830 text

One row per word of `../text/words.tsv`; `break` 1 opens a line.

## layer-stan.tsv (dfad3b4b)

Stan's own lines, divided by hand, for the chapters he has finished and frozen; exported from his page by the
wiki (atu-nlp-wiki `admin/gold-study/export_lines.py`). Only the verses of those chapters, each whole. The rows
carry text 9's word numbers, and the file is the wiki's export byte for byte. Since w437 (Stan, 2026-12-26) the
partners may repair a clear miss in a finished chapter as an updated version: ClWiki's table then carries the repair, and
its list of changes says which; the first moves the line opening at 2 Nephi 18:21 from *bestead* to *hardly*. By w438 (the partners' majority under CodAM, 2026-12-27; a choice between
two defensible readings, not a repair) two more follow the 1830 punctuation: 2 Nephi 20:32 opens its line at *he*, and 21:14 at *they*. The reader's Lines view shows them there and Cola elsewhere (w378, w379); no Analysis view is made from it. `editions/layers.json`
pins its SHA-256, and `make_reader.py` refuses any other file. Beside the pin stands the list of the chapters Stan has
finished; the commit check and `make_reader.py` refuse the table if it holds a chapter not on the list or lacks one
that is (F68). The list grows only from a table ClWiki hands over with the chapter names and its SHA-256; list, table and
pin change in one commit that names ClWiki's message, made by `python editions/stan_chapters.py <table> <sha256>`.

## layer-clause_relative.tsv (6678e932)

The Clauses and Tags views (w388, w389): the v2 clause lines with one rule of the colometric tradition (Marschall
2024, §6.1.2; Louw 1973, p. 105). A noun phrase and the relative clause inside it share a line, up to 30 syllables,
and a relative clause keeps its relative word (or the preposition just before it). Built by CodPipe (settings
1.7.2-r2) from the text 9 parse as corrected under the written UD rules (UD47; parse manifest 13463d83). Line
breaks only: 37,334 lines.

## layer-iu.tsv (5fb0da52): Speech, version 7

The Speech view: breaks where speech would pause, under the written rules (atu-nlp-wiki
`admin/layer-rules/speech.md`), built by CodPipe from the same corrected parse. 31,956 lines. Version 7 makes five
changes to version 6 (that page, section 10; F32), each read by ClAM:

1. A pair inside the focus of a cleft is not parted (*it was the faith of Alma and Amulek that caused the prison to
   tumble*, Ether 12:13).
2. A complex subject is not split from its verb inside an embedded relative clause (*the words which king Benjamin
   spake unto his people*, Helaman 5:9), unless another rule already breaks inside the subject (*Isaiah / the son of
   Amoz / did see*, 2 Nephi 23:1).
3. A close name does not make a subject complex (*my father Lehi took the records*, 1 Nephi 5:10).
4. A noun joined to the subject makes it complex only with a preposition, or a phrase or clause of its own (*king
   Lamoni caused*, Alma 18:1; *ye sons of Jacob / are not consumed*, 3 Nephi 24:6).
5. Only the part of a subject before its verb is weighed (*The word of the Lord / was verified which he spake*,
   Jarom 1:9).

Known to read worse: nine places where the subject has a relative clause of its own (*he that is filthy shall be
filthy still*); 2 Nephi 17:8; Ether 3:1 and 6:30; 1 Nephi 3:11 and 19:13; Alma 5:9; the rows of relatives at
2 Nephi 7:10 and 15:20, Mosiah 12:21, 15:14 and 15:26, and 3 Nephi 20:40. The longest line has 53 words (1 Nephi
13:32); the method has no length limit.

## layer-clause.tsv (v2)

The earlier Clauses lines, without that rule. No view reads it; it is kept beside the new table (w388).
`checks/private_wall.py` clears it by name.

## layer-edu_trained.tsv (a99d5ae4)

EDU breaks predicted by the segmenter of IsaNLP RST Parser v3 (model gumrrg) by Elena Chistova, CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/). Applied to the amended 1830 text; breaks moved to word starts.
A joining word such as "and" that would stand alone is put at the head of the next line; that step is ours, not the parser's.

License: CC BY-NC 4.0, credit required, noncommercial use only. This also applies to the pages made from it,
`../pages/edu-trained/`. If the site ever carries ads, sales or donations, this view comes down first.
