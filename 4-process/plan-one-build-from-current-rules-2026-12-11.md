# Plan: one build from the current rules (sized, not started)

Ledger: NOT_ONE_BUILD_FROM_CURRENT_RULES. Nothing here is built, and no line has moved.

## The goal

The published text should come from four things only: the source text, the parse, the current rules, and pins. Today it
also depends on an assembled file frozen on 2026-12-03 and on stored copies of published lines.

## Size

| What | Number | Measured at |
|---|---:|---|
| Published breaks inherited from the frozen `v4-assembled` | 39.9% of 18,804 | 350fb57 |
| Published breaks inside held verses | 33.6% | 350fb57 |
| Verses that differ if `v4-assembled` is regenerated | 1,331 | 08158b8 |
| Published verses that differ when built on the regenerated file (holds on) | 187 | 08158b8 |
| Published verses that would change with the holds off (old assembled file) | 1,363 of 1,855 held | 350fb57 |
| Verses held today | 2,002 | 2863648 |

Held today, by stored reason: shipped switches not released 798; parse-audit fold not gated 441; held at the w258
release lines 300; held at the w259 / w262 release lines 231; engine review 200; w254 withdrawal 14; single cases 18.

The first five rows come from atu-nlp-wiki's parse-sweep report of 2026-12-10 and the
[assemble drift note](../2-evidence/assemble-drift-2026-12-10.md). **The number that sizes the work, a regenerated file
and the holds off together at today's commit, has not been measured.**

## Steps

| Step | What it does | Site changes? |
|---|---|---|
| 1. Measure | Four dry-run builds (old or regenerated file, holds on or off). One list of moved verses, sorted by cause. Needs a dry-run option that releases every hold list; today's releases three. | No |
| 2. Drop idle holds | Remove each hold whose verse builds to the published lines without it. | No |
| 3. Regenerate `v4-assembled` | Commit the current file. A verse that would move gets a stored line with one reason, "regeneration 2026-12". Add the regenerate-and-compare check to the release sequence so the file cannot go stale again. | No |
| 4. Work down the holds | By cause, in batches. Each difference is one of: the rules are right (release it), a rule is wrong (fix the rule), the parse is wrong (parse queue). Every batch gets a moved-line list and the usual checks. | Yes, per batch |
| 5. Close | Only pins remain, each naming what would retire it (m152). The publisher refuses a new hold without a reason and an exit. | No |

## Effort (estimate)

- Steps 1 to 3: one working session. Each full build takes 15 to 20 minutes.
- Step 4: the bulk. If about 1,500 verses need reading and a batch is the size of the last two releases (231 and 306
  verses), that is 5 to 8 gated batches. Step 1 replaces this guess with a count.

## Order against the parse queue

Do steps 1 to 3 first. While holds hide engine output, a parse change can alter what the engine does in a verse without
anything visibly moving, and the alteration surfaces later as unexplained drift.

## Risks

- The engine's self-tests may fail on a regenerated input (it happened once on 12-10).
- Inherited breaks move only in step 3 or 4, and no automated check detects over-merge. Step 4 batches need reading.
- The wiki's line-diff harness covers the read-aloud band only and skips the self-tests; the real dry run decides.

## Needs a ruling before step 4

Whether a batch that only releases what the current rules already produce publishes on the usual gate, or waits for
Stan's yes each time.
