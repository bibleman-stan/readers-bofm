# Gold revisit — the disputed boundaries, graded (2026-12-01)

**Why.** Stan, after ruling wiki w7 (parallelism activates a break in heightened, sermonic
passages) and w9 (an ATU is the smallest complete *part* of a thought): *"we may need to
revisit some 'gold' sections and try applying our new weighted criteria, esp. difficult
ones."* The criteria are Stan's 1/0 multi-dimensional scoring (atu-nlp-wiki
`boundary-scoring`).

**What was done.** `5-machinery/scripts/gold_revisit.py` takes every gold-yardstick verse
where the rules (as of `a1f67c6`) and the gold disagree, and grades each disputed boundary
1/0 on the seven dimensions the parse can compute: clause, new focus, vantage, parallel
member, author marker, referential (dis)continuity, length (register is shown per verse,
not summed). Equal weights; nothing is fitted. The full sheet, with Stan's gold lines, is
local-only: `private/gold-revisit-2026-12-01.md` (the gold yardstick is in gitignored
`private/`).

**Counts.** 121 of the 177 gold verses disagree somewhere; 198 disputed boundaries.

| | gold breaks the rules miss | rule breaks the gold lacks |
|---|---:|---:|
| boundaries | 128 | 70 |
| right side opens a clause | 89% | 79% |
| right side is a parallel member | **70%** | 47% |
| right side opens on a pronoun (scene continuity) | **70%** | 37% |
| new protagonist | 5% | 10% |
| new time / place frame | 2% | 4% |
| author marker | 17% | 10% |
| line before > 15 words | 67% | 67% |
| sermon register | 77 | 45 |

**What it says.**
- The gold's extra breaks are mostly **parallel members in sermons**, often opening on a
  pronoun ("and that they …", "that I may …"). That is w7's cue, and it is the largest
  single gap between the rules and the gold. Pronoun continuity, which the a38 cue reads as
  "same scene", does not argue against these breaks: a parallel member continues the
  scene by design.
- New protagonist and new time/place frames are rare in the disputed set (≤ 10%): the a38
  cue's ground is mostly already agreed.
- Length does not separate the two sides (67% / 67%): it is a detector, as a5 says.
- A refinement of the wiki's note that "the May sermon marks kept series together": the
  gold keeps shared-subject **verb** series together in sermons (why a30 went
  narrative-only) but splits **that- / purpose-series** more often than the rules do.
- Some gold marks contradict active canon. 1 Ne 3:19 splits "it is wisdom in God / that
  we should obtain these records", which R26 (a predicate keeps its *that*-complement)
  forbids. These are the "difficult ones" a re-mark has to settle first.

**How to use it.** Re-mark the gold, not the weights. Any weighting must be tuned on verses
other than those it is scored on (atu-nlp-wiki `boundary-scoring`: "or the scoring
confirms itself"). A clean way: re-mark the disputed verses, then split the gold in two
and tune on one half, score on the other.
