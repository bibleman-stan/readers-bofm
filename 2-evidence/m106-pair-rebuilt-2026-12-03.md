# m106 pair rule rebuilt on the two-lens audit (atu-method eae275f) and m107 (a)

Simulation only, read-aloud band; words identical to `v5-published` (0 parity mismatches). The pair rule
is now a pass AFTER layout (`pair_join`): a break the simulation made is removed only when it is the seam
before the second member of a real pair, and no other line boundary moves (the displacement veto,
[ours]); a joined line past the forced length is not made. Default OFF (`SEAM_PAIR_N=0`) until the
re-audit; measured at N = 6 and 7, m107 guard on and off.

Structure (audit fixes 1-4): exactly two members in the whole coordination, counted from its root,
where a conjunct with its own subject starts a new clause (not a member); the second member has no
subject, expletive or orphan of its own; both the same part of speech; member words counted whole
(subject, auxiliary, copula, subordinator included); only at the seam before the second member's first
word. m101's xcomp exclusion dropped. m107 (a) (`SEAM_PAIR_A67=1`, default): no join when both verbs carry
an object, oblique or clausal complement, unless the first is a motion or posture verb (POS_MOTION).

Calibration asserted in the script (the pass refuses to run otherwise): joins 1 Ne 8:5 "and he came and
stood before me"; leaves exactly as laid out Mosiah 18:9, 18:16, 1 Ne 2:4, 1 Ne 22:14, 3 Ne 11:22,
3 Ne 15:17, 1 Ne 17:37. Anchor 18:16 "/ and were filled with the grace of God" holds.

| setting | book lines (from 25,482) | verses changed | Mosiah 18 lines |
|---|---|---|---|
| N=6, m107 guard on | 25,314 | 165 | 136 |
| N=6, guard off | 25,243 | 236 | 136 |
| N=7, guard on | 25,286 | 193 | 135 |
| N=7, guard off | 25,191 | 287 | 135 |

**Mosiah 18:23 does not join under m107 (a).** "observe the sabbath day" (object) and "keep it holy"
(object and complement) each carry their own complement, and "observe" is not a motion verb, so the
guard holds them apart at any N - the same class as 18:16. Stan's published line keeps them together,
so a must-join on 18:23 contradicts m107 (a) as worded; not asserted. With the guard off, no N both joins
18:23 (members 7 / 3 counted whole) and keeps 18:9 split (7 / 7).

**Mosiah 18:16 probe.** The break before "and were filled with the grace of God" scores 6: S-b, a member
with its own dependent (+1), the a67 tendency (+1). No join-default, tail weight (the -3 "bare" tail is
only for a member with nothing of its own) or other counterforce applies; the pair pass leaves it.

**18:25** still needs the a61 round 2 parse repair (gather / worship / assemble read as one series).

## Verses that change at N=6, guard on

```
## 1_nephi 1:6 (5 -> 3)
  - there came a pillar of fire
  - and dwelt upon a rock before him;
  - and he saw
  - and heard much; and because of the things which he saw and heard he did quake and tremble exceedingly.
  + there came a pillar of fire and dwelt upon a rock before him;
  + and he saw and heard much; and because of the things which he saw and heard he did quake and tremble exceedingly.
## 1_nephi 1:8 (5 -> 4)
  - and he thought he saw God sitting upon his throne, surrounded with numberless concourses of angels in the attitude of singing
  - and praising their God.
  + and he thought he saw God sitting upon his throne, surrounded with numberless concourses of angels in the attitude of singing and praising their God.
## 1_nephi 3:3 (3 -> 2)
  - For behold, Laban hath the record of the Jews
  - and also a genealogy of my forefathers,
  + For behold, Laban hath the record of the Jews and also a genealogy of my forefathers,
## 1_nephi 4:30 (4 -> 3)
  - and was about to flee from before me
  - and return to the city of Jerusalem.
  + and was about to flee from before me and return to the city of Jerusalem.
## 1_nephi 8:5 (4 -> 3)
  - and he came
  - and stood before me.
  + and he came and stood before me.
## 1_nephi 8:11 (4 -> 3)
  - And it came to pass that I did go forth
  - and partake of the fruit thereof;
  + And it came to pass that I did go forth and partake of the fruit thereof;
## 1_nephi 8:16 (2 -> 1)
  - And it came to pass that they did come unto me
  - and partake of the fruit also.
  + And it came to pass that they did come unto me and partake of the fruit also.
## 1_nephi 8:18 (3 -> 2)
  - but they would not come unto me
  - and partake of the fruit.
  + but they would not come unto me and partake of the fruit.
## 1_nephi 8:27 (6 -> 5)
  - and pointing their fingers towards those who had come at
  - and were partaking of the fruit.
  + and pointing their fingers towards those who had come at and were partaking of the fruit.
## 1_nephi 10:8 (6 -> 5)
  - Yea, even he should go forth
  - and cry in the wilderness:
  + Yea, even he should go forth and cry in the wilderness:
## 1_nephi 11:8 (8 -> 7)
  - And I looked
  - and beheld a tree;
  + And I looked and beheld a tree;
## 1_nephi 11:14 (5 -> 4)
  - and an angel came down
  - and stood before me;
  + and an angel came down and stood before me;
## 1_nephi 11:27 (10 -> 9)
  - And the Lamb of God went forth
  - and was baptized of him;
  + And the Lamb of God went forth and was baptized of him;
## 1_nephi 11:28 (5 -> 4)
  - And I beheld that he went forth ministering unto the people, in power
  - and great glory;
  + And I beheld that he went forth ministering unto the people, in power and great glory;
## 1_nephi 12:1 (6 -> 5)
  - And I looked
  - and beheld the land of promise;
  + And I looked and beheld the land of promise;
## 1_nephi 12:6 (4 -> 3)
  - and he came down
  - and showed himself unto them.
  + and he came down and showed himself unto them.
## 1_nephi 13:1 (4 -> 3)
  - And I looked
  - and beheld many nations and kingdoms.
  + And I looked and beheld many nations and kingdoms.
## 1_nephi 13:10 (3 -> 2)
  - And it came to pass that I looked
  - and beheld many waters;
  + And it came to pass that I looked and beheld many waters;
## 1_nephi 13:12 (5 -> 4)
  - and I beheld the Spirit of God, that it came down
  - and wrought upon the man;
  + and I beheld the Spirit of God, that it came down and wrought upon the man;
## 1_nephi 14:19 (3 -> 2)
  - And I looked
  - and beheld a man,
  + And I looked and beheld a man,
## 1_nephi 15:20 (7 -> 6)
  - And it came to pass that I did speak many words unto my brethren, that they were pacified
  - and did humble themselves before the Lord.
  + And it came to pass that I did speak many words unto my brethren, that they were pacified and did humble themselves before the Lord.
## 1_nephi 15:36 (6 -> 5)
  - and also from that tree of life, whose fruit is most precious
  - and most desirable above all other fruits;
  + and also from that tree of life, whose fruit is most precious and most desirable above all other fruits;
## 2_nephi 2:1 (4 -> 3)
  - And behold, in thy childhood thou hast suffered afflictions
  - and much sorrow, because of the rudeness of thy brethren.
  + And behold, in thy childhood thou hast suffered afflictions and much sorrow, because of the rudeness of thy brethren.
## 2_nephi 2:7 (4 -> 3)
  - to answer the ends of the law, unto all those who have a broken heart
  - and a contrite spirit;
  + to answer the ends of the law, unto all those who have a broken heart and a contrite spirit;
## 2_nephi 2:27 (6 -> 5)
  - And they are free to choose liberty
  - and eternal life, through the great Mediator of all men,
  + And they are free to choose liberty and eternal life, through the great Mediator of all men,
## 2_nephi 3:12 (8 -> 7)
  - unto the confounding of false doctrines
  - and laying down of contentions,
  + unto the confounding of false doctrines and laying down of contentions,
## 2_nephi 4:24 (4 -> 3)
  - and angels came down
  - and ministered unto me.
  + and angels came down and ministered unto me.
## 2_nephi 6:14 (7 -> 6)
  - wherefore, he will manifest himself unto them in power
  - and great glory, unto the destruction of their enemies, when that day cometh
  + wherefore, he will manifest himself unto them in power and great glory, unto the destruction of their enemies, when that day cometh
## 2_nephi 7:10 (4 -> 3)
  - that walketh in darkness
  - and hath no light?
  + that walketh in darkness and hath no light?
## 2_nephi 9:7 (5 -> 4)
  - And if so, this flesh must have laid down to rot
  - and to crumble to its mother earth,
  + And if so, this flesh must have laid down to rot and to crumble to its mother earth,
## 2_nephi 9:16 (9 -> 8)
  - and their torment is as a lake of fire and brimstone, whose flame ascendeth up forever
  - and ever and has no end.
  + and their torment is as a lake of fire and brimstone, whose flame ascendeth up forever and ever and has no end.
## 2_nephi 13:12 (4 -> 3)
  - O my people, they who lead thee cause thee to err
  - and destroy the way of thy paths.
  + O my people, they who lead thee cause thee to err and destroy the way of thy paths.
## 2_nephi 14:4 (3 -> 2)
  - and shall have purged the blood of Jerusalem from the midst thereof by the spirit of judgment
  - and by the spirit of burning.
  + and shall have purged the blood of Jerusalem from the midst thereof by the spirit of judgment and by the spirit of burning.
## 2_nephi 17:6 (5 -> 4)
  - Let us go up against Judah
  - and vex it,
  + Let us go up against Judah and vex it,
## 2_nephi 18:3 (5 -> 4)
  - and she conceived
  - and bare a son.
  + and she conceived and bare a son.
## 2_nephi 23:9 (4 -> 3)
  - Behold, the day of the Lord cometh, cruel both with wrath
  - and fierce anger,
  + Behold, the day of the Lord cometh, cruel both with wrath and fierce anger,
## 2_nephi 26:33 (8 -> 7)
  - and he inviteth them all to come unto him
  - and partake of his goodness;
  + and he inviteth them all to come unto him and partake of his goodness;
## 2_nephi 27:3 (10 -> 9)
  - and behold he is faint,
  + but he awaketh and behold he is faint,
## 2_nephi 29:11 (4 -> 3)
  - For I command all men, both in the east
  - and in the west,
  + For I command all men, both in the east and in the west,
## 2_nephi 33:11 (7 -> 6)
  - judge ye--for Christ will show unto you, with power
  - and great glory,
  + judge ye--for Christ will show unto you, with power and great glory,
## jacob 1:5 (2 -> 1)
  - For because of faith
  - and great anxiety, it truly had been made manifest unto us concerning our people, what things should happen unto them.
  + For because of faith and great anxiety, it truly had been made manifest unto us concerning our people, what things should happen unto them.
## jacob 2:13 (7 -> 6)
  - and wear stiff necks
  - and high heads because of the costliness of your apparel,
  + and wear stiff necks and high heads because of the costliness of your apparel,
## words_of_mormon 1:16 (6 -> 5)
  - and after there having been much contention
  - and many dissensions away unto the Lamanites,
  + and after there having been much contention and many dissensions away unto the Lamanites,
## mosiah 2:2 (3 -> 2)
  - for they had multiplied exceedingly
  - and waxed great in the land.
  + for they had multiplied exceedingly and waxed great in the land.
## mosiah 2:3 (2 -> 1)
  - And they also took of the firstlings of their flocks, that they might offer sacrifice
  - and burnt offerings according to the law of Moses;
  + And they also took of the firstlings of their flocks, that they might offer sacrifice and burnt offerings according to the law of Moses;
## mosiah 3:25 (6 -> 5)
  - into a state of misery
  - and endless torment, from whence they can no more return;
  + into a state of misery and endless torment, from whence they can no more return;
## mosiah 9:3 (5 -> 4)
  - but we were smitten with famine
  - and sore afflictions; for we were slow to remember the Lord our God.
  + but we were smitten with famine and sore afflictions; for we were slow to remember the Lord our God.
## mosiah 9:18 (8 -> 7)
  - and in one day and a night we did slay three thousand
  - and forty-three;
  + and in one day and a night we did slay three thousand and forty-three;
## mosiah 11:21 (5 -> 4)
  - And except they repent
  - and turn to the Lord their God,
  + And except they repent and turn to the Lord their God,
## mosiah 11:23 (5 -> 4)
  - And it shall come to pass that except this people repent
  - and turn unto the Lord their God,
  + And it shall come to pass that except this people repent and turn unto the Lord their God,
## mosiah 13:26 (3 -> 2)
  - the Lord would not have caused me to come forth
  - and to prophesy evil concerning this people.
  + the Lord would not have caused me to come forth and to prophesy evil concerning this people.
## mosiah 16:13 (3 -> 2)
  - And now, ought ye not to tremble
  - and repent of your sins,
  + And now, ought ye not to tremble and repent of your sins,
## mosiah 19:22 (5 -> 4)
  - And the men of Gideon told them of all that had happened to their wives
  - and their children;
  + And the men of Gideon told them of all that had happened to their wives and their children;
## mosiah 22:3 (4 -> 3)
  - Now it came to pass that Gideon went forth
  - and stood before the king,
  + Now it came to pass that Gideon went forth and stood before the king,
## mosiah 23:14 (3 -> 2)
  - except he be a man of God, walking in his ways
  - and keeping his commandments.
  + except he be a man of God, walking in his ways and keeping his commandments.
## mosiah 23:29 (4 -> 3)
  - And Alma and his brethren went forth
  - and delivered themselves up into their hands;
  + And Alma and his brethren went forth and delivered themselves up into their hands;
## mosiah 24:17 (4 -> 3)
  - and I will go with thee
  - and deliver this people out of bondage.
  + and I will go with thee and deliver this people out of bondage.
## mosiah 26:9 (4 -> 3)
  - yea, the people stood
  - and testified of their iniquity in abundance.
  + yea, the people stood and testified of their iniquity in abundance.
## alma 1:11 (2 -> 1)
  - And it came to pass that he stood before Alma
  - and pled for himself with much boldness.
  + And it came to pass that he stood before Alma and pled for himself with much boldness.
## alma 2:33 (3 -> 2)
  - until he slew
  - and drove them back.
  + until he slew and drove them back.
## alma 3:23 (4 -> 3)
  - and they went up
  - and slew many of the Lamanites,
  + and they went up and slew many of the Lamanites,
## alma 5:10 (5 -> 4)
  - What is the cause of their being loosed from the bands of death,
  - yea, and also the chains of hell?
  + What is the cause of their being loosed from the bands of death, yea, and also the chains of hell?
## alma 5:35 (3 -> 2)
  - Yea, come unto me
  - and bring forth works of righteousness,
  + Yea, come unto me and bring forth works of righteousness,
## alma 6:6 (3 -> 2)
  - and join in fasting
  - and mighty prayer in behalf of the welfare of the souls of those who knew not God.
  + and join in fasting and mighty prayer in behalf of the welfare of the souls of those who knew not God.
## alma 7:7 (4 -> 3)
  - --for behold, the time is not far distant that the Redeemer liveth
  - and cometh among his people.
  + --for behold, the time is not far distant that the Redeemer liveth and cometh among his people.
## alma 9:25 (5 -> 4)
  - declaring unto them that they must go forth
  - and cry mightily unto this people, saying:
  + declaring unto them that they must go forth and cry mightily unto this people, saying:
## alma 10:5 (6 -> 5)
  - but behold, I mistake, for I have seen much of his mysteries
  - and his marvelous power;
  + but behold, I mistake, for I have seen much of his mysteries and his marvelous power;
## alma 10:27 (3 -> 2)
  - by the unrighteousness of your lawyers
  - and your judges.
  + by the unrighteousness of your lawyers and your judges.
## alma 12:21 (5 -> 4)
  - God placed cherubim
  - and a flaming sword on the east of the garden of Eden,
  + God placed cherubim and a flaming sword on the east of the garden of Eden,
## alma 14:20 (10 -> 9)
  - And it came to pass that they departed
  - and went their ways,
  + And it came to pass that they departed and went their ways,
## alma 14:25 (7 -> 6)
  - and they rose
  - and stood upon their feet.
  + and they rose and stood upon their feet.
## alma 18:43 (8 -> 7)
  - as if he were dead for the space of two days
  - and two nights;
  + as if he were dead for the space of two days and two nights;
## alma 19:1 (3 -> 2)
  - And it came to pass that after two days
  - and two nights they were about to take his body
  + And it came to pass that after two days and two nights they were about to take his body
## alma 19:5 (10 -> 9)
  - for the space of two days
  - and two nights;
  + for the space of two days and two nights;
## alma 19:30 (6 -> 5)
  - she took the king, Lamoni, by the hand, and behold he arose
  - and stood upon his feet.
  + she took the king, Lamoni, by the hand, and behold he arose and stood upon his feet.
## alma 22:25 (3 -> 2)
  - But the king stood forth among them
  - and administered unto them.
  + But the king stood forth among them and administered unto them.
## alma 24:19 (7 -> 6)
  - And thus we see that, when these Lamanites were brought to believe
  - and to know the truth,
  + And thus we see that, when these Lamanites were brought to believe and to know the truth,
## alma 27:11 (3 -> 2)
  - And it came to pass that Ammon went
  - and inquired of the Lord,
  + And it came to pass that Ammon went and inquired of the Lord,
## alma 27:23 (4 -> 3)
  - and this their great fear came because of their sore repentance which they had, on account of their many murders
  - and their awful wickedness.
  + and this their great fear came because of their sore repentance which they had, on account of their many murders and their awful wickedness.
## alma 30:47 (7 -> 6)
  - by thy lying
  - and by thy flattering words;
  + by thy lying and by thy flattering words;
## alma 36:16 (2 -> 1)
  - And now, for three days
  - and for three nights was I racked, even with the pains of a damned soul.
  + And now, for three days and for three nights was I racked, even with the pains of a damned soul.
## alma 36:22 (6 -> 5)
  - surrounded with numberless concourses of angels, in the attitude of singing
  - and praising their God;
  + surrounded with numberless concourses of angels, in the attitude of singing and praising their God;
## alma 37:30 (4 -> 3)
  - and thus the judgments of God did come upon these workers of darkness
  - and secret combinations.
  + and thus the judgments of God did come upon these workers of darkness and secret combinations.
## alma 40:6 (2 -> 1)
  - Now there must needs be a space betwixt the time of death
  - and the time of the resurrection.
  + Now there must needs be a space betwixt the time of death and the time of the resurrection.
## alma 42:4 (4 -> 3)
  - a time to repent
  - and serve God.
  + a time to repent and serve God.
## alma 43:19 (5 -> 4)
  - that the people of Nephi, or that Moroni, had prepared his people with breastplates
  - and with arm-shields,
  + that the people of Nephi, or that Moroni, had prepared his people with breastplates and with arm-shields,
## alma 43:24 (6 -> 5)
  - And those messengers went
  - and delivered the message unto Moroni.
  + And those messengers went and delivered the message unto Moroni.
## alma 43:48 (7 -> 6)
  - they were about to shrink
  - and flee from them.
  + they were about to shrink and flee from them.
## alma 47:3 (4 -> 3)
  - and commanded him that he should go forth
  - and compel them to arms.
  + and commanded him that he should go forth and compel them to arms.
## alma 51:36 (3 -> 2)
  - lest the Lamanites had awakened
  - and should come upon them.
  + lest the Lamanites had awakened and should come upon them.
## alma 52:31 (7 -> 6)
  - all of whom were fresh
  - and full of strength;
  + all of whom were fresh and full of strength;
## alma 53:3 (4 -> 3)
  - And it came to pass that after the Lamanites had finished burying their dead
  - and also the dead of the Nephites,
  + And it came to pass that after the Lamanites had finished burying their dead and also the dead of the Nephites,
## alma 57:17 (6 -> 5)
  - For behold, Ammoron had sent to their support a new supply of provisions
  - and also a numerous army of men.
  + For behold, Ammoron had sent to their support a new supply of provisions and also a numerous army of men.
## alma 57:33 (5 -> 4)
  - and the remainder of them broke through
  - and fled from us.
  + and the remainder of them broke through and fled from us.
## alma 58:2 (2 -> 1)
  - And they were so much more numerous than was our army that we durst not go forth
  - and attack them in their strongholds.
  + And they were so much more numerous than was our army that we durst not go forth and attack them in their strongholds.
## alma 58:3 (5 -> 4)
  - that we might receive more strength from the land of Zarahemla
  - and also a new supply of provisions.
  + that we might receive more strength from the land of Zarahemla and also a new supply of provisions.
## alma 58:32 (2 -> 1)
  - But behold, our armies are small to maintain so great a number of cities
  - and so great possessions.
  + But behold, our armies are small to maintain so great a number of cities and so great possessions.
## alma 59:1 (5 -> 4)
  - Now it came to pass in the thirtieth year of the reign of the judges over the people of Nephi, after Moroni had received
  - and had read Helaman's epistle,
  + Now it came to pass in the thirtieth year of the reign of the judges over the people of Nephi, after Moroni had received and had read Helaman's epistle,
## alma 59:8 (3 -> 2)
  - and they came
  - even and joined the army of Moroni.
  + and they came even and joined the army of Moroni.
## alma 60:23 (6 -> 5)
  - while ye sit still
  - and behold these things?
  + while ye sit still and behold these things?
## alma 60:29 (7 -> 6)
  - that except ye do bestir yourselves in the defence of your country
  - and your little ones,
  + that except ye do bestir yourselves in the defence of your country and your little ones,
## alma 60:32 (5 -> 4)
  - while your iniquity is for the cause of your love of glory
  - and the vain things of the world?
  + while your iniquity is for the cause of your love of glory and the vain things of the world?
## helaman 1:16 (6 -> 5)
  - could stand against the Nephites, with his strength
  - and also with his great wisdom,
  + could stand against the Nephites, with his strength and also with his great wisdom,
## helaman 2:10 (2 -> 1)
  - And it came to pass that Helaman did send forth to take this band of robbers
  - and secret murderers, that they might be executed according to the law.
  + And it came to pass that Helaman did send forth to take this band of robbers and secret murderers, that they might be executed according to the law.
## helaman 3:32 (4 -> 2)
  - And it came to pass that there was peace
  - and exceedingly great joy in the remainder of the forty and ninth year;
  - yea, and also there was continual peace
  - and great joy in the fiftieth year of the reign of the judges.
  + And it came to pass that there was peace and exceedingly great joy in the remainder of the forty and ninth year;
  + yea, and also there was continual peace and great joy in the fiftieth year of the reign of the judges.
## helaman 4:23 (4 -> 3)
  - and they began to disbelieve in the spirit of prophecy
  - and in the spirit of revelation;
  + and they began to disbelieve in the spirit of prophecy and in the spirit of revelation;
## helaman 5:44 (7 -> 6)
  - and they were filled with that joy which is unspeakable
  - and full of glory.
  + and they were filled with that joy which is unspeakable and full of glory.
## helaman 5:48 (7 -> 6)
  - and angels came down out of heaven
  - and ministered unto them.
  + and angels came down out of heaven and ministered unto them.
## helaman 5:49 (4 -> 3)
  - And there were about three hundred souls who saw
  - and heard these things;
  + And there were about three hundred souls who saw and heard these things;
## helaman 6:9 (4 -> 3)
  - and of all manner of precious metals, both in the land south
  - and in the land north.
  + and of all manner of precious metals, both in the land south and in the land north.
## helaman 7:19 (3 -> 2)
  - except ye will repent, behold, he shall scatter you forth that ye shall become meat for dogs
  - and wild beasts.
  + except ye will repent, behold, he shall scatter you forth that ye shall become meat for dogs and wild beasts.
## helaman 9:9 (6 -> 5)
  - and that the murderers had been taken
  - and were cast into prison.
  + and that the murderers had been taken and were cast into prison.
## helaman 11:9 (4 -> 3)
  - And it came to pass that when Nephi saw that the people had repented
  - and did humble themselves in sackcloth,
  + And it came to pass that when Nephi saw that the people had repented and did humble themselves in sackcloth,
## helaman 11:31 (3 -> 2)
  - because of the exceeding greatness of the numbers of those robbers who infested the mountains
  - and the wilderness.
  + because of the exceeding greatness of the numbers of those robbers who infested the mountains and the wilderness.
## helaman 12:24 (3 -> 2)
  - And may God grant, in his great fulness, that men might be brought unto repentance
  - and good works,
  + And may God grant, in his great fulness, that men might be brought unto repentance and good works,
## helaman 14:16 (5 -> 4)
  - from the presence of the Lord, are considered as dead, both as to things temporal
  - and to things spiritual.
  + from the presence of the Lord, are considered as dead, both as to things temporal and to things spiritual.
## helaman 16:1 (7 -> 6)
  - and when they had come forth
  - and found him
  + and when they had come forth and found him
## helaman 16:5 (6 -> 5)
  - for they came repenting
  - and confessing their sins.
  + for they came repenting and confessing their sins.
## helaman 16:7 (6 -> 5)
  - yea, even unto his own country, and began to preach
  - and to prophesy among his own people.
  + yea, even unto his own country, and began to preach and to prophesy among his own people.
## helaman 16:15 (5 -> 4)
  - and began to depend upon their own strength
  - and upon their own wisdom, saying:
  + and began to depend upon their own strength and upon their own wisdom, saying:
## 3_nephi 1:11 (4 -> 3)
  - And it came to pass that he went out
  - and bowed himself down upon the earth,
  + And it came to pass that he went out and bowed himself down upon the earth,
## 3_nephi 1:29 (6 -> 5)
  - and were led away by some who were Zoramites, by their lyings
  - and their flattering words,
  + and were led away by some who were Zoramites, by their lyings and their flattering words,
## 3_nephi 2:2 (7 -> 6)
  - to lead away
  - and deceive the hearts of the people;
  + to lead away and deceive the hearts of the people;
## 3_nephi 2:17 (5 -> 4)
  - that they did drive them back out of their lands into the mountains
  - and into their secret places.
  + that they did drive them back out of their lands into the mountains and into their secret places.
## 3_nephi 3:3 (7 -> 6)
  - and do await with great anxiety for the word--Go down upon the Nephites
  - and destroy them.
  + and do await with great anxiety for the word--Go down upon the Nephites and destroy them.
## 3_nephi 3:23 (4 -> 3)
  - yea, to the line which was between the land Bountiful
  - and the land Desolation.
  + yea, to the line which was between the land Bountiful and the land Desolation.
## 3_nephi 4:4 (9 -> 8)
  - Therefore, there was no chance for the robbers to plunder
  - and to obtain food,
  + Therefore, there was no chance for the robbers to plunder and to obtain food,
## 3_nephi 4:22 (3 -> 2)
  - from their design, because of the great destruction which came upon them by night
  - and by day.
  + from their design, because of the great destruction which came upon them by night and by day.
## 3_nephi 4:29 (4 -> 3)
  - that they may cause to be felled to the earth all who shall seek to slay them because of power
  - and secret combinations,
  + that they may cause to be felled to the earth all who shall seek to slay them because of power and secret combinations,
## 3_nephi 7:19 (4 -> 3)
  - And in the name of Jesus did he cast out devils
  - and unclean spirits;
  + And in the name of Jesus did he cast out devils and unclean spirits;
## 3_nephi 9:19 (3 -> 2)
  - yea, your sacrifices and your burnt offerings shall be done away, for I will accept none of your sacrifices
  - and your burnt offerings.
  + yea, your sacrifices and your burnt offerings shall be done away, for I will accept none of your sacrifices and your burnt offerings.
## 3_nephi 9:20 (9 -> 7)
  - a broken heart
  - and a contrite spirit.
  - And whoso cometh unto me with a broken heart
  - and a contrite spirit,
  + a broken heart and a contrite spirit.
  + And whoso cometh unto me with a broken heart and a contrite spirit,
## 3_nephi 11:8 (10 -> 9)
  - and he came down
  - and stood in the midst of them;
  + and he came down and stood in the midst of them;
## 3_nephi 11:11 (5 -> 4)
  - And behold, I am the light
  - and the life of the world;
  + And behold, I am the light and the life of the world;
## 3_nephi 11:16 (3 -> 2)
  - And when they had all gone forth
  - and had witnessed for themselves,
  + And when they had all gone forth and had witnessed for themselves,
## 3_nephi 11:20 (3 -> 2)
  - And he arose
  - and stood before him.
  + And he arose and stood before him.
## 3_nephi 11:23 (5 -> 4)
  - --Behold, ye shall go down
  - and stand in the water,
  + --Behold, ye shall go down and stand in the water,
## 3_nephi 11:32 (7 -> 6)
  - and I bear record that the Father commandeth all men, everywhere, to repent
  - and believe in me.
  + and I bear record that the Father commandeth all men, everywhere, to repent and believe in me.
## 3_nephi 12:19 (6 -> 5)
  - and come unto me with a broken heart
  - and a contrite spirit.
  + and come unto me with a broken heart and a contrite spirit.
## 3_nephi 17:10 (6 -> 5)
  - And they did all, both they who had been healed
  - and they who were whole,
  + And they did all, both they who had been healed and they who were whole,
## 3_nephi 17:17 (4 -> 3)
  - neither can the hearts of men conceive so great and marvelous things as we both saw
  - and heard Jesus speak;
  + neither can the hearts of men conceive so great and marvelous things as we both saw and heard Jesus speak;
## 3_nephi 17:24 (8 -> 7)
  - and they came down
  - and encircled those little ones about,
  + and they came down and encircled those little ones about,
## 3_nephi 18:5 (7 -> 6)
  - and give it unto the people of my church, unto all those who shall believe
  - and be baptized in my name.
  + and give it unto the people of my church, unto all those who shall believe and be baptized in my name.
## 3_nephi 18:9 (6 -> 5)
  - and did drink of it
  - and were filled;
  + and did drink of it and were filled;
## 3_nephi 18:11 (6 -> 5)
  - And this shall ye always do to those who repent
  - and are baptized in my name;
  + And this shall ye always do to those who repent and are baptized in my name;
## 3_nephi 18:22 (5 -> 4)
  - but suffer them that they may come unto you
  - and forbid them not;
  + but suffer them that they may come unto you and forbid them not;
## 3_nephi 18:29 (6 -> 5)
  - therefore if ye know that a man is unworthy to eat
  - and drink of my flesh and blood
  + therefore if ye know that a man is unworthy to eat and drink of my flesh and blood
## 3_nephi 19:7 (3 -> 2)
  - And it came to pass that they arose
  - and ministered unto the people.
  + And it came to pass that they arose and ministered unto the people.
## 3_nephi 20:2 (3 -> 2)
  - And they arose up
  - and stood upon their feet.
  + And they arose up and stood upon their feet.
## 3_nephi 22:6 (4 -> 3)
  - For the Lord hath called thee as a woman forsaken
  - and grieved in spirit,
  + For the Lord hath called thee as a woman forsaken and grieved in spirit,
## 3_nephi 25:6 (4 -> 3)
  - lest I come
  - and smite the earth with a curse.
  + lest I come and smite the earth with a curse.
## 3_nephi 26:16 (5 -> 4)
  - and they both saw
  - and heard these children;
  + and they both saw and heard these children;
## 4_nephi 1:34 (8 -> 7)
  - Nevertheless, the people did harden their hearts, for they were led by many priests
  - and false prophets
  + Nevertheless, the people did harden their hearts, for they were led by many priests and false prophets
## mormon 1:15 (4 -> 3)
  - And I, being fifteen years of age
  - and being somewhat of a sober mind,
  + And I, being fifteen years of age and being somewhat of a sober mind,
## ether 2:2 (3 -> 2)
  - And they did also lay snares
  - and catch fowls of the air;
  + And they did also lay snares and catch fowls of the air;
## ether 4:15 (6 -> 5)
  - yea, when ye shall call upon the Father in my name, with a broken heart
  - and a contrite spirit,
  + yea, when ye shall call upon the Father in my name, with a broken heart and a contrite spirit,
## ether 8:9 (7 -> 6)
  - Behold, is there not an account concerning them of old, that they by their secret plans did obtain kingdoms
  - and great glory?
  + Behold, is there not an account concerning them of old, that they by their secret plans did obtain kingdoms and great glory?
## ether 11:13 (4 -> 3)
  - and the prophets mourned
  - and withdrew from among the people.
  + and the prophets mourned and withdrew from among the people.
## ether 13:9 (4 -> 3)
  - And there shall be a new heaven
  - and a new earth;
  + And there shall be a new heaven and a new earth;
## ether 13:16 (4 -> 3)
  - having studied, himself, in all the arts of war
  - and all the cunning of the world,
  + having studied, himself, in all the arts of war and all the cunning of the world,
## moroni 6:2 (4 -> 3)
  - save they came forth with a broken heart
  - and a contrite spirit,
  + save they came forth with a broken heart and a contrite spirit,
## moroni 6:8 (3 -> 2)
  - But as oft as they repented
  - and sought forgiveness,
  + But as oft as they repented and sought forgiveness,
## moroni 7:41 (6 -> 5)
  - Behold I say unto you that ye shall have hope through the atonement of Christ
  - and the power of his resurrection,
  + Behold I say unto you that ye shall have hope through the atonement of Christ and the power of his resurrection,
## moroni 8:20 (3 -> 2)
  - and setteth at naught the atonement of him
  - and the power of his redemption.
  + and setteth at naught the atonement of him and the power of his redemption.
## moroni 9:22 (7 -> 6)
  - except they repent
  - and return unto him.
  + except they repent and return unto him.
verses changed: 165
```

## Round 3, on the second two-lens audit (atu-method eee01f6)

Built: (1) line = pair - the host line holds the first member (after at most a coordinator, discourse
word, adverb, subordinator or "And it came to pass") and the moved line the coordinator and the second
member, with nothing after it but a phrase with no verb; never a join onto an already joined line;
(2) adjacency - the first member's words end directly before the second's coordinator; (3) no subject,
clausal subject or expletive anywhere in the second member; (4) a second member opened by "and also" or
"yea" stays apart; (5) no join when the first member is "do", or when the pair hangs as xcomp / ccomp
under a verb that is itself a conjunct or has one; (6) "lay" with an object is not posture.
Calibration added: 2 Ne 27:3, 3 Ne 18:9 and Alma 5:10 left exactly as laid out; 1 Ne 1:6 never forms
"and he saw and heard much; and because of … he did quake" (its other pair, "there came a pillar of fire
and dwelt upon a rock before him", may join: a motion verb, the line is the pair).

N=6, m107 guard on: 25,482 -> 25,426, **56 verses**; 0 parity mismatches; every anchor and must-not as
before (18:25 still waits on a61). Two joins are m108 cases waiting on Stan (not built either way):
Hel 9:9 "had been taken and were cast into prison" (a bare first verb, then the result) and Alma 1:11
"stood before Alma and pled for himself" (a motion verb with its own complement). Default stays OFF.

```
## 1_nephi 1:6 (5 -> 4)
  - there came a pillar of fire
  - and dwelt upon a rock before him;
  + there came a pillar of fire and dwelt upon a rock before him;
## 1_nephi 8:5 (4 -> 3)
  - and he came
  - and stood before me.
  + and he came and stood before me.
## 1_nephi 8:11 (4 -> 3)
  - And it came to pass that I did go forth
  - and partake of the fruit thereof;
  + And it came to pass that I did go forth and partake of the fruit thereof;
## 1_nephi 8:16 (2 -> 1)
  - And it came to pass that they did come unto me
  - and partake of the fruit also.
  + And it came to pass that they did come unto me and partake of the fruit also.
## 1_nephi 8:18 (3 -> 2)
  - but they would not come unto me
  - and partake of the fruit.
  + but they would not come unto me and partake of the fruit.
## 1_nephi 10:8 (6 -> 5)
  - Yea, even he should go forth
  - and cry in the wilderness:
  + Yea, even he should go forth and cry in the wilderness:
## 1_nephi 11:8 (8 -> 7)
  - And I looked
  - and beheld a tree;
  + And I looked and beheld a tree;
## 1_nephi 11:14 (5 -> 4)
  - and an angel came down
  - and stood before me;
  + and an angel came down and stood before me;
## 1_nephi 11:27 (10 -> 9)
  - And the Lamb of God went forth
  - and was baptized of him;
  + And the Lamb of God went forth and was baptized of him;
## 1_nephi 12:1 (6 -> 5)
  - And I looked
  - and beheld the land of promise;
  + And I looked and beheld the land of promise;
## 1_nephi 12:6 (4 -> 3)
  - and he came down
  - and showed himself unto them.
  + and he came down and showed himself unto them.
## 1_nephi 13:1 (4 -> 3)
  - And I looked
  - and beheld many nations and kingdoms.
  + And I looked and beheld many nations and kingdoms.
## 1_nephi 13:10 (3 -> 2)
  - And it came to pass that I looked
  - and beheld many waters;
  + And it came to pass that I looked and beheld many waters;
## 1_nephi 14:19 (3 -> 2)
  - And I looked
  - and beheld a man,
  + And I looked and beheld a man,
## 2_nephi 4:24 (4 -> 3)
  - and angels came down
  - and ministered unto me.
  + and angels came down and ministered unto me.
## 2_nephi 7:10 (4 -> 3)
  - that walketh in darkness
  - and hath no light?
  + that walketh in darkness and hath no light?
## 2_nephi 18:3 (5 -> 4)
  - and she conceived
  - and bare a son.
  + and she conceived and bare a son.
## mosiah 2:2 (3 -> 2)
  - for they had multiplied exceedingly
  - and waxed great in the land.
  + for they had multiplied exceedingly and waxed great in the land.
## mosiah 11:21 (5 -> 4)
  - And except they repent
  - and turn to the Lord their God,
  + And except they repent and turn to the Lord their God,
## mosiah 22:3 (4 -> 3)
  - Now it came to pass that Gideon went forth
  - and stood before the king,
  + Now it came to pass that Gideon went forth and stood before the king,
## mosiah 23:29 (4 -> 3)
  - And Alma and his brethren went forth
  - and delivered themselves up into their hands;
  + And Alma and his brethren went forth and delivered themselves up into their hands;
## mosiah 24:17 (4 -> 3)
  - and I will go with thee
  - and deliver this people out of bondage.
  + and I will go with thee and deliver this people out of bondage.
## mosiah 26:9 (4 -> 3)
  - yea, the people stood
  - and testified of their iniquity in abundance.
  + yea, the people stood and testified of their iniquity in abundance.
## alma 1:11 (2 -> 1)
  - And it came to pass that he stood before Alma
  - and pled for himself with much boldness.
  + And it came to pass that he stood before Alma and pled for himself with much boldness.
## alma 2:33 (3 -> 2)
  - until he slew
  - and drove them back.
  + until he slew and drove them back.
## alma 3:23 (4 -> 3)
  - and they went up
  - and slew many of the Lamanites,
  + and they went up and slew many of the Lamanites,
## alma 5:35 (3 -> 2)
  - Yea, come unto me
  - and bring forth works of righteousness,
  + Yea, come unto me and bring forth works of righteousness,
## alma 14:20 (10 -> 9)
  - And it came to pass that they departed
  - and went their ways,
  + And it came to pass that they departed and went their ways,
## alma 14:25 (7 -> 6)
  - and they rose
  - and stood upon their feet.
  + and they rose and stood upon their feet.
## alma 22:25 (3 -> 2)
  - But the king stood forth among them
  - and administered unto them.
  + But the king stood forth among them and administered unto them.
## alma 27:11 (3 -> 2)
  - And it came to pass that Ammon went
  - and inquired of the Lord,
  + And it came to pass that Ammon went and inquired of the Lord,
## alma 30:47 (7 -> 6)
  - by thy lying
  - and by thy flattering words;
  + by thy lying and by thy flattering words;
## alma 43:24 (6 -> 5)
  - And those messengers went
  - and delivered the message unto Moroni.
  + And those messengers went and delivered the message unto Moroni.
## alma 51:36 (3 -> 2)
  - lest the Lamanites had awakened
  - and should come upon them.
  + lest the Lamanites had awakened and should come upon them.
## alma 52:31 (7 -> 6)
  - all of whom were fresh
  - and full of strength;
  + all of whom were fresh and full of strength;
## alma 57:33 (5 -> 4)
  - and the remainder of them broke through
  - and fled from us.
  + and the remainder of them broke through and fled from us.
## alma 60:23 (6 -> 5)
  - while ye sit still
  - and behold these things?
  + while ye sit still and behold these things?
## helaman 5:48 (7 -> 6)
  - and angels came down out of heaven
  - and ministered unto them.
  + and angels came down out of heaven and ministered unto them.
## helaman 9:9 (6 -> 5)
  - and that the murderers had been taken
  - and were cast into prison.
  + and that the murderers had been taken and were cast into prison.
## helaman 16:1 (7 -> 6)
  - and when they had come forth
  - and found him
  + and when they had come forth and found him
## 3_nephi 1:11 (4 -> 3)
  - And it came to pass that he went out
  - and bowed himself down upon the earth,
  + And it came to pass that he went out and bowed himself down upon the earth,
## 3_nephi 2:2 (7 -> 6)
  - to lead away
  - and deceive the hearts of the people;
  + to lead away and deceive the hearts of the people;
## 3_nephi 9:20 (9 -> 8)
  - a broken heart
  - and a contrite spirit.
  + a broken heart and a contrite spirit.
## 3_nephi 11:8 (10 -> 9)
  - and he came down
  - and stood in the midst of them;
  + and he came down and stood in the midst of them;
## 3_nephi 11:11 (5 -> 4)
  - And behold, I am the light
  - and the life of the world;
  + And behold, I am the light and the life of the world;
## 3_nephi 11:16 (3 -> 2)
  - And when they had all gone forth
  - and had witnessed for themselves,
  + And when they had all gone forth and had witnessed for themselves,
## 3_nephi 11:20 (3 -> 2)
  - And he arose
  - and stood before him.
  + And he arose and stood before him.
## 3_nephi 11:23 (5 -> 4)
  - --Behold, ye shall go down
  - and stand in the water,
  + --Behold, ye shall go down and stand in the water,
## 3_nephi 17:24 (8 -> 7)
  - and they came down
  - and encircled those little ones about,
  + and they came down and encircled those little ones about,
## 3_nephi 19:7 (3 -> 2)
  - And it came to pass that they arose
  - and ministered unto the people.
  + And it came to pass that they arose and ministered unto the people.
## 3_nephi 20:2 (3 -> 2)
  - And they arose up
  - and stood upon their feet.
  + And they arose up and stood upon their feet.
## 3_nephi 25:6 (4 -> 3)
  - lest I come
  - and smite the earth with a curse.
  + lest I come and smite the earth with a curse.
## 3_nephi 26:16 (5 -> 4)
  - and they both saw
  - and heard these children;
  + and they both saw and heard these children;
## ether 11:13 (4 -> 3)
  - and the prophets mourned
  - and withdrew from among the people.
  + and the prophets mourned and withdrew from among the people.
## moroni 6:8 (3 -> 2)
  - But as oft as they repented
  - and sought forgiveness,
  + But as oft as they repented and sought forgiveness,
## moroni 9:22 (7 -> 6)
  - except they repent
  - and return unto him.
  + except they repent and return unto him.
verses changed: 56
```

## Round 4, on the third audit (atu-method 8e74ea9: atomicity pass, over-merge fail on hidden series)

Built: a join is refused when the line after the second member opens with a coordinator and a verb
(past at most an adverb) with no subject of its own, wherever the parse hung it - a third member of a
series the parse split. Calibration asserts the four as left as laid out: Mosiah 22:3 "went forth and
stood before the king, / and said unto him"; Alma 3:23; 3 Ne 1:11; Alma 14:20. Exactly those four joins
go; nothing else changes: N=6, guard on, 25,482 -> 25,430, **52 verses**, 0 parity mismatches. N=0
output unchanged. Usage now prints before the pipeline imports (no PYTHONPATH needed). Not built: the
optional under-join count (Mosiah 18:14, 1 Ne 11:27). Default stays OFF.
