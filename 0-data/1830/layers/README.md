# Line-break tables of the 1830 text

One row per word of `../text/words.tsv`; `break` 1 opens a line.

## layer-stan.tsv (036dd807)

Stan's own lines, divided by hand, for the chapters he has finished and frozen; exported from his page by the
wiki (atu-nlp-wiki `admin/gold-study/export_lines.py`). Only the verses of those chapters, each whole. The reader's
Lines view shows them there and Cola elsewhere (w378, w379); no Analysis view is made from it. `editions/layers.json`
pins its SHA-256, and `make_reader.py` refuses any other file.

## layer-edu_trained.tsv (38fd95bb)

EDU breaks predicted by the segmenter of IsaNLP RST Parser v3 (model gumrrg) by Elena Chistova, CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/). Applied to the amended 1830 text; breaks moved to word starts.
A joining word such as "and" that would stand alone is put at the head of the next line; that step is ours, not the parser's.

License: CC BY-NC 4.0, credit required, noncommercial use only. This also applies to the pages made from it,
`../pages/edu-trained/`. If the site ever carries ads, sales or donations, this view comes down first.
