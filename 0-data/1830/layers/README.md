# Line-break tables of the 1830 text

One row per word of `../text/words.tsv`; `break` 1 opens a line.

## layer-stan.tsv (de45ce6e)

Stan's own lines, divided by hand, for the chapters he has finished and frozen; exported from his page by the
wiki (atu-nlp-wiki `admin/gold-study/export_lines.py`). Only the verses of those chapters, each whole. The reader's
Lines view shows them there and Cola elsewhere (w378, w379); no Analysis view is made from it. `editions/layers.json`
pins its SHA-256, and `make_reader.py` refuses any other file.

## layer-clause_relative.tsv (7a06c9fe)

The Clauses and Tags views (w388, w389): the v2 clause lines with one rule of the colometric tradition (Marschall
2024, §6.1.2; Louw 1973, p. 105). A noun phrase and the relative clause inside it share a line, up to 30 syllables,
and a relative clause keeps its relative word (or the preposition just before it). Built by CodPipe (atu-pipeline
8af26da, settings 1.7.2) from the text 4 parse, and rebuilt exactly. Line breaks only: 37,453 lines; 535 v2 starts
removed in 474 verses, none added.

## layer-clause.tsv (v2)

The earlier Clauses lines, without that rule. No view reads it; it is kept beside the new table (w388).
`checks/private_wall.py` clears it by name.

## layer-edu_trained.tsv (38fd95bb)

EDU breaks predicted by the segmenter of IsaNLP RST Parser v3 (model gumrrg) by Elena Chistova, CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/). Applied to the amended 1830 text; breaks moved to word starts.
A joining word such as "and" that would stand alone is put at the head of the next line; that step is ours, not the parser's.

License: CC BY-NC 4.0, credit required, noncommercial use only. This also applies to the pages made from it,
`../pages/edu-trained/`. If the site ever carries ads, sales or donations, this view comes down first.
