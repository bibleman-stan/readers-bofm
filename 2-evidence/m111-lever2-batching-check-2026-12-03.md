# m111 (b) step 1: lever-2 batching check (2026-12-03)

**Question (atu-method, Stan's m111 (b)):** do the readers answer the same when they get 20 questions per call as when they get one? The held-out trial at 20 per call goes ahead only if batching does not hurt.

**Setup.** 100 closed questions from the PPCHE gold (AV 1611 + Tyndale), with punctuation removed and one word bracketed:
- C1: which member of a series does this word join (the first member or the one before it)? 50 questions.
- C2: which verb heads the shared-subject run? 50 questions.

Worked examples come from OT gold. Two readers, Sonnet and Opus, each answered all 100 in five batches of 20 (10 runs). Each also answered 20 of the same questions one per call (40 runs), so there were 50 runs in all. Script: `5-machinery/scripts/ppche/lever2_trial.py` (`prepare`, `score`). The questions and answers stay private with the PPCHE substrate.

## Result

| reader | same answer, batched vs single (20 paired) | right on the paired 20: batched / single | batched, all 100 right |
|---|---|---|---|
| Opus | 19 of 20 (95%) | 17 / 18 | 93 |
| Sonnet | 18 of 20 (90%) | 17 / 15 | 87 |

Batching does not degrade either reader. Opus's single-call score sits one question above its batched score and Sonnet's two below, which is noise at n = 20. The batched score over all 100 is the stronger figure.

The three answers that changed:
- **Sonnet, Q005 and Q014.**
- **Opus, Q025.**

Q005 and Q025 are among the questions the readers flagged as having options that don't fit. That happens when Stanza's misparse put the true partner outside the offered options. Q005 ("reach … and thrust"): the true partner, the second "reach", was not offered. Q025: the true head is outside the four options.

**Where both readers agree, against Stanza's own call** (batched arm):

| check | questions | Stanza wrong | readers agree | of the agreed: fixed | broke |
|---|---|---|---|---|---|
| C1 series membership | 50 | 18 | 46 (92%) | 16 | 0 |
| C2 shared-subject head | 50 | 18 | 46 (92%) | 12 | 0 |

"Fixed" means both readers gave the gold answer where Stanza had it wrong. "Broke" means both readers moved off an answer Stanza had right.

## Known weakness, for the held-out trial

The options come from the parse. When Stanza's misparse leaves the true answer out of the offered options, the reader can only pick the least-bad option or answer "unsure". The readers flagged this on Q009, Q013, Q020, Q024, Q025, Q034, Q037 (batched) and Q005 (single). The held-out trial should report these separately rather than score them as reader errors.

## Next

Under m111 (b) the held-out C1 + C2 trial goes ahead at 20 per call. The BoFM run is not covered by m111.
