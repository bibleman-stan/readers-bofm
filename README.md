# Book of Mormon Reading Edition

> A reading edition of the Book of Mormon for ESL readers, children and newcomers.
> Live at **[bomreader.com](https://bomreader.com)**.

## Where the work is

The work is the **1830 edition**: the text of the first edition in today's chapters and verses; the wording of the
1830 printing is usually kept. The front page is the reader. The Analysis pages, at
[bomreader.com/analysis](https://bomreader.com/analysis/), show the same text by verse, by the 1830 paragraphs, or divided into
lines in several ways (clauses, discourse units, cola, the 1830 punctuation and others), with a switch for modern words.

The site serves two audiences (w384). Lay readers use the reader, made easier to read, with helps such as the Modern words and the
Isaiah notes. Scholars use the Analysis pages, the parse and the line tables, which are made by
programs anyone can run again, beside Stan's own lines, a separate edition made by hand that nothing is scored against (w391); the Text-Fabric dataset is made from the same
text in `atu-pipeline`. The reader's helps and the Modern words are never part of the parse or of Text-Fabric (Stan,
2026-12-26). The Isaiah help is on the reader only, and the Analysis pages do not show it: it is a help for lay readers that no
program can make again (w381, w436). The site makes no claim that AI did or did not do anything; each note shows its
citation under it (Stan, 2026-12-27; w439).

An earlier edition, based on the 2020 text, was the front page until this one replaced it (w376). It is in Git before
that commit, and the programs and records that made it are at the tag `before-clean-slate-2026-12-19`. Never move or delete that tag: a privacy check in `atu-method` reads from it.

## The 1830 edition

| Path | Holds |
|---|---|
| `0-data/1830/text/` | the public text, words, headings and paragraph openings, pinned by manifest |
| `0-data/1830/parse/` | the automatic grammatical parse, pinned; no hand corrections |
| `0-data/1830/layers/` | one line-break table for each view, with licence notes, and `layer-stan.tsv`: Stan's lines for the chapters he has finished, which the reader's Lines view shows there, the predicted lines (`layer-draft.tsv`, w454) in the other chapters when `editions/layers.json` names them, and `layer-clause.tsv`: the earlier Clauses lines, kept beside the current ones (w388) |
| `0-data/1830/notes/` | notes on the places that differ from the 1830 printing |
| `0-data/1830/isaiah/` | the tables of the reader's Isaiah help (w434, w436), one for each chapter that quotes Isaiah at length (2 Nephi 7, 8, 12-24 and 27, 1 Nephi 20-21, Mosiah 14, 3 Nephi 22), copied whole from the wiki; `manifest.json` names the wiki commit and each table's hash, and `make_reader.py` stops if they disagree |
| `0-data/1830/pages/` | the generated pages, served at `/analysis/` (F201, Stan 2026-12-30; at `/1830/` before). `compare/` shows several versions side by side and is where the reader's Analysis link goes. Do not edit them by hand |
| `0-data/1830/forward/` | one short page for each address the site served at `/1830/` before F201, the concordance's included, made by `make_1830.py` and served at `/1830/`: it sends the reader on to the same page under `/analysis/`, keeping everything after `?` and `#` (the verse, and on the concordance the whole search), so saved and shared links keep working. The old `clause-pieces/` addresses go straight to `clauses/`. Do not edit them by hand |
| `0-data/1830/search/` | the Analysis concordance, served at `/analysis/search/` and linked from the Analysis starting pages (F175) and from the search icon in every Analysis page's header (F200, Stan 2026-12-30): atu-method's public build (`reviews/2026-12-29-analysis-search/`, revision e87689f (rebuilt on UD77's parse; before it c470e59, rebuilt on UD76's parse, with the Names view fitted to a phone's width (F241); before it 43176f4, the Word pairs view added and the Names view repaired, rebuilt on UD75's parse; before it 345b37c, rebuilt on UD74's parse, with the Names view and F210's studies unchanged; before it 4f9af68, the Names view beside F210's studies; before it 1c26e8e, F210's studies: Repeated passages, What changed?, Repetitions, Fill the gap, On either side, Words in common, Places in the chapter and The company it keeps (graph), and Words like it; their counts (alike-data.js, blank-data.js, repeats-data.js, start-data.js) are made by the build, never by hand; before it 51d9edb, rebuilt on UD73 with a5ba3ed's page code: Home at the top left and the Query guide in a page of its own (F222, F227), on F210 round one, its comments cleared of chat quotations: printed words with their hyphens and final apostrophes, spelling suggestions and Closest verses, match colours, operator buttons and Related words, on the page code of e25b20c): combined searches, a guide of example searches and a proximity builder (F189), two groups of books compared by rate, the concordance sorted by neighbouring words, proximity across verses, matching words and word groups (F194), Back and Forward returning to the chosen view, page, controls and keyboard place, and a minimum count and a small-group warning on comparisons (F196); first 591b5bf), made by `node build.cjs <0-data/1830> <new folder>` with two arguments only, never `--advanced` or the private Text-Fabric package, and copied in whole. The names of the text and parse it shows come from that folder's `release.json`, the accepted export's manifest. Its `catalog.js` pins the text and parse manifests; `tests/search_page.py` fails when they change and the page was not built again. It is not in the reader, and the reader's offline worker (`editions/sw.js`) leaves its addresses to the browser, so its 2.4 MB of book scripts never go into a reader's offline store. Do not edit it by hand |
| `0-data/1830/reader/` | the front page, served at the root: the page, one file per book in `text/`, the search files and the offline worker. `books/` and `preview/` hold short pages at old addresses: a tab still open on the earlier edition asks for `books/`, and would otherwise mix two editions. Built by `python editions/make_reader.py`; run it again after the text, a line table, a Modern table, `editions/reader.html` or `editions/sw.js` changes. Its colors and controls are matched by the Analysis pages (the CSS in `editions/make_1830.py`): change the look in both. Do not edit it by hand |
| `editions/` | the page generators (`make_1830.py`, with `compare.py` for the Compare pages; `make_reader.py`, with the page itself, `reader.html`, and its offline worker, `sw.js`; `stan_chapters.py` brings a batch of Stan's finished chapters in with one command, the table ClWiki hands over, its pin and its list of chapters together, then runs both generators (w378, w379, F68); `reader_release.py` checks that a release agrees with itself and that its page writes out no earlier stamp (the page spells them with one letter escaped, since a published worker keeps any page holding its own stamp), run by `make_reader.py` and by the publishing workflow on the assembled site before the upload; `earlier-releases.json`, written by hand, names the releases before the current one, so the worker brings a reader's saved books over from their stores and deletes no other store (w405): before building a new release, put the stamp of the last one at the top, or the build stops; to go back to older content, build it again as a new release with the later stamp on the list, never put old files back, or readers' books saved under the later release would seem to be gone), `accepted.json`, which names only what the partners accepted for a release (the export, the outside records and ClWiki's tables, by name, commit and checksum), for `tests/accepted_content.py` in the short run (rule 2, F156), the list of view names, and the Modern words: the word lists (`modern_words.py`) and the choices read verse by verse (`modern-verses.json`, `modern-1830.tsv`, `which-who-1830.tsv`), and `isaiah.py`, which lays the Isaiah help's notes on the reader's pages and stops if a note's words are not the text's, with `isaiah_links.py`, which links each citation's commentators, verses and dictionary words (Stan, F151; ClAM's program, checked on every citation and every page it opens) and stops the build at a reference after a name it does not know (F159) |

Rebuild and check every page (Python 3, run from the repository root):

```bash
python editions/make_1830.py
```

The generator stops if a verse on any page does not read back equal to the text. It reads only `0-data/1830/` and
`editions/`. Views divided into lines hide punctuation, and the capitals that only open a sentence, unless the visitor
switches punctuation on (the gear), as the reader's Lines view does; the reader and these pages must hide the same things.

The text, the parse and the line breaks are computed in the `atu-pipeline` project; this repository displays them,
checks what the site serves and publishes it. A fault in the data is reported there, not patched in a page.

## Check fast search

Run `py -3 tests/fast_search.py` from the repository root with Python 3 and
Chrome on Windows. Pass a built reader directory to check another version.
Set `CHROME` if needed. The test warms the search index, then types before and
after the opening animation callback. Recent searches must appear for an
empty field and must never replace results already on screen. The test serves
the unmodified reader in a temporary browser profile on loopback. Exit 1 means
lost results and exit 2 means an incomplete test. The reader at `5252837`
loses the fast result.

## Publishing

A push to `main` publishes, through `.github/workflows/pages.yml`, only the paths listed in `.github/site-files.txt`.
The workflow serves `0-data/1830/reader/` at the root, `0-data/1830/pages/` at `/analysis/`, `0-data/1830/search/` at `/analysis/search/` and `0-data/1830/forward/` at `/1830/`. The generator stamps each release, so
no version is raised by hand: readers' offline copies are renewed when the stamp changes. This repository is public: only material cleared for publication belongs in it.

The short checksum that names a built site in the release messages (`bash tests/site_at.sh <commit> <folder>`), and the
one that names a search build from atu-method in a commit message, is made in that folder with
`find . -type f | LC_ALL=C sort | xargs sha256sum -b | sha256sum | cut -c1-16`. `-b` and `LC_ALL=C` make it the same on
every system: Git Bash's sha256sum writes `*` before each name by itself, and Linux's does so only with `-b`.

### First visit by bookmark

A book request can start before the browser gives the service worker control of the page.
For those requests the reader sends the verified bytes to the worker once it controls the tab.
The worker accepts only a book of its own release and checks its hash before storing it. The
reader can display the book while installation is pending. Saving requires a working service
worker and available storage. `tests/browser/first-book.mjs` checks both arrival orders.

### Taking back a release

When a published release is wrong, the earlier content goes out again as a new release. Old files are never put back
and `main` is never reset: a reader's offline worker brings saved books over only from the releases it lists, so books
saved under the wrong release would seem to be lost (w405). In Git Bash, in a clean checkout, where P is the published
commit (`origin/main`) and G is the commit whose content is wanted:

1. `git switch -c take-back origin/main`
2. `git checkout G -- 0-data editions .github/site-files.txt`, then `git checkout origin/main -- editions/earlier-releases.json`
   (that list is kept, and only grows).
   Files added since G go too: `git diff --name-only --diff-filter=A G origin/main -- 0-data editions .github/site-files.txt`
   lists them; `git rm` each. Step 2 alone leaves them, unused but in the repository (found by CodBM, 2026-12-27).
3. Put P's stamp first in `"stamps"` in `editions/earlier-releases.json`. The live page names it:
   `curl -s https://bomreader.com/ | grep -o "THIS_RELEASE = '[0-9a-f]*'"`. `make_reader.py` stops if it is missing.
4. `python editions/make_1830.py`, then `python editions/make_reader.py`. Both must report every verse read back
   equal. The reader gets a new stamp.
5. Commit, then `bash tests/run.sh HEAD origin/main <empty folder>`. The tests that guard saved books must pass:
   switch-fail, switch-fail-from-last (books saved under P survive the move), page-choice, cut-page-cut,
   cut-page-whole, release-check, and every store and offline step of switch (a release that changes no reader file
   has no update to test: `tests/same_reader.py` then skips switch-fail-from-last and cut-page-cut and says so). A test of a fix that is being taken
   back fails, as it should, because the fault comes back; `tests/README.md` names the build each test fails on.
6. The reviewers say yes to that build (w406). Push, then compare the live site with it:
   `bash tests/site_at.sh HEAD <folder>`, then `python tests/live_matches.py <folder>`.

Tried on a copy twice on 2026-12-23, from 942c8d3 and from e507f2f back to the content of 9d1ddb9 (22 and 32 minutes,
most of it the suite); saved books survived both times: see `tests/evidence/F8-take-back/`.

What the site needs from outside, and what happens without it. **GitHub Pages** hosts it; the files listed in
`.github/site-files.txt`, as `pages.yml` assembles them, run the same from any static host, and the address moves
with the domain's settings. **Google Fonts** serves Literata; without it the browser's own serif is used. **Google
Analytics** counts visits; nothing depends on it. The tests of moves and of the worker (cut-page, jump-settle, moves, switch, switch-fail, verse-address) run with every outside host blocked; the others load Literata from Google Fonts, and font-late holds it back on purpose until the page has landed (F132).

## Check chapter addresses

A reader can see the right chapter while the address names the preceding one.
Copying the link or refreshing then opens the wrong chapter. From the repository
root on Windows, run this with Python 3, Node.js and Chrome.

    py -3 tests/chapter_address.py 0-data/1830/reader

The test uses a loopback server and fresh Chrome profiles. It visits all 239
chapters at 764 and 420 pixels. At each chapter it opens the link, reloads,
follows a neighboring chapter by address, then goes Back and Forward.
The address and the book and chapter in the top bar must agree with the chapter
four pixels below the bar. Expect zero wrong out of 1,195 states at each width.
A separate 600-pixel-high window also checks a refresh query and a verse link.

For a single width append `764` or `420`. Use `--jobs 2` to reduce the default
eight browsers on a busy computer. Set `CHROME` to the executable if needed.
Exit 1 means a mismatch and exit 2 means an incomplete check. The earlier
reader at `f70085e` must fail. Extract historical readers with
`git -c core.autocrlf=false archive` to preserve the bytes the worker checks.

## What else is here, and why

Everything that stays has a reason; a file without one goes.

| Path | What goes wrong without it |
|---|---|
| `manifest.json`, `icon-*.png` | let a phone keep the reader on its home screen |
| `.github/` | publishes the site, and only the listed paths |
| `CNAME` | keeps the address if publishing is ever switched back to the branch |
| `tests/` | the site's tests, run on every build before it goes to the reviewers (`bash tests/run.sh <new> <old>`), and the records the shared register cites; each test's reason and the earlier build it fails on are in [tests/README.md](tests/README.md) |
| `checks/` | the one commit check: without it a private, licensed or secret file could be published, and deleting it later would not take it back. It also refuses a quoted reading of Royal Skousen's outside the notes that say the 1830 wording is kept and the notes that give his reading of a word or short phrase, credited with his book and page (w398), and a table of Stan's lines, known by what it holds, anywhere but `0-data/1830/layers/layer-stan.tsv`, or that table holding a chapter that is not on the list of the chapters he has finished, lacking one that is, or missing part of one (F68): the pin says which file the table is, not what is in it. That list stands beside the pin in `editions/layers.json`; `editions/finished_chapters.py` compares the two, for this check and for `make_reader.py`, and says how the list grows |
| `audio/`, `narration.js` | Stan's ruling (a28, a50): the recordings are off the site and stay here until Stan decides; see [audio/README.md](audio/README.md) |
| `private/README.md`, `research/README.md` | say what those local folders hold and that their contents may never be committed |
| `.claude/skills/jsonl/` | reading a session's own record back after a break |
| `.obsidian/`, `.vscode/` | Stan's editor settings |

Turn the commit check on once in each clone with `git config core.hooksPath checks`. To check every tracked file:
`py -3 -I -X utf8 checks/private_wall.py --all`.

## Related repositories

| Repo | Purpose |
|------|---------|
| `atu-method` (private) | method and sources shared across the reader editions |
| [`readers-gnt`](https://github.com/bibleman-stan/readers-gnt) | Greek New Testament reader |
| [`readers-tanakh`](https://github.com/bibleman-stan/readers-tanakh) | Hebrew Bible reader |

## Licences and credits

- **Code** (`*.py`, `*.js`, `*.html`, `*.css`): [MIT](https://opensource.org/license/mit).
- **Documents**: CC BY 4.0.
- **1830 text**: the wording of the 1830 edition is in the public domain. Where this text differs from the 1830
  printing, a note says so; Royal Skousen's work pointed to many of the places we checked.
- **The "EDU trained" view**: EDU breaks predicted by the segmenter of IsaNLP RST Parser v3 (model gumrrg) by Elena
  Chistova, [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). Noncommercial use only.

To cite this edition, use [CITATION.cff](CITATION.cff).

## Contact

https://github.com/bibleman-stan
