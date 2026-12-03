# a61 round 2: the 14 relative-tail verses (2026-12-03)

**Asked by:** atu-method, under Stan's a61 (a). These are the verses where a trailing phrase hangs on a relative clause's verb and the shipped layout opens a line on that phrase (`relcl_tail_scan.py`). Ether 1:43 is the case that led here.

**Readers.** Two line-blind readers, both Opus, as in round 1, with the round-1 prompt (`5-machinery/scripts/a61_prompt.md`). Each judged 4 parses correct and 10 wrong, and they agreed on every case's verdict. `a61_merge.py --append` kept the changes both proposed. All passed the tree gate: **13 corrections**, added to round 1's 34.

| case | correction both readers made |
|---|---|
| 1 Ne 22:22 | *which kingdom is established* → acl:relcl of *kingdom* |
| 2 Ne 25:3 | *things* → obj of *receive*; *hereafter* → advmod |
| Alma 14:26 | *even unto deliverance* → obl of *give* |
| Alma 31:3 | the three relatives (*which lay*, *which was south*, *which also bordered*) → acl:relcl of *land* (Antionum) |
| Alma 46:40 | *because of the excellent qualities* → obl of *so* |
| Hel 7:26 | *because of your exceedingly great riches* → obl of *lifted* |
| Hel 13:16 | *because of the wickedness* → obl of the main predicate |
| 3 Ne 20:27 | *O house of Israel* → vocative of *blessed* |
| Ether 1:2 | *which is called the Book of Ether* → acl:relcl of *account* |
| **Ether 1:43** | ***upon all the face of the earth* → obl of *none* (the main clause)** |

Judged correct by both: Mosiah 1:5, Mosiah 12:34, Alma 30:13, 3 Ne 5:10.

## Layout, corrected parse against the shipped edition (default engine)

4 verses change.
- **Better:** 2 Ne 25:3 no longer splits *receive / hereafter*. Alma 31:3's chain of relatives on Antionum gets a line each.
- **Not yet right:**
  - **Ether 1:43** still breaks inside the relative, *raise up unto me / of thy seed, upon all the face of the earth*. The parse is now right, but the end of a relative clause is not a seam: `seam_probe.py` excludes acl from S-a. So the forced split past 25 words chooses between two bare phrase seams and takes *of* for balance. This is an engine question for atu-method.
  - **Alma 46:40** loses its break and becomes one line of about 40 words, past the outer bound. No licensed seam remains in it.

**With SEAM_D4_SAMEWORD on as well:** 11 verses (the 7 removals from d60f51a plus these 4). 8 are pure removals; the 3 moves are 2 Ne 25:3, Alma 31:3 and Ether 1:43, all from the parse correction.

## The diff (default engine, corrected parse)

### 2 nephi 25:3

before:
    Wherefore, I write unto my people, unto all those that shall receive
    hereafter these things which I write, that they may know the judgments of God, that they come upon all nations,
    according to the word which he hath spoken.

after:
    Wherefore, I write unto my people,
    unto all those that shall receive hereafter these things which I write, that they may know the judgments of God, that they come upon all nations,
    according to the word which he hath spoken.

### alma 31:3

before:
    Now the Zoramites had gathered themselves together
    in a land which they called Antionum,
    which was east of the land of Zarahemla, which lay nearly bordering upon the seashore, which was south
    of the land of Jershon, which also bordered upon the wilderness south, which wilderness was full of the Lamanites.

after:
    Now the Zoramites had gathered themselves together
    in a land which they called Antionum,
    which was east of the land of Zarahemla,
    which lay nearly bordering upon the seashore,
    which was south of the land of Jershon,
    which also bordered upon the wilderness south, which wilderness was full of the Lamanites.

### alma 46:40

before:
    And there were some who died with fevers, which at some seasons of the year were very frequent in the land--but not so much so with fevers,
    because of the excellent qualities of the many plants and roots which God had prepared to remove the cause of diseases, to which men were subject by the nature of the climate--

after:
    And there were some who died with fevers, which at some seasons of the year were very frequent in the land--but not so much so with fevers, because of the excellent qualities of the many plants and roots which God had prepared to remove the cause of diseases, to which men were subject by the nature of the climate--

### ether 1:43

before:
    And there will I bless thee and thy seed,
    and raise up unto me of thy seed, and of the seed of thy brother, and they who shall go with thee,
    a great nation.
    And there shall be none greater than the nation which I will raise up unto me of thy seed,
    upon all the face of the earth.
    And this I will do unto thee because of this long time which ye have cried unto me.

after:
    And there will I bless thee and thy seed,
    and raise up unto me of thy seed, and of the seed of thy brother, and they who shall go with thee,
    a great nation.
    And there shall be none greater than the nation which I will raise up unto me
    of thy seed, upon all the face of the earth.
    And this I will do unto thee because of this long time which ye have cried unto me.

