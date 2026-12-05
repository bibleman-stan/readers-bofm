# w112 (e) reach: a verb stays with its *from*-phrase (SEAM_FROM_OBJ, default off)

**Ruling.** atu-nlp-wiki w112 (e), Stan 2026-12-05: *"w112 - e"*. framework FW-BAR-COMP as amended in atu-method 6f63093: *preserve*, *save*, *deliver*, *defend*, *protect* or *keep* with an object stays with its *from*-phrase, coordinated objects included.

**Build.** `seam_sim.py`:
- `W112E_VERBS` lists the six verbs.
- `_w112e_from_ids()` finds each from-phrase.
- `w112e_bar()` is hooked first in `grammar_bar`, and runs only under `SEAM_FROM_OBJ=1`.
- **What it bars:** a break anywhere between a listed verb that has an object and the *from* of its phrase.
- **How it finds the phrase:** either the *from*-phrase is the verb's own (an obl with case *from*, or a clause with mark *from*), or it opens right after the verb's object phrase. The second case catches the parse hanging it on another verb: at Omni 1:2, "falling" is parsed advcl>fought.
- **What it leaves out:** a *from*-phrase naming a time.

**In-script calibration (m23).** It runs only with the switch on, and a failure stops the run.
- **Must-finds:** each must be barred by this bar, at a seam that exists.
  - 1 Ne 5:14 "household / from perishing"
  - Alma 58:8 "country / from falling"
  - Omni 1:6 "preserved them / from falling"
  - Omni 1:2 "the Nephites, / from falling"
  - Alma 9:10 "preserved them / from being destroyed" (barred before the switch too)
- **Must-nots:** the finder must not reach these.
  - 2 Ne 10:8 "gathered in from …", a verb off the list.
  - 2 Ne 1:24 "kept the commandments from the time …", a time phrase.

**Default run.** With the switch off, a full publish leaves v5 identical to HEAD (see the commit message for the count).

## Reach (seam_sim off vs on, both bands)

| Band | Verses | Breaks added | Breaks removed |
|---|---|---|---|
| oral | 4 | 2 | 4 |
| silent | 4 | 3 | 4 |

Verses: 1 Ne 5:14, Omni 1:2, Omni 1:6, Alma 58:8. Alma 9:10 does not change, because the old bar already held it.

**Skousen**, counts only (his lines stay local, in Stan's private folder: `reviews/w112e-reach-skousen-*-2026-12-05.md`):
- oral: 6 breaks changed, 1 toward Skousen and 5 away.
- silent: 7 changed, 2 toward and 5 away.
- Skousen breaks before the *from*-phrase at the long lines (see w112's witness count). Under w112 (e) that is witness divergence: the bar is source-grounded (Quirk's Type II; Matthiessen-1988).

### Lines (read-aloud band; silent identical except where noted)

**1 Ne 5:14**, the whole verse, as atu-method asked:
- before: … who was preserved by the hand of the Lord, / that he might preserve his father, Jacob, and all his household / from perishing with famine.
- after: … who was preserved by the hand of the Lord, / that he might preserve his father, Jacob, and all his household from perishing with famine.

The purpose join before "that he might preserve" is not touched (a21 under m122; the joined line would be 36 words). The last line is 15 words.

**Alma 58:8**
- before: … / to defend ourselves and our country / from falling into the hands of our enemies, / yea, …
- after: … / to defend ourselves and our country from falling into the hands of our enemies, / yea, …

**Omni 1:6**
- oral before: … / and kept and preserved them / from falling into the hands of their enemies, / yea, …
- silent before: … / after he had led them out of the land of Jerusalem and kept and preserved them / from falling into the hands of their enemies, / yea, …
- after (both bands): … / after he had led them out of the land of Jerusalem / and kept and preserved them from falling into the hands of their enemies, / yea, …

**Omni 1:2: a finding, not a pass.**
- before: Wherefore, in my days, I would that ye should know that I fought much with the sword to preserve my people, the Nephites, / from falling into the hands of their enemies, the Lamanites.
- after: Wherefore, in my days, / I would that ye should know that I fought much with the sword to preserve my people, the Nephites, from falling / into the hands of their enemies, the Lamanites.
- With the *from* seam barred, the 31-word sentence still splits under pressure. The split goes inside the *from*-phrase, "from falling / into the hands …", an S-h before *into*. *fall* is not on the prepositional-verb list (FW l.55), so the canon does not bar it. But the second line is only the rest of the prepositional object: it predicates nothing, which is w115 (a)'s principle for what cannot stand as its own line (FW-PERFORMATIVE as amended).
- Whether the w112 (e) bar should cover the whole prepositional object, the *from*-clause's own complement included, is for atu-method / the wiki. It is not built.
