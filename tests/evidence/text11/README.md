# Text 11: "I remembered" at Enos 1:3, with the parse corrected under UD59

Text 11 (64eb0843) is text 10 with the words "I remembered" at Enos 1:3 (w448). Every word number from 64032 on goes up
by two. ClPipe's export text11-ud59-export carries the text, the UD59 parse (4c469973), the notes (f0a36d3c) and the
layers; CodPipe accepted it (atu-pipeline 2d71f6c). ClWiki moved its own tables to text 11 at atu-nlp-wiki e708205f
(modern-1830 05953eb6, which-who a28df413, the notes of 3 Nephi 22 163e108d and Mosiah 14 c1d552a8).

| File | What it shows |
|---|---|
| `check_text11.py` | Text 11's own check (ClAM's rule 2, atu-method reviews/2026-12-28-release-pace/README.md); its docstring lists checks 0 to 4 |
| `check_text11.txt` | run on the tables taken, against the freeze branch before them. No boundaries.tsv anywhere; the 19 cleared files; every verse but Enos 1:3 the same in both texts and the built books; Enos 1:3 has "I remembered" at 64032-64033; every table stands on its own word in text 11. The `FAIL` lines (7 layers, 201 rows) say only that these layers differ from the text 10 layers moved by two: UD59 moved their breaks, as ClPipe's list of moves says (next row) |
| `moves.txt` | the verses each view's page changes in, against ClPipe's list of moves from F148: none missing in any view. The 15 extra in each (16 for paragraphs) are the verses whose notes changed with the export, Enos 1:3 among them |

CodAM's Enos check on the same build: "PASS Enos tree, 2434 table rows, 268379 words in 8 layers".
