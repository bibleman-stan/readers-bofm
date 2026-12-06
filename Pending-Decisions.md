# Pending Decisions — readers-bofm

Open decisions only, each Stan's to make; ruled ones are in [`Decision-Log.md`](Decision-Log.md), the convention in [`4-process/decisions-convention.md`](4-process/decisions-convention.md).
Next ID: **a78**.

---

## Open — Stan's to make

### a76 - Reset the purpose-clause check's gate allowance from 348 to 127?

`validate_rule_07_ud` was corrected on 2026-12-04 (7c70b06) to the current canon: a finite purpose clause keeps its join (FW-KEEP-R7, FW-REASON), and only a joined purpose line past the 17-word ceiling (m122) is a violation. The retired rule ("always break before *that*") counted 349; the corrected one counts 127 on the live edition. The gate's stored allowance is still 348, so new problems in this class would pass unseen until it is reset. atu-method's framing: the reset is part of the correction, not a rise. Some of the 127 are the May parse (llm-direct) reading a complement *that*-clause as purpose ("great hopes of them, that they would walk") - a parse-precision item for the a61 queue, not a reason to keep 348.

**Recommendation: yes, set it to 127.** This repo's CLAUDE.md requires your OK for any baseline change.


---


