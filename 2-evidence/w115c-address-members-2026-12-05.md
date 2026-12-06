# w115 (c2): a multi-member address may split between its members (SEAM_W115C, default off), and the 2 Ne 33:13 parse fold it ships with

**Ruling.** atu-nlp-wiki w115 (c2), Stan 2026-12-05 (*"c2"*). FW-ADDRESS as amended (atu-method df33f38): an address with several members may split between its members, so a member may stand as its own line; a single address still may not stand alone; a whole-turn address still starts its own line.

**Build** (`seam_sim.py`, `_address_member_side`): the l.76 bar (SEAM_G1) stands down for a line whose address words are whole member(s) of an address with two or more members.
- **Members** are the vocative and its appos / conj members.
- **Some other member must stay off the line.** The address is split *between* members, never lifted out whole.
- Other words on the line may only be what `_address_like` already allows (a coordinator, a lone conjunct, a discourse word).
- **The whole-address rule came from the first reach run.** Without it, the switch put whole addresses on their own lines at 1 Ne 8:4 "But behold, Laman and Lemuel, /", 2 Ne 4:5, Alma 26:1, Alma 38:5, and, on the "I, Zeniff" / "I, Moroni" misparse, Mosiah 10:19 and Moroni 1:1. All six are m65 violations, and all six are gone.

**Calibration** (in-script, switch on):
- **Must-find:** on the parse audit's adjudicated 2 Ne 33:13 (applied in memory), the read-aloud band splits "And now, my beloved brethren, / all those who are of the house of Israel". The silent band keeps the 13-word address line whole by length (FW-SIZE-BAND: the read-aloud band governs).
- **Must-not:** 1 Ne 8:4 "But behold, Laman and Lemuel, / I fear" stays barred (a whole address). G1's own single-address calibration also runs with the switch on.

**Reach on the live parse:** 0 verses, both bands. The switch acts only once a parse reads an address's members as address. Default run: v5 identical to HEAD (see the commit).

## The combined change for 2 Ne 33:13 (ships together, per atu-method)

Three pieces ship as one change:
- the parse audit's eight confirmed entries (`atu-method/2-evidence/parse-audit/runs/pilot-2026-12-05-confirmed.json`: brethren → vocative; ends → NOUN conj of brethren, with ye / all / earth; one → PRON; Farewell → INTJ; "come" → advcl of Farewell);
- SEAM_W115C;
- SEAM_W115A (for "Farewell until …", FW-PERFORMATIVE's "a quoted Farewell").

**Read-aloud band:**
- published: "And now, my beloved brethren, all those who are of the house of Israel, / and all ye ends of the earth, / I speak unto you as the voice of one crying from the dust: Farewell / until that great day shall come."
- combined: "And now, my beloved brethren, / all those who are of the house of Israel, / and all ye ends of the earth, / I speak unto you as the voice of one crying from the dust: / Farewell until that great day shall come."

The published "/ and all ye ends of the earth," is kept, as atu-method asked. The gold-pilot witnesses split there (read locally by path, not copied).

**Without SEAM_W115A**, the address split happens but "Farewell" stays on the frame line ("… dust: Farewell / until …").

**Silent band** (simulation only): "And now, my beloved brethren, all those who are of the house of Israel, / and all ye ends of the earth, / I speak unto you as the voice of one crying from the dust: / Farewell until that great day shall come."

**Why each correction matters:**
- Without the "one" → PRON entry, the read-aloud layout breaks "as the voice of one / crying from the dust". So the eight entries must go together.
- The seventh W115A pass (the Farewell reading, the *there be* exclusion) alone changes only Alma 7:7, which goes back to the edition's line.
