# Design: lever-2 trial C5, C6, C7 (clause-kind tagging)

**Status: approved by atu-method 2026-12-10** (build and run within the ruled budgets; trial only), with two limits:
(1) **cleft** stays an answer, is reported separately, is left out of C6's gate, and no cleft correction goes to the Book of
Mormon from this trial; (2) C7's **"describes"** side states its count and margin, and if it passes only within the noise of
35 items it counts as not passed. Report each class's coverage of all Stanza errors beside fixed:broke (as m111's report).
Any kind labels later applied to the Book of Mormon go in a file beside the parse, never into v0-cache.
Build next; runs after the agent usage limit resets (1:20pm, 2026-12-10).
Rulings: m128 (C6, "Let's do the relative clause trial"), m129 (C7), m112 (C5), in m111's held-out design with m115's fixed
format. Book of Mormon runs are NOT covered by any of these; each class needs its own approval after it passes.

## What each class asks

| class | detector on the Stanza parse | closed question | gold label (PPCEME release 4) |
|---|---|---|---|
| C6a clause kind | a clause opened by *which / who / whom / whose / that* | relative, complement, free relative, or cleft? | CP-REL(-SPE), CP-THT, CP-FRL, CP-CLF |
| C6b attachment (relatives only) | the same, with 2+ candidate heads before it | which word does it modify: the noun just before, a farther noun, or the whole clause? | the node CP-REL sits under |
| C7 -ing clause | a *-ing* verb heading a clause | does it describe a noun, or add a circumstance to its clause? | RRC (describes), IP-PPL (circumstance) |
| C5 purpose | a trailing *to*-infinitive, or *that ... may / might / should* after a verb | purpose, or what the verb requires (complement)? | IP-INF-PRP and purpose CP-ADV vs CP-THT / IP-INF-SBJ-OB |

Restrictive vs non-restrictive is not asked (no PPCEME label; Quirk §17.3), as m128 says.

## Format (m111 / m115, unchanged)

- **Examples** only from the 1611 AV and Tyndale Old Testament. **Test** on the AV and Tyndale New Testament; second test on
  PPCEME e2 non-biblical prose (net loss there fails the class).
- Questions and examples punctuation-stripped (m95). Built from Stanza's own tags and heads, never the gold's.
- Stanza's own call is always among the answers; "none of these: name the word" always offered.
- Two line-blind readers; a correction counts only when both agree.
- **Gate, per class:** fixed : (broke + churn) >= 3 : 1; reader agreement >= 85%; no net loss on e2. A class that fails is
  dropped, not re-tuned.
- **Calibration items** blind in every batch: C6 1 Ne 3:20-type farther-noun attachment and Jacob 2:24-type clause
  attachment shapes from the OT; C7 a clear RRC and a clear IP-PPL; C5 a command-verb *that ... should* complement (must come
  back complement) and a *that ... might* purpose.

## Test material available (counted today in the .psd files)

| label | NT test (AV + Tyndale) | OT examples |
|---|---:|---:|
| CP-REL | 513 | 364 |
| CP-FRL | 53 | 15 |
| CP-CLF | 18 | 1 |
| CP-THT | 226 | 122 |
| IP-PPL | 97 | 86 |
| RRC | 35 | 25 |
| IP-INF-PRP | 45 | 78 |

Two thin cells to note before approval: **CP-CLF has 1 example** in the Old Testament, so C6's cleft answer is scored but
barely taught; **RRC has 35 test items**, so C7's "describes" side has a wide error margin.

## Build (before any run)

`5-machinery/scripts/ppche/lever2_trial.py` has C1 and C2 only, and the gold JSON files carry UD heads but not the phrase labels above. The build:
1. extend `5-machinery/scripts/ppche/ppche_build.py` to keep each token's enclosing CP / IP / RRC label from the .psd;
2. add the three detectors and question builders to that script, reusing its prepare / score path;
3. calibration: every calibration item present; a planted wrong gold label makes score() fail.

## Added after approval (atu-method, 2026-12-10): check span and head first

Relative-clause spans and head nouns in the parse are unverified: the wiki's unaudited hand check of sampled relatives
found many faulty (no relative as marked, the wrong noun, or a span running past the clause end; not a book-wide rate).
The trial checks span and head before it scores describes / identifies, and reports those faults separately. Details are
in the wiki's `admin/clause-tagging-2026-12-10/`; its verse keys stay out of public repos.

## Run budget (as ruled)

C6 about 100 runs, C7 about 100, C5 at most 140. Batches of 20 questions per call, as the m111 batching check allowed.
