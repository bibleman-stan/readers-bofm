# SEAM_W130 as w148 (a), w152 (a) and w145 (a) rule it (W130_TRAILING_ADJUNCT_JOIN, build order 7 + 4)

**Origin.** atu-method's ledger, `2-evidence/bofm-cleared-switches.json`:
- W130_TRAILING_ADJUNCT_JOIN, note of 2026-12-06: w148 (a) + w152 (a) ruled (atu-nlp-wiki cb837f4, audited; Stan 2026-12-06 "All are approved", and on Mosiah 18:10 "that feels like the ATU to me").
- OUTER_BOUND_WORD_PROXY, note of 2026-12-06: w145 (a) and w152 (a)'s size reading (Mosiah 18:10 is 26 words and 35 syllables: inside the bound, past the 25-word proxy).

Everything below is behind the existing switch `SEAM_W130` (default off). The default build is byte-identical to main 934b404's default build, both bands. The only other difference is `summary.json`'s anchor report: Mosiah 18:10's withdrawn anchor now reads 2/2 instead of 3/3.

**Scripts.**
- The build is `5-machinery/scripts/seam_sim.py`.
- The reach is `5-machinery/scripts/w148_reach.py`. It is read-only and types each changed break from the engine's own parse.
- Per-line Skousen marks and the full old/new line lists are in bom-reader-private `reviews/w148-w152-2026-12-06/`. Only counts appear here.

---

## 1. The build

**(a) The phrase's head decides** (w148 (a)).
- `_w130_phrase` no longer refuses a trailing phrase because a clause sits inside its noun.
- Two kinds of clause are set aside, and both must hang on a nominal inside the phrase:
  - a relative (`acl:relcl`);
  - a content clause: an `acl` with a subject of its own.
- Everything else in the phrase must still predicate nothing.
- Participles and infinitives on the noun still refuse. The *-ing* sites are not settled, and an infinitive is not a content clause.
- The inner clause keeps its own seam. A seam inside the phrase opens on the clause, whose head is not an adjunct, so w130 never reads it.

**(b) The new-referent exclusion on a content-clause noun** (w152 (a)).
- w130's stand-in for FW-MOT-REF (an *a / an* in the phrase's first four words) no longer fires when the article's noun, or a conjunct of it, takes its own content clause. Examples: "as a witness … that ye have entered", "with an oath that".
- Without this, every content-clause site but Hel 16:5 would stay excluded, and FW-KEEP-SCOPE names them as joining below the bound.
- This is our reading: the content clause says what the noun is, so the noun introduces no participant. It is for atu-method's read.

**(c) The bound in syllables** (w152 (a), w145 (a); OUTER_BOUND_WORD_PROXY).
- w130's "below the outer bound" now also counts syllables: FW-SIZE-OUTER's 35, with the frame-marker not counted and exactly 35 within.
- A span past the 25-word proxy but within 35 syllables is below the bound for w130's join. Mosiah 18:10 is 26 words / 35 syllables; 1 Ne 7:12 is 27 words / 33 syllables.
- Past the bound means past both measures, as SEAM_OUTER_ATU already reads it. So a span within 25 words keeps w130 even over 35 syllables. Mosiah 18:13's span is 23 words / 38 syllables. A syllable-only test would take its break, which is a must-find of the same ruling.
- Where w130 joins inside such a span, the proxy's forced split no longer reaches the span. It takes the top pressure and the ordinary score.
  - Without this, the forced split traded the refused seam for a worse cut elsewhere: Hel 16:12 "and do more / and more of that which …", Alma 1:14 "by Mosiah, / our last king", Jacob 1:2.
  - Elsewhere the proxy stands, as W102 (B) has it.

**(d) The complex preposition.**
- `_w130_cprep` reads "according" with its `fixed` "to" as a preposition, and "concerning" as the `case` marker of a nominal. The parser tags both VERB at the 99 sites `even_slot_reach.py` found.
- "according as" opens a clause and is not read as a preposition.
- This is the engine's reading of the parse. No parse file is edited.

**Mosiah 18:10 flips** from must-keep to must-join.
- Its layout leaves `ANCHORS_SPLIT`, which removes the m92 protection. Stan's two *that*-clause breaks there stay.
- The S-h typing at "as a witness" stays, as typing only (w52's row).

**Holds.**
- No list in seam_sim or its side files held the w148 verses apart. The `_w130_phrase` refusal was the hold.
- Hel 16:5 is in `switch-gate-held.txt`, a publish-level hold from the shipped switches. Its verse also changes at "repenting / and confessing" and goes to OUTER_ATU review, so that list is not edited here.
- The w147 particle-extent sites are unchanged with the switch on (asserted): Alma 10:18, 27:17, 29:16, 54:9, Hel 3:34.
- TRAIL_BARE is not built.

## 2. Calibration (`calibrate_new`, SEAM_W130=1)

| Case | Kind | Result |
|---|---|---|
| Mosiah 18:10 "…in the name of the Lord, / as a witness before him that ye have entered into a covenant with him" | must-join, both bands | joined |
| Mosiah 18:13, 21:35; Alma 24:16, 30:41 (both phrases), 34:41, 44:11, 47:6 | must-find (released), both bands | joined |
| Hel 16:5 "/ to the intent that they might believe" | must stay joined | joined (it was already) |
| 1 Ne 7:12 "according to his will, / for the children of men" | must-find (w145 (a)) | joined |
| Alma 41:2 (the only *according to* aside, W108B_LICENSED) | must-not: unchanged by the switch | unchanged |
| Alma 10:18, 27:17, 29:16, 54:9, Hel 3:34 (w147 particle-extent) | must-not: unchanged by the switch | unchanged |
| 1 Ne 12:19 *according to*, 2 Ne 10:1 *concerning this* | preposition | yes |
| 2 Ne 28:1 *according as* | not a preposition | correct |
| Ether 1:43 (SEAM_REL_END) | under SEAM_W130, read through Stan's w73 pin (as under SEAM_W102) | pin holds the break; the engine's line joins at 26 words / 30 syllables |

Every calibration passes in three builds: the default build, SEAM_W130=1, and SEAM_W130=1 + SEAM_EVEN_SLOT=1. The last changes no line beyond SEAM_W130=1. The tail of the switch-on run:

```
SEAM_W130: 288 joins on a span past the 25-word proxy but within 35 syllables, in 138 verses (w130-syllable-bound.txt; w152 (a)); 94 oral verses kept from the proxy's forced split
must-join mosiah 18:32 silent: joined [Stan's Mosiah 18:32 line (R7INF's must-join is gated)]
class check INV_COP (live v5 cuts, fronted predicate / inverted copula): 1 - alma 26:5 'he field was ripe, and blessed / are ye, for ye did thrust in t'
rc 0
```

## 3. Reach: SEAM_W130=1 against the switch off

"Prior" means SEAM_W130 on main already made the change. "New" means this change adds it.

| | read-aloud | silent |
|---|---:|---:|
| verses changed | 87 | 64 |
| … with a change this build adds | 61 | 57 |
| lines (off → on) | 410 → 323 | 272 → 211 |
| breaks joined | 90 | 65 |
| breaks added (a break moved) | 3 | 4 |
| Skousen toward / away / n.a. (each changed break) | 45 / 48 / 0 | 35 / 34 / 0 |

The joined breaks below are typed by the phrase that opened the line, read from the parse. "Past the proxy" counts the joined breaks whose new line runs past 25 words: that is the syllable bound's own reach, and it overlaps the other rows.

| Class | Read-aloud: breaks (new); Skousen toward / away | Silent: breaks (new); Skousen toward / away |
|---|---|---|
| content clause in the noun (w148 / w152) | 12 (12); 7 / 5 | 9 (9); 4 / 5 |
| relative in the phrase (w148 (a)) | 16 (16); 5 / 11 | 14 (14); 5 / 9 |
| *according to* / *concerning* (the 99) | 10 (10); 5 / 5 | 9 (9); 4 / 5 |
| plain trailing phrase (w130 as built, plus spans the proxy no longer forces) | 52 (25); 28 / 24 | 33 (26); 21 / 12 |
| past the proxy (any class) | 38 (37); 21 / 17 | 39 (39); 21 / 18 |
| added (a break moved) | 3 (1); 0 / 3 | 4 (4); 1 / 3 |

The syllable bound alone, before the proxy's forced split was kept off the w130 span (an intermediate build), joined 23 past-proxy breaks in each band. It also moved 4 read-aloud and 5 silent breaks elsewhere, among them Hel 16:12's "more / and more". Keeping the forced split off those spans takes the past-proxy count to 38 / 39 and the moved breaks to 3 / 4. It also joins some forced series cuts within the bound into one line, the "whole list on one line" layout of w84: 2 Ne 5:10, Alma 43:38, Mormon 6:9, 3 Ne 8:17, Ether 14:2.

Review-held and OUTER_ATU review lists: 873 verses, the same with the switch on or off.

**For the two-lens gate** (lines in the private review folder):
- **Moved breaks.**
  - Alma 43:3 "And now I return / to an account of the wars …": w130 joins "and the Lamanites, in the eighteenth year", and the break moves to the *a*-phrase, which is excluded as a new referent.
  - Jacob 1:2: the *concerning*-phrase joins the exception "save it were lightly", not its verb *touch*. In the silent band the break moves before "save it were lightly".
  - Alma 1:14 silent "by Mosiah, / our last king".
  - Mosiah 18:13 silent "Helam, I baptize thee, / having authority …".
- **Mosiah 18:10 "what have you / against being baptized …"** is a break of the default build. It is taken at an S-a seam before the gerund clause, not at a w130 site, so Stan's full line is not reached. The *-ing* sites are not settled.
- **Ether 1:43.** The engine's line joins "upon all the face of the earth". Only Stan's final pin keeps his w73 break.
