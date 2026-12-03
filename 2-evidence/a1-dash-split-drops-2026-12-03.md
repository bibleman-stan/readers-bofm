# A1: breaks the engine chose but dropped silently at a dash (2026-12-03)

**From:** atu-method's a68 over-merge audit (A1). `matrix_pass._split_at` splits only at spaces, and `_simulate_once` threw away a break it could not place (`if spl is None: continue`).

**Measured on the shipped engine** (`split_drop_count.py`): **57 chosen breaks dropped in 55 verses, all inside a dash-joined token** (*people--Repent*, *slain--now* …). The engine now counts every drop (`seam_sim.SPLIT_DROPS`), so none is silent.

**The fix, behind `SEAM_DASH_SPLIT`:** a break chosen inside a dash-joined token is taken at the dash, which ends the first line as the edition writes it (*borne--*). With it on, 0 drops.

**Calibration** (in-script):
- Mormon 3:2 *Cry unto this people-- / Repent ye* must split;
- Alma 3:1 must not change. Its a68 drop arises only on the restored parse; on the live parse no break is chosen at its dashes.

**Against the flag-off run:** 55 verses each gain the break the engine had chosen (0 removals).

**Skousen, corrected.** The first reading (0 toward / 50 away) came from our derived Skousen file, which glued *people--Repent* and pushed his break after the token. Repaired from the printed PDF (`skousen-dash-repair-2026-12-03.md`), the same comparison gives **39 toward Skousen, 11 away** (6 overridden or pinned verses left out). He breaks where the engine chose, e.g. Alma 8:29 *saying: / Repent ye,* (our text has *saying--Repent*). The flag stays off until atu-method's two-lens audit.

## The diff (flag on against flag off)

### 1 nephi 21:5

before:
    And now, saith the Lord--that formed me from the womb that I should be his servant,
    to bring Jacob again to him--though Israel be not gathered,
    yet shall I be glorious in the eyes of the Lord,
    and my God shall be my strength.

after:
    And now, saith the Lord--that formed me from the womb that I should be his servant,
    to bring Jacob again to him--
    though Israel be not gathered,
    yet shall I be glorious in the eyes of the Lord,
    and my God shall be my strength.

### 2 nephi 3:11

before:
    But a seer will I raise up out of the fruit of thy loins;
    and unto him will I give power to bring forth my word unto the seed of thy loins--and not to the bringing forth my word only,
    saith the Lord,
    but to the convincing them of my word, which shall have already gone forth among them.

after:
    But a seer will I raise up out of the fruit of thy loins;
    and unto him will I give power to bring forth my word unto the seed of thy loins--
    and not to the bringing forth my word only,
    saith the Lord,
    but to the convincing them of my word, which shall have already gone forth among them.

### 2 nephi 8:19

before:
    These two sons are come unto thee, who shall be sorry for thee--thy desolation and destruction, and the famine and the sword
    --and by whom shall I comfort thee?

after:
    These two sons are come unto thee, who shall be sorry for thee--
    thy desolation and destruction, and the famine and the sword
    --and by whom shall I comfort thee?

### 2 nephi 9:7

before:
    Wherefore, it must needs be an infinite atonement--save it should be an infinite atonement this corruption could not put on incorruption.
    Wherefore, the first judgment which came upon man must needs have remained to an endless duration.
    And if so, this flesh must have laid down to rot
    and to crumble to its mother earth,
    to rise no more.

after:
    Wherefore, it must needs be an infinite atonement--
    save it should be an infinite atonement this corruption could not put on incorruption.
    Wherefore, the first judgment which came upon man must needs have remained to an endless duration.
    And if so, this flesh must have laid down to rot
    and to crumble to its mother earth,
    to rise no more.

### 2 nephi 9:42

before:
    And whoso knocketh, to him will he open;
    and the wise, and the learned, and they that are rich, who are puffed up because of their learning, and their wisdom, and their riches--yea, they are they whom he despiseth;
    and save they shall cast these things away,
    and consider themselves fools before God,
    and come down in the depths of humility,
    he will not open unto them.

after:
    And whoso knocketh, to him will he open;
    and the wise, and the learned, and they that are rich, who are puffed up because of their learning, and their wisdom, and their riches--
    yea, they are they whom he despiseth;
    and save they shall cast these things away,
    and consider themselves fools before God,
    and come down in the depths of humility,
    he will not open unto them.

### 2 nephi 10:23

before:
    Therefore, cheer up your hearts,
    and remember that ye are free to act for yourselves--to choose the way of everlasting death or the way of eternal life.

after:
    Therefore, cheer up your hearts,
    and remember that ye are free to act for yourselves--
    to choose the way of everlasting death or the way of eternal life.

### 2 nephi 16:10

before:
    Make the heart of this people fat,
    and make their ears heavy,
    and shut their eyes--lest they see with their eyes,
    and hear with their ears,
    and understand with their heart, and be converted and be healed.

after:
    Make the heart of this people fat,
    and make their ears heavy,
    and shut their eyes--
    lest they see with their eyes,
    and hear with their ears,
    and understand with their heart, and be converted and be healed.

### 2 nephi 29:1

before:
    But behold, there shall be many--at that day when I shall proceed to do a marvelous work among them,
    that I may remember my covenants which I have made unto the children of men,
    that I may set my hand again the second time to recover my people, which are of the house of Israel;

after:
    But behold, there shall be many--
    at that day when I shall proceed to do a marvelous work among them,
    that I may remember my covenants which I have made unto the children of men,
    that I may set my hand again the second time to recover my people, which are of the house of Israel;

### 2 nephi 29:3

before:
    And because my words shall hiss forth--many of the Gentiles shall say: A Bible!
    A Bible!
    We have got a Bible,
    and there cannot be any more Bible.

after:
    And because my words shall hiss forth--
    many of the Gentiles shall say: A Bible!
    A Bible!
    We have got a Bible,
    and there cannot be any more Bible.

### jacob 2:19

before:
    And after ye have obtained a hope in Christ
    ye shall obtain riches,
    if ye seek them;
    and ye will seek them for the intent to do good--to clothe the naked,
    and to feed the hungry,
    and to liberate the captive,
    and administer relief to the sick and the afflicted.

after:
    And after ye have obtained a hope in Christ
    ye shall obtain riches,
    if ye seek them;
    and ye will seek them for the intent to do good--
    to clothe the naked,
    and to feed the hungry,
    and to liberate the captive,
    and administer relief to the sick and the afflicted.

### jacob 3:5

before:
    Behold, the Lamanites your brethren,
    whom ye hate because of their filthiness and the cursing which hath come upon their skins,
    are more righteous than you;
    for they have not forgotten the commandment of the Lord, which was given unto our father--that they should have save it were one wife,
    and concubines they should have none, and there should not be whoredoms committed among them.

after:
    Behold, the Lamanites your brethren,
    whom ye hate because of their filthiness and the cursing which hath come upon their skins,
    are more righteous than you;
    for they have not forgotten the commandment of the Lord, which was given unto our father--
    that they should have save it were one wife,
    and concubines they should have none, and there should not be whoredoms committed among them.

### jacob 6:1

before:
    And now, behold, my brethren,
    as I said unto you that I would prophesy,
    behold, this is my prophecy--that the things which this prophet Zenos spake, concerning the house of Israel, in the which he likened them unto a tame olive tree, must surely come to pass.

after:
    And now, behold, my brethren,
    as I said unto you that I would prophesy,
    behold, this is my prophecy--
    that the things which this prophet Zenos spake, concerning the house of Israel, in the which he likened them unto a tame olive tree, must surely come to pass.

### enos 1:13

before:
    And now behold, this was the desire which I desired of him--that if it should so be, that my people, the Nephites, should fall into transgression,
    and by any means be destroyed,
    and the Lamanites should not be destroyed,
    that the Lord God would preserve a record of my people, the Nephites;
    even if it so be by the power of his holy arm,
    that it might be brought forth at some future day unto the Lamanites,
    that, perhaps, they might be brought unto salvation--

after:
    And now behold, this was the desire which I desired of him--
    that if it should so be, that my people, the Nephites, should fall into transgression,
    and by any means be destroyed,
    and the Lamanites should not be destroyed,
    that the Lord God would preserve a record of my people, the Nephites;
    even if it so be by the power of his holy arm,
    that it might be brought forth at some future day unto the Lamanites,
    that, perhaps, they might be brought unto salvation--

### enos 1:23

before:
    And there was nothing save it was exceeding harshness, preaching and prophesying of wars, and contentions, and destructions,
    and continually reminding them of death, and the duration of eternity, and the judgments and the power of God, and all these things--stirring them up continually to keep them in the fear of the Lord.
    I say there was nothing short of these things,
    and exceedingly great plainness of speech, would keep them from going down speedily to destruction.
    And after this manner do I write concerning them.

after:
    And there was nothing save it was exceeding harshness, preaching and prophesying of wars, and contentions, and destructions,
    and continually reminding them of death, and the duration of eternity, and the judgments and the power of God, and all these things--
    stirring them up continually to keep them in the fear of the Lord.
    I say there was nothing short of these things,
    and exceedingly great plainness of speech, would keep them from going down speedily to destruction.
    And after this manner do I write concerning them.

### words of mormon 1:12

before:
    And now, concerning this king Benjamin--he had somewhat of contentions among his own people.

after:
    And now, concerning this king Benjamin--
    he had somewhat of contentions among his own people.

### mosiah 10:12

before:
    They were a wild, and ferocious,
    and a blood-thirsty people,
    believing in the tradition of their fathers,
    which is this--Believing that they were driven out of the land of Jerusalem because of the iniquities of their fathers,
    and that they were wronged in the wilderness by their brethren,
    and they were also wronged while crossing the sea;

after:
    They were a wild, and ferocious,
    and a blood-thirsty people,
    believing in the tradition of their fathers,
    which is this--
    Believing that they were driven out of the land of Jerusalem because of the iniquities of their fathers,
    and that they were wronged in the wilderness by their brethren,
    and they were also wronged while crossing the sea;

### mosiah 13:33

before:
    For behold, did not Moses prophesy unto them concerning the coming of the Messiah, and that God should redeem his people?
    Yea, and even all the prophets who have prophesied ever since the world began--have they not spoken more or less concerning these things?

after:
    For behold, did not Moses prophesy unto them concerning the coming of the Messiah, and that God should redeem his people?
    Yea, and even all the prophets who have prophesied ever since the world began--
    have they not spoken more or less concerning these things?

### alma 1:29

before:
    And now, because of the steadiness of the church they began to be exceedingly rich,
    having abundance of all things whatsoever they stood in need--an abundance of flocks and herds, and fatlings of every kind, and also abundance of grain, and of gold, and of silver,
    and of precious things, and abundance of silk
    and fine-twined linen,
    and all manner of good homely cloth.

after:
    And now, because of the steadiness of the church they began to be exceedingly rich,
    having abundance of all things whatsoever they stood in need--
    an abundance of flocks and herds, and fatlings of every kind, and also abundance of grain, and of gold, and of silver,
    and of precious things, and abundance of silk
    and fine-twined linen,
    and all manner of good homely cloth.

### alma 10:8

before:
    And it came to pass that I obeyed the voice of the angel,
    and returned towards my house.
    And as I was going thither
    I found the man whom the angel said unto me:
    Thou shalt receive into thy house--and behold it was this same man who has been speaking unto you concerning the things of God.

after:
    And it came to pass that I obeyed the voice of the angel,
    and returned towards my house.
    And as I was going thither
    I found the man whom the angel said unto me:
    Thou shalt receive into thy house--
    and behold it was this same man who has been speaking unto you concerning the things of God.

### alma 11:3

before:
    And the judge received for his wages according to his time--a senine of gold for a day,
    or a senum of silver, which is equal to a senine of gold;
    and this is according to the law which was given.

after:
    And the judge received for his wages according to his time--
    a senine of gold for a day,
    or a senum of silver, which is equal to a senine of gold;
    and this is according to the law which was given.

### alma 11:25

before:
    And now thou hast lied before God unto me.
    Thou saidst unto me--Behold these six onties, which are of great worth,
    I will give unto thee--when thou hadst it in thy heart to retain them from me;
    and it was only thy desire that I should deny the true
    and living God, that thou mightest have cause to destroy me.
    And now behold, for this great evil thou shalt have thy reward.

after:
    And now thou hast lied before God unto me.
    Thou saidst unto me--Behold these six onties, which are of great worth,
    I will give unto thee--
    when thou hadst it in thy heart to retain them from me;
    and it was only thy desire that I should deny the true
    and living God, that thou mightest have cause to destroy me.
    And now behold, for this great evil thou shalt have thy reward.

### alma 11:35

before:
    Now Zeezrom said unto the people:
    See that ye remember these things;
    for he said there is but one God;
    yet he saith that the Son of God shall come,
    but he shall not save his people--as though he had authority to command God.

after:
    Now Zeezrom said unto the people:
    See that ye remember these things;
    for he said there is but one God;
    yet he saith that the Son of God shall come,
    but he shall not save his people--
    as though he had authority to command God.

### alma 13:8

before:
    Now they were ordained after this manner--being called with a holy calling, and ordained with a holy ordinance,
    and taking upon them the high priesthood of the holy order, which calling, and ordinance, and high priesthood, is without beginning or end--

after:
    Now they were ordained after this manner--
    being called with a holy calling, and ordained with a holy ordinance,
    and taking upon them the high priesthood of the holy order, which calling, and ordinance, and high priesthood, is without beginning or end--

### alma 16:21

before:
    And now after the church had been established throughout all the land--having got the victory over the devil,
    and the word of God being preached in its purity in all the land,
    and the Lord pouring out his blessings upon the people
    --thus ended the fourteenth year of the reign of the judges over the people of Nephi.

after:
    And now after the church had been established throughout all the land--
    having got the victory over the devil,
    and the word of God being preached in its purity in all the land,
    and the Lord pouring out his blessings upon the people
    --thus ended the fourteenth year of the reign of the judges over the people of Nephi.

### alma 22:27

before:
    And it came to pass that the king sent a proclamation throughout all the land, amongst all his people who were in all his land, who were in all the regions round about, which was bordering even to the sea, on the east
    and on the west, and which was divided from the land of Zarahemla
    by a narrow strip of wilderness, which ran from the sea east
    even to the sea west, and round about on the borders of the seashore,
    and the borders of the wilderness which was on the north by the land of Zarahemla,
    through the borders of Manti, by the head of the river Sidon, running from the east towards the west--and thus were the Lamanites
    and the Nephites divided.

after:
    And it came to pass that the king sent a proclamation throughout all the land, amongst all his people who were in all his land, who were in all the regions round about, which was bordering even to the sea, on the east
    and on the west, and which was divided from the land of Zarahemla
    by a narrow strip of wilderness, which ran from the sea east
    even to the sea west, and round about on the borders of the seashore,
    and the borders of the wilderness which was on the north by the land of Zarahemla,
    through the borders of Manti, by the head of the river Sidon, running from the east towards the west--
    and thus were the Lamanites
    and the Nephites divided.

### alma 30:18

before:
    And thus he did preach unto them,
    leading away the hearts of many,
    causing them to lift up their heads in their wickedness,
    yea, leading away many women, and also men,
    to commit whoredoms--telling them that when a man was dead,
    that was the end thereof.

after:
    And thus he did preach unto them,
    leading away the hearts of many,
    causing them to lift up their heads in their wickedness,
    yea, leading away many women, and also men,
    to commit whoredoms--
    telling them that when a man was dead,
    that was the end thereof.

### alma 32:26

before:
    Now, as I said concerning faith--that it was not a perfect knowledge--
    even so it is with my words.
    Ye cannot know of their surety at first, unto perfection, any more than faith is a perfect knowledge.

after:
    Now, as I said concerning faith--
    that it was not a perfect knowledge--
    even so it is with my words.
    Ye cannot know of their surety at first, unto perfection, any more than faith is a perfect knowledge.

### alma 36:11

before:
    And the angel spake more things unto me, which were heard by my brethren,
    but I did not hear them;
    for when I heard the words--If thou wilt be destroyed of thyself, seek no more to destroy the church of God--I was struck with such great fear and amazement
    lest perhaps I should be destroyed, that I fell to the earth
    and I did hear no more.

after:
    And the angel spake more things unto me, which were heard by my brethren,
    but I did not hear them;
    for when I heard the words--If thou wilt be destroyed of thyself, seek no more to destroy the church of God--
    I was struck with such great fear and amazement
    lest perhaps I should be destroyed, that I fell to the earth
    and I did hear no more.

### alma 40:2

before:
    Behold, I say unto you, that there is no resurrection
    --or, I would say, in other words, that this mortal does not put on immortality, this corruption does not put on incorruption--until after the coming of Christ.

after:
    Behold, I say unto you, that there is no resurrection
    --or, I would say, in other words, that this mortal does not put on immortality, this corruption does not put on incorruption--
    until after the coming of Christ.

### alma 40:11

before:
    Now, concerning the state of the soul between death and the resurrection--Behold, it has been made known unto me by an angel, that the spirits of all men, as soon as they are departed from this mortal body,
    yea, the spirits of all men,
    whether they be good or evil,
    are taken home to that God who gave them life.

after:
    Now, concerning the state of the soul between death and the resurrection--
    Behold, it has been made known unto me by an angel, that the spirits of all men, as soon as they are departed from this mortal body,
    yea, the spirits of all men,
    whether they be good or evil,
    are taken home to that God who gave them life.

### alma 41:4

before:
    And if their works are evil
    they shall be restored unto them for evil.
    Therefore, all things shall be restored to their proper order,
    every thing to its natural frame--mortality raised to immortality, corruption to incorruption--raised to endless happiness to inherit the kingdom of God, or to endless misery to inherit the kingdom of the devil,
    the one on one hand,
    the other on the other--

after:
    And if their works are evil
    they shall be restored unto them for evil.
    Therefore, all things shall be restored to their proper order,
    every thing to its natural frame--mortality raised to immortality, corruption to incorruption--
    raised to endless happiness to inherit the kingdom of God, or to endless misery to inherit the kingdom of the devil,
    the one on one hand,
    the other on the other--

### alma 41:13

before:
    O, my son, this is not the case;
    but the meaning of the word restoration is to bring back again evil for evil,
    or carnal for carnal, or devilish for devilish--good for that which is good; righteous for that which is righteous;
    just for that which is just; merciful for that which is merciful.

after:
    O, my son, this is not the case;
    but the meaning of the word restoration is to bring back again evil for evil,
    or carnal for carnal, or devilish for devilish--
    good for that which is good; righteous for that which is righteous;
    just for that which is just; merciful for that which is merciful.

### alma 42:1

before:
    And now, my son,
    I perceive there is somewhat more which doth worry your mind, which ye cannot understand--which is concerning the justice of God in the punishment of the sinner;
    for ye do try to suppose that it is injustice that the sinner should be consigned
    to a state of misery.

after:
    And now, my son,
    I perceive there is somewhat more which doth worry your mind, which ye cannot understand--
    which is concerning the justice of God in the punishment of the sinner;
    for ye do try to suppose that it is injustice that the sinner should be consigned
    to a state of misery.

### alma 42:19

before:
    Now, if there was no law given--if a man murdered
    he should die
    --would he be afraid he would die
    if he should murder?

after:
    Now, if there was no law given--
    if a man murdered
    he should die
    --would he be afraid he would die
    if he should murder?

### alma 47:32

before:
    And now it came to pass that the queen, when she had heard that the king was slain--for Amalickiah had sent an embassy to the queen informing her that the king had been slain by his servants,
    that he had pursued them with his army,
    but it was in vain,
    and they had made their escape--

after:
    And now it came to pass that the queen, when she had heard that the king was slain--
    for Amalickiah had sent an embassy to the queen informing her that the king had been slain by his servants,
    that he had pursued them with his army,
    but it was in vain,
    and they had made their escape--

### alma 47:36

before:
    Now these dissenters,
    having the same instruction and the same information of the Nephites,
    yea, having been instructed in the same knowledge of the Lord,
    nevertheless, it is strange to relate,
    not long after their dissensions they became more hardened and impenitent, and more wild, wicked and ferocious than the Lamanites--drinking in with the traditions of the Lamanites;
    giving way to indolence, and all manner of lasciviousness;
    yea, entirely forgetting the Lord their God.

after:
    Now these dissenters,
    having the same instruction and the same information of the Nephites,
    yea, having been instructed in the same knowledge of the Lord,
    nevertheless, it is strange to relate,
    not long after their dissensions they became more hardened and impenitent, and more wild, wicked and ferocious than the Lamanites--
    drinking in with the traditions of the Lamanites;
    giving way to indolence, and all manner of lasciviousness;
    yea, entirely forgetting the Lord their God.

### alma 52:19

before:
    And in the commencement of the twenty and eighth year, Moroni and Teancum and many of the chief captains held a council of war--what they should do to cause the Lamanites to come out against them
    to battle; or that they might by some means flatter them out of their strongholds,
    that they might gain advantage over them
    and take again the city of Mulek.

after:
    And in the commencement of the twenty and eighth year, Moroni and Teancum and many of the chief captains held a council of war--
    what they should do to cause the Lamanites to come out against them
    to battle; or that they might by some means flatter them out of their strongholds,
    that they might gain advantage over them
    and take again the city of Mulek.

### alma 56:3

before:
    Behold, two thousand of the sons of those men whom Ammon brought down out of the land of Nephi--now ye have known that these were descendants of Laman, who was the eldest son of our father Lehi;

after:
    Behold, two thousand of the sons of those men whom Ammon brought down out of the land of Nephi--
    now ye have known that these were descendants of Laman, who was the eldest son of our father Lehi;

### helaman 9:6

before:
    Now, immediately when the judge had been murdered--he being stabbed by his brother by a garb of secrecy,
    and he fled,
    and the servants ran
    and told the people, raising the cry of murder among them;

after:
    Now, immediately when the judge had been murdered--
    he being stabbed by his brother by a garb of secrecy,
    and he fled,
    and the servants ran
    and told the people, raising the cry of murder among them;

### helaman 9:7

before:
    And behold the people did gather themselves together unto the place of the judgment-seat--and behold, to their astonishment
    they saw those five men who had fallen to the earth.

after:
    And behold the people did gather themselves together unto the place of the judgment-seat--
    and behold, to their astonishment
    they saw those five men who had fallen to the earth.

### helaman 10:3

before:
    And it came to pass as he was thus pondering--being much cast down because of the wickedness of the people of the Nephites,
    their secret works of darkness, and their murderings, and their plunderings,
    and all manner of iniquities--and it came to pass as he was thus pondering in his heart,
    behold, a voice came unto him saying:

after:
    And it came to pass as he was thus pondering--
    being much cast down because of the wickedness of the people of the Nephites,
    their secret works of darkness, and their murderings, and their plunderings,
    and all manner of iniquities--
    and it came to pass as he was thus pondering in his heart,
    behold, a voice came unto him saying:

### helaman 12:17

before:
    Behold, if he say unto this mountain--
    Be thou raised up, and come over
    and fall upon that city,
    that it be buried up--behold it is done.

after:
    Behold, if he say unto this mountain--
    Be thou raised up, and come over
    and fall upon that city,
    that it be buried up--
    behold it is done.

### 3 nephi 6:17

before:
    And thus, in the commencement of the thirtieth year--the people
    having been delivered up for the space of a long time to be carried about by the temptations of the devil whithersoever
    he desired to carry them,
    and to do whatsoever iniquity
    he desired they should--and thus in the commencement of this, the thirtieth year, they were in a state of awful wickedness.

after:
    And thus, in the commencement of the thirtieth year--the people
    having been delivered up for the space of a long time to be carried about by the temptations of the devil whithersoever
    he desired to carry them,
    and to do whatsoever iniquity
    he desired they should--
    and thus in the commencement of this, the thirtieth year, they were in a state of awful wickedness.

### 3 nephi 7:16

before:
    Therefore, being grieved for the hardness of their hearts and the blindness of their minds--went forth among them in that same year,
    and began to testify, boldly, repentance and remission of sins through faith on the Lord Jesus Christ.

after:
    Therefore, being grieved for the hardness of their hearts and the blindness of their minds--
    went forth among them in that same year,
    and began to testify, boldly, repentance and remission of sins through faith on the Lord Jesus Christ.

### 3 nephi 16:8

before:
    But wo, saith the Father, unto the unbelieving of the Gentiles--for notwithstanding they have come forth upon the face of this land,
    and have scattered my people who are of the house of Israel;
    and my people who are of the house of Israel have been cast out from among them,
    and have been trodden under feet by them;

after:
    But wo, saith the Father, unto the unbelieving of the Gentiles--
    for notwithstanding they have come forth upon the face of this land,
    and have scattered my people who are of the house of Israel;
    and my people who are of the house of Israel have been cast out from among them,
    and have been trodden under feet by them;

### 3 nephi 18:24

before:
    Therefore, hold up your light that it may shine unto the world.
    Behold I am the light which ye shall hold up--that which ye have seen me do.
    Behold ye see that I have prayed unto the Father,
    and ye all have witnessed.

after:
    Therefore, hold up your light that it may shine unto the world.
    Behold I am the light which ye shall hold up--
    that which ye have seen me do.
    Behold ye see that I have prayed unto the Father,
    and ye all have witnessed.

### 3 nephi 20:27

before:
    And after that ye were blessed then fulfilleth the Father the covenant which he made with Abraham, saying:
    In thy seed
    shall all the kindreds of the earth be blessed--unto the pouring out of the Holy Ghost through me upon the Gentiles, which blessing upon the Gentiles shall make them mighty above all,
    unto the scattering of my people,
    O house of Israel.

after:
    And after that ye were blessed then fulfilleth the Father the covenant which he made with Abraham, saying:
    In thy seed
    shall all the kindreds of the earth be blessed--
    unto the pouring out of the Holy Ghost through me upon the Gentiles, which blessing upon the Gentiles shall make them mighty above all,
    unto the scattering of my people,
    O house of Israel.

### 3 nephi 21:7

before:
    And when these things come to pass that thy seed shall begin to know these things--it shall be a sign unto them, that they may know that the work of the Father hath already commenced
    unto the fulfilling of the covenant which he hath made
    unto the people who are of the house of Israel.

after:
    And when these things come to pass that thy seed shall begin to know these things--
    it shall be a sign unto them, that they may know that the work of the Father hath already commenced
    unto the fulfilling of the covenant which he hath made
    unto the people who are of the house of Israel.

### 3 nephi 22:5

before:
    For thy maker, thy husband, the Lord of Hosts is his name;
    and thy Redeemer, the Holy One of Israel--the God of the whole earth shall he be called.

after:
    For thy maker, thy husband, the Lord of Hosts is his name;
    and thy Redeemer, the Holy One of Israel--
    the God of the whole earth shall he be called.

### 3 nephi 26:15

before:
    And it came to pass that after he had ascended into heaven--the second time that he showed himself unto them,
    and had gone unto the Father,
    after having healed all their sick, and their lame,
    and opened the eyes of their blind
    and unstopped the ears of the deaf,
    and even had done all manner of cures among them,
    and raised a man from the dead,
    and had shown forth his power unto them,
    and had ascended unto the Father--

after:
    And it came to pass that after he had ascended into heaven--
    the second time that he showed himself unto them,
    and had gone unto the Father,
    after having healed all their sick, and their lame,
    and opened the eyes of their blind
    and unstopped the ears of the deaf,
    and even had done all manner of cures among them,
    and raised a man from the dead,
    and had shown forth his power unto them,
    and had ascended unto the Father--

### mormon 3:2

before:
    And it came to pass that the Lord did say unto me:
    Cry unto this people--Repent ye, and come unto me,
    and be ye baptized, and build up again my church,
    and ye shall be spared.

after:
    And it came to pass that the Lord did say unto me:
    Cry unto this people--
    Repent ye, and come unto me,
    and be ye baptized, and build up again my church,
    and ye shall be spared.

### mormon 5:24

before:
    Therefore, repent ye,
    and humble yourselves before him, lest he shall come out in justice against you--lest a remnant of the seed of Jacob shall go forth among you as a lion,
    and tear you in pieces,
    and there is none to deliver.

after:
    Therefore, repent ye,
    and humble yourselves before him, lest he shall come out in justice against you--
    lest a remnant of the seed of Jacob shall go forth among you as a lion,
    and tear you in pieces,
    and there is none to deliver.

### ether 3:26

before:
    For he had said unto him in times before, that if he would believe in him that he could show unto him all things--it should be shown unto him;
    therefore the Lord could not withhold anything from him, for he knew that the Lord could show him all things.

after:
    For he had said unto him in times before, that if he would believe in him that he could show unto him all things--
    it should be shown unto him;
    therefore the Lord could not withhold anything from him, for he knew that the Lord could show him all things.

### ether 12:28

before:
    Behold, I will show unto the Gentiles their weakness,
    and I will show unto them that faith, hope and charity bringeth unto me--the fountain of all righteousness.

after:
    Behold, I will show unto the Gentiles their weakness,
    and I will show unto them that faith, hope and charity bringeth unto me--
    the fountain of all righteousness.

### ether 13:5

before:
    And he spake also concerning the house of Israel,
    and the Jerusalem from whence Lehi should come--after it should be destroyed
    it should be built up again,
    a holy city unto the Lord;
    wherefore, it could not be a new Jerusalem
    for it had been in a time of old;
    but it should be built up again,
    and become a holy city of the Lord;
    and it should be built unto the house of Israel--

after:
    And he spake also concerning the house of Israel,
    and the Jerusalem from whence Lehi should come--
    after it should be destroyed
    it should be built up again,
    a holy city unto the Lord;
    wherefore, it could not be a new Jerusalem
    for it had been in a time of old;
    but it should be built up again,
    and become a holy city of the Lord;
    and it should be built unto the house of Israel--



**Count after the held list and the wiki's releases (1aef6b0), reconciled:** 46 verses change against flag off. 4 start from an override and are left out (2 Ne 9:42, Jacob 3:5, Jacob 6:1, Enos 1:13). The 42 measured verses gain 43 breaks (Helaman 10:3 gains two): 43 toward Skousen, 0 away, 0 neither; 42 verses net toward. (Earlier "41 / 0" was 40 measured verses carrying 41 breaks: the units were verses and breaks mixed.) In all 4 overridden verses the dash break goes against the override's lines.
