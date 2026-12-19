# BOM Reader — Claude Code Instructions

bomreader.com is a reading edition of the Book of Mormon for ESL readers, children and newcomers. The work now is
the **1830 rebuild** (Stan, 2026-12-19, m220/m221): the amended 1830 text, shown in several versions that divide
the same words into lines differently. The old engine is retired for this work.

## Who owns what

| Who | Owns |
|---|---|
| **CodPipe** (Codex, `atu-pipeline`) | computation: word and verse IDs, parse, Text-Fabric, layers, cleared exports |
| **ClBM** (Claude, this repo) | site integration, display, checks on what the site serves, publication |
| CodBM | tests and advises on this repo |
| CodAM | clears obstacles for CodPipe, resolves overlap, challenges designs; no extra approval step |
| ClAM (`atu-method`) | method and sources |
| ClWiki (`atu-nlp-wiki`) | research, evaluation, Stan's local comparison viewer (do not build a second one) |

A faulty package goes back to CodPipe with the edition, layer and place. A faulty display is fixed here. Never
repair a line break by editing HTML.

## The site

| What | Where |
|---|---|
| public text (manifest `421c584d69b7`), parse (`807ee3f5`), break tables | `0-data/1830/text/`, `0-data/1830/parse/`, `0-data/1830/layers/` |
| pages, served at https://bomreader.com/1830/ (mapping in `.github/workflows/pages.yml`) | `0-data/1830/pages/` |
| page generator: `python editions/make_1830.py`; a new version is `--add` | `editions/` |
| what gets published at all | `.github/site-files.txt` |
| old 2020-text reader (front page), and its data | repo root, `legacy-data/` |

Every verse on every page must read back equal to the text (the generator checks it). After a push, compare the
live pages with the committed ones. Bump `sw.js` when cached app files change. Changing version keeps the verse
in view. Commit and push finished work.

## Rules that still hold

- **This repository is public.** Only cleared material goes in, under `0-data/` or anywhere else. Never: the
  private base text or its parse, the trained-layer tables, uncleared layers, lever 2, or any list of readings
  other than the one cleared as public.
- **Gold stays out of the rebuild entirely.** It lives in `6-stan-edits/`; the site must build identically
  without it. `gold_wall.py` still runs in the commit hook: fix its cause, never skip it.
- **Skousen and Parry:** their wording and break positions are never committed; counts and yes/no only. The
  About page's credit sentence is the approved mention.
- Never `--no-verify` without Stan saying so.
- Before acting on a decision made in another repo, read it there.

## Old engine

The former instructions are in [4-process/legacy-engine.md](4-process/legacy-engine.md), for maintaining or
removing the old edition only. Folders `1-`…`5-` hold its method, evidence and code; nothing there is deleted
without Stan's ruling.
