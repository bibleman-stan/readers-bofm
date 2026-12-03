# Aside recall audit, Mosiah 18-21 (2026-12-03)

Asked by atu-method on Stan's Mosiah 21:36 reaction (*"'and king Limhi and his people,' feels like a
parenthetical; how good are we at spotting and classifying those, interjections, elaborations, etc?"*).
Calibration data, not a ruling; no rule changes from this.

**Method.** Two line-blind readers (a70 style) read all 126 verses of Mosiah 18-21 with every
punctuation mark removed, and marked each insertion that interrupts or is appended to its host clause,
typed as apposition, nonrestrictive relative or participle, disjunct or comment clause, vocative or
interjection, amplification, appended member, or other. Inputs and both readers' outputs:
[`aside-recall-2026-12-03/`](aside-recall-2026-12-03/). An insertion both readers mark (token spans
overlapping by half or more) is a gold aside. Compared with the simulation (`seam_sim.py`, engine at
6a4dddc, pair rule off) by [`5-machinery/scripts/aside_recall.py`](../5-machinery/scripts/aside_recall.py):
- **typed as an aside**: the engine has S-c, S-e or S-f at its opening (S-a too, for a relative or
  participle), or S-f at its far edge;
- **laid out**: the simulation's lines break at its opening or its far edge, for whatever reason.

**Calibration: passes.** Both readers mark 18:1 "who had fled from the servants of king Noah"
(must-find); neither marks 18:24 "whom he had ordained" (must-not).

**Agreement.** Reader A 110 insertions, reader B 99; both mark 94; they give the same type to 90 of
the 94. A alone marks 16 (11 of them a lone "behold"); B alone 5.

## Recall by type (the 94 gold asides)

| type | gold | typed as an aside | recall | laid out anyway |
|---|---|---|---|---|
| nonrestrictive relative or participle | 41 | 33 | 80% | 38 |
| amplification (yea, even) | 27 (+2 mixed) | 6 | 22% | 24 |
| appended member | 7 (+1 mixed) | 0 | 0% | 6 |
| disjunct or comment clause | 4 (+2 mixed) | 0 | 0% | 3 |
| apposition | 4 | 1 | 25% | 4 |
| vocative or interjection | 3 | 2 | 67% | 3 |
| other | 4 (+3 mixed) | 1 | 25% | 4 |
| **all** | **94** | **43** | **46%** | **85 (90%)** |

**Precision.** The engine has 20 aside seams (S-c, S-e, S-f) in the sample; 18 fall at an insertion
edge one of the readers marked (90%). The two that do not: 18:27 S-f before "according" (the w51
distributive absolute) and 21:25 S-f before "but".

## What this says

- **The lines mostly come out right without the engine knowing why.** 85 of 94 asides get a line edge,
  but only 43 because the engine recognized an aside; the rest break as an ordinary clause (S-a) or
  coordination (S-b) seam, or at the verse start. Weights and bars that should treat an aside as an
  aside (m98 resumption, class 1 (vii) closure, m105's S-f) never see the other 51.
- **No detector at all for three types:**
  - *appended or afterthought member*: 0 of 7. The engine sees an ordinary coordination (S-b):
    21:36 "and king Limhi and his people" (Stan's probe), "and from bondage", 19:19 "and also those
    that had tarried with them", 21:32 "and also many of his people", 21:16 "and flocks and herds";
  - *disjunct or comment clause*: 0 of 4. 18:10 "I say unto you" (no seam), 20:17 "I pray thee",
    18:8 "for thus were they called", 20:12 "so speedy was the flight of his people" (S-a only);
  - *absolute construction* (readers typed it nonrestrictive or other): 19:4 "he being a strong man and
    an enemy to the king", 18:5 "there being near the water a thicket …".
- **Amplification is not a seam type.** "yea" and "even" open new lines by ruling (a1, a2), and 24 of
  27 are laid out, but the engine types only 6 as asides: the rest reach it as S-a, S-b or a verse start.
  Ten have no seam at all, several of them verse-initial (no seam is needed there) and some not:
  19:20 "even unto death by fire", 21:12 "even the third time", 21:13 "even to the dust", 21:14 "even in
  the depths of humility", 21:22 "even until the time that …".
- **Participle asides on the subject or after the verb are the main relative-type miss** (8 of 41): 18:18
  "having authority from God", 18:4 "having received its name from the king", 20:13 "having received a
  wound", 21:23 "having been without the gates of the city with his guard".
- **Readers disagree mainly on a lone "behold"** (A marks it as an interjection 11 times, B never). That
  is the open question for the vocative/interjection type, not an engine gap.

## Every gold aside the engine does not type as one

- amplification | mosiah 18:16 | "yea and they were baptized in the waters of Mormon and were filled with the grace of God" | seams at its opening: ['S-b']
- amplification | mosiah 18:28 | "yea and to every needy naked soul" | seams at its opening: ['S-b']
- amplification | mosiah 18:30 | "yea by the waters of Mormon in the forest that was near the waters of Mormon" | seams at its opening: ['S-h']
- amplification | mosiah 18:4 | "or at seasons" | seams at its opening: ['S-b']
- amplification | mosiah 18:7 | "Yea all were gathered together that believed on his word to hear him" | seams at its opening: none
- amplification | mosiah 18:9 | "Yea and are willing to mourn with those that mourn" | seams at its opening: none
- amplification | mosiah 18:9 | "yea and comfort those that stand in need of comfort" | seams at its opening: none
- amplification | mosiah 19:15 | "even one half of all they possessed" | seams at its opening: ['S-a']
- amplification | mosiah 19:20 | "even unto death by fire" | seams at its opening: none
- amplification | mosiah 19:26 | "even one half of all they possessed" | seams at its opening: ['S-a']
- amplification | mosiah 19:7 | "yea they will destroy my people" | seams at its opening: ['S-a']
- amplification | mosiah 20:3 | "yea and also fearing that the people would slay them" | seams at its opening: ['S-a', 'S-d']
- amplification | mosiah 20:5 | "yea twenty and four of the daughters of the Lamanites they carried into the wilderness" | seams at its opening: none
- amplification | mosiah 20:7 | "yea even the king himself went before his people" | seams at its opening: ['S-a']
- amplification | mosiah 20:8 | "even all their preparations for war did he discover" | seams at its opening: ['S-a']
- amplification | mosiah 21:12 | "even the third time" | seams at its opening: none
- amplification | mosiah 21:13 | "even to the dust" | seams at its opening: none
- amplification | mosiah 21:14 | "even in the depths of humility" | seams at its opening: none
- amplification | mosiah 21:14 | "yea even all the day long did they cry unto their God" | seams at its opening: ['S-a']
- amplification | mosiah 21:22 | "even until the time that Ammon and his brethren came into the land" | seams at its opening: none
- amplification | mosiah 21:28 | "yea and Ammon also did rejoice" | seams at its opening: ['S-a', 'S-b']
- amplification|appended_member | mosiah 18:2 | "Yea concerning that which was to come and also concerning the resurrection of the dead and the redemption of the people which was to be brought to pass through the power and sufferings and death of Christ and his resurrection and ascension into heaven" | seams at its opening: none
- amplification|other | mosiah 21:9 | "the widow mourning for her husband the son and the daughter mourning for their father and the brothers for their brethren" | seams at its opening: ['S-b']
- appended_member | mosiah 18:25 | "and also as often as it was in their power to assemble themselves together" | seams at its opening: ['S-a']
- appended_member | mosiah 19:19 | "and also those that had tarried with them" | seams at its opening: ['S-b']
- appended_member | mosiah 21:16 | "and flocks and herds" | seams at its opening: ['S-b']
- appended_member | mosiah 21:30 | "And also that king Noah and his priests had caused the people to commit so many sins and iniquities against God" | seams at its opening: none
- appended_member | mosiah 21:32 | "and also many of his people" | seams at its opening: ['S-b']
- appended_member | mosiah 21:36 | "and from bondage" | seams at its opening: ['S-b']
- appended_member | mosiah 21:36 | "and king Limhi and his people" | seams at its opening: ['S-b']
- apposition | mosiah 18:17 | "or the church of Christ" | seams at its opening: ['S-b']
- apposition | mosiah 19:15 | "one half of their gold and their silver and all their precious things" | seams at its opening: ['S-b']
- apposition | mosiah 19:18 | "all save the king and his priests" | seams at its opening: ['S-b']
- disjunct_comment | mosiah 18:10 | "I say unto you" | seams at its opening: none
- disjunct_comment | mosiah 18:8 | "for thus were they called" | seams at its opening: ['S-a']
- disjunct_comment | mosiah 20:12 | "so speedy was the flight of his people" | seams at its opening: ['S-a']
- disjunct_comment | mosiah 20:17 | "I pray thee" | seams at its opening: ['S-a']
- disjunct_comment|other | mosiah 20:21 | "and all this because we would not hearken unto the words of the Lord and turn from our iniquities" | seams at its opening: ['S-b']
- nonrestrictive_relative | mosiah 18:18 | "having authority from God" | seams at its opening: none
- nonrestrictive_relative | mosiah 18:4 | "having received its name from the king" | seams at its opening: ['S-b']
- nonrestrictive_relative | mosiah 19:2 | "having been reduced" | seams at its opening: ['S-b']
- nonrestrictive_relative | mosiah 19:24 | "rejoicing because their wives and their children were not slain" | seams at its opening: ['S-b']
- nonrestrictive_relative | mosiah 19:4 | "he being a strong man and an enemy to the king" | seams at its opening: none
- nonrestrictive_relative | mosiah 20:12 | "having been wounded and left upon the ground" | seams at its opening: ['S-b']
- nonrestrictive_relative | mosiah 20:13 | "having received a wound" | seams at its opening: none
- nonrestrictive_relative | mosiah 21:23 | "having been without the gates of the city with his guard" | seams at its opening: none
- other | mosiah 18:15 | "only he did not bury himself again in the water" | seams at its opening: ['S-a']
- other | mosiah 18:5 | "there being near the water a thicket of small trees where he did hide himself in the daytime from the searches of the king" | seams at its opening: ['S-a']
- other | mosiah 21:25 | "previous to the coming of Ammon" | seams at its opening: none
- other|disjunct_comment | mosiah 21:18 | "as much as it was possible" | seams at its opening: none
- vocative_interjection | mosiah 19:7 | "Gideon" | seams at its opening: none

## One reader only

- A | mosiah 18:5 | nonrestrictive_relative | "where he did hide himself in the daytime from the searches of the king"
- A | mosiah 18:8 | vocative_interjection | "Behold"
- A | mosiah 18:30 | apposition | "the waters of Mormon the forest of Mormon"
- A | mosiah 18:32 | vocative_interjection | "behold"
- A | mosiah 19:2 | vocative_interjection | "behold"
- A | mosiah 19:6 | vocative_interjection | "behold"
- A | mosiah 20:4 | nonrestrictive_relative | "having tarried in the wilderness and having discovered the daughters of the Lamanites"
- A | mosiah 20:11 | other | "yet they were not half so numerous as the Lamanites"
- A | mosiah 20:13 | vocative_interjection | "Behold"
- A | mosiah 20:13 | vocative_interjection | "behold"
- A | mosiah 20:14 | vocative_interjection | "Behold"
- A | mosiah 20:19 | vocative_interjection | "behold"
- A | mosiah 20:19 | vocative_interjection | "behold"
- A | mosiah 20:19 | vocative_interjection | "behold"
- A | mosiah 20:20 | vocative_interjection | "behold"
- A | mosiah 21:23 | nonrestrictive_relative | "supposing them to be priests of Noah"
- B | mosiah 21:30 | appended_member | "and also for the departure of Alma and the people that went with him"
- B | mosiah 21:17 | appended_member | "more than there was of men"
- B | mosiah 19:16 | nonrestrictive_relative | "whose name was Limhi"
- B | mosiah 19:4 | nonrestrictive_relative | "whose name was Gideon"
- B | mosiah 18:2 | amplification | "Yea concerning that which was to come"
