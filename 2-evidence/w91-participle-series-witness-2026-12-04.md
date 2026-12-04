# w91 witness - participle-clause series of three or more (18 series, 18 verses)

Base run `base16`, candidate run `sa3` (SA_DEFAULT batch). Layout per band: alike-all / alike-none / uneven over the member seams (members 2..n). 'alike' is w91's projection: all member seams, or none where a member's line would be under 3 words (w79's floor). Seg words = words from each member's seam to the next.

- oral: base {'uneven': 5, 'alike-all': 13}; candidate {'alike-all': 14, 'uneven': 4}
- silent: base {'uneven': 12, 'alike-all': 5, 'alike-none': 1}; candidate {'alike-all': 9, 'uneven': 9}
- alike would give: {'all': 16, 'none (w79 floor)': 2}
- Stan lines touched: 3 series

| verse | members | seg words | alike | base oral | cand oral | base silent | cand silent | Stan lines |
|---|---|---|---|---|---|---|---|---|
| 1nephi 2:16 | young / large / having | [3, 5, 12] | all | uneven | alike-all | uneven | alike-all | calibration assert |
| jarom 1:11 | exhorting / teaching / persuading | [9, 13, 19] | all | alike-all | alike-all | alike-all | alike-all |  |
| mosiah 3:5 | healing / raising / causing | [5, 3, 22] | all | alike-all | alike-all | uneven | alike-all |  |
| mosiah 4:26 | feeding / visiting / administering | [8, 3, 13] | all | alike-all | alike-all | uneven | alike-all |  |
| mosiah 15:9 | ascended / having / filled / broken / redeemed | [4, 5, 14, 14, 9] | all | alike-all | alike-all | uneven | alike-all |  |
| mosiah 17:20 | suffered / put / sealed | [5, 15, 10] | all | alike-all | alike-all | alike-all | alike-all |  |
| mosiah 26:37 | walking / receiving / baptizing | [4, 2, 3] | none (w79 floor) | uneven | uneven | alike-none | uneven | calibration assert |
| mosiah 26:38 | walking / teaching / suffering / persecuted | [4, 8, 5, 14] | all | alike-all | alike-all | uneven | uneven |  |
| mosiah 27:9 | stealing / causing / giving | [7, 6, 14] | all | alike-all | alike-all | uneven | uneven |  |
| mosiah 27:32 | traveling / publishing / preaching / persecuted / smitten | [7, 13, 9, 8, 6] | all | alike-all | alike-all | alike-all | alike-all |  |
| alma 1:1 | warred / walking / leaving | [5, 4, 7] | all | alike-all | alike-all | uneven | uneven |  |
| alma 7:23 | temperate / diligent / asking / returning | [5, 11, 12, 11] | all | uneven | uneven | uneven | uneven |  |
| alma 9:21 | visited / conversed / spoken / having | [8, 4, 11, 26] | all | alike-all | alike-all | uneven | uneven |  |
| alma 12:31 | becoming / knowing / placing | [4, 4, 7] | all | alike-all | alike-all | alike-all | uneven |  |
| helaman 4:12 | withholding / withholding / smiting | [6, 6, 8] | all | alike-all | alike-all | uneven | alike-all |  |
| helaman 7:4 | usurped / seeing / laying / doing | [1, 27, 14, 8] | all | uneven | uneven | uneven | uneven | REVIEW: member order as parsed (the verse-opening 'And' hangs on 'usurped') |
| 3nephi 2:3 | leading / tempting / causing | [7, 2, 12] | none (w79 floor) | uneven | uneven | uneven | uneven |  |
| ether 12:3 | going / exhorting / saying | [8, 14, 10] | all | alike-all | alike-all | alike-all | alike-all |  |
## Notes

- **Membership (atu-nlp-wiki 35bed89, witness only - nothing in the engine):** every member meets w86's arm (`seam_probe.part_clause` for a conj member), except that a participle clause tied by its coordinator to a sister that meets the arm skips w86's noun condition, and an example after *such as* is no member alongside the participle it illustrates.
- **Against the first run (15 series):** 1 Ne 2:16 enters (young / large / having; "and also having great desires" now counts as the coordinated sister); Alma 9:21 enters (visited / spoken / having, by the same sister rule); Mosiah 3:5 is now healing / raising / causing ("working" left out). Nothing leaves.
- **Flagged for review:** Hel 7:4 is reported in the parse's member order (the verse-opening "And" hangs on "usurped").
- **Mosiah 26:37's published line** is "walking circumspectly before God, / receiving many, and baptizing many." (one plus two; atu-method: Skousen has the same). Neither alike nor the S-a default produces it: a review case and a calibration case for w79's floor.

## Held in the SA_DEFAULT batch (atu-method 2026-12-04)

Six verses keep their published lines until w91 is audited and built: Mosiah 3:5 (silent), Mosiah 26:37 (both bands), Alma 1:1 (silent), Alma 7:23 (silent), Alma 12:31 (silent), 3 Ne 2:3 (both bands). Under the 35bed89 membership the hold test (batch changes the lines and leaves the chain uneven) still selects five of them; Mosiah 3:5 would leave (its examples series comes out alike), but stays held as instructed. Uneven and unchanged from the published lines: Mosiah 26:38, Mosiah 27:9 (silent), Alma 7:23 (oral), Hel 7:4.

Tool: `5-machinery/scripts/w91_series_witness.py <base_run> <candidate_run> --out <md>` (report only; calibrated in-script: must find Mosiah 26:37 and 1 Ne 2:16's three; must not put Mosiah 3:5's "working" with its examples; must not find 1 Ne 1:8's gerunds under a preposition).

## The wiki's Alma 9:21 check (2026-12-04)

"having conversed with angels" meets w86's arm (part_clause passes), but the parse labels it **parataxis** of "visited", an asyndetic sister after the semicolon, and the witness linked only conj, asyndetic advcl and advcl siblings. The cause was the witness's link rule, not the parse or part_clause. Parataxis sisters now count. Alma 9:21 is a series of four (visited / conversed / spoken / having): alike-all in oral, uneven in silent, the same on the shipped base and in the batch. The same gap dropped "temperate" from Alma 7:23 (now four members) and kept Mosiah 17:20 out (suffered / put / sealed, alike-all everywhere). The hold set does not change: 18 series in 18 verses.
