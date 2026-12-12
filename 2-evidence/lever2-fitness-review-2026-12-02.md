# Lever-2 fitness review — 2026-12-02

**Status.** Stage 1 (Fable reviewer) and Stage 2 (hostile Opus check, appended at the end) are both
complete. Where Stage 2 marked a claim WRONG, the correction is shown next to the original claim,
and the original wording is kept. The scripts behind every count are in
`5-machinery/scripts/lever2_review/` (`stage1/`, `hostile/`); their caches stayed in the session
scratchpad. The decisions this review raises are readers-bofm a64–a66.

**Corrections from the hostile check (2026-12-02).**
- **Claim 20, WRONG (cause).** The 3 Ne 27:14 line "…upon the cross; and after" is not caused by the
  BDD edit relabelling "after". Undoing that edit alone leaves the line unchanged. Undoing the "that"
  obl→mark edit alone removes it, and Stage 1 graded that edit as correct grammar. So the defect comes
  from a correct parse meeting a line rule, not from a wrong edit.
- **Stale citations.** The "781 remain" sentence in `bofm-pending-decisions.md` was at line 57 by the time
  of the check, not line 35. The complement bar in `5-machinery/scripts/seam_sim.py` moved to lines
  251-252 with commit cc980af.
- **106 vs 111 malformed trees.** Q4 says the June gate let 106 malformed trees through; Q3 and the
  hostile check count 111. The 106 is `7041a6d`'s own commit message; 111 is the count.
- **LDA / BDD split (claim 3).** It depends on which candidate list is used: 384 / 94 / 25 (Stage 1)
  or 384 / 90 / 30 (Stage 2). The totals agree.
- **WH (claim 10).** Stage 1 read WH edits as ruling-driven almost throughout. The hostile check's
  independent sample found 3 of 4 WH edits to be outright fixes of wrong Stanza attachments. Across
  both samples (14 of 17 WH verses read): 3 grammar, 9 ruling-driven, 2 wrong.

**What this is.** A review of "lever 2": the June 2026 runs in which Claude proposed corrections to
Stanza's parse and they were written into the live parse (`data/parses/v0-cache/`). Two questions:
does what was shipped still hold, and is the tooling fit to run again now that grammar is a hard
bar on line breaks (Stan, 2026-12-02)?

**What it is not.** Nothing here writes to the parse, the overrides, the edition or the baseline.
No correction run was started. It rules nothing; items that need Stan are marked **NEEDS RULING**.

**Words used.** A parse gives every word a *head* (the word it hangs on) and a *label* (what kind of
hanging: subject, object, "complement clause", and so on). A *token edit* is one word whose head or
label was changed. Three kinds are kept apart throughout:

- **GRAMMAR** — a fact of English syntax, correct on Universal Dependencies' (UD's) own terms.
- **UNDECIDED** — the words allow two analyses and cannot settle it.
- **RULING** — a project decision about line breaks. Never a fact about the parse.

---

## The short version

1. **The June edits are still there.** 2,454 of 2,509 token edits are in the live parse today; the
   2026-11-30 repair changed 16 tokens and split 54 merged verses back. ([Q1](#q1-ledger))
2. **About four in ten sampled edits are plain grammar; about three in ten are a line-break ruling
   written into the parse; about two in ten are wrong.** Hand review of 92 verse records, one reader:
   40 grammar, 27 ruling-driven, 19 wrong, 6 undecided. The sample is weighted toward verses whose
   lines the edits change, so these are not corpus rates. ([Q2](#q2-contamination))
3. **Two classes carry most of the trouble.** The sentence merges (PDS, 712 verses) are a decision
   about punctuation made in reverse, and a numbering shortcut in the tool that applied them left
   wrong heads behind. The "flat sibling" relabels (WH, and-that, part of PTA and pure-that) replace
   UD's way of writing a coordinated series with a shape the line rules wanted.
4. **The edits move lines, mostly toward joining.** With today's engine, the pre-June parse gives
   19,591 lines and the live parse gives the published 19,388. 383 verses differ; the live parse has
   fewer lines in 267 of them. 26 verses now publish a line holding two sentences, all of them
   merged verses.
5. **The 40 interleaved trees are still in the parse**, plus 15 smaller label faults; all 55 come
   from the four merge commits. The "2 Nephi numbering" lead is not a lever-2 fault. ([Q3](#q3-damage))
6. **The prompts are not fit to run again as written.** Every one opens "PROJECT RULES (these
   OUTRANK UD-v2 defaults on conflict)". Under the grammar bar that sentence turns a label into a
   ruling. ([Q4](#q4-fitness-to-run-again))
7. **The second parse (`llm-direct`) is a weaker witness than assumed**: 218 malformed trees, and in
   Mormon 90 of 289 sentences whose words do not match their own text line. The commit gate's
   validators read it.

---

## Q1. Ledger

**Method.** Each commit that touched `data/parses/v0-cache/` was compared with the one before it,
word by word. A head is compared by the *position in the verse* of the word it points to, so a pure
merge of two sentences (words renumbered, nothing re-hung) counts as zero edits. Script:
`5-machinery/scripts/lever2_review/stage1/ledger.py` (self-test: identity and pure merge give 0; a re-hung word and a relabel are each found).

```
$ python ledger.py
commit   label                                  tok-edits verses present reverted  other  merges splits
ee9adf6  PTA fullclass 482                            747    482     717        1     29      0     0
4534cce  pass-1 LDA+BDD                                32     25      32        0      0      0     0
93469eb  PDS 86                                       101     86     100        0      1     86     0
76dd5fe  wave-2 LDA+BDD 334                           473    329     460        8      5      0     0
53ddb1b  bake wave-2a into PROD json                  405    301     402        0      3    301     0
64b4703  PDS wave-2b 131                              183    131     178        0      5    131     0
79b4083  PDS wave-2c 216                              285    200     283        0      2    200     0
10ce1eb  LDA+BDD wave-3 29                              7      5       7        0      0      0     0
869bfa8  42 fixes (CSA a37:4 + LDA4 + BDD4)            42     42      42        0      0      0     0
b96f9bf  wave-5 37 CSA                                 37     37      36        0      1      0     0
b907034  WH bare-sub sweep                             17     17      17        0      0      0     0
9190831  and-that sweep                                30     30      30        0      0      0     0
09f2834  150 pure-that                                150    150     150        0      0      0     0
7041a6d  2026-11-30 repair                             15     13      15        0      0      0    54
1214e48  2026-11-30 export level + Alma 34:7            1      1       1        0      0      0     0
NET base(45278ed) -> WORK: 2459 tokens differ in head/label, in 1603 verses
sentences at 45278ed: 8327; verses with >1 sentence: 1384
sentences at 09f2834: 7425; verses with >1 sentence: 666
sentences at 7041a6d: 7487; verses with >1 sentence: 720
```

"present" = the word still has the value that wave wrote; "reverted" = back to the pre-June value;
"other" = changed again by a later commit. "merges" = verses that lost a sentence boundary.

**By class** (`5-machinery/scripts/lever2_review/stage1/evaluate.py`; LDA and BDD share commits and are separated by their candidate lists):

| class | what it targeted | token edits present | verses | verses whose lines change |
|---|---|---|---|---|
| PTA | "that"-clauses with unlike labels | 717 | 464 | 155 |
| PDS | sentence splits at a stop → merged | 963 | 712 | 102 |
| LDA | a clause hung on a far-away word | 384 | 280 | 63 |
| BDD | the same two-word opener labelled two ways | 94 | 63 | 13 |
| LDA or BDD (in both lists) | | 25 | 13 | 5 |
| CSA | a second verb hung on the wrong first verb | 74 | 74 | 7 |
| WH | "and who / which" continuation lines | 17 | 17 | 12 |
| and-that | "and that" continuation lines | 30 | 30 | 19 |
| pure-that | "that" continuation lines | 150 | 150 | 91 |
| **all** | | **2,454** | | |

**Answers.**

- The June edits were **not** reverted or overwritten. 2,454 of 2,509 are present; 9 are back at the
  pre-June value; 46 were changed again by a later wave.
- `7041a6d` changed 15 tokens in 13 verses and split 54 merged verses back; `1214e48` changed one
  token (Alma 34:7).
- **A wave that was reported shipped did not land.** `10ce1eb` says "LDA: 98 candidates returned,
  24 with_edits, all 24 applied". None of the 37 edit rows in `data/parses/audit/lda-wave3-survivors.json` is in the
  parse at that commit or today (`5-machinery/scripts/lever2_review/stage1/ledger_class.py`: `'NOT landed (before=baseline)': 37`). Its lines
  were probably built from a scratch copy, the fault `53ddb1b` had fixed for wave 2a.
- **PDS waves were four, not three.** The largest (wave 2a, 301 verses) was shipped by `760517f` and
  only entered the parse file with `53ddb1b`.
- **The "781 remain" figure is wrong.** All 781 full-class candidates were run:

  ```
  $ (count over data/parses/audit/spray-output-UD-fullclass-chunk*of8.json)
  sum total 781 returned 781 with_edits 499 ...  gated survivors 482 gate failed 17
  ```

  `4-process/01-pipeline-and-gates.md:37` and `bofm-pending-decisions.md:35` both say 781 remain.
  Nothing remains in that list; 282 came back "no correction" and 17 failed the gate.
- **What the engine actually reads** is the parse file *plus* repairs applied each time it loads
  (`5-machinery/scripts/bofm_generate.py:251-263`, `parse_repair.py`). The exported
  `v0-cache-conllu/` includes those repairs; `v0-cache/` does not.

---

## Q2. Contamination

### 2a. What the prompts told the proposer

Every proposer prompt put project line rules above UD and then asked for parse edits.

| prompt text | where | kind |
|---|---|---|
| "PROJECT RULES (these OUTRANK UD-v2 defaults on conflict)" | `build_ud_correction_workflow_v2.py:30`, `build_ud_fullclass_workflow.py:27`, `build_class_workflow.py:21`, `build_ud_audit_workflow.py:28` | makes every label a RULING |
| "Treat parataxis ≡ ccomp for a finite content clause" | same files, `:31` / `:28` / `:22` | RULING stated as a relabel |
| "its 'that'-complement BINDS to the frame" | `:32` / `:29` / `:23` | RULING ("binds" is about lines) |
| "Surface-identical sibling clauses should receive identical deprels and attach to the same head" | `:35` / `:30` / `:24` | not a UD principle |
| "Each edit gets its own rationale citing the project rule it implements" | `build_ud_correction_workflow_v2.py` task text | asks for a RULING as the reason |
| "A bare relative pronoun … opening a continuation **line** is a RESTRICTIVE relative clause whose antecedent is a head-noun on a PRIOR **line**" | `workflows/bofm-lever2-wh-baresub.js:11` | UNDECIDED settled by fiat; governor chosen by line |
| "A CONJ deprel on a clause-head verb with 'that' mark is almost ALWAYS wrong" | `workflows/bofm-lever2-purethat-chunk0of16.js:12` | false as GRAMMAR (see 2c) |
| "the clause head verb attaches … on the governing PRIOR-LINE token" | same file `:13`; and-that `:11` | governor chosen by line |
| Lens B: "KILL if predicted ATU is … ABSENT (no change from baseline — UD edits don't move the ATU needle)" | `build_ud_audit_workflow.py:116-119` | a parse edit judged by its line effect |

Two points follow from the record itself, before any sampling:

- **The last three sweeps picked their candidates from published lines.** A candidate was a line of
  the edition that opened with "who", "and that" or "that"; the proposer was shown that line and the
  line before it, and offered only words from the line before as possible heads. That is a
  line-break decision choosing a parse edit.
- **The commit messages measure the edits by lines.** `ee9adf6`: "net -86 lines … some §2.2 fires
  that were OVER-firing … now correctly DON'T fire on the symmetrized substrate". `09f2834`:
  "19 overrides absorbed by the new UD parses".

The two-lens audit did not gate what shipped. In the pilot it killed 38 of 39 proposals
(`data/parses/audit/ud-pilot-path-compare.json`: `"opus_survivors": 1, "opus_killed": 38`), and the
mass runs then used the propose-only path ("NO in-workflow Opus audit",
`build_ud_correction_workflow_v2.py:6-9`). `bofm-pending-decisions.md:35` describes the pipeline as
"two blind audits gate it"; for the edits in the parse, that is not what happened.

### 2b. Hand review

**Sample.** 92 verse records, drawn with a fixed seed (`5-machinery/scripts/lever2_review/stage1/sample_sheet.py`), two thirds from verses
whose generated lines differ between the pre-June and the live parse where a class had that many.
Each was read against the verse text, the old and new head and label, and the proposer's stated
reason. **One reader, no second annotator** — treat the rates as a first reading.

**Verdicts.** (a) GRAMMAR: the new head and label are correct UD. (b) RULING-DRIVEN: the relation
asserted is real, but UD writes it another way and the shape chosen is the one the line rules
wanted; or a sentence boundary was removed because a rule said the stop has no force. (c) WRONG:
the word does not hang on that head, or not in that way. (d) UNDECIDED: the words allow both.

| class | verses sampled (of) | (a) grammar | (b) ruling-driven | (c) wrong | (d) undecided |
|---|---|---|---|---|---|
| PTA | 12 (464) | 7 | 2 | 2 | 1 |
| PDS | 16 (712) | 2 | 11 | 3 | 0 |
| LDA | 12 (280) | 8 | 0 | 2 | 2 |
| BDD | 10 (63) | 7 | 0 | 3 | 0 |
| CSA | 10 (74) | 7 | 0 | 2 | 1 |
| WH | 10 (17) | 0 | 8 | 2 | 0 |
| and-that | 10 (30) | 2 | 5 | 3 | 0 |
| pure-that | 12 (150) | 7 | 1 | 2 | 2 |
| **all** | **92** | **40 (43%)** | **27 (29%)** | **19 (21%)** | **6 (7%)** |

A verse counts as (c) if any of its edits is wrong, else (b) if any is ruling-driven, else (d), else
(a). By token edit the same sample gives: PTA 11 / 3 / 2 / 1 of 17; PDS 2 / 14 / 11 / 1 of 28;
LDA 12 / 0 / 3 / 2 of 17; BDD 13 / 0 / 3 / 0 of 16.

**What the classes look like.**

- **PTA, LDA, BDD, CSA, pure-that are mostly sound.** The typical good edit relabels a purpose
  clause from "loosely attached" (`parataxis`) to "adverbial clause" (`advcl`) — Jacob 5:54 "that I
  may preserve the roots", Jarom 1:15 "that they may be kept" — or reads "that" as a conjunction
  where Stanza had read a pronoun (1 Ne 7:4 "insomuch that we did speak").
- **WH is ruling-driven almost throughout.** "the laws which have been given you by our fathers,
  which are correct, **and which** were given them" (Mosiah 29:25): Stanza had the third clause
  joined to the second, which is how UD writes a series. The edit hung it straight on "laws"
  instead, because the prompt said "NOT conj". In 3 of the 8 the pre-June parse was already the UD
  one. Two are wrong outright: Helaman 5:8 hangs "which fadeth not away" on "desire", not
  "treasure"; 3 Ne 20:16 makes "and none can deliver" a relative clause.
- **and-that is the weakest class.** Five flat-sibling relabels; three wrong (Alma 34:37 makes
  "work out your salvation" the thing remembered; 3 Ne 16:3 hangs the content of "a commandment" on
  "received", because only verbs were offered as heads; Jacob 2:2 picked "magnify" because it was on
  the line before — the proposer's words: "rid should attach to magnify (t23) on the prior line, not
  to come (t41) on a later line").
- **PDS** is discussed in 2e.

**Wrong edits that are visible on the site.**

- **[Hostile check: the cause given below is WRONG — see "Corrections" at the top.]** 3 Ne 27:14 publishes the line "that I might be lifted up upon the cross; and after" — a line
  ending on a word that only introduces the next (`data/text-files/v5-published/11-3_nephi-2020-sb-v5.txt:3287`).
  With the pre-June parse the engine does not make it. The cause is a BDD edit that labelled
  "after" an adverb.
- Alma 37:28 "there is a curse upon all this land, that destruction shall come…": the edit made
  the "that"-clause the complement of "is". It tells what the curse is, so it hangs on "curse". The
  published line is now one 31-word line where the pre-June parse breaks before "that".

The full item list with verdicts is in [Appendix A](#appendix-a-hand-review-items).

### 2c. The grammar the prompts got wrong

Sources on disk (`../atu-method/5-machinery/scripts/find_reference.py`, calibration passed):

```
$ python atu-method/5-machinery/scripts/find_reference.py "universal.?dependenc" "de.?marneffe" quirk ...
  [PASS] 'blass|bdf' found=True   [PASS] 'quirk' found=True   [PASS] 'zz-phantom-grammar-zz' found=False
       1.2 MB  C:\Users\bibleman\work\atu-nlp-wiki\raw\DeMarneffe-2021.pdf
     196.8 MB  C:\Users\bibleman\work\atu-nlp-wiki\raw\Quirk-1985.pdf
```

From de Marneffe, Manning, Nivre and Zeman 2021, "Universal Dependencies", *Computational
Linguistics* 47(2), read from that PDF:

- **A series.** "the first conjunct in the linear order is by convention always treated as the
  parent of all other conjuncts" (§3.3.1, p. 276). So in "know that Christ shall come, **and that**
  he shall atone", UD hangs "atone" on "come" with the label `conj`. The prompts' "identical deprels
  … same head" and "a CONJ deprel on a clause-head verb with 'that' mark is almost ALWAYS wrong"
  contradict this.
- **A sentence that opens with "And".** UD analyses "And they left" as a sentence of its own, with
  "And" hung on its verb (§3.3.1, example 24, p. 277). An opening "And" is not evidence that the
  sentence belongs to the one before.
- **Parataxis is a real relation, not only a comma artefact.** It covers "clauses or other
  constituents placed side by side without any explicit coordination or subordination … whether or
  not there is punctuation" (§3.3.3, p. 279). "Treat parataxis ≡ ccomp" erases a distinction UD
  draws.
- **A complement clause** (`ccomp`) is "clausal complement of a verb or adjective without an
  obligatorily controlled subject" (Table, p. 266). A clause that tells what a *noun* is ("a curse
  … that", "a commandment … that") is not one.

The paper does not settle how direct speech after "said:" is labelled. That is noted for the wiki
(end of this file), not answered here.

### 2d. Two automatic witnesses, on every edit

Both were run on all 2,454 present token edits (`5-machinery/scripts/lever2_review/stage1/evaluate.py`).

**Witness 1 — reparse with punctuation removed.** Each edited verse was reparsed by the repo's own
parser (`bofm_generate._build_parses`, asserted equal to `_parse_verse` on sample verses) with every
punctuation mark blanked (`5-machinery/scripts/lever2_review/stage1/stripped_parse.py`). Variant B also lower-cases the word after a removed
full stop, since that capital is itself a trace of the stop. Question: does the parser, with no
punctuation to lean on, give the edited analysis, the original one, or neither?

```
== stripped reparse, variant A (punctuation removed) ==
class            n   edit      base     neither   (other columns: partial agreement)
AND-THAT        30    0  0%    13 43%     9 30%
BDD             94   14 15%    66 70%     8  9%
CSA             74   25 34%    36 49%    11 15%
LDA            384   51 13%   102 27%   151 39%
PDS            963  131 14%   551 57%   161 17%
PTA            717   94 13%   322 45%   194 27%
PURE-THAT      150   21 14%    27 18%    81 54%
WH              17    2 12%     9 53%     4 24%
ALL           2454  342 14%  1137 46%   629 26%
```

**Witness 2 — `data/parses/llm-direct/`**, the May 2026 parse made without the June prompts,
aligned to the live text word by word (98.8% of words aligned).

```
== llm-direct (May 2026) ==
class            n   edit      base     neither
AND-THAT        30    3 10%    15 50%     6 20%
BDD             94   70 74%     3  3%    12 13%
CSA             74   46 62%    11 15%    13 18%
LDA            384  153 40%    19  5%    92 24%
PDS            963   46  5%   665 69%   185 19%
PTA            717  319 44%    95 13%   194 27%
PURE-THAT      150   75 50%    18 12%    37 25%
WH              17    4 24%     2 12%    10 59%
ALL           2454  728 30%   829 34%   556 23%
```

**Reading them.**

- **The two witnesses agree with the hand review about which classes are sound.** BDD and CSA have
  the best support; and-that and WH the worst (and-that: neither witness gives the edit for 27 of
  30).
- **"Parataxis is a comma artefact" is half right.** Of 417 edits whose original label was
  `parataxis`, the stripped parse keeps `parataxis` in 97 (23%), gives the edit's label in 109 (26%)
  and a third label in 211 (51%) (`5-machinery/scripts/lever2_review/stage1/parataxis_test.py`). So the label often does depend on
  punctuation — but removing the punctuation does not usually produce the label the edit chose.
- **The "series" relabels were not punctuation fixes at all.** Of 284 edits that changed a `conj`
  label to something else, the stripped parse keeps `conj` in 214 (75%); in and-that, 25 of 28.
- **552 edits wrote a complement label where there was none.** `seam_sim.py:248-249` treats that
  label as a hard grammar bar with no further test. The stripped parse supports 83 of the 552 (15%)
  and `llm-direct` 183 (33%).
- **Limits.** Stanza on unpunctuated text is outside what it was trained on, so "neither" is weak
  evidence either way. `llm-direct` is not independent of Stanza — it is an LLM pass over Stanza's
  skeleton (`git log`: `de72ada` "LLM-overlay-on-stanza") — and for PDS it is no witness, because it
  kept Stanza's sentence boundaries. Its own faults are in [Q3](#q3-damage).

### 2e. PDS — the sentence merges

**What was done.** Stanza had split 718 verses into more sentences at a full stop, question mark,
colon or semicolon. The class prompt said: "The break is a punctuation-driven artifact, not a
structural boundary. Fix the attachment so the punctuation-segmented pieces re-join into one
coherent tree" (`build_class_workflow.py:96-99`). The applier then merged **every** sentence of the
verse into one and hung each later sentence's main word on a word of an earlier one
(`ud_apply_pds.py`). 789 such re-hangings are in the parse: 614 as "and"-joined (`conj`), 70
`parataxis`, 51 `advcl`, 43 `ccomp` (`5-machinery/scripts/lever2_review/stage1/pds_checks.py`).

**Why this is the same mistake turned round.** Splitting *because* there is a full stop is a
punctuation-conditioned decision. Merging *because* a full stop "has no force" is too: the stop is
still the only thing that selected these 718 verses. Whether "And thus ended the seventh year…" is
its own sentence or the tail of the one before is something the words do not settle — UD writes
"And they left" as a sentence — and [framework §2 step 3][f2] says independence "is judged by job,
never by the stop between them". The prompt did not ask about the job. It presupposed the answer.

**What the stripped parse shows.** With punctuation removed but capitals kept (variant A), Stanza
still starts a new sentence at the same place for 551 of 963 edits (57%): the capital alone carries
the split. With the capital removed as well (variant B), Stanza joins the pieces — and then agrees
with the edit's head and label for 323 (34%), gives the same label on a different head for 252
(26%), and something else for 240 (25%). So the *merge* is what an unpunctuated reading gives; the
*particular attachment written into the parse* is confirmed about a third of the time.

**The applier's shortcut left wrong heads.** `ud_apply_pds.py:13-26` says the proposal's head
numbers "are assumed to be in s0's numbering" and are applied with "no further translation". When a
proposal meant a word in the second sentence, the number landed on whatever word had that number in
the first.

```
$ python pds_checks.py
PDS present token edits: 963 in 712 verses
   root-reattach                      789
   CROSS-SENTENCE non-root            86
   within-sentence                    85
(1) cross-sentence non-root edits: 86 in 59 verses
(2) root re-attachments: 789; new head is a pronoun/name/function word: 48 (6%)
```

Examples: 2 Ne 27:27 hangs "thing" (in "shall the thing framed say…") as the subject of "seek" in
the verse's first clause; 2 Ne 2:1 joins "thou hast suffered" to the name "Jacob"; 1 Ne 17:3 joins
"provide" to "be" where the proposal named "nourish". The 86 are edits inside a later sentence
whose new head sits in an earlier one — the pattern the shortcut produces. Not every one need be
an error, but the 5 that fell in the hand sample (all in 2 Ne 27:27, `5-machinery/scripts/lever2_review/stage1/sample_cross.py`) are all
wrong. And 86 is a floor: in 1 Ne 17:3 the misplaced number landed inside the same sentence, which
this count does not catch.

**What it did to lines.**

```
(3) lines with an internal sentence stop followed by a capitalised word:
    pre-lever-2 parse 24 (in 24 verses); live 40 (in 40 verses)
    verses that have such a line only with the live parse: 26; of these PDS-merged verses: 26
    words per such line (PDS verses, live only): median 31, max 55, n=26
```

4 Nephi 1:41 is one published line of 37 words: "…adorn them with all manner of precious things.
And thus did two hundred and fifty years pass away…". [Framework §2 step 3][f2]: "nothing at this
step … joins two independent sentences". The test here is the printed stop, so it is a proxy, not
a judgment of independence; but these 26 are the cases to read first. Over-merge is the red line
and no validator sees it (CLAUDE.md, "Two gates that will bite you").

### 2f. How far the edits reach into the edition

`5-machinery/scripts/lever2_review/stage1/lines_effect.py` ran the engine in memory twice — on the live parse and on a scratch copy of the
pre-June parse — and wrote nothing to the repository. The live run reproduces the published
edition exactly (`5-machinery/scripts/lever2_review/stage1/published_check.py`: "published verses 6604; identical to in-memory generate():
6604; published lines 19388").

```
lines with base parse: 19591; with live parse: 19388; verses whose lines differ: 383
(live has more lines: 99; fewer: 267; same count, different cut: 17)
```

- This is measured through today's engine, not the w37 simulation, and hand-pinned verses hide any
  parse effect, so 383 is a floor.
- The direction matters. CLAUDE.md records the edition as coarse. The June edits, net, made it
  coarser by 203 lines.
- A correct parse edit can still produce a bad line. Jacob 2:2 is now a single 50-word line: the
  edits there are partly right (BDD) and partly wrong (and-that), and the engine's join-defaults did
  the rest. A parse fix is not a line fix.

---

## Q3. Damage

**Method.** `5-machinery/scripts/lever2_review/stage1/treecheck.py` checks every sentence for: exactly one root, no loop, no head pointing
outside the sentence, word numbers running 1…n with no repeats, and root label matching root
position. Self-test: a good tree passes; a loop, an out-of-range head, two roots side by side, two
roots interleaved and a repeated number are each caught.

```
$ python treecheck.py
[45278ed] sentences=8327 defective=0
[09f2834] sentences=7425 defective=111 :: contiguous_multiroot=54, cycle=12, head0_not_root_label=7, interleaved=40, root_label_with_head=5, roots=94
[7041a6d] sentences=7487 defective=55 :: head0_not_root_label=10, interleaved=40, root_label_with_head=5, roots=40
[WORK]    sentences=7487 defective=55 :: head0_not_root_label=10, interleaved=40, root_label_with_head=5, roots=40
```

- **The pre-June parse had no malformed tree.** After the June waves there were 111 (94 with more
  than one root, 12 loops — the two figures in `2-evidence/a7-rebaseline-2026-11-30.md:35` —
  plus label faults).
- **The 40 interleaved multi-root sentences are still there.** The list is in the script output;
  it includes 3 Ne 13:25 (5 roots), 2 Ne 2:13 (6), Mosiah 20:25 and Ether 14:17.
- **15 further sentences have a root-label fault**: 10 where the word at the top is not labelled
  root (3 more than before the repair, which split sentences back without relabelling), 5 where a
  word labelled root hangs on another word.
- **All 55 come from the four PDS commits** (`5-machinery/scripts/lever2_review/stage1/damage_by_commit.py`: `93469eb` 5, `53ddb1b` 24,
  `64b4703` 9, `79b4083` 17). No other class left a malformed tree.
- **No loop, no out-of-range head and no repeated word number** is in the parse file today.
- **Crossing attachments rose** from 1,381 pairs in 868 sentences to 1,711 in 950
  (`5-machinery/scripts/lever2_review/stage1/damage_by_commit.py`). Crossings are legal, but a rise of a quarter after hand edits is a sign
  of wrong heads.

**The "2 Nephi numbering restarts" lead** (`bofm-pending-decisions.md` a61; `seam_probe.py:48` "a cycle
in the parse (restarted ids)"). Two different things were found, neither a lever-2 edit:

- **In the parse the engine loads** there are 4 loops, at 2 Ne 1:12 and Mosiah 4:11, 4:24, 4:26
  (`5-machinery/scripts/lever2_review/stage1/treecheck_loaded.py`). The parse file is clean at all four. The loop is made at load time by
  the rule-based repair `_repair_desiderative_would` (`parse_repair.py:80`), and it is made on the
  pre-June parse as well (`5-machinery/scripts/lever2_review/stage1/cycle_origin.py`). Word numbers do not restart inside any sentence; they
  restart at each new sentence of a verse, which is normal.
- **In `llm-direct/2nephi.conllu`** 8 sentences really do have repeated word numbers
  (`5-machinery/scripts/lever2_review/stage1/llm_integrity.py`).

**`llm-direct` as a parse.**

```
$ python llm_integrity.py
book              sents text!=tokens bad-tree
2nephi             1028            9       28  {'cycle': 20, 'dup_ids': 8, ...}
alma               2479            5       44
mormon              289           90       32
ALL                8260          121      218
```

218 malformed trees, mostly loops. In 121 sentences the words do not spell the sentence's own text
line; Mormon has 90 of those (sentence 0 is headed "And now I, Mormon, make a record…" and its words
are "I , Mormon , do make…"). This matters twice: a61 option (a) uses this parse as the second
opinion, and the commit gate's validators read it by default
(`5-machinery/validators/parsing/line_mapping.py:44`; the pre-commit hook sets no override).

---

## Q4. Fitness to run again

### Rule by rule

| rule in the old prompts | files | status today | what replaces it |
|---|---|---|---|
| "PROJECT RULES (these OUTRANK UD-v2 defaults on conflict)" | all four RULES blocks and the v1 RULESET | **Unusable.** With grammar a hard bar (m86, `atu-method/method-decision-log.md:95`), a label is read as a fact of grammar. A label chosen because a project rule outranked UD is a ruling wearing that label. | UD decides the parse. Project rules are not shown to the proposer. |
| "Framework §2.1 — bidirectional ATU test (primary)" | `build_ud_audit_workflow.py:30`, `build_ud_correction_workflow.py:30` | Out of date. Since m14 a break must be "licensed, guarded and not joined" ([§2][f2]); the bidirectional test is step 2, the guard. | Nothing: it is a test on lines and has no place in a parse prompt. |
| "ellipsis-restoration … shared FINITE verb only"; "EME English requires overt copula" | same, `:31` | Out of date. [§2.1][f21] now has the two-remnant floor (m37 b), the shared-modal case (m1), and calls the copula rule "a working default, not a grammar fact" (w34). | Nothing (line rule). |
| "clausal complement BINDS regardless of cognition/speech/perception class" | `:33` | Still in [§2.1][f21] as a rule about lines. m86 keeps "a speech frame with its content" inside the hard bar. | Nothing in the prompt. The parse says only whether the clause *is* a complement. |
| "Restrictive relative clauses bind to their head noun" | `:34`; the WH prompt's "is a RESTRICTIVE relative clause" | Out of date. [§2.1][f21]: restrictiveness "is semantic and judged per instance — the relativizer does not mark it … In doubt → v3/v4, not a default bind". m86: "unclassifiable → v4". | Nothing. UD labels both kinds `acl:relcl`; define-or-describe is UNDECIDED and goes to v4. |
| "Punctuation has ZERO force, including parser decisions conditioned on it" | all | **Stands**, and m86 widens it: "the punctuation bar governs every seam detector". | Keep, but as a *constraint that is tested*, not asserted: the proposer sees the text without punctuation, and an edit is kept only if its reason does not rest on a mark. |
| "Treat parataxis ≡ ccomp for a finite content clause" (the v1 form adds "of a speech verb") | all | **Misapplied.** [§2.1][f21]'s corollary is addressed to the *rules*: they "MUST treat punctuation-conditioned label-variants as **equivalent**". It does not say to relabel the parse. `seam_sim.py:248-253` already treats the two alike after a speech verb. The later prompts dropped "of a speech verb" and widened it to every clause. | Nothing in the prompt. The equivalence stays in the rule layer. |
| "'and it came to pass' is a discourse-frame; its 'that'-complement BINDS to the frame" | all | A canon line rule ([BOFM-R1][r1]), since amended (a55: "the frame split is a ruling", `bofm_generate.py:1351`), and `seam_probe.py:16-17` says such a frame is not a stand-alone opener. | Nothing in the prompt. Where the clause after "it came to pass that" hangs is a UD question to be settled once and applied consistently. |
| "BoFM §2.2 marker registry: {yea, or rather} ONLY" | v2 `:33`; audit and v1 `:39-44` | The closed list is unchanged in the canon ([registry][reg]), but [§2.2][f22] has since gained the parallel-"that"-series scope and the a1 verbless amplifier, and m86 turns the registry into "the D5 motivation's closed list". | Nothing (line rule). |
| "Sub-clausal 'yea' — §2.2 marker … NOT an interjection" | audit `:43`, v1 `:43` | Superseded in part by a1 and by the seam list's stand-alone "behold / yea". | Nothing (line rule). |
| "Genre is NEVER a criterion" | v2 `:34`, audit `:45`, v1 `:45` | Still true of licences ([§2.2][f22] (b)), but register now weights parallelism at the activation step (m47, quoted in [§2][f2] step 3) and the engine stamps it on every word (`bofm_generate.py:274`). | Nothing (line rule). |
| "Surface-identical sibling clauses should receive identical deprels and attach to the same head" | v2 `:35`, fullclass `:30`, class `:24` | **Contradicts UD** (2c): a series hangs on its first member. | UD's convention. If the line rules need to see a series as siblings, they read the chain. |
| Class hints: PDS "re-join into one coherent tree"; LDA "Fix the head to a closer correct governor"; BDD "Symmetrize the deprels" | `build_class_workflow.py:96-110` | Each presupposes the answer. | A neutral statement of what was detected, with "no change" an equally easy answer. |
| WH / and-that / pure-that: candidates and heads taken from published lines; "NOT conj" | the three `bofm-lever2-*.js` files | **Unusable.** A line break chooses the edit. | Candidates chosen from the parse and the text only; every word of the verse is a possible head. |
| Lens A: "KILL on ANY drift from project rules" | `build_ud_audit_workflow.py:81-87` | Enforces the contamination. | A check against UD only. |
| Lens B: kill if the predicted lines are wrong, absent or worse than deployed | `build_ud_audit_workflow.py:116-125` | **Unusable.** It accepts a parse edit for its line effect. | Reviewers do not see lines. Line effects are measured afterwards, in scratch, and reported — never used to accept an edit. |

### Should a parse prompt quote colometry rules at all?

**No. UD guidelines, the zero-punctuation constraint, and tree checks — nothing else.** Reasons, each
measured above:

1. The grammar bar reads `ccomp`, `csubj` and `xcomp` as "a complement is cut from what requires
   it" with no further test (`seam_sim.py:248-249`). 552 June edits wrote such a label. A prompt
   that says "binds" decides those lines.
2. Where the prompt carried a line rule, the edits took that rule's shape: 8 of 10 WH and 5 of 10
   and-that records are flat-sibling relabels.
3. Where the prompt stated a line rule as grammar ("conj … is almost ALWAYS wrong"), the proposer
   repeated it as grammar (Helaman 7:5: "a clause head bearing a 'that' mark cannot be a coordinate
   conjunct") and the edit is wrong.
4. The zero-punctuation constraint is different in kind: it limits what may count as evidence, it
   does not name an outcome. It belongs in the prompt, with a test behind it.

**What else a new run would need** (none of it exists today):

- A gate that checks the tree: one root, no loop, heads in range. The June gate
  (`ud_validate_helper.py`, a per-sentence error count) let 106 malformed trees through.
- An applier that carries explicit sentence-and-word addresses for heads, in place of
  `ud_apply_pds.py`'s assumption.
- A second reader who is blind to the lines and to the first reader's reasons.
- The two witnesses of 2d, used as a screen: an edit neither supports gets a human look.
- A measured line diff in scratch before anything is written to the parse, read for over-merge.

---

## Q5. Next step — options

Nothing below is decided here.

**Option 1 — Leave the parse as it is; build nothing; run nothing.**
*Why:* no churn while the w37 simulation is being judged.
*Cons:* the simulation's grammar bar is then reading about 2,450 edited words, of which the sample
puts roughly half outside plain grammar; 40 broken trees stay; the 26 two-sentence lines and
3 Ne 27:14 stay on the site.
*Recommendation:* not recommended as the end state; acceptable as a pause of days.

**Option 2 — Repair structure only, mechanically, measured in scratch first.**
Restore the pre-June sentences for the 40 interleaved verses; fix the 15 root-label faults;
re-check the 86 cross-sentence edits and undo those the applier's shortcut mis-addressed; stop
`_repair_desiderative_would` from making loops (4 verses).
*Why:* these are malformed or mechanically mis-addressed, not matters of analysis. `a7-rebaseline`
records that the earlier attempt on the 40 "merged lines somewhere", so the scratch line diff comes
first and the result is read for over-merge.
*Cons:* some lines will move; the earlier attempt failed on 3 Ne 13:25, Mosiah 20:25 and Ether
14:17, and may again.
*Recommendation:* **do this first**, whatever else is chosen. It needs Stan's go-ahead to write to
the parse (a hard stop for this review).

**Option 3 — Decide the two contaminated classes as classes.** **NEEDS RULING**
(a) *Sentence merges (PDS, 712 verses).* Keep them; undo all of them; or keep a merge only where
the later piece cannot stand alone on its words (speech after "saying:", a clause opening with a
subordinator).
(b) *Flat siblings* (WH 17, and-that 30, and the `conj`→complement relabels in PTA and pure-that —
284 `conj` relabels in all). Keep the project shape, or return to UD's first-member convention and
have the line rules read the chain.
*Why a ruling:* neither is a grammar error in the simple sense. Both are a choice about what the
parse is *for*, and both move published lines.
*Cons:* undoing (a) restores Stanza's splits, which carry their own punctuation dependence; undoing
(b) will change how the "that"-series rule (a32) fires until that rule reads chains.
*Recommendation:* (a) the third form — keep a merge only where the words require it; (b) return to
UD's convention. Both only after a scratch line diff. The theory half of this is the wiki's (below).

**Option 4 — a61 (a), the aimed check, with the prompts rebuilt as in Q4.**
Compare parses only where the simulation takes or bars a split; send disagreements to a UD-only,
line-blind proposer and a line-blind second reader.
*Why:* it spends effort only where a parse error decides a line, which is a61's own reasoning.
*Cons:* `llm-direct` cannot serve as the second parse as it stands (Q3) — it would have to be
repaired or replaced by the stripped reparse as the second opinion; a61's text ("two blind audits
gate it", "781 earlier candidates remain") would need correcting before Stan rules on it; a large
agent run.
*Recommendation:* **yes, after Option 2 and after the prompts and gate are rebuilt** — not with the
existing `build_ud_*` scripts.

**Option 5 — Return the parse to the pre-June state (`45278ed`) and re-admit edits one class at a
time through the new gate.**
*Why:* the cleanest provenance; every surviving edit would have passed a line-blind check.
*Cons:* 383 verses change lines at once, 99 of them losing a break the June edits gave; it throws
away the roughly four in ten edits that are plain grammar until they are re-admitted; it needs a
re-baseline, which CLAUDE.md restricts ("Never `--update-baseline`"; a7's per-violation comparison
first).
*Recommendation:* not now. It becomes the fallback if Option 3 cannot be measured cleanly.

**Whichever option:** correct the record — `4-process/01-pipeline-and-gates.md:37`,
`bofm-pending-decisions.md:35` (two statements), `seam_probe.py:48`'s comment, and the note that the
validators read `llm-direct` — and state `llm-direct`'s condition wherever it is offered as a
witness. Those edits were outside this review's one-file limit.

---

## For atu-nlp-wiki (noted, not answered)

1. **What counts as a correct parse for colometry?** UD hangs a series on its first member and
   takes sentence boundaries as given. The line rules want to see series members as siblings and to
   ignore the stop. Should the parse be strict UD with the rules adapting, or a documented project
   variant of UD? Everything in Option 3 turns on this.
2. **Sentence boundaries in a text whose punctuation is editorial.** If the stop has no force, what
   — in the words — makes "And thus ended the seventh year" its own sentence or a tail?
3. **Direct speech after "said:" / "saying:"** — complement (`ccomp`, a hard bar under m86) or
   `parataxis`? The UD paper on disk gives `parataxis` only for an inserted "she said" (example 33,
   p. 279). The answer decides whether a speech frame's label can act as a grammar bar at all, given
   that [§2.1][f21] lets a quotative frame stand.
4. **Is "survives a punctuation-stripped reparse" a fair test of a parse edit**, when the parser was
   trained on punctuated modern text?

---

## Method, files and limits

**Scratch scripts** (not in the repository; a reboot or cleanup can clear this folder, so copy any
that should be kept). All are in
`C:\Users\bibleman\AppData\Local\Temp\claude\d0c659a753c6255a\f9a8d221-1959-4218-973b-c31c8bd12c62\scratchpad\lever2\`:

| script | does | asserted before reporting |
|---|---|---|
| `5-machinery/scripts/lever2_review/stage1/ledger.py`, `5-machinery/scripts/lever2_review/stage1/ledger_class.py` | per-commit token edits and their fate; class attribution | identity and pure merge = 0 edits; re-hang and relabel found |
| `5-machinery/scripts/lever2_review/stage1/treecheck.py`, `5-machinery/scripts/lever2_review/stage1/treecheck_loaded.py`, `5-machinery/scripts/lever2_review/stage1/damage_by_commit.py`, `5-machinery/scripts/lever2_review/stage1/cycle_origin.py` | tree checks on the file, on the loaded parse, by commit | good tree clean; loop, out-of-range head, 2 roots (both kinds), repeated number each caught |
| `5-machinery/scripts/lever2_review/stage1/stripped_parse.py` | punctuation-stripped reparse, variants A and B | no punctuation left; batched parser = `_parse_verse` on sample verses |
| `5-machinery/scripts/lever2_review/stage1/evaluate.py`, `5-machinery/scripts/lever2_review/stage1/parataxis_test.py` | the two witnesses on every edit | aligner: identity aligned, insertion resynced, substituted word left out; verdict function on 5 cases |
| `5-machinery/scripts/lever2_review/stage1/lines_effect.py`, `5-machinery/scripts/lever2_review/stage1/published_check.py` | lines from the pre-June vs live parse, in memory | live run equals the published edition, 6,604 of 6,604 verses |
| `5-machinery/scripts/lever2_review/stage1/pds_checks.py`, `5-machinery/scripts/lever2_review/stage1/sample_cross.py` | applier artefacts, two-sentence lines | one known-bad and one known-good case each |
| `5-machinery/scripts/lever2_review/stage1/llm_integrity.py` | `llm-direct` text and tree integrity | matching and non-matching text cases |
| `5-machinery/scripts/lever2_review/stage1/sample_sheet.py` | the hand-review sheet (`5-machinery/scripts/lever2_review/stage1/sheet_all.txt`) | — |

Interpreter: `.venv/Scripts/python.exe` with `PYTHONPATH=C:/Users/bibleman/repos/atu-method`.

**Limits.**

- The hand review is one reader, 92 records, weighted toward line-changing verses. It supports
  "which classes are sound and which are not"; it does not support a corpus error rate.
- The retired gold was not used. Nothing here is a score.
- No Skousen or Parry data was read.
- Line effects were measured through today's engine. The w37 simulation was not run.
- UD claims are limited to what the on-disk paper says; the online UD guidelines were not consulted.

---

## Appendix A. Hand-review items

Verdict per token edit. "was → now" gives label and head word. LD = the verse's lines differ between
the pre-June and live parse.

### PTA (`ee9adf6`)

| verse | word | was → now | verdict | reason |
|---|---|---|---|---|
| Alma 37:28 LD | come | parataxis←is → ccomp←is | c | tells what the "curse" is; hangs on "curse" |
| Hel 5:12 LD | build | conj←Christ → relcl←rock | a | "it is upon the rock … that ye must build" |
| Hel 5:12 LD | have | parataxis←remember → ccomp←remember | a | second thing to remember |
| Jacob 5:54 LD | preserve | parataxis←graft → advcl←graft | a | purpose clause |
| 1 Ne 19:23 LD | persuade | conj←read → advcl←(second) read | a | fronted purpose |
| 1 Ne 19:23 LD | written | relcl←Redeemer → relcl←that | a | "that which was written" |
| Alma 23:16 LD | distinguished | advcl←desirous → advcl←have | a | "thereby" = by the name |
| Alma 51:13 LD | glad | parataxis←came → ccomp←pass | a | content of "it came to pass" (reason given was the frame rule) |
| Alma 51:13 LD | take | conj←wroth → advcl←wroth | a | "so wroth … that" |
| Alma 42:31 LD | bring | parataxis←go → advcl←declare | a | purpose |
| Alma 42:31 LD | claim | advcl←bring → advcl←declare | d | purpose of declaring, or of bringing souls? settled by the symmetry rule |
| Alma 17:16 LD | bring (2nd) | parataxis←bring → conj←undertaken | c | copies the first clause's wrong label for symmetry |
| Alma 20:3 | said | parataxis←came → ccomp←pass | a | content of the frame |
| Alma 20:14 | return | conj←commanded → ccomp←commanded | b | series: UD hangs it on "go" |
| Mosiah 13:27 | keep | advcl←expedient → csubj←expedient | a | "it is expedient to keep" |
| Mosiah 2:13 | make, murder | conj → ccomp←suffered (both) | b, b | series flattened |

### PDS (`93469eb`, `53ddb1b`, `64b4703`, `79b4083`)

| verse | word | was → now | verdict | reason |
|---|---|---|---|---|
| 3 Ne 27:8 LD | church | root → parataxis←save | b | "For if…" joined to the question before |
| 2 Ne 27:27 LD | dark | root → conj←wo | b | merge |
| 2 Ne 27:27 LD | say, show, say, made, Or, shall, thing, say, had | → heads "deep", "them", "seek", "that" | c ×9 | numbering artefact |
| 4 Ne 1:41 LD | did | root → conj←continue | b | merge; one 37-word line of two sentences |
| 2 Ne 31:14 LD | repented | root → ccomp←saying | a | speech after "saying:" (inherits Stanza's wrong main word) |
| Alma 4:5 LD | ended | root → conj←came | b | merge; two sentences on one line |
| Alma 57:26 LD | spared | parataxis → ccomp←astonishing | d | or apposed to "their preservation" |
| Alma 57:26 LD | ascribe | root → conj←astonishing | b | merge |
| 1 Ne 2:11 LD | done | root → parataxis←murmur | b | merge |
| Omni 1:18 LD | came (2nd) | root → conj←came | b | merge |
| Alma 22:16 LD | receive | root → ccomp←said | a | speech after "said unto him:" |
| 2 Ne 30:3 LD | come | root → parataxis←prophesy | b | merge; one 50-word line of two sentences |
| 3 Ne 18:39 LD | saw | root → conj←departed | b | merge |
| 2 Ne 2:1 | firstborn | root → parataxis←speak | b | merge at the colon |
| 2 Ne 2:1 | suffered | root → conj←Jacob | c | head is a name |
| Mormon 8:3 | gone, know | root → conj←killed | b, b | merge |
| 3 Ne 20:1 | commanded (2nd) | root → conj←commanded | b | merge |
| 1 Ne 17:3 | provide | conj←keep → conj←be | c | proposal named "nourish"; number landed on "be" |
| 2 Ne 2:30 | have | root → conj←spoken | b | merge |

### LDA (`4534cce`, `76dd5fe`)

| verse | word | was → now | verdict | reason |
|---|---|---|---|---|
| W of M 1:16 LD | been (2nd) | conj←punished → advcl←came | a | second "after"-clause; published line is now 59 words |
| Alma 52:1 LD | found | parataxis←came → ccomp←pass | a | content of the frame |
| Ether 13:2 LD | have | parataxis←rejected → parataxis←became | d | inside what Ether told, or the narrator's? |
| Ether 8:14 LD | lose, lose | → conj←vary; conj←divulge | c, c | each is the main verb of its clause, not joined to the "whoso" clause |
| 2 Ne 25:18 LD | come | parataxis←bring → advcl←look | a | reason for "need not look" |
| Alma 60:29 LD | hang | parataxis←time → ccomp←hand | a | content of "the time is at hand, that" |
| Alma 37:40 LD | behold | parataxis←work → discourse←done | a | |
| Moroni 7:48 LD | become | parataxis←pray → parataxis←filled | c | a "that"-purpose clause is not parataxis; head moved to clear the distance flag |
| Jacob 6:1 | said | advcl←come → advcl←prophecy | a | |
| Alma 1:1 | established, acknowledged, obliged | → ccomp←pass; conj←established ×2 | a, a, a | |
| 3 Ne 10:4 | O, people, gathered | re-rooted on "gathered" | a, a, a | address, then main clause |
| Ether 15:8 | pitched | parataxis←came → parataxis←(2nd) came | d | inside "it came to pass that", or after it? |

### BDD (`4534cce`, `76dd5fe`, `10ce1eb`)

| verse | word | was → now | verdict | reason |
|---|---|---|---|---|
| Hel 14:31 LD | which | subject of "restored" → of "evil" | a | |
| Hel 14:31 LD | restored | → xcomp←evil | c | belongs to "have" |
| Moroni 7:14 LD | that | conj←God → conj←that | a | two things judged |
| Moroni 7:14 LD | devil | conj←good → xcomp←good | c | wrong head |
| 2 Ne 20:15 LD | if | mark → fixed←As | a | "as if" |
| Ether 2:17 LD | that, tight | pronoun → conjunction; relcl → acl | a, a | "after a manner that" |
| 3 Ne 18:25 LD | that | pronoun → conjunction | a | |
| Jacob 2:2 LD | that, declare | → mark; advcl←come | a, a | purpose; verse is now one 50-word line |
| 3 Ne 27:14 LD | after | case←that → advmod←lifted | c | "after that" is a conjunction; produces the line ending "and after" |
| 3 Ne 27:14 LD | that | obl → mark←lifted | a | |
| 3 Ne 24:14 | that | pronoun → conjunction | a | |
| 1 Ne 7:4 | that, speak | → mark; advcl←gain | a, a | "insomuch that" |
| Hel 14:12 | that | pronoun → conjunction | a | "to the intent that" |

### CSA (`869bfa8`, `b96f9bf`)

| verse | word | was → now | verdict | reason |
|---|---|---|---|---|
| 1 Ne 7:15 LD | go | conj←say → conj←perish | c | a new command, not part of what "I say" |
| Mosiah 29:7 LD | knoweth | conj←behold → conj←fear | a | |
| 1 Ne 19:12 LD | rend | conj←saith → conj←come | a | continues the prophecy |
| Alma 5:17 LD | say | conj←imagine → conj←lie | a | |
| 3 Ne 5:20 LD | knew | conj←have → conj←brought | a | the aside belongs to "brought" |
| 3 Ne 18:25 LD | commanded (2nd) | conj←see → conj←commanded | a | |
| Alma 37:27 LD | keep | conj←command → conj←retain | d | inside the command, or a new statement? |
| 1 Ne 21:8 | helped | conj←saith → conj←heard | a | |
| Alma 10:5 | mistake | conj←said → conj←known | c | "I mistake" corrects the saying; it is not part of it |
| Alma 9:14 | cut | conj←see → conj←verified | a | |

### WH (`b907034`)

| verse | word | was → now | verdict | reason |
|---|---|---|---|---|
| Mosiah 8:14 LD | has | conj←man → relcl←man | b | series: UD hangs it on "commanded" |
| Mosiah 4:7 LD | are | conj←fall → relcl←mankind | b | series; verse is now one 48-word line |
| Mosiah 18:19 LD | spoken | conj←things → relcl←things | b | series |
| Mosiah 29:25 LD | given | conj←correct → relcl←laws | b | the pre-June parse was the UD one |
| 1 Ne 11:31 LD | afflicted | conj←beheld → relcl←people | b | series |
| 1 Ne 5:14 LD | preserved | conj←descendant → relcl←Joseph | b | series |
| 1 Ne 19:4 LD | gives (2nd) | conj←gives → relcl←plates | b | the pre-June parse was the UD one |
| Alma 32:42 | white | conj←sweet → relcl←fruit | b | the pre-June parse was the UD one |
| Hel 5:8 | fadeth | conj←eternal → relcl←desire | c | the antecedent is "treasure" |
| 3 Ne 20:16 | deliver | conj←lion → relcl←lion | c | "and none can deliver" is not a relative clause |

### and-that (`9190831`)

| verse | word | was → now | verdict | reason |
|---|---|---|---|---|
| Alma 34:8 LD | atone | conj←come → ccomp←know | b | series flattened |
| Jacob 2:2 LD | rid | conj←come → advcl←magnify | c | head chosen because it was on the line before |
| Alma 48:10 LD | live | conj←preparing → advcl←preparing | b | series flattened |
| 3 Ne 16:3 LD | hear | conj←received → ccomp←received | c | content of "commandment", a noun; only verbs were offered |
| Alma 34:37 LD | work | conj←remember → ccomp←remember | c | makes "work out your salvation" the thing remembered |
| Alma 30:27 LD | look | conj←glut → advcl←keep | a | result of keeping them down |
| 1 Ne 3:25 LD | great | conj←saw → ccomp←saw | b | series with "our property" |
| Mosiah 26:33 | judge | conj←have → advcl←wrote | b | proposer: "Per project rules, 'and that' continuation clauses must NOT be conj" |
| 3 Ne 29:6 | say | conj←wo → conj←deny | a | |
| Alma 7:3 | continued | conj←humbled → ccomp←find | b | series flattened |

### pure-that (`09f2834`)

| verse | word | was → now | verdict | reason |
|---|---|---|---|---|
| Alma 27:23 LD | protect | parataxis → advcl←set | a | purpose |
| 3 Ne 19:29 LD | purified | parataxis → ccomp←pray | d | what is prayed, or why? settled "per project rules" |
| 1 Ne 11:7 LD | behold | parataxis → ccomp←given | c | tells what the "sign" is; "given" takes no such clause |
| Hel 7:5 LD | commit | conj←get → advcl←get | c | "and, moreover, that" is a series; reason given was the prompt's false rule |
| 2 Ne 1:6 LD | come | parataxis → ccomp←prophesy | a | |
| Alma 17:16 LD | bring (1st) | conj → advcl←undertaken | a | purpose |
| Jacob 5:33 LD | preserve | parataxis → advcl←do | a | |
| Jarom 1:15 LD | kept | parataxis → advcl←deliver | a | |
| Alma 1:3 | ought (3rd) | conj←ought → ccomp←declaring | b | series flattened |
| Alma 17:11 | show | parataxis → advcl←Go | d | purpose of going, or of being patient? |
| Alma 55:9 | drink | parataxis → advcl←Give | a | |
| 1 Ne 8:17 | see | parataxis → advcl←cast | a | |

[f2]: <../../atu-method/1-method/framework.md#§2 The criterion — what licenses a standalone ATU>
[f21]: <../../atu-method/1-method/framework.md#§2.1 The bidirectional test (the guard)>
[f22]: <../../atu-method/1-method/framework.md#§2.2 The explicit-marker license (a grammatical licence, never a waiver)>
[r1]: <../1-method/colometry-canon.md#BOFM-R1: AICTP Formula Integrity>
[reg]: <../1-method/colometry-canon.md#§2.2 Marker Registry — BoFM instantiation>

`Audit-skippable per §7.3 (§7.4 — documentation only; no canon, no rule, no data)`

---

## Hostile check (Opus)

**What this is.** A second reader re-ran every count above with new scripts and re-read every cited
file and line. The scripts are in
`C:\Users\bibleman\AppData\Local\Temp\claude\d0c659a753c6255a\f9a8d221-1959-4218-973b-c31c8bd12c62\scratchpad\lever2-hostile\`.
None of them imports the reviewer's code. Each detector passes a planted good case and a planted bad
case before it reports. Nothing was written to the parse, the edition, the overrides or the baseline.

**Result.** Almost every number in the review reproduces. One causal claim is wrong: 3 Ne 27:14 was
traced to the wrong edit. Two file:line citations are stale, because the files changed after the
review was written. The review missed four things:

- 19 edits hang a word on a punctuation mark.
- 3 sentence breaks put back by the 2026-11-30 repair landed one word off.
- 2 edits sit in the parse file but never reach the engine.
- 40 more edits may have been mis-addressed by the merge applier's numbering shortcut.

### Verdicts on the review's claims

| # | claim (short) | verdict | evidence |
|---|---|---|---|
| 1 | 2,454 of 2,509 present; 9 reverted; 46 other | CONFIRMED | `5-machinery/scripts/lever2_review/hostile/h_ledger.py`: same per-commit table to the digit. Net 2,459 tokens in 1,603 verses; no changed token lacks a present edit. But 2 of the 2,454 never reach the engine (finding N4). |
| 2 | `7041a6d` 15 tokens / 13 verses + 54 splits; `1214e48` 1 | CONFIRMED | Same. 3 of the 54 split-backs are misplaced (N2). |
| 3 | class table | CONFIRMED (totals) | PTA 717/464, PDS 963/712, CSA 74, WH 17, and-that 30 and pure-that 150 match. The LDA / BDD / both split depends on the candidate list: with `candidates-*.json` I get 384 / 90 / 30, not 384 / 94 / 25. The "lines change" column reproduces (155, 102, 62, 13, 5, 7, 12, 19, 91). |
| 4 | wave-3 LDA never landed | CONFIRMED | All 37 rows of `data/parses/audit/lda-wave3-survivors.json` hold the baseline value at `79b4083`, at `10ce1eb` and today. BDD wave 3: 9 rows landed, 1 was already set, 1 did not land (the rollback the commit names). |
| 5 | four PDS waves; 2a entered with `53ddb1b`; 718 merged; 8,327 → 7,425 → 7,487 | CONFIRMED | `760517f` touches no `v0-cache` file. Merged verses 86 + 301 + 131 + 200 = 718. |
| 6 | "781 remain" is wrong | CONFIRMED; one cite stale | Chunks: 781 total, 781 returned, 499 with edits, 282 without; 482 gate pass, 17 gate fail. `4-process/01-pipeline-and-gates.md:37` is right. In `bofm-pending-decisions.md` the sentence ("two blind audits gate it … 781 earlier candidates remain") is at **line 57**, not 35. |
| 7 | the two-lens audit gated nothing shipped | CONFIRMED | `data/parses/audit/ud-pilot-path-compare.json`: 39 proposals, 1 Opus survivor, 38 killed. Propose-only path: `build_ud_correction_workflow_v2.py:6-9`, `build_ud_fullclass_workflow.py:21`. See N6. |
| 8 | every proposer prompt: "PROJECT RULES (these OUTRANK UD-v2…)" | CONFIRMED | The four cited lines are exact. All 15 shipped workflow families carry it. In the WH, and-that and pure-that files it reads "(outrank UD-v2 defaults on conflict)", in lower case, at line 9. |
| 9 | candidates from published lines; prior-line heads only; lens B | CONFIRMED | Every candidate carries `line_text` and `prior_line`. Heads offered: WH `prior_line_nouns`; and-that `prior_line_verbs` only; pure-that prior-line verbs and nouns. Lens B is at `build_ud_audit_workflow.py:116-119`. Fairness: each of these prompts also gave REJECT conditions and "Conservative bias". |
| 10 | hand review 40 / 27 / 19 / 6 of 92 | UNVERIFIABLE (one reader) | My independent sample of 32 gives close overall rates (below). It disagrees on WH. |
| 11 | three prompt rules contradict UD (pp. 276, 277, 279; table p. 266) | CONFIRMED | Read from the PDF: "the first conjunct in the linear order is by convention always treated as the parent…" (p. 276); ex. (24) "And they left" (p. 277); "whether or not there is punctuation" (p. 279); the ccomp definition (p. 266). |
| 12 | stripped reparse 14 / 46 / 26; per-class rates | CONFIRMED (edit and base columns) | Fresh reparse, offsets kept by blanking marks. **Control:** reparsing the original text reproduces the pre-June value for 2,451 of 2,452 edits, which validates the machinery. Under the reviewer's rule: edit 341 (14%), base 1,147 (47%); CSA 34, BDD 14, PDS 14, pure-that 14, LDA 13, PTA 13, WH 12, and-that 0. Requiring head **and** label: 316 (13%), with PTA 11% and pure-that 10%. The "neither 26%" column depends on how partial matches are counted; mine is 17%. |
| 13 | llm-direct 30 / 34; per class | CONFIRMED, slightly generous | Alignment 98.8% (same). Head and label both required: 697 (28%) agree with the edit, 819 (33%) with the base. BDD 69% (review 74), CSA 62, pure-that 41% (review 50), PTA 44, LDA 39, WH 24, and-that 10, PDS 4. The gap comes from `5-machinery/scripts/lever2_review/stage1/evaluate.py:115-116`, which counts a label-only edit as supported when the label matches, whatever the head. The ranking of classes is unchanged. |
| 14 | 417 parataxis relabels 23 / 26 / 51; 284 conj, 75% keep conj | CONFIRMED | 423 parataxis relabels: 97 keep parataxis / 109 take the edit's label / 217 other. 278 conj relabels: 213 (77%) keep conj; and-that 25 of 28. |
| 15 | 552 complement labels; `seam_sim.py:248-249`; 15% / 33% | CONFIRMED; cite stale | 552 exact. Stripped parse: 82 (15%) under the reviewer's rule, 63 (11%) strict. llm-direct, strict: 172 (31%). `seam_sim.py:248-249` was right at `85ee6d3`. `cc980af` (2026-12-02 11:29, after the review ran) moved the bar to **:251-252**, added a second complement bar at :259, and put the speech-verb parataxis rule at :255. The review's ":248-253" in Q4 is stale too. |
| 16 | PDS: variant A keeps the split 57%; variant B matches the edit 34% | CONFIRMED | A: base 549 of 961 (57%). B: edit 316 (33%); same label, other head 281 (29%). |
| 17 | 86 cross-sentence edits in 59 verses; 48 of 789 odd heads | CONFIRMED (small definitional drift) | 85 point into an earlier sentence and 1 into a later one: 86 in 59 verses. Root re-attachments still present: 779; the review's 789 includes ones changed again later. Labels: conj 608, parataxis 68, advcl 50, ccomp 42. 50 have a pronoun, name, function word, auxiliary or punctuation as the new head. `ud_apply_pds.py:14-15, 21-26` is quoted correctly. "The 5 in the sample are all wrong" was not re-judged; my sample's one cross-sentence PDS edit (Mosiah 15:18) is also wrong. The "floor" is real (N5). |
| 18 | 19,591 vs 19,388; 383 verses; 6,604 / 6,604 | CONFIRMED | Fresh in-memory runs give the same: 99 more / 267 fewer / 17 same count. **What was compared:** `generate()` on the live `v0-cache` against `data/text-files/v5-published/*.txt`. Exact equality, not just after trimming spaces. It does **not** test `books/*.html`, the site. A spot check shows `books/3nephi.html:5192` carries the 3 Ne 27:14 line. The net −203 includes the 16 November token edits, not June alone. |
| 19 | 26 two-sentence lines, all PDS; 4 Ne 1:41 | CONFIRMED | 24 → 40 verses; 26 occur only with the live parse, all 26 PDS-merged. 4 Ne 1:41 is one 37-word line. |
| 20 | 3 Ne 27:14 "…and after", caused by the BDD edit labelling "after" an adverb | **WRONG (cause)** | The line, `11-3_nephi…:3287`, and its absence on the pre-June parse are confirmed. Ablation in a scratch cache (`5-machinery/scripts/lever2_review/hostile/h_ablate.py`): undoing only the "after" edit leaves the line as published. Undoing only "that" obl→mark (the edit Appendix A grades **(a) grammar**) removes it. Undoing both restores the pre-June lines. Undoing the pure-that edit on "lifted" (`09f2834`) leaves "and after" on a line by itself. Both BDD edits are in `10ce1eb`. The necessary edit is the one judged correct, which is the review's own point that a parse fix is not a line fix. |
| 21 | 55 defective (40 interleaved + 15 label faults); no loops, no out-of-range heads, no repeated ids | CONFIRMED | `5-machinery/scripts/lever2_review/hostile/h_tree.py` catches planted loop, out-of-range head, duplicate id, both multi-root kinds and both label faults. WORK: 7,487 sentences, 55 defective; none of the structural kinds. |
| 22 | all 55 from the four PDS commits; pre-June 0; after June 111 | CONFIRMED | 52 verses (55 sentences), first defective at 93469eb 5, 53ddb1b 24, 64b4703 7, 79b4083 16 (verses). `09f2834`: 111 (94 multi-root, 12 loops). The review contradicts itself: Q4 says the June gate "let 106 malformed trees through" (the `7041a6d` commit's figure); Q3 says 111. |
| 23 | 4 load-time loops from `_repair_desiderative_would`, on the pre-June parse too; llm-direct 2nephi 8 repeated ids | CONFIRMED | Engine-loaded parse: loops at 2 Ne 1:12 and Mosiah 4:11, 4:24, 4:26. Replaying the repairs one at a time, each loop appears at the WLD step. The same 4 appear with the pre-June cache. No restarted ids inside a sentence. `parse_repair.py:80`, `:120-121`. |
| 24 | llm-direct: 218 malformed, 121 text≠words (Mormon 90); the gate reads it | CONFIRMED | Exact: 8,260 / 218 / 121 / 90. `line_mapping.py:44`; the hook (`.git/hooks/pre-commit:30`) sets no `BOFM_CONLLU_DIR`; 22 colometry validators call `book_paths`. Also defaulted in `violation_diff.py:167` (the a7 per-violation tool) and `validate_m4_bofm_1_subject_orphan.py:456`. |
| 25 | crossings 1,381 / 868 → 1,711 / 950 | CONFIRMED | Exact, counting non-punctuation arcs. Including punctuation: 2,071 → 2,659. A merge creates new crossing opportunities, so part of the rise is mechanical. |
| 26 | RULES blocks not fit to reuse | UNVERIFIABLE (judgment) | Its citations check out: `framework.md:75` (the corollary addresses binding rules), `:50` (restrictiveness per instance, "In doubt → v3/v4"), `atu-method/method-decision-log.md:95` (m86). |
| 27 | parse prompts should not quote colometry rules | UNVERIFIABLE (recommendation) | — |
| 28 | a rerun needs a tree gate, explicit addresses, a line-blind reader | UNVERIFIABLE (recommendation) | Supported by N1, N2 and N5. |
| 29 | order: Option 2, then a61 (a); pre-June as fallback | UNVERIFIABLE (recommendation) | — |
| 30 | NEEDS RULING: 712 merges, series convention | UNVERIFIABLE (a request) | Its numbers hold (712; conj relabels 278 by my count). |
| 31 | four wiki questions | UNVERIFIABLE | — |

### Independent hand review

**Sample.** 32 token edits: 4 per class, seed 7331, one edit per verse. The 92 verses the review
sampled were excluded. The sample is not weighted toward verses whose lines change (`5-machinery/scripts/lever2_review/hostile/h_sample.py`).
One reader, verdicts as defined in the task.

| class | mine G / R / W / U (of 4) | review G / R / W / U |
|---|---|---|
| PTA | 2 / 1 / 1 / 0 | 7 / 2 / 2 / 1 of 12 |
| PDS | 0 / 3 / 1 / 0 | 2 / 11 / 3 / 0 of 16 |
| LDA | 1 / 0 / 1 / 2 | 8 / 0 / 2 / 2 of 12 |
| BDD | 2 / 0 / 2 / 0 | 7 / 0 / 3 / 0 of 10 |
| CSA | 1 / 0 / 1 / 2 | 7 / 0 / 2 / 1 of 10 |
| WH | 3 / 1 / 0 / 0 | 0 / 8 / 2 / 0 of 10 |
| and-that | 1 / 2 / 1 / 0 | 2 / 5 / 3 / 0 of 10 |
| pure-that | 3 / 1 / 0 / 0 | 7 / 1 / 2 / 2 of 12 |
| **all** | **13 (41%) / 8 (25%) / 7 (22%) / 4 (12%)** | 40 (43%) / 27 (29%) / 19 (21%) / 6 (7%) |

Four classes per cell is too few for class rates. The overall rates agree. One class disagrees: **WH
is not "ruling-driven almost throughout"**. Three of my four WH edits fix a wrong Stanza attachment
outright: Ether 3:19, Alma 22:27 and Hel 8:3. Between the two samples, 14 of WH's 17 verses have
been read: 3 grammar, 9 ruling-driven, 2 wrong. The review drew two thirds of its sample from
line-changing verses, which in WH are the flattened series.

Items (G grammar, R ruling-driven, W wrong, U undecided):

- **BDD.** Alma 7:1 "the first time **that** I have spoken", obl:unmarked → mark: **W**. The clause
  stays `acl:relcl`, and UD attaches a relative pronoun by its function (paper p. 278, ex. 28); the
  base was the UD analysis. Omni 1:11 "written" → "that (which)": **G**. Mosiah 29:27 "the time
  **that**", obj → mark: **W** (base and edit both wrong). Alma 33:21 "that ye might be healed",
  obj → mark: **G**.
- **CSA.** 2 Ne 29:7 "and I bring forth my word" → conj of "rule": **U** (content of "know", or a
  new statement). Alma 51:33 "sleep had overpowered them" → conj of "stole": **U**. 2 Ne 26:2
  "there shall be great wars" → conj of "pass": **G**. 3 Ne 12:32 "causeth" → conj of "put": **W**
  ("whosoever shall put away his wife" is the subject of "causeth"; the two are not coordinated).
- **LDA.** 2 Ne 25:12 "behold" → discourse of "reject": **G**. 1 Ne 16:2 "the guilty taketh"
  → parataxis of "testified": **U**. Alma 7:9 "for behold, the kingdom of heaven is at hand" →
  parataxis of "walk": **W** (it gives the reason for "Repent"; the last imperative was chosen for
  distance). 1 Ne 17:40 "wherefore he did bring them out" → conj of "remembered": **U**.
- **PDS.** Mosiah 15:18 "For" → mark of "is" in the previous sentence: **W**. Ether 1:42, Mosiah
  20:14 and 1 Ne 2:12 sentence merges: **R**. Mosiah 20:14's merged sentence still has three
  roots.
- **PTA.** Ether 3:4 final "." → root: **G**. 3 Ne 4:7 "being dyed" → conj of "armor": **G**.
  Alma 30:54 "that the curse might be taken" → ccomp of "besought" (purpose of "pray" is the
  natural reading; symmetry chose the edit): **R**. 3 Ne 19:23 "that we may be one" → parataxis of
  "pray": **W** (a purpose clause with "that" is advcl).
- **WH.** Mosiah 2:4 "and who had delivered" → relcl of "God": **R** (series flattened). Ether 3:19
  "which, when he saw, he fell" → relcl of "finger": **G**. Alma 22:27 "and which was divided" →
  relcl of "land": **G** (base: conj of "sent"). Hel 8:3 "which cannot be written" → relcl of
  "things": **G** (base: ccomp).
- **and-that.** Alma 41:2 "that the soul … should be restored" → csubj: **G**. Hel 1:26 "but that
  they would attack" → ccomp of "supposed": **R** (UD: conj of "come"). Alma 23:3 "but that it might
  go forth" → advcl of the "go" in the verse's first clause: **W** (base conj of "have" was the UD
  one). Alma 25:6 "and that he gave great power" → ccomp of "believe": **R**.
- **pure-that.** Alma 31:22 "and that he did not lead them" → ccomp of "thanking": **R**. Alma 44:7
  "that ye may become extinct" → advcl: **G**. Ether 3:22 "that no one can interpret them" →
  advcl of "seal": **G**. Mormon 3:10 "that they would go up to battle" → ccomp of "swear": **G**.

### New findings (not in the review)

- **N1. 19 present edits hang a word on a punctuation mark** (`5-machinery/scripts/lever2_review/hostile/h_extra.py`). 18 are PDS: for
  example Alma 32:37 "And" → ":", 2 Ne 26:30 "have" → ";", Mosiah 12:2 "prophesy" → "!", Alma 56:9
  "For" → ".". One is pure-that: Alma 41:2, where the second "restored" is ccomp of a comma. These
  are mis-addressed heads, the applier fault Q2e describes. Neither the tree check nor the "48 odd
  heads" count (root re-attachments only) sees most of them.
- **N2. The 2026-11-30 repair put 3 sentence breaks in the wrong place.** Of the 54 verses
  `7041a6d` split back, 3 got a boundary the pre-June parse never had: 2 Ne 26:7 ("…For | I,
  Nephi"), Mosiah 15:18 ("…this is not all. For | O how beautiful") and Alma 16:5 ("…, | knowing").
  Two live sentences now end on "For". None of the three changes a published line today. They are
  parse defects outside the 55.
- **N3. 3 Ne 27:14 was traced to the wrong edit** (claim 20, above).
- **N4. "Present" does not mean "in effect".** `bofm_generate.py:256-261` re-parses the 4
  Skousen-restored verses at load and throws their cache entries away. 2 PDS edits (Ether 1:43,
  `53ddb1b`) sit in the parse file but never reach the engine.
- **N5. The applier's numbering shortcut probably reaches past the 86.** Across the four PDS
  survivor files, 40 HEAD edits on words in a later sentence give a head number larger than the
  first sentence's length. `ud_apply_pds.py:121-135` applies that number untranslated, so the head
  lands inside a later sentence at the wrong position unless the proposer happened to count in
  merged numbering. These 40 have not been hand-checked; they are the uncounted part of the
  review's "86 is a floor". 91 HEAD edits on non-root words in later sentences were checked against
  the proposer's rationale. In 34, the rationale names only the word the number points to in the
  word's own sentence, never the word it landed on. In 2 Ne 30:1, four heads meant for "perish"
  landed on "I".
- **N6. The pilot measured the path the mass runs used, and it did poorly.** In
  `data/parses/audit/ud-pilot-path-compare.json`, path A (propose-only plus mechanical gate) passed 38 proposals, and
  17 of them were "regressions_vs_arbiter". The arbiter was the retired gold and the overrides, so
  this is not an accuracy figure, but it was the evidence on hand when the propose-only path went
  corpus-wide.
- **N7. Witness rule.** `5-machinery/scripts/lever2_review/stage1/evaluate.py:115-116` scores a label-only edit as supported if the witness
  has the edit's label, whatever head it gives. Strict scoring lowers pure-that (llm-direct 50% →
  41%) and BDD (74% → 69%). No conclusion changes.
- **N8. The record moved while the review was being written.** `cc980af` and `eb175ac` (11:25 and
  11:29 today) shifted `seam_sim.py`, and `75f6557` (11:10) shifted `bofm-pending-decisions.md`. Re-cite
  claims 6 and 15 before the review is committed.
- **N9. Small.** 22 of the 2,454 "token edits" only move a punctuation mark (PTA 16, PDS 4, LDA 2;
  for example Ether 3:4's final "."). `7041a6d`'s own message says 106 damaged trees and "55
  continuous multi-root merges split back". I count 111 and 54.

**Checks for "zeros" and identity claims.** "No loop / out-of-range / repeated id" was run with a
checker that catches each one planted. The loaded-parse check caught a planted loop built from the
engine's own `Tok` objects. "6,604 of 6,604" compares the in-memory `generate()` output with the
`v5-published` text files, exactly; it says nothing about `books/*.html`. llm-direct is never read
as the live parse by the engine: `llm_direct_load.py` exists but nothing imports it. It is read as
the parse by the gate's validators and by `violation_diff.py`.

**The edition moved during this check.** At 11:40 today another session regenerated the
`v5-published` files and `books/*.html`. Those changes are staged, not committed: 23 files,
including `bofm_decisions.py`. Claims 18–20 were verified against the files as they stood at 11:27,
the time of my in-memory runs. In the staged files:

- The 3 Ne 27:14 line is still published, now at `11-3_nephi…:3292`, not :3287.
- 4 Ne 1:41 is still one line.
- The totals 19,388 lines and 6,604 identical verses have not been re-measured against the staged
  edition.

The parse (`data/parses/`) is untouched by the staged set.

**Bottom line.** The review's numbers hold. Its recommendation to repair structure first is
strengthened, not weakened. N1, N2 and N5 add at least 19 plus 3 mechanical defects of the same
kind, and up to 40 more. One correction is needed before it goes to Stan: 3 Ne 27:14 is caused by
the "that"→mark edit the review graded correct, not by the "after" edit. Two citations need
re-pointing: `bofm-pending-decisions.md:57` and `seam_sim.py:251-252`.
