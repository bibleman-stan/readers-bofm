# Engine repairs that overwrite a checked parse value: a verdict for each (for atu-method to gate)

Date: 2026-12-10. Source list: atu-nlp-wiki `admin/parse-sweep-2026-12-10/integrity/instances.tsv`, class
`engine_overwrites_audited` (65 token values). Nothing here changes a line; the verdicts are proposals.

## Verdicts

| group | verses | verdict |
|---|---|---|
| "wo unto X" re-shaped (the unto-phrase heads the clause, "wo" is its subject) | every "wo" row in the list, including 1 Ne 1:13, 2 Ne 25:14, 3 Ne 16:8, 3 Ne 18:33, Moroni 9:15 | **repair stands.** The audit and the repair attach the clause to the same place and differ only in which word heads it; the repair's shape is atu-method's ruling of 2026-12-04 |
| time frame after "it came to pass" | Alma 47:31, 4 Ne 1:35 | **repair stands** (w54): the frame is hung on the clause it opens ("he entered", "there was a great division") |
| time frame after "it came to pass" | Alma 16:1 ("day") | **both wrong.** The repair hangs it on "having been (much peace)", an absolute participle; it opens "there was a cry of war heard" |
| where-relative | Mosiah 3:24 | **audit stands** as listed ("testimony whereof they shall be judged", not "day") |
| where-relative | Mosiah 5:4, Alma 10:12 | **audit stands; the repair has a bug** (below) |
| where-relative on a pair of nouns ("way or means whereby") | Alma 38:9, Helaman 5:9 | **audit stands**: UD hangs a modifier of a coordination on its first member ("way") |
| where-relative | Mormon 7:7 | **repair stands**: "the redemption of the world, whereby ..." is a relative on "redemption" |

## The two repair errors

1. `repair_where_rel` (`5-machinery/scripts/seam_sim.py`) is meant to climb from a phrase's noun only through
   a participle (`acl`). It strips the subtype, so a finite relative clause (`acl:relcl`) also passes, and the
   where-clause jumps to the noun outside it. Whole corpus: 2 verses, Mosiah 5:4 ("faith" for "knowledge") and
   Alma 10:12 ("witness" for "things"). Fix: exclude `acl:relcl` in that branch.
2. `repair_frame_time` takes the first clause after the frame, even an absolute participle ("there having been
   ..."). Whole corpus: of 49 frames re-hung, 4 land on a participle (1 Ne 1:4; Alma 16:1, two phrases;
   Alma 51:1). Fix: pass over an absolute participle when a later clause exists. Alma 51:1 has no later clause
   in the verse (the sentence breaks off), so it would not change.

## Keeping it fixed

Once gated: record each "repair stands" row as a listed exception, and make the build check fail when any layer
changes an audited head, deprel or word class that is not listed.
