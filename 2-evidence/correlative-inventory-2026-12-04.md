# Two-part constructions (protasis before its main clause) - inventory by type, as published (report only)

1140 constructions. Stan 2026-12-04 on Alma 38:5: aggregate the if-then family. 'seam' = a published read-aloud break between the two parts; 'one line' = no break anywhere in the construction; 'corr split' = the correlate (then / so / even so much …) cut from its own clause. Parse-based; Alma 38:5 itself is added by its words (the parse misreads it). Tool: `5-machinery/scripts/correlative_inventory.py`.

| type | n | with a correlate | seam broken | one line | one line, 20+ words | corr split | break inside protasis |
|---|---|---|---|---|---|---|---|
| when | 461 | 38 | 411 | 9 | 2 | 0 | 58 |
| if | 424 | 58 | 338 | 30 | 6 | 0 | 81 |
| as | 152 | 40 | 121 | 6 | 2 | 0 | 31 |
| because | 44 | 5 | 38 | 0 | 0 | 0 | 5 |
| except | 28 | 4 | 23 | 1 | 0 | 0 | 1 |
| even as | 9 | 5 | 6 | 2 | 0 | 0 | 0 |
| since | 5 | 1 | 5 | 0 | 0 | 0 | 1 |
| whoso/whosoever | 5 | 0 | 4 | 1 | 0 | 0 | 1 |
| unless | 3 | 0 | 3 | 0 | 0 | 0 | 0 |
| though / although | 2 | 0 | 2 | 0 | 0 | 0 | 0 |
| according as | 2 | 1 | 1 | 1 | 0 | 0 | 0 |
| whatsoever | 2 | 0 | 1 | 0 | 0 | 0 | 0 |
| as many as | 1 | 0 | 0 | 1 | 1 | 0 | 0 |
| save | 1 | 0 | 1 | 0 | 0 | 0 | 0 |
| as much as | 1 | 1 | 1 | 0 | 0 | 0 | 0 |

Correlates found: behold 59, then 50, even so 15, so 14, therefore 9, thus 3, wherefore 1, verily 1, even so much 1

## A correlate cut from its own clause

| verse | type | correlate | protasis | apodosis |
|---|---|---|---|---|

## Protasis and apodosis on one line at 20+ words

| verse | type | correlate | words | text |
|---|---|---|---|---|
| 1nephi 4:20 | as |  | 23 | as I went forth towards the treasury of Laban behold | I saw the servant of Laban who had the keys of the treasury |
| 3nephi 12:40 | if |  | 20 | if any man will sue thee at the law and take away thy coat | let him have thy cloak also |
| 3nephi 18:23 | if |  | 21 | if it so be that they come unto you oft | ye shall pray for them unto the Father in my name |
| 3nephi 20:12 | when |  | 24 | when they shall be fulfilled then | is the fulfilling of the covenant which the Father hath made |
| 3nephi 26:10 | if | then | 23 | if it so be that they will not believe these things | then shall the greater things be withheld from them unto the |
| 3nephi 27:9 | if |  | 20 | if ye call upon the Father for the church | if it be in my name the Father will hear you |
| alma 30:54 | when |  | 21 | when he had said this | he besought that Alma should pray unto God that the curse mi |
| alma 57:1 | if |  | 24 | if I would deliver up those prisoners of war whom we had tak | that he would deliver up the city of Antiparah unto us |
| helaman 16:18 | as |  | 23 | as it has been spoken | why will he not show himself unto us as well as unto them wh |
| helaman 5:51 | as many as |  | 22 | as many as were convinced | did lay down their weapons of war and also their hatred and  |
| mosiah 29:13 | if | then | 22 | if this could always be the case | then it would be expedient that ye should always have kings  |

## What the parse misses (recall)

Occurrences in the published text (any position) beside the fronted constructions the parse yields as advcl + subordinator: **inasmuch as** 31 / 0, **insomuch as** 2 / 0, **forasmuch as** 2 / 0, **as much as** 8 / 1, **according as** 20 / 2, **even as** 102 / 9 (insomuch *that*, 178, is a result clause after its main clause, not a protasis). Some are trailing, not fronted, but the zeros are the parse: it hangs these subordinators as adverbs on the main verb (Alma 12:13's "insomuch", Alma 38:5's "as much as … even so much"), so no tree-based count can see them. Fixing the trees (standard UD: the protasis an advcl of the main verb, its multiword subordinator mark + fixed, the correlate an advmod of the main verb) is the precondition for any rule over this family.
