# *insomuch* moves onto its clause (`SEAM_INSOMUCH_MARK`, 2026-12-03)

**The defect.** 49 published lines (oral) and 31 (silent) end on a bare *insomuch*, with *that* (48) or *as* (1) opening the next line. For example, "…in the sight of Ishmael, insomuch / that we did speak" (1 Ne 7:4). Two rules bar this:
- framework l.59: a subordinator never ends a line with its clause still to come;
- BOFM-R27: "the break MUST be inserted before the *insomuch that* mark".

**The cause.** The parse hangs *insomuch* as an advmod on the word before it, so the clause seam opens at *that*. This is the same mechanism as group A's second class: a seam placed at the span the parse gives, not at the clause's own opener (atu-method).

**The fix.** It is a pure move. A line ending on *insomuch* whose next line opens with *that* / *as* gives the word to the next line. If the line held nothing else, it disappears into its clause. No break is added or removed. The fix runs as the last step of `simulate` and is independent of `SEAM_INSOMUCH_SPLIT`.

**Calibration** (in the script):
- unit cases: the move; a line holding only "insomuch"; no move before any word but *that* / *as*;
- 1 Ne 7:4 must come out "insomuch that we did speak".

**Results:**

| band | verses | change | one-word moves | Skousen toward / away |
|---|---|---|---|---|
| oral | 49 | 49 breaks moved, 0 added or lost | 49 of 49 | 94 / 0 (2 overridden left out) |
| silent | 31 | 31 breaks moved | 31 of 31 | 58 / 0 |

- Every change was checked: each moves exactly one break by exactly the word *insomuch*, and the verse keeps its line count.
- After the move, no line ends on *insomuch* in either band.
- Text integrity: 0 verses differ (both bands).
- The default output is unchanged. It differs from the earlier flag-off run only by the two duplicate-word corrections of c137a00.

Default off. To atu-method's single-pass check (a pure move cannot over-merge). Then the moved lines go onto Stan's combined review sheet, marked "insomuch moved onto its clause".
