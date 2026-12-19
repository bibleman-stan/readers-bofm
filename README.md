# Book of Mormon Reading Edition

> A reading edition of the Book of Mormon for ESL readers, children and newcomers.
> Live at **[bomreader.com](https://bomreader.com)**.

## Where the work is

The current work is the **1830 edition**, at [bomreader.com/1830](https://bomreader.com/1830/): the text of the first
edition with printing errors corrected, in today's chapters and verses. It can be read by verse, by the 1830
paragraphs, or divided into lines in several ways (clauses, discourse units, cola, the 1830 punctuation and others),
with a switch for modern words.

The front page at bomreader.com is the **earlier edition**, based on the 2020 text. The 1830 edition is planned to
replace it. Its pipeline is retired except for the parts listed below that the 1830 pages still use.

## The 1830 edition

| Path | Holds |
|---|---|
| `0-data/1830/text/` | the public text, words, headings and paragraph openings, pinned by manifest |
| `0-data/1830/parse/` | the automatic grammatical parse, pinned; no hand corrections |
| `0-data/1830/layers/` | one line-break table for each view, with licence notes |
| `0-data/1830/notes/` | notes on the places that differ from the 1830 printing |
| `0-data/1830/pages/` | the generated pages, served at `/1830/`. `compare/` shows several versions side by side and is where the reader's Analysis link goes. Do not edit them by hand |
| `0-data/1830/reader/` | the 1830 text in the front page's own interface, a preview at [bomreader.com/preview/1830](https://bomreader.com/preview/1830/). Built by `python editions/make_reader.py`; run it again after the text, a line table, a Modern table or `index.html` changes. Its colors and controls are matched by the `/1830/` pages (the CSS in `editions/make_1830.py`): change the look in both. Do not edit it by hand |
| `editions/` | the page generators (`make_1830.py`, with `compare.py` for the Compare pages; `make_reader.py`), the list of view names, and the Modern words: the word lists (`modern_words.py`) and the choices read verse by verse (`modern-verses.json`, `modern-1830.tsv`, `which-who-1830.tsv`) |

Rebuild and check every page (Python 3, run from the repository root):

```bash
python editions/make_1830.py
```

The generator stops if a verse on any page does not read back equal to the text. It reads only `0-data/1830/` and
`editions/`. Views divided into lines hide punctuation, and the capitals that only open a sentence, unless the visitor
switches punctuation on (the gear), as the reader's Lines view does; the reader and these pages must hide the same things.

The text, the parse and the line breaks are computed in the `atu-pipeline` project; this repository displays them,
checks what the site serves and publishes it. A fault in the data is reported there, not patched in a page.

## Publishing

A push to `main` publishes, through `.github/workflows/pages.yml`, only the paths listed in `.github/site-files.txt`.
The workflow serves `0-data/1830/pages/` at `/1830/`. Bump the cache version in `sw.js` when a cached file of the front
page changes. This repository is public: only material cleared for publication belongs in it.

## Commit checks

Install the hooks once with `bash 5-machinery/validators/hooks/install.sh`. They check privacy and commit scope, and
run the earlier edition's validators when its files change.

## The earlier edition

`index.html`, `books/`, `build_book.py`, `narration.js`, `sw.js` and `legacy-data/` make up the front page. The method
and records behind it are in folders `1-method/` to `5-machinery/`; see
[4-process/legacy-engine.md](4-process/legacy-engine.md). They are kept as history and are not the guide for new work.

## Related repositories

| Repo | Purpose |
|------|---------|
| [`atu-method`](https://github.com/bibleman-stan/atu-method) | method and sources shared across the reader editions |
| [`readers-gnt`](https://github.com/bibleman-stan/readers-gnt) | Greek New Testament reader |
| [`readers-tanakh`](https://github.com/bibleman-stan/readers-tanakh) | Hebrew Bible reader |

## Licences and credits

- **Code** (`*.py`, `*.js`, `*.html`, `*.css`): MIT, see [LICENSE](LICENSE).
- **Method and prose documents**: CC BY 4.0, see
  [`atu-method/LICENSE-DOCS`](https://github.com/bibleman-stan/atu-method/blob/main/LICENSE-DOCS).
- **1830 text**: the wording of the 1830 edition is in the public domain. Corrections to the 1830 printing follow the
  text-critical work of Royal Skousen where they can also be read in other public sources.
- **The "EDU trained" view**: EDU breaks predicted by the segmenter of IsaNLP RST Parser v3 (model gumrrg) by Elena
  Chistova, [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). Noncommercial use only.
- **Front page text**: follows the 2020 edition of The Church of Jesus Christ of Latter-day Saints, whose copyright
  status for this use is not established.

If you use the methodology or editorial approach, please cite it using
[`atu-method`'s CITATION.cff](https://github.com/bibleman-stan/atu-method/blob/main/CITATION.cff).

## Contact

https://github.com/bibleman-stan
