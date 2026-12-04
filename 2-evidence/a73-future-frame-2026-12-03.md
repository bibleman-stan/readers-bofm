# a73 applied to the future frame (`SEAM_FRAME_FUTURE`, 2026-12-03)

**From the v5 defect scan (A73):** 13 published lines are the future frame alone ("And it shall come to pass /", 2 Ne 24:4). a73's test matched only "it came to pass".

**atu-method approved:** a73's reason is Stan's *"intrinsically a temporal framer"*. "it shall come to pass" is the same construction (extraposed *it*, *come to pass*, the framed clause); only the tense differs.

**The fix** (behind the flag). The frame test recognizes "it shall / will come to pass" in all four places:
- the frame-line pattern (`aictp_join`);
- `frame_words` (a73's no-count rule);
- `frame_words_tok` (w57 (d)'s closed frame list);
- the selection loop's bar.

a51's new-sentence half lives in the generator and is off by default (BOFM_A51), so it is untouched.

**Calibration:**
- 2 Ne 24:4 may not leave the frame alone;
- 1 Ne 22:1's "which shall come to pass" (its own subject) is no frame.

The text has two non-frame uses ("which shall come to pass", "when they shall come to pass"). Both have a subject other than *it*, so the test excludes them.

**Against flag off:**

| band | verses | breaks | Skousen toward / away |
|---|---|---|---|
| oral | 17 | −18, +0 | 14 / 2 |
| silent | 14 | −15, +0 | 12 / 2 |

Text integrity 0 in both bands; the default output is unchanged.

- **14 of the 18 oral joins** put the frame on the line it frames ("And it shall come to pass in that day, that …").
- **4 are knock-on joins.** Once the frame joins, seam_sim (which only splits) does not restore a generator break that sat inside that line, which is how a73's past-tense join already behaves:
  - 2 Ne 12:2 "…shall be established / in the top of the mountains";
  - 2 Ne 20:27 "…shall be taken away / from off thy shoulder";
  - 2 Ne 29:14 "…shall be gathered home / unto the lands";
  - 3 Ne 20:21 "…establish my people, / O house of Israel".

  Skousen sides with all four.
- **The 2 aways are frame joins** where Skousen keeps the frame on its own: 2 Ne 14:3 and 2 Ne 17:22.

Default off. To both lenses.
