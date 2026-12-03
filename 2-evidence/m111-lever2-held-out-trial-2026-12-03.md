# m111 (b): lever-2 held-out trial (2026-12-03)

**Question (Stan's m111 (b); atu-method's go on 733b8e8):** can two AI readers answer the closed coordination questions well enough to correct the parse? This is the gate a class must pass before it runs on the Book of Mormon. The BoFM run is **not** covered by m111; it needs Stan's separate approval.

**Setup.**
- Questions: every New Testament question from the PPCHE gold (AV 1611: John, Acts 1–17; Tyndale's NT), plus every question from the PPCEME e2 sermons and histories (Hooker, Smith; Hayward, Stow, by the corpus's own genre field).
- C1, series membership: does this member join the first member of its list or the one before it?
- C2, shared subject: which verb heads the shared-subject run?
- Format: unchanged from the batching check (733b8e8). Punctuation is removed and one word is bracketed. Worked examples come only from OT gold. Options are built from Stanza's own tags and heads, never the gold's.
- Calls: 18 test questions plus 2 blind calibration items per call, 104 calls per reader, Sonnet and Opus (208 runs). A reader's call that misses either calibration item is not counted.
  - The calibration items are Gen 13:2 "in cattle, in silver, and in [gold]" (flat) and Gen 4:1 "… and bare Cain and [said]" (nested). They are built from the gold tree and kept out of the example pool.
- Script: `5-machinery/scripts/ppche/lever2_trial.py full` / `score-full` (fff3c65). Questions and answers stay private with the PPCHE substrate (CC BY-NC-SA).

**Calibration:** Opus missed it in 0 of 104 calls, Sonnet in 1 of 104 (that call is not counted).

## Result

On questions whose options include the gold answer:

| set | class | questions | Stanza wrong | readers agree | fixed | broke | fixed:broke | coverage |
|---|---|---|---|---|---|---|---|---|
| NT | C1 | 481 | 131 | 431 (90%) | 88 | 5 | 88:5 | 67% |
| NT | C2 | 906 | 264 | 829 (92%) | 173 | 13 | 173:13 | 66% |
| e2 | C1 | 28 | 11 | 26 (93%) | 7 | 0 | 7:0 | 64% |
| e2 | C2 | 39 | 17 | 34 (87%) | 9 | 0 | 9:0 | 53% |

- **fixed**: both readers gave the gold answer where Stanza was wrong.
- **broke**: both readers left an answer Stanza had right.
- **coverage**: fixed ÷ Stanza's wrong calls on these questions.

**Gate (design §4 and atu-method's terms): both classes pass.**
- C1: NT 88:5 (needs ≥ 3:1), agreement 90% (needs ≥ 85%), e2 7:0 (not net negative).
- C2: NT 173:13, agreement 92%, e2 9:0.

## Questions whose options miss the gold answer

When Stanza's misparse puts the true partner or head outside the options, no reader can be right. These questions are scored not-fixed, never as reader errors:

| set | class | options miss the gold | Opus answered | Sonnet answered |
|---|---|---|---|---|
| NT | C1 | 219 of 705 (31%) | least-bad 179, said not offered 6, unsure 34 | least-bad 214, said not offered 1, unsure 3 |
| NT | C2 | 124 of 1,038 (12%) | least-bad 88, said not offered 5, unsure 31 | least-bad 119, unsure 4 |
| e2 | C1 | 22 of 50 (44%) | least-bad 20, unsure 2 | least-bad 22 |
| e2 | C2 | 24 of 64 (38%) | least-bad 17, said not offered 1, unsure 6 | least-bad 21, unsure 1 |

**Coverage counting these.** Every one of these questions is a Stanza error. Counting them, the agreed answers fix:
- NT C1: 88 of 350 Stanza errors (25%);
- NT C2: 173 of 388 (45%);
- e2 C1: 7 of 33;
- e2 C2: 9 of 41.

The gate passes on precision, but this is the class's ceiling as built.

**Proposal for the BoFM round** (atu-method's trigger: over 10%): add an option "none of these: name the word" to both classes. Do not add it mid-trial. The share is 31% for C1 and 12% for C2. Readers already tend that way: Opus answered unsure 65 times on the NT questions of this kind, and Sonnet nearly always picked the least-bad option. The named word would be scored as its own answer.

## Churn: agreed changes across all questions (atu-method's rescoring for m115)

A BoFM run applies every agreed answer that differs from Stanza's call. Each such change is one of three kinds:
- **fixed**: wrong to right;
- **broke**: right to wrong;
- **churn**: wrong to a different wrong.

No gate on BoFM can see churn. The table uses the same answers as above, with Sonnet's failed-calibration call excluded:

| set | class | options | questions | agree with Stanza | fixed | broke | churn | disagree or unsure |
|---|---|---|---|---|---|---|---|---|
| NT | C1 | gold offered | 481 | 338 | 88 | 5 | 0 | 50 |
| NT | C1 | gold not offered | 218 | 108 | 0 | 0 | 42 | 68 |
| NT | C1 | **all** | 699 | 446 | 88 | 5 | 42 | 118 |
| NT | C2 | gold offered | 906 | 638 | 173 | 13 | 5 | 77 |
| NT | C2 | gold not offered | 123 | 44 | 0 | 11 | 26 | 42 |
| NT | C2 | **all** | 1,029 | 682 | 173 | 24 | 31 | 119 |
| e2 | C1 | all | 50 | 32 | 7 | 0 | 3 | 8 |
| e2 | C2 | all | 61 | 32 | 9 | 1 | 5 | 14 |

**Counting churn as broken**, NT C1 is 88 : 47 (1.9:1, under the 3:1 gate) and NT C2 is 173 : 55 (3.1:1, borderline). Churn is material for C1, so the format should be re-tested before any BoFM run (m115).

**A C2 question-builder flaw.** C2's options are the last four verbs before the bracketed word. Stanza's own head is added only when it is tagged VERB. So Stanza's own call is not among the options on 42 NT C2 questions (4%): 22 where Stanza was right and 20 where it was wrong (e2: 2 and 5). Where Stanza was right, the readers can only change it. That is the source of the 11 "broke" among C2's gold-not-offered questions.

**Not dropped.** No built question was dropped. The builder asks only where it can form at least two options, so a two-member coordination, or a run with fewer than two earlier verbs, is outside the class rather than a loss.

**A BoFM run at this size:** C1 4,115 + C2 3,011 = 7,126 questions. At 18 + 2 per call that is 396 calls per reader, or 792 runs for two readers.

## Next

- The BoFM run needs Stan's approval; the trial does not license it.
- m115 (atu-method e3824f9, open with Stan). The recommendation is to fix the format first: add "none of these: name the word" and always offer Stanza's own call. Then re-test on this held-out set, counting churn as broken, and run BoFM only for a class that passes.

## m115 (a) re-test in the fixed format (2026-12-03)

Stan: "m115 - a" (atu-method 943db90).

**What changed in the format** (`lever2_trial.py full2` / `score-full2`, 5e766a8):
- Stanza's own call is always an option.
- A reader may answer "N:" and the right word.
- Churn and broke both count against fixed.

**What stayed the same:** the held-out set, 18 test + 2 calibration questions per call, and the two readers. That makes 104 calls × 2 = 208 runs, all 208 answer files checked against their batch ids. Calibration was missed in 0 calls (Opus) and 2 calls (Sonnet); those calls are not counted.

| set | class | questions | agree with Stanza | fixed | broke | churn | disagree or unsure | fixed : (broke + churn) | agreement |
|---|---|---|---|---|---|---|---|---|---|
| NT | C1 | 687 | 392 | 131 | 9 | 25 | 130 | 131 : 34 (3.9) | 81% |
| NT | C2 | 1,023 | 661 | 181 | 14 | 25 | 142 | 181 : 39 (4.6) | 86% |
| e2 | C1 | 48 | 23 | 12 | 0 | 2 | 11 | 12 : 2 | — |
| e2 | C2 | 63 | 33 | 7 | 1 | 5 | 17 | 7 : 6 | — |

**Gate:**
- **C2 passes:** 4.6:1, agreement 86%, and e2 7 against 6.
- **C1 fails on agreement (81%, under 85%).** Under m115 a class that fails is dropped, not re-tuned.

**Where the gold is not among the options** (the readers may now name it):

| set | class | questions | agree with Stanza | fixed | broke | churn | disagree or unsure | named a word (Opus / Sonnet) |
|---|---|---|---|---|---|---|---|---|
| NT | C1 | 213 | 58 | 44 | 0 | 22 | 89 | 122 / 58 |
| NT | C2 | 102 | 32 | 10 | 0 | 17 | 43 | 41 / 20 |
| e2 | C1 | 20 | 5 | 5 | 0 | 2 | 8 | 10 / 7 |
| e2 | C2 | 22 | 7 | 0 | 0 | 4 | 11 | 5 / 2 |

**C1's disagreement sits almost entirely here.** Opus names a word about twice as often as Sonnet. Where the gold is offered, C1 agrees on 433 of 474 questions (91%).

**Coverage** (fixed ÷ all of Stanza's wrong calls):
- NT C1: 131 / 339 (39%), up from 25%;
- NT C2: 181 / 365 (50%), up from 45%;
- e2 C1: 12 / 31;
- e2 C2: 7 / 39.

**Next under m115 (a):**
- C2 runs on the Book of Mormon.
- The answers become a proposed v0-cache overlay only.
- atu-method runs the two-lens audit before anything enters v0-cache.
