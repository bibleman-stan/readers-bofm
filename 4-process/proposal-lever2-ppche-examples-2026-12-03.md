# Proposal: PPCHE gold as worked examples for lever-2 parse corrections (design, not built)

Asked by atu-method on m109's measurement (c013e2e): *"a short design first, not a build: how AV/Tyndale
gold sentences would be retrieved by construction … and given to the LLM correction pass as examples,
and how each correction class would be scored against held-out gold before it touches v0-cache."*
Status: **for atu-method's review. Nothing runs until it is approved.**

## Why this, not a rule or a parser

m109 (`2-evidence/m109-ppche-stanza-measurement-2026-12-03.md`) found Stanza's errors on BoFM-register
English concentrated in coordination: in the 1611 AV a conjunct gets the right head 64% of the time, and
a series has every member right 42% of the time. The obvious mechanical repair, flattening every
chained conjunct onto the first, breaks more than it fixes on the gold (AV 77 fixed, 110 broken), because
many of Stanza's chains are real nested coordinations. Telling those apart needs judgment per instance:
lever 2's job. The AV and Tyndale gold, 148,488 hand-parsed tokens in BoFM's register, can show the
judgment by example.

## 1. Correction classes (each a detector on the BoFM parse, a closed question, a gold score)

| class | detector on the Stanza parse | the closed question put to the reader |
|---|---|---|
| C1 series membership | a `conj` whose head is itself a `conj` (a chain), or a head with 2+ `conj` | for each later member: does it join the first member (one flat series) or the member before it (a nested pair)? |
| C2 shared-subject clause | a `conj` verb with no subject of its own, after 2+ candidate verbs | which earlier verb's subject does it share (the candidates listed)? |
| C3 speech frame | a clause after a say-verb (`ccomp` / `parataxis` / `conj` under or near it) | is it the speech (under the say-verb) or a coordinate of the narrative? |
| C4 fronted frame | an `advcl` / `obl` before a verb, with 2+ verbs after it | which verb does it frame? |

Every question is a choice among heads the detector lists, never a free re-parse: an answer can only move
one arc to a listed candidate, so a correction cannot break the tree elsewhere (the a61 tree-validity
gate still runs).

## 2. Retrieval: which gold sentences go in the prompt

- **Index.** Every AV and Tyndale gold sentence (`ppche-work/gold`, the rebuilt sentences) is given a
  signature per construction it contains, computed from the gold tree:
  - C1: number of members; members' word class; the shared opener ("in X, in Y, and in Z"; "the X, and
    the Y"); whether any member is nested (a member with its own conj);
  - C2: length of the shared-subject run (the `*con*` chain), and whether an own-subject clause breaks it;
  - C3: the say-verb, whether the speech has its own coordination, and its punctuation-free shape;
  - C4: the frame's type (when / as / after clause, time or place phrase) and the number of verbs after.
- **Query.** The same signature is computed for the BoFM instance from the Stanza parse (whose structure
  is in question, so only the surface parts are used: member count by coordinator, openers, word class
  of the words after each coordinator, say-verb lemma).
- **Ranking.** Exact signature match first, then shared function words (the coordinator, the repeated
  preposition, the say-verb), then length within ±50%. AV before Tyndale (BoFM's register).
  **k = 4** examples per question: 2 that resolve one way, 2 the other where the gold has both (so the
  reader sees the contrast, not a single pattern to copy).
- **Shown as**: the gold sentence in standardised spelling, the member words bracketed, and the gold
  answer in words ("'gold' joins 'cattell': one series of three"), not raw trees. The licence allows this
  use (non-commercial, not published); no example is written into the repository.

## 3. Readers and acceptance on BoFM

As a61: two line-blind readers answer each question independently on punctuation-stripped text (m95);
a correction is accepted only when both agree, and is written to an overlay
(`data/text-files/v3-adjudication/`, like `data/text-files/v3-adjudication/a61-parse-overlay.json`), never straight into
`v0-cache-conllu`. The simulation reads the overlay; v0-cache changes only through the shipping gates.

## 4. Scoring each class on held-out gold before it touches BoFM

- **Split.** Examples come only from the AV Old Testament samples and Tyndale's Old Testament; the test
  set is the AV New Testament (John, Acts 1-17) and Tyndale's New Testament. No test sentence, and no
  verse parallel to one (AV vs Tyndale of the same verse), may appear as an example.
- **Run.** The full pipeline - detector, retrieval, two readers, agreement - runs on the test sentences'
  Stanza parses exactly as it would on BoFM, and every accepted correction is scored against the gold.
- **Gate, per class:** fixed ≥ 3 × broken on the test set; no class-external arc changes (by
  construction); readers' agreement ≥ 85%; and the same pass on a second, non-biblical test (PPCEME e2
  sermons and history, the closest prose genres) does not go net negative. A class that fails is not run
  on BoFM. The blanket flattening repair fails this gate already (77 / 110), which is the point of it.
- **Calibration items** mixed in blind, as a70: for C1, "in cattell, in siluer, and in gold" (flat, must
  come back flat); a nested pair the gold marks nested (must come back nested). A reader that misses
  calibration is not counted.

## 5. Then BoFM, then the line gates

A class that passes runs on BoFM's flagged instances → overlay → `seam_sim` measured with and without it
(verses changed; breaks added, removed, moved; anchors and must-nots) → the two-lens audit → Stan's
judgment where lines move in his test passage → v0-cache under the shipping gates.

## Open for atu-method

1. Are C1-C4 the right first classes, or should C3 (speech) wait on the converter's speech-internal fix
   (re-measured in the m109 rerun now running)?
2. The gate's 3:1 fixed-to-broken ratio is a proposal; the verb-on-noun repair's AV result (13 / 6) would
   fail it, which may be right for a mechanical repair but is a judgment call.
3. Two readers per question costs about 2 × (BoFM instances + test-set instances) calls; counts per class
   come from the detectors once approved.
