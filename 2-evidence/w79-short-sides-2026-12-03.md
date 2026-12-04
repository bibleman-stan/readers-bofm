# w79's four short-side actions (`SEAM_W79`), then the floor as a weight again (2026-12-03)

atu-nlp-wiki w79 (audited 5707a3f; framework amended, atu-method 5081573). There is one flag, `SEAM_W79`, with parts `conj`, `floor`, `tail` and `appos` (`SEAM_W79_PARTS`, all four by default). It is default off, and the default run is unchanged.

| part | the action | where | calibration (asserted) |
|---|---|---|---|
| conj | a lone conjunct opening its clause joins the line it opens: a ruled [ours] bar on a closed per-corpus list (Chafe-1994 pp.63–64). The list is the conjunctive adverbs the corpus run logged standing alone (`lone-words.txt`): wherefore, therefore, now, nevertheless, thus, again, then. Nothing else is caught. | `score`, before the floor | must join: 2 Ne 4:3 "Wherefore, / after my father". Must not touch: 1 Ne 2:3 "… / wherefore he did" (the break before *wherefore*). *Wherefore* never stands mid-clause in the text, so no mid-line subordinator exists to test. |
| floor | under the weighted floor, a one- or two-word side stays barred at an S-a seam ("Look, /", "Repent ye, /") | `score` | must bar: Jacob 4:11 "/ having faith" (a clause side). Must not bar: Jacob 2:5 "Creator of heaven / and earth" (a member, a weight only). |
| tail | a ≤ 2-word tail with no word of its own is no S-a / S-h candidate | `score` | must: Mosiah 9:16 "/ to battle". The parse makes it a bare infinitive clause, so with `floor` on the floor bars it first. Must not: Jacob 4:11 "/ having faith" (it has a word of its own). |
| appos | S-c opens at an apposition only when it is nonrestrictive by form. A determiner or possessive + a common noun + a bare name right after it is restrictive and opens no S-c (Quirk §17.88, §17.70). | `seam_probe.seams` | no S-c: Mosiah 2:30 "my son / Mosiah". S-c kept: 1 Ne 18:13 "yea, a great and terrible tempest". |

## Each part alone, against the default run

| part | oral verses | breaks | Skousen raw | excluded | silent verses | Skousen raw | excluded |
|---|---|---|---|---|---|---|---|
| conj | 0 | – | – | – | 0 | – | – |
| floor | 0 | – | – | – | 0 | – | – |
| tail | 0 | – | – | – | 0 | – | – |
| appos | 32 | +7 / −33 | 33 / 7 | 30 / 7 | 22 | 19 / 11 | 17 / 11 |

`conj`, `floor` and `tail` change nothing alone, because the 3-word floor is still a bar. They only act under `SEAM_MIN_WEIGHT`.

**appos lists 192 restrictive appositions** (`w79-appos.txt` in the run folder):
- Most are a place name after a common noun: "the river / Sidon", "the city / Zarahemla", "the land / …".
- **21 are the "my father Lehi" kind** (my / our / of my father + a name). Per atu-method these stay open: they are listed here, not ruled. Today the part treats them as restrictive like the rest. Say whether they should keep their S-c instead.

## The floor as a weight again (`SEAM_MIN_WEIGHT`), with w79 on

Measured with BARE_PRON and LONE_WORD on, as in group B.

| run | oral verses | Skousen raw | silent verses | Skousen raw |
|---|---|---|---|---|
| MIN_WEIGHT + BARE_PRON + LONE_WORD, vs default | 161 | 120 / 65 | 76 | 55 / 37 |
| the same + all of w79, vs default | 149 | 136 / 39 | 78 | 64 / 34 |
| **MIN_WEIGHT's own effect** (w79 + BARE_PRON + LONE_WORD, with vs without it) | 14 | **1 / 15** | 13 | **0 / 14** |

w79 shrinks the floor's net effect from 46 oral verses (group B) to 14, but what remains still runs away from Skousen:
- short coordinated members: "and Sam,", "and Teancum.", "and steadfast,", "or misery.";
- Jacob 6:9 "with shame", the published inventory item (on Open-Work);
- "Repent ye,", where the seam is typed as a conjunct, so `floor`, which keys on S-a, does not reach it.

**The floor stays a bar.**

Reproduce: `SEAM_W79=1 [SEAM_W79_PARTS=…] [SEAM_MIN_WEIGHT=1 SEAM_BARE_PRON=1 SEAM_LONE_WORD=1] seam_sim.py <out>`.
