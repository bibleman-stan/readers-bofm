# Validator parse repoint: what changes before the re-baseline (2026-12-05)

**What this is.** The canon validators read a grammar parse to find violations. Until now they read
`data/parses/llm-direct/`, the parse from May, which has since been superseded. This change points them at
`data/parses/v0-cache-conllu/`, the export of the live, corrected parse. The validators' counts change, so the
pre-commit gate's stored counts (`5-machinery/validators/.baseline.json`) have to be reset. That reset needs
Stan's OK, and this page is what he reads before giving it. Ledger class: atu-method
VALIDATOR_READS_STALE_PARSE (a75bb77; the old "a26 repoint"). **Nothing has been re-baselined.**

atu-method has read the first set-diff. It accepted the repoint, the Mormon fix, the fail-loud error,
own_lemma, the noise drops to 0, and BOFM-R07's tighter baseline. It set two conditions, both answered below:
- every XPOS/FEATS branch either derived or named as blind;
- the rises that are violations in the published text listed by verse.

## The steps, in this order

1. **Merge** branch `validator-repoint` into main.
2. **Regenerate the export on main**, with the lemma fix:
   `PYTHONPATH=../atu-method .venv/Scripts/python.exe 5-machinery/scripts/regen_conllu_export.py`.
   Main has the second-pass fold, so the export must be rebuilt there.
3. **Re-run** `py -3 5-machinery/validators/run_all.py` on main.
4. **Only then** do the *after* numbers go to Stan. With his OK, run
   `py -3 5-machinery/validators/run_all.py --update-baseline` on main, then commit the code files listed below.

**Rehearsed in the worktree** (`.claude/worktrees/validator-repoint`, against main d8e4007 = origin/main).

- The merge conflicted in 5 export files only: 1 Nephi, 3 Nephi, Alma, Helaman and Mosiah. Both sides had
  regenerated them.
- They were resolved by taking main's export whole and then regenerating it (step 2). Nothing of main's was
  overwritten. The regeneration changed 0 tokens in UPOS, head or deprel, and 10,001 lemmas in 91 word forms.
- After measuring, the rehearsal merge was **aborted**, not committed. A merge commit in a worktree runs the
  gate, and the worktree's doc-pointer count (55, against 13) is an artifact of the worktree (see note 6).
  The branch therefore still conflicts with main in those 5 export files, and steps 1–2 resolve them the same way.

**Code that waits for the re-baseline** (uncommitted in the worktree; the gate refuses it until then):

- `5-machinery/validators/parsing/line_mapping.py`
- `5-machinery/validators/parsing/derived_feats.py`
- `5-machinery/validators/run_all.py`
- `5-machinery/validators/colometry/validate_ep_01_according_to_ud.py`
- `5-machinery/validators/colometry/validate_rule_27_ud.py`
- `5-machinery/validators/colometry/validate_rule_07_ud.py`
- `5-machinery/validators/colometry/validate_rule_21_ud.py`
- `5-machinery/validators/colometry/validate_rule_29_ud.py`
- `5-machinery/validators/colometry/validate_compound_coord_ud.py`
- `5-machinery/scripts/violation_diff.py`
- `5-machinery/scripts/line_map_coverage.py`
- `5-machinery/scripts/published_defect_lines.py` (it needs the new `violation_diff.py`)

## What changed

- **The repoint.**
  - The default parse is now the export. `BOFM_CONLLU_DIR` still overrides it, and now works on its own.
  - A missing parse file raises `ConlluSourceError`. Before, the validators skipped the book and could pass
    having checked nothing.
  - `run_all` calibrates before any validator runs.
- **Mormon, a bug from before this work.** `book_paths('mormon')` took Words of Mormon's text, so the
  parse-reading validators placed 38 of Mormon's 10,615 tokens. **Mormon was never checked, and the stored
  baseline has no Mormon in it.**
- **Own-word lemmas.** The parser lemmatized the archaic normalizer's stand-in ("wherefore" → `so`, "tarry" → `stay`).
  `archaic_normalize.own_lemma`, derived from the normalizer's own table, gives the word in the text its own
  lemma. Inflection swaps keep the parser's lemma ("saith" → `say`).
  - It does not reach about 290 tokens of past-tense swaps whose base is not in the table: beheld → `see` 128,
    meet → `fit` 46, begat → `father` 42, commenced → `begin` 14, and smaller ones. No validator was traced as
    testing these.
- **Validators read what their rule names.**
  - BOFM-EP-1 reads the **word form** "according". The canon's Scope (l.2381) says "surface-headed". The
    export lemmatizes all 519 as `accord`.
  - BOFM-R27 reads the **form or the lemma** in its four lists (canon l.2061–2112 name word forms).
  - BOFM-R07 reads the **form or the lemma** in `RULE_26_HEAD_LEMMAS` ("better"); this changed no record.
- **Derived finiteness**, for the export's missing XPOS/FEATS: the next section.

## XPOS / FEATS: derived or blind, test by test

The export has no XPOS and no FEATS, because the live parse does not store them. A branch that tests them
would see `_` and never fire.

`5-machinery/validators/parsing/derived_feats.py` derives what those branches ask for from form, UPOS,
deprel and head. It uses the engine's own finiteness test (`bofm_generate._is_finite` and its bare-participle
forms) with two structural corrections:
- an -ed or strong form with its own subject and no auxiliary is a simple past;
- only the leftmost auxiliary carries tense.

A participle is a verb under a `have`/`be` auxiliary, or, with no auxiliary, an -ing/-ed/strong form that is
not a simple past. A validator uses the derivation **only when the token has no XPOS/FEATS**, so llm-direct
is read exactly as before.

**Calibration (m23).** The agreement is measured on llm-direct, the one parse that has XPOS. Its FEATS are
too sparse to serve as the reference: 2,015 of its VBN verbs carry no VerbForm.

```
token_finite: precision 0.911, recall 0.981 against llm-direct (tp 29652, fp 2912, fn 585, tn 23840)
participle: precision 0.953, recall 0.954 against llm-direct (tp 9176, fp 450, fn 447, tn 46916)
clause_finite: precision 0.939, recall 0.988 against llm-direct (tp 28442, fp 1856, fn 356, tn 6439)
must-find: 1nephi 'came' (And it came to pass...) token_finite = True (want True)
must-find: 1nephi 'born' (I, Nephi, having been born of ...) participle = True (want True)
must-not: 1nephi 'born' (I, Nephi, having been born of ...) clause_finite = False (want False)
must-find: 1nephi 'was' (I, Nephi, having been born of ...) token_finite = True (want True)
must-not: 1nephi 'been' (I, Nephi, having been born of ...) token_finite = False (want False)
calibration: PASS
```

`run_all` re-checks the must-finds on the export before every run.

**Per test.** The counts are taken three ways: llm-direct with its real columns, llm-direct with the columns
blanked and no derivation (a blind branch), and llm-direct blanked with the derivation. The last column is the
export with the derivation.

| test | reads | now | llm-direct real / blanked / derived | export |
|---|---|---|---|---:|
| compound_coord_ud `_has_finite_predicate` (l.66–69) | VerbForm=Fin, Tense, Mood=Imp | **derived**: `token_finite` | 7 / 9 / 8 | 7 |
| BOFM-R21 `_has_finite_marker` (3), head (l.125–128) | Mood, VerbForm=Fin | **derived**: `token_finite` | 11 / 9 / 16 (whole validator) | 9 |
| BOFM-R21 `_has_finite_marker` (4), aux child (l.133–140) | Mood, VerbForm, Tense | **derived**: `token_finite` | (same run) | (same) |
| BOFM-R21 `_is_participial_absolute` (l.204) | VerbForm=Part | **derived**: `participle` | (same run) | (same) |
| BOFM-R21 `_matrix_finite_verbs_outside_subtree` (l.235) | VerbForm=Part/Ger | **derived**: `participle` | (same run) | (same) |
| BOFM-R29 orphan-line finite verb (l.190) | XPOS MD/VBZ/VBD/VBP | **derived**: `token_finite` | 183 / 189 / 184 | 182 |
| m4 `_has_finite_verb` (l.187) | Mood | **blind** on the export | 127 / 127 / — | 127 |

- **BOFM-R21 derived (16) reads more than real (11).** The five extra are participial absolutes that
  llm-direct's sparse FEATS never marked:
  - 1 Ne 16:21 "their bows having lost their springs" ("having been afflicted")
  - Alma 4:12 "some lifting themselves up with their pride"
  - Mosiah 15:5 "the Son to the Father, being one God"
  - Mosiah 18:5 "there being near the water a thicket of small trees"
  - 3 Ne 7:12 "he being the king of the band"

  On the export, Alma 4:12 is found only through the derived participle: it has no `having`/`being`
  auxiliary. That is the rule-level must-find.
- **m4 stays blind.** It is retired (a48) and out of the gate, so it enters no baseline. Its Mood branch caught
  nothing that its fallback (a root VERB counts as finite) did not: 127 with the columns, 127 without, 127 on
  the export.

## Rises that are violations in the published text

These are verses where the better parse now sees a violation that is in the published lines. Each is listed
so atu-method can put it on the ledger or the review list. The readings after "Reading:" are mine, to be
judged.

**validate_line_final_ud: 1 → 6.** Five are new. The sixth, Alma 57:33 "…we did / cause that our swords…",
was already counted.

| verse | line | published line, and the next |
|---|---:|---|
| 2 Ne 9:40 | 1534 | "for if ye do," / "ye will revile against the truth;" |
| Mosiah 13:26 | 2008 | "I say unto you, Nay; for if ye had," / "the Lord would not have caused me to come forth" |
| Alma 33:13 | 6323 | "Behold, if ye do," / "ye must believe what Zenos said;" |
| Ether 11:8 | 1614 | "and inasmuch as they did" / "the Lord did have mercy on them." |
| Alma 13:3 | 2398 | "yea, with that holy calling which was prepared with," / "and according to, a preparatory redemption for such." |

Reading: the first four end on an auxiliary that stands for an elided verb ("if ye do [so]"). The parse makes
it the auxiliary of the *next* clause's verb, and the validator reports the line end as a split. That looks
like a parse attachment error across an ellipsis, not a break defect: a parse-audit candidate. Alma 13:3 is
right-node raising: *with* and *according to* share the object that follows. Its line ending is the text's
own construction.

**validate_severed_complement_ud: 3 → 4.** Two new counted violations, one cleared. Its other new records are
review lines (`[R]`), which are not counted.

| | verse | lines | published lines |
|---|---|---:|---|
| new | 1 Ne 4:32 | 589–590 | "even so that if he would hearken unto our words," / "we would spare his life." |
| new | 1 Ne 21:5 | 3254–3255 | "though Israel be not gathered," / "yet shall I be glorious in the eyes of the Lord," |
| cleared | 1 Ne 7:15 | 838–839 | "…the words which I speak unto you, that if ye go" / "ye will also perish;" |

**validate_rule_26_ud: 0 → 1.**

| verse | lines | published lines |
|---|---:|---|
| Alma 57:26 | 10771–10772 | "And now, their preservation was astonishing to our whole army," / "yea, that they should be spared" |

## Samples: are the new BOFM-R05 and polysyndetic records defects or reach?

These are 10 each, spread evenly over the new-only sets (BOFM-R05: 111 new records; polysyndetic: 52), with
the published lines each record names.

**BOFM-R05** (an *or* coordination whose two sides sit on different lines):

| verse | lines | published lines |
|---|---|---|
| 1 Ne 11:25 | 1375–1376 | "…which led to the fountain of living waters," / "or to the tree of life;" |
| 2 Ne 28:31 | 4079, 4081 | "Cursed is he that putteth his trust in man," … "or shall hearken unto the precepts of men," |
| Jarom 1:14 | 95–96 | "…according to the writings of the kings," / "or those which they caused to be written." |
| Mosiah 15:11 | 2204–2205 | "I say unto you, that these are his seed," / "or they are the heirs of the kingdom of God." |
| Alma 17:20 | 3160, 3162 | "…to the pleasure of the king to slay them," … "or to cast them into prison," |
| Alma 34:5 | 6410–6411 | "…whether the word be in the Son of God," / "or whether there shall be no Christ." |
| Alma 41:12 | 7579, 7581 | "…to take a thing of a natural state" … "or to place it in a state opposite to its nature?" |
| Alma 49:7 | 9038–9039 | "…to subject their brethren to the yoke of bondage," / "or slay and massacre them according to their pleasure." |
| Alma 63:15 | 11851–11852 | "…to war against the people of Moronihah," / "or against the army of Moronihah, in the which…" |
| 3 Ne 6:20 | 888–889 | "…the redemption which the Lord would make for his people," / "or in other words, the resurrection of Christ;" |

**Polysyndetic verb chains:**

| verse | line | published line | record |
|---|---:|---|---|
| 1 Ne 5:21 | 725 | "And we had obtained the records which the Lord had commanded us, and searched them" | split before *searched* |
| Jacob 5:49 | 831 | "Let us go to and hew down the trees of the vineyard" | split before *hew* |
| Mosiah 18:12 | 2587, 2589 | "…Alma took Helam," … "and went and stood forth in the water," | split before *stood* |
| Alma 32:19 | 6081 | "…than he that only believeth, or only hath cause to believe," | split before *hath* |
| Ether 8:16 | 1096, 1098 | "…to help such as sought power" … "and to murder, and to plunder, and to lie," | split before *plunder* |
| 2 Ne 6:12 | 1020 | "…if it so be that they shall repent and fight not against Zion," | heterogeneous-aux chain |
| Alma 62:7 | 11518 | "…Moroni and Pahoran went down with their armies into the land of Zarahemla," | heterogeneous-aux chain |
| 3 Ne 16:10 | 2396 | "At that day when the Gentiles shall sin against my gospel," | heterogeneous-aux chain |
| 3 Ne 30:2 | 4330 | "Turn, all ye Gentiles, from your wicked ways;" | heterogeneous-aux chain |
| Moroni 7:45 | 405 | "And charity suffereth long, and is kind, and envieth not, and is not puffed up," | heterogeneous-aux chain |

Reading: most BOFM-R05 records are *or*-alternatives that the edition sets on their own lines, which the canon
would call reach rather than defects. Mosiah 18:12 is on Stan's test passage. The full new lists are in
`2-evidence/validator-repoint-2026-12-05/rehearsal/setdiff_parse_lemma.json`.

## Notes

1. **Drops to 0 are noise removed.** BOFM-R23, BOFM-R16 and BOFM-R18 were llm-direct line-map artifacts,
   with words "split" 37 to 931 lines apart.
2. **BOFM-R27's rise is reach.** The export marks `insomuch` as `SCONJ mark` 176 times (llm-direct: 28). It
   finds 177 sites instead of 119.
3. **The Mormon fix raises counts on its own:** *before* 1,510 → *new code, llm-direct* 1,638, which also
   includes BOFM-EP-1 reading the form.
4. **"unto" is no longer lemma `to`.** BOFM-R29 rightly drops `unto` + gerund sites.
5. **BOFM-EP-1** finds 88 sites on the export. Matched by verse and noun phrase against the old 52: 43 in both,
   45 new, 9 only in the old list (`2-evidence/validator-repoint-2026-12-05/ep01_diff.txt`).
6. **Doc pointers.** main reads 13, from main's own run (`2-evidence/validator-repoint-2026-12-05/rehearsal/run_all_before.txt`). The worktree reads
   55, from sibling `../../atu-method` paths and local files that exist only in the main checkout. Nothing
   here adds a miss on main.

## The numbers main will show, and what Stan's OK covers

From the rehearsal, with doc-pointers taken at main's 13 (the worktree's 55 is its artifact), main will
show **1,619** after step 3. The stored baseline totals 1,753.

**Rises (11 validators):**

| validator | stored | new | |
|---|---:|---:|---|
| BOFM-EP-1 | 52 | 88 | the detector working again |
| BOFM-R05 | 181 | 213 | sample above |
| BOFM-R27 | 52 | 79 | reach |
| polysyndetic | 131 | 151 | sample above |
| BOFM-R10 | 34 | 39 | |
| BOFM-R19 | 73 | 78 | |
| line-final | 1 | 6 | listed above |
| BOFM-R17 | 52 | 55 | |
| BOFM-R29 | 180 | 182 | |
| BOFM-R26 | 0 | 1 | listed above |
| severed-complement | 3 | 4 | listed above |

**Falls that tighten:**

| validator | stored | new |
|---|---:|---:|
| BOFM-R07 | 348 | 114 |
| BOFM-R20 | 48 | 37 |
| frame-predication (UD) | 12 | 7 |
| BOFM-R07-inf | 56 | 51 |
| BOFM-R21 | 11 | 9 |
| BOFM-R28 | 9 | 6 |
| BOFM-R06 | 35 | 34 |
| BOFM-R16 | 1 | 0 |
| BOFM-R18 | 1 | 0 |
| BOFM-R23 | 1 | 0 |
| frame-predication (regex) | 180 | 176 |
| BOFM-R10-do | 5 | 3 |
| severed-complement (regex) | 83 | 82 |

**Unchanged:** the rest.

**Named, not hidden:** the m4 Mood branch is blind (retired; no baseline entry). The about 290 past-tense
lemmas own_lemma does not reach are listed above.

## Reproduce

From the repo root, with `PYTHONIOENCODING=utf-8` and the gitignored `data/text-files/v0-bofm-original/` present:

```
PYTHONPATH=../atu-method .venv/Scripts/python.exe 5-machinery/scripts/regen_conllu_export.py
py -3 5-machinery/scripts/export_own_lemma_check.py <copy of the previous export>
py -3 5-machinery/validators/parsing/derived_feats.py                                  # derivation calibration
py -3 5-machinery/validators/run_all.py                                                # after
BOFM_CONLLU_DIR=data/parses/llm-direct py -3 5-machinery/validators/run_all.py         # new code, old parse
py -3 5-machinery/scripts/violation_diff.py --candidate data/text-files/v5-published \
   --conllu-dir data/parses/llm-direct --candidate-conllu-dir data/parses/v0-cache-conllu \
   --out <dir>/setdiff_parse_lemma.md --json <dir>/setdiff_parse_lemma.json
py -3 5-machinery/scripts/validator_repoint_report.py <dir>                            # the tables below
py -3 5-machinery/scripts/published_defect_lines.py <dir>/setdiff_parse_lemma.json validate_line_final_ud.py
py -3 5-machinery/scripts/published_defect_lines.py <dir>/setdiff_parse_lemma.json validate_rule_05_ud.py --sample 10
```

The raw outputs of this rehearsal are in `2-evidence/validator-repoint-2026-12-05/rehearsal/`. A violation_diff
*record* is any line a validator prints for one site, including review lines, so a record total can exceed
the count.

## Counts per validator

*before* = main's own code (llm-direct; Mormon read against Words of Mormon's text). *new code, llm-direct* = this branch's code on the old parse: Mormon fixed, BOFM-EP-1 / BOFM-R27 / BOFM-R07 reading word forms (the derived finiteness never runs here: llm-direct carries XPOS). *after* = this branch's code on the export with own-word lemmas and derived finiteness: what main will show. *baseline* = .baseline.json, which the hook compares *after* to.

| validator | reads parse | before | new code, llm-direct | after | baseline | after − baseline |
|---|:-:|---:|---:|---:|---:|---:|
| validate_canon_retirement_residue.py |  | 0 | 0 | 0 | 0 | +0 |
| validate_compound_coord.py |  | 52 | 52 | 52 | 52 | +0 |
| validate_compound_coord_ud.py | yes | 7 | 7 | 7 | 7 | +0 |
| validate_doc_pointers.py |  | 13 | 55 | 55 | 13 | +42 **▲** |
| validate_ep_01_according_to_ud.py | yes | 52 | 77 | 88 | 52 | +36 **▲** |
| validate_frame_predication_merges.py |  | 176 | 176 | 176 | 180 | -4 |
| validate_frame_predication_merges_ud.py | yes | 12 | 12 | 7 | 12 | -5 |
| validate_participial_phrases.py |  | 0 | 0 | 0 | 0 | +0 |
| validate_polysyndetic_verb_chain_ud.py | yes | 129 | 131 | 151 | 131 | +20 **▲** |
| validate_rule_01_ud.py | yes | 0 | 0 | 0 | 0 | +0 |
| validate_rule_05_ud.py | yes | 181 | 187 | 213 | 181 | +32 **▲** |
| validate_rule_06_ud.py | yes | 35 | 38 | 34 | 35 | -1 |
| validate_rule_07_inf_merge_ud.py | yes | 52 | 60 | 51 | 56 | -5 |
| validate_rule_07_ud.py | yes | 127 | 131 | 114 | 348 | -234 |
| validate_rule_10_ud.py | yes | 31 | 36 | 39 | 34 | +5 **▲** |
| validate_rule_10_verb_do_split.py |  | 3 | 3 | 3 | 5 | -2 |
| validate_rule_15_vocative.py |  | 14 | 14 | 14 | 14 | +0 |
| validate_rule_16_aictp_dangling_that.py |  | 0 | 0 | 0 | 0 | +0 |
| validate_rule_16_ud.py | yes | 1 | 1 | 0 | 1 | -1 |
| validate_rule_17_complement_integrity.py |  | 12 | 12 | 12 | 12 | +0 |
| validate_rule_17_ud.py | yes | 52 | 56 | 55 | 52 | +3 **▲** |
| validate_rule_18_fixed_idioms.py |  | 0 | 0 | 0 | 0 | +0 |
| validate_rule_18_ud.py | yes | 1 | 1 | 0 | 1 | -1 |
| validate_rule_18a_patriarch_triad.py |  | 4 | 4 | 4 | 4 | +0 |
| validate_rule_19_ud.py | yes | 73 | 74 | 78 | 73 | +5 **▲** |
| validate_rule_21_ud.py | yes | 11 | 11 | 9 | 11 | -2 |
| validate_rule_23_date_colophon.py |  | 0 | 0 | 0 | 0 | +0 |
| validate_rule_23_ud.py | yes | 1 | 7 | 0 | 1 | -1 |
| validate_rule_26_ud.py | yes | 0 | 0 | 1 | 0 | +1 **▲** |
| validate_rule_27_insomuch_that.py |  | 81 | 81 | 81 | 81 | +0 |
| validate_rule_27_ud.py | yes | 52 | 54 | 79 | 52 | +27 **▲** |
| validate_rule_28_speech_act_after_frame.py |  | 0 | 0 | 0 | 0 | +0 |
| validate_rule_28_ud.py | yes | 9 | 9 | 6 | 9 | -3 |
| validate_rule_29_ud.py | yes | 179 | 183 | 182 | 180 | +2 **▲** |
| validate_severed_complement.py |  | 82 | 82 | 82 | 83 | -1 |
| validate_severed_complement_ud.py | yes | 3 | 3 | 4 | 3 | +1 **▲** |
| validate_text_integrity.py |  | 0 | 0 | 0 | 0 | +0 |
| validate_line_final_tokens.py |  | 3 | 3 | 3 | 3 | +0 |
| validate_line_final_ud.py | yes | 1 | 1 | 6 | 1 | +5 **▲** |
| validate_rule_12_compound_verb.py |  | 18 | 18 | 18 | 18 | +0 |
| validate_rule_20_ud.py | yes | 43 | 59 | 37 | 48 | -11 |
| **total** | | 1510 | 1638 | 1661 | 1753 | -92 |

Cross-check violation_diff vs run_all (same code, parse and text): all equal.

## Books scanned and books skipped (llm-direct -> export)

| validator | scanned llm-direct | scanned export | skips llm-direct | skips export |
|---|---:|---:|---:|---:|
| validate_compound_coord_ud.py | 15 | 15 | 0 | 0 |
| validate_ep_01_according_to_ud.py | 15 | 15 | 0 | 0 |
| validate_frame_predication_merges_ud.py | 15 | 15 | 0 | 0 |
| validate_line_final_ud.py | 15 | 15 | 0 | 0 |
| validate_polysyndetic_verb_chain_ud.py | 15 | 15 | 0 | 0 |
| validate_rule_01_ud.py | 15 | 15 | 0 | 0 |
| validate_rule_05_ud.py | 15 | 15 | 0 | 0 |
| validate_rule_06_ud.py | 15 | 15 | 0 | 0 |
| validate_rule_07_inf_merge_ud.py | 15 | 15 | 0 | 0 |
| validate_rule_07_ud.py | 15 | 15 | 0 | 0 |
| validate_rule_10_ud.py | 15 | 15 | 0 | 0 |
| validate_rule_16_ud.py | 15 | 15 | 0 | 0 |
| validate_rule_17_ud.py | 15 | 15 | 0 | 0 |
| validate_rule_18_ud.py | 15 | 15 | 0 | 0 |
| validate_rule_19_ud.py | 15 | 15 | 0 | 0 |
| validate_rule_20_ud.py | 15 | 15 | 0 | 0 |
| validate_rule_21_ud.py | 15 | 15 | 0 | 0 |
| validate_rule_23_ud.py | 15 | 15 | 0 | 0 |
| validate_rule_26_ud.py | 15 | 15 | 0 | 0 |
| validate_rule_27_ud.py | 15 | 15 | 0 | 0 |
| validate_rule_28_ud.py | 15 | 15 | 0 | 0 |
| validate_rule_29_ud.py | 15 | 15 | 0 | 0 |
| validate_severed_complement_ud.py | 15 | 15 | 0 | 0 |

## Per-violation set-diff, llm-direct -> export (same code, same published text)

*new* = only on the export, *cleared* = only on llm-direct; identity = the validator's record with line numbers and parse sentence numbers replaced by verse references.

| validator | count llm-direct | count export | records llm-direct | records export | new | cleared |
|---|---:|---:|---:|---:|---:|---:|
| validate_compound_coord_ud.py | 7 | 7 | 42 | 38 | 11 | 15 |
| validate_ep_01_according_to_ud.py | 77 | 88 | 77 | 88 | 43 | 32 |
| validate_frame_predication_merges_ud.py | 12 | 7 | 47 | 88 | 69 | 28 |
| validate_line_final_ud.py | 1 | 6 | 1 | 6 | 5 | 0 |
| validate_polysyndetic_verb_chain_ud.py | 131 | 151 | 192 | 213 | 52 | 31 |
| validate_rule_01_ud.py | 0 | 0 | 3 | 0 | 0 | 3 |
| validate_rule_05_ud.py | 187 | 213 | 187 | 213 | 111 | 85 |
| validate_rule_06_ud.py | 38 | 34 | 38 | 34 | 20 | 24 |
| validate_rule_07_inf_merge_ud.py | 60 | 51 | 43 | 44 | 8 | 7 |
| validate_rule_07_ud.py | 131 | 114 | 131 | 114 | 34 | 51 |
| validate_rule_10_ud.py | 36 | 39 | 36 | 39 | 11 | 8 |
| validate_rule_16_ud.py | 1 | 0 | 2 | 0 | 0 | 2 |
| validate_rule_17_ud.py | 56 | 55 | 56 | 55 | 20 | 21 |
| validate_rule_18_ud.py | 1 | 0 | 1 | 0 | 0 | 1 |
| validate_rule_19_ud.py | 74 | 78 | 3000 | 3151 | 378 | 227 |
| validate_rule_20_ud.py | 59 | 37 | 59 | 37 | 10 | 32 |
| validate_rule_21_ud.py | 11 | 9 | 11 | 9 | 5 | 7 |
| validate_rule_23_ud.py | 7 | 0 | 7 | 0 | 0 | 7 |
| validate_rule_26_ud.py | 0 | 1 | 0 | 1 | 1 | 0 |
| validate_rule_27_ud.py | 54 | 79 | 119 | 177 | 65 | 7 |
| validate_rule_28_ud.py | 9 | 6 | 90 | 41 | 12 | 61 |
| validate_rule_29_ud.py | 183 | 182 | 132 | 129 | 23 | 26 |
| validate_severed_complement_ud.py | 3 | 4 | 72 | 81 | 37 | 28 |

Control: validators that read no parse show 0 new / 0 cleared: yes, all.
Runs that errored: none.

## Examples per validator (first 4 new, first 4 cleared)

**validate_compound_coord_ud.py** — 11 new, 15 cleared

- \+ `[1nephi] @1nephi 15:28 head='tree' conj='saints' (over-length-cap (130>85))`
- \+ `[1nephi] @1nephi 22:3 head='face' conj='nations' (over-length-cap (135>85))`
- \+ `[1nephi] @1nephi 4:21 head='garments' conj='sword' gov='beheld'(see) -> 1nephi 4:21`
- \+ `[2nephi] @2nephi 9:39 head='awfulness' conj='awfulness' (over-length-cap (159>85))`
- − `[1nephi] @1nephi 13:38 head='remnant' conj='book' (over-length-cap (164>85))`
- − `[1nephi] @1nephi 14:1 head='word' conj='power' (over-length-cap (177>85))`
- − `[1nephi] @1nephi 14:21 head='remainder' conj='things' (over-length-cap (104>85))`
- − `[2nephi] @2nephi 30:5 head='knowledge' conj='the' (over-length-cap (148>85))`

**validate_ep_01_according_to_ud.py** — 43 new, 32 cleared

- \+ `[1nephi] @1nephi 13:29 matrix='plain' (lemma=plain) / NP='plainness' (lemma=plainness) [MANNER-indicator: merge-likely-correct]`
- \+ `[1nephi] @1nephi 14:26 matrix='sealed' (lemma=seal) / NP='truth' (lemma=truth) [ambiguous: discourse-context-needed]`
- \+ `[1nephi] @1nephi 14:7 matrix='work' (lemma=work) / NP='captivity' (lemma=captivity) [ambiguous: discourse-context-needed]`
- \+ `[1nephi] @1nephi 16:28 matrix='work' (lemma=work) / NP='faith' (lemma=faith) [SOURCE-indicator: split-likely-correct]`
- − `[1nephi] @1nephi 13:29 matrix='were' (lemma=be) / NP='plainness' (lemma=plainness) [MANNER-indicator: merge-likely-correct]`
- − `[1nephi] @1nephi 14:26 matrix='come' (lemma=come) / NP='truth' (lemma=truth) [ambiguous: discourse-context-needed]`
- − `[1nephi] @1nephi 14:7 matrix='brought' (lemma=bring) / NP='captivity' (lemma=captivity) [ambiguous: discourse-context-needed]`
- − `[2nephi] @2nephi 14:5 matrix='prepared' (lemma=prepare) / NP='that' (lemma=that) [ambiguous: discourse-context-needed]`

**validate_frame_predication_merges_ud.py** — 69 new, 28 cleared

- \+ `[1nephi] @1nephi 21:20 pat=A-advcl mark='after' frame- matrix- matrix='say'`
- \+ `[2nephi] @2nephi 32:4 pat=A-advcl mark='if' frame- matrix- matrix='ask'`
- \+ `[R] [1nephi] @1nephi 10:11 pat=A-advcl mark='after' frame- matrix- matrix='rise'`
- \+ `[R] [1nephi] @1nephi 10:3 pat=A-advcl mark='after' frame- matrix- matrix='return'`
- − `[2nephi] @2nephi 9:28 pat=A-advcl mark='when' frame- matrix- matrix='think'`
- − `[R] [2nephi] @2nephi 1:10 pat=A-advcl mark='when' frame- matrix- matrix='rest'`
- − `[R] [2nephi] @2nephi 30:3 pat=A-advcl mark='after' frame- matrix- matrix='be'`
- − `[R] [2nephi] @2nephi 31:20 pat=A-advcl mark='if' frame- matrix- matrix='have'`

**validate_line_final_ud.py** — 5 new, 0 cleared

- \+ `[2nephi] : line-final AUX 'do' (head VERB`
- \+ `[alma] : line-final ADP 'with' (head 'redemption'`
- \+ `[alma] : line-final AUX 'do' (head VERB`
- \+ `[ether] : line-final AUX 'did' (head VERB`

**validate_polysyndetic_verb_chain_ud.py** — 52 new, 31 cleared

- \+ `[1nephi] @1nephi 5:21 head='obtained' + chain [searched + found] — shared ; split before 'searched'`
- \+ `[2nephi] @2nephi 15:29 head='roar' + chain [lay + carry] — shared ; split before 'lay'`
- \+ `[2nephi] @2nephi 1:14 head='Awake' + chain [arise + hear] — shared ; split before 'arise'`
- \+ `[2nephi] @2nephi 24:21 head='rise' + chain [possess + fill] — shared ; split before 'possess'`
- − `[2nephi] @2nephi 13:26 head='lament' + chain [mourn + sit] — shared ; split before 'mourn'`
- − `[2nephi] @2nephi 1:21 head='arise' + chain [be + be] — shared ; split before 'be'`
- − `[2nephi] @2nephi 6:1 head='called' + chain [ordained + consecrated] — shared ; split before 'ordained'`
- − `[2nephi] @2nephi 6:14 head='repent' + chain [fight + unite] — heterogeneous-aux-chain`

**validate_rule_01_ud.py** — 0 new, 3 cleared

- − `[SKIP line_map artifact] sent=213 span range=252: And it came to pass that we began to prosper exceedingly, an`
- − `[SKIP line_map artifact] sent=238 span range=29: Wherefore, I, Nephi, to be obedient to the commandments of t`
- − `[SKIP line_map artifact] sent=87 span range=157: And I would that I could persuade all ye ends of the earth t`

**validate_rule_05_ud.py** — 111 new, 85 cleared

- \+ `[1nephi] @1nephi 11:25 'fountain' (NOUN, sz=22) OR 'tree' (NOUN, sz=6) -> 1nephi 11:25`
- \+ `[1nephi] @1nephi 14:7 'convincing' (NOUN, sz=44) OR 'deliverance' (NOUN, sz=33) -> 1nephi 14:7`
- \+ `[1nephi] @1nephi 14:7 'hand' (NOUN, sz=9) OR 'other' (ADJ, sz=4) -> 1nephi 14:7`
- \+ `[1nephi] @1nephi 15:20 'Jews' (PROPN, sz=9) OR 'house' (NOUN, sz=6) -> 1nephi 15:20`
- − `[1nephi] @1nephi 14:7 'convincing' (NOUN, sz=65) OR 'deliverance' (NOUN, sz=45) -> 1nephi 14:7`
- − `[1nephi] @1nephi 14:7 'hand' (NOUN, sz=8) OR 'other' (ADJ, sz=4) -> 1nephi 14:7`
- − `[1nephi] @1nephi 15:20 'Jews' (PROPN, sz=8) OR 'house' (NOUN, sz=6) -> 1nephi 15:20`
- − `[1nephi] @1nephi 15:35 'dwell' (VERB, sz=16) OR 'out' (ADP, sz=14) -> 1nephi 15:35`

**validate_rule_06_ud.py** — 20 new, 24 cleared

- \+ `[2nephi] @2nephi 1:26 matrix='murmured' (lemma=complain) — 'because' on same line (combined~18 words)`
- \+ `[2nephi] @2nephi 29:9 matrix='suppose' (lemma=suppose) — combined~48 words [r17-ccomp-precedence]`
- \+ `[2nephi] @2nephi 7:2 matrix='stink' (lemma=stink) — 'because' on same line (combined~14 words)`
- \+ `[3nephi] @3nephi 28:3 matrix='Blessed' (lemma=bless) — 'because' on same line (combined~42 words)`
- − `[2nephi] @2nephi 1:26 matrix='murmured' (lemma=murmur) — 'because' on same line (combined~18 words)`
- − `[2nephi] @2nephi 29:9 matrix='need' (lemma=need) — combined~48 words [fronted-because-needs-break-after]`
- − `[2nephi] @2nephi 32:4 matrix='be' (lemma=be) — 'because' on same line (combined~47 words)`
- − `[2nephi] @2nephi 7:2 matrix='make' (lemma=make) — 'because' on same line (combined~29 words)`

**validate_rule_07_inf_merge_ud.py** — 8 new, 7 cleared

- \+ `[2nephi] @2nephi 5:31 'went' (lemma=go, advcl) ->`
- \+ `[3nephi] @3nephi 27:14 'lifted' (lemma=lift, advcl) ->`
- \+ `[alma] @alma 17:8 'go' (lemma=go, advcl) ->`
- \+ `[alma] @alma 25:13 'came' (lemma=come, advcl) ->`
- − `[3nephi] @3nephi 17:4 'go' (lemma=go, advcl) ->`
- − `[alma] @alma 25:13 'came' (lemma=come, xcomp) ->`
- − `[alma] @alma 45:18 'departed' (lemma=depart, advcl) ->`
- − `[alma] @alma 46:31 'marched' (lemma=march, advcl) ->`

**validate_rule_07_ud.py** — 34 new, 51 cleared

- \+ `[1nephi] @1nephi 17:55 matrix='honor' (lemma=honor) + that may long`
- \+ `[1nephi] @1nephi 21:6 matrix='give' (lemma=give) + that mayest salvation`
- \+ `[2nephi] @2nephi 20:19 matrix='few' (lemma=few) + that may write`
- \+ `[2nephi] @2nephi 28:3 matrix='built' (lemma=build) + that shall say`
- − `[1nephi] @1nephi 11:7 matrix='given' (lemma=give) + that shalt behold`
- − `[1nephi] @1nephi 16:5 matrix='had' (lemma=have) + that would walk`
- − `[1nephi] @1nephi 17:55 matrix='honor' (lemma=honor) + that may be`
- − `[1nephi] @1nephi 18:5 matrix='came' (lemma=come) + that should arise`

**validate_rule_10_ud.py** — 11 new, 8 cleared

- \+ `[2nephi] @2nephi 5:21 VERB 'come' -> obj 'cursing'`
- \+ `[alma] @alma 20:23 VERB 'grant' -> obj 'whatsoever'`
- \+ `[ether] @ether 1:43 VERB 'raise' -> obj 'nation'`
- \+ `[ether] @ether 3:4 VERB 'do' -> obj 'whatsoever'`
- − `[1nephi] @1nephi 16:26 VERB 'Look' -> obj 'things'`
- − `[3nephi] @3nephi 5:1 VERB 'doubt' -> obj 'words'`
- − `[alma] @alma 18:20 VERB 'slew' -> obj 'arms'`
- − `[alma] @alma 49:19 VERB 'destroy' -> obj 'such'`

**validate_rule_16_ud.py** — 0 new, 2 cleared

- − `[VIOLATION] @sent?213 pass+that : And it came to pass that we began to prosper exceedingly, and to multi`
- − `sent=213`

**validate_rule_17_ud.py** — 20 new, 21 cleared

- \+ `[1nephi] @1nephi 15:14 'know' (lemma=know) -> mark`
- \+ `[3nephi] @3nephi 16:14 'suffer' (lemma=suffer) -> mark`
- \+ `[3nephi] @3nephi 16:15 'suffer' (lemma=suffer) -> mark`
- \+ `[3nephi] @3nephi 16:16 'commanded' (lemma=command) -> mark`
- − `[2nephi] @2nephi 5:21 'cause' (lemma=cause) -> mark`
- − `[3nephi] @3nephi 14:11 'know' (lemma=know) -> mark`
- − `[3nephi] @3nephi 14:5 'see' (lemma=see) -> mark`
- − `[3nephi] @3nephi 19:16 'commanded' (lemma=command) -> mark`

**validate_rule_18_ud.py** — 0 new, 1 cleared

- − `[R] [alma] @alma 61:18 (gap=45) surface: 'put an end to'`

**validate_rule_19_ud.py** — 378 new, 227 cleared

- \+ `[1nephi] @1nephi 10:11`
- \+ `[1nephi] @1nephi 10:17`
- \+ `[1nephi] @1nephi 10:4`
- \+ `[1nephi] @1nephi 11:25`
- − `[1nephi] @1nephi 13:23`
- − `[1nephi] @1nephi 13:32`
- − `[1nephi] @1nephi 18:1`
- − `[1nephi] @1nephi 18:9`

**validate_rule_20_ud.py** — 10 new, 32 cleared

- \+ `[1nephi] toks= 5 upos=[PROPN CCONJ PROPN CCONJ PROPN]`
- \+ `[2nephi] toks= 4 upos=[NOUN ADP DET NOUN]`
- \+ `[2nephi] toks= 6 upos=[NOUN ADP DET ADJ ADP NOUN]`
- \+ `[2nephi] toks= 7 upos=[PRON DET ADJ PROPN ADP DET PROPN]`
- − `[1nephi] toks= 5 upos=[NOUN CCONJ ADP DET ADJ]`
- − `[1nephi] toks= 6 upos=[PROPN PROPN CCONJ PROPN CCONJ PROPN]`
- − `[1nephi] toks=19 upos=[PRON ADP PRON NOUN ADP ADP PRON NOUN]`
- − `[2nephi] toks= 4 upos=[COP PRON DET PRON]`

**validate_rule_21_ud.py** — 5 new, 7 cleared

- \+ `[1nephi] @1nephi 16:21 nsubj='?' + part='afflicted' (deprel=advcl)`
- \+ `[alma] @alma 16:1 nsubj='peace' + part='been' (deprel=advcl)`
- \+ `[alma] @alma 1:1 nsubj='king' + part='gone' (deprel=advcl)`
- \+ `[alma] @alma 4:12 nsubj='some' + part='lifting' (deprel=advcl)`
- − `[alma] @alma 15:16 nsubj='Amulek' + part='forsaken' (deprel=advcl)`
- − `[alma] @alma 1:1 nsubj='Mosiah' + part='gone' (deprel=advcl)`
- − `[alma] @alma 3:22 nsubj='?' + part='afflicted' (deprel=advcl)`
- − `[alma] @alma 63:5 nsubj='he' + part='being' (deprel=parataxis)`

**validate_rule_23_ud.py** — 0 new, 7 cleared

- − `[R] [helaman] @helaman 3:3 (gap=78) surface: 'in the forty and sixth year'`
- − `[R] [mormon] @mormon 1:14 (gap=929) surface: 'in the forty and sixth year of the reign of the judges'`
- − `[R] [mormon] @mormon 2:18 (gap=176) surface: 'in the three hundred and sixty and third year'`
- − `[R] [mormon] @mormon 2:21 (gap=249) surface: 'in the three hundred and sixty and fifth year'`

**validate_rule_26_ud.py** — 1 new, 0 cleared

- \+ `[alma] @alma 57:26`

**validate_rule_27_ud.py** — 65 new, 7 cleared

- \+ `[1nephi] @1nephi 13:34 state=SPLIT`
- \+ `[1nephi] @1nephi 16:21 state=SPLIT`
- \+ `[1nephi] @1nephi 16:25 state=SPLIT`
- \+ `[1nephi] @1nephi 16:31 state=SPLIT`
- − `[1nephi] @1nephi 5:21 state=SPLIT`
- − `[3nephi] @3nephi 5:22 state=SPLIT`
- − `[3nephi] @3nephi 5:4 state=SPLIT`
- − `[ether] @ether 13:23 state=SPLIT`

**validate_rule_28_ud.py** — 12 new, 61 cleared

- \+ `[1nephi] @1nephi 13:34`
- \+ `[1nephi] @1nephi 13:34`
- \+ `[1nephi] @1nephi 16:1`
- \+ `[2nephi] @2nephi 1:1`
- − `[1nephi] @1nephi 10:11`
- − `[1nephi] @1nephi 11:6`
- − `[1nephi] @1nephi 11:9`
- − `[1nephi] @1nephi 14:8`

**validate_rule_29_ud.py** — 23 new, 26 cleared

- \+ `[1nephi] @1nephi 21:5 gov='formed' (lemma=form, VERB) / to-bring`
- \+ `[2nephi] @2nephi 2:10 gov='opposition' (lemma=opposition, NOUN) / to-answer`
- \+ `[2nephi] @2nephi 2:29 gov='giveth' (lemma=give, VERB) / to-bring`
- \+ `[3nephi] @3nephi 6:15 gov='stirring' (lemma=stir, NOUN) / to-do`
- − `[1nephi] @1nephi 15:33 gov='stand' (lemma=stand, VERB) / to-judged`
- − `[1nephi] @1nephi 21:5 gov='be' (lemma=be, VERB) / to-bring`
- − `[2nephi] @2nephi 10:23 gov='act' (lemma=act, VERB) / to-choose`
- − `[2nephi] @2nephi 2:10 gov='is' (lemma=be, VERB) / to-answer`

**validate_severed_complement_ud.py** — 37 new, 28 cleared

- \+ `[1nephi] @1nephi 21:5 gov='saith'(say) mark='though' frame- ccomp-`
- \+ `[1nephi] @1nephi 4:32 gov='spake'(speak) mark='if' frame- ccomp-`
- \+ `[R] [1nephi] @1nephi 12:23 gov='beheld'(see) mark='after' frame- ccomp-`
- \+ `[R] [1nephi] @1nephi 14:5 gov='beheld'(see) mark='if' frame- ccomp-`
- − `[1nephi] @1nephi 7:15 gov='speak'(speak) mark='if' frame- ccomp-`
- − `[R] [1nephi] @1nephi 4:14 gov='saying'(say) mark='as' frame- ccomp-`
- − `[R] [3nephi] @3nephi 28:3 gov='said'(say) mark='after' frame- ccomp-`
- − `[R] [3nephi] @3nephi 29:1 gov='say'(say) mark='when' frame- ccomp-`

