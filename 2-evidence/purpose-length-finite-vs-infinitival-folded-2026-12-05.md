# Purpose clauses: Skousen's break rate by the joined line's length, finite vs infinitival (report only)

atu-method 2026-12-04, after Stan's 1 Ne 5:6. Sites: a trailing purpose clause (advcl) after its verb, on the parse. J = words from the start of the published read-aloud line holding the governing verb to the end of the purpose clause (the clause counted whole). Rates = share of sites with a break before the opener; Skousen's only on verses whose words match his. Counts and rates only (third-party rule). Tool: `5-machinery/scripts/purpose_length_measure.py`.

| kind | J | n | Skousen n | Skousen breaks | published breaks |
|---|---|---|---|---|---|
| finite | <=15 | 124 | 124 | 31% (39) | 12% (15) |
| finite | 16-17 | 58 | 58 | 79% (46) | 21% (12) |
| finite | 18-19 | 59 | 59 | 90% (53) | 51% (30) |
| finite | 20-22 | 79 | 79 | 90% (71) | 61% (48) |
| finite | 23+ | 355 | 355 | 94% (332) | 72% (257) |
| infinitival | <=15 | 225 | 224 | 11% (24) | 17% (39) |
| infinitival | 16-17 | 63 | 63 | 41% (26) | 24% (15) |
| infinitival | 18-19 | 65 | 65 | 58% (38) | 43% (28) |
| infinitival | 20-22 | 87 | 87 | 40% (35) | 37% (32) |
| infinitival | 23+ | 205 | 205 | 64% (131) | 57% (116) |

## Stan's lines at a purpose site (7)

| verse | kind | opener | J | Stan | purpose clause |
|---|---|---|---|---|---|
| 1nephi 4:36 | finite | lest | 20 | breaks | lest they should pursue us and destroy us |
| mosiah 18:10 | finite | that | 20 | breaks | that he may pour out his Spirit more abundantly upon you |
| 2nephi 6:14 | infinitival | to | 12 | joins | to recover them |
| mosiah 18:32 | infinitival | to | 17 | joins | to hear the word of the Lord |
| 1nephi 5:6 | infinitival | to | 19 | joins | to obtain the record of the Jews |
| mosiah 18:25 | infinitival | to | 43 | breaks | to teach the people and to worship the Lord their God and also as ofte |
| 1nephi 19:10 | infinitival | to | 104 | breaks | to be lifted up according to the words of Zenock and to be crucified a |

## m134: the same table on the corrected parse, and the sites that changed class

atu-method eb7a2c9, for atu-nlp-wiki (m134: infinitival vs finite purpose). The table above is `purpose_length_measure.py` re-run on the folded live parse (v0-cache + load-time repairs + the audited overlay + a61). The 2026-12-04 table (`purpose-length-finite-vs-infinitival-2026-12-04.md`) was on the pre-fold parse.

**Sites that changed class** (`purpose_site_classes.py`: each trailing purpose site keyed by verse + the clause's first word; the true pre-fold parse = the backup cache read with `BOFM_AUDITED=0`): pre-fold 1,158 sites (391 finite, 767 infinitival), folded 1,322 (676 finite, 646 infinitival); **584 changed class**:

| from | to | sites |
|---|---|---|
| not purpose | finite | 307 |
| infinitival | not purpose | 188 |
| not purpose | infinitival | 67 |
| finite | not purpose | 22 |

The finite count nearly doubles. Why is not traced here: the likely reading - the audit relabels many *that* + *may / might* clauses advcl (the site definition is a trailing advcl) and many *to*-clauses as complements or relatives - is unverified; a per-site relation diff would settle it if the wiki needs it. No build follows (report only).

## Re-issued 2026-12-05 (for atu-nlp-wiki w135): the degree exclusion and two audited relabels

atu-method's speech / thought-verb audit (8fcf7f5: 37 confirmed purpose; 1 Ne 17:10 *make* re-headed to *go*, still purpose; Alma 30:54 *taken* ccomp of *pray*, out of the purpose count) is folded, and the detector now leaves out a result / degree *that*-clause (a *so* on a gradable governor, *such* on its noun, or an *insomuch / inasmuch* opener; calibrated: a planted *so great that … might* is excluded, and the four sites first flagged - Alma 37:46, Ether 1:38, Mosiah 2:27, Enos 1:13 - stay purpose: their *so* is anaphoric *thus*, *if it so be*, or *even so* answering *as*). In the corpus the exclusion removes no site (the one it found is the calibration's planted case), so the rates below differ from the first table only by the two relabels. **Open reading, not applied:** Alma 34:24 and 34:25 (*cry … that ye may prosper / increase*), counted finite (J 15 and 11) as the parse has them.

| kind | J | n | Skousen n | Skousen breaks | published breaks |
|---|---|---|---|---|---|
| finite | <=15 | 124 | 124 | 31% (39) | 12% (15) |
| finite | 16-17 | 58 | 58 | 79% (46) | 21% (12) |
| finite | 18-19 | 59 | 59 | 90% (53) | 51% (30) |
| finite | 20-22 | 78 | 78 | 90% (70) | 62% (48) |
| finite | 23+ | 355 | 355 | 94% (332) | 72% (257) |
| infinitival | <=15 | 225 | 224 | 11% (24) | 17% (39) |
| infinitival | 16-17 | 63 | 63 | 41% (26) | 24% (15) |
| infinitival | 18-19 | 65 | 65 | 58% (38) | 43% (28) |
| infinitival | 20-22 | 87 | 87 | 40% (35) | 37% (32) |
| infinitival | 23+ | 205 | 205 | 64% (131) | 57% (116) |

