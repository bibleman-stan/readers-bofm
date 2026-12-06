# Verb | governed-preposition breaks, verb not on PREP_VERBS (2026-12-06)

A batch for the wiki to grade under FW-BAR-COMP: every published (v5) break that falls directly between a verb and a
prepositional phrase it governs (the line ends on the verb, the next opens on the preposition of its `obl`), where the
verb's lemma is **not** on seam_sim's `PREP_VERBS` list (as the engine runs it with the shipped flags: the source list
plus rob added at import), so the obligatory-complement bar does not reach it. One row per
verb lemma + preposition. **Until a verb is graded, its published break stands (m41).**

- Source: the private stan-flags-w143 review folder (partA_classes, dated 2026-12-06), class VPP (78 breaks; Stan's
  Alma 48:25 *rejoice / over* and Alma 49:1 *approaching / towards* are its calibration cases). 5 of the 78
  have a listed verb and are left out here (come, depart, eat, flee, minister; of these,
  depart, flee are on the list but
  switched off in their bare motion sense by `PREP_LIST_OFF`, so the bar does not fire for them either); 73 breaks in 65 verb + preposition rows remain.
- "Complement bar fires today": today's engine (shipped flags) re-scores the seam inside the two v5 lines it joins, and
  the reason is an obligatory-complement bar (PREP_VERBS' required phrase, or the FW-BAR-COMP verb + preposition list
  `OBL_PREP` that `SEAM_BAR_COMP` reads, e.g. *grant unto*). "Any bar today": the seam is barred for any reason (tag).
- Engine: readers-bofm 4bcab5c with its committed flags (oral band).
- Counts and verse refs only; no line text. Script: verb_prep_unlisted, in the private regate-held review folder (2026-12-06).

| verb (lemma) | preposition | verses | published breaks | complement bar fires today | any bar today |
|---|---|---|---|---|---|
| awake | to | mosiah 2:40, ether 8:24 | 2 | no | none |
| establish | in | alma 5:2, helaman 3:23 | 2 | no | none |
| fill | with | alma 22:31, moroni 7:48 | 2 | no | none |
| fulfil | according | alma 13:26, 3nephi 28:7 | 2 | no | none |
| have | for | 1nephi 13:30, alma 7:5 | 2 | no | none |
| make | unto | 1nephi 13:23, 3nephi 21:7 | 2 | no | none |
| resolve | upon | alma 52:21, alma 54:3 | 2 | no | none |
| stand | before | alma 24:15, 3nephi 28:31 | 2 | no | [no seam] x1 |
| accurse | because | helaman 12:18 | 1 | no | none |
| approach | towards | alma 49:1 | 1 | no | none |
| attain | to | jacob 4:12 | 1 | no | none |
| awake | on | alma 52:1 | 1 | no | none |
| baptize | as | mosiah 21:35 | 1 | no | none |
| begg | for | mosiah 4:20 | 1 | no | none |
| begin | unto | 3nephi 21:7 | 1 | no | none |
| bless | according | 3nephi 28:23 | 1 | no | none |
| bless | unto | 3nephi 20:27 | 1 | no | none |
| build | for | moroni 7:1 | 1 | no | none |
| build | on | mosiah 11:13 | 1 | no | [no seam] x1 |
| compare | like | 1nephi 10:12 | 1 | no | none |
| compare | unto | 1nephi 15:12 | 1 | no | none |
| confine | to | alma 7:1 | 1 | no | none |
| consign | to | alma 42:1 | 1 | no | none |
| contend | with | mormon 2:25 | 1 | no | none |
| cover | with | ether 14:21 | 1 | no | none |
| deprive | of | alma 6:5 | 1 | no | none |
| destroy | according | helaman 8:20 | 1 | no | none |
| destroy | save | 1nephi 17:43 | 1 | no | [no seam] x1 |
| displease | with | mosiah 25:12 | 1 | no | none |
| do | according | alma 60:16 | 1 | no | none |
| do | with | mormon 8:15 | 1 | no | [no seam] x1 |
| doubt | in | 3nephi 5:1 | 1 | no | none |
| engrave | on | 3nephi 5:10 | 1 | no | none |
| engrave | upon | 1nephi 3:24 | 1 | no | none |
| establish | among | 1nephi 22:22 | 1 | no | none |
| fall | by | mosiah 3:11 | 1 | no | none |
| fall | into | alma 43:10 | 1 | no | none |
| fulfil | in | 3nephi 5:25 | 1 | no | none |
| grant | unto | alma 12:9 | 1 | yes | [grammar l.75] x1 |
| have | on | mosiah 5:4 | 1 | no | none |
| hoist | upon | alma 46:36 | 1 | no | none |
| labor | with | jacob 5:62 | 1 | no | [no seam] x1 |
| leave | unto | 2nephi 4:9 | 1 | no | none |
| liken | unto | 3nephi 14:26 | 1 | no | none |
| make | to | 1nephi 14:17 | 1 | no | none |
| people | with | mosiah 8:8 | 1 | no | none |
| preserve | for | alma 37:12 | 1 | no | none |
| rack | with | mormon 9:3 | 1 | no | none |
| raise | to | alma 11:45 | 1 | no | none |
| reced | from | ether 13:2 | 1 | no | none |
| receive | into | alma 40:12 | 1 | no | none |
| reign | over | alma 21:21 | 1 | no | none |
| rejoice | over | alma 48:25 | 1 | no | none |
| rest | for | 2nephi 8:4 | 1 | no | none |
| secret | in | alma 43:27 | 1 | no | none |
| see | with | ether 12:19 | 1 | no | none |
| settle | in | helaman 3:1 | 1 | no | none |
| shave | with | 2nephi 17:20 | 1 | no | [no seam] x1 |
| sorrow | for | mormon 5:11 | 1 | no | none |
| stand | against | 3nephi 3:3 | 1 | no | none |
| subsist | upon | ether 6:4 | 1 | no | [no seam] x1 |
| teach | after | 2nephi 25:5 | 1 | no | none |
| wait | for | 2nephi 6:13 | 1 | no | none |
| work | according | 1nephi 16:28 | 1 | no | none |
| worship | after | alma 31:12 | 1 | no | none |
