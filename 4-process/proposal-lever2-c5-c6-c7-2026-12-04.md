# Proposal: lever-2 C5 + C6 + C7 trial on PPCEME (design approved by atu-method 2026-12-04 with the changes below; not yet built)

**Rulings:**
- m112 (a): C5, "purpose or complement?".
- m128: C6, relative clauses (Stan: *"Let's do the relative clause trial"*).
- m129: C7, *-ing* clauses (*"m129, 125, 126 - all yes"*).

**Format:** m115 (a)'s fixed format, unchanged:
- Stanza's own call is always one of the options.
- "None of these: name the word" is always offered.
- Questions are punctuation-stripped (m95).
- The question comes from Stanza's own tags and heads, never the gold's.
- Answers are scored fixed / broke / churn against the gold: fixed = Stanza wrong and both readers right; broke = Stanza right and the readers wrong; churn = Stanza wrong and the readers wrong in another way.
- The tool is `5-machinery/scripts/ppche/lever2_trial.py`, extended by one question builder per class. Its calibration asserts stay as they are.

**Trial only:** a Book of Mormon run needs its own approval once a class passes (m112, m128, m129).

## Label counts (PPCEME release 4, `.psd`, counted 2026-12-04)

| label | Bible files (AV + Tyndale, OT + NT, all parts) | class |
|---|---|---|
| CP-REL | 896 | C6 relative |
| CP-REL-SPE | 1,721 | C6 relative (inside direct speech; same option as CP-REL) |
| CP-FRL | 23 | C6 free relative |
| CP-CLF | 9 | C6 cleft |
| CP-THT | 335 | C6 negative (a content clause) / C5 complement when it has *may / might* |
| IP-PPL | 476 | C7 |
| RRC | 222 | C7 (a reduced relative: describes the noun) |
| IP-INF-PRP | 111 | C5 purpose infinitive |
| CP-ADV | 796 | C5 purpose only when *that … may / might* (purpose_eval's phrase marks) |

CP-FRL and CP-CLF are too few to gate on their own. They are reported, and they count inside C6's totals.

## The three classes

**C5: purpose or complement?** (m112)
- Detector on the Stanza parse:
  - a to-infinitive after a verb or noun, Stanza deprel advcl / xcomp / ccomp / acl;
  - or a *that … may / might / should* clause after a verb.
- Question: "Is [clause] (A) why [governor] is done — its purpose ('in order to'), or (B) what [governor] itself requires — its complement? (N) None of these: name the word it depends on."
- Stanza's call maps advcl → A and xcomp / ccomp / acl → B, and is always offered.
- Gold, using purpose_eval.py's phrase marks:
  - purpose = IP-INF-PRP, or CP-ADV with *may / might*;
  - complement = IP-INF in a complement or subject position, or CP-THT with *may / might*.

**C6: what kind of clause, and what it hangs on** (m128). Two parts, scored separately.
- Detector: a clause opened by *which / who / whom / whose / that / whoso / what* that Stanza tags acl:relcl, or ccomp / advcl / csubj with a wh-word or *that* first.
- Part 1, the kind:
  - (A) it says which one or what kind of noun is meant, or adds about a noun: a relative;
  - (B) it stands for a noun of its own, with no head ("whoso …", "that which …"): free;
  - (C) "it is X that …": cleft;
  - (D) it is what a verb or noun says, thinks or asks: a content clause;
  - (N) none of these.
- Gold for part 1: A = CP-REL / CP-REL-SPE; B = CP-FRL; C = CP-CLF; D = CP-THT.
- Part 2, the attachment (only when the gold is a relative):
  - The options are the nearest noun, up to two farther nouns in the same clause, and "the whole clause before it" (the 1 Ne 3:20 farther-noun case and the Jacob 2:24 sentential case). Stanza's head is always among them.
  - Gold head = the head of the NP that dominates the CP-REL. An extraposed CP-REL-n is resolved through its *ICH*-n trace to the NP that holds the trace.
  - **Part 2 is scored and gated on noun attachments only.** "The whole clause" is offered and **reported, never gated** (atu-method 2026-12-04): reading a CP-REL not under an NP as sentential is our reading of the annotation, uncalibrated. Before the runs, 20 such gold cases are hand-checked and the report says how many are truly sentential.
- Restrictive against nonrestrictive is not asked: PPCEME doesn't tag it (Quirk §17.3), and it stays with the gold pilot (m128).

**C7: does an -ing clause describe a noun or add a circumstance?** (m129)
- Detector: an *-ing* verb, or a clause opened by *being / having*, that Stanza tags acl / advcl / xcomp / conj, in either of two shapes, **reported and gated per shape** (atu-method 2026-12-04, widened for m129's "Ammon, being filled …, therefore" class):
  - **post-noun:** a noun within the three words before it;
  - **fronted or subject-adjacent:** the clause opens the sentence or clause, or sits right after the subject, before the main verb.
  - The run budget stays the same: the questions are stratified across the two shapes, not added.
- Question: "Does [clause] (A) describe [noun], saying which one or what it is doing, or (B) add a circumstance to [main verb]: when, how, why? (N) None of these: name the word."
- Stanza's call maps acl → A and advcl / xcomp / conj → B.
- Gold:
  - A = RRC, or an IP-PPL whose parent is an NP;
  - B = an IP-PPL whose parent is IP (adjoined to the clause).
- This is the 1 Ne 2:17 class, and the "Ammon, being filled …, therefore" class.

## Split, examples, calibration

- **Examples and tests:** examples come only from the Old Testament gold (authold, tyndold). The test set is the New Testament (authnew, tyndnew). No test sentence, and no verse parallel to one (AV against Tyndale of the same verse), is ever an example. This is the m111 design's split.
- **Retrieval:** k = 4 worked examples per question, 2 for each answer where the gold has both, matched on the governor's lemma, the wh-word and the clause length. Examples are shown as words with the answer in words, never trees. Nothing is written to the repository (licence).
- **Second test:** the e2 sermons and histories already held out for C1 / C2 (`E2_HELD`: Hayward, Hooker a / b, Smith, Stow).
- **Calibration:** two items per call, blind and mixed in. A reader's call that misses either one is not counted (as in a70 / m115). The builder picks them from the OT gold and asserts each in-script before any batch is written:
  - C5: Gen 2:15 "to dresse it" (AV, gold IP-INF-PRP, AUTHOLD 2G.151), which must come back purpose, and an OT "began to …" complement, which must come back complement. **Not John 1:7**, purpose_eval's anchor: the NT is the test split, so it would leak (atu-method's read, 2026-12-04). The builder asserts in-script that no calibration item, and no AV / Tyndale parallel of one, is in the test set, and keeps each calibration item out of the example pool.
  - C6: one CP-REL on the nearest noun, and one extraposed CP-REL whose gold head is the farther noun.
  - C7: one IP-PPL inside an NP (describes), and one IP-PPL adjoined to IP (circumstance).

## Runs

Each call has 20 questions (18 test + 2 calibration) and is answered by 2 readers. Each class gets 25 calls per reader on the New Testament and 8 per reader on e2.

| class | NT questions | e2 questions | runs (2 readers) |
|---|---|---|---|
| C5 | 450 | 144 | 66 |
| C6 | 450 (part 2 asked inside the same question) | 144 | 66 |
| C7 | 450 | 144 | 66 |
| **total** | 1,350 | 432 | **198** |

- This is within m128's and m129's "about 100 runs" each and m112's "at most about 140".
- Questions are sampled stratified by gold label, so each option has at least 30 test items where the gold allows it (CP-FRL and CP-CLF take all they have).

## Gate (m115's, per class, on the NT test)

- **fixed ≥ 3 × (broke + churn)** on the questions both readers agreed on.
- **Agreement ≥ 85%.**
- **e2 not net negative** (fixed ≥ broke + churn on e2).
- **C6 gates per part.** If part 1 passes and part 2 fails, only the kind call goes forward.
- Questions whose options miss the gold answer get their own row and count as not fixed (as in score-full2).
- Reported beside the gate, not gating: per label, Stanza's own accuracy (the baseline the readers have to beat), and churn listed separately.

## atu-method's read (2026-12-04): approved to run with these changes

1. **C6 part 2's "the whole clause":** offered, reported, ungated; 20 gold cases hand-checked first. Part 2 is scored on noun attachments only.
2. **C7's detector:** widened to the fronted or subject-adjacent shape, gated per shape, on the same budget.
3. **The gate:** 3:1, 85% agreement and e2 not net negative for all three classes, the same bar as C2.
4. **The leak:** C5's anchor moves from John 1:7 (in the NT test split) to Gen 2:15, with the no-leak assert in-script.

## Downstream use: w93 needs C6's noun attachment (atu-method 2026-12-04)

The w93 witness (`2-evidence/w93-witness-2026-12-04.md`) found that Stanza hangs nearly every appositive that-clause after an abstract head ("for this cause, that I might obtain…", 1 Ne 4:17) on the VERB (as advcl / ccomp), not on the noun; of the "this / these" cases only 4 were acl on the noun. So a w93 build needs either C6's attachment calls (part 1's kind, which separates a content clause from a relative, and part 2's head) or an adjacency detector. C6's BoFM run, once it passes, is w93's parse-side evidence; C5 bears on the same items wherever Stanza reads the clause as purpose.
