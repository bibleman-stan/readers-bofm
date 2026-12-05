# Pending Decisions — readers-bofm

Open decisions only, each Stan's to make; ruled ones are in [`Decision-Log.md`](Decision-Log.md), the convention in [`4-process/decisions-convention.md`](4-process/decisions-convention.md).
Next ID: **a78**.

---

## Open — Stan's to make

### a76 - Reset the purpose-clause check's gate allowance from 348 to 127?

`validate_rule_07_ud` was corrected on 2026-12-04 (7c70b06) to the current canon: a finite purpose clause keeps its join (FW-KEEP-R7, FW-REASON), and only a joined purpose line past the 17-word ceiling (m122) is a violation. The retired rule ("always break before *that*") counted 349; the corrected one counts 127 on the live edition. The gate's stored allowance is still 348, so new problems in this class would pass unseen until it is reset. atu-method's framing: the reset is part of the correction, not a rise. Some of the 127 are the May parse (llm-direct) reading a complement *that*-clause as purpose ("great hopes of them, that they would walk") - a parse-precision item for the a61 queue, not a reason to keep 348.

**Recommendation: yes, set it to 127.** This repo's CLAUDE.md requires your OK for any baseline change.

### a77 - 1 Ne 5:11 "and also of Adam and Eve, / who were our first parents;" - one line?

Your question (2026-12-04: *"feels like those should be one line; maybe not?"*). The canon keeps the break: a *who*-clause on a name describes, so no bar holds it to its noun, and framework step 3 takes "a break before a describing … relative clause with its own finite verb" by default - its anchor is Alma 10:19 "well did Mosiah say, / who was our last king". Against it: Skousen joins this one, and the joined line is 9 words. One line would take a new rule (a short describing relative on a name joins its noun), which would reach Alma 10:19 and every verse like it.

**Recommendation: keep the break.** If you lean to one line, the step before ruling is to measure that rule's reach (atu-method agrees).


---


