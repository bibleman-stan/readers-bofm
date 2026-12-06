# The private Earliest Text parse: design, audit amendments, and the build (2026-12-06)

**Status.** atu-method's §7.3 audit of the first draft PASSED with amendments A1–A4 and answers to Q1–Q7. They are
folded in below, each marked where it lands. The build and the tool are written (`5-machinery/scripts/et_parse.py`,
`5-machinery/scripts/et_seam.py`) and have run. §12 has the results. One finding from the calibration changed the design
and needs atu-method's ratification: the **fold delta** (§4, N1 in §11). This note gives counts and verse references
only. It contains no Earliest Text wording. Line numbers were read against HEAD 685d4c9.

**The ruling.** m141 (atu-method `Decision-Log.md` row m141, commit 07b46cb), Stan verbatim: *"not to put the entire
skousen dataset in the clear, but to create a non-public copy of the UD so that, if a restored reading is superior for
ATU reading, we'll adopt with an asterisk on bofm-reader.com; occasional reference to earliest text should fall within
fair usage domain"*.

**What this builds.** The wiki's alignment of Skousen's *The Book of Mormon: The Earliest Text* (Yale 2009) against
the LDS 1981 text marks 642 differences as structural, in 568 verses ([the ET layer note](et-layer-2026-12-05.md)).
For each of those 568 verses, the build makes the restored wording in memory and parses it the way the live parse is
made. It writes the parse to a private, gitignored folder. A local tool then lays out one verse with `seam_sim` from
that parse, beside v5 and the engine's own LDS verse. Its `--scan` lists the verses that meet m141's default
criteria. The tool is for gate packets and for walkthroughs of verses Stan has flagged. Nothing the edition is built
or published from reads the parse (§9's proof).

---

## 1. Data flow

```
wiki rows (~/work/atu-nlp-wiki/derived/earliest-text/: et-variants, et-verses)      [private, read-only]
  + data/text-files/lds-scriptures.txt (the LDS verse text the rows' offsets index)  [tracked, public domain]
        │
        ▼  et_parse.py build  (one process per book, 4 at a time)
  for each of the 568 verses with a structural row:
     ET text   = LDS text with that verse's STRUCTURAL rows spliced in by character offset (Q1: structural only)
     per row   = for the 61 verses with more than one structural row, the LDS text with each row alone (Q1)
     LDS twin  = the LDS text, unchanged
     all of a book's texts go through bofm_generate._build_parses in ONE batched call; raw output, as v0-cache stores it
        │
        ▼
  private/substrate/et-parse/ (one file per book)        [gitignored junction to Dropbox; C10 refuses anywhere else]
        │
        ▼  et_parse.load_verse  (in memory, every time; never written back)
     ET:   raw ET parse → fold delta (§4) → parse_repair.repair → audited, carried → a61, carried → LDS verse's register
     twin column: the engine's own LDS verse = v0-cache → repair → audited → a61 (what seam_sim reads for it)
        │
        ▼  et_seam.py  (one verse, or --scan over all 568)
     input lines = verse_atu_lines + the matrix pass, for each column
     seam_sim.simulate(lines, sents, band), oral and silent
     prints v5 │ LDS twin │ ET, each differing break NEAR / FAR from a row, the ATU problems (A1), A3 and A4 flags
```

The v0-cache, v4-assembled, v5-published, `books/` and the build are never written. v0-cache is read to build the
twin column and the fold delta.

## 2. Files, and the gitignore check

- `.gitignore:61` is `/private/*` and `.gitignore:62` is `!/private/README.md`; `git ls-files private` lists only
  `private/README.md`. C10 runs `git check-ignore` on every file the build writes (§6).
- `private/` is a directory junction to `C:\Users\bibleman\Dropbox\bom-reader-private`, so the parse syncs to Stan's
  Dropbox: non-public, beside the licensed corpora in `private/substrate/`.
- **Q6, resolved.** The wiki amended line 3 of its earliest-text folder's README to name readers-bofm's gitignored
  `private/` junction as the one exception, for m141 (1); atu-method read it; the coordinator cleared the folder.
- `data/parses/v0-cache/*.json` is tracked: nothing ET-derived goes there, and the tool never sets
  `BOFM_V0_CACHE_DIR` (§5).
- **The worktree.** The branch was built in `.claude/worktrees/et-parse`. Its gitignored inputs are directory junctions,
  invisible to git: `data/text-files/v0-bofm-original`, `v1-skousen-breaks` and `parry` to the main checkout's, and
  `private/substrate` to `Dropbox\bom-reader-private\substrate` (`private/README.md` is tracked, so the whole
  folder cannot be one junction). C10 resolves the folder through that junction.

| path | tracked? | holds |
|---|---|---|
| `5-machinery/scripts/et_parse.py` | tracked | code only: build, load chain, calibration C1–C10, the A2 leak check. No ET wording; the must-find checks the ET side by hash (`et_layer.py:67-68`). |
| `5-machinery/scripts/et_seam.py` | tracked | code only: the single-verse tool and `--scan`. |
| `private/substrate/et-parse/` (one file per book) | **ignored** | ET text, the raw ET, twin and per-row parses, the offset map, row ids, splice-seam notes, hashes. 14 books (Jarom has no structural row). |
| `private/substrate/et-parse/` (its calibration and scan records) | **ignored** | the last calibration's counts; the scan's candidate list. |

## 3. What is reused from `bofm_generate.py`, and what is not

| piece | file:line | reused? |
|---|---|---|
| `Tok` (fixed `__slots__`), `Tok.from_dict`, `Tok.as_list` | `5-machinery/scripts/bofm_generate.py:46-70` | **as-is.** The files store `as_list()` rows, `[id, head, deprel, upos, lemma, form, start, end]`, as v0-cache does. |
| `_pipes()`, the two Stanza pipelines | `bofm_generate.py:78-96` | **as-is**, one load per worker process. |
| `_build_parses(verses)`: per-verse tokenize, ONE batched parse | `bofm_generate.py:125-161` | **as-is.** It takes any `{key: text}` dict and writes nothing. The build hands it one book's ET, per-row and twin texts, keyed `(c, v, kind, row id)`. |
| `parse_book(book)` | `bofm_generate.py:247-275` | **not called on the ET side.** On a cache miss it **writes** a full parse to `CACHE_DIR` (`:268-271`). The loader copies its order instead. (`boundary_matrix._spans` calls it read-only for the register; the cache exists, so the write branch cannot run.) |
| `_apply_parse_repairs` → `parse_repair.repair` | `bofm_generate.py:319-324`; `5-machinery/scripts/parse_repair.py:700-727` | **as-is.** Structural only: no offsets, verse refs or outside ids. |
| `_apply_audited` | `bofm_generate.py:282-308` | **as-is for the twin column** (LDS-keyed, the engine's own). **Not on the ET parse**: its entries cross by position under Q2's rule (§4). |
| `_stamp_register` → `register_spans.stamp` | `bofm_generate.py:311-316`; `5-machinery/scripts/register_spans.py:117-206` | **not called.** Q4: each ET token takes its LDS verse's register from `boundary_matrix._spans(book)` (`5-machinery/scripts/boundary_matrix.py:131-138`), the table the matrix pass reads (`:397-400`). A4 flags the rows that could change it. |
| `verse_atu_lines`, `_matrix` | `bofm_generate.py:1143-1166`, `:1342-1345` | **as-is**, in the tool: each column's input lines (the v4-assembled path without the editorial pins, `:1394-1396`). |
| `_apply_override` (pins) | `bofm_generate.py:1319-1331` | not called; a pin is LDS-worded (`_alnum` check, `:1326`). 29 of the 568 verses have one; the tool says so. |
| `read_v0`, the Skousen restorations | `bofm_generate.py:164-236` | not used. The base text is `data/text-files/lds-scriptures.txt`, identical to the v0 text in all 568 verses (measured). |

From `et_layer.py`: `ET_DIR` (`:54`), `_REF` / `_WORD` (`:60-62`), `_lds_verses` (`:79-88`), `_rows` (`:91-93`),
`_sha` (`:96-97`), `MUST_FIND` and its hash (`:67-68`).

## 4. How the parse is keyed, and how corrections cross over

**File format** (one per book):

```
{"meta": {"format", "book", "built", "stanza", "rows_sha" (et-variants.tsv), "mode": "structural", "parse_seconds"},
 "verses": {"c:v": {
     "rows":  [variant_id, …]                     the structural rows applied, in text order
     "src":   12-hex sha of LDS text + rows       C9: a stale verse is refused on load
     "text":  the ET verse string                 private; ET offsets index it
     "et":    [[tok, …], …]                       raw as_list() rows
     "lds":   [[tok, …], …]                       the raw twin; offsets index the LDS verse
     "map":   [[et_start, et_end, lds_start, lds_end], …]     the unchanged stretches (exact: made by the splice)
     "segs":  [[et_start, et_end, lds_start, lds_end, row id, op], …]   each row's place on both sides
     "seams", "case":                             C8's splice-seam kinds and Q3's case changes
     "per_row": {row id: {text, et, map, segs, seams, case}}   only in the 61 multi-row verses
 }}}
```

Book = the file; chapter:verse = the key, as in v0-cache; a token = (sentence index, id), with `start` / `end` as
character offsets into its own verse string.

**Every correction crosses by position, never by id.** A row moves every id after it. The audited overlay's form check
(`bofm_generate.py:303`) misses an id that moved onto an equal form (*and*, *the*): the correction lands silently on the
wrong word. a61 raises on any mismatch (`5-machinery/scripts/seam_sim.py:1313`). So each entry is turned into LDS
character positions (its token, its head) and carried by Q2's rule (atu-method: (a)–(d) as proposed, (d) included):

- (a) its token maps through `map` to an ET token with the same form;
- (b) its head maps to an ET token in the **same ET sentence**, or the head is the root;
- (c) neither the token nor its head lies inside a row's span;
- (d) **the ET parse makes the same call** the correction was made against (head mapped back, relation, and the
  upos / lemma where the entry sets them). This is `seam_sim`'s own `old`-value rule for lever-2 entries
  (`seam_sim.py:1342-1350`).

- (e) **new, found by the first scan**: the carried changes must leave a tree. An overlay's entries are judged
  against the tree as it stood and then applied together, as the engine applies an overlay to the tree it was made for.
  Changes that close a head cycle on the ET tree are then reverted, latest first, until none is left. (Checking each
  entry alone, before applying it, was too strict: two tokens that swap head and dependent are valid together and
  cyclic one at a time. C6's identity check fell from 550 to 445 verses under that version.) The first scan died in
  `seam_probe.seams` on such a cycle.

Every entry is carried or dropped with its reason; C6 counts them, and A3 prints the dropped ones that matter (§5).

**The fold delta (new: found by C5; needs atu-method's ratification, N1).** The first build compared the ET parse with
v0-cache under (d) and dropped 2,058 of 2,285 audited entries. The reason is that **v0-cache is not raw Stanza output.**
Corrections have been folded into it (the 2026-12-04 and 2026-12-05 folds and the earlier lever-2 folds; their
pre-fold copies sit untracked beside it). Measured: the raw twins equal the 2026-12-04 pre-fold copy in 461 of 568
verses, but the current v0-cache in only 79. And the twin plus the audited overlay equals the engine's LDS verse in
only 431 of 568. So:

1. The **twin column** is now the engine's own LDS verse (v0-cache → repair → audited → a61), the fair baseline.
2. The **fold delta**, v0-cache minus the raw twin token by token at equal positions (head, relation, upos, lemma), is
   a third overlay. It is carried onto the raw ET parse by the same rule, with (d)'s reference = the raw twin: "the
   parser made the same call on both wordings". Where it did, the ET parse takes the engine's folded value.
3. Then repair, then the audited and a61 entries, with (d)'s reference = the engine's LDS verse at that stage.

C6's identity check proves the chain: the raw twin, sent through the same chain with an identity map, rebuilds the
engine's LDS verse exactly in all 550 verses where its sentence split matches v0-cache's (the other 18 split
differently).

## 5. The tool, `et_seam.py`

`et_seam.py <book> <c:v> [--band oral|silent|both] [--row <variant id>] [--neutral-tag]`, and `et_seam.py --scan`.
It runs under `.venv` with `PYTHONPATH=atu-method`, and starts with the A2 leak check (§9).

1. **Load without touching v0-cache.** `et_parse.load_verse` reads the private file and v0-cache, read-only. It never
   sets `BOFM_V0_CACHE_DIR` (`bofm_generate.py:244`): pointed at the ET folder, `parse_book` would write a full Stanza
   parse for any missing book (`:268-271`). Each column gets a fresh load, because `seam_sim.Verse` repairs the
   sentences it is given in place.
2. **Input lines**: `_matrix(verse_atu_lines(text, sents), …)` for each column.
3. **Lay out**: `seam_sim` applies the shipped `edition-flags.json` on import (`seam_sim.py:48-49`). The tool sets
   `CURRENT_VERSE` / `seam_probe.VERSE_TAG` as the main loop does (`seam_sim.py:11513`) and calls `simulate`
   (`seam_sim.py:6758`). **Q7**: both columns run under the verse's real tag, so the verse-keyed holds act alike,
   and the tool prints every `*_HELD` / `*_LICENSED` / `*_NAMED` / `*_VERSES` table that names the verse.
   `--neutral-tag` runs both under a tag no hold names.
4. **Three columns per band**: v5 as published; the LDS twin (the engine's LDS verse), simulated; the ET parse,
   simulated. ET versus twin is the wording's effect. Each differing break is placed in ET coordinates and marked
   **NEAR** a row (within 3 tokens) or **FAR** (possible parser drift, R1). A break the twin has inside a replaced
   or deleted span counts as NEAR.
5. **A1: the ATU problems**, m141's defaults as the tool reads them from `seam_sim`'s own state (N2 asks atu-method
   to confirm the reading):
   - *unclosed*: a laid-out line past the outer bound (25 words), or the verse put on `OUTER_REVIEW`
     (no complete-ATU seam);
   - *review*: the verse put on `W102_REVIEW`, a w60 participle case put on `PART_REVIEW_LIST`, or the w108 (b)
     review by the main loop's rule;
   - *barred*: a break of the layout at a candidate seam where every `score()` is None and the reason it names is a
     `[grammar]` verdict or a `[ruling …]`, or a no-candidate break where `_subj_shape` holds (FW-RBAR-SUBJ). A None
     whose reason is `[undecided]` counts as *review*. Any other None (the 3-word floor, an `[ours]` tendency) is soft:
     listed, never called a problem. (The first scan counted every None as barred. That let a floor and two
     `[undecided]` cases in: 1 Ne 13:37 and 4 Ne 1:47 left the list, and Ether 14:1 entered it as review.)

   `--scan` runs all 568 verses in both bands. A verse is a **candidate** when the twin has an ATU problem, AND the ET
   layout differs NEAR a row, AND the ET layout has none of the twin's problem kinds. For a multi-row candidate, each
   row is also tried alone. The list is printed locally and written to the private folder through C10's guard.
   **Committed: refs and counts only.**
6. **A3**: a correction dropped under Q2's rule, in an ET sentence whose twin and ET layouts differ, is printed
   **"uncorrected"**.
7. **A4**: a row is flagged when, against the twin, it adds or removes a vocative (a `vocative` relation, or
   `register_spans.PL_VOC`), an imperative (`register_spans.imperatives`) or a *that*-stack (`register_spans.stack`).
   Multi-row verses are attributed through their per-row parses. The register is **not** recomputed.
8. **Q5**: local display only. Local temp gate packets may show the ET layout. Committed gate records carry the ref,
   the row ids and break positions / counts only, until Stan approves an adoption.

## 6. Calibration (`et_parse.py calibrate`; it runs after every build)

| | check | result (§12 has the run) |
|---|---|---|
| C1 | **join**: every token's form equals its text slice (ET, twin, per-row); every `map` stretch equals its LDS slice except Q3's listed case changes | pass |
| C2a | **round trip, structural**: the ET words equal the LDS words with the structural rows spliced by **token index** (a second construction) | pass |
| C2b | **round trip, complete**: the LDS words with **all** rows equal `et-verses.tsv`'s `earliest_text`, apostrophes normalized (Alma 18:3 and Mormon 1:5 differ only by ’ against ') | pass, 568 of 568 |
| C3 | **must-find, 2 Ne 5:17**: in the ET parse both restored predicates (*industrious*, *labor*) head a finite clause (a `mark` child for the row's THAT cue, `nsubj`, `aux`, no *to*), and *industrious* is no longer `xcomp`; the twin keeps its two infinitive *to* marks (chars 55, 78); the ET side is checked by hash | pass |
| C4 | **must-not**: the files hold exactly the 568 structural verses; 1 Ne 1:2 and every verse whose rows are all non-structural are absent | pass |
| C5 | **drift**: raw twins against v0-cache (a count: v0-cache carries folded corrections, §4) | 489 of 568 differ; carried as the fold delta |
| C6 | **overlays accounted**: carried + dropped = total for the fold delta, audited and a61, with reasons; **acyclic** (must-not): every ET tree, structural and per-row, reaches its root; **identity**: the raw twin through the chain rebuilds the engine's LDS verse | pass |
| C7 | **restoration verses** Alma 39:11, Ether 1:43: is each v0 restoration's wording in the ET text? | a finding (N5) |
| C8 | **splice seams** by kind, and every Q3 case change listed | counts |
| C9 | **staleness**: each verse's source hash equals a recomputation from the current rows | pass |
| C10 | **leak guard**: the folder must be inside `private/`, resolve under the Dropbox `bom-reader-private` target and outside the repo, and pass `git check-ignore` for every file written (before and after the write); must-refuse plants: a tracked-tree folder and a folder outside `private/`; plus A2's leak check (§9). The build refuses to run otherwise | pass |

**Q3, as ruled, in the splice.** A displaced verse-initial LDS capital is lowercased unless the LDS parse tags it
PROPN or it is *I*; ET words that now open the verse are capitalized (an insert, and by the same reading a replace).
Lengths never change, so `map` stays exact. Not ruled, and left as is: a verse that opens lowercase because a row
deleted its first word (4 verses, N3).

## 7. Fan-out

One process per book, 4 at a time, largest first (`et_parse.py build --jobs 4`). Each worker loads Stanza once and
parses its book's texts in one batched call, writes its file to a temporary name and renames it, with C10 before and
after. The driver then runs the corpus-level calibration. No shared state, no tracked file written; a book can be
rebuilt alone (`--book`). As run: 14 books in 212 s (Alma 210 s, 1 Nephi 202 s, the rest under 2 minutes).

## 8. Risks

- **R1. Parser drift between the ET and LDS wording.** A changed word can change Stanza's tree for the whole sentence,
  and the sentence split can move. NEAR / FAR marking, the fold delta (which makes the ET parse take the engine's value
  wherever the parser made the same call) and A3's "uncorrected" lines are the mitigations. No check removes the drift;
  any adoption packet is read verse by verse.
- **R2. Corrections keyed to LDS ids.** Solved by position-keying (§4). `parse_repair.repair` is not exposed.
  `g._apply_audited` and `seam_sim.apply_a61` are never called on an ET parse.
- **R3. Register** (Q4): inherited; A4 flags the rows that could change it.
- **R4. Splice seams** (Q3): ruled and applied; C8 lists every case change.
- **R5. Wording leaking into the public repo**: no ET wording in the scripts; refs and counts only in evidence; the
  tool labels its ET column; C4 and C10; A2's leak check (§9).
- **R6. A wiki rebuild**: C9 refuses stale verses; `rows_sha` is recorded.
- **R7. The cache is not raw** (was "Stanza version"): measured by C5, handled by the fold delta (§4).

## 9. Committed versus private, and inertness

| committed (public repo) | private (gitignored `private/`, Dropbox-synced) | never written |
|---|---|---|
| `et_parse.py`, `et_seam.py` (code; the must-find's ET side as a 12-hex hash) | the parse folder: ET text, ET / twin / per-row parses, offset maps, row ids, hashes | v0-cache, v0-cache-conllu, audited-tokens, the a61 overlay |
| this note: counts, verse refs, calibration results, the scan's refs and counts | the calibration record; the scan's candidate list | v4-assembled, v5-published, `books/`, `sw.js` |
| nothing else | the tool's printed output | any `edition-flags.json` switch |

**A2's leak check is a health check, not a validator.** `et_parse.leak_check()` fails if any tracked path is a .json
inside an et-parse folder, if any tracked file's content names one of that folder's .json files, or if a tracked .py
other than the two scripts names the folder or imports either. It has must-find and must-not plants. It runs:

- as `et_parse.py leak-check`;
- inside C10, on every build and calibration;
- at the start of every `et_seam.py` run.

It first ran against this note's own draft and caught its 9 mentions of the folder's files, now removed.

Why not a validator:

- The repo's discipline hook refuses a new validator file by default.
- The natural host, `validate_doc_pointers.py`, was given the arm and then reverted. In this worktree the validator
  counts 51 extra deviations that are purely environmental (sibling-repo relative links, and untracked files that exist
  only in the main checkout), so the shared pre-commit hook would block on them. A commit could only pass with
  `--no-verify` or a re-baseline, and neither may be done without Stan.
- The arm can land from the main checkout if atu-method wants it in `run_all` (N4).

**Inertness proof** (the ET layer note's method). `seam_sim.py <out>` was run in the worktree twice with the shipped
switches: before the scripts existed, and after the build, the calibration and the scan had run. §12 has the diff.
`publish_edition.py` runs `seam_sim.py` as a subprocess (`5-machinery/scripts/publish_edition.py:205`). Neither it
nor anything else imports the new modules, and the leak check's READER arm enforces that.

## 10. Later, and separate: showing an adopted reading on bomreader.com (interface only)

Not designed here. These are only the seams the private parse would hand to that mechanism.

- **Adoption record** (tracked, created only on adoption): per verse, the ref, the variant ids adopted, the adopted
  verse wording, the LDS 1981 reading, the source (Skousen, *The Book of Mormon: The Earliest Text*, Yale 2009), the
  gate record (two-lens), and Stan's approval as a Decision-Log id. m141 (3) makes quoting an *adopted* verse fair use,
  so only adopted verses' wording may be committed there.
- **Into the pipeline**: an adopted verse's wording enters before the v1 parse, the slot where
  `v0-skousen-restorations.json` acts today (`bofm_generate.py:218-236`). Unlike those restorations, which only change
  the parse, it changes the displayed words. The live parse for that verse becomes its ET parse, with the §4 chain.
- **Display**: the verse shows the restored wording with an asterisk. A note names the source and gives the LDS 1981
  reading. `build_book.py` renders it. Audio that reads the LDS text would need to follow.
- **What it breaks, and must define**: every editorial layer so far moves breaks and never changes a word
  (`_apply_override`, `bofm_generate.py:1326`; publish's unchanged-words check). Adoption must name the reference text
  those checks compare against for an adopted verse. The validators that read the May `llm-direct` parse would also
  mismatch on an adopted verse.

## 11. The audit's answers, as applied, and what is open

**Answered (atu-method's audit):**

| Q | ruling | applied |
|---|---|---|
| Q1 | structural rows only; per-row parses for the 61 multi-row verses; `--all-rows` local and unstored | §1, §4. The unstored all-rows mode is not built yet (owed). |
| Q2 | (a)–(d) as proposed, (d) included, plus A3 | §4, §5.6 |
| Q3 | lowercase a displaced verse-initial capital unless PROPN or *I*; capitalize an opening insert; list each change in C8 | §6 |
| Q4 | inherit the register, plus A4 | §5.7 |
| Q5 | local temp packets may show the ET layout; committed records carry ref, row ids, break positions / counts until Stan approves | §5.8 |
| Q6 | the wiki README names the private junction (line 3) | §2 |
| Q7 | real tag on both columns, holds printed, `--neutral-tag` | §5.3 |

**Open, for atu-method:**

- **N1. The fold delta, and rule (e).** v0-cache carries folded corrections that no overlay file lists, so the design
  adds a third overlay, carried by Q2's own rule (§4). Q2's rule also gains (e), the cycle check, with batch
  application. Ratify both, or name another way.
- **N2. A1's operational reading** (§5.5) of "a review-tier line, a barred published break, or an unclosed line".
  Confirm it, especially three points:
  - *barred* means a `[grammar]` or `[ruling …]` reason, or the subject-cut shape;
  - *review* includes w60's participle list and `[undecided]` reasons;
  - a break the generator itself makes by a ruled decision can count as barred. Most of the twins' barred breaks (75
    of 128 rows in the first scan) are the speech-frame bar, "a speech frame is cut from what it says", firing on a
    break that the generator's a17 frame decision puts in the input lines and the layout keeps. If a ruled decision's
    break is not a "barred published break", those verses leave the twin-problem count (Mosiah 2:21 is the one such
    candidate).
- **N3. Q3's unruled case**: 4 verses open lowercase because a row deletes their first word (2 Ne 25:17,
  Mosiah 20:16, Alma 17:30, Alma 30:37). Left as is.
- **N4. A2's form**: the health check (§9). Should the same arm also land in `validate_doc_pointers.py`, committed from
  the main checkout?
- **N5. C7**: Ether 1:43's v0 restoration (`v0-skousen-restorations.json`, which the engine's LDS parse applies at
  load) is **not** in the ET wording the structural rows build; Alma 39:11's is. So for Ether 1:43 the restoration and
  the wiki's structural rows disagree. This is a question for the wiki's rows or the restoration file, not for this
  build.
- **N6. Sentence-split drift**: in 18 verses the twin's sentence split differs from v0-cache's (a property of the
  batched tokenizer). There, corrections that cross a split are dropped under (b) and counted.

## 12. Results (refs and counts only)

**Build** (`et_parse.py build --jobs 4`, branch `et-parse` from 685d4c9): 14 books in 212 s; 568 verses; 703 ET
trees (568 structural, plus each single row of the 61 multi-row verses) and 568 twins; 75,010 tokens. The files are in
the private folder only.

**Calibration** (`et_parse.py calibrate`, final code):

| | result |
|---|---|
| C1 join | 75,010 tokens, 0 off their text slice; 0 map stretches off their LDS slice beyond the listed case changes |
| C2a | 0 texts differ |
| C2b | 568 of 568 equal |
| C3 | 2 Ne 5:17: *industrious* (`ccomp`) and *labor* (`conj`) each head a finite clause in the ET parse; the twin keeps both *to* marks; hash checked |
| C4 | exactly the 568 structural verses; 1 Ne 1:2 and the 2,502 verses whose rows are all non-structural are absent |
| C5 | 489 of 568 raw twins differ from v0-cache (the folds, §4) |
| C6 | fold delta 2,452 = carried 1,934 + dropped 518; audited 2,285 = carried 1,937 + dropped 348; a61 1 = carried 0 + dropped 1. Dropped by reason: (d) 387 fold / 265 audited; (c) 74 / 69; (e) 32 fold; (b) 25 / 11; entry does not match the LDS parse 3 audited; the a61 entry on Ether 1:43 steps aside for the audit. Acyclic: 703 of 703 trees. Identity: 550 of 568; the 18 others differ only where the sentence split differs |
| C7 | Alma 39:11: the restoration's words are in the ET text; Ether 1:43: they are **not** (N5) |
| C8 | inserts after a word 290, after `,` / `;` 110, after a dash 16, after `.` `?` `!` `:` 7, at the verse start 7, at the verse end 3; deletes leaving a doubled space 39, before punctuation 9, at the verse start 4; replaces at the verse start 4. Case changes 13: 7 displaced verse-initial capitals, 6 lowercased (1 Ne 9:4, 1 Ne 10:3, Alma 37:4, Alma 40:6, 3 Ne 3:12, 3 Ne 7:23) and 1 kept (Ether 1:7, PROPN), 2 openers capitalized (1 Ne 10:3, 1 Ne 19:21), 4 lowercase openers after a delete, not ruled (N3) |
| C9 | 568 of 568 current |
| C10 | the folder resolves to `Dropbox\bom-reader-private\substrate`; check-ignore passes for every file; both must-refuse plants refused; A2 leak check: 2,240 tracked paths, no leak |

**Inertness.** `seam_sim.py` was run in the worktree three times with the shipped switches: before the scripts existed,
after the build and scan, and again on the final code. `diff -r` is empty for all 24 outputs (15 book files per band,
and the review lists), and the run logs are identical. Concatenated SHA-256: oral `c9596245…5519`, silent
`c6b6565f…f627`.

**The scan** (`et_seam.py --scan`, real tags; A1 as in §5.5). Of 568 verses, the twin has an ATU problem in 231 (oral)
and 230 (silent): barred 99 / 99, unclosed 135 / 136, review 25 / 23. **18 verses are candidates**, the same 18 in
both bands. Refs, the twin's problem, and the rows:

| verse | twin's problem | rows | flags |
|---|---|---|---|
| 1 Ne 19:23 | unclosed | #1, #2 | row #2 qualifies alone |
| 2 Ne 10:3 | unclosed | #1 | R3: adds a that-stack |
| 2 Ne 25:16 | unclosed | #1, #2 | |
| 2 Ne 25:20 | review (`[undecided]` that-clause on a noun) | #2 | |
| Mosiah 2:21 | barred (speech frame cut from what it says) | #3 | N2's question |
| Alma 8:13 | unclosed | #2 | |
| Alma 11:25 | unclosed | #1 | R3: adds an imperative |
| Alma 17:26 | barred (naming verb cut from the name) | #1, #2 | |
| Alma 27:1 | unclosed | #2 | R3: adds a that-stack |
| Alma 30:12 | unclosed | #1 | |
| Alma 43:25 | unclosed | #1, #2 | row #1 qualifies alone |
| Alma 49:27 | review (w60 participle) | #2 | |
| Hel 1:29 | barred (shared object cut from its first verb) | #1 | |
| 3 Ne 16:8 | unclosed | #2 | R3: adds a vocative |
| Mormon 6:6 | unclosed | #1 | |
| Ether 9:8 | unclosed | #1 | |
| Ether 14:1 | review (`[undecided]` relative) + unclosed | #4 | R3: adds an imperative |
| Moroni 10:4 | review (w60 participle) | #1 | |

All but Alma 17:26 and Ether 9:8 carry A3's "uncorrected" lines: corrections dropped in a sentence whose layouts differ
(2 to 14 per verse, both bands together). In those sentences the ET column runs on a less-corrected parse than the
twin, so each needs a reading. A candidate is only an entry to atu-method's gate: m141's defaults still require the
two-lens gate and Stan's approval, verse by verse. Wording stays local (Q5).
