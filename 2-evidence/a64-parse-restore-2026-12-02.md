# a64–a66: restoring the parse, measured (2026-12-02)

**Rulings:** a64 (a) repair the parse's structure, measured in scratch first. a65 (c) keep a June sentence merge only where the words require it. a66 (a) series follow UD's convention. All ruled by Stan, 2026-12-02. Source of the findings: the lever-2 review, [`lever2-fitness-review-2026-12-02.md`](lever2-fitness-review-2026-12-02.md).

**Tool:** `5-machinery/scripts/parse_restore.py`. It writes a scratch copy only, and is calibrated:
- an untouched verse stays identical;
- a plain merge is undone;
- a merge before a subordinator is kept;
- a planted bad tree is caught by the gate.

Every written sentence passes the gate: one root, no cycle, every head inside its sentence.

## What the restore does

| Action | Count |
|---|---:|
| June sentence merges undone (no subordinator, no speech frame) | 792 boundaries |
| … of which the words required them, but the link could not be repaired (left for a61) | 12 |
| Merges kept (a subordinator, or speech after a frame) | 51 |
| Series members returned to UD's analysis | 450 words |
| Sentence breaks put back where the original parse had them | 3 |
| Verses that fell back wholly to the original parse | 8 |
| Verses whose parse changes | 999 |

In the same change, BOFM-R-WLD's load-time loops (2 Ne 1:12; Mosiah 4:11, 4:24, 4:26) are fixed by a restructure that keeps "I would that …" bound. A first version, which only skipped, stranded "I would" and was replaced. Malformed trees in the loaded parse: 55 → 0 with the full restore.

## The line effect, read blind

With the full restore, 168 verses change their published lines. One blind adjudicator read all 168:

| | improvement | regression | neutral |
|---|---:|---:|---:|
| split (125) | 114 | 9 | 2 |
| join (40) | 1 | 38 | 1 |
| recut (3) | 1 | 1 | 1 |

- **Splits are good.** They come mostly from undoing merges: two sentences no longer share a line.
- **Joins nearly all over-merge, in the reader's judgment.** They fall into three kinds:
  - coordinated verbs ("looked / and beheld", "… / and said unto them:"), joined by the canon's own-subject rule. **a67** asks whether the framework's m39 should govern instead.
  - reason, purpose and *if* clauses joined by Stan's join-defaults (a21–a23, a27). The reader judged these worse for young readers, which is evidence for the w37 sheet; it does not overturn the rulings.
  - a sentence-opening "For" joined back across a stop (2 Ne 27:27, Alma 30:13): a22 and a36 meeting.
- **Seven splits cut grammar:** "did / my brother Laman stir up", "blessed / are ye", "drinketh / damnation", "save it / were", "know not / but that", "who knoweth / but what", plus the stranded "I would" since fixed. The live line engine lacks the grammar bars the w37 simulation now has.

**What this shows.** In about 48 verses the published lines were right for the wrong reason: the line rules leaned on June's contaminated parse edits. With the honest parse, the rules' own gaps show.

## What was written (stage A)

The restored parse is written to `data/parses/v0-cache/` for every verse whose published lines it leaves unchanged: **841 verses**. The other **166** keep the current parse until the rules are fixed (a68). Regenerated from the written parse, the edition is unchanged in every verse. Malformed trees in the loaded live parse: **55 → 4**, and all 4 are in held verses.

Held verses: `5-machinery/scripts/lever2_review/a64-held-for-rules.json`.
