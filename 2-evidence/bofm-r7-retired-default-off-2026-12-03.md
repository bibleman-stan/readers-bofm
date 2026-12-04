# WITHDRAWN - BOFM-R7's motion-verb form: default off, measured (2026-12-03)

**Withdrawn the same day by atu-method.** The code is not BOFM-R7 as a rule; it is a21's interim detector for a trailing infinitival purpose clause, and a21's join-default (step 3, l.80) still joins these. Turning it off splits exactly what a21 joins, which matches Skousen's join at Mosiah 18:7 ("at the place of Mormon, to hear the words of Alma"). **Correction (2026-12-03, atu-wiki's w77 audit):** at 18:32 Skousen *splits* ("assembling themselves together / to hear the word of the Lord", his derived file) - it is Stan's 18:32 line that joins (the m122 anchor). `SEAM_R7INF` is back to 1. This diff is not shipped and will not be. Kept as the record of the measurement.

**Why.** Stan asked whether BOFM-R7 is still a rule or now a tendency, and noted that it isn't grounded. atu-method ruled from the canon:
- The motion-verb form is **retired**: framework §2 size l.154, "BOFM-R7 folds into one purpose keep-reason … Its motion-verb list and its 'MUST split' retire"; w57 (d), w67 (a).
- Its successor, the any-verb purpose keep-reason, **counts only once its detector is scored on gold** (l.153). C5 (m112) is that clearance.
- So `SEAM_R7INF` now defaults to 0. The code stays behind the flag for measurement only.

**Not shipped.** The published edition is unchanged. The diff goes to atu-method's two-lens audit, then to Stan, then ships.

**Result against the shipped edition: 53 verses change**, nearly all by gaining a break (1 pure removal, 52 moves or adds).

**Against Skousen** (counts only; his lines stay local): 52 verses compared, 1 skipped; of the 56 breaks changed, 26 move toward him and 30 away; 22 verses net toward, 30 net away. This is **expected and stays visible**: Skousen joins most of these trailing purpose phrases (atu-method names Mosiah 18:7 and 18:32). Under step 3, with no counted keep-reason, the S-a break is taken ("when activation is in doubt, take the break"). C5 is what lets the purpose keep-reason count again.

## The diff

### 1 nephi 5:6

before:
    And after this manner of language did my father, Lehi,
    comfort my mother, Sariah, concerning us,
    while we journeyed in the wilderness up to the land of Jerusalem, to obtain the record of the Jews.

after:
    And after this manner of language did my father, Lehi,
    comfort my mother, Sariah, concerning us,
    while we journeyed in the wilderness up to the land of Jerusalem,
    to obtain the record of the Jews.

### 1 nephi 10:7

before:
    And he spake also concerning a prophet who should come before the Messiah, to prepare the way of the Lord--

after:
    And he spake also concerning a prophet who should come before the Messiah,
    to prepare the way of the Lord--

### 1 nephi 11:28

before:
    And I beheld that he went forth ministering unto the people, in power
    and great glory;
    and the multitudes were gathered together to hear him;
    and I beheld that they cast him out from among them.

after:
    And I beheld that he went forth ministering unto the people, in power
    and great glory;
    and the multitudes were gathered together
    to hear him;
    and I beheld that they cast him out from among them.

### 1 nephi 11:35

before:
    And the multitude of the earth was gathered together;
    and I beheld that they were in a large and spacious building, like unto the building which my father saw.
    And the angel of the Lord spake unto me again, saying:
    Behold the world and the wisdom thereof;
    yea, behold the house of Israel hath gathered together to fight against the twelve apostles of the Lamb.

after:
    And the multitude of the earth was gathered together;
    and I beheld that they were in a large and spacious building, like unto the building which my father saw.
    And the angel of the Lord spake unto me again, saying:
    Behold the world and the wisdom thereof;
    yea, behold the house of Israel hath gathered together
    to fight against the twelve apostles of the Lamb.

### 1 nephi 12:2

before:
    And it came to pass that I beheld multitudes gathered together to battle, one against the other;
    and I beheld wars,
    and rumors of wars,
    and great slaughters with the sword among my people.

after:
    And it came to pass that I beheld multitudes gathered together
    to battle, one against the other;
    and I beheld wars,
    and rumors of wars,
    and great slaughters with the sword among my people.

### 1 nephi 13:17

before:
    And I beheld that their mother Gentiles were gathered together upon the waters, and upon the land also, to battle against them.

after:
    And I beheld that their mother Gentiles were gathered together upon the waters, and upon the land also,
    to battle against them.

### 1 nephi 16:18

before:
    And it came to pass that as I, Nephi, went forth to slay food,
    behold, I did break my bow, which was made of fine steel;
    and after I did break my bow,
    behold, my brethren were angry with me because of the loss of my bow,
    for we did obtain no food.

after:
    And it came to pass that as I, Nephi, went forth
    to slay food,
    behold, I did break my bow, which was made of fine steel;
    and after I did break my bow,
    behold, my brethren were angry with me because of the loss of my bow,
    for we did obtain no food.

### 1 nephi 17:48

before:
    And now it came to pass that when I had spoken these words
    they were angry with me, and were desirous to throw me into the depths of the sea;
    and as they came forth to lay their hands upon me
    I spake unto them, saying:
    In the name of the Almighty God, I command you that ye touch me not,
    for I am filled with the power of God, even unto the consuming of my flesh;
    and whoso shall lay his hands upon me
    shall wither even as a dried reed;
    and he shall be as naught before the power of God,
    for God shall smite him.

after:
    And now it came to pass that when I had spoken these words
    they were angry with me, and were desirous to throw me into the depths of the sea;
    and as they came forth
    to lay their hands upon me
    I spake unto them, saying:
    In the name of the Almighty God, I command you that ye touch me not,
    for I am filled with the power of God, even unto the consuming of my flesh;
    and whoso shall lay his hands upon me
    shall wither even as a dried reed;
    and he shall be as naught before the power of God,
    for God shall smite him.

### 2 nephi 25:3

before:
    Wherefore, I write unto my people, unto all those that shall receive
    hereafter these things which I write, that they may know the judgments of God, that they come upon all nations,
    according to the word which he hath spoken.

after:
    Wherefore, I write unto my people,
    unto all those that shall receive hereafter these things which I write, that they may know the judgments of God, that they come upon all nations,
    according to the word which he hath spoken.

### jacob 2:8

before:
    And it supposeth me that they have come up hither to hear the pleasing word of God,
    yea, the word which healeth the wounded soul.

after:
    And it supposeth me that they have come up hither
    to hear the pleasing word of God,
    yea, the word which healeth the wounded soul.

### words of mormon 1:13

before:
    And it came to pass also that the armies of the Lamanites came down out of the land of Nephi, to battle against his people.
    But behold, king Benjamin gathered together his armies,
    and he did stand against them;
    and he did fight with the strength of his own arm,
    with the sword of Laban.

after:
    And it came to pass also that the armies of the Lamanites came down out of the land of Nephi,
    to battle against his people.
    But behold, king Benjamin gathered together his armies,
    and he did stand against them;
    and he did fight with the strength of his own arm,
    with the sword of Laban.

### mosiah 7:2

before:
    And it came to pass that king Mosiah granted that sixteen of their strong men might go up to the land of Lehi-Nephi, to inquire concerning their brethren.

after:
    And it came to pass that king Mosiah granted that sixteen of their strong men might go up to the land of Lehi-Nephi,
    to inquire concerning their brethren.

### mosiah 7:9

before:
    And he said unto them:
    Behold, I am Limhi, the son of Noah,
    who was the son of Zeniff,
    who came up out of the land of Zarahemla to inherit this land,
    which was the land of their fathers,
    who was made a king by the voice of the people.

after:
    And he said unto them:
    Behold, I am Limhi, the son of Noah,
    who was the son of Zeniff,
    who came up out of the land of Zarahemla
    to inherit this land,
    which was the land of their fathers,
    who was made a king by the voice of the people.

### mosiah 9:17

before:
    Yea, in the strength of the Lord did we go forth to battle against the Lamanites;
    for I and my people did cry mightily to the Lord that he would deliver us out of the hands of our enemies,
    for we were awakened to a remembrance of the deliverance of our fathers.

after:
    Yea, in the strength of the Lord did we go forth
    to battle against the Lamanites;
    for I and my people did cry mightily to the Lord that he would deliver us out of the hands of our enemies,
    for we were awakened to a remembrance of the deliverance of our fathers.

### mosiah 10:9

before:
    And it came to pass that I caused that the women and children of my people should be hid in the wilderness;
    and I also caused that all my old men that could bear arms, and also all my young men that were able to bear arms,
    should gather themselves together to go to battle against the Lamanites;
    and I did place them in their ranks,
    every man according to his age.

after:
    And it came to pass that I caused that the women and children of my people should be hid in the wilderness;
    and I also caused that all my old men that could bear arms, and also all my young men that were able to bear arms,
    should gather themselves together
    to go to battle against the Lamanites;
    and I did place them in their ranks,
    every man according to his age.

### mosiah 18:6

before:
    And it came to pass that as many as believed him went thither to hear his words.

after:
    And it came to pass that as many as believed him went thither
    to hear his words.

### mosiah 18:7

before:
    And it came to pass after many days there were a goodly number gathered together at the place of Mormon, to hear the words of Alma.
    Yea, all were gathered together that believed on his word, to hear him.
    And he did teach them,
    and did preach unto them repentance, and redemption, and faith on the Lord.

after:
    And it came to pass after many days there were a goodly number gathered together at the place of Mormon,
    to hear the words of Alma.
    Yea, all were gathered together that believed on his word, to hear him.
    And he did teach them,
    and did preach unto them repentance, and redemption, and faith on the Lord.

### mosiah 18:32

before:
    But behold, it came to pass that the king,
    having discovered a movement among the people,
    sent his servants to watch them.
    Therefore on the day that they were assembling themselves together to hear the word of the Lord
    they were discovered unto the king.

after:
    But behold, it came to pass that the king,
    having discovered a movement among the people,
    sent his servants to watch them.
    Therefore on the day that they were assembling themselves together
    to hear the word of the Lord
    they were discovered unto the king.

### mosiah 20:7

before:
    Therefore they sent their armies forth;
    yea, even the king himself went before his people;
    and they went up to the land of Nephi to destroy the people of Limhi.

after:
    Therefore they sent their armies forth;
    yea, even the king himself went before his people;
    and they went up to the land of Nephi
    to destroy the people of Limhi.

### mosiah 20:24

before:
    And it came to pass that the king was pacified towards his people;
    and he said unto them:
    Let us go forth to meet my people, without arms;
    and I swear unto you with an oath that my people shall not slay thy people.

after:
    And it came to pass that the king was pacified towards his people;
    and he said unto them:
    Let us go forth
    to meet my people, without arms;
    and I swear unto you with an oath that my people shall not slay thy people.

### mosiah 21:7

before:
    And they gathered themselves together again,
    and put on their armor,
    and went forth against the Lamanites to drive them out of their land.

after:
    And they gathered themselves together again,
    and put on their armor,
    and went forth against the Lamanites
    to drive them out of their land.

### mosiah 28:6

before:
    And king Mosiah went
    and inquired of the Lord
    if he should let his sons go up among the Lamanites to preach the word.

after:
    And king Mosiah went
    and inquired of the Lord
    if he should let his sons go up among the Lamanites
    to preach the word.

### alma 2:6

before:
    And thus they did assemble themselves together to cast in their voices concerning the matter;
    and they were laid before the judges.

after:
    And thus they did assemble themselves together
    to cast in their voices concerning the matter;
    and they were laid before the judges.

### alma 12:14

before:
    For our words will condemn us,
    yea, all our works will condemn us;
    we shall not be found spotless;
    and our thoughts will also condemn us;
    and in this awful state we shall not dare to look up to our God;
    and we would fain be glad
    if we could command the rocks and the mountains
    to fall upon us to hide us from his presence.

after:
    For our words will condemn us,
    yea, all our works will condemn us;
    we shall not be found spotless;
    and our thoughts will also condemn us;
    and in this awful state we shall not dare to look up to our God;
    and we would fain be glad
    if we could command the rocks and the mountains
    to fall upon us
    to hide us from his presence.

### alma 16:11

before:
    Nevertheless, after many days their dead bodies were heaped up upon the face of the earth,
    and they were covered with a shallow covering.
    And now so great was the scent thereof that the people did not go in to possess the land of Ammonihah for many years.
    And it was called Desolation of Nehors; for they were of the profession of Nehor, who were slain;
    and their lands remained desolate.

after:
    Nevertheless, after many days their dead bodies were heaped up upon the face of the earth,
    and they were covered with a shallow covering.
    And now so great was the scent thereof that the people did not go in
    to possess the land of Ammonihah for many years.
    And it was called Desolation of Nehors; for they were of the profession of Nehor, who were slain;
    and their lands remained desolate.

### alma 19:7

before:
    Therefore, what the queen desired of him was his only desire.
    Therefore, he went in to see the king
    according as the queen had desired him;
    and he saw the king,
    and he knew that he was not dead.

after:
    Therefore, what the queen desired of him was his only desire.
    Therefore, he went in
    to see the king
    according as the queen had desired him;
    and he saw the king,
    and he knew that he was not dead.

### alma 19:22

before:
    Now, one of them, whose brother had been slain with the sword of Ammon, being exceedingly angry with Ammon,
    drew his sword
    and went forth that he might let it fall upon Ammon, to slay him;
    and as he lifted the sword to smite him,
    behold, he fell dead.

after:
    Now, one of them, whose brother had been slain with the sword of Ammon, being exceedingly angry with Ammon,
    drew his sword
    and went forth that he might let it fall upon Ammon,
    to slay him;
    and as he lifted the sword to smite him,
    behold, he fell dead.

### alma 21:6

before:
    Thou also sayest, except we repent we shall perish.
    How knowest thou the thought and intent of our hearts?
    How knowest thou that we have cause to repent?
    How knowest thou that we are not a righteous people?
    Behold, we have built sanctuaries,
    and we do assemble ourselves together to worship God.
    We do believe that God will save all men.

after:
    Thou also sayest, except we repent we shall perish.
    How knowest thou the thought and intent of our hearts?
    How knowest thou that we have cause to repent?
    How knowest thou that we are not a righteous people?
    Behold, we have built sanctuaries,
    and we do assemble ourselves together
    to worship God.
    We do believe that God will save all men.

### alma 21:15

before:
    And they went forth again to declare the word,
    and thus they were delivered for the first time out of prison;
    and thus they had suffered.

after:
    And they went forth again
    to declare the word,
    and thus they were delivered for the first time out of prison;
    and thus they had suffered.

### alma 22:4

before:
    And Aaron said unto the king:
    Behold, the Spirit of the Lord has called him another way;
    he has gone to the land of Ishmael, to teach the people of Lamoni.

after:
    And Aaron said unto the king:
    Behold, the Spirit of the Lord has called him another way;
    he has gone to the land of Ishmael,
    to teach the people of Lamoni.

### alma 22:7

before:
    And Aaron answered him
    and said unto him:
    Believest thou that there is a God?
    And the king said:
    I know that the Amalekites say that there is a God,
    and I have granted unto them that they should build sanctuaries, that they may assemble themselves together to worship him.
    And if now thou sayest there is a God,
    behold I will believe.

after:
    And Aaron answered him
    and said unto him:
    Believest thou that there is a God?
    And the king said:
    I know that the Amalekites say that there is a God,
    and I have granted unto them that they should build sanctuaries, that they may assemble themselves together
    to worship him.
    And if now thou sayest there is a God,
    behold I will believe.

### alma 25:13

before:
    And it came to pass that when the Lamanites saw that they could not overpower the Nephites
    they returned again to their own land;
    and many of them came over to dwell in the land of Ishmael and the land of Nephi,
    and did join themselves to the people of God, who were the people of Anti-Nephi-Lehi.

after:
    And it came to pass that when the Lamanites saw that they could not overpower the Nephites
    they returned again to their own land;
    and many of them came over
    to dwell in the land of Ishmael and the land of Nephi,
    and did join themselves to the people of God, who were the people of Anti-Nephi-Lehi.

### alma 26:23

before:
    Now do ye remember, my brethren, that we said unto our brethren in the land of Zarahemla,
    we go up to the land of Nephi, to preach unto our brethren, the Lamanites,
    and they laughed us to scorn?

after:
    Now do ye remember, my brethren, that we said unto our brethren in the land of Zarahemla,
    we go up to the land of Nephi,
    to preach unto our brethren, the Lamanites,
    and they laughed us to scorn?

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

### alma 31:7

before:
    Now the eldest of his sons he took not with him,
    and his name was Helaman;
    but the names of those whom he took with him were Shiblon and Corianton;
    and these are the names of those who went with him among the Zoramites, to preach unto them the word.

after:
    Now the eldest of his sons he took not with him,
    and his name was Helaman;
    but the names of those whom he took with him were Shiblon and Corianton;
    and these are the names of those who went with him among the Zoramites,
    to preach unto them the word.

### alma 45:22

before:
    Therefore, Helaman and his brethren went forth to establish the church again in all the land,
    yea, in every city throughout all the land which was possessed by the people of Nephi.
    And it came to pass that they did appoint priests and teachers throughout all the land, over all the churches.

after:
    Therefore, Helaman and his brethren went forth
    to establish the church again in all the land,
    yea, in every city throughout all the land which was possessed by the people of Nephi.
    And it came to pass that they did appoint priests and teachers throughout all the land, over all the churches.

### alma 46:40

before:
    And there were some who died with fevers, which at some seasons of the year were very frequent in the land--but not so much so with fevers,
    because of the excellent qualities of the many plants and roots which God had prepared to remove the cause of diseases, to which men were subject by the nature of the climate--

after:
    And there were some who died with fevers, which at some seasons of the year were very frequent in the land--but not so much so with fevers, because of the excellent qualities of the many plants and roots which God had prepared to remove the cause of diseases, to which men were subject by the nature of the climate--

### alma 47:1

before:
    Now we will return in our record to Amalickiah
    and those who had fled with him into the wilderness;
    for, behold, he had taken those who went with him,
    and went up in the land of Nephi among the Lamanites,
    and did stir up the Lamanites to anger against the people of Nephi,
    insomuch that the king of the Lamanites sent a proclamation throughout all his land, among all his people,
    that they should gather themselves together again to go to battle against the Nephites.

after:
    Now we will return in our record to Amalickiah
    and those who had fled with him into the wilderness;
    for, behold, he had taken those who went with him,
    and went up in the land of Nephi among the Lamanites,
    and did stir up the Lamanites to anger against the people of Nephi,
    insomuch that the king of the Lamanites sent a proclamation throughout all his land, among all his people,
    that they should gather themselves together again
    to go to battle against the Nephites.

### alma 47:22

before:
    But behold, as the king came out to meet him
    Amalickiah caused that his servants should go forth to meet the king.
    And they went
    and bowed themselves before the king,
    as if to reverence him because of his greatness.

after:
    But behold, as the king came out to meet him
    Amalickiah caused that his servants should go forth
    to meet the king.
    And they went
    and bowed themselves before the king,
    as if to reverence him because of his greatness.

### alma 51:18

before:
    And it came to pass that the armies did march forth against them;
    and they did pull down their pride and their nobility,
    insomuch that as they did lift their weapons of war to fight against the men of Moroni
    they were hewn down and leveled to the earth.

after:
    And it came to pass that the armies did march forth against them;
    and they did pull down their pride and their nobility,
    insomuch that as they did lift their weapons of war
    to fight against the men of Moroni
    they were hewn down and leveled to the earth.

### alma 56:5

before:
    Therefore it sufficeth me that I tell you that two thousand of these young men have taken their weapons of war, and would that I should be their leader;
    and we have come forth to defend our country.

after:
    Therefore it sufficeth me that I tell you that two thousand of these young men have taken their weapons of war, and would that I should be their leader;
    and we have come forth
    to defend our country.

### alma 56:23

before:
    For we knew in those cities
    they were not sufficiently strong to meet them;
    therefore we were desirous, if they should pass by us, to fall upon them in their rear,
    and thus bring them up in the rear at the same time they were met in the front.
    We supposed that we could overpower them;
    but behold, we were disappointed in this our desire.

after:
    For we knew in those cities
    they were not sufficiently strong to meet them;
    therefore we were desirous, if they should pass by us,
    to fall upon them in their rear,
    and thus bring them up in the rear at the same time they were met in the front.
    We supposed that we could overpower them;
    but behold, we were disappointed in this our desire.

### alma 59:3

before:
    And it came to pass that he immediately sent an epistle to Pahoran,
    desiring that he should cause men to be gathered together to strengthen Helaman, or the armies of Helaman,
    insomuch that he might with ease maintain that part of the land which he had been so miraculously prospered in regaining.

after:
    And it came to pass that he immediately sent an epistle to Pahoran,
    desiring that he should cause men to be gathered together
    to strengthen Helaman, or the armies of Helaman,
    insomuch that he might with ease maintain that part of the land which he had been so miraculously prospered in regaining.

### helaman 1:17

before:
    Therefore he did stir them up to anger,
    and he did gather together his armies,
    and he did appoint Coriantumr to be their leader,
    and did cause that they should march down to the land of Zarahemla to battle against the Nephites.

after:
    Therefore he did stir them up to anger,
    and he did gather together his armies,
    and he did appoint Coriantumr to be their leader,
    and did cause that they should march down to the land of Zarahemla
    to battle against the Nephites.

### helaman 1:18

before:
    And it came to pass that because of so much contention and so much difficulty in the government, that they had not kept sufficient guards in the land of Zarahemla;
    for they had supposed that the Lamanites durst not come into the heart of their lands to attack that great city Zarahemla.

after:
    And it came to pass that because of so much contention and so much difficulty in the government, that they had not kept sufficient guards in the land of Zarahemla;
    for they had supposed that the Lamanites durst not come into the heart of their lands
    to attack that great city Zarahemla.

### helaman 6:6

before:
    And it came to pass that many of the Lamanites did go into the land northward;
    and also Nephi and Lehi went into the land northward, to preach unto the people.
    And thus ended the sixty and third year.

after:
    And it came to pass that many of the Lamanites did go into the land northward;
    and also Nephi and Lehi went into the land northward,
    to preach unto the people.
    And thus ended the sixty and third year.

### helaman 16:3

before:
    Now when they saw that they could not hit him,
    there were many more who did believe on his words, insomuch that they went away unto Nephi to be baptized.

after:
    Now when they saw that they could not hit him,
    there were many more who did believe on his words, insomuch that they went away unto Nephi
    to be baptized.

### helaman 16:7

before:
    And as they went forth to lay their hands on him,
    behold, he did cast himself down from the wall,
    and did flee out of their lands,
    yea, even unto his own country, and began to preach
    and to prophesy among his own people.

after:
    And as they went forth
    to lay their hands on him,
    behold, he did cast himself down from the wall,
    and did flee out of their lands,
    yea, even unto his own country, and began to preach
    and to prophesy among his own people.

### 3 nephi 3:22

before:
    And it came to pass in the seventeenth year, in the latter end of the year, the proclamation of Lachoneus had gone forth throughout all the face of the land,
    and they had taken their horses,
    and their chariots, and their cattle, and all their flocks, and their herds, and their grain, and all their substance,
    and did march forth by thousands and by tens of thousands,
    until they had all gone forth to the place which had been appointed that they should gather themselves together, to defend themselves against their enemies.

after:
    And it came to pass in the seventeenth year, in the latter end of the year, the proclamation of Lachoneus had gone forth throughout all the face of the land,
    and they had taken their horses,
    and their chariots, and their cattle, and all their flocks, and their herds, and their grain, and all their substance,
    and did march forth by thousands and by tens of thousands,
    until they had all gone forth to the place which had been appointed that they should gather themselves together,
    to defend themselves against their enemies.

### mormon 3:7

before:
    And it came to pass that in the three hundred and sixty and first year the Lamanites did come down to the city of Desolation to battle against us;
    and it came to pass that in that year we did beat them, insomuch that they did return to their own lands again.

after:
    And it came to pass that in the three hundred and sixty and first year the Lamanites did come down to the city of Desolation
    to battle against us;
    and it came to pass that in that year we did beat them, insomuch that they did return to their own lands again.

### mormon 8:3

before:
    And my father also was killed by them,
    and I even remain alone to write the sad tale of the destruction of my people.
    But behold, they are gone,
    and I fulfil the commandment of my father.
    And whether they will slay me,
    I know not.

after:
    And my father also was killed by them,
    and I even remain alone
    to write the sad tale of the destruction of my people.
    But behold, they are gone,
    and I fulfil the commandment of my father.
    And whether they will slay me,
    I know not.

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

### ether 10:19

before:
    And it came to pass that Lib also did that which was good in the sight of the Lord.
    And in the days of Lib the poisonous serpents were destroyed.
    Wherefore they did go into the land southward, to hunt food for the people of the land,
    for the land was covered with animals of the forest.
    And Lib also himself became a great hunter.

after:
    And it came to pass that Lib also did that which was good in the sight of the Lord.
    And in the days of Lib the poisonous serpents were destroyed.
    Wherefore they did go into the land southward,
    to hunt food for the people of the land,
    for the land was covered with animals of the forest.
    And Lib also himself became a great hunter.

