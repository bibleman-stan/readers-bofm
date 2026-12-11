# Why the generator no longer reproduces v4-assembled (2026-12-10)

Step 1 of the parse-first order (atu-nlp-wiki's parse-priority note of 2026-12-10; ledger ASSEMBLE_DRIFT_OVERRIDES).
Measured with `5-machinery/scripts/assemble_check.py`, which regenerates into a scratch folder and compares verse by
verse. No line was changed.

**Cause: the generator's inputs moved and the assembled file was never rebuilt.** It is a snapshot of 2026-12-03
(2b7a325). The code of that day, with that day's parse and today's source text, reproduces it byte for byte.

| Generator code and parse as of | Verses differing from the committed file |
|---|---|
| 1a1e3de (12-03) | 0 |
| 021d885 (12-04) | 3 |
| f280ef7~1 (12-05, before the parse fold) | 147 |
| f280ef7 (12-05, **the parse audit folded into the parse**) | 1,323 |
| eed649a (12-06, shipped switches retired) and today | 1,331 |

- **The parse-audit fold is most of it** (21,660 corrections, applied from `data/parses/audited-tokens.json` when the
  parse is loaded). Its commit says the published edition was kept byte-identical by holding 1,615 verses at their
  published lines. The assembled file was not rebuilt.
- 147 verses had already moved with switches shipped on 12-04 and 12-05.
- 36 verses differ in words, all spacing around `--` dashes.

**What this means for step 1.** The generator is not broken; "reproduce v4-assembled" means rebuilding the assembled
file from today's inputs. That changes no published line only if every verse whose lines it would move is held by lines
**stored as data** rather than copied from the published file (`publish_edition.hold_drift` copies them from
v5-published today).

**A second break, found the same day.** The full publisher did not run: an engine self-test (SEAM_SA_DEFAULT_KEEP,
Mosiah 21:23) still expected the layout that w208 changed. The ruled steps published on 12-10 were applied one by one,
which never runs the engine's self-tests. `seam_sim._hand_set` now also skips the published-line comparison for verses
set since 6387806 by a ruled step or a pin (`5-machinery/scripts/ruled-step-verses.txt`).
