# SEAM_ADV_MARK (an adverbial clause is no complement) - every read-aloud line it changes

**7 verses** (oral band); 1 of them in the w102 review set (frozen until w103, `5-machinery/scripts/w102-review-held.txt`).

SEAM_ADV_MARK (default off; atu-method 2026-12-04, on W102 AT-3 / Moroni 9:9): the bar "a verb is cut from the complement it takes after its object" no longer fires on a unit opened by an adverbial subordinator (after, before, when, while, until, since, if, though, because; "as" only with a subject of its own) - an adverbial clause is an S-a seam (l.25), never the verb's complement. The parse hung Moroni 9:9's "and after depriving them" on "taken" (its main clause lies in verse 10) and its "and" on "dear", so the bar's "coordinated" test missed it. Calibrated in-script: Moroni 9:9 unbarred; 2 Ne 6:14 "set himself again the second time / to recover them" (the bar's own anchor) stays barred. A first version also lifted 1 Ne 22:29 "speak further / as yet concerning these things" ("as yet" = so far) - narrowed: "as" counts only with a subject of its own. Silent band: 6 verses. Tool: `5-machinery/scripts/band_diff.py`.

## mosiah 2:30

before:

    For even at this time, my whole frame doth tremble exceedingly while attempting to speak unto you;
    but the Lord God doth support me,
    and hath suffered me that I should speak unto you, and hath commanded me that I should declare unto you this day, that my son Mosiah
    is a king and a ruler over you.

after:

    For even at this time, my whole frame doth tremble exceedingly
    while attempting to speak unto you;
    but the Lord God doth support me,
    and hath suffered me that I should speak unto you, and hath commanded me that I should declare unto you this day, that my son Mosiah
    is a king and a ruler over you.

## alma 7:5

before:

    And I trust, according to the Spirit of God which is in me, that I shall also have joy over you;
    nevertheless I do not desire that my joy over you should come by the cause of so much afflictions and sorrow which I have had
    for the brethren at Zarahemla,
    for behold, my joy cometh over them after wading through much affliction and sorrow.

after:

    And I trust, according to the Spirit of God which is in me, that I shall also have joy over you;
    nevertheless I do not desire that my joy over you should come by the cause of so much afflictions and sorrow which I have had
    for the brethren at Zarahemla,
    for behold, my joy cometh over them
    after wading through much affliction and sorrow.

## alma 51:30 (w102 review set: frozen until w103)

before:

    And it came to pass that he headed Amalickiah also, as he was marching forth with his numerous army
    that he might take possession of the land
    Bountiful, and also the land northward.

after:

    And it came to pass that he headed Amalickiah also,
    as he was marching forth with his numerous army that he might take possession of the land
    Bountiful, and also the land northward.

## alma 52:6

before:

    But he kept his men round about, as if making preparations for war;
    yea, and truly he was preparing to defend himself against them, by casting up walls round about
    and preparing places of resort.

after:

    But he kept his men round about,
    as if making preparations for war;
    yea, and truly he was preparing to defend himself against them, by casting up walls round about
    and preparing places of resort.

## helaman 7:11

before:

    And it came to pass that there were certain men passing by
    and saw Nephi as he was pouring out his soul unto God upon the tower;
    and they ran
    and told the people what they had seen,
    and the people came together in multitudes that they might know the cause of so great mourning for the wickedness of the people.

after:

    And it came to pass that there were certain men passing by
    and saw Nephi
    as he was pouring out his soul unto God upon the tower;
    and they ran
    and told the people what they had seen,
    and the people came together in multitudes that they might know the cause of so great mourning for the wickedness of the people.

## ether 8:12

before:

    And Jared said unto him:
    I will give her unto you, if ye will bring unto me the head of my father, the king.

after:

    And Jared said unto him:
    I will give her unto you,
    if ye will bring unto me the head of my father, the king.

## moroni 9:9

before:

    And notwithstanding this great abomination of the Lamanites, it doth not exceed that of our people in Moriantum.
    For behold, many of the daughters of the Lamanites have they taken prisoners; and after depriving them of that which was most dear
    and precious above all things, which is chastity and virtue--

after:

    And notwithstanding this great abomination of the Lamanites, it doth not exceed that of our people in Moriantum.
    For behold, many of the daughters of the Lamanites have they taken prisoners;
    and after depriving them of that which was most dear and precious above all things, which is chastity and virtue--

