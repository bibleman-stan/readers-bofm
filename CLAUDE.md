# BOM Reader: Claude Code instructions

bomreader.com is a reading edition of the Book of Mormon for ESL readers, children and newcomers. The work is the
**1830 edition**: the amended 1830 text, shown in several versions that divide the same words into lines differently.
Stan's own line divisions, made by hand, are the reader's Lines view in the chapters Stan has finished (w378, w379).
The gold page may offer predicted breaks (w420); no program corrects or scores them.

**One plan covers all five readers** (Stan, 2026-12-19, m222): `atu-nlp-wiki/admin/rebuild-plan.md`. What still holds from
earlier rulings is in `atu-nlp-wiki/admin/rulings-in-force.md`.

## Who owns what

| Who | Owns |
|---|---|
| **CodPipe** (Codex, `atu-pipeline`) | computation: word and verse IDs, parse, Text-Fabric, layers, cleared exports |
| **ClBM** (Claude, this repo) | site integration, display, checks on what the site serves, publication |
| CodBM | tests and advises on this repo, and may write site fixes; one writer, an independent reviewer (w408) |
| CodAM | clears obstacles for CodPipe, resolves overlap, challenges designs; no extra approval step |
| ClAM (`atu-method`) | method, sources and the 1830 text itself |
| ClWiki (`atu-nlp-wiki`) | research, evaluation, Stan's local comparison viewer (do not build a second one) |

A faulty package goes back to CodPipe with the edition, layer and place; a fault in the wording goes to ClAM. A faulty
display is fixed here. Never repair a line break by editing HTML.

## The site

| What | Where |
|---|---|
| public text, parse and notes (pinned by hash), and the break tables (checked word by word against the text) | `0-data/1830/` |
| Analysis pages, served at https://bomreader.com/analysis/ (the old `/1830/` addresses forward there) | `0-data/1830/pages/`, made by `python editions/make_1830.py` |
| the front page, the 1830 reader | `0-data/1830/reader/`, made by `python editions/make_reader.py` from `editions/reader.html` and `editions/sw.js` |
| what gets published at all | `.github/site-files.txt` |

Every verse on every page must read back equal to the text, every letter and mark (the generators check it; spaces are
compared too, except on the pages that show lines). The reader and the Analysis pages look and behave alike: change
both. Before a push, read every outgoing commit, a partner's too. After it, compare the live pages with the committed
ones. Changing a view or a setting keeps the verse being read in place.
Commit finished work. Every push to main publishes. One that changes what the site serves waits until every reviewer
has said yes to the same build (w406).

## Rules

- **Everything that stays has to be justified.** A file, rule, check or hook without a reason in `README.md` goes,
  once nothing that uses it is left.
- **A change carries its documentation:** documents, checks, paths and links are updated in the same work.
- **This repository is public.** Only cleared material goes in. Never: Stan's edition before Stan releases it, the private
  base text or its parse, uncleared layers, or any list of readings other than the one cleared as public.
  `checks/private_wall.py` runs at every commit. If it refuses, fix the cause; `--no-verify` only if Stan says so.
- **Skousen and Parry:** their wording and break positions are never committed; counts and yes/no only. The
  approved mentions are the About page's credit sentence; a short note wherever Stan has ruled that the 1830
  wording is kept, giving only the few words in question; and a note giving Skousen's reading of a word or short
  phrase, credited by name (w398).
- A licensed layer shows its credit wherever it is shown.
- Before acting on a decision made in another repo, read it there.
