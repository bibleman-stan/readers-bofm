# The private Earliest Text parse: design, audit amendments, and the build (2026-12-06)

**Status.**

- atu-method's §7.3 audit of the first draft PASSED with amendments A1–A4 and answers to Q1–Q7.
- Its rulings on the first build (7ed21fe) settled N1–N5 (§11).
- All of it is applied in `5-machinery/scripts/et_parse.py` and `5-machinery/scripts/et_seam.py`.
- Branch `et-parse` has main merged in (0fd5cc8). The parse was rebuilt from the wiki's rows as they stood after the
  wiki re-ran its alignment (10:37 that day): 646 structural rows in 571 verses, against 642 in 568 at design time.
  §12 has the results.

This note gives counts and verse references only. It contains no Earliest Text wording. Line numbers were read against
HEAD 685d4c9.

**The ruling.** m141 (atu-method `Decision-Log.md` row m141, commit 07b46cb), Stan verbatim: *"not to put the entire
skousen dataset in the clear, but to create a non-public copy of the UD so that, if a restored reading is superior for
ATU reading, we'll adopt with an asterisk on bofm-reader.com; occasional reference to earliest text should fall within
fair usage domain"*.

**What this builds.** The wiki aligned Skousen's *The Book of Mormon: The Earliest Text* (Yale 2009) against the LDS
1981 text, and marks some differences as structural ([the ET layer note](et-layer-2026-12-05.md); 646 rows in 571
verses today). For each verse with a structural row, the build makes the restored wording in memory and parses it the
way the live parse is made. It writes the parse to a private, gitignored folder. A local tool then lays out one verse
with `seam_sim` from that parse, beside v5 and the engine's own LDS verse. Its `--scan` lists the verses that meet
m141's default criteria. The tool is for gate packets and for walkthroughs of verses Stan has flagged. Nothing the
edition is built or published from reads the parse (§9's proof).

---

## 1. Data flow

```
wiki rows (~/work/atu-nlp-wiki/derived/earliest-text/: et-variants, et-verses)      [private, read-only]
  + data/text-files/lds-scriptures.txt (the LDS verse text the rows' offsets index)  [tracked, public domain]
        │
        ▼  et_parse.py build  (one process per book, 4 at a time)
  for each verse with a structural row (571):
     ET text   = LDS text with that verse's STRUCTURAL rows spliced in by character offset (Q1: structural only)
     per row   = for the 62 verses with more than one structural row, the LDS text with each row alone (Q1)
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
        ▼  et_seam.py  (one verse, or --scan over all of them)
     input lines = verse_atu_lines + the matrix pass, for each column
     seam_sim.simulate(lines, sents, band), oral and silent
     prints v5 │ LDS twin │ ET, each differing break NEAR / FAR from a row, ATU problems (A1 / N2), engine conflicts,
     A3 and A4 flags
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
| `private/substrate/et-parse/` (its calibration and scan records) | **ignored** | the last calibration's counts; the scan's candidate list and engine conflicts. |

## 3. What is reused from `bofm_generate.py`, and what is not

| piece | file:line | reused? |
|---|---|---|
| `Tok` (fixed `__slots__`), `Tok.from_dict`, `Tok.as_list` | `5-machinery/scripts/bofm_generate.py:46-70` | **as-is.** The files store `as_list()` rows, `[id, head, deprel, upos, lemma, form, start, end]`, as v0-cache does. |
| `_pipes()`, the two Stanza pipelines | `bofm_generate.py:78-96` | **as-is**, one load per worker process. |
| `_build_parses(verses)`: per-verse tokenize, ONE batched parse | `bofm_generate.py:125-161` | **as-is.** It takes any `{key: text}` dict and writes nothing. The build hands it one book's ET, per-row and twin texts, keyed `(c, v, kind, row id)`. |
| `parse_book(book)` | `bofm_generate.py:247-275` | **not called on the ET side.** On a cache miss it **writes** a full parse to `CACHE_DIR` (`:268-271`). (`boundary_matrix._spans` calls it read-only for the register; the cache exists, so the write branch cannot run.) |
| `_apply_parse_repairs` → `parse_repair.repair` | `bofm_generate.py:319-324`; `5-machinery/scripts/parse_repair.py:700-727` | **as-is.** Structural only: no offsets, verse refs or outside ids. |
| `_apply_audited` | `bofm_generate.py:282-308` | **as-is for the twin column** (LDS-keyed, the engine's own). **Not on the ET parse**: its entries cross by position under Q2's rule (§4). |
| `_stamp_register` → `register_spans.stamp` | `bofm_generate.py:311-316`; `5-machinery/scripts/register_spans.py:117-206` | **not called.** Q4: each ET token takes its LDS verse's register from `boundary_matrix._spans(book)` (`5-machinery/scripts/boundary_matrix.py:131-138`), the table the matrix pass reads (`:397-400`). A4 flags the rows that could change it. |
| `verse_atu_lines`, `_matrix` | `bofm_generate.py:1143-1166`, `:1342-1345` | **as-is**, in the tool: each column's input lines (the v4-assembled path without the editorial pins, `:1394-1396`). |
| `_verse_atu_lines_mech` with `_decisions.off()` | `bofm_generate.py:1151-1155` | in the tool (N2): the decisions-off lines, to tell which input breaks a ruled decision makes. |
| `_apply_override` (pins) | `bofm_generate.py:1319-1331` | not called; a pin is LDS-worded (`_alnum` check, `:1326`); the tool says when a verse has one. |
| `read_v0`, the Skousen restorations | `bofm_generate.py:164-236` | not used. The base text is `data/text-files/lds-scriptures.txt`, identical to the v0 text in every structural verse (measured at design time: 568 of 568). |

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
     "seams", "case":                             C8's splice-seam kinds and Q3 / N3's case changes
     "per_row": {row id: {text, et, map, segs, seams, case}}   only in the multi-row verses
 }}}
```

Book = the file; chapter:verse = the key, as in v0-cache; a token = (sentence index, id), with `start` / `end` as
character offsets into its own verse string.

**Every correction crosses by position, never by id.** A row moves every id after it. The audited overlay's form check
(`bofm_generate.py:303`) misses an id that moved onto an equal form (*and*, *the*), so the correction lands silently on
the wrong word. a61 raises on any mismatch (`5-machinery/scripts/seam_sim.py:1313`). So each entry is turned into LDS
character positions (its token, its head) and carried by Q2's rule:

- (a) its token maps through `map` to an ET token with the same form;
- (b) its head maps to an ET token in the **same ET sentence**, or the head is the root;
- (c) neither the token nor its head lies inside a row's span;
- (d) **the ET parse makes the same call** the correction was made against (head mapped back, relation, and the
  upos / lemma where the entry sets them). This is `seam_sim`'s own `old`-value rule for lever-2 entries
  (`seam_sim.py:1342-1350`);
- (e) **(ratified)** the carried changes must leave a tree. Each overlay's entries are judged against the tree as it
  stood, then applied together, as the engine applies an overlay to the tree it was made for. Changes that close a head
  cycle on the ET tree are reverted one at a time, latest first.
  - "Latest" is a **fixed order**, the overlay's own: v0-cache's token order for the fold delta, file order for the
    audited tokens and a61. So a rebuild gives the same tree; C6 loads every verse twice and asserts it.
  - Checking each entry alone, before applying it, was too strict: two tokens that swap head and dependent are valid
    together and cyclic one at a time.
  - The first scan died in `seam_probe.seams` on such a cycle.

Every entry is carried or dropped with its reason. C6 counts every drop, (e) included, and A3 prints the drops that fall
in a sentence whose layouts differ (§5).

**The fold delta (N1, ratified with a condition).** The first build compared the ET parse with v0-cache under (d) and
dropped 2,058 of 2,285 audited entries, because **v0-cache is not raw Stanza output.** Corrections have been folded
into it: the 2026-12-04 and 2026-12-05 folds, and the earlier lever-2 folds. Measured on the first build: the raw twins
equal the 2026-12-04 pre-fold copy in 461 of 568 verses, but the current v0-cache in only 79. So:

1. The **twin column** is the engine's own LDS verse (v0-cache → repair → audited → a61), the fair baseline.
2. The **fold delta**, v0-cache minus the raw twin (head, relation, upos, lemma), is a third overlay. It is carried
   onto the raw ET parse by the same rule, with (d)'s reference = the raw twin: "the parser made the same call on both
   wordings".
   - **atu-method's condition:** a delta is read only where the token is the same word on both sides, meaning the same
     form at the same start AND end offsets in the raw twin and in v0-cache. Never by (sentence, id) alone, because ids
     shift with the split in the split-drift verses.
   - A token at those offsets with another form is refused and counted. C6 plants one, which must be refused, and a
     same-word delta, which must be read.
3. Then repair, then the audited and a61 entries, with (d)'s reference = the engine's LDS verse at that stage.

C6's identity check proves the chain. The raw twin, sent through the same chain with an identity map, rebuilds the
engine's LDS verse exactly wherever its sentence split matches v0-cache's (553 of 571; the 18 others split differently).

## 5. The tool, `et_seam.py`

`et_seam.py <book> <c:v> [--band oral|silent|both] [--row <variant id> | --all-rows] [--neutral-tag]`, and
`et_seam.py --scan`. It runs under `.venv` with `PYTHONPATH=atu-method`, and starts with the A2 leak check (§9).

1. **Load without touching v0-cache.** `et_parse.load_verse` reads the private file and v0-cache, read-only. It never
   sets `BOFM_V0_CACHE_DIR` (`bofm_generate.py:244`): pointed at the ET folder, `parse_book` would write a full Stanza
   parse for any missing book (`:268-271`). Each column gets a fresh load, because `seam_sim.Verse` repairs the
   sentences it is given in place. `--all-rows` (Q1) splices in every row of the verse and parses that text on the fly:
   local, never stored.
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
5. **A1: the ATU problems**, with atu-method's ruling on N2: *barred* means barred by the canon at its current force,
   and an engine `[grammar]` tag is not enough.
   - *unclosed*: a laid-out line past the outer bound (25 words), or the verse put on `OUTER_REVIEW`
     (no complete-ATU seam).
   - *review* = w60's participle list (`PART_REVIEW_LIST`), plus a break whose bar is `[undecided]`. The w102 and
     w108 (b) reviews are listed, not problems.
   - *barred*: a break where every `score()` is None for one of:
     - a `[grammar]` verdict the canon keeps;
     - a `[ruling …]`;
     - the subject-cut shape (FW-RBAR-SUBJ);
     - FW-RBAR-FLOOR: a one- or two-word side at an S-a seam. Every other floor is soft.
   - *weighed*, listed but never a problem: the speech-frame bar ("a speech frame is cut from what it says",
     `seam_sim.py` ~:2223 / :2536). It is `[grammar]` in the engine only because `SEAM_W121` is off; in the canon
     (FW-BAR-COMP, w121 (b)) it is a weight. The same goes for any `[grammar]` bar that a re-score with `SEAM_W121` on
     no longer fires (a speech verb's content clause).
   - *engine conflict*, listed apart, never a candidate: a bar that fires on a break the generator makes by a ruled
     decision (decisions a1–a23 and the a56 matrix pass). The tool finds those breaks as the breaks of the input lines
     that the decisions-off mechanical lines do not have. Such a break is licensed.

   `--scan` runs every structural verse in both bands. A verse is a **candidate** when the twin has an ATU problem, AND
   the ET layout differs NEAR a row, AND the ET layout has none of the twin's problem kinds. For a multi-row candidate,
   each row is also tried alone. The list is printed locally and written to the private folder through C10's guard.
   **Committed: refs and counts only.**
6. **A3**: a correction dropped under Q2's rule, (e) included, in an ET sentence whose twin and ET layouts differ, is
   printed **"uncorrected"**.
7. **A4**: a row is flagged when, against the twin, it adds or removes a vocative (a `vocative` relation, or
   `register_spans.PL_VOC`), an imperative (`register_spans.imperatives`) or a *that*-stack (`register_spans.stack`).
   Multi-row verses are attributed through their per-row parses. The register is **not** recomputed.
8. **Q5**: local display only. Local temp gate packets may show the ET layout. Committed gate records carry the ref,
   the row ids and break positions / counts only, until Stan approves an adoption.

## 6. Calibration (`et_parse.py calibrate`; it runs after every build)

| | check |
|---|---|
| C1 | **join**: every token's form equals its text slice (ET, twin, per-row); every `map` stretch equals its LDS slice except the listed case changes |
| C2a | **round trip, structural**: the ET words equal the LDS words with the structural rows spliced by **token index** (a second construction) |
| C2b | **round trip, complete**: the LDS words with **all** rows equal `et-verses.tsv`'s `earliest_text`, apostrophes normalized |
| C3 | **must-find, 2 Ne 5:17**: in the ET parse both restored predicates (*industrious*, *labor*) head a finite clause (a `mark` child for the row's THAT cue, `nsubj`, `aux`, no *to*), and *industrious* is no longer `xcomp`; the twin keeps its two infinitive *to* marks (chars 55, 78); the ET side is checked by hash |
| C4 | **must-not**: the files hold exactly the structural verses; 1 Ne 1:2 and every verse whose rows are all non-structural are absent |
| C5 | **drift**: raw twins against v0-cache (a count: v0-cache carries folded corrections, §4) |
| C6 | **overlays accounted**: carried + dropped = total for the fold delta, audited and a61, every drop with its reason. **N1**: the fold delta is read by same word at the same offsets; a planted form mismatch must be refused and a same-word delta read; refusals are counted corpus-wide and in the split-drift verses. **Acyclic** (must-not): every ET tree, structural and per-row, reaches its root. **Determinism** ((e)'s fixed order): every verse loaded twice gives the same tree. **Identity**: the raw twin through the chain rebuilds the engine's LDS verse |
| C7 | **restoration verses** Alma 39:11, Ether 1:43: is each v0 restoration's wording in the ET text? Where it is not, is it in the full restored wording (all rows)? If so, the gap is Q1's structural-only scope, as expected (N5). If not, it is a finding |
| C8 | **splice seams** by kind, and every case change (Q3, N3) listed |
| C9 | **staleness**: each verse's source hash equals a recomputation from the current rows, **and** its stored text, map and segments equal the current splice, so a splice rule change forces a rebuild |
| C10 | **leak guard**: the folder must be inside `private/`, resolve under the Dropbox `bom-reader-private` target and outside the repo, and pass `git check-ignore` for every file written (before and after the write); must-refuse plants: a tracked-tree folder and a folder outside `private/`; plus A2's leak check (§9). The build refuses to run otherwise |

**Case, in the splice.** Q3: a displaced verse-initial LDS capital is lowercased unless the LDS parse tags it PROPN or
it is *I*; ET words that now open the verse are capitalized (an insert, and by the same reading a replace). N3: a word
that a delete newly exposes at the verse start is capitalized too (2 Ne 25:17, Mosiah 20:16, Alma 17:30, Alma 30:37). Lengths never change, so `map` stays exact.

## 7. Fan-out

One process per book, 4 at a time, largest first (`et_parse.py build --jobs 4`). Each worker loads Stanza once and
parses its book's texts in one batched call, writes its file to a temporary name and renames it, with C10 before and
after. The driver then runs the corpus-level calibration. No shared state, no tracked file written; a book can be
rebuilt alone (`--book`).

## 8. Risks

- **R1. Parser drift between the ET and LDS wording.** A changed word can change Stanza's tree for the whole sentence,
  and the sentence split can move. The mitigations:
  - NEAR / FAR marking;
  - the fold delta, which makes the ET parse take the engine's value wherever the parser made the same call;
  - A3's "uncorrected" lines.

  No check removes the drift; any adoption packet is read verse by verse.
- **R2. Corrections keyed to LDS ids.** Solved by position-keying (§4). `parse_repair.repair` is not exposed.
  `g._apply_audited` and `seam_sim.apply_a61` are never called on an ET parse.
- **R3. Register** (Q4): inherited; A4 flags the rows that could change it.
- **R4. Splice seams** (Q3, N3): ruled and applied; C8 lists every case change.
- **R5. Wording leaking into the public repo**: no ET wording in the scripts; refs and counts only in evidence; the
  tool labels its ET column; C4 and C10; A2's leak check (§9).
- **R6. A wiki rebuild**: it happened during this work. The wiki re-ran its alignment at 10:37, reclassifying 13 rows:
  a consonant-skeleton match between two real words is no longer "spelling". Structural rows went from 642 to 646
  (Mormon 8:10, 3 Ne 5:22, Hel 14:4, Alma 30:30), and verses from 568 to 571. C9 refused the stale verses and C4 flagged the new ones, so the parse was
  rebuilt. `rows_sha` is recorded in each file.
- **R7. The cache is not raw**: measured by C5, handled by the fold delta (§4).

## 9. Committed versus private, and inertness

| committed (public repo) | private (gitignored `private/`, Dropbox-synced) | never written |
|---|---|---|
| `et_parse.py`, `et_seam.py` (code; the must-find's ET side as a 12-hex hash) | the parse folder: ET text, ET / twin / per-row parses, offset maps, row ids, hashes | v0-cache, v0-cache-conllu, audited-tokens, the a61 overlay |
| this note: counts, verse refs, calibration results, the scan's refs and counts | the calibration record; the scan's candidate list and engine conflicts | v4-assembled, v5-published, `books/`, `sw.js` |
| nothing else | the tool's printed output | any `edition-flags.json` switch |

**A2's leak check is a health check, and that suffices (N4, ruled: no validator arm).** `et_parse.leak_check()`
fails if:

- any tracked path is a .json inside an et-parse folder;
- any tracked file's content names one of that folder's .json files;
- a tracked .py other than the two scripts names the folder or imports either.

It has must-find and must-not plants. It runs as `et_parse.py leak-check`, inside C10 on every build and calibration,
and at the start of every `et_seam.py` run.

**Inertness proof** (the ET layer note's method). `seam_sim.py <out>` was run with the shipped switches: before the
scripts existed and after them (at 685d4c9), and on the merged tree with the two scripts present and moved aside.
§12 has the diffs. `publish_edition.py` runs `seam_sim.py` as a subprocess
(`5-machinery/scripts/publish_edition.py:205`). Neither it nor anything else imports the new modules, and the leak
check's READER arm enforces that.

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

## 11. Rulings, as applied

**On the first draft (atu-method's §7.3 audit):**

| Q | ruling | applied |
|---|---|---|
| Q1 | structural rows only; per-row parses for multi-row verses; `--all-rows` local and unstored | §1, §4, §5.1 |
| Q2 | (a)–(d) as proposed, (d) included, plus A3 | §4, §5.6 |
| Q3 | lowercase a displaced verse-initial capital unless PROPN or *I*; capitalize an opening insert; list each change in C8 | §6 |
| Q4 | inherit the register, plus A4 | §5.7 |
| Q5 | local temp packets may show the ET layout; committed records carry ref, row ids, break positions / counts until Stan approves | §5.8 |
| Q6 | the wiki README names the private junction (line 3) | §2 |
| Q7 | real tag on both columns, holds printed, `--neutral-tag` | §5.3 |

**On the first build (7ed21fe):**

| N | ruling | applied |
|---|---|---|
| N1 | the fold delta, ratified: read only by same form at the same offsets, never by (sentence, id); a form mismatch refused, with a calibration; report the count in the split-drift verses | §4; C6. Count: 0 (§12) |
| (e) | ratified; "latest" in a fixed order (overlay order); every (e) drop counts in C6 and feeds A3 | §4; C6's determinism check |
| N2 | barred = the canon at its current force; the speech-frame bar is a weight (w121 (b)), so review at most; a bar on a ruled decision's break is an engine conflict, listed apart; FW-RBAR-FLOOR bars a one- or two-word side at S-a, other floors soft; review = w60 + `[undecided]` | §5.5. The speech-frame rows are listed as *weighed*, not as review, because review is w60 + `[undecided]` only. That is how Mosiah 2:21 leaves the list, as the ruling says it should. |
| N3 | a word a delete exposes at the verse start is capitalized; listed in C8 | §6 |
| N4 | no validator arm; the health check suffices | §9 |
| N5 | corrected by atu-method: Ether 1:43's gap is Q1's structural-only scope, not a defect. Of its five variants only #5 is structural, and the restoration's wording is #3–#5 together. C7 records it as expected | C7 now checks the full restored wording too, and confirms it |

**Still open:** the 18 split-drift verses (the twin's sentence split differs from v0-cache's), where corrections that
cross a split are dropped under (b) and counted.

## 12. Results (refs and counts only; merged tree, rebuilt parse)

**Build** (`et_parse.py build --jobs 4`): 14 books in 346 s; 571 verses; 708 ET trees (571 structural, plus each single
row of the 62 multi-row verses, 137 rows) and 571 twins; 75,437 tokens. The files are in the private folder only.

**Calibration** (`et_parse.py calibrate`):

| | result |
|---|---|
| C1 join | 75,437 tokens, 0 off their text slice; 0 map stretches off their LDS slice beyond the listed case changes |
| C2a | 0 texts differ |
| C2b | 571 of 571 equal |
| C3 | 2 Ne 5:17: *industrious* (`ccomp`) and *labor* (`conj`) each head a finite clause in the ET parse; the twin keeps both *to* marks; hash checked |
| C4 | exactly the 571 structural verses; 1 Ne 1:2 and the 2,499 verses whose rows are all non-structural are absent |
| C5 | 491 of 571 raw twins differ from v0-cache (the folds, §4) |
| C6 | **Overlays:** fold delta 2,473 = carried 1,951 + dropped 522; audited 2,305 = carried 1,953 + dropped 352; a61 1 = carried 0 + dropped 1. **Dropped by reason** (fold / audited): (d) 388 / 267; (c) 76 / 71; (e) 33 / 0; (b) 25 / 11; entry does not match the LDS parse 0 / 3; the a61 entry on Ether 1:43 steps aside for the audit. **N1:** the planted form mismatch was refused; v0-cache tokens with no twin token at their offsets 0, and a twin token there with another form 0, corpus-wide and in the 18 split-drift verses alike. **Acyclic:** 708 of 708 trees. **Determinism:** 571 of 571. **Identity:** 553 of 571; the 18 others differ only where the sentence split differs |
| C7 | Alma 39:11: the restoration's words are in the ET text. Ether 1:43: they are not in the structural-rows text but are in the full restored wording, as expected under Q1 (N5) |
| C8 | inserts after a word 290, after `,` / `;` 110, after a dash 16, after `.` `?` `!` `:` 7, at the verse start 7, at the verse end 3; deletes leaving a doubled space 39, before punctuation 9, at the verse start 4; replaces at the verse start 4. Case changes 13: 7 displaced verse-initial capitals, 6 lowercased (1 Ne 9:4, 1 Ne 10:3, Alma 37:4, Alma 40:6, 3 Ne 3:12, 3 Ne 7:23) and 1 kept (Ether 1:7, PROPN); 2 opening ET words capitalized (1 Ne 10:3, 1 Ne 19:21); 4 words a delete exposes capitalized (N3: 2 Ne 25:17, Mosiah 20:16, Alma 17:30, Alma 30:37) |
| C9 | 571 of 571 current, and every stored text equals the current splice |
| C10 | the folder resolves to `Dropbox\bom-reader-private\substrate`; check-ignore passes for every file; both must-refuse plants refused; A2 leak check: 2,246 tracked paths, no leak |

**Inertness.** `seam_sim.py` with the shipped switches, run in pairs:

- **At 685d4c9**, before the scripts existed and after the build and scan (twice, the second on the code as first
  committed): `diff -r` empty, run logs identical. Concatenated SHA-256: oral `c9596245…5519`, silent `c6b6565f…f627`.
- **On the merged tree** (0fd5cc8 + this branch), with the two scripts present and with them moved aside, which is
  exactly main's tree: `diff -r` empty for every output file, run logs identical. Oral `e15ac07b…c76e`, silent
  `1fd026fc…387d`.

**The scan** (`et_seam.py --scan`, real tags; A1 / N2 as in §5.5). Of 571 verses, the twin has an ATU problem in 175
(oral) and 174 (silent): unclosed 135 / 136, barred 31 / 31, review 23 / 21. **20 verses are candidates**, the same 20
in both bands:

| verse | twin's problem | rows | flags |
|---|---|---|---|
| 1 Ne 19:23 | unclosed | #1, #2 | row #2 qualifies alone |
| 2 Ne 10:3 | unclosed | #1 | R3: adds a that-stack |
| 2 Ne 25:16 | unclosed | #1, #2 | |
| 2 Ne 25:20 | review (`[undecided]` that-clause on a noun) | #2 | |
| Mosiah 27:30 | barred | #1, #2 | row #2 qualifies alone; R3: #2 adds a that-stack |
| Alma 8:13 | unclosed | #2 | |
| Alma 11:25 | unclosed | #1 | R3: adds an imperative |
| Alma 17:26 | barred (naming verb cut from the name) | #1, #2 | |
| Alma 27:1 | unclosed | #2 | R3: adds a that-stack |
| Alma 30:12 | unclosed | #1 | |
| Alma 43:25 | unclosed | #1, #2 | row #1 qualifies alone |
| Alma 49:27 | review (w60 participle) | #2 | |
| Hel 1:29 | barred (shared object cut from its first verb) | #1 | |
| 3 Ne 3:15 | unclosed | #1 | |
| 3 Ne 16:8 | barred (FW-RBAR-FLOOR) + unclosed | #2 | R3: adds a vocative |
| 4 Ne 1:47 | barred (FW-RBAR-FLOOR) | #1 | |
| Mormon 6:6 | unclosed | #1 | |
| Ether 9:8 | unclosed | #1 | |
| Ether 14:1 | unclosed | #4 | R3: adds an imperative; also an engine conflict (below) |
| Moroni 10:4 | review (w60 participle) | #1 | |

**What N2 changed against the first build's 18.**

- Left: Mosiah 2:21 (its only problem was the speech-frame bar, now weighed), Alma 7:9, Alma 20:24 and Hel 10:9
  (likewise).
- Entered: Mosiah 27:30 and 3 Ne 3:15. Their ET layouts had carried a speech-frame "bar" that disqualified them, and
  their twins keep a real problem.
- Also entered: 4 Ne 1:47, now that FW-RBAR-FLOOR is applied. It had entered and left before on the floor question.

All but Alma 17:26, 3 Ne 3:15, 4 Ne 1:47 and Ether 9:8 carry A3's "uncorrected" lines: corrections dropped in a sentence
whose layouts differ (2 to 14 per verse, both bands together). Each such sentence needs a reading.

**Engine conflicts** (a bar on a break a ruled decision makes; not candidates): 9 verses. 1 Ne 16:22, 1 Ne 19:3,
1 Ne 22:23, Jacob 5:75, Mosiah 4:27, Mosiah 10:5, Alma 44:5, Ether 2:13, Ether 14:1.

A candidate is only an entry to atu-method's gate: m141 still requires the two-lens gate and Stan's approval, verse by
verse. Wording stays local (Q5).
