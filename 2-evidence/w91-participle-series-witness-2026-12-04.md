# w91 witness - participle-clause series of three or more (15 series, 15 verses)

Base run `base16`, candidate run `sa3` (SA_DEFAULT batch). Layout per band: alike-all / alike-none / uneven over the member seams (members 2..n). 'alike' is w91's projection: all member seams, or none where a member's line would be under 3 words (w79's floor). Seg words = words from each member's seam to the next.

- oral: base {'alike-all': 11, 'uneven': 4}; candidate {'alike-all': 11, 'uneven': 4}
- silent: base {'alike-all': 4, 'uneven': 10, 'alike-none': 1}; candidate {'alike-all': 6, 'uneven': 9}
- alike would give: {'all': 13, 'none (w79 floor)': 2}
- Stan lines touched: 1 series

| verse | members | seg words | alike | base oral | cand oral | base silent | cand silent | Stan lines |
|---|---|---|---|---|---|---|---|---|
| jarom 1:11 | exhorting / teaching / persuading | [9, 13, 19] | all | alike-all | alike-all | alike-all | alike-all |  |
| mosiah 3:5 | working / healing / raising / causing | [3, 5, 3, 22] | all | alike-all | alike-all | uneven | uneven |  |
| mosiah 4:26 | feeding / visiting / administering | [8, 3, 13] | all | alike-all | alike-all | uneven | alike-all |  |
| mosiah 15:9 | ascended / having / filled / broken / redeemed | [4, 5, 14, 14, 9] | all | alike-all | alike-all | uneven | alike-all |  |
| mosiah 26:37 | walking / receiving / baptizing | [4, 2, 3] | none (w79 floor) | uneven | uneven | alike-none | uneven | calibration assert |
| mosiah 26:38 | walking / teaching / suffering / persecuted | [4, 8, 5, 14] | all | alike-all | alike-all | uneven | uneven |  |
| mosiah 27:9 | stealing / causing / giving | [7, 6, 14] | all | alike-all | alike-all | uneven | uneven |  |
| mosiah 27:32 | traveling / publishing / preaching / persecuted / smitten | [7, 13, 9, 8, 6] | all | alike-all | alike-all | alike-all | alike-all |  |
| alma 1:1 | warred / walking / leaving | [5, 4, 7] | all | alike-all | alike-all | uneven | uneven |  |
| alma 7:23 | diligent / asking / returning | [11, 12, 11] | all | uneven | uneven | uneven | uneven |  |
| alma 12:31 | becoming / knowing / placing | [4, 4, 7] | all | alike-all | alike-all | alike-all | uneven |  |
| helaman 4:12 | withholding / withholding / smiting | [6, 6, 8] | all | alike-all | alike-all | uneven | alike-all |  |
| helaman 7:4 | usurped / seeing / laying / doing | [1, 27, 14, 8] | all | uneven | uneven | uneven | uneven |  |
| 3nephi 2:3 | leading / tempting / causing | [7, 2, 12] | none (w79 floor) | uneven | uneven | uneven | uneven |  |
| ether 12:3 | going / exhorting / saying | [8, 14, 10] | all | alike-all | alike-all | alike-all | alike-all |  |

## Notes

- **Membership is w91's, strict:** every member meets w86's arm (`seam_probe.part_clause` for a conj member). 1 Ne 2:16 is therefore **not** a series: "and also having great desires" follows the noun "stature", and part_clause's noun guard (Quirk §15.61) rejects it, leaving a pair (young / large) under w86.
- **Two parse-shape rows to read with care:** Hel 7:4 (the parse hangs the verse-opening "And" on "usurped", so the member order is the parse's, not the text's), and Mosiah 3:5 (the main participle "working" grouped with the *such as* examples "healing … raising … causing").
- **Mosiah 26:37's published line** is "walking circumspectly before God, / receiving many, and baptizing many." (one plus two; atu-method: Skousen has the same). Neither alike nor the S-a default produces it: a review case and a calibration case for w79's floor.

## Held in the SA_DEFAULT batch (atu-method 2026-12-04)

Verses where the batch changes the lines and leaves an uneven participle chain keep their published lines until w91 is audited and built: Mosiah 3:5 (silent), Mosiah 26:37 (both bands), Alma 1:1 (silent), Alma 7:23 (silent), Alma 12:31 (silent), 3 Ne 2:3 (both bands). Uneven but unchanged from the published lines: Mosiah 26:38, Mosiah 27:9 (silent), Alma 7:23 (oral), Hel 7:4 (both).

Tool: `5-machinery/scripts/w91_series_witness.py <base_run> <candidate_run> --out <md>` (report only; calibrated in-script: must find Mosiah 26:37, must not find 1 Ne 1:8's gerunds under a preposition).
