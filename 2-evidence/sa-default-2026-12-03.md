# The S-a default (`SEAM_SA_DEFAULT`): built and measured (2026-12-03)

Built to the design note (`sa-default-design-2026-12-03.md`, 197edd3) with atu-method's §7.3 changes. Default off; parts `over`, `under`, `sent` via `SEAM_SA_PARTS` (default `over,sent`). **The default output is unchanged** (0 verses vs `base12`, both bands).

**Mechanism** (`split_line`):
- At an S-a seam that is licensed and guarded, the break is taken unless a `join-default:` reason holds. That case keeps the positive-signs path.
- Weights still order the seams but no longer decide take vs join there.
- `under` also tries lines at or under the span, clause seams only.
- `sent` switches on group A's cross-sentence candidates (`SEAM_CANDS_PARTS=sent`).
- m90 backward containment stays a guard. The a73 frame keeps its current behaviour.
- Under M119, the two a19 reason-clause joins (Mosiah 26:17, 1:6; `A19_REASON`) leave the must-hold list (m121 (a)).
- Anchors and a19 joins are reported, never asserted, under the flag.

**Calibration** (asserted under the flag):
- Mosiah 12:8 "except they repent / I will utterly destroy" starts a line in both bands. The default run also splits it, on size, so it does not discriminate.
- **1 Ne 2:3 (silent)** discriminates: "unto the word of the Lord, / wherefore he did as the Lord commanded him". The default's bare S-a scores 3 + 1 < 5 there.
- With `sent`: Mormon 2:9 starts a line at "And behold, I withstood him".
- Two of the three Open-Work "engine gap" cases turned out not to be this flag's. **Both are bar misfires**, now on Open-Work:
  - **Alma 43:2:** w50's save / except bar holds "no more … / except that they preached" [undecided], though it is a finite exceptive clause (w50 was narrowed to phrases).
  - **Hel 14:26:** the speech-frame bar reads the reason clause "; for he said unto me" as what "spoken" says.

## Runs

Added-break triage tables: `sa-default-2026-12-03/added-*.md` (our lines only; Skousen's in the private copy). Skousen is per added break, raw / overridden-excluded.

| run | against | band | breaks added (removed) | verses | new lines ≤ 4 words | input lines with 2+ S-a added | Skousen raw | excluded |
|---|---|---|---|---|---|---|---|---|
| `over` + `sent` | default | oral | 32 (4) | 31 | 15 | 1 | 15 / 17 | 15 / 15 |
| | | silent | 849 (12) | 800 | 144 | 7 | 621 / 227 | 585 / 202 |
| `under` alone | `over` | oral | 8 | 8 | 15 | 0 | 0 / 8 | 0 / 8 |
| | | silent | 638 | 591 | 395 | 13 | 241 / 396 | 225 / 362 |
| `over` + `sent`, M119 on | M119 on | oral | 34 | 33 | 17 | 1 | 17 / 17 | 17 / 15 |
| | | silent | 945 | 881 | 154 | 8 | 711 / 233 | 664 / 208 |

- `over` alone against the default: oral 24 verses (+25 / −1), silent 793 (+842 / −10); Skousen per break oral 8 / 17, silent 614 / 227.
- `sent` on top adds 7 S-a breaks per band, all toward Skousen in the oral band.

**Reading:**
- **Silent band.** Almost all of the effect is here, because the oral curve already takes a bare S-a at pressure 2. The silent band's 14–19-word lines get pressure 1, so a bare S-a scored 4 and was joined. `over` + `sent` moves 73 % toward Skousen.
- **Oral band.** Only 32 breaks, and they split evenly against Skousen. Most are breaks a weight was holding (next section).
- **`under`.** It moves away from Skousen (241 / 396) and makes 395 lines of 4 words or fewer in the silent band. It waits for its own lens pass, as planned.

## The lens configuration: over + sent, M119 and m105 / m117 on

After atu-method's ruling that m105 is a bar (`SEAM_BARE_PRON`, see `m105-m117-bar-sent-2026-12-03.md`). Table: `sa-default-2026-12-03/added-over-sent-m119-bp.md`, against M119 + BARE_PRON without the flag.

| band | breaks added (removed) | verses | new lines ≤ 4 words | input lines with 2+ S-a added | Skousen raw | excluded |
|---|---|---|---|---|---|---|
| oral | 23 (4) | 22 | 11 | 1 | 15 / 8 | 15 / 8 |
| silent | 938 (10) | 874 | 152 | 8 | 708 / 229 | 661 / 204 |

- All 11 oral m40 overrides return to joined, Mosiah 18:1 among them. No anchor or must-not changes against the run without the flag.
- Mosiah 18:25 "and to worship" (m106's pair) is split in every run, the plain default included. It predates this flag: PAIR_N has been off since m106's audits failed.

## What the oral band shows: the weights that were holding rulings

Of the 25 `over` breaks in the oral band, the weights the default overrode were:
- m40's −2 [ours] "inside a subject whose verb is still to come", on a relative on a name: **11**. For example Mosiah 18:1 "Alma, / who had fled from the servants of king Noah", Alma 3:1, Hel 8:11, Ether 10:1.
- m84's −2: **6**. One of them, Alma 3:27, also carries the bare member's −3.
- D6 continuity −1: **7**. These are short predicate tails: "and to sing,", "and cried, saying:", "and be born again;".
- The Jacob 4:13 case below: **1**.

**ANCHOR AT RISK.** Mosiah 18:1 "who had fled" is a MUST_NOT (m105, Stan 2026-12-03: "no break inside 'that Alma, who'"). It splits in both bands under every configuration. It held only through m40's −2 weight. So m105 stands in the engine as a weight, and l.80 removes it at S-a. **For atu-method:** is m105 / m40's subject rule a ratified bar (grammar), a join-default, or a weight?
- Gained under the flag (silent): Stan's Mosiah 18:21 "having one faith" and 18:4 "being in the borders".
- Unchanged: Mosiah 2:26 "am no better" (missed in the default as well); 1 Ne 19:10 oral gains one break that is not Stan's.

**A bar that depends on where the line starts** (Jacob 4:13, oral). Scored inside the full input line, the seam before "as they really will be" is barred ("a comparison is cut from its second term"). Scored inside the sub-line the layout actually splits ("and of things as they really will be;"), it is free: S-a, score 3. So the flag lays out "and of things / as they really will be;", a 3-word line. Any bar that reads the first side's words can be evaded by an earlier break. This is the engine's design, now exposed rather than new.

Reproduce: `SEAM_SA_DEFAULT=1 [SEAM_SA_PARTS=over|over,sent|over,under] [SEAM_M119=1] seam_sim.py <out>`; `join_triage.py <off> over=<on> --added --out <md> [--private <md>]`. Use `SEAM_CANDS=1 SEAM_CANDS_PARTS=sent` for the triage when `sent` is on.
