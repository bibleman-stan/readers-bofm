# SEAM_CONJ_CLAUSE class (a) and w140 (a): breaks before conjuncts with no subject of their own (default off)

**Origin.** atu-method's two-lens gate on SEAM_CONJ_CLAUSE (wf_cfd3c74b-1aa, then wf_95467e5d-816; atu-method `atu-method/2-evidence/bofm-gates-2026-12-05.md` §3) cleared 52 verses and rejected 18. One rejected class is ledger `CONJ_CLAUSE_SUBJECTLESS_BREAK`: with the switch on, the engine also breaks before conjuncts that have **no** subject of their own. Its verses are 1 Ne 17:52, Ether 7:4, Mormon 5:15, Alma 34:13 and Mormon 5:24. {FW-SEAM-SA} says *"A conjunct without its own subject stays under the member rules."*

**Added mid-task:** w140 (a) (framework FW-SEAM-SA, atu-method 54260da, Stan *"w140-a"*). A conjunct that is one of a verb's complements is no clause conjunct. Its must-nots are 1 Ne 3:25 and 1 Ne 4:28.

**Base.** Measured on main e7f694d (the branch was fast-forwarded from d8e4007). At d8e4007, every default build stops in SEAM_LINEEND_LONE's calibration, and e7f694d fixes that. "Before" below means pristine e7f694d with the switch on.

## Cause, verse by verse (switch on, before the fix)

The trace scripts are in Stan's private `05-scripts/conj_clause_a_*.py`.

- **1 Ne 17:52, "they were confounded / and could not contend against me".**
  - *confounded* has two conjuncts: *contend* (no subject) and *durst* ("neither durst **they** lay…", a clause conjunct).
  - With the switch off, the count was three. That gave D4's +1 and w48's −2, and the −2 came from *durst* itself being "short" by the phrase test: a hold by proxy.
  - The F3 member test (`seam_sim.py` l.4354 at e7f694d, `is_member` in the series count and in the w48 pool at l.4357 and l.4377) drops *durst*. Both weights go, net +1, and the seam is taken.
  - Canon agrees that *durst* never counts toward a series' three. What is left is a **pair**, and FW-WT-PAIR should hold it (3 / 5 words, *confounded* has no complement).
  - The engine's post-layout pair join misses it: `pair_site`'s same-part-of-speech test fails on the copular ADJ *confounded*.
- **Ether 7:4, "he rebelled against his father, / and went over / and dwelt…".**
  - The series *rebelled / went / dwelt* stays at three.
  - w48's all-or-none −2 came only from the clause conjunct *they became exceedingly fair* (short by the phrase test). Once it left the pool (l.4377), nothing held. The pool never reads the member being broken off.
  - The phrase test also counts the particle *over* (`compound:prt`) as a phrase of *went*'s own.
  - Then "/ and dwelt" breaks, w48's "+2 members alike" applies, and "/ and went over" follows in the oral band.
- **Alma 34:13, "and then shall there be, / or it is expedient there should be, / a stop…".**
  - *it is expedient* has a subject of its own, so F1 typed it a clause conjunct (S-a).
  - But it stands between *be* and *be*'s own subject *a stop*: the two conjuncts share that argument (right-node raising), so the seam opens no clause.
- **Mormon 5:15, "for this people shall be scattered, / and shall become a dark, a filthy, / and a loathsome people…".** Same shape as 1 Ne 17:52: the clause conjunct *and this because…* leaves, and a pair remains. The second member runs far past FW-WT-PAIR's six-word bound, so the canon licenses "/ and shall become", and the **published text breaks there too**. The fragment line "and shall become a dark, a filthy," comes from the cut "a filthy, / and a loathsome people", which the default build makes as well. **Not changed; a watch for atu-method's ruling** (below).
- **Mormon 5:24, "Therefore, repent ye, / and humble yourselves before him, lest…".**
  - No hold is lifted here: "/ and humble" scores 3 with the switch on or off.
  - The switch's own S-a at "/ lest a remnant" (a legitimate clause conjunct) wins the first split. The 17-word remainder is then split at the pair in the read-aloud band.
  - FW-WT-PAIR's in-scoring weight would hold it, checked with `SEAM_PAIR_SCORE=1`: the verse stays whole. That switch is owed (ledger PAIR_SCORE_1NE_1_8), and it is the pair code the parallel agent owns.
  - The post-layout join cannot hold it, because the moved line carries the *lest*-clause. **Not changed; a watch.**

## The fix (all behind SEAM_CONJ_CLAUSE; the default build is unchanged)

`5-machinery/scripts/seam_probe.py`:
- `clause_conjunct` (l.89) now returns False for two kinds of conjunct.
  - **`complement_conjunct`** (l.117), w140 (a): the coordination's first member is the object or complement clause (obj / ccomp / xcomp) of a verb. a73's *it came to pass (that)* is excluded, since it is no verb with its complement (as SEAM_G7 reads framework l.35). Without that exclusion, five cleared verses lost their breaks: Alma 10:24, Alma 19:33, 3 Ne 1:19, 4 Ne 1:40 and Ether 15:17.
  - **`shares_later_argument`** (l.137), class (a): the governor's own subject or object comes after the conjunct's last word.

`5-machinery/scripts/seam_sim.py`, in `score`'s F3 block and in `split_line`:
- **`cc_left`** (l.4372) marks a subjectless member's seam in a coordination that a clause conjunct has left. At such a seam:
  - **When a pair is left** (l.4374, `_cc_pair_holds` l.6062), FW-WT-PAIR (2) is weighed in the scoring. The penalty is PAIR_PEN −2, the same as SEAM_PAIR_SCORE's.
    - Each member must be within the shipped bound of 6, counted whole by `_member_words`.
    - The pair must not be two verbs that each carry a complement (m107, V2).
    - The clause conjunct still never counts toward three, so no D4 +1 comes back.
  - **When a series of three or more is left**, w48's all-or-none pool also reads the member being broken off (l.4398).
    - A phrasal verb's particle is no phrase of its own (l.4405, `[ours]`, on this path only).
    - A verbal member's advcl / xcomp / ccomp counts as its own content (`_verb_clausal` l.6054, SEAM_W48_CLAUSE (a)'s reading), so Omni 1:26's "and continue in fasting and praying" can still stand.
- **`BROKEN_SERIES`** (l.5004): a line end before a clause conjunct does not mark the series as broken, so it gives its subjectless sisters no "members alike" +2. Grounds: FW-SEAM-SA, and w84's "a series is broken only by a line end between two of its own members".

## Calibration (`calibrate_new`, CONJ_CLAUSE block, `cc_lines` l.8176)

- **Must-finds, both bands:** no line starts with
  - 1 Ne 17:52 "and could not contend against me"
  - Ether 7:4 "and went over"
  - Alma 34:13 "or it is expedient there should be"
- **w140, both bands:**
  - 1 Ne 3:25 keeps "saw our property, and that it was exceedingly great" on one line.
  - 1 Ne 4:28 keeps "supposed it was Laban, and that he had slain me" on one line.
- **Must-nots:**
  - 1 Ne 1:6 and Mosiah 2:24, as before.
  - Omni 1:26 (oral) keeps "and offer your whole souls as an offering unto him," and "and continue in fasting and praying,".
  - 1 Ne 4:2 keeps "… on dry ground,".
  - 1 Ne 15:20 keeps "neither should they be scattered again.".
  - Mosiah 25:13 keeps its first line.
  - Alma 30:9 (oral) keeps "or rather, if he believed in God".
  - 3 Ne 14:25 keeps its line in each band.
- **Watches** (printed every run):
  - Mormon 5:24 still breaks before "and humble" (oral).
  - Mormon 5:15's line "and shall become a dark, a filthy," is still there (oral).

**Both full runs pass.** With `SEAM_CONJ_CLAUSE=1` the run exits 0, with every calibration passing, both watches printing True, and `SPLIT_DROPS: 6` in 5 verses (the same as default). With the switch off it also exits 0. **The default build is byte-identical to main e7f694d's default build** (`oral/` and `silent/`, all 15 files each, `diff -r -q` clean).

## Reach (default vs switch on, `switch_reach.py`, both on e7f694d)

| Band | Build | Verses (held) | Breaks added / removed | Skousen toward / away (counts) | Published toward / away |
|---|---|---|---|---|---|
| oral | before the fix | 87 (54) | 79 / 20 | 69 / 30 | 47 / 52 |
| oral | after the fix | 75 (47) | 68 / 19 | 61 / 26 | 41 / 46 |
| silent | before the fix | 120 (64) | 93 / 58 | 99 / 52 | 77 / 74 |
| silent | after the fix | 103 (56) | 83 / 46 | 83 / 46 | 69 / 60 |

- Every changed line is in [conj-clause-reach-2026-12-05-class-a.md](conj-clause-reach-2026-12-05-class-a.md).
- Skousen per break is in Stan's private reviews folder (conj-clause-class-a reach, Skousen, 2026-12-05).

**What the fix moved, against the switch-on build before it:** 12 verses in the oral band and 19 in the silent band. Every one now matches the default build except Ether 9:3 (silent): "…where the Nephites were destroyed, and from thence eastward," joins the gapped fragment that both other builds leave on its own line.

## The gate's verses (switch-on layout, before vs after the fix)

The gate record lists 18 rejects and 17 doubts. The brief said 16 doubts, but the record has 17.

- **Rejects, changed (6):**
  - 1 Ne 17:52, Ether 7:4 and Alma 34:13: fixed (above).
  - 1 Ne 3:25: w140, joined.
  - Mosiah 12:12, "except thou repent, and this because of thine iniquities.": joined, because w140 reaches an *and this because* conjunct on a complement clause.
  - 1 Ne 20:5, "--Mine idol hath done them, and my graven image,": joined, back to the default layout.
- **Rejects, unchanged (12):**
  - 2 Ne 15:14, 2 Ne 28:22, Mosiah 19:6, Alma 33:10, Jacob 3:6: the m107 class, FOLD_EXPOSED_ENGINE_MISREADS (a).
  - 2 Ne 33:10, Mosiah 10:13: parse items.
  - 3 Ne 19:27, Alma 14:22, Ether 13:11: single cases.
  - Mormon 5:15, Mormon 5:24: the two watches.
- **Doubts, changed (2):** 1 Ne 4:28 (w140 joined, its must-not) and 1 Ne 3:29 (the *and this because* conjunct joined, as in Mosiah 12:12).
- **Doubts, unchanged (15):** all the rest.
- **The gate's must-nots (8):** unchanged in both bands.

**Cleared verses that w140 (a), read literally, returns to the default layout.** These are for atu-method: does w140 reach these?
- Jacob 7:26 "by saying that the time passed away with us, and also our lives passed away".
- Alma 60:12 "for I say unto you, there are many who have fallen by the sword; and behold it is to your condemnation;".
- 3 Ne 18:32 "and come unto me with full purpose of heart, and I shall heal them;".
- 3 Ne 18:8: the switch's own split moves back to the default lines.

## Open, for atu-method

1. **Mormon 5:15.** The canon licenses "/ and shall become": FW-WT-PAIR's bound is past, and the published text breaks there. The rejected line comes from the "a filthy, / and a loathsome people" cut, which the default build makes too. Should that cut go to its own class, and the must-find be read as "no fragment line"?
2. **Mormon 5:24** waits on SEAM_PAIR_SCORE, which holds it.
3. **w140's reach** to *and this because* conjuncts on a complement clause (1 Ne 3:29, Mosiah 12:12, the open class (6) question), and to the continuations after a speech or thought frame (Jacob 7:26, Alma 60:12, 3 Ne 18:32).
4. **The `[ours]` pieces** of this fix:
   - the particle reading, on this path only;
   - the w48 pool reading the member being broken off;
   - FW-WT-PAIR weighed in the scoring, only at pairs the switch leaves;
   - `shares_later_argument` as the structural test for a shared argument.
5. **The shipped phrase test** counts `compound:prt` as a phrase under "compound". That holds outside this switch too, and this fix leaves it alone there.
