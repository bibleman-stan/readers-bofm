# Verb + object + with / of phrase: where the edition breaks (reach, 2026-12-05)

For atu-nlp-wiki's grading of FW-BAR-COMP's Type II prepositional object (Quirk: the preposition "is selected by reason of the verb"). The reader flagged 1 Ne 6:6 "that they shall not occupy these plates / with things which are not of worth unto the children of men." This measures the whole class so the wiki can grade it at once. Read-only: no rule, no data, no line changed.

## What was counted

Every place in the live parse (`bofm_generate.parse_book` + `seam_sim.apply_a61`) where a VERB has an `obj` child and an `obl` child whose `case` child is "with" or "of", the preposition coming after the object. One site per (verb, with/of phrase) pair, so a verb with two with-phrases counts twice. "out of" is kept as its own row (its case cluster is "out of"; the break is tested before "out"). Lemmas are the parse's own (it lemmatizes *slew* as `slew`, not `slay`).

- **Published break before**: a v5 line starts at the preposition (at "out" for out of).
- **Published break between**: a v5 line starts anywhere from the word after the verb up to and including the preposition (includes the break-before cases, and breaks inside or after the object, e.g. before an inserted "yea,").
- **Skousen**: the same two tests on his lines, only in verses whose words match ours letter for letter. Counts and rates only here; his per-site lines are local (bom-reader-private).

Positions are matched by cumulative [a-z0-9] letter count, as `skousen_column.py` does. Every site verse's parse words matched the published words (0 skipped); 1 site verse has Skousen words that differ (left out of his column).

## Calibration (m23)

```
CALIBRATION planted: no-obj sentence sites=0 (must 0), verb+obj+with sites=1 (must 1), with-before-obj sites=0 (must 0) -> PASS
CALIBRATION must-find 1 Ne 6:6 occupy...with: found=True published break before 'with'=True -> PASS
sites 548; verses skipped (parse words differ from published): 0 []
site verses where Skousen's words differ: 1
```

## Totals

| set | sites | published break before | published break between | Skousen before (of matched) | Skousen between (of matched) |
|---|---|---|---|---|---|
| **all** | 548 | 12 (2%) | 23 (4%) | 30 of 547 (5%) | 37 of 547 (7%) |
| with | 323 | 10 (3%) | 20 (6%) | 18 of 323 (6%) | 21 of 323 (7%) |
| of | 86 | 1 (1%) | 2 (2%) | 7 of 85 (8%) | 11 of 85 (13%) |
| out of | 138 | 1 (1%) | 1 (1%) | 5 of 138 (4%) | 5 of 138 (4%) |
| other (as with) | 1 | 0 (0%) | 0 (0%) | 0 of 1 (0%) | 0 of 1 (0%) |

190 (lemma, preposition) pairs; 166 verb lemmas.

## Where the two disagree (break right before the preposition; matched verses only; counts only)

Both break: 3 sites. Published breaks, Skousen does not: 9 sites. Skousen breaks, published does not: 27 sites.

- **Published breaks, Skousen does not**: pursue 2, take 2, arm 1, covenant 1, gain 1, occupy 1, see 1
- **Skousen breaks, published does not**: send 3, arm 2, convince 2, deliver 2, see 2, avenge 1, bring 1, command 1, deprive 1, establish 1, forgive 1, have 1, hit 1, love 1, make 1, nourish 1, rend 1, say 1, slay 1, take 1, withstand 1

## Every published break at a site

All sites where a v5 line starts between the verb and the preposition ("before" = at the preposition itself).

| verse | verb ... prep | object head | where | published lines |
|---|---|---|---|---|
| 1 Ne 2:23 | curse ... with | them | between | For behold, in that day that they shall rebel against me, I will curse them / even with a sore curse, |
| 1 Ne 3:28 | strike ... with | us | between | and they did smite us / even with a rod. |
| 1 Ne 6:6 | occupy ... with | plates | before | Wherefore, I shall give commandment unto my seed, that they shall not occupy these plates / with things which are not of worth unto the children of men. |
| 1 Ne 16:23 | arm ... with | myself | before | wherefore, I did arm myself / with a bow and an arrow, with a sling and with stones. |
| 1 Ne 16:23 | arm ... with | myself | between | wherefore, I did arm myself / with a bow and an arrow, with a sling and with stones. |
| 2 Ne 9:1 | covenant ... with | that | before | And now, my beloved brethren, I have read these things that ye might know concerning the covenants of the Lord that he has covenanted / with all the house of Israel-- |
| Jacob 5:18 | take ... of | hold | before | Behold, the branches of the wild tree have taken hold / of the moisture of the root thereof, that the root thereof hath brought forth much strength; |
| Mosiah 9:9 | till ... with | ground | between | And we began to till the ground, / yea, even with all manner of seeds, with seeds of corn, and of wheat, |
| Mosiah 12:4 | strike ... with | people | between | And it shall come to pass that I will smite this my people with sore afflictions, / yea, with famine and with pestilence; |
| Mosiah 12:34 | bring ... out of | thee | before | who hath brought thee out of the land of Egypt, / out of the house of bondage. |
| Mosiah 22:12 | take ... with | gold | between | And they had taken all their gold, and silver, / and their precious things, which they could carry, / and also their provisions with them, into the wilderness; |
| Alma 2:36 | pursue ... with | them | before | and the Nephites did pursue them / with their might, |
| Alma 17:38 | slew ... with | none | between | but he slew none / save it were their leader with his sword; |
| Alma 32:41 | nourish ... with | tree | between | yea, nourish the tree / as it beginneth to grow, by your faith with great diligence, |
| Alma 47:8 | gain ... with | favor | before | Now it was not Amalickiah's intention to give them battle according to the commandments of the king; but behold, it was his intention to gain favor / with the armies of the Lamanites, |
| Alma 52:26 | obtain ... with | possession | before | And thus Moroni had obtained possession of the city Mulek / with a part of his army, |
| Alma 53:4 | encircle ... with | city | before | until they had encircled the city of Bountiful round about / with a strong wall of timbers and earth, to an exceeding height. |
| Alma 56:37 | pursue ... with | them | before | insomuch that when they saw the army of Antipus pursuing them, / with their might, |
| Alma 62:14 | take ... with | march | before | took their march / with a large body of men towards the land of Nephihah, |
| 3 Ne 28:12 | touch ... with | one | between | And it came to pass that when Jesus had spoken these words, he touched / every one of them with his finger save it were the three who were to tarry, |
| Ether 3:4 | touch ... with | stones | between | therefore touch these stones, / O Lord, with thy finger, |
| Ether 12:19 | see ... with | which | before | but truly saw with their eyes the things which they had beheld / with an eye of faith, |
| Ether 14:24 | avenge ... of | himself | between | for he had sworn to avenge himself / upon Coriantumr of the blood of his brother, who had been slain, and the word of the Lord which came to Ether that Coriantumr should not fall by the sword. |

Read against the verses (the parse's attachments, not corrected here): Ether 12:19's "with an eye of faith" belongs to *beheld*, not *saw* (the parse hangs it on saw); Mosiah 12:34's break is before a second, repeated "out of" phrase, not the first; 1 Ne 16:23's "between" row is its second with-phrase ("with a sling"), counted from the same break; Mosiah 22:12's break falls inside the coordinated object, not at the with-phrase. So the clean "object / with-or-of phrase" cuts are the remaining "before" rows.

## Top 20 verb lemmas (all prepositions together)

| verb lemma | preps | sites | published before | published between | Skousen before | Skousen between |
|---|---|---|---|---|---|---|
| deliver | out of 49 | 49 | 0 (0%) | 0 (0%) | 2 of 49 (4%) | 2 of 49 (4%) |
| bring | out of 23, with 6 | 29 | 1 (3%) | 1 (3%) | 2 of 29 (7%) | 2 of 29 (7%) |
| take | with 17, of 7, out of 2 | 26 | 2 (8%) | 3 (12%) | 1 of 26 (4%) | 1 of 26 (4%) |
| make | with 18, of 3, out of 2 | 23 | 0 (0%) | 0 (0%) | 1 of 23 (4%) | 2 of 23 (9%) |
| drive | out of 20 | 20 | 0 (0%) | 0 (0%) | 0 of 20 (0%) | 0 of 20 (0%) |
| strike | with 19 | 19 | 0 (0%) | 2 (11%) | 0 of 19 (0%) | 1 of 19 (5%) |
| visit | with 11 | 11 | 0 (0%) | 0 (0%) | 0 of 11 (0%) | 0 of 11 (0%) |
| lead | out of 8, with 2 | 10 | 0 (0%) | 0 (0%) | 0 of 10 (0%) | 0 of 10 (0%) |
| cast | out of 8, with 1 | 9 | 0 (0%) | 0 (0%) | 0 of 9 (0%) | 0 of 9 (0%) |
| convince | of 9 | 9 | 0 (0%) | 0 (0%) | 2 of 9 (22%) | 3 of 9 (33%) |
| desire | of 9 | 9 | 0 (0%) | 0 (0%) | 0 of 9 (0%) | 0 of 9 (0%) |
| fill | with 9 | 9 | 0 (0%) | 0 (0%) | 0 of 9 (0%) | 0 of 9 (0%) |
| arm | with 8 | 8 | 1 (12%) | 2 (25%) | 2 of 8 (25%) | 2 of 8 (25%) |
| have | with 7, of 1 | 8 | 0 (0%) | 0 (0%) | 1 of 8 (12%) | 1 of 8 (12%) |
| kill | with 8 | 8 | 0 (0%) | 0 (0%) | 0 of 8 (0%) | 0 of 8 (0%) |
| receive | with 6, of 2 | 8 | 0 (0%) | 0 (0%) | 0 of 8 (0%) | 0 of 8 (0%) |
| send | with 6, out of 1 | 7 | 0 (0%) | 0 (0%) | 3 of 7 (43%) | 3 of 7 (43%) |
| do | with 6 | 6 | 0 (0%) | 0 (0%) | 0 of 6 (0%) | 0 of 6 (0%) |
| exhort | with 6 | 6 | 0 (0%) | 0 (0%) | 0 of 6 (0%) | 0 of 6 (0%) |
| pursue | with 6 | 6 | 2 (33%) | 2 (33%) | 0 of 6 (0%) | 0 of 6 (0%) |

## By (verb lemma, preposition)

Sorted by sites. Examples follow in the next section.

| verb lemma | prep | sites | published before | published between | Skousen before | Skousen between | verses |
|---|---|---|---|---|---|---|---|
| deliver | out of | 49 | 0 (0%) | 0 (0%) | 2 of 49 (4%) | 2 of 49 (4%) | 46 verses |
| bring | out of | 23 | 1 (4%) | 1 (4%) | 2 of 23 (9%) | 2 of 23 (9%) | 21 verses |
| drive | out of | 20 | 0 (0%) | 0 (0%) | 0 of 20 (0%) | 0 of 20 (0%) | 19 verses |
| strike | with | 19 | 0 (0%) | 2 (11%) | 0 of 19 (0%) | 1 of 19 (5%) | 17 verses |
| make | with | 18 | 0 (0%) | 0 (0%) | 0 of 18 (0%) | 0 of 18 (0%) | 18 verses |
| take | with | 17 | 1 (6%) | 2 (12%) | 1 of 17 (6%) | 1 of 17 (6%) | 16 verses |
| visit | with | 11 | 0 (0%) | 0 (0%) | 0 of 11 (0%) | 0 of 11 (0%) | 11 verses |
| convince | of | 9 | 0 (0%) | 0 (0%) | 2 of 9 (22%) | 3 of 9 (33%) | 9 verses |
| desire | of | 9 | 0 (0%) | 0 (0%) | 0 of 9 (0%) | 0 of 9 (0%) | 9 verses |
| fill | with | 9 | 0 (0%) | 0 (0%) | 0 of 9 (0%) | 0 of 9 (0%) | 9 verses |
| arm | with | 8 | 1 (12%) | 2 (25%) | 2 of 8 (25%) | 2 of 8 (25%) | 7 verses |
| cast | out of | 8 | 0 (0%) | 0 (0%) | 0 of 8 (0%) | 0 of 8 (0%) | 8 verses |
| kill | with | 8 | 0 (0%) | 0 (0%) | 0 of 8 (0%) | 0 of 8 (0%) | 8 verses |
| lead | out of | 8 | 0 (0%) | 0 (0%) | 0 of 8 (0%) | 0 of 8 (0%) | 8 verses |
| have | with | 7 | 0 (0%) | 0 (0%) | 1 of 7 (14%) | 1 of 7 (14%) | 7 verses |
| take | of | 7 | 1 (14%) | 1 (14%) | 0 of 7 (0%) | 0 of 7 (0%) | 7 verses |
| bring | with | 6 | 0 (0%) | 0 (0%) | 0 of 6 (0%) | 0 of 6 (0%) | Alma 47:12, Alma 47:33, Alma 56:17, Enos 1:10, Mosiah 21:27, Omni 1:17 |
| do | with | 6 | 0 (0%) | 0 (0%) | 0 of 6 (0%) | 0 of 6 (0%) | Alma 37:16, Hel 10:5, Moro 7:6, Mosiah 12:17, Mosiah 13:1, Mosiah 18:12 |
| exhort | with | 6 | 0 (0%) | 0 (0%) | 0 of 6 (0%) | 0 of 6 (0%) | 1 Ne 15:25, 1 Ne 16:4, 1 Ne 8:37, 2 Ne 6:3, Alma 21:23, Mosiah 27:33 |
| pursue | with | 6 | 2 (33%) | 2 (33%) | 0 of 6 (0%) | 0 of 6 (0%) | Alma 2:36, Alma 47:32, Alma 52:24, Alma 56:37, Alma 56:52, Mormon 2:26 |
| receive | with | 6 | 0 (0%) | 0 (0%) | 0 of 6 (0%) | 0 of 6 (0%) | 2 Ne 28:28, Alma 16:17, Alma 55:9, Jacob 4:3, Mosiah 22:14, Mosiah 24:25 |
| send | with | 6 | 0 (0%) | 0 (0%) | 2 of 6 (33%) | 2 of 6 (33%) | Alma 50:33, Alma 51:15, Alma 51:3, Alma 57:18, Hel 1:28, Omni 1:14 |
| slew | with | 6 | 0 (0%) | 1 (17%) | 0 of 6 (0%) | 0 of 6 (0%) | Alma 17:38, Alma 18:16, Alma 2:18, Alma 2:31, Ether 9:27, Mosiah 10:20 |
| baptize | with | 5 | 0 (0%) | 0 (0%) | 0 of 5 (0%) | 0 of 5 (0%) | 1 Ne 10:10, 1 Ne 10:9, 3 Ne 12:1, 3 Ne 9:20 |
| see | with | 5 | 1 (20%) | 1 (20%) | 2 of 5 (40%) | 2 of 5 (40%) | 1 Ne 13:29, 3 Ne 5:17, Alma 52:28, Enos 1:27, Ether 12:19 |
| serve | with | 5 | 0 (0%) | 0 (0%) | 0 of 5 (0%) | 0 of 5 (0%) | 3 Ne 5:3, Mosiah 21:35, Mosiah 2:11, Mosiah 2:21, Mosiah 7:33 |
| bind | with | 4 | 0 (0%) | 0 (0%) | 0 of 4 (0%) | 0 of 4 (0%) | 1 Ne 18:11, 1 Ne 7:16, 2 Ne 26:22, Alma 14:4 |
| covenant | with | 4 | 1 (25%) | 1 (25%) | 0 of 4 (0%) | 0 of 4 (0%) | 2 Ne 9:1, 3 Ne 20:46, 3 Ne 21:4, 3 Ne 5:25 |
| get | out of | 4 | 0 (0%) | 0 (0%) | 0 of 4 (0%) | 0 of 4 (0%) | Alma 27:12, Mosiah 24:23 |
| hit | with | 4 | 0 (0%) | 0 (0%) | 1 of 4 (25%) | 1 of 4 (25%) | Alma 17:36, Hel 16:2, Hel 16:6 |
| nourish | with | 4 | 0 (0%) | 1 (25%) | 1 of 4 (25%) | 1 of 4 (25%) | Alma 32:37, Alma 32:41, Mosiah 23:18 |
| prepare | with | 4 | 0 (0%) | 0 (0%) | 0 of 4 (0%) | 0 of 4 (0%) | Alma 43:19, Alma 49:6, Alma 55:16 |
| touch | with | 4 | 0 (0%) | 2 (50%) | 0 of 4 (0%) | 0 of 4 (0%) | 1 Ne 17:52, 3 Ne 28:12, Ether 3:4, Ether 3:6 |
| afflict | with | 3 | 0 (0%) | 0 (0%) | 0 of 3 (0%) | 0 of 3 (0%) | Alma 1:20, Ether 10:7, Mosiah 21:6 |
| avenge | of | 3 | 0 (0%) | 1 (33%) | 1 of 3 (33%) | 1 of 3 (33%) | Ether 14:24, Mormon 3:14, Mormon 3:9 |
| carry | with | 3 | 0 (0%) | 0 (0%) | 0 of 3 (0%) | 0 of 3 (0%) | 1 Ne 5:22, Alma 39:14, Ether 6:4 |
| clothe | with | 3 | 0 (0%) | 0 (0%) | 0 of 3 (0%) | 0 of 3 (0%) | 1 Ne 21:18, 2 Ne 7:3, Hel 13:28 |
| contend | with | 3 | 0 (0%) | 0 (0%) | 0 of 3 (0%) | 0 of 3 (0%) | 2 Ne 26:32, 2 Ne 28:4 |
| deny | of | 3 | 0 (0%) | 0 (0%) | 0 of 3 (0%) | 0 of 3 (0%) | 3 Ne 12:30, Moro 10:32 |
| feed | with | 3 | 0 (0%) | 0 (0%) | 0 of 3 (0%) | 0 of 3 (0%) | 1 Ne 21:26, 2 Ne 6:18, Mosiah 7:19 |
| forgive | of | 3 | 0 (0%) | 0 (0%) | 1 of 3 (33%) | 1 of 3 (33%) | 1 Ne 7:20, Alma 24:10, Ether 2:15 |
| guard | with | 3 | 0 (0%) | 0 (0%) | 0 of 3 (0%) | 0 of 3 (0%) | Alma 18:21, Alma 27:24, Alma 55:26 |
| lay | with | 3 | 0 (0%) | 0 (0%) | 0 of 3 (0%) | 0 of 3 (0%) | 2 Ne 26:15, 3 Ne 22:11 |
| love | with | 3 | 0 (0%) | 0 (0%) | 1 of 3 (33%) | 1 of 3 (33%) | Mormon 3:12, Moro 10:32, Moro 8:17 |
| make | of | 3 | 0 (0%) | 0 (0%) | 1 of 3 (33%) | 2 of 3 (67%) | 1 Ne 17:11, Alma 17:11, Alma 36:5 |
| require | of | 3 | 0 (0%) | 0 (0%) | 0 of 3 (0%) | 0 of 3 (0%) | 1 Ne 3:5, Mosiah 2:22 |
| rid | of | 3 | 0 (0%) | 0 (0%) | 0 of 3 (0%) | 0 of 3 (0%) | Jacob 2:2, Mormon 9:35, Mosiah 2:28 |
| say | of | 3 | 0 (0%) | 0 (0%) | 1 of 3 (33%) | 1 of 3 (33%) | 3 Ne 15:18, Alma 26:16, Jacob 2:20 |
| speak | with | 3 | 0 (0%) | 0 (0%) | 0 of 3 (0%) | 0 of 3 (0%) | Moro 6:5, Moro 9:4, W of M 1:17 |
| worship | with | 3 | 0 (0%) | 0 (0%) | 0 of 3 (0%) | 0 of 3 (0%) | 2 Ne 25:16, 2 Ne 25:29, Alma 45:1 |
| adorn | with | 2 | 0 (0%) | 0 (0%) | 0 of 2 (0%) | 0 of 2 (0%) | 4 Ne 1:41, Mormon 8:39 |
| anger | with | 2 | 0 (0%) | 0 (0%) | 0 of 2 (0%) | 0 of 2 (0%) | Moro 9:3, Mosiah 11:28 |
| bear | with | 2 | 0 (0%) | 0 (0%) | 0 of 2 (0%) | 0 of 2 (0%) | Alma 38:4, Mosiah 24:15 |
| beat | with | 2 | 0 (0%) | 0 (0%) | 0 of 2 (0%) | 0 of 2 (0%) | 2 Ne 28:8, Mormon 2:9 |
| bless | with | 2 | 0 (0%) | 0 (0%) | 0 of 2 (0%) | 0 of 2 (0%) | 1 Ne 16:39, Hel 6:17 |
| build | with | 2 | 0 (0%) | 0 (0%) | 0 of 2 (0%) | 0 of 2 (0%) | Alma 32:5, Alma 53:5 |
| catch | of | 2 | 0 (0%) | 0 (0%) | 0 of 2 (0%) | 0 of 2 (0%) | 1 Ne 8:24, 1 Ne 8:30 |
| command | of | 2 | 0 (0%) | 0 (0%) | 0 of 2 (0%) | 0 of 2 (0%) | 3 Ne 26:12, Mosiah 2:35 |
| cut | out of | 2 | 0 (0%) | 0 (0%) | 0 of 2 (0%) | 0 of 2 (0%) | 3 Ne 21:14, 3 Ne 21:16 |
| cut | with | 2 | 0 (0%) | 0 (0%) | 0 of 2 (0%) | 0 of 2 (0%) | 2 Ne 20:34, Hel 1:23 |
| declare | with | 2 | 0 (0%) | 0 (0%) | 0 of 2 (0%) | 0 of 2 (0%) | Alma 42:31, Alma 62:45 |
| deprive | of | 2 | 0 (0%) | 0 (0%) | 1 of 2 (50%) | 1 of 2 (50%) | Alma 2:4, Moro 9:9 |
| destroy | out of | 2 | 0 (0%) | 0 (0%) | 0 of 2 (0%) | 0 of 2 (0%) | Alma 24:20, Alma 26:25 |
| destroy | with | 2 | 0 (0%) | 0 (0%) | 0 of 2 (0%) | 0 of 2 (0%) | Alma 55:30, Alma 58:15 |
| divide | with | 2 | 0 (0%) | 0 (0%) | 0 of 2 (0%) | 0 of 2 (0%) | Mosiah 14:12 |
| draw | with | 2 | 0 (0%) | 0 (0%) | 0 of 2 (0%) | 0 of 2 (0%) | 2 Ne 15:18, Ether 7:9 |
| encircle | with | 2 | 1 (50%) | 1 (50%) | 1 of 2 (50%) | 1 of 2 (50%) | Alma 12:6, Alma 53:4 |
| exact | of | 2 | 0 (0%) | 0 (0%) | 0 of 2 (0%) | 0 of 2 (0%) | Mosiah 29:40, Mosiah 7:22 |
| glut | with | 2 | 0 (0%) | 0 (0%) | 0 of 2 (0%) | 0 of 2 (0%) | Alma 30:27, Mosiah 9:12 |
| grasp | with | 2 | 0 (0%) | 0 (0%) | 0 of 2 (0%) | 0 of 2 (0%) | 2 Ne 28:19, 2 Ne 28:22 |
| hold | with | 2 | 0 (0%) | 0 (0%) | 0 of 2 (0%) | 0 of 2 (0%) | Alma 24:5, Mosiah 12:17 |
| inquire | of | 2 | 0 (0%) | 0 (0%) | 0 of 2 (0%) | 0 of 2 (0%) | Alma 40:3, Alma 40:9 |
| judge | of | 2 | 0 (0%) | 0 (0%) | 0 of 2 (0%) | 0 of 2 (0%) | Moro 7:39, Moro 7:4 |
| know | of | 2 | 0 (0%) | 0 (0%) | 0 of 2 (0%) | 0 of 2 (0%) | Alma 38:6, Alma 5:46 |
| lead | with | 2 | 0 (0%) | 0 (0%) | 0 of 2 (0%) | 0 of 2 (0%) | 2 Ne 26:22, Alma 52:33 |
| make | out of | 2 | 0 (0%) | 0 (0%) | 0 of 2 (0%) | 0 of 2 (0%) | Ether 7:9, Mormon 6:6 |
| mingle | with | 2 | 0 (0%) | 0 (0%) | 0 of 2 (0%) | 0 of 2 (0%) | Alma 3:15, Alma 3:9 |
| molt | out of | 2 | 0 (0%) | 0 (0%) | 0 of 2 (0%) | 0 of 2 (0%) | 1 Ne 17:16, Ether 3:3 |
| ornament | with | 2 | 0 (0%) | 0 (0%) | 0 of 2 (0%) | 0 of 2 (0%) | Mosiah 11:11, Mosiah 11:8 |
| put | with | 2 | 0 (0%) | 0 (0%) | 0 of 2 (0%) | 0 of 2 (0%) | W of M 1:10, W of M 1:6 |
| raise | of | 2 | 0 (0%) | 0 (0%) | 0 of 1 (0%) | 1 of 1 (100%) | 3 Ne 20:23, Ether 1:43 |
| raise | out of | 2 | 0 (0%) | 0 (0%) | 0 of 2 (0%) | 0 of 2 (0%) | 2 Ne 3:11, 2 Ne 3:7 |
| receive | of | 2 | 0 (0%) | 0 (0%) | 0 of 2 (0%) | 0 of 2 (0%) | Alma 3:27, Alma 5:42 |
| rob | of | 2 | 0 (0%) | 0 (0%) | 0 of 2 (0%) | 0 of 2 (0%) | Alma 20:13, Alma 54:17 |
| seal | with | 2 | 0 (0%) | 0 (0%) | 0 of 2 (0%) | 0 of 2 (0%) | 3 Ne 3:5, Ether 3:23 |
| slay | with | 2 | 0 (0%) | 0 (0%) | 1 of 2 (50%) | 1 of 2 (50%) | 1 Ne 16:15, Hel 1:27 |
| spend | with | 2 | 0 (0%) | 0 (0%) | 0 of 2 (0%) | 0 of 2 (0%) | Mosiah 11:14, Mosiah 12:29 |
| take | out of | 2 | 0 (0%) | 0 (0%) | 0 of 2 (0%) | 0 of 2 (0%) | Hel 2:11, Mosiah 10:15 |
| tell | of | 2 | 0 (0%) | 0 (0%) | 0 of 2 (0%) | 0 of 2 (0%) | Mosiah 20:19, Mosiah 7:26 |
| withstood | with | 2 | 0 (0%) | 0 (0%) | 0 of 2 (0%) | 0 of 2 (0%) | Alma 1:9, Mormon 2:9 |
| work | with | 2 | 0 (0%) | 0 (0%) | 0 of 2 (0%) | 0 of 2 (0%) | Alma 34:37, Mormon 9:27 |
| yoke | with | 2 | 0 (0%) | 0 (0%) | 0 of 2 (0%) | 0 of 2 (0%) | 1 Ne 13:5, Alma 30:13 |
| admonish | with | 1 | 0 (0%) | 0 (0%) | 0 of 1 (0%) | 0 of 1 (0%) | Alma 1:7 |
| ask | of | 1 | 0 (0%) | 0 (0%) | 0 of 1 (0%) | 0 of 1 (0%) | 2 Ne 17:11 |
| assist | with | 1 | 0 (0%) | 0 (0%) | 0 of 1 (0%) | 0 of 1 (0%) | Alma 52:15 |
| awaken | out of | 1 | 0 (0%) | 0 (0%) | 0 of 1 (0%) | 0 of 1 (0%) | Alma 5:7 |
| bathe | with | 1 | 0 (0%) | 0 (0%) | 0 of 1 (0%) | 0 of 1 (0%) | 3 Ne 17:10 |
| burn | with | 1 | 0 (0%) | 0 (0%) | 0 of 1 (0%) | 0 of 1 (0%) | 3 Ne 9:3 |
| call | of | 1 | 0 (0%) | 0 (0%) | 0 of 1 (0%) | 0 of 1 (0%) | 1 Ne 20:2 |
| carry | out of | 1 | 0 (0%) | 0 (0%) | 0 of 1 (0%) | 0 of 1 (0%) | Alma 58:30 |
| cast | with | 1 | 0 (0%) | 0 (0%) | 0 of 1 (0%) | 0 of 1 (0%) | Alma 17:36 |
| chast | with | 1 | 0 (0%) | 0 (0%) | 0 of 1 (0%) | 0 of 1 (0%) | Hel 12:3 |
| choose | out of | 1 | 0 (0%) | 0 (0%) | 0 of 1 (0%) | 0 of 1 (0%) | 3 Ne 19:20 |
| clothe | as with | 1 | 0 (0%) | 0 (0%) | 0 of 1 (0%) | 0 of 1 (0%) | 1 Ne 21:18 |
| command | with | 1 | 0 (0%) | 0 (0%) | 1 of 1 (100%) | 1 of 1 (100%) | 3 Ne 25:4 |
| compass | with | 1 | 0 (0%) | 0 (0%) | 0 of 1 (0%) | 0 of 1 (0%) | 2 Ne 7:11 |
| consult | with | 1 | 0 (0%) | 0 (0%) | 0 of 1 (0%) | 0 of 1 (0%) | 1 Ne 3:10 |
| cover | with | 1 | 0 (0%) | 0 (0%) | 0 of 1 (0%) | 0 of 1 (0%) | 3 Ne 9:5 |
| cure | of | 1 | 0 (0%) | 0 (0%) | 0 of 1 (0%) | 0 of 1 (0%) | Mosiah 28:2 |
| curse | with | 1 | 0 (0%) | 1 (100%) | 0 of 1 (0%) | 0 of 1 (0%) | 1 Ne 2:23 |
| deal | with | 1 | 0 (0%) | 0 (0%) | 0 of 1 (0%) | 0 of 1 (0%) | 4 Ne 1:2 |
| deceive | with | 1 | 0 (0%) | 0 (0%) | 0 of 1 (0%) | 0 of 1 (0%) | Mosiah 26:6 |
| declare | of | 1 | 0 (0%) | 0 (0%) | 0 of 1 (0%) | 0 of 1 (0%) | 3 Ne 21:2 |
| decoy | out of | 1 | 0 (0%) | 0 (0%) | 0 of 1 (0%) | 0 of 1 (0%) | Alma 52:21 |
| devour | with | 1 | 0 (0%) | 0 (0%) | 0 of 1 (0%) | 0 of 1 (0%) | 2 Ne 19:12 |
| dig | out of | 1 | 0 (0%) | 0 (0%) | 0 of 1 (0%) | 0 of 1 (0%) | Ether 10:23 |
| dispute | with | 1 | 0 (0%) | 0 (0%) | 0 of 1 (0%) | 0 of 1 (0%) | 1 Ne 15:2 |
| draw | out of | 1 | 0 (0%) | 0 (0%) | 0 of 1 (0%) | 0 of 1 (0%) | 2 Ne 22:3 |
| enter | with | 1 | 0 (0%) | 0 (0%) | 0 of 1 (0%) | 0 of 1 (0%) | Alma 47:31 |
| entrust | with | 1 | 0 (0%) | 0 (0%) | 0 of 1 (0%) | 0 of 1 (0%) | Alma 37:14 |
| establish | with | 1 | 0 (0%) | 0 (0%) | 1 of 1 (100%) | 1 of 1 (100%) | 2 Ne 19:7 |
| exchange | with | 1 | 0 (0%) | 0 (0%) | 0 of 1 (0%) | 0 of 1 (0%) | Alma 55:2 |
| find | with | 1 | 0 (0%) | 0 (0%) | 0 of 1 (0%) | 0 of 1 (0%) | Hel 13:28 |
| fit | with | 1 | 0 (0%) | 0 (0%) | 0 of 1 (0%) | 0 of 1 (0%) | Alma 47:21 |
| flatter | out of | 1 | 0 (0%) | 0 (0%) | 0 of 1 (0%) | 0 of 1 (0%) | Alma 52:19 |
| follow | with | 1 | 0 (0%) | 0 (0%) | 0 of 1 (0%) | 0 of 1 (0%) | 2 Ne 31:13 |
| fortify | with | 1 | 0 (0%) | 0 (0%) | 0 of 1 (0%) | 0 of 1 (0%) | Mormon 2:4 |
| gain | with | 1 | 1 (100%) | 1 (100%) | 0 of 1 (0%) | 0 of 1 (0%) | Alma 47:8 |
| give | of | 1 | 0 (0%) | 0 (0%) | 0 of 1 (0%) | 0 of 1 (0%) | 3 Ne 11:25 |
| give | out of | 1 | 0 (0%) | 0 (0%) | 0 of 1 (0%) | 0 of 1 (0%) | 3 Ne 19:29 |
| have | of | 1 | 0 (0%) | 0 (0%) | 0 of 1 (0%) | 0 of 1 (0%) | 2 Ne 7:11 |
| hear | with | 1 | 0 (0%) | 0 (0%) | 0 of 1 (0%) | 0 of 1 (0%) | Alma 16:20 |
| inspire | with | 1 | 0 (0%) | 0 (0%) | 0 of 1 (0%) | 0 of 1 (0%) | Alma 43:48 |
| keep | with | 1 | 0 (0%) | 0 (0%) | 0 of 1 (0%) | 0 of 1 (0%) | Alma 45:7 |
| lay | of | 1 | 0 (0%) | 0 (0%) | 0 of 1 (0%) | 0 of 1 (0%) | 2 Ne 15:29 |
| learn | of | 1 | 0 (0%) | 0 (0%) | 0 of 1 (0%) | 0 of 1 (0%) | Moro 8:7 |
| leave | with | 1 | 0 (0%) | 0 (0%) | 0 of 1 (0%) | 0 of 1 (0%) | 2 Ne 1:21 |
| level | with | 1 | 0 (0%) | 0 (0%) | 0 of 1 (0%) | 0 of 1 (0%) | Alma 51:17 |
| lift | with | 1 | 0 (0%) | 0 (0%) | 0 of 1 (0%) | 0 of 1 (0%) | Alma 4:12 |
| lop | with | 1 | 0 (0%) | 0 (0%) | 0 of 1 (0%) | 0 of 1 (0%) | 2 Ne 20:33 |
| magnify | with | 1 | 0 (0%) | 0 (0%) | 0 of 1 (0%) | 0 of 1 (0%) | Jacob 2:2 |
| mark | with | 1 | 0 (0%) | 0 (0%) | 0 of 1 (0%) | 0 of 1 (0%) | Alma 3:4 |
| merit | of | 1 | 0 (0%) | 0 (0%) | 0 of 1 (0%) | 0 of 1 (0%) | Alma 22:14 |
| murdering | with | 1 | 0 (0%) | 0 (0%) | 0 of 1 (0%) | 0 of 1 (0%) | Alma 60:17 |
| obtain | of | 1 | 0 (0%) | 0 (0%) | 0 of 1 (0%) | 0 of 1 (0%) | 2 Ne 3:14 |
| obtain | with | 1 | 1 (100%) | 1 (100%) | 1 of 1 (100%) | 1 of 1 (100%) | Alma 52:26 |
| occupy | with | 1 | 1 (100%) | 1 (100%) | 0 of 1 (0%) | 0 of 1 (0%) | 1 Ne 6:6 |
| perform | with | 1 | 0 (0%) | 0 (0%) | 0 of 1 (0%) | 1 of 1 (100%) | Alma 57:21 |
| plant | with | 1 | 0 (0%) | 0 (0%) | 0 of 1 (0%) | 0 of 1 (0%) | 2 Ne 15:2 |
| pluck | out of | 1 | 0 (0%) | 0 (0%) | 0 of 1 (0%) | 0 of 1 (0%) | 3 Ne 21:18 |
| prick | with | 1 | 0 (0%) | 0 (0%) | 0 of 1 (0%) | 0 of 1 (0%) | Jarom 1:12 |
| puffing | with | 1 | 0 (0%) | 0 (0%) | 0 of 1 (0%) | 0 of 1 (0%) | 3 Ne 6:15 |
| pull | out of | 1 | 0 (0%) | 0 (0%) | 0 of 1 (0%) | 0 of 1 (0%) | 3 Ne 14:4 |
| quarrel | with | 1 | 0 (0%) | 0 (0%) | 0 of 1 (0%) | 0 of 1 (0%) | Mosiah 4:14 |
| rack | with | 1 | 0 (0%) | 0 (0%) | 0 of 1 (0%) | 0 of 1 (0%) | Alma 36:14 |
| regain | of | 1 | 0 (0%) | 0 (0%) | 0 of 1 (0%) | 0 of 1 (0%) | Alma 58:3 |
| remind | of | 1 | 0 (0%) | 0 (0%) | 0 of 1 (0%) | 0 of 1 (0%) | Enos 1:23 |
| rend | with | 1 | 0 (0%) | 0 (0%) | 1 of 1 (100%) | 1 of 1 (100%) | Ether 15:17 |
| request | of | 1 | 0 (0%) | 0 (0%) | 0 of 1 (0%) | 0 of 1 (0%) | Jacob 7:22 |
| resist | with | 1 | 0 (0%) | 0 (0%) | 0 of 1 (0%) | 0 of 1 (0%) | Alma 61:14 |
| scourge | with | 1 | 0 (0%) | 0 (0%) | 0 of 1 (0%) | 0 of 1 (0%) | Mosiah 17:13 |
| seek | of | 1 | 0 (0%) | 0 (0%) | 0 of 1 (0%) | 1 of 1 (100%) | Mosiah 2:12 |
| seek | with | 1 | 0 (0%) | 0 (0%) | 0 of 1 (0%) | 0 of 1 (0%) | 1 Ne 2:19 |
| sell | with | 1 | 0 (0%) | 0 (0%) | 0 of 1 (0%) | 0 of 1 (0%) | Ether 10:22 |
| send | out of | 1 | 0 (0%) | 0 (0%) | 1 of 1 (100%) | 1 of 1 (100%) | Alma 48:23 |
| sing | with | 1 | 0 (0%) | 0 (0%) | 0 of 1 (0%) | 0 of 1 (0%) | Mormon 7:7 |
| slain | of | 1 | 0 (0%) | 0 (0%) | 0 of 1 (0%) | 0 of 1 (0%) | Alma 19:21 |
| smite | with | 1 | 0 (0%) | 0 (0%) | 0 of 1 (0%) | 0 of 1 (0%) | Alma 17:37 |
| snatch | out of | 1 | 0 (0%) | 0 (0%) | 0 of 1 (0%) | 0 of 1 (0%) | Mosiah 27:28 |
| stain | with | 1 | 0 (0%) | 0 (0%) | 0 of 1 (0%) | 0 of 1 (0%) | Alma 24:12 |
| stir | with | 1 | 0 (0%) | 0 (0%) | 0 of 1 (0%) | 0 of 1 (0%) | 3 Ne 11:30 |
| strait | with | 1 | 0 (0%) | 0 (0%) | 0 of 1 (0%) | 0 of 1 (0%) | 1 Ne 17:41 |
| strip | of | 1 | 0 (0%) | 0 (0%) | 0 of 1 (0%) | 0 of 1 (0%) | Mormon 9:28 |
| support | out of | 1 | 0 (0%) | 0 (0%) | 0 of 1 (0%) | 0 of 1 (0%) | Mosiah 19:28 |
| sweep | out of | 1 | 0 (0%) | 0 (0%) | 0 of 1 (0%) | 0 of 1 (0%) | Jarom 1:7 |
| sweep | with | 1 | 0 (0%) | 0 (0%) | 0 of 1 (0%) | 0 of 1 (0%) | 2 Ne 24:23 |
| tax | with | 1 | 0 (0%) | 0 (0%) | 0 of 1 (0%) | 0 of 1 (0%) | Ether 10:5 |
| teach | of | 1 | 0 (0%) | 0 (0%) | 0 of 1 (0%) | 0 of 1 (0%) | 2 Ne 12:3 |
| teach | with | 1 | 0 (0%) | 0 (0%) | 0 of 1 (0%) | 0 of 1 (0%) | Jacob 1:19 |
| testify | of | 1 | 0 (0%) | 0 (0%) | 0 of 1 (0%) | 0 of 1 (0%) | 1 Ne 1:19 |
| threaten | with | 1 | 0 (0%) | 0 (0%) | 0 of 1 (0%) | 0 of 1 (0%) | 1 Ne 18:20 |
| till | with | 1 | 0 (0%) | 1 (100%) | 0 of 1 (0%) | 1 of 1 (100%) | Mosiah 9:9 |
| treat | with | 1 | 0 (0%) | 0 (0%) | 0 of 1 (0%) | 0 of 1 (0%) | 1 Ne 18:11 |
| trouble | with | 1 | 0 (0%) | 0 (0%) | 0 of 1 (0%) | 0 of 1 (0%) | Alma 42:29 |
| unite | with | 1 | 0 (0%) | 0 (0%) | 0 of 1 (0%) | 0 of 1 (0%) | Alma 62:6 |
| urge | with | 1 | 0 (0%) | 0 (0%) | 0 of 1 (0%) | 0 of 1 (0%) | Mormon 2:23 |
| view | with | 1 | 0 (0%) | 0 (0%) | 0 of 1 (0%) | 0 of 1 (0%) | 2 Ne 9:44 |
| weary | with | 1 | 0 (0%) | 0 (0%) | 0 of 1 (0%) | 0 of 1 (0%) | Mosiah 7:1 |
| withstand | with | 1 | 0 (0%) | 0 (0%) | 1 of 1 (100%) | 1 of 1 (100%) | Alma 37:33 |
| write | with | 1 | 0 (0%) | 0 (0%) | 0 of 1 (0%) | 0 of 1 (0%) | Omni 1:9 |

## Examples (published lines around the site)

Up to three per pair: published-break sites first, then the rest in corpus order. The lines quoted are the v5 lines from the verb to the preposition, joined with " / " where the edition breaks.

**deliver ... out of** (49)

- 1 Ne 5:5 (obj *sons*): yea, and I know that the Lord will deliver my sons out of the hands of Laban,
- 1 Ne 5:8 (obj *them*): and delivered them out of the hands of Laban,
- 1 Ne 7:11 (obj *us*): in delivering us out of the hands of Laban,

**bring ... out of** (23)

- Mosiah 12:34 (obj *thee*): who hath brought thee out of the land of Egypt, / out of the house of bondage.
- 1 Ne 16:35 (obj *them*): and they did murmur against my father, because he had brought them out of the land of Jerusalem, saying:
- 1 Ne 17:14 (obj *you*): yea, that I did bring you out of the land of Jerusalem.

**drive ... out of** (20)

- 1 Ne 7:14 (obj *him*): insomuch that they have driven him out of the land.
- Omni 1:24 (obj *them*): yea, insomuch that king Benjamin did drive them out of the land of Zarahemla.
- W of M 1:14 (obj *them*): until they had driven them out of all the lands of their inheritance.

**strike ... with** (19)

- 1 Ne 3:28 (obj *us*): and they did smite us / even with a rod.
- Mosiah 12:4 (obj *people*): And it shall come to pass that I will smite this my people with sore afflictions, / yea, with famine and with pestilence;
- 1 Ne 3:29 (obj *us*): And it came to pass as they smote us with a rod,

**make ... with** (18)

- 1 Ne 1:3 (obj *it*): and I make it with mine own hand;
- 1 Ne 1:17 (obj *which*): Behold, I make an abridgment of the record of my father, upon plates which I have made with mine own hands;
- 2 Ne 3:7 (obj *which*): even to the bringing of them to the knowledge of the covenants which I have made with thy fathers.

**take ... with** (17)

- Mosiah 22:12 (obj *gold*): And they had taken all their gold, and silver, / and their precious things, which they could carry, / and also their provisions with them, into the wilderness;
- Alma 62:14 (obj *march*): took their march / with a large body of men towards the land of Nephihah,
- 1 Ne 2:4 (obj *nothing*): and took nothing with him,

**visit ... with** (11)

- Jacob 2:33 (obj *them*): save I shall visit them with a sore curse,
- Mosiah 29:27 (obj *you*): yea, then is the time he will visit you with great destruction
- Alma 17:10 (obj *them*): And it came to pass that the Lord did visit them with his Spirit,

**convince ... of** (9)

- 2 Ne 3:11 (obj *them*): but to the convincing them of my word, which shall have already gone forth among them.
- 2 Ne 25:18 (obj *them*): for they shall be given them for the purpose of convincing them of the true Messiah, who was rejected by them;
- Mosiah 27:14 (obj *thee*): therefore, for this purpose have I come to convince thee of the power and authority of God, that the prayers of his servants might be answered according to their faith.

**desire ... of** (9)

- Enos 1:13 (obj *which*): And now behold, this was the desire which I desired of him--
- Mosiah 5:6 (obj *which*): And now, these are the words which king Benjamin desired of them;
- Alma 18:15 (obj *What*): What desirest thou of me?

**fill ... with** (9)

- 1 Ne 8:12 (obj *soul*): it filled my soul with exceedingly great joy;
- 2 Ne 4:21 (obj *me*): He hath filled me with his love,
- 2 Ne 24:21 (obj *face*): that they do not rise, nor possess the land, nor fill the face of the world with cities.

**arm ... with** (8)

- 1 Ne 16:23 (obj *myself*): wherefore, I did arm myself / with a bow and an arrow, with a sling and with stones.
- 1 Ne 16:23 (obj *myself*): wherefore, I did arm myself / with a bow and an arrow, with a sling and with stones.
- Mosiah 9:16 (obj *them*): And it came to pass that I did arm them with bows,

**cast ... out of** (8)

- Alma 17:20 (obj *them*): or to cast them out of his land, according to his will and pleasure.
- Alma 20:4 (obj *brethren*): and he will cast thy brethren out of prison.
- Alma 20:7 (obj *brethren*): and there I will plead with the king that he will cast thy brethren out of prison.

**kill ... with** (8)

- 2 Ne 24:30 (obj *root*): and I will kill thy root with famine,
- Alma 2:19 (obj *them*): and did slay them with much slaughter,
- Alma 20:14 (obj *Ammon*): Now the father of Lamoni commanded him that he should slay Ammon with the sword.

**lead ... out of** (8)

- 1 Ne 2:11 (obj *them*): and had led them out of the land of Jerusalem,
- 1 Ne 17:20 (obj *us*): yea, he hath led us out of the land of Jerusalem,
- 1 Ne 17:24 (obj *them*): if the Lord had not commanded Moses that he should lead them out of bondage?

**have ... with** (7)

- 1 Ne 4:34 (obj *place*): thou shalt have place with us.
- 2 Ne 5:34 (obj *wars*): and we had already had wars and contentions with our brethren.
- 2 Ne 26:9 (obj *peace*): and they shall have peace with him,

**take ... of** (7)

- Jacob 5:18 (obj *hold*): Behold, the branches of the wild tree have taken hold / of the moisture of the root thereof, that the root thereof hath brought forth much strength;
- 2 Ne 8:18 (obj *her*): neither that taketh her by the hand, of all the sons she hath brought up.
- 2 Ne 14:1 (obj *hold*): And in that day, seven women shall take hold of one man, saying:

**bring ... with** (6)

- Enos 1:10 (obj *transgressions*): and their transgressions will I bring down with sorrow upon their own heads.
- Omni 1:17 (obj *records*): and they had brought no records with them;
- Mosiah 21:27 (obj *record*): And they brought a record with them,

**do ... with** (6)

- Mosiah 12:17 (obj *what*): that he might hold a council with them what he should do with him.
- Mosiah 13:1 (obj *what*): for what have we to do with him,
- Mosiah 18:12 (obj *work*): that he may do this work with holiness of heart.

**exhort ... with** (6)

- 1 Ne 8:37 (obj *them*): And he did exhort them then with all the feeling of a tender parent, that they would hearken to his words,
- 1 Ne 15:25 (obj *them*): yea, I did exhort them with all the energies of my soul,
- 1 Ne 16:4 (obj *brethren*): And it came to pass that I, Nephi, did exhort my brethren, with all diligence, to keep the commandments of the Lord.

**pursue ... with** (6)

- Alma 2:36 (obj *them*): and the Nephites did pursue them / with their might,
- Alma 56:37 (obj *them*): insomuch that when they saw the army of Antipus pursuing them, / with their might,
- Alma 47:32 (obj *them*): that he had pursued them with his army,

**receive ... with** (6)

- 2 Ne 28:28 (obj *it*): For behold, he that is built upon the rock receiveth it with gladness;
- Jacob 4:3 (obj *them*): hoping that our beloved brethren and our children will receive them with thankful hearts,
- Mosiah 22:14 (obj *them*): And it came to pass that Mosiah received them with joy;

**send ... with** (6)

- Omni 1:14 (obj *people*): because the Lord had sent the people of Mosiah with the plates of brass which contained the record of the Jews.
- Alma 50:33 (obj *army*): Therefore Moroni sent an army, with their camp, to head the people of Morianton,
- Alma 51:3 (obj *voices*): therefore, he did not hearken to those who had sent in their voices with their petitions concerning the altering of the law.

**slew ... with** (6)

- Alma 17:38 (obj *none*): but he slew none / save it were their leader with his sword;
- Mosiah 10:20 (obj *them*): and we slew them with a great slaughter,
- Alma 2:18 (obj *Amlicites*): that they slew the Amlicites with great slaughter,

**baptize ... with** (5)

- 1 Ne 10:9 (obj *Messiah*): and he also said he should baptize with water; even that he should baptize the Messiah with water.
- 1 Ne 10:10 (obj *Messiah*): And after he had baptized the Messiah with water,
- 3 Ne 9:20 (obj *him*): him will I baptize with fire and with the Holy Ghost,

**see ... with** (5)

- Ether 12:19 (obj *which*): but truly saw with their eyes the things which they had beheld / with an eye of faith,
- 1 Ne 13:29 (obj *which*): yea, even across the many waters which thou hast seen with the Gentiles which have gone forth out of captivity,
- Enos 1:27 (obj *face*): then shall I see his face with pleasure,

**serve ... with** (5)

- Mosiah 2:11 (obj *you*): to serve you with all the might, mind and strength
- Mosiah 2:21 (obj *him*): I say, if ye should serve him with all your whole souls yet ye would be unprofitable servants.
- Mosiah 7:33 (obj *him*): and serve him with all diligence of mind,

**bind ... with** (4)

- 1 Ne 7:16 (obj *me*): and they did bind me with cords,
- 1 Ne 18:11 (obj *me*): And it came to pass that Laman and Lemuel did take me and bind me with cords,
- 2 Ne 26:22 (obj *them*): until he bindeth them with his strong cords forever.

**covenant ... with** (4)

- 2 Ne 9:1 (obj *that*): And now, my beloved brethren, I have read these things that ye might know concerning the covenants of the Lord that he has covenanted / with all the house of Israel--
- 3 Ne 5:25 (obj *that*): in his own due time, unto the restoring all the house of Jacob unto the knowledge of the covenant that he hath covenanted with them.
- 3 Ne 20:46 (obj *which*): Then shall this covenant which the Father hath covenanted with his people be fulfilled;

**get ... out of** (4)

- Mosiah 24:23 (obj *thou*): Haste thee and get thou and this people out of this land,
- Mosiah 24:23 (obj *thee*): therefore get thee out of this land,
- Alma 27:12 (obj *people*): Get this people out of this land,

**hit ... with** (4)

- Alma 17:36 (obj *him*): therefore, seeing that they could not hit him with their stones,
- Hel 16:2 (obj *him*): insomuch that they could not hit him with their stones neither with their arrows.
- Hel 16:6 (obj *him*): therefore when they saw that they could not hit him with their stones and their arrows,

**nourish ... with** (4)

- Alma 32:41 (obj *tree*): yea, nourish the tree / as it beginneth to grow, by your faith with great diligence,
- Mosiah 23:18 (obj *them*): and did nourish them with things pertaining to righteousness.
- Alma 32:37 (obj *it*): Let us nourish it with great care, that it may get root,

**prepare ... with** (4)

- Alma 43:19 (obj *people*): that the people of Nephi, or that Moroni, had prepared his people with breastplates
- Alma 49:6 (obj *themselves*): yea, and they had also prepared themselves with shields, and with breastplates;
- Alma 49:6 (obj *themselves*): and they had also prepared themselves with garments of skins,

**touch ... with** (4)

- 3 Ne 28:12 (obj *one*): And it came to pass that when Jesus had spoken these words, he touched / every one of them with his finger save it were the three who were to tarry,
- Ether 3:4 (obj *stones*): therefore touch these stones, / O Lord, with thy finger,
- 1 Ne 17:52 (obj *me*): nor touch me with their fingers,

**afflict ... with** (3)

- Mosiah 21:6 (obj *king*): And they did afflict the king sorely with their complaints;
- Alma 1:20 (obj *them*): and afflict them with all manner of words, and this because of their humility;
- Ether 10:7 (obj *people*): And it came to pass that he did afflict the people with his whoredoms and abominations.

**avenge ... of** (3)

- Ether 14:24 (obj *himself*): for he had sworn to avenge himself / upon Coriantumr of the blood of his brother, who had been slain, and the word of the Lord which came to Ether that Coriantumr should not fall by the sword.
- Mormon 3:9 (obj *themselves*): and began to swear before the heavens that they would avenge themselves of the blood of their brethren who had been slain by their enemies.
- Mormon 3:14 (obj *themselves*): and avenge themselves of the blood of their brethren,

**carry ... with** (3)

- 1 Ne 5:22 (obj *them*): Wherefore, it was wisdom in the Lord that we should carry them with us,
- Alma 39:14 (obj *them*): for behold, you cannot carry them with you.
- Ether 6:4 (obj *that*): or animal or fowl that they should carry with them

**clothe ... with** (3)

- 1 Ne 21:18 (obj *thee*): thou shalt surely clothe thee with them all, as with an ornament,
- 2 Ne 7:3 (obj *heavens*): I clothe the heavens with blackness,
- Hel 13:28 (obj *him*): and ye will clothe him with costly apparel;

**contend ... with** (3)

- 2 Ne 26:32 (obj *one*): that they should not contend one with another;
- 2 Ne 28:4 (obj *one*): And they shall contend one with another;
- 2 Ne 28:4 (obj *one*): and their priests shall contend one with another,

**deny ... of** (3)

- 3 Ne 12:30 (obj *yourselves*): For it is better that ye should deny yourselves of these things,
- Moro 10:32 (obj *yourselves*): and deny yourselves of all ungodliness;
- Moro 10:32 (obj *yourselves*): and if ye shall deny yourselves of all ungodliness,

**feed ... with** (3)

- 1 Ne 21:26 (obj *them*): And I will feed them that oppress thee with their own flesh;
- 2 Ne 6:18 (obj *them*): And I will feed them that oppress thee, with their own flesh;
- Mosiah 7:19 (obj *them*): and fed them with manna that they might not perish in the wilderness;

**forgive ... of** (3)

- 1 Ne 7:20 (obj *them*): and did plead with me that I would forgive them of the thing that they had done against me.
- Alma 24:10 (obj *us*): and also that he hath forgiven us of those our many sins and murders which we have committed,
- Ether 2:15 (obj *thee*): I will forgive thee and thy brethren of their sins;

**guard ... with** (3)

- Alma 18:21 (obj *thee*): I would guard thee with my armies;
- Alma 27:24 (obj *them*): and we will guard them from their enemies with our armies, on condition that they will give us a portion of their substance
- Alma 55:26 (obj *city*): and he also guarded that city with an exceedingly strong force.

**lay ... with** (3)

- 2 Ne 26:15 (obj *siege*): and shall have laid siege against them with a mount,
- 3 Ne 22:11 (obj *stones*): Behold, I will lay thy stones with fair colors,
- 3 Ne 22:11 (obj *foundations*): and lay thy foundations with sapphires.

**love ... with** (3)

- Mormon 3:12 (obj *them*): and had loved them, according to the love of God which was in me, with all my heart;
- Moro 8:17 (obj *children*): wherefore, I love little children with a perfect love;
- Moro 10:32 (obj *God*): and love God with all your might,

**make ... of** (3)

- 1 Ne 17:11 (obj *bellows*): And it came to pass that I, Nephi, did make a bellows wherewith to blow the fire, of the skins of beasts;
- Alma 17:11 (obj *instrument*): and I will make an instrument of thee in my hands unto the salvation of many souls.
- Alma 36:5 (obj *things*): but God has, by the mouth of his holy angel, made these things known unto me, not of any worthiness of myself;

**require ... of** (3)

- 1 Ne 3:5 (obj *which*): it is a hard thing which I have required of them;
- 1 Ne 3:5 (obj *it*): but behold I have not required it of them,
- Mosiah 2:22 (obj *that*): And behold, all that he requires of you is to keep his commandments;

**rid ... of** (3)

- Jacob 2:2 (obj *garments*): Now, my beloved brethren, I, Jacob, according to the responsibility which I am under to God, to magnify mine office with soberness, and that I might rid my garments of your sins,
- Mosiah 2:28 (obj *garments*): that I might rid my garments of your blood, at this period of time when I am about to go down to my grave,
- Mormon 9:35 (obj *garments*): And these things are written that we may rid our garments of the blood of our brethren, who have dwindled in unbelief.

**say ... of** (3)

- Jacob 2:20 (obj *what*): of the things which God hath given you, what say ye of it?
- Alma 26:16 (obj *much*): Yea, who can say too much of his great power, and of his mercy, and of his long-suffering towards the children of men?
- 3 Ne 15:18 (obj *more*): therefore I was commanded to say no more of the Father concerning this thing unto them.

**speak ... with** (3)

- W of M 1:17 (obj *word*): and they did speak the word of God with power and with authority;
- Moro 6:5 (obj *one*): and to speak one with another concerning the welfare of their souls.
- Moro 9:4 (obj *word*): and when I speak the word of God with sharpness

**worship ... with** (3)

- 2 Ne 25:16 (obj *Father*): and worship the Father in his name, with pure hearts and clean hands,
- 2 Ne 25:29 (obj *him*): and worship him with all your might, mind, and strength,
- Alma 45:1 (obj *God*): and they did worship God with exceedingly great joy.

**adorn ... with** (2)

- 4 Ne 1:41 (obj *them*): and adorn them with all manner of precious things.
- Mormon 8:39 (obj *yourselves*): Why do ye adorn yourselves with that which hath no life,

**anger ... with** (2)

- Mosiah 11:28 (obj *one*): for he has said these things that he might stir up my people to anger one with another,
- Moro 9:3 (obj *one*): and Satan stirreth them up continually to anger one with another.

**bear ... with** (2)

- Mosiah 24:15 (obj *burdens*): yea, the Lord did strengthen them that they could bear up their burdens with ease,
- Alma 38:4 (obj *things*): and thou didst bear all these things with patience

**beat ... with** (2)

- 2 Ne 28:8 (obj *us*): God will beat us with a few stripes,
- Mormon 2:9 (obj *him*): And it came to pass that I beat him with my army that he fled before me.

**bless ... with** (2)

- 1 Ne 16:39 (obj *us*): insomuch that the Lord did bless us again with food,
- Hel 6:17 (obj *them*): For behold, the Lord had blessed them so long with the riches of the world

**build ... with** (2)

- Alma 32:5 (obj *which*): to build with our own hands;
- Alma 53:5 (obj *which*): yea, even within a wall which they had caused them to build with their own hands.

**catch ... of** (2)

- 1 Ne 8:24 (obj *hold*): and they came forth and caught hold of the end of the rod of iron;
- 1 Ne 8:30 (obj *hold*): and they came and caught hold of the end of the rod of iron;

**command ... of** (2)

- Mosiah 2:35 (obj *them*): And also, all that has been spoken by our fathers until now. And behold, also, they spake that which was commanded them of the Lord;
- 3 Ne 26:12 (obj *me*): Therefore I, Mormon, do write the things which have been commanded me of the Lord.

**cut ... out of** (2)

- 3 Ne 21:14 (obj *horses*): saith the Father, that I will cut off thy horses out of the midst of thee,
- 3 Ne 21:16 (obj *witchcrafts*): And I will cut off witchcrafts out of thy land,

**cut ... with** (2)

- 2 Ne 20:34 (obj *thickets*): And he shall cut down the thickets of the forests with iron,
- Hel 1:23 (obj *way*): and cut his way through with the sword,

**declare ... with** (2)

- Alma 42:31 (obj *word*): declare the word with truth and soberness,
- Alma 62:45 (obj *word*): and did declare the word of God with much power

**deprive ... of** (2)

- Alma 2:4 (obj *them*): he, being a wicked man, would deprive them of their rights and privileges of the church;
- Moro 9:9 (obj *them*): and after depriving them of that which was most dear and precious above all things, which is chastity and virtue--

**destroy ... out of** (2)

- Alma 24:20 (obj *people*): and also of destroying the people of Anti-Nephi-Lehi out of the land.
- Alma 26:25 (obj *them*): that we destroy them and their iniquity out of the land, lest they overrun us

**destroy ... with** (2)

- Alma 55:30 (obj *them*): that they might destroy them with poison or with drunkenness.
- Alma 58:15 (obj *us*): and kill us, and also supposing that they could easily destroy us with their numerous hosts,

**divide ... with** (2)

- Mosiah 14:12 (obj *portion*): Therefore will I divide him a portion with the great,
- Mosiah 14:12 (obj *spoil*): and he shall divide the spoil with the strong;

**draw ... with** (2)

- 2 Ne 15:18 (obj *iniquity*): Wo unto them that draw iniquity with cords of vanity, and sin
- Ether 7:9 (obj *whom*): and made swords out of steel for those whom he had drawn away with him;

**encircle ... with** (2)

- Alma 53:4 (obj *city*): until they had encircled the city of Bountiful round about / with a strong wall of timbers and earth, to an exceeding height.
- Alma 12:6 (obj *you*): that he might encircle you about with his chains,

**exact ... of** (2)

- Mosiah 7:22 (obj *half*): and even one half of all we have or possess the king of the Lamanites doth exact of us, or our lives.
- Mosiah 29:40 (obj *riches*): for he had not exacted riches of them,

**glut ... with** (2)

- Mosiah 9:12 (obj *themselves*): that they might glut themselves with the labors of our hands;
- Alma 30:27 (obj *yourselves*): that ye may glut yourselves with the labors of their hands,

**grasp ... with** (2)

- 2 Ne 28:19 (obj *them*): or the devil will grasp them with his everlasting chains,
- 2 Ne 28:22 (obj *them*): until he grasps them with his awful chains,

**hold ... with** (2)

- Mosiah 12:17 (obj *council*): that he might hold a council with them what he should do with him.
- Alma 24:5 (obj *council*): and from thence they came to the land of Ishmael that they might hold a council with Lamoni and also with his brother

**inquire ... of** (2)

- Alma 40:3 (obj *which*): But I show unto you one thing which I have inquired diligently of God that I might know
- Alma 40:9 (obj *which*): is the thing which I have inquired diligently of the Lord to know;

**judge ... of** (2)

- Moro 7:4 (obj *things*): And now my brethren, I judge these things of you because of your peaceable walk with the children of men.
- Moro 7:39 (obj *things*): But behold, my beloved brethren, I judge better things of you,

**know ... of** (2)

- Alma 5:46 (obj *things*): Behold, I have fasted and prayed many days that I might know these things of myself.
- Alma 38:6 (obj *things*): Now, my son, I would not that ye should think that I know these things of myself,

**lead ... with** (2)

- 2 Ne 26:22 (obj *them*): yea, and he leadeth them by the neck with a flaxen cord,
- Alma 52:33 (obj *Lamanites*): he led the Lamanites forth to battle with exceeding fury against Moroni.

**make ... out of** (2)

- Mormon 6:6 (obj *record*): therefore I made this record out of the plates of Nephi,
- Ether 7:9 (obj *swords*): and made swords out of steel for those whom he had drawn away with him;

**mingle ... with** (2)

- Alma 3:9 (obj *seed*): And it came to pass that whosoever did mingle his seed with that of the Lamanites
- Alma 3:15 (obj *seed*): And again: I will set a mark upon him that mingleth his seed with thy brethren,

**molt ... out of** (2)

- 1 Ne 17:16 (obj *which*): And it came to pass that I did make tools of the ore which I did molten out of the rock.
- Ether 3:3 (obj *which*): but behold these things which I have molten out of the rock.

**ornament ... with** (2)

- Mosiah 11:8 (obj *them*): and he ornamented them with fine work of wood,
- Mosiah 11:11 (obj *seats*): And the seats which were set apart for the high priests, which were above all the other seats, he did ornament with pure gold;

**put ... with** (2)

- W of M 1:6 (obj *them*): and put them with the remainder of my record,
- W of M 1:10 (obj *them*): and put them with the other plates, which contained records which had been handed down by the kings,

**raise ... of** (2)

- 3 Ne 20:23 (obj *prophet*): A prophet shall the Lord your God raise up unto you of your brethren, like unto me;
- Ether 1:43 (obj *which*): And there shall be none greater than the nation which I will raise up unto me of thy seed,

**raise ... out of** (2)

- 2 Ne 3:7 (obj *seer*): A choice seer will I raise up out of the fruit of thy loins;
- 2 Ne 3:11 (obj *seer*): But a seer will I raise up out of the fruit of thy loins;

**receive ... of** (2)

- Alma 3:27 (obj *wages*): For every man receiveth wages of him whom he listeth to obey, and this according to the words of the spirit of prophecy;
- Alma 5:42 (obj *wages*): And whosoever doeth this must receive his wages of him;

**rob ... of** (2)

- Alma 20:13 (obj *us*): and now his children are also come amongst us that they may, by their cunning and their lyings, deceive us, that they again may rob us of our property.
- Alma 54:17 (obj *them*): insomuch that they did rob them of their right to the government when it rightly belonged unto them.

**seal ... with** (2)

- 3 Ne 3:5 (obj *it*): sealing it with mine own hand,
- Ether 3:23 (obj *them*): and ye shall seal them up also with the things which ye shall write.

**slay ... with** (2)

- 1 Ne 16:15 (obj *food*): slaying food by the way, with our bows and our arrows and our stones and our slings.
- Hel 1:27 (obj *people*): slaying the people with a great slaughter, both men, women, and children,

**spend ... with** (2)

- Mosiah 11:14 (obj *time*): and so did also his priests spend their time with harlots.
- Mosiah 12:29 (obj *strength*): Why do ye commit whoredoms and spend your strength with harlots,

**take ... out of** (2)

- Mosiah 10:15 (obj *ruling*): because they said that he had taken the ruling of the people out of their hands;
- Hel 2:11 (obj *flight*): And they took their flight out of the land, by a secret way, into the wilderness;

**tell ... of** (2)

- Mosiah 7:26 (obj *them*): who told them of their wickedness and abominations,
- Mosiah 20:19 (obj *king*): And now, behold, and tell the king of these things, that he may tell his people that they may be pacified towards us;

**withstood ... with** (2)

- Alma 1:9 (obj *him*): Now, because Gideon withstood him with the words of God
- Mormon 2:9 (obj *him*): And behold, I withstood him with forty and two thousand.

**work ... with** (2)

- Alma 34:37 (obj *salvation*): And now, my beloved brethren, I desire that ye should remember these things, and that ye should work out your salvation with fear before God,
- Mormon 9:27 (obj *salvation*): and work out your own salvation with fear and trembling before him.

**yoke ... with** (2)

- 1 Ne 13:5 (obj *them*): and yoketh them with a yoke of iron,
- Alma 30:13 (obj *yourselves*): O ye that are bound down under a foolish and a vain hope, why do ye yoke yourselves with such foolish things?

**admonish ... with** (1)

- Alma 1:7 (obj *him*): admonishing him with the words of God.

**ask ... of** (1)

- 2 Ne 17:11 (obj *sign*): Ask thee a sign of the Lord thy God;

**assist ... with** (1)

- Alma 52:15 (obj *Teancum*): that he might assist Teancum with his men

**awaken ... out of** (1)

- Alma 5:7 (obj *them*): yea, he awakened them out of a deep sleep,

**bathe ... with** (1)

- 3 Ne 17:10 (obj *feet*): insomuch that they did bathe his feet with their tears.

**burn ... with** (1)

- 3 Ne 9:3 (obj *city*): Behold, that great city Zarahemla have I burned with fire, and the inhabitants thereof.

**call ... of** (1)

- 1 Ne 20:2 (obj *themselves*): Nevertheless, they call themselves of the holy city,

**carry ... out of** (1)

- Alma 58:30 (obj *women*): But behold, they have carried with them many women and children out of the land.

**cast ... with** (1)

- Alma 17:36 (obj *stones*): and began to cast stones at them with his sling;

**chast ... with** (1)

- Hel 12:3 (obj *people*): And thus we see that except the Lord doth chasten his people with many afflictions,

**choose ... out of** (1)

- 3 Ne 19:20 (obj *them*): and it is because of their belief in me that I have chosen them out of the world.

**clothe ... as with** (1)

- 1 Ne 21:18 (obj *thee*): thou shalt surely clothe thee with them all, as with an ornament,

**command ... with** (1)

- 3 Ne 25:4 (obj *which*): Remember ye the law of Moses, my servant, which I commanded unto him in Horeb for all Israel, with the statutes and judgments.

**compass ... with** (1)

- 2 Ne 7:11 (obj *yourselves*): Behold all ye that kindle fire, that compass yourselves about with sparks, walk in the light of your fire

**consult ... with** (1)

- 1 Ne 3:10 (obj *one*): I and my brethren did consult one with another.

**cover ... with** (1)

- 3 Ne 9:5 (obj *city*): And behold, that great city Moronihah have I covered with earth,

**cure ... of** (1)

- Mosiah 28:2 (obj *them*): and that perhaps they might cure them of their hatred towards the Nephites,

**curse ... with** (1)

- 1 Ne 2:23 (obj *them*): For behold, in that day that they shall rebel against me, I will curse them / even with a sore curse,

**deal ... with** (1)

- 4 Ne 1:2 (obj *one*): and every man did deal justly one with another.

**deceive ... with** (1)

- Mosiah 26:6 (obj *many*): For it came to pass that they did deceive many with their flattering words, who were in the church,

**declare ... of** (1)

- 3 Ne 21:2 (obj *which*): --for verily I say unto you that when these things which I declare unto you, and which I shall declare unto you hereafter of myself, and by the power of the Holy Ghost which shall be given unto you of the Father, shall be made known unto the Gentiles that they may know concerning this people who are a remnant of the house of Jacob,

**decoy ... out of** (1)

- Alma 52:21 (obj *Lamanites*): upon a plan that he might decoy the Lamanites out of their strongholds.

**devour ... with** (1)

- 2 Ne 19:12 (obj *Israel*): The Syrians before and the Philistines behind; and they shall devour Israel with open mouth.

**dig ... out of** (1)

- Ether 10:23 (obj *it*): and they did dig it out of the earth;

**dispute ... with** (1)

- 1 Ne 15:2 (obj *one*): and they were disputing one with another concerning the things which my father had spoken unto them.

**draw ... out of** (1)

- 2 Ne 22:3 (obj *water*): Therefore, with joy shall ye draw water out of the wells of salvation.

**enter ... with** (1)

- Alma 47:31 (obj *city*): And it came to pass on the morrow he entered the city Nephi with his armies,

**entrust ... with** (1)

- Alma 37:14 (obj *you*): And now remember, my son, that God has entrusted you with these things, which are sacred,

**establish ... with** (1)

- 2 Ne 19:7 (obj *it*): and to establish it with judgment and with justice from henceforth, even forever.

**exchange ... with** (1)

- Alma 55:2 (obj *prisoners*): Behold, I will not exchange prisoners with Ammoron

**find ... with** (1)

- Hel 13:28 (obj *fault*): and he saith that all is well, then ye will not find fault with him.

**fit ... with** (1)

- Alma 47:21 (obj *him*): And the king came out to meet him with his guards,

**flatter ... out of** (1)

- Alma 52:19 (obj *them*): to battle; or that they might by some means flatter them out of their strongholds,

**follow ... with** (1)

- 2 Ne 31:13 (obj *Son*): Wherefore, my beloved brethren, I know that if ye shall follow the Son, with full purpose of heart,

**fortify ... with** (1)

- Mormon 2:4 (obj *city*): And it came to pass that we did fortify the city with our might;

**gain ... with** (1)

- Alma 47:8 (obj *favor*): Now it was not Amalickiah's intention to give them battle according to the commandments of the king; but behold, it was his intention to gain favor / with the armies of the Lamanites,

**give ... of** (1)

- 3 Ne 11:25 (obj *me*): Having authority given me of Jesus Christ,

**give ... out of** (1)

- 3 Ne 19:29 (obj *whom*): Father, I pray not for the world, but for those whom thou hast given me out of the world, because of their faith, that they may be purified in me,

**have ... of** (1)

- 2 Ne 7:11 (obj *This*): This shall ye have of mine hand

**hear ... with** (1)

- Alma 16:20 (obj *this*): and this the people did hear with great joy and gladness.

**inspire ... with** (1)

- Alma 43:48 (obj *hearts*): and inspired their hearts with these thoughts--

**keep ... with** (1)

- Alma 45:7 (obj *commandments*): Yea, I will keep thy commandments with all my heart.

**lay ... of** (1)

- 2 Ne 15:29 (obj *hold*): yea, they shall roar, and lay hold of the prey,

**learn ... of** (1)

- Moro 8:7 (obj *things*): For immediately after I had learned these things of you

**leave ... with** (1)

- 2 Ne 1:21 (obj *world*): and that my heart might leave this world with gladness because of you,

**level ... with** (1)

- Alma 51:17 (obj *them*): and level them with the earth,

**lift ... with** (1)

- Alma 4:12 (obj *themselves*): Yea, he saw great inequality among the people, some lifting themselves up with their pride, despising others,

**lop ... with** (1)

- 2 Ne 20:33 (obj *bough*): Behold, the Lord, the Lord of Hosts shall lop the bough with terror;

**magnify ... with** (1)

- Jacob 2:2 (obj *office*): Now, my beloved brethren, I, Jacob, according to the responsibility which I am under to God, to magnify mine office with soberness, and that I might rid my garments of your sins,

**mark ... with** (1)

- Alma 3:4 (obj *themselves*): for they had marked themselves with red in their foreheads after the manner of the Lamanites;

**merit ... of** (1)

- Alma 22:14 (obj *anything*): he could not merit anything of himself;

**murdering ... with** (1)

- Alma 60:17 (obj *people*): and they are murdering our people with the sword,

**obtain ... of** (1)

- 2 Ne 3:14 (obj *which*): for this promise, which I have obtained of the Lord, of the fruit of my loins, shall be fulfilled.

**obtain ... with** (1)

- Alma 52:26 (obj *possession*): And thus Moroni had obtained possession of the city Mulek / with a part of his army,

**occupy ... with** (1)

- 1 Ne 6:6 (obj *plates*): Wherefore, I shall give commandment unto my seed, that they shall not occupy these plates / with things which are not of worth unto the children of men.

**perform ... with** (1)

- Alma 57:21 (obj *word*): Yea, and they did obey and observe to perform every word of command with exactness;

**plant ... with** (1)

- 2 Ne 15:2 (obj *it*): and planted it with the choicest vine,

**pluck ... out of** (1)

- 3 Ne 21:18 (obj *groves*): And I will pluck up thy groves out of the midst of thee;

**prick ... with** (1)

- Jarom 1:12 (obj *hearts*): for they did prick their hearts with the word,

**puffing ... with** (1)

- 3 Ne 6:15 (obj *them*): and to the puffing them up with pride,

**pull ... out of** (1)

- 3 Ne 14:4 (obj *mote*): Let me pull the mote out of thine eye--

**quarrel ... with** (1)

- Mosiah 4:14 (obj *one*): and quarrel one with another,

**rack ... with** (1)

- Alma 36:14 (obj *soul*): that the very thought of coming into the presence of my God did rack my soul with inexpressible horror.

**regain ... of** (1)

- Alma 58:3 (obj *which*): Yea, and it became expedient that we should employ our men to the maintaining those parts of the land which we had regained of our possessions;

**remind ... of** (1)

- Enos 1:23 (obj *them*): and continually reminding them of death, and the duration of eternity, and the judgments and the power of God, and all these things--stirring them up continually to keep them in the fear of the Lord.

**rend ... with** (1)

- Ether 15:17 (obj *air*): they did rend the air with their cries, and their howlings, and their mournings, for the loss of the slain of their people.

**request ... of** (1)

- Jacob 7:22 (obj *it*): for I had requested it of my Father who was in heaven;

**resist ... with** (1)

- Alma 61:14 (obj *them*): let us resist them with our swords,

**scourge ... with** (1)

- Mosiah 17:13 (obj *skin*): and scourged his skin with faggots,

**seek ... of** (1)

- Mosiah 2:12 (obj *gold*): and have not sought gold nor silver nor any manner of riches of you;

**seek ... with** (1)

- 1 Ne 2:19 (obj *me*): for thou hast sought me diligently, with lowliness of heart.

**sell ... with** (1)

- Ether 10:22 (obj *one*): and they did buy and sell and traffic one with another, that they might get gain.

**send ... out of** (1)

- Alma 48:23 (obj *many*): --they were sorry to be the means of sending so many of their brethren out of this world into an eternal world, unprepared to meet their God.

**sing ... with** (1)

- Mormon 7:7 (obj *praises*): to sing ceaseless praises with the choirs above, unto the Father, and unto the Son, and unto the Holy Ghost,

**slain ... of** (1)

- Alma 19:21 (obj *which*): for they were angry with Ammon because of the number which he had slain of their brethren at the waters of Sebus,

**smite ... with** (1)

- Alma 17:37 (obj *arms*): for he did withstand their blows by smiting their arms with the edge of his sword,

**snatch ... out of** (1)

- Mosiah 27:28 (obj *me*): the Lord in mercy hath seen fit to snatch me out of an everlasting burning,

**stain ... with** (1)

- Alma 24:12 (obj *swords*): then let us stain our swords no more with the blood of our brethren.

**stir ... with** (1)

- 3 Ne 11:30 (obj *hearts*): Behold, this is not my doctrine, to stir up the hearts of men with anger,

**strait ... with** (1)

- 1 Ne 17:41 (obj *them*): And he did straiten them in the wilderness with his rod;

**strip ... of** (1)

- Mormon 9:28 (obj *yourselves*): strip yourselves of all uncleanness;

**support ... out of** (1)

- Mosiah 19:28 (obj *guards*): and he did support his guards out of the tribute which he did receive from the Nephites.

**sweep ... out of** (1)

- Jarom 1:7 (obj *them*): and swept them away out of our lands,

**sweep ... with** (1)

- 2 Ne 24:23 (obj *it*): and I will sweep it with the besom of destruction,

**tax ... with** (1)

- Ether 10:5 (obj *them*): yea, he did tax them with heavy taxes;

**teach ... of** (1)

- 2 Ne 12:3 (obj *us*): and he will teach us of his ways,

**teach ... with** (1)

- Jacob 1:19 (obj *word*): if we did not teach them the word of God with all diligence;

**testify ... of** (1)

- 1 Ne 1:19 (obj *which*): And it came to pass that the Jews did mock him because of the things which he testified of them;

**threaten ... with** (1)

- 1 Ne 18:20 (obj *them*): save it were the power of God, which threatened them with destruction,

**till ... with** (1)

- Mosiah 9:9 (obj *ground*): And we began to till the ground, / yea, even with all manner of seeds, with seeds of corn, and of wheat,

**treat ... with** (1)

- 1 Ne 18:11 (obj *me*): and they did treat me with much harshness;

**trouble ... with** (1)

- Alma 42:29 (obj *you*): and only let your sins trouble you, with that trouble which shall bring you down unto repentance.

**unite ... with** (1)

- Alma 62:6 (obj *forces*): and uniting his forces with those of Pahoran

**urge ... with** (1)

- Mormon 2:23 (obj *them*): and did urge them with great energy, that they would stand boldly before the Lamanites

**view ... with** (1)

- 2 Ne 9:44 (obj *me*): I pray the God of my salvation that he view me with his all-searching eye;

**weary ... with** (1)

- Mosiah 7:1 (obj *him*): therefore, they wearied him with their teasings.

**withstand ... with** (1)

- Alma 37:33 (obj *temptation*): teach them to withstand every temptation of the devil, with their faith on the Lord Jesus Christ.

**write ... with** (1)

- Omni 1:9 (obj *it*): for behold, I saw the last which he wrote, that he wrote it with his own hand;

## Reproduce

Scripts and the per-site table (with the Skousen columns) are local, in Stan's private bom-reader-private folder: the measurement + calibration script (05-scripts, verb_obj_with_of), its report maker (make_report), and the per-site Skousen lines (reviews, verb-obj-with-of-skousen, 2026-12-05).

```
PYTHONPATH=../atu-method PYTHONIOENCODING=utf-8 .venv/Scripts/python.exe verb_obj_with_of.py <outdir>
```
