# F144: the editorial section titles taken off the reader

The 909 titles of `editions/section-headings.json` were behind the switch "Section headings" (off by default). Many said
what their verses do not (ClWiki, ClAM, CodBM, CodAM; atu-nlp-wiki research/audits/2026-12-28-f101/clwiki-titles.md).
CodAM decided on 2026-12-28, with five yeses, to take them off in a release of their own. The file, the lines on the
page, the switch, its function `toggleSections`, the titles' styles and the About page's "Section headings" card are
gone. One rule stays: `.pericope-header { display: none !important; }`, because a book saved under an earlier release
still holds the titles. Stan's book introductions, the 1830 chapter headings and the Isaiah help are unchanged.

| File | What it shows |
|---|---|
| `check_titles_off.py`, `check.txt` | `py -3 -X utf8 tests/evidence/F144-titles-off/check_titles_off.py 932c3a2`: every book page equals 932c3a2's with only its title lines taken out (909 in all), so the text, the 1830 headings, the Isaiah help and every layer are as they were; no title is left; the book introductions (`bookIntrosFull`, `bookIntros`) are the same, character for character; the switch, `toggleSections` and the About card are gone; one rule still hides the titles |
| `check-planted-word.txt` | the check with one word of Alma's page changed: it fails |
| `old-book-on-932c3a2.txt` | `browser/old-book.mjs` on the live page of 932c3a2, with the 15 books of 932c3a2 taken in as saved books: all 15 FAIL, because their titles show once the old switch's class is on |
| `old-book-on-f144.txt` | the same on the new page: all passed, no title shows |
