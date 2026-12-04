# Design note: the S-a default (framework step 3, l.80), for atu-method's §7.3 review (2026-12-03)

**No code yet.** This is the design atu-method asked for before the build. Group C's lenses found it blocking newref: removing one +1 dropped 40 of 43 S-a-class breaks, so those breaks hang on weights.

## What the engine does today (`seam_sim.py`)

- **Only lines past the span are examined.** `split_line` returns at once when `pressure(band, words) == 0`: oral ≤ 6 words, silent ≤ 13 (`BANDS`, l.53).
- **An S-a seam is taken on score.** The test is `rank 3 + weights + pressure ≥ THRESHOLD 5` (the `elif p is not None and sc + p < THRESHOLD` branch after the selection key).
  - Oral 7–13 words (pressure 2): a bare S-a scores 5 and is taken. Any negative weight joins it.
  - Silent 14–19 words (pressure 1): a bare S-a scores 4 and is **not** taken without a +1 (new referent, D3a, D4 …). This is how newref's +1 was carrying S-a breaks.
- **Weights that join at S-a today, against l.80** ("No weight, [ours] weight or counterforce joins at a clause seam"):
  - complement binding −3 (a ccomp outside the say / know bar);
  - a relative on a common noun or pronoun −2;
  - D6 continuity −1;
  - m84 −2, the bare member −3 and m40 −2 (when weighted), wherever they reach an S-a seam;
  - the a73 frame-end penalty under W57D.
- **The join-default path is already l.80's shape.** A `join-default:` reason sends the seam to the positive-signs test (`POSITIVE_SIGNS` = D3a, D3b, D4, D5; need 2, or 1 past `JD_ONSET` 14). Rank, weights and pressure do not count there. It stays as it is.

## Proposed: `SEAM_SA_DEFAULT` (default off, parts `over` / `under` / `sent`)

At an S-a seam that is **licensed** (no [grammar] bar, not [undecided]) and **guarded** (m90 backward containment, the aside closure, the 3-word floor as w79 keeps it for a one- or two-word S-a side), the break is **taken**, unless a ratified join-default holds and its positive signs fall short. Weights still order the seams (rank, then score, in the selection key), but at S-a they no longer decide between take and join. Seams below the clause are unchanged.

- **`over`:** lines past the span, i.e. today's examined lines. This is the core of l.80.
- **`under`:** also lines at or under the span (m87: "under the span, S-a clause seams keep step 3's default"). Measured separately, because it is the part most likely to over-split short lines.
- **`sent`:** the cross-sentence S-a candidates (SEAM_CANDS `sent`, group A) switched on with it. Without them the engine has no candidate between two sentences on one input line (Mormon 2:9; silent 2 Ne 13:7, Alma 11:15, Hel 10:3, 3 Ne 10:19). With them, l.79's "never joins two independent sentences" is enforced as an S-a default.

## The ratified join-defaults at S-a, by decision

| join-default | decision | in the engine | under the S-a default |
|---|---|---|---|
| finite purpose (*that … may / might*, *lest*) | a21, kept by m119 (a); a ceiling as a keep-reason (m122) | `join_openers` + the *that* + modal test → `join-default: reason / purpose` | **joins** (positive signs can split) |
| infinitival purpose | a21's interim detector, w77 (3); m119: unchanged | R7INF (motion verbs), `[R7: …]` | **joins**; not a W57D keep-reason until w74 (b) |
| finite reason (*for*, *because*), a22's in-sentence *for* | a21's join **lifted** by m119 (a) | `SEAM_M119` (default 0 today; on at the combined republish) | **split**. The note assumes M119 on, and a22 / a23 / a36's reason residue goes with it (a36's for-job join is skipped under M119, m124). **atu-method to confirm** a22 and a23 keep no join of their own. |
| the *it came to pass* frame | a73; w66 (1) | AICTP_JOIN (the frame is never cut from what it frames; a penalty under W57D) | **joins** (a73 is ruled [grammar] in the code; unchanged) |
| *insomuch that* | **no** join-default: a split default (w67 (a), F l.127) | `SEAM_INSOMUCH_SPLIT` | split |
| fronted *if* | a27, **lifted** by a72 (b) | `SEAM_A27` = 0 | split |
| gapped speech frame | m38 (a GNT ruling, [ours]) | **not in seam_sim**; BoFM has no gapped-frame detector | nothing to keep; listed so it isn't assumed |

Stan's **a19 joins** (`A19_JOINS`) and **anchors** (`ANCHORS_SPLIT`) are calibration targets under m92 (1), not join-defaults. If the S-a default splits one, the run reports it as a calibration failure and stops. No new join is added to save it.

## The read-aloud test

**It is not represented in the engine.** Neither is the both-tail-signs join: "the second side continues the same referents and names the same event or its result" is a per-token judgment with no detector. Those joins stay where they are today: v3 / v4 (`data/text-files/v4-editorial/overrides.json`, the describe / identify calls). So at an S-a seam the engine's only join is a ratified join-default. Where the read-aloud test would join, the over-split shows up in the atomicity lens, and the fix is a v3 / v4 call, not a weight.

## The input's existing lines

- **The engine's input is `v4-assembled`:** the generator's clause atoms, v2 binding rules and the v4 overrides (`seam_probe.published`).
- **The engine only adds breaks inside each input line.** It removes none, except AICTP_JOIN's frame join and `pair_join` (PAIR_N, off).
- So the S-a default splits input lines the generator joined at a clause seam and changes no break the generator made.
- Final pins and DRIFT_HELD / DASH_HELD verses are applied after the engine at publish time and are unaffected. They are reported in the "excluded" Skousen column.

## Measurement plan

1. **Calibration**, asserted in `calibrate_new` under the flag:
   - must split: Mosiah 12:8 "except they repent, / I will utterly destroy"; Alma 43:2 before *except that*; Hel 14:26 before *for he said* (with M119). These are the Open-Work engine-gap cases.
   - must hold: every A19 join, every anchor split, and one finite-purpose join (Mosiah 18:12 at the m122 ceiling);
   - `sent`: Mormon 2:9 must split between its sentences.
2. **Runs**, each against today's default, each alone, both bands: `over`; `over` + `under`; `over` + `sent`. Then all three with M119 on, the republish configuration.
3. **Reported per run:** verses and breaks; Skousen raw and excluded; lines under 3 words on a side, if any. And **a per-break triage table for the breaks it adds**: `join_triage.py` gains an added-break mode giving the class, each new line's words, the weights the default overrode, and Skousen toward / away. Our lines only; Skousen's go in the private copy.
4. Then items 2–4 of the group C verdict (l.39's count, m117, NUM_BAR + LONE_WORD), each alone. Then newref rerun on top of everything, with the triage table, for both lenses in full.

## Open for atu-method

- (a) Does `under` belong in the first build, or after `over` is cleared?
- (b) Confirm a22 / a23 / a36 keep no join at S-a once m119 (a) is on.
- (c) Is the a73 frame a join-default (positive signs can split it) or a bar (never)? Its code reading is [grammar] while W57D is off and a penalty under W57D.
