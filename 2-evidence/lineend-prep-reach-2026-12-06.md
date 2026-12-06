# SEAM_LINEEND_PREP reach: a line never ends on a preposition whose object is still to come (2026-12-06)

For atu-method's two-lens gate. **Default off; not shipped.** Stan 2026-12-06 on 1 Ne 8:27 (published, and made by the
default engine): "and pointing their fingers towards those who had come at / and were partaking of the fruit." - "you
can't end a line on at".

Canon, FW-BAR-LINEEND (atu-method/1-method/framework.md, step 1's bars), quoted:

> end a line right after any of these, when its word, phrase or clause is still to come (seam.md § "Not a seam"): a
> preposition, a determiner, an auxiliary, a subordinator, a relative or interrogative word on its own (...), a
> coordinator, a focusing word (*also*, *even*), a lone *behold* (w62) or the infinitive *to*. A stranded preposition or
> a postposed *also* that ends its clause is not barred (Alma 31:28 "ornamented with; / and behold"; 1 Ne 8:33 "fruit
> also; / but").

"at" here is right-node raising: "come at [the fruit] and were partaking of the fruit". Its object is still to come, so
the line end is barred; it is not a stranded preposition (nothing before it is its object).

## Why the shipped bars miss it (run on the live parse, v0-cache + a61)

The parse of 1 Ne 8:27: `43 come VERB acl:relcl > 40 those`, **`44 at ADP obl > 43 come`, no dependents**, `45 and CCONJ
cc > 47`, `47 partaking VERB conj > 43`, `48 of ADP case > 50`, `50 fruit NOUN obl > 47`. The break is the engine's own
seam (the generator's input has "towards those who had come at and were partaking of the fruit." on one line), so it
passes `grammar_bar`. Three checks look at it, and each misses (line numbers of seam_sim.py at 0fd5cc8):

- `line_end_reason` (SEAM_LINE_END, shipped), seam_sim.py:6211 `elif up == "ADP" and rel in ("case", "mark") and
  after(h) and not punct_after` - "at" is `obl`, not case / mark, and its head "come" is before the break.
- `grammar_bar`, seam_sim.py:1991 `if lastw.upos in ("ADP", "DET", "AUX", "SCONJ") and lastw.head and int(lastw.head)
  >= i` - the head (43) is before the seam (45).
- `grammar_bar`, seam_sim.py:1999 `if last in PREPOSITIONS and len(w2) > 1 and w2[0].upos == "CCONJ" and (w2[1].form or
  "").lower() in PREPOSITIONS` - written for "in / and through the Holy Messiah" (2 Ne 2:6). Its comment (1995) names 1
  Ne 8:27, but the test needs the next line's second word to be a preposition; here it is "were".

The parse gives the shared "at" no object of its own, so every deprel- or head-keyed test passes it.

## The class, corpus-wide

Census (`5-machinery/scripts/lineend_prep_census.py`): every line break inside a verse whose line's last word is an ADP,
or an ADV / PART / SCONJ spelled like a preposition or particle, classed from the tree. Full site lists:
[v5-published.md](lineend-prep-census-2026-12-06/v5-published.md),
[default-build-oral.md](lineend-prep-census-2026-12-06/default-build-oral.md),
[default-build-silent.md](lineend-prep-census-2026-12-06/default-build-silent.md) (the switch's verdict marked BAR).

| class | v5 | default oral | default silent |
|---|---|---|---|
| all line ends on a preposition-like word | 503 | 470 | 404 |
| **object still to come** (barred by the canon) | **2** | **1** | **0** |
| of which right-node raising | 2 | 1 | 0 |
| ADP with no object of its own, object before (prepositional passive, relative / infinitival gap, relative "that" parsed mark) | 13 | 10 | 8 |
| case / mark, head (object) before - stranded | 10 | 7 | 7 |
| ADP heading a relative clause (*whatsoever place they were in*) | 2 | 2 | 2 |
| verb particle, compound:prt (*broken off*, *came over*) | 171 | 160 | 138 |
| ADV / PART / SCONJ with a preposition's spelling (*forth*, *away*, *round about*, *thereof*, *went in*) | 305 | 290 | 249 |

Object still to come, every site:

- **1 Ne 8:27** (v5 and default oral): "towards those who had come at / and were partaking of the fruit." - right-node
  raising; "at" obl, no dependents. Not in the default silent build (its line is not cut there).
- **Alma 13:3** (v5 only): "which was prepared with, / and according to, a preparatory redemption for such." - right-node
  raising; "with" case of "redemption", after the break. SEAM_LINE_END's preposition test exempts it only because a comma
  follows (`not punct_after`). The default engine already lays it whole; the published line survives through
  ud-fold-held.txt and switch-gate-held.txt.

No ADV- or PART-tagged word governs a later object anywhere: every ADV-spelled preposition at a line end is intransitive
or a pro-form (*went in / unto the prison*, *go in / to possess*, *enter in*, *round about*, *therein*, *thereof*,
*surrounded ... without*). The rest of the right-node-raising SHAPE (a coordinator and a conjunct of the word's head on
the next line) is particles (*arose up / and stood*, *came over / and dwelt*) and two prepositional passives whose object
is their subject (3 Ne 10:13 "were they fallen upon / and crushed to death"; Moroni 6:4 "were wrought upon / and
cleansed") - none barred.

## The rule (structural; no word list, no punctuation)

`lineend_prep_reason` (seam_sim.py, after `lone_end_join`): a line may not end on an **ADP** (whatever its deprel) that
has **no object before the break** and whose **object is still to come**.

- no object before: not a case / mark whose head is before the break (stranded: *which they are ornamented with*); no
  word of its own before the break; no gap before it that its object fills - the subject of a be + participle verb, read
  through a conjunct with no subject or auxiliary of its own (*to be acted upon*, *were they fallen upon*), or the
  relativized slot of a relative / infinitival relative clause whose relative word is not its subject (*the disadvantages
  they labored under*, *no one to confer it upon*; not *those who had come at*, where "who" is the subject).
- still to come: a case / mark whose head is after the break (Alma 13:3, the comma notwithstanding); a word of its own
  after the break; or a conjunct of its head after the break carrying an object of its own (right-node raising).
- free: `compound:prt` particles and every non-ADP; a sentence edge; a preposition whose object is nowhere after the break
  (Mosiah 11:11 "rest their bodies and their arms upon / while they should speak", its relative "that" parsed a mark).

Hooked in `grammar_bar` (the engine's own seams; this is the one that reaches 1 Ne 8:27) and as `lineend_prep_join` on
the input's breaks (`_input_passes`, after `lone_end_join`; joins, as SEAM_LINE_END does - it joined none in this build).

Potential reach, every ADP in the live parse with a break planted right after it, beyond what SEAM_LINE_END already bars
([potential-reach-tokens.md](lineend-prep-census-2026-12-06/potential-reach-tokens.md)): 6 tokens - 1 Ne 8:27 *at*, Alma
13:3 *with*, and four inside a word or idiom the layout never cuts (3 Ne 27:11 "by / and by", 4 Ne 1:17 "manner of /
-ites", Ether 9:5 "father-in / -law" twice).

## Calibration (seam_sim.calibrate_new, under the switch; the full run passes every calibration)

- must-find: 1 Ne 8:27 "who had come at /" - the detector fires, and with the switch on no line ends on "at" in either
  band ("come at and were partaking" stays on one line); Alma 13:3 "prepared with, /" - the detector fires.
- must-not (planted break; detector silent; the verse laid out the same with the switch on and off, both bands):
  intransitive particles 3 Ne 20:2 "they arose up / and stood upon their feet", 1 Ne 8:30 "fell down / and partook of
  the fruit", Ether 9:9 "came over / and dwelt with Omer", Alma 3:20 "came in / upon the people of Nephi", Alma 14:5 "went
  forth / and witnessed"; stranded passives 3 Ne 10:13 "were they fallen upon /", Moroni 6:4 "were wrought upon /";
  relative gaps Mosiah 29:35 "they labored under, /", Alma 10:19 "to confer it upon, /"; object nowhere after, Mosiah
  11:11 "their arms upon /".

## Reach (default build vs SEAM_LINEEND_PREP=1, seam_sim.py on this commit)

Default build byte-identical, both bands, to the engine at 0fd5cc8 (diffed folder against folder).
Full report: [switch-reach.md](lineend-prep-census-2026-12-06/switch-reach.md) (`lineend_prep_reach.py`).

- oral: 1 verse changed (held: ud-fold-held.txt) - 1 break removed (in the published text), 0 added.
- silent: 0 verses changed.

**1 Ne 8:27 (oral)**, held on `5-machinery/scripts/ud-fold-held.txt`:

| | lines (syllables) |
|---|---|
| v5 | And it was filled with people, both old and young, (11) / both male and female; (5) / and their manner of dress was exceedingly fine; (12) / and they were in the attitude of mocking (11) / and pointing their fingers towards those who had come at (13) / and were partaking of the fruit. (8) |
| on | And it was filled with people, both old and young, both male and female; (16) / and their manner of dress was exceedingly fine; (12) / and they were in the attitude of mocking (11) / and pointing their fingers towards those who had come at and were partaking of the fruit. (21) |

(The first-line join is the default engine's, not this switch's.) Because the verse is on ud-fold-held.txt, publishing
keeps the v5 lines - "come at /" stays on the site until the UD fold's gate releases 1 Ne 8:27, with or without this
switch; the same holds for Alma 13:3 "with, /" (ud-fold-held.txt and switch-gate-held.txt). Skousen: counts in the
reach report only; his per-break marks are in the private review folder (third-party arrangement).
