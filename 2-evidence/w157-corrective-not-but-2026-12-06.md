# SEAM_W157: a restating corrective *not X, but Y* (w157 (b), default off)

**Origin.** Stan's Hel 3:33 flag (2026-12-06), ledgered by atu-method as CORRECTIVE_NOT_BUT_GAP and NOT_LINE_BAR_TOO_WIDE. atu-nlp-wiki ruled w157 (b), and atu-method carried it into FW-SEAM-SC at 82ff93e. The ruling, as `atu-method/1-method/framework.md` (FW-SEAM-SC) has it:

> **A corrective *not X, but Y* that restates a constituent already in its clause is an S-c aside, and its two halves are one unit:** the *but* seam inside it is held by a join weight below the outer bound, not a bar (w65) (atu-nlp-wiki w157 (b), entry audited 700721a, row audit pending; Stan 2026-12-06: *"w157b"*). Past the bound w134 (a) holds unqualified and no seam opens before the aside, so Hel 3:33 keeps Stan's line (*into the church / not into the church of God, but into the hearts of the people …*) only as a pin (m92). The restating class, by the wiki's reading: Hel 3:33, Alma 48:16, Alma 36:4 (two sites), 2 Ne 3:5, 3 Ne 3:7. Additive *not … alone / only … but* (Alma 26:28, 2 Ne 3:11) and first-mention *not … but* (Hel 6:24, Hel 16:20, Alma 26:26) keep their present typing.

**Scripts.**
- The build is in `5-machinery/scripts/seam_sim.py`, behind `SEAM_W157` (default off).
- The corpus scan, the probes, the syllable table and the per-break Skousen marks are in bom-reader-private `reviews/w157-build-2026-12-06/`.
- The class-finding work before the ruling is in bom-reader-private `reviews/hel-3-33-2026-12-06/` (31 *not … but* sites).

Only Skousen counts appear here.

---

## 1. The build

**The site test** (`w157_sites`, seam_sim.py l.2660-2728). It looks for a *not* with these properties:
- it is an `advmod` that stands before its head;
- the head is nominal or adjectival, with no subject and no copula of its own (a phrase, not a clause);
- the head has a later conjunct whose own coordinator is *but*.

That is the repudiatory pair (Quirk §13.32 p.935, §13.33 p.936). The site **restates** when an earlier sister phrase stands before the *not* with the same relation, the same governor and the same preposition.

A verbless *not*-phrase that the parse hangs as an apposition restates by its relation (Quirk §17.65):
- an `appos` restates its own governor (3 Ne 3:7: *not our slaves* on *our brethren*);
- a `parataxis` restates an earlier nominal of its governor that has the same preposition (2 Ne 3:5: *not the Messiah* on *raise*, restating *a righteous branch*).

What falls out:
- **Additive.** A restrictive focusing subjunct inside the *not*-phrase (*only, alone, merely, solely, simply, exclusively*; Quirk §8.116).
- **First mention.** No earlier sister phrase.
- **Clausal negation.** A head that is a verb, or a clause of its own (*seek not to counsel*; *I am not angry, but do rejoice*, Alma 61:9).

**Corpus scan** (live parse, 171 *not* + *but*-conjunct sites):

| result | sites |
|---|---|
| restating | 6 (exactly the wiki's class) |
| additive | 4 (1 Ne 22:9, Alma 26:28, Alma 32:23, Mormon 7:8) |
| first mention | 5 (Alma 26:26, Alma 60:36, Hel 6:24, Hel 16:20, 3 Ne 13:18) |
| clausal or verb head | 156 |

2 Ne 3:11's head *bringing* is tagged VERB, so it falls out as a verb head before the additive test is reached. It would fail that test too (*only*).

**What the switch does:**
- **(a) Typing** (seam_sim.py l.808-812). The seam before a restating site's *not* is typed S-c. That type replaces S-h, S-a or S-b there.
- **(b) The weight** (l.4592-4613). The *but* seam takes the join weight `W157_W`, which equals the threshold, while the line being split is within the outer bound. The bound is 35 syllables, and 35 is within (the same count `SEAM_OUTER_ATU` uses). Past the bound there is no weight. The seam before the aside is also closed there: w134 (a), "no seam opens before the aside".
- **(c) NOT_LINE_BAR_TOO_WIDE** (l.1924-1928). `grammar_bar`'s stranded-negator ruling (*understood me / not*) stands aside at a restating site's *not*. The *not*-phrase there opens its own constituent after a complete earlier sister, so it is not a negator stranded from its verb.

**The bar is narrowed nowhere else.** At a first-mention or postposed site, only punctuation tells *should be tried, not according to* (a constituent negator, Hel 6:24) from *That thou appear not unto men* (a postposed verb negator that the parse hangs on the noun, 3 Ne 13:18). So the bar keeps both. The rest of NOT_LINE_BAR_TOO_WIDE stays open for the wiki.

**Calibration** (`calibrate_new`, switch on; l.8573-8640):

| case | kind | asserted |
|---|---|---|
| Hel 3:33, Alma 48:16, Alma 36:4 ×2, 2 Ne 3:5, 3 Ne 3:7 | detector | these six sites and no other among the ten verses named |
| Alma 48:16 *not in the shedding of blood but in doing good,* | must-find, within the bound | on one line, both bands |
| Alma 36:4 *not of the temporal but of the spiritual,* / *not of the carnal mind but of God.* | must-find, within the bound | each pair on one line, both bands |
| 3 Ne 3:7 *not our slaves, but our brethren and partners of all our substance.* | must-find, within the bound | on one line, which opens on the S-c seam, both bands |
| Hel 3:33 (the engine's output, not Stan's pin) | must-find, **past the bound** (42-syllable line) | w134 (a): no line opens on *not into …* or *but into …*, and the verse goes to review |
| 2 Ne 3:5 | must-find, **past the bound** (51-syllable line) | the same, for *not the Messiah* / *but a branch* |
| Alma 26:28, 2 Ne 3:11 (additive); Hel 6:24, Hel 16:20, Alma 26:26 (first mention) | must-not | the layout is identical with the switch on and off, both bands |
| Jacob 4:10 *seek / not to counsel*, Alma 60:36 *I seek / not for honor*, Hel 6:24, Alma 26:26 | must-find for the bar | the stranded-negator bar still fires |

Tail of the switch-on build (exit 0):

```
calibration: SEAM_W157 passed - 6 restating sites found, no other; within the bound Alma 48:16, Alma 36:4 (both pairs), 3 Ne 3:7 whole; past the bound Hel 3:33, 2 Ne 3:5 w134 (a), review; must-nots Alma 26:28, 2 Ne 3:11, Hel 6:24, Hel 16:20, Alma 26:26 unchanged; stranded-negator bar kept at Jacob 4:10, Alma 60:36, Hel 6:24, Alma 26:26
SEAM_W157: the restating corrective not ... but reached 24 seam-bands in 5 verses (w157.txt)
must-join mosiah 18:32 silent: joined [Stan's Mosiah 18:32 line (R7INF's must-join is gated)]
class check INV_COP (live v5 cuts, fronted predicate / inverted copula): 1 - alma 26:5 'he field was ripe, and blessed / are ye, for ye did thrust in t'
```

**The default build is byte-identical** to main 4bcab5c's: every file in the output folder compares equal, both bands, all logs.

---

## 2. Reach, switch on against the default build

| | read-aloud | silent |
|---|---|---|
| verses | 3 | 2 |
| breaks added / removed | 3 / 2 | 2 / 1 |
| toward / away from Skousen | 3 / 2 | 2 / 1 |
| toward / away from the published text | 0 / 5 | 0 / 3 |
| UD-fold held (publish keeps published lines) | 1 (3 Ne 3:7) | 1 (3 Ne 3:7) |

Our own lines, with syllables and words:

**Alma 36:4** (both bands alike). The line is 27 words and 35 syllables, within the bound, so the word proxy forces a split. That split moves from inside the first pair to the S-c seam before the second pair.

| off | on |
|---|---|
| [19 syl] And I would not that ye think that I know of myself--not of the temporal | [26 syl] And I would not that ye think that I know of myself--not of the temporal but of the spiritual, |
| [16 syl] but of the spiritual, not of the carnal mind but of God. | [9 syl] not of the carnal mind but of God. |

The first pair's own S-c seam (*myself-- / not of the temporal*) is barred by the speech-frame bar (*know* is on SAYKNOW, read as cut from its complement). That bar is not this switch's. The gate should read it.

**Alma 48:16** (read-aloud only; silent already held the pair whole):

| off | on |
|---|---|
| [15 syl] and his heart did glory in it; not in the shedding of blood | [8 syl] and his heart did glory in it; |
| [5 syl] but in doing good, | [12 syl] not in the shedding of blood but in doing good, |

**3 Ne 3:7** (both bands). It is on `ud-fold-held.txt`, so publish keeps its published lines (*and become our brethren / that ye may be like unto us--not our slaves, …*).

| off | on |
|---|---|
| [33 syl] and become our brethren that ye may be like unto us--not our slaves, but our brethren and partners of all our substance. | [15 syl] and become our brethren that ye may be like unto us-- |
| | [18 syl] not our slaves, but our brethren and partners of all our substance. |

- The pair stays whole. The new break is the S-c seam before the aside, now unbarred and taken by the weights. It is the same shape as Stan's Hel 3:33 line.
- The published text does not break there. The gate should read this one.

**Unchanged and review-tier (no layout of their own, past the bound):**
- **Hel 3:33** (its line is 42 syllables). The switch adds nothing past the bound. The engine keeps the verse whole and sends it to review (the outer-review output). The published line is Stan's pin (`data/text-files/v4-editorial/final-pins.json`). The verse is also on `switch-gate-held.txt`.
- **2 Ne 3:5** (its line is 51 syllables). The same: review, and on `switch-gate-held.txt`.

**For the gate:** the three breaks counted away from Skousen (2 read-aloud, 1 silent) are named in the private report,
bom-reader-private the reach-local file in the private review folder.
