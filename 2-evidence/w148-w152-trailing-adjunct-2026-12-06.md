# SEAM_W130 as w148 (a), w152 (a) and w145 (a) rule it (W130_TRAILING_ADJUNCT_JOIN, build order 7 + 4)

**Origin.** atu-method's ledger, the bofm-cleared-switches file in the private review folder:
- W130_TRAILING_ADJUNCT_JOIN, note of 2026-12-06: w148 (a) + w152 (a) ruled (atu-nlp-wiki cb837f4, audited; Stan 2026-12-06 "All are approved", and on Mosiah 18:10 "that feels like the ATU to me").
- OUTER_BOUND_WORD_PROXY, note of 2026-12-06: w145 (a) and w152 (a)'s size reading.

**Revision 2 (after atu-method held 80e4b70 for two fixes).**
- *(2) The bound.* "Within the outer bound" means 35 syllables or fewer and nothing else. 80e4b70 also let any line of 25 words or fewer through; 3 Ne 2:18's 24-word, 43-syllable line showed the gap. w130 now reads the bound through `within_bound`, the same test `SEAM_SYLLABLE_BOUND` (merged from frame-batch 07b52a4) uses for its forced-split exemption. There is one syllable-bound implementation. 80e4b70's own exemption is withdrawn.
- *(1) The new-referent exemption is kept but logged.* Every join it alone releases is listed apart (`SEAM_W130_SHELL=0` turns it off; the w130-shell output lists the seam-level joins). The wiki is being asked how FW-MOT-REF reads at a role phrase.

**Default build.** Everything is behind `SEAM_W130` (default off). The branch's default build (main 4bcab5c + frame-batch + this change) is byte-identical to main 4bcab5c's default build in both bands. The only other difference is the summary output's anchor report: Mosiah 18:10's withdrawn anchor reads 2/2 instead of 3/3.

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
- The inner clause keeps its own seam.

**(b) The new-referent exemption** (`_w148_shell`; our reading, held for the wiki).
- w130's stand-in for FW-MOT-REF (an *a / an* among the phrase's first four words) does not fire when the article's noun, or a conjunct of it, takes its own content clause. Examples: "as a witness … that ye have entered", "with an oath that".
- `SEAM_W130_SHELL=0` turns the exemption off.

**(c) The bound** (`within_bound`).
- w130 acts only on a span within 35 syllables: the frame-marker is not counted, and exactly 35 is within. Word count plays no part.
- A span past the 25-word proxy but within 35 syllables escapes the proxy's forced split only under `SEAM_SYLLABLE_BOUND`. So SEAM_W130 is meant to run with that switch, and its reach below is measured on top of it.

**(d) The complex preposition** (`_w130_cprep`).
- "according" with its `fixed` "to", and "concerning" as the `case` marker of a nominal, are prepositions, not predicates. The parser tags both VERB at the 99 sites `even_slot_reach.py` found.
- "according as" opens a clause and is not read as a preposition.
- No parse file is edited.

**Mosiah 18:10 flips** from must-keep to must-join.
- Its layout leaves `ANCHORS_SPLIT`, which removes the m92 protection. Stan's two *that*-clause breaks there stay.
- The S-h typing at "as a witness" stays, as typing only.

**Holds.**
- No list in seam_sim or its side files held the w148 verses apart. The `_w130_phrase` refusal was the hold.
- Hel 16:5 is on `switch-gate-held.txt`, a publish-level hold for the shipped switches. Its verse also changes at "repenting / and confessing" and is in OUTER_ATU review. Not edited.
- The w147 particle-extent sites are unchanged with the switch on (asserted): Alma 10:18, 27:17, 29:16, 54:9, Hel 3:34.
- TRAIL_BARE is not built.

## 2. Calibration (`calibrate_new`)

| Case | Kind | Result |
|---|---|---|
| Mosiah 18:10's joined line: 35 syllables; Mosiah 18:13's line "having authority … serve him": 32; 3 Ne 2:18's 24-word line: 43 | the bound, by the one counter | 18:10 and 18:13 within; 3 Ne 2:18 past |
| Mosiah 18:10 "…in the name of the Lord, / as a witness before him that ye have entered into a covenant with him" | must-join, both bands | joined |
| Mosiah 18:13 "having authority from the Almighty God, / as a testimony that …", on its 19-word, 32-syllable span | must-find, both bands | joined |
| Mosiah 21:35; Alma 24:16, 30:41 (both phrases), 34:41, 44:11, 47:6 | must-find (released), both bands; with the exemption on | joined |
| Hel 16:5 "/ to the intent that they might believe" | must stay joined | joined |
| 1 Ne 7:12 "according to his will, / for the children of men" | must-find (w145 (a)) | joined |
| Alma 41:2 (the only *according to* aside) | must-not: unchanged by the switch | unchanged |
| Alma 10:18, 27:17, 29:16, 54:9, Hel 3:34 (w147 particle-extent) | must-not: unchanged by the switch | unchanged |
| 1 Ne 12:19 *according to*, 2 Ne 10:1 *concerning this* | preposition | yes |
| 2 Ne 28:1 *according as* | not a preposition | correct |
| Ether 1:43 | read through Stan's w73 pin | the pin holds the break |

Every calibration passes (rc 0) in five builds:
- the default build;
- SEAM_W130=1;
- SEAM_SYLLABLE_BOUND=1 + SEAM_W130=1;
- the same with SEAM_W130_SHELL=0;
- the same with SEAM_EVEN_SLOT=1, which changes no line.

The tail of the SEAM_SYLLABLE_BOUND=1 + SEAM_W130=1 run:

```
SEAM_W130: 288 joins on a span past the 25-word proxy but within 35 syllables, in 138 verses (w130-syllable-bound.txt; w152 (a); SEAM_SYLLABLE_BOUND=1)
SEAM_W130: the content-clause noun's new-referent exemption (SEAM_W130_SHELL=1) released 17 seam joins in 8 verses (the w130-shell output; held for the wiki)
rc 0
```

**Mosiah 18:13 in the whole verse.** The verse's input line is 32 words and 50 syllables. OUTER_ATU's forced split cuts it at "/ until you are dead", which leaves a 23-word, 38-syllable span. That span is past the bound, so w130 does not act there. But the engine forces only past 25 words, so the span is scored, and "/ as a testimony" is taken. `SEAM_SYLLABLE_BOUND` does not cover this: it only exempts lines between 25 words and 35 syllables. Treating a line of 25 words or fewer but over 35 syllables as past the bound is a separate step. That decides 18:13's whole-verse layout, and it is for atu-method.

## 3. Reach

### SEAM_SYLLABLE_BOUND=1 + SEAM_W130=1, against SEAM_SYLLABLE_BOUND=1 (this switch's own reach)

| | read-aloud | silent |
|---|---:|---:|
| verses changed | 51 | 27 |
| lines | 256 → 207 | 122 → 97 |
| breaks joined | 52 | 27 |
| breaks added (a break moved) | 3 | 2 |
| Skousen toward / away / n.a. (each changed break) | 22 / 33 / 0 | 10 / 19 / 0 |

The joined breaks below are typed by the phrase that opened the line, read from the parse. "Past the proxy" counts the joined breaks whose new line runs past 25 words. "Exemption only" counts the changes that stand only with the new-referent exemption. Both of those rows overlap the others.

| Class | Read-aloud: breaks; Skousen toward / away | Silent: breaks; Skousen toward / away |
|---|---|---|
| content clause in the noun (w148 / w152) | 8; 5 / 3 | 5; 2 / 3 |
| relative in the phrase (w148 (a)) | 7; 0 / 7 | 5; 0 / 5 |
| *according to* / *concerning* (the 99) | 7; 2 / 5 | 6; 1 / 5 |
| plain trailing phrase (w130 as built) | 30; 14 / 16 | 11; 7 / 4 |
| past the proxy (any class) | 5; 1 / 4 | 6; 1 / 5 |
| **exemption only** (any class) | **9 changes in 7 verses; 6 / 3** | **5 changes in 5 verses; 2 / 3** |
| added (a break moved) | 3; 1 / 2 | 2; 0 / 2 |

**Exemption only.** These changes stand only with the new-referent exemption; with `SEAM_W130_SHELL=0` they build as the switch-off build.
- Mosiah 18:10 and 21:35;
- Alma 24:16, 30:41 (two phrases), 34:41, 44:11, 47:6.

At the seam level the exemption released 17 joins in 8 verses (the w130-shell output). Alma 24:16's read-aloud join also moves a break, to "bury them deep in the earth, / that they may be kept bright, as a testimony …". The full list is the w130-shell-only output in the private folder.

**Moved breaks, flagged for the two-lens gate.**
- Jacob 1:2 (silent): the *concerning*-phrase joins the exception "save it were lightly", not its verb *touch*, and the break moves before "save it were lightly". In the read-aloud band the same join happens with no move.
- Alma 1:14 (silent): "… by Mosiah, / our last king".
- Alma 24:16 (read-aloud, exemption only): see above.
- Alma 18:43 (read-aloud): "as if he were dead for the space of two days / and two nights". SEAM_W130 made this on main already.
- Moroni 1:3 (read-aloud): "I wander / whithersoever I can for the safety of mine own life". SEAM_W130 made this on main already.
- Alma 43:3 "And now I return / to an account of the wars …" is **SEAM_SYLLABLE_BOUND's own move**: the build with that switch alone makes it. SEAM_W130 does not change it.

### SEAM_W130=1 alone, against the switch off (without the syllable switch)

| | read-aloud | silent |
|---|---:|---:|
| verses changed | 73 | 47 |
| lines | 344 → 274 | 196 → 153 |
| breaks joined / added | 74 / 4 | 47 / 4 |
| Skousen toward / away | 36 / 42 | 25 / 26 |

Without SEAM_SYLLABLE_BOUND, the 25-word proxy still force-splits a line within 35 syllables wherever w130 refuses its natural seam, and the cut lands elsewhere. Hel 16:12 "and do more / and more" is the example from 80e4b70's first trial. This is why the switch is meant to run with SEAM_SYLLABLE_BOUND.

Review-held and OUTER_ATU review lists: unchanged by SEAM_W130 in each pair above.
