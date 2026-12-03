# The default engine against v5-published, flags off (2026-12-03)

**Asked by atu-method** before the single republish: every verse where the default engine (every flag off, the final pins applied after the simulation, as `publish_edition.py` does) differs from v5-published. The republish ships only lines that are already in v5 or that have been audited.

**Result: 4 verses** (oral), all from one commit: **d1061a7** (2026-12-03), a61 round 2, the line-blind readers' parse corrections on the 14 relative-tail verses. Its overlay (`data/text-files/v3-adjudication/a61-parse-overlay.json`) is read by seam_sim, so the engine moved these lines after the 2b7a325 ship. The overlay's effect was written up at the time in `2-evidence/a61-round2-relcl-tail-2026-12-03.md`. Alma 46:40's 60-word line is the conformance inventory's D8.

Nothing else drifts. The duplicate-word fix (c137a00) went into v5 as well, so it is not a difference. Each verse below gives v5-published, then the default engine.

### 2_nephi 25:3
  **v5-published:**
    Wherefore, I write unto my people, unto all those that shall receive
    hereafter these things which I write, that they may know the judgments of God, that they come upon all nations,
    according to the word which he hath spoken.
  **default engine (d1061a7):**
    Wherefore, I write unto my people,
    unto all those that shall receive hereafter these things which I write, that they may know the judgments of God, that they come upon all nations,
    according to the word which he hath spoken.
### alma 31:3
  **v5-published:**
    Now the Zoramites had gathered themselves together
    in a land which they called Antionum,
    which was east of the land of Zarahemla, which lay nearly bordering upon the seashore, which was south
    of the land of Jershon, which also bordered upon the wilderness south, which wilderness was full of the Lamanites.
  **default engine (d1061a7):**
    Now the Zoramites had gathered themselves together
    in a land which they called Antionum,
    which was east of the land of Zarahemla,
    which lay nearly bordering upon the seashore,
    which was south of the land of Jershon,
    which also bordered upon the wilderness south, which wilderness was full of the Lamanites.
### alma 46:40
  **v5-published:**
    And there were some who died with fevers, which at some seasons of the year were very frequent in the land--but not so much so with fevers,
    because of the excellent qualities of the many plants and roots which God had prepared to remove the cause of diseases, to which men were subject by the nature of the climate--
  **default engine (d1061a7):**
    And there were some who died with fevers, which at some seasons of the year were very frequent in the land--but not so much so with fevers, because of the excellent qualities of the many plants and roots which God had prepared to remove the cause of diseases, to which men were subject by the nature of the climate--
### ether 1:43
  **v5-published:**
    And there will I bless thee and thy seed,
    and raise up unto me of thy seed, and of the seed of thy brother, and they who shall go with thee,
    a great nation.
    And there shall be none greater than the nation which I will raise up unto me of thy seed,
    upon all the face of the earth.
    And this I will do unto thee because of this long time which ye have cried unto me.
  **default engine (d1061a7):**
    And there will I bless thee and thy seed,
    and raise up unto me of thy seed, and of the seed of thy brother, and they who shall go with thee,
    a great nation.
    And there shall be none greater than the nation which I will raise up unto me
    of thy seed, upon all the face of the earth.
    And this I will do unto thee because of this long time which ye have cried unto me.
