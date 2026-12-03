# a68: the 166 held verses on the shipped w37 engine (2026-12-03)

**a68** (2026-12-02): hold the 166 verses until the w37 engine ships, then write and measure. It shipped today (2b7a325).

**The measurement.** This is in scratch only; the live parse is not written yet (a64: "measured in scratch first").
- `parse_restore.py` rebuilt the restored parse (a64 (a), a65 (c), a66 (a)).
- It differs from the live `v0-cache` in exactly the 166 held verses (`5-machinery/scripts/lever2_review/a64-held-for-rules.json`), and in nothing else.
- The edition was regenerated from it (`BOFM_V0_CACHE_DIR`) and laid out by the shipped engine. The simulation's own calibration passed.
- The diff below is against the shipped edition. The repo's generated files were restored afterwards.

**Result: 110 of the 166 held verses change their lines;** the other 56 are unchanged.
- 4 more verses in the diff are not a68's: 2 Ne 25:3, Alma 31:3, Alma 46:40 and Ether 1:43 come from a61 round 2's overlay (d1061a7), which this regeneration picks up.
- Of all 114, 26 are pure removals and 88 move or add a break (`removal_check.py`).

**Why these were held.** In a64's blind read on the old engine, the joins mostly over-merged (38 of 40 regressions) and seven splits cut grammar. The w37 engine now carries the grammar bars, a67's weight and the m105 subject bar. **The over-merge audit decides whether those concerns are met.** The live parse is written only after it passes.

## The diff

### 1 nephi 2:11

before:
    Now this he spake because of the stiffneckedness of Laman and Lemuel;
    for behold they did murmur in many things against their father,
    because he was a visionary man,
    and had led them out of the land of Jerusalem,
    to leave the land of their inheritance, and their gold, and their silver, and their precious things, to perish in the wilderness.
    And this they said he had done because of the foolish imaginations of his heart.

after:
    Now this he spake because of the stiffneckedness of Laman and Lemuel; for behold they did murmur in many things against their father,
    because he was a visionary man,
    and had led them out of the land of Jerusalem,
    to leave the land of their inheritance, and their gold, and their silver, and their precious things, to perish in the wilderness.
    And this they said he had done because of the foolish imaginations of his heart.

### 1 nephi 3:25

before:
    And it came to pass that when Laban saw our property, and that it was exceedingly great,
    he did lust after it,
    insomuch that he thrust us out,
    and sent his servants to slay us, that he might obtain our property.

after:
    And it came to pass that when Laban saw our property,
    and that it was exceedingly great,
    he did lust after it,
    insomuch that he thrust us out,
    and sent his servants to slay us, that he might obtain our property.

### 1 nephi 4:28

before:
    And it came to pass that when Laman saw me
    he was exceedingly frightened, and also Lemuel and Sam.
    And they fled from before my presence;
    for they supposed it was Laban, and that he had slain me
    and had sought to take away their lives also.

after:
    And it came to pass that when Laman saw me
    he was exceedingly frightened, and also Lemuel and Sam.
    And they fled from before my presence; for they supposed it was Laban,
    and that he had slain me
    and had sought to take away their lives also.

### 1 nephi 5:14

before:
    And it came to pass that my father, Lehi, also found upon the plates of brass
    a genealogy of his fathers;
    wherefore he knew that he was a descendant of Joseph;
    yea, even that Joseph who was the son of Jacob, who was sold into Egypt, and who was preserved by the hand of the Lord,
    that he might preserve his father, Jacob, and all his household
    from perishing with famine.

after:
    And it came to pass that my father, Lehi, also found upon the plates of brass
    a genealogy of his fathers;
    wherefore he knew that he was a descendant of Joseph;
    yea, even that Joseph who was the son of Jacob, who was sold into Egypt,
    and who was preserved by the hand of the Lord, that he might preserve his father, Jacob, and all his household
    from perishing with famine.

### 1 nephi 11:31

before:
    And he spake unto me again, saying:
    Look!
    And I looked,
    and I beheld the Lamb of God going forth among the children of men.
    And I beheld multitudes of people who were sick, and who were afflicted with all manner of diseases, and with devils
    and unclean spirits;
    and the angel spake and showed all these things unto me.
    And they were healed by the power of the Lamb of God;
    and the devils and the unclean spirits were cast out.

after:
    And he spake unto me again, saying:
    Look!
    And I looked,
    and I beheld the Lamb of God going forth among the children of men.
    And I beheld multitudes of people who were sick,
    and who were afflicted with all manner of diseases, and with devils
    and unclean spirits;
    and the angel spake and showed all these things unto me.
    And they were healed by the power of the Lamb of God;
    and the devils and the unclean spirits were cast out.

### 1 nephi 16:38

before:
    Now, he says that the Lord has talked with him,
    and also that angels have ministered unto him.
    But behold, we know that he lies unto us;
    and he tells us these things,
    and he worketh many things by his cunning arts,
    that he may deceive our eyes,
    thinking, perhaps, that he may lead us away into some strange wilderness;
    and after he has led us away,
    he has thought to make himself a king and a ruler over us, that he may do with us according to his will and pleasure.
    And after this manner did
    my brother Laman stir up their hearts to anger.

after:
    Now, he says that the Lord has talked with him,
    and also that angels have ministered unto him.
    But behold, we know that he lies unto us;
    and he tells us these things,
    and he worketh many things by his cunning arts,
    that he may deceive our eyes, thinking, perhaps, that he may lead us away into some strange wilderness;
    and after he has led us away,
    he has thought to make himself a king and a ruler over us, that he may do with us according to his will and pleasure.
    And after this manner did
    my brother Laman stir up their hearts to anger.

### 1 nephi 19:4

before:
    Wherefore, I, Nephi,
    did make a record
    upon the other plates, which gives an account, or which gives a greater account of the wars and contentions and destructions of my people.
    And this have I done, and commanded my people what they should do
    after I was gone;
    and that these plates should be handed down from one generation to another, or from one prophet to another, until further commandments of the Lord.

after:
    Wherefore, I, Nephi,
    did make a record upon the other plates, which gives an account,
    or which gives a greater account of the wars and contentions and destructions of my people.
    And this have I done, and commanded my people what they should do
    after I was gone;
    and that these plates should be handed down from one generation to another, or from one prophet to another, until further commandments of the Lord.

### 1 nephi 19:23

before:
    And I did read many things unto them which were written in the books of Moses;
    but that I might more fully persuade them to believe in the Lord their Redeemer
    I did read unto them that which was written by the prophet Isaiah;
    for I did liken all scriptures unto us, that it might be for our profit and learning.

after:
    And I did read many things unto them which were written in the books of Moses;
    but that I might more fully persuade them to believe in the Lord their Redeemer
    I did read unto them that which was written by the prophet Isaiah;
    for I did liken all scriptures unto us,
    that it might be for our profit and learning.

### 2 nephi 1:14

before:
    Awake! and arise from the dust,
    and hear the words of a trembling parent, whose limbs ye must soon lay down in the cold and silent grave, from whence no traveler can return;
    a few more days
    and I go the way of all the earth.

after:
    Awake!
    and arise from the dust,
    and hear the words of a trembling parent, whose limbs ye must soon lay down in the cold and silent grave, from whence no traveler can return;
    a few more days
    and I go the way of all the earth.

### 2 nephi 2:13

before:
    And if ye shall say there is no law,
    ye shall also say there is no sin.
    If ye shall say there is no sin,
    ye shall also say there is no righteousness.
    And if there be no righteousness
    there be no happiness.
    And if there be no righteousness nor happiness
    there be no punishment nor misery.
    And if these things are not
    there is no God.
    And if there is no God
    we are not,
    neither the earth;
    for there could have been no creation of things,
    neither to act
    nor to be acted upon;
    wherefore, all things must have vanished away.

after:
    And if ye shall say there is no law,
    ye shall also say there is no sin.
    If ye shall say there is no sin,
    ye shall also say there is no righteousness.
    And if there be no righteousness
    there be no happiness.
    And if there be no righteousness nor happiness
    there be no punishment nor misery.
    And if these things are not
    there is no God.
    And if there is no God we are not, neither the earth; for there could have been no creation of things,
    neither to act
    nor to be acted upon;
    wherefore, all things must have vanished away.

### 2 nephi 4:15

before:
    And upon these I write the things of my soul,
    and many of the scriptures which are engraven upon the plates of brass. For
    my soul delighteth in the scriptures,
    and my heart pondereth them,
    and writeth them for the learning and the profit of my children.

after:
    And upon these I write the things of my soul,
    and many of the scriptures which are engraven upon the plates of brass.
    For my soul delighteth in the scriptures,
    and my heart pondereth them,
    and writeth them for the learning and the profit of my children.

### 2 nephi 6:5

before:
    And now, the words which I shall read are they which Isaiah spake concerning all the house of Israel;
    wherefore, they may be likened unto you,
    for ye are of the house of Israel.
    And there are many things which have been spoken by Isaiah which may be likened unto you,
    because ye are of the house of Israel.

after:
    And now, the words which I shall read are they which Isaiah spake concerning all the house of Israel;
    wherefore, they may be likened unto you, for ye are of the house of Israel.
    And there are many things which have been spoken by Isaiah which may be likened unto you, because ye are of the house of Israel.

### 2 nephi 6:11

before:
    Wherefore, after they are driven to and fro, for thus saith the angel,
    many shall be afflicted in the flesh,
    and shall not be suffered to perish,
    because of the prayers of the faithful;
    they shall be scattered, and smitten, and hated;
    nevertheless, the Lord will be merciful unto them, that when they shall come to the knowledge of their Redeemer,
    they shall be gathered together again to the lands of their inheritance.

after:
    Wherefore, after they are driven to and fro, for thus saith the angel,
    many shall be afflicted in the flesh,
    and shall not be suffered to perish,
    because of the prayers of the faithful;
    they shall be scattered, and smitten, and hated;
    nevertheless, the Lord will be merciful unto them,
    that when they shall come to the knowledge of their Redeemer,
    they shall be gathered together again to the lands of their inheritance.

### 2 nephi 9:13

before:
    O how great the plan of our God!
    For on the other hand, the paradise of God must deliver up the spirits of the righteous,
    and the grave deliver up the body of the righteous;
    and the spirit and the body is restored to itself again,
    and all men become incorruptible, and immortal,
    and they are living souls, having a perfect knowledge like unto us in the flesh,
    save it be that our knowledge shall be perfect.

after:
    O how great the plan of our God! For on the other hand, the paradise of God must deliver up the spirits of the righteous,
    and the grave deliver up the body of the righteous;
    and the spirit and the body is restored to itself again,
    and all men become incorruptible, and immortal,
    and they are living souls, having a perfect knowledge like unto us in the flesh,
    save it be that our knowledge shall be perfect.

### 2 nephi 9:30

before:
    But wo unto the rich, who are rich as to the things of the world.
    For because they are rich
    they despise the poor,
    and they persecute the meek,
    and their hearts are upon their treasures;
    wherefore, their treasure is their god.
    And behold, their treasure shall perish with them also.

after:
    But wo unto the rich, who are rich as to the things of the world. For because they are rich
    they despise the poor,
    and they persecute the meek,
    and their hearts are upon their treasures;
    wherefore, their treasure is their god.
    And behold, their treasure shall perish with them also.

### 2 nephi 20:1

before:
    Wo unto them that decree unrighteous decrees, and that write grievousness which they have prescribed;

after:
    Wo unto them that decree unrighteous decrees,
    and that write grievousness which they have prescribed;

### 2 nephi 25:3

before:
    Wherefore, I write unto my people, unto all those that shall receive
    hereafter these things which I write, that they may know the judgments of God, that they come upon all nations,
    according to the word which he hath spoken.

after:
    Wherefore, I write unto my people,
    unto all those that shall receive hereafter these things which I write, that they may know the judgments of God, that they come upon all nations,
    according to the word which he hath spoken.

### 2 nephi 25:20

before:
    And now, my brethren, I have spoken plainly that ye cannot err.
    And as the Lord God liveth
    that brought Israel up out of the land of Egypt,
    and gave unto Moses power that he should heal the nations
    after they had been bitten by the poisonous serpents,
    if they would cast their eyes unto the serpent which he did raise up before them,
    and also gave him power that he should smite the rock
    and the water should come forth;
    yea, behold I say unto you, that as these things are true,
    and as the Lord God liveth,
    there is none other name given under heaven
    save it be this Jesus Christ, of which I have spoken, whereby man can be saved.

after:
    And now, my brethren, I have spoken plainly that ye cannot err.
    And as the Lord God liveth
    that brought Israel up out of the land of Egypt,
    and gave unto Moses power that he should heal the nations
    after they had been bitten by the poisonous serpents,
    if they would cast their eyes unto the serpent which he did raise up before them,
    and also gave him power that he should smite the rock
    and the water should come forth;
    yea, behold I say unto you, that as these things are true, and as the Lord God liveth,
    there is none other name given under heaven
    save it be this Jesus Christ, of which I have spoken, whereby man can be saved.

### 2 nephi 26:30

before:
    Behold, the Lord hath forbidden this thing;
    wherefore, the Lord God hath given a commandment that all men should have charity,
    which charity is love.
    And except they should have charity
    they were nothing.
    Wherefore, if they should have charity
    they would not suffer the laborer in Zion to perish.

after:
    Behold, the Lord hath forbidden this thing;
    wherefore, the Lord God hath given a commandment that all men should have charity,
    which charity is love.
    And except they should have charity they were nothing.
    Wherefore, if they should have charity
    they would not suffer the laborer in Zion to perish.

### 2 nephi 27:27

before:
    And wo unto them that seek deep to hide their counsel from the Lord!
    And their works are in the dark;
    and they say:
    Who seeth us,
    and who knoweth us?
    And they also say:
    Surely, your turning of things upside down shall be esteemed as the potter's clay.
    But behold, I will show unto them, saith the Lord of Hosts, that I know all their works.
    For shall the work say of him that made it,
    he made me not? Or shall the thing framed
    say of him that framed it,
    he had no understanding?

after:
    And wo unto them that seek deep to hide their counsel from the Lord!
    And their works are in the dark;
    and they say:
    Who seeth us,
    and who knoweth us?
    And they also say:
    Surely, your turning of things upside down shall be esteemed as the potter's clay.
    But behold, I will show unto them, saith the Lord of Hosts, that I know all their works. For shall the work say of him that made it,
    he made me not?
    Or shall the thing framed say of him that framed it, he had no understanding?

### 2 nephi 29:11

before:
    For I command all men, both in the east
    and in the west,
    and in the north, and in the south, and in the islands of the sea, that they shall write the words which I speak unto them; for out of the books which shall be written I will judge the world,
    every man according to their works, according to that which is written.

after:
    For I command all men, both in the east and in the west,
    and in the north, and in the south, and in the islands of the sea,
    that they shall write the words which I speak unto them; for out of the books which shall be written I will judge the world,
    every man according to their works, according to that which is written.

### 2 nephi 30:1

before:
    And now behold, my beloved brethren,
    I would speak unto you; for I, Nephi, would not suffer that ye should suppose that ye are more righteous than the Gentiles shall be.
    For behold, except ye shall keep the commandments of God
    ye shall all likewise perish;
    and because of the words which have been spoken ye need not suppose that the Gentiles are utterly destroyed.

after:
    And now behold, my beloved brethren,
    I would speak unto you; for I, Nephi, would not suffer that ye should suppose that ye are more righteous than the Gentiles shall be.
    For behold, except ye shall keep the commandments of God ye shall all likewise perish;
    and because of the words which have been spoken ye need not suppose that the Gentiles are utterly destroyed.

### 2 nephi 33:9

before:
    I also have charity for the Gentiles. But behold, for none of these can I hope except they shall be reconciled unto Christ,
    and enter into the narrow gate,
    and walk in the strait path which leads to life,
    and continue in the path until the end of the day of probation.

after:
    I also have charity for the Gentiles.
    But behold, for none of these can I hope except they shall be reconciled unto Christ,
    and enter into the narrow gate,
    and walk in the strait path which leads to life,
    and continue in the path until the end of the day of probation.

### jacob 1:2

before:
    And he gave me, Jacob,
    a commandment that I should write upon these plates a few of the things which I considered to be most precious; that I should not touch, save it were lightly,
    concerning the history of this people which are called the people of Nephi.

after:
    And he gave me, Jacob,
    a commandment that I should write upon these plates a few of the things which I considered to be most precious;
    that I should not touch, save it were lightly, concerning the history of this people which are called the people of Nephi.

### jacob 2:2

before:
    Now, my beloved brethren,
    I, Jacob, according to the responsibility which I am under to God, to magnify mine office with soberness, and that I might rid my garments of your sins,
    I come up into the temple this day that I might declare unto you the word of God.

after:
    Now, my beloved brethren, I, Jacob, according to the responsibility which I am under to God, to magnify mine office with soberness,
    and that I might rid my garments of your sins,
    I come up into the temple this day that I might declare unto you the word of God.

### jacob 4:7

before:
    Nevertheless, the Lord God showeth us our weakness that we may know that it is by his grace, and his great condescensions unto the children of men, that we have power to do these things.

after:
    Nevertheless, the Lord God showeth us our weakness that we may know that it is by his grace,
    and his great condescensions unto the children of men,
    that we have power to do these things.

### mosiah 1:6

before:
    O my sons,
    I would that ye should remember that these sayings are true,
    and also that these records are true.
    And behold, also the plates of Nephi,
    which contain the records and the sayings of our fathers from the time they left Jerusalem until now,
    and they are true;
    and we can know of their surety because we have them before our eyes.

after:
    O my sons,
    I would that ye should remember that these sayings are true,
    and also that these records are true.
    And behold, also the plates of Nephi, which contain the records and the sayings of our fathers from the time they left Jerusalem until now,
    and they are true;
    and we can know of their surety because we have them before our eyes.

### mosiah 1:10

before:
    Therefore, he had Mosiah brought before him;
    and these are the words which he spake unto him, saying:
    My son, I would that ye should make a proclamation throughout all this land among all this people, or the people of Zarahemla,
    and the people of Mosiah who dwell in the land, that thereby they may be gathered together;
    for on the morrow I shall proclaim unto this my people out of mine own mouth that thou art a king
    and a ruler over this people,
    whom the Lord our God hath given us.

after:
    Therefore, he had Mosiah brought before him;
    and these are the words which he spake unto him, saying:
    My son, I would that ye should make a proclamation throughout all this land among all this people, or the people of Zarahemla,
    and the people of Mosiah
    who dwell in the land,
    that thereby they may be gathered together;
    for on the morrow I shall proclaim unto this my people out of mine own mouth that thou art a king
    and a ruler over this people,
    whom the Lord our God hath given us.

### mosiah 2:4

before:
    And also that they might give thanks to the Lord their God,
    who had brought them out of the land of Jerusalem,
    and who had delivered them out of the hands of their enemies,
    and had appointed just men to be their teachers, and also a just man
    to be their king,
    who had established peace in the land of Zarahemla,
    and who had taught them to keep the commandments of God, that they might rejoice
    and be filled with love towards God and all men.

after:
    And also that they might give thanks to the Lord their God, who had brought them out of the land of Jerusalem,
    and who had delivered them out of the hands of their enemies,
    and had appointed just men to be their teachers, and also a just man
    to be their king,
    who had established peace in the land of Zarahemla,
    and who had taught them to keep the commandments of God, that they might rejoice
    and be filled with love towards God and all men.

### mosiah 2:10

before:
    I have not commanded you to come up hither that ye should fear me, or that ye should think that I of myself am more than a mortal man.

after:
    I have not commanded you to come up hither that ye should fear me,
    or that ye should think that I of myself am more than a mortal man.

### mosiah 2:33

before:
    For behold, there is a wo pronounced upon him who listeth to obey that spirit;
    for if he listeth to obey him, and remaineth
    and dieth in his sins,
    the same drinketh damnation to his own soul;
    for he receiveth for his wages an everlasting punishment,
    having transgressed the law of God contrary to his own knowledge.

after:
    For behold, there is a wo pronounced upon him who listeth to obey that spirit;
    for if he listeth to obey him, and remaineth
    and dieth in his sins,
    the same drinketh
    damnation to his own soul;
    for he receiveth for his wages an everlasting punishment,
    having transgressed the law of God contrary to his own knowledge.

### mosiah 2:35

before:
    And also, all that has been spoken by our fathers until now. And behold, also, they spake that which was commanded them of the Lord;
    therefore, they are just and true.

after:
    And also, all that has been spoken by our fathers until now.
    And behold, also, they spake that which was commanded them of the Lord;
    therefore, they are just and true.

### mosiah 3:4

before:
    For the Lord hath heard thy prayers, and hath judged of thy righteousness,
    and hath sent me to declare unto thee that thou mayest rejoice; and that thou mayest declare unto thy people, that they may also be filled with joy.

after:
    For the Lord hath heard thy prayers, and hath judged of thy righteousness,
    and hath sent me to declare unto thee that thou mayest rejoice;
    and that thou mayest declare unto thy people, that they may also be filled with joy.

### mosiah 4:1

before:
    And now, it came to pass that when king Benjamin had made an end of speaking the words which had been delivered unto him
    by the angel of the Lord,
    that he cast his eyes round about on the multitude,
    and behold they had fallen to the earth,
    for the fear of the Lord had come upon them.

after:
    And now, it came to pass that when king Benjamin had made an end of speaking the words which had been delivered unto him by the angel of the Lord,
    that he cast his eyes round about on the multitude,
    and behold they had fallen to the earth,
    for the fear of the Lord had come upon them.

### mosiah 4:7

before:
    I say, that this is the man who receiveth salvation, through the atonement
    which was prepared from the foundation of the world for all mankind,
    which ever were since the fall of Adam, or who are,
    or who ever shall be, even unto the end of the world.

after:
    I say, that this is the man who receiveth salvation, through the atonement
    which was prepared from the foundation of the world for all mankind,
    which ever were since the fall of Adam,
    or who are,
    or who ever shall be, even unto the end of the world.

### mosiah 4:9

before:
    Believe in God; believe that he is, and that he created all things, both in heaven
    and in earth; believe that he has all wisdom, and all power, both in heaven
    and in earth; believe that man doth not comprehend all the things which the Lord can comprehend.

after:
    Believe in God; believe that he is,
    and that he created all things, both in heaven and in earth;
    believe that he has all wisdom, and all power, both in heaven
    and in earth; believe that man doth not comprehend all the things which the Lord can comprehend.

### mosiah 5:2

before:
    And they all cried with one voice, saying:
    Yea, we believe all the words which thou hast spoken unto us;
    and also, we know of their surety and truth, because of the Spirit of the Lord Omnipotent,
    which has wrought a mighty change in us, or in our hearts,
    that we have no more disposition to do evil,
    but to do good continually.

after:
    And they all cried with one voice, saying:
    Yea, we believe all the words which thou hast spoken unto us;
    and also, we know of their surety and truth, because of the Spirit of the Lord Omnipotent, which has wrought a mighty change in us,
    or in our hearts,
    that we have no more disposition to do evil,
    but to do good continually.

### mosiah 5:5

before:
    And we are willing to enter into a covenant with our God
    to do his will,
    and to be obedient to his commandments in all things that he shall command us, all the remainder of our days, that we may not bring upon ourselves a never-ending torment,
    as has been spoken by the angel,
    that we may not drink out of the cup of the wrath of God.

after:
    And we are willing to enter into a covenant with our God
    to do his will,
    and to be obedient to his commandments in all things that he shall command us, all the remainder of our days,
    that we may not bring upon ourselves a never-ending torment,
    as has been spoken by the angel,
    that we may not drink out of the cup of the wrath of God.

### mosiah 6:2

before:
    And it came to pass that there was not one soul,
    except it were little children, but who had entered into the covenant
    and had taken upon them the name of Christ.

after:
    And it came to pass that there was not one soul,
    except it were little children,
    but who had entered into the covenant
    and had taken upon them the name of Christ.

### mosiah 7:23

before:
    And now, is not this grievous to be borne? And is not this, our affliction, great?
    Now behold, how great reason we have to mourn.

after:
    And now, is not this grievous to be borne?
    And is not this, our affliction, great?
    Now behold, how great reason we have to mourn.

### mosiah 7:28

before:
    And now, because he said this, they did put him to death;
    and many more things did they do which brought down the wrath of God upon them.
    Therefore, who wondereth that they are in bondage, and that they are smitten with sore afflictions?

after:
    And now, because he said this, they did put him to death;
    and many more things did they do which brought down the wrath of God upon them.
    Therefore, who wondereth that they are in bondage,
    and that they are smitten with sore afflictions?

### mosiah 8:14

before:
    And behold, the king of the people who are in the land of Zarahemla is the man that is commanded to do these things, and who has this high gift from God.

after:
    And behold, the king of the people who are in the land of Zarahemla is the man that is commanded to do these things,
    and who has this high gift from God.

### mosiah 13:33

before:
    For behold, did not Moses prophesy unto them concerning the coming of the Messiah, and that God should redeem his people?
    Yea, and even all the prophets who have prophesied ever since the world began--have they not spoken more or less concerning these things?

after:
    For behold, did not Moses prophesy unto them concerning the coming of the Messiah,
    and that God should redeem his people?
    Yea, and even all the prophets who have prophesied ever since the world began--have they not spoken more or less concerning these things?

### mosiah 18:19

before:
    And he commanded them that they should teach nothing
    save it were the things which he had taught, and which had been spoken by the mouth of the holy prophets.

after:
    And he commanded them that they should teach nothing
    save it were the things which he had taught,
    and which had been spoken by the mouth of the holy prophets.

### mosiah 19:19

before:
    Now they had sworn in their hearts that they would return to the land of Nephi, and if their wives and their children were slain,
    and also those that had tarried with them,
    that they would seek revenge,
    and also perish with them.

after:
    Now they had sworn in their hearts that they would return to the land of Nephi,
    and if their wives and their children were slain,
    and also those that had tarried with them,
    that they would seek revenge,
    and also perish with them.

### mosiah 19:22

before:
    And it came to pass that they were about to return to the land of Nephi,
    and they met the men of Gideon.
    And the men of Gideon told them of all that had happened to their wives
    and their children;
    and that the Lamanites had granted unto them that they might possess the land by paying a tribute to the Lamanites of one half of all they possessed.

after:
    And it came to pass that they were about to return to the land of Nephi,
    and they met the men of Gideon.
    And the men of Gideon told them of all that had happened to their wives and their children;
    and that the Lamanites had granted unto them that they might possess the land by paying a tribute to the Lamanites of one half of all they possessed.

### mosiah 21:23

before:
    And the king having been without the gates of the city with his guard,
    discovered Ammon and his brethren;
    and supposing them to be priests of Noah
    therefore he caused that they should be taken, and bound, and cast into prison.
    And had they been the priests of Noah
    he would have caused that they should be put to death.

after:
    And the king having been without the gates of the city with his guard,
    discovered Ammon and his brethren;
    and supposing them to be priests of Noah
    therefore he caused that they should be taken, and bound, and cast into prison.
    And had they been the priests of Noah he would have caused that they should be put to death.

### mosiah 27:22

before:
    And he caused that the priests should assemble themselves together;
    and they began to fast,
    and to pray to the Lord their God that he would open the mouth of Alma,
    that he might speak, and also that his limbs might receive their strength--
    that the eyes of the people might be opened to see
    and know of the goodness and glory of God.

after:
    And he caused that the priests should assemble themselves together;
    and they began to fast,
    and to pray to the Lord their God that he would open the mouth of Alma,
    that he might speak,
    and also that his limbs might receive their strength--
    that the eyes of the people might be opened to see
    and know of the goodness and glory of God.

### mosiah 29:7

before:
    And now if there should be another appointed in his stead, behold I fear there would rise contentions among you.
    And who knoweth but what my son, to whom the kingdom doth belong, should turn to be angry
    and draw away a part of this people after him,
    which would cause wars and contentions among you, which would be the cause of shedding much blood
    and perverting the way of the Lord,
    yea, and destroy the souls of many people.

after:
    And now if there should be another appointed in his stead, behold I fear there would rise contentions among you.
    And who knoweth
    but what my son, to whom the kingdom doth belong, should turn to be angry
    and draw away a part of this people after him, which would cause wars
    and contentions among you, which would be the cause of shedding much blood
    and perverting the way of the Lord,
    yea, and destroy the souls of many people.

### mosiah 29:25

before:
    Therefore, choose you by the voice of this people, judges,
    that ye may be judged according to the laws which have been given you by our fathers,
    which are correct,
    and which were given them by the hand of the Lord.

after:
    Therefore, choose you by the voice of this people, judges,
    that ye may be judged according to the laws which have been given you by our fathers, which are correct,
    and which were given them by the hand of the Lord.

### mosiah 29:30

before:
    And I command you to do these things in the fear of the Lord;
    and I command you to do these things, and that ye have no king; that if these people commit sins and iniquities
    they shall be answered upon their own heads.

after:
    And I command you to do these things in the fear of the Lord;
    and I command you to do these things,
    and that ye have no king;
    that if these people commit sins and iniquities
    they shall be answered upon their own heads.

### mosiah 29:34

before:
    And he told them that these things ought not to be; but that the burden should come upon all the people,
    that every man might bear his part.

after:
    And he told them that these things ought not to be;
    but that the burden should come upon all the people,
    that every man might bear his part.

### alma 1:21

before:
    Now there was a strict law among the people of the church, that there should not any man, belonging to the church, arise and persecute those that did not belong to the church, and that there should be no persecution among themselves.

after:
    Now there was a strict law among the people of the church, that there should not any man, belonging to the church, arise and persecute those that did not belong to the church,
    and that there should be no persecution among themselves.

### alma 3:1

before:
    And it came to pass that the Nephites who were not slain by the weapons of war,
    after having buried those who had been slain--
    now the number of the slain were not numbered, because of the greatness of their number
    --after they had finished burying their dead
    they all returned to their lands, and to their houses, and their wives, and their children.

after:
    And it came to pass that the Nephites who were not slain by the weapons of war,
    after having buried those who had been slain--now the number of the slain were not numbered, because of the greatness of their number
    --after they had finished burying their dead
    they all returned to their lands, and to their houses, and their wives, and their children.

### alma 5:17

before:
    Or do ye imagine to yourselves that ye can lie unto the Lord in that day, and say
    --Lord, our works have been righteous works upon the face of the earth--
    and that he will save you?

after:
    Or do ye imagine to yourselves that ye can lie unto the Lord in that day, and say
    --Lord, our works have been righteous works upon the face of the earth
    --and that he will save you?

### alma 9:28

before:
    Therefore, prepare ye the way of the Lord, for the time is at hand
    that all men shall reap a reward of their works,
    according to that which they have been--
    if they have been righteous
    they shall reap the salvation of their souls, according to the power and deliverance of Jesus Christ;
    and if they have been evil
    they shall reap the damnation of their souls, according to the power and captivation of the devil.

after:
    Therefore, prepare ye the way of the Lord, for the time is at hand
    that all men shall reap a reward of their works,
    according to that which they have been--if they have been righteous
    they shall reap the salvation of their souls, according to the power and deliverance of Jesus Christ;
    and if they have been evil
    they shall reap the damnation of their souls, according to the power and captivation of the devil.

### alma 19:4

before:
    And she said unto him:
    The servants of my husband have made it known unto me that thou art a prophet of a holy God, and that thou hast power to do many mighty works
    in his name;

after:
    And she said unto him:
    The servants of my husband have made it known unto me that thou art a prophet of a holy God,
    and that thou hast power to do many mighty works in his name;

### alma 20:24

before:
    Now when Ammon saw that he had wrought upon the old king according to his desire,
    he said unto him:
    If thou wilt grant that my brethren may be cast out of prison, and also that Lamoni may retain his kingdom,
    and that ye be not displeased with him,
    but grant that he may do according to his own desires in whatsoever thing he thinketh,
    then will I spare thee;
    otherwise I will smite thee to the earth.

after:
    Now when Ammon saw that he had wrought upon the old king according to his desire,
    he said unto him:
    If thou wilt grant that my brethren may be cast out of prison,
    and also that Lamoni may retain his kingdom,
    and that ye be not displeased with him,
    but grant that he may do according to his own desires in whatsoever thing he thinketh,
    then will I spare thee;
    otherwise I will smite thee to the earth.

### alma 22:18

before:
    O God, Aaron hath told me that there is a God;
    and if there is a God,
    and if thou art God,
    wilt thou make thyself known unto me,
    and I will give away all my sins to know thee, and that I may be raised from the dead,
    and be saved at the last day.
    And now when the king had said these words,
    he was struck
    as if he were dead.

after:
    O God, Aaron hath told me that there is a God;
    and if there is a God,
    and if thou art God,
    wilt thou make thyself known unto me,
    and I will give away all my sins to know thee,
    and that I may be raised from the dead,
    and be saved at the last day.
    And now when the king had said these words,
    he was struck
    as if he were dead.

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
    And it came to pass that the king sent a proclamation throughout all the land, amongst all his people who were in all his land, who were in all the regions round about, which was bordering
    even to the sea, on the east and on the west,
    and which was divided from the land of Zarahemla
    by a narrow strip of wilderness, which ran from the sea east
    even to the sea west, and round about on the borders of the seashore,
    and the borders of the wilderness which was on the north by the land of Zarahemla,
    through the borders of Manti, by the head of the river Sidon, running from the east towards the west
    --and thus were the Lamanites
    and the Nephites divided.

### alma 24:18

before:
    And this they did,
    it being in their view a testimony to God, and also to men, that they never would use weapons again
    for the shedding of man's blood;
    and this they did, vouching and covenanting with God, that rather than shed the blood of their brethren they would give up their own lives;
    and rather than take away from a brother they would give unto him;
    and rather than spend their days in idleness they would labor abundantly with their hands.

after:
    And this they did,
    it being in their view a testimony to God, and also to men,
    that they never would use weapons again for the shedding of man's blood;
    and this they did, vouching and covenanting with God,
    that rather than shed the blood of their brethren they would give up their own lives;
    and rather than take away from a brother they would give unto him;
    and rather than spend their days in idleness they would labor abundantly with their hands.

### alma 25:6

before:
    For many of them,
    after having suffered much loss and so many afflictions,
    began to be stirred up in remembrance of the words which Aaron and his brethren had preached to them in their land;
    therefore they began to disbelieve the traditions of their fathers,
    and to believe in the Lord, and that he gave great power unto the Nephites;
    and thus there were many of them converted in the wilderness.

after:
    For many of them,
    after having suffered much loss and so many afflictions,
    began to be stirred up in remembrance of the words which Aaron and his brethren had preached to them in their land;
    therefore they began to disbelieve the traditions of their fathers,
    and to believe in the Lord,
    and that he gave great power unto the Nephites;
    and thus there were many of them converted in the wilderness.

### alma 25:12

before:
    And he said unto the priests of Noah that their seed should cause many to be put to death,
    in the like manner as he was,
    and that they should be scattered abroad and slain,
    even as a sheep having no shepherd is driven and slain by wild beasts;
    and now behold, these words were verified,
    for they were driven by the Lamanites,
    and they were hunted,
    and they were smitten.

after:
    And he said unto the priests of Noah that their seed should cause many to be put to death,
    in the like manner as he was,
    and that they should be scattered abroad and slain,
    even as a sheep having no shepherd is driven and slain by wild beasts;
    and now behold, these words were verified, for they were driven by the Lamanites,
    and they were hunted,
    and they were smitten.

### alma 30:13

before:
    O ye that are bound down
    under a foolish and a vain hope, why do ye yoke yourselves with such foolish things?
    Why do ye look for a Christ?
    For no man can know of anything which is to come.

after:
    O ye that are bound down under a foolish and a vain hope,
    why do ye yoke yourselves with such foolish things?
    Why do ye look for a Christ? For no man can know of anything which is to come.

### alma 30:27

before:
    And thus ye lead away this people after the foolish traditions of your fathers,
    and according to your own desires;
    and ye keep them down,
    even as it were in bondage,
    that ye may glut yourselves with the labors of their hands,
    that they durst not look up with boldness,
    and that they durst not enjoy their rights and privileges.

after:
    And thus ye lead away this people after the foolish traditions of your fathers,
    and according to your own desires;
    and ye keep them down,
    even as it were in bondage, that ye may glut yourselves with the labors of their hands,
    that they durst not look up with boldness,
    and that they durst not enjoy their rights and privileges.

### alma 30:59

before:
    And it came to pass that as he went forth among the people,
    yea, among a people who had separated themselves from the Nephites
    and called themselves Zoramites,
    being led by a man whose name was Zoram--
    and as he went forth amongst them, behold, he was run upon and trodden down,
    even until he was dead.

after:
    And it came to pass that as he went forth among the people,
    yea, among a people who had separated themselves from the Nephites
    and called themselves Zoramites,
    being led by a man whose name was Zoram
    --and as he went forth amongst them, behold, he was run upon and trodden down,
    even until he was dead.

### alma 31:1

before:
    Now it came to pass that after the end of Korihor, Alma having received tidings that the Zoramites were perverting the ways of the Lord, and that Zoram, who was their leader, was leading the hearts of the people
    to bow down to dumb idols,
    his heart again began to sicken because of the iniquity of the people.

after:
    Now it came to pass that after the end of Korihor, Alma having received tidings that the Zoramites were perverting the ways of the Lord,
    and that Zoram, who was their leader, was leading the hearts of the people
    to bow down to dumb idols,
    his heart again began to sicken because of the iniquity of the people.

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

### alma 33:22

before:
    If so, wo shall come upon you;
    but if not so, then cast about your eyes
    and begin to believe in the Son of God, that he will come to redeem his people,
    and that he shall suffer and die to atone for their sins;
    and that he shall rise again from the dead, which shall bring to pass the resurrection, that all men shall stand before him,
    to be judged at the last and judgment day, according to their works.

after:
    If so, wo shall come upon you;
    but if not so, then cast about your eyes
    and begin to believe in the Son of God, that he will come to redeem his people,
    and that he shall suffer and die to atone for their sins;
    and that he shall rise again from the dead, which shall bring to pass the resurrection,
    that all men shall stand before him,
    to be judged at the last and judgment day, according to their works.

### alma 34:37

before:
    And now, my beloved brethren,
    I desire that ye should remember these things, and that ye should work out your salvation with fear before God,
    and that ye should no more deny the coming of Christ;

after:
    And now, my beloved brethren, I desire that ye should remember these things,
    and that ye should work out your salvation with fear before God,
    and that ye should no more deny the coming of Christ;

### alma 34:40

before:
    And now my beloved brethren,
    I would exhort you to have patience, and that ye bear with all manner of afflictions;
    that ye do not revile against those who do cast you out because of your exceeding poverty, lest ye become sinners like unto them;

after:
    And now my beloved brethren, I would exhort you to have patience,
    and that ye bear with all manner of afflictions;
    that ye do not revile against those who do cast you out because of your exceeding poverty, lest ye become sinners like unto them;

### alma 37:45

before:
    And now I say, is there not a type in this thing?
    For just as surely as this director did bring our fathers, by following its course, to the promised land,
    shall the words of Christ, if we follow their course, carry us beyond this vale of sorrow
    into a far better land of promise.

after:
    And now I say, is there not a type in this thing? For just as surely as this director did bring our fathers, by following its course, to the promised land,
    shall the words of Christ, if we follow their course, carry us beyond this vale of sorrow
    into a far better land of promise.

### alma 40:11

before:
    Now, concerning the state of the soul between death and the resurrection--Behold, it has been made known unto me by an angel, that the spirits of all men, as soon as they are departed from this mortal body,
    yea, the spirits of all men,
    whether they be good or evil,
    are taken home to that God who gave them life.

after:
    Now, concerning the state of the soul between death and the resurrection--Behold, it has been made known unto me by an angel,
    that the spirits of all men, as soon as they are departed from this mortal body,
    yea, the spirits of all men,
    whether they be good or evil,
    are taken home to that God who gave them life.

### alma 42:31

before:
    And now, O my son, ye are called of God to preach the word unto this people. And now, my son, go thy way,
    declare the word with truth and soberness,
    that thou mayest bring souls unto repentance,
    that the great plan of mercy may have claim upon them.
    And may God grant unto you
    even according to my words.
    Amen.

after:
    And now, O my son, ye are called of God to preach the word unto this people.
    And now, my son, go thy way,
    declare the word with truth and soberness,
    that thou mayest bring souls unto repentance,
    that the great plan of mercy may have claim upon them.
    And may God grant unto you
    even according to my words.
    Amen.

### alma 43:9

before:
    And now the design of the Nephites was to support their lands, and their houses, and their wives, and their children,
    that they might preserve them from the hands of their enemies;
    and also that they might preserve their rights and their privileges,
    yea, and also their liberty,
    that they might worship God according to their desires.

after:
    And now the design of the Nephites was to support their lands,
    and their houses, and their wives, and their children,
    that they might preserve them from the hands of their enemies;
    and also that they might preserve their rights and their privileges,
    yea, and also their liberty,
    that they might worship God according to their desires.

### alma 44:7

before:
    And now, if ye do not this, behold, ye are in our hands,
    and I will command my men that they shall fall upon you,
    and inflict the wounds of death in your bodies, that ye may become extinct;
    and then we will see who shall have power over this people;
    yea, we will see who shall be brought into bondage.

after:
    And now, if ye do not this, behold, ye are in our hands,
    and I will command my men that they shall fall upon you,
    and inflict the wounds of death in your bodies,
    that ye may become extinct;
    and then we will see who shall have power over this people;
    yea, we will see who shall be brought into bondage.

### alma 46:29

before:
    And it came to pass that when Amalickiah saw that the people of Moroni were more numerous than the Amalickiahites
    --and he also saw that his people were doubtful concerning the justice of the cause in which they had undertaken
    --therefore, fearing that he should not gain the point,
    he took those of his people who would and departed into the land of Nephi.

after:
    And it came to pass that when Amalickiah saw that the people of Moroni were more numerous than the Amalickiahites--and he also saw that his people were doubtful concerning the justice of the cause in which they had undertaken--therefore,
    fearing that he should not gain the point,
    he took those of his people who would and departed into the land of Nephi.

### alma 46:40

before:
    And there were some who died with fevers, which at some seasons of the year were very frequent in the land--but not so much so with fevers,
    because of the excellent qualities of the many plants and roots which God had prepared to remove the cause of diseases, to which men were subject by the nature of the climate--

after:
    And there were some who died with fevers, which at some seasons of the year were very frequent in the land--but not so much so with fevers, because of the excellent qualities of the many plants and roots which God had prepared to remove the cause of diseases, to which men were subject by the nature of the climate--

### alma 51:13

before:
    And it came to pass that when the men who were called king-men had heard that the Lamanites were coming down to battle against them,
    they were glad in their hearts;
    and they refused to take up arms,
    for they were so wroth
    with the chief judge, and also with the people of liberty, that they would not take up arms to defend their country.

after:
    And it came to pass that when the men who were called king-men had heard that the Lamanites were coming down to battle against them,
    they were glad in their hearts;
    and they refused to take up arms,
    for they were so wroth with the chief judge, and also with the people of liberty,
    that they would not take up arms to defend their country.

### alma 52:10

before:
    And Moroni also sent unto him,
    desiring him that he would be faithful in maintaining that quarter of the land,
    and that he would seek every opportunity to scourge the Lamanites in that quarter, as much as was in his power,
    that perhaps he might take again by stratagem or some other way
    those cities which had been taken out of their hands;
    and that he also would fortify and strengthen the cities round about, which had not fallen into the hands of the Lamanites.

after:
    And Moroni also sent unto him, desiring him that he would be faithful in maintaining that quarter of the land,
    and that he would seek every opportunity to scourge the Lamanites in that quarter, as much as was in his power, that perhaps he might take again by stratagem
    or some other way
    those cities which had been taken out of their hands;
    and that he also would fortify and strengthen the cities round about, which had not fallen into the hands of the Lamanites.

### alma 52:19

before:
    And in the commencement of the twenty and eighth year, Moroni and Teancum and many of the chief captains held a council of war--what they should do to cause the Lamanites to come out against them
    to battle; or that they might by some means flatter them out of their strongholds,
    that they might gain advantage over them
    and take again the city of Mulek.

after:
    And in the commencement of the twenty and eighth year, Moroni and Teancum and many of the chief captains held a council of war--what they should do to cause the Lamanites to come out against them to battle;
    or that they might by some means flatter them out of their strongholds,
    that they might gain advantage over them
    and take again the city of Mulek.

### alma 54:21

before:
    And as concerning that God whom ye say we have rejected,
    behold, we know not such a being;
    neither do ye;
    but if it so be that there is such a being,
    we know not but that he hath made us as well as you.

after:
    And as concerning that God whom ye say we have rejected,
    behold, we know not such a being;
    neither do ye;
    but if it so be that there is such a being,
    we know not
    but that he hath made us as well as you.

### alma 55:22

before:
    Now behold this was done in the night-time, so
    that when the Lamanites awoke in the morning
    they beheld that they were surrounded by the Nephites without,
    and that their prisoners were armed within.

after:
    Now behold this was done in the night-time, so that
    when the Lamanites awoke in the morning
    they beheld that they were surrounded by the Nephites without,
    and that their prisoners were armed within.

### alma 56:5

before:
    Therefore it sufficeth me that I tell you that two thousand of these young men have taken their weapons of war, and would that I should be their leader;
    and we have come forth to defend our country.

after:
    Therefore it sufficeth me that I tell you that two thousand of these young men have taken their weapons of war,
    and would that I should be their leader;
    and we have come forth to defend our country.

### alma 62:35

before:
    And thus they did encamp for the night.
    For behold, the Nephites and the Lamanites also were weary because of the greatness of the march;
    therefore they did not resolve upon any stratagem in the night-time,
    save it were Teancum;
    for he was exceedingly angry with Ammoron, insomuch
    that he considered that Ammoron, and Amalickiah
    his brother, had been the cause of this great and lasting war between them
    and the Lamanites, which had been the cause of so much war and bloodshed,
    yea, and so much famine.

after:
    And thus they did encamp for the night. For behold, the Nephites and the Lamanites also were weary because of the greatness of the march;
    therefore they did not resolve upon any stratagem in the night-time,
    save it were Teancum;
    for he was exceedingly angry with Ammoron, insomuch
    that he considered that Ammoron, and Amalickiah
    his brother, had been the cause of this great and lasting war between them
    and the Lamanites, which had been the cause of so much war and bloodshed,
    yea, and so much famine.

### helaman 2:5

before:
    Therefore he did flatter them, and also Kishkumen, that if they would place him in the judgment-seat
    he would grant unto those who belonged to his band that they should be placed in power and authority among the people;
    therefore Kishkumen sought to destroy Helaman.

after:
    Therefore he did flatter them,
    and also Kishkumen,
    that if they would place him in the judgment-seat
    he would grant unto those who belonged to his band that they should be placed in power and authority among the people;
    therefore Kishkumen sought to destroy Helaman.

### helaman 4:21

before:
    Yea, they began to remember the prophecies of Alma,
    and also the words of Mosiah;
    and they saw that they had been a stiffnecked people, and that they had set at naught the commandments of God;

after:
    Yea, they began to remember the prophecies of Alma,
    and also the words of Mosiah;
    and they saw that they had been a stiffnecked people,
    and that they had set at naught the commandments of God;

### helaman 5:12

before:
    And now, my sons, remember,
    remember that it is upon the rock of our Redeemer, who is Christ, the Son of God, that ye must build your foundation; that when the devil shall send forth his mighty winds,
    yea, his shafts in the whirlwind,
    yea, when all his hail and his mighty storm shall beat upon you,
    it shall have no power over you to drag you down to the gulf of misery
    and endless wo, because of the rock upon which ye are built, which is a sure foundation, a foundation
    whereon if men build
    they cannot fall.

after:
    And now, my sons, remember,
    remember that it is upon the rock of our Redeemer, who is Christ,
    the Son of God,
    that ye must build your foundation;
    that when the devil shall send forth his mighty winds,
    yea, his shafts in the whirlwind,
    yea, when all his hail and his mighty storm shall beat upon you,
    it shall have no power over you to drag you down to the gulf of misery
    and endless wo, because of the rock upon which ye are built, which is a sure foundation, a foundation
    whereon if men build
    they cannot fall.

### helaman 7:9

before:
    But behold, I am consigned that these are my days, and that my soul shall be filled with sorrow because of this the wickedness of my brethren.

after:
    But behold, I am consigned that these are my days,
    and that my soul shall be filled with sorrow because of this the wickedness of my brethren.

### helaman 9:36

before:
    And then shall he say unto you, that I, Nephi,
    know nothing concerning the matter save it
    were given unto me by the power of God.
    And then shall ye know that I am an honest man, and that I am sent unto you from God.

after:
    And then shall he say unto you, that I, Nephi,
    know nothing concerning the matter save it
    were given unto me by the power of God.
    And then shall ye know that I am an honest man,
    and that I am sent unto you from God.

### helaman 11:14

before:
    O Lord, thou didst hearken unto my words when I said, Let there be a famine,
    that the pestilence of the sword might cease;
    and I know that thou wilt, even at this time, hearken unto my words,
    for thou saidst that:
    If this people repent
    I will spare them.

after:
    O Lord, thou didst hearken unto my words when I said, Let there be a famine,
    that the pestilence of the sword might cease;
    and I know that thou wilt, even at this time, hearken unto my words, for thou saidst that:
    If this people repent
    I will spare them.

### helaman 13:39

before:
    O ye people of the land,
    that ye would hear my words!
    And I pray
    that the anger of the Lord be turned away from you,
    and that ye would repent and be saved.

after:
    O ye people of the land,
    that ye would hear my words!
    And I pray that the anger of the Lord be turned away from you,
    and that ye would repent and be saved.

### helaman 14:27

before:
    And he said unto me that while the thunder and the lightning lasted,
    and the tempest,
    that these things should be,
    and that darkness should cover the face of the whole earth for the space of three days.

after:
    And he said unto me that while the thunder and the lightning lasted, and the tempest, that these things should be,
    and that darkness should cover the face of the whole earth for the space of three days.

### 3 nephi 4:13

before:
    And it came to pass that Gidgiddoni commanded that his armies should pursue them as far as the borders of the wilderness, and that they should not spare any that should fall
    into their hands by the way;
    and thus they did pursue them
    and did slay them, to the borders of the wilderness,
    even until they had fulfilled the commandment of Gidgiddoni.

after:
    And it came to pass that Gidgiddoni commanded that his armies should pursue them as far as the borders of the wilderness,
    and that they should not spare any that should fall into their hands by the way;
    and thus they did pursue them
    and did slay them, to the borders of the wilderness,
    even until they had fulfilled the commandment of Gidgiddoni.

### 3 nephi 9:5

before:
    And behold, that great city Moronihah have I covered with earth,
    and the inhabitants thereof, to hide their iniquities
    and their abominations from before my face, that the blood of the prophets and the saints shall not come any more unto me against them.

after:
    And behold, that great city Moronihah have I covered with earth,
    and the inhabitants thereof,
    to hide their iniquities and their abominations from before my face,
    that the blood of the prophets and the saints shall not come any more unto me against them.

### 3 nephi 9:7

before:
    Yea, and the city of Onihah and the inhabitants thereof, and the city of Mocum and the inhabitants thereof,
    and the city of Jerusalem and the inhabitants thereof; and waters have I caused to come up in the stead thereof,
    to hide their wickedness and abominations from before my face,
    that the blood of the prophets and the saints shall not come up any more unto me against them.

after:
    Yea, and the city of Onihah and the inhabitants thereof,
    and the city of Mocum and the inhabitants thereof, and the city of Jerusalem and the inhabitants thereof;
    and waters have I caused to come up in the stead thereof,
    to hide their wickedness and abominations from before my face,
    that the blood of the prophets and the saints shall not come up any more unto me against them.

### 3 nephi 10:18

before:
    And it came to pass that in the ending of the thirty and fourth year, behold, I will show unto you that the people of Nephi who were spared, and also those who had been called Lamanites, who had been spared, did have great favors shown unto them,
    and great blessings poured out upon their heads, insomuch that soon after the ascension of Christ into heaven he did truly manifest himself unto them--

after:
    And it came to pass that in the ending of the thirty and fourth year, behold, I will show unto you
    that the people of Nephi who were spared, and also those who had been called Lamanites, who had been spared, did have great favors shown unto them,
    and great blessings poured out upon their heads, insomuch that soon after the ascension of Christ into heaven he did truly manifest himself unto them--

### 3 nephi 12:2

before:
    And again, more blessed
    are they who shall believe in your words
    because that ye shall testify that ye have seen me, and that ye know that I am.
    Yea, blessed
    are they who shall believe in your words,
    and come down into the depths of humility and be baptized,
    for they shall be visited with fire and with the Holy Ghost,
    and shall receive a remission of their sins.

after:
    And again, more blessed
    are they who shall believe in your words
    because that ye shall testify that ye have seen me,
    and that ye know that I am.
    Yea, blessed
    are they who shall believe in your words,
    and come down into the depths of humility and be baptized,
    for they shall be visited with fire and with the Holy Ghost,
    and shall receive a remission of their sins.

### 3 nephi 16:3

before:
    But I have received a commandment of the Father that I shall go unto them, and that they shall hear my voice,
    and shall be numbered among my sheep,
    that there may be one fold and one shepherd;
    therefore I go to show myself unto them.

after:
    But I have received a commandment of the Father that I shall go unto them,
    and that they shall hear my voice,
    and shall be numbered among my sheep,
    that there may be one fold and one shepherd;
    therefore I go to show myself unto them.

### 3 nephi 18:12

before:
    And I give unto you a commandment that ye shall do these things. And if ye shall always do these things blessed are ye,
    for ye are built upon my rock.

after:
    And I give unto you a commandment that ye shall do these things.
    And if ye shall always do these things blessed
    are ye, for ye are built upon my rock.

### 3 nephi 27:14

before:
    And my Father sent me
    that I might be lifted up upon the cross; and after
    that I had been lifted up upon the cross,
    that I might draw all men unto me,
    that as I have been lifted up by men
    even so should men be lifted up by the Father,
    to stand before me, to be judged of their works,
    whether they be good
    or whether they be evil--

after:
    And my Father sent me
    that I might be lifted up upon the cross;
    and after
    that I had been lifted up upon the cross,
    that I might draw all men unto me,
    that as I have been lifted up by men
    even so should men be lifted up by the Father,
    to stand before me, to be judged of their works,
    whether they be good
    or whether they be evil--

### mormon 3:10

before:
    And they did swear by the heavens, and also by the throne of God, that they would go up to battle against their enemies,
    and would cut them off from the face of the land.

after:
    And they did swear by the heavens, and also by the throne of God,
    that they would go up to battle against their enemies,
    and would cut them off from the face of the land.

### mormon 7:5

before:
    Know ye that ye must come to the knowledge of your fathers,
    and repent of all your sins and iniquities,
    and believe in Jesus Christ, that he is the Son of God, and that he was slain by the Jews,
    and by the power of the Father he hath risen again,
    whereby he hath gained the victory over the grave;
    and also in him is the sting of death swallowed up.

after:
    Know ye that ye must come to the knowledge of your fathers,
    and repent of all your sins and iniquities,
    and believe in Jesus Christ, that he is the Son of God,
    and that he was slain by the Jews,
    and by the power of the Father he hath risen again,
    whereby he hath gained the victory over the grave;
    and also in him is the sting of death swallowed up.

### mormon 8:31

before:
    Yea, it shall come in a day when there shall be great pollutions upon the face of the earth;
    there shall be murders, and robbing, and lying, and deceivings, and whoredoms,
    and all manner of abominations; when there shall be many who will say, Do this, or do that,
    and it mattereth not, for the Lord will uphold such at the last day.
    But wo unto such,
    for they are in the gall of bitterness
    and in the bonds of iniquity.

after:
    Yea, it shall come in a day when there shall be great pollutions upon the face of the earth;
    there shall be murders, and robbing, and lying, and deceivings, and whoredoms,
    and all manner of abominations; when there shall be many who will say, Do this, or do that,
    and it mattereth not, for the Lord will uphold such at the last day.
    But wo unto such, for they are in the gall of bitterness
    and in the bonds of iniquity.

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

### ether 2:7

before:
    And the Lord would not suffer that they should stop beyond the sea in the wilderness, but he would that they should come forth
    even unto the land of promise, which was choice above all other lands, which the Lord God had preserved
    for a righteous people.

after:
    And the Lord would not suffer that they should stop beyond the sea in the wilderness,
    but he would that they should come forth
    even unto the land of promise, which was choice above all other lands, which the Lord God had preserved
    for a righteous people.

### ether 8:14

before:
    And it came to pass that they all sware unto him, by the God of heaven, and also by the heavens, and also by the earth,
    and by their heads,
    that whoso should vary from the assistance which Akish desired
    should lose his head;
    and whoso should divulge whatsoever thing Akish made known unto them,
    the same should lose his life.

after:
    And it came to pass that they all sware unto him, by the God of heaven, and also by the heavens, and also by the earth, and by their heads,
    that whoso should vary from the assistance which Akish desired
    should lose his head;
    and whoso should divulge whatsoever thing Akish made known unto them,
    the same should lose his life.

### ether 9:33

before:
    And it came to pass that the Lord did cause the serpents that they should pursue them no more, but that they should hedge up the way that the people could not pass,
    that whoso should attempt to pass might fall by the poisonous serpents.

after:
    And it came to pass that the Lord did cause the serpents that they should pursue them no more,
    but that they should hedge up the way that the people could not pass,
    that whoso should attempt to pass might fall by the poisonous serpents.

### ether 12:39

before:
    And then shall ye know that I have seen Jesus, and that he hath talked with me face to face,
    and that he told me in plain humility,
    even as a man telleth another in mine own language, concerning these things;

after:
    And then shall ye know that I have seen Jesus,
    and that he hath talked with me face to face,
    and that he told me in plain humility,
    even as a man telleth another in mine own language, concerning these things;

### ether 13:2

before:
    For behold, they rejected all the words of Ether;
    for he truly told them of all things, from the beginning of man; and that after the waters had receded
    from off the face of this land
    it became a choice land above all other lands,
    a chosen land of the Lord;
    wherefore the Lord would have that all men should serve him who dwell upon the face thereof;

after:
    For behold, they rejected all the words of Ether;
    for he truly told them of all things, from the beginning of man;
    and that after the waters had receded from off the face of this land
    it became a choice land above all other lands,
    a chosen land of the Lord;
    wherefore the Lord would have that all men should serve him who dwell upon the face thereof;

### ether 13:20

before:
    And in the second year
    the word of the Lord came to Ether, that he should go and prophesy unto Coriantumr that, if he would repent, and all his household,
    the Lord would give unto him his kingdom
    and spare the people--

after:
    And in the second year the word of the Lord came to Ether, that he should go and prophesy unto Coriantumr
    that, if he would repent, and all his household,
    the Lord would give unto him his kingdom
    and spare the people--

### ether 13:21

before:
    Otherwise they should be destroyed,
    and all his household save it were himself.
    And he should only live to see the fulfilling of the prophecies which had been spoken concerning another people receiving the land for their inheritance;
    and Coriantumr should receive a burial by them;
    and every soul should be destroyed save it were Coriantumr.

after:
    Otherwise they should be destroyed,
    and all his household save it were himself.
    And he should only live to see the fulfilling of the prophecies which had been spoken concerning another people receiving the land for their inheritance;
    and Coriantumr should receive a burial by them;
    and every soul should be destroyed save it
    were Coriantumr.

### moroni 10:24

before:
    And now I speak unto all the ends of the earth--that if the day cometh that the power and gifts of God shall be done away among you,
    it shall be because of unbelief.

after:
    And now I speak unto all the ends of the earth
    --that if the day cometh that the power and gifts of God shall be done away among you,
    it shall be because of unbelief.

### moroni 10:31

before:
    And awake, and arise from the dust, O Jerusalem;
    yea, and put on thy beautiful garments, O daughter of Zion;
    and strengthen thy stakes
    and enlarge thy borders forever,
    that thou mayest no more be confounded,
    that the covenants of the Eternal Father which he hath made unto thee, O house of Israel, may be fulfilled.

after:
    And awake, and arise from the dust, O Jerusalem;
    yea, and put on thy beautiful garments, O daughter of Zion;
    and strengthen thy stakes
    and enlarge thy borders forever, that thou mayest no more be confounded,
    that the covenants of the Eternal Father which he hath made unto thee, O house of Israel, may be fulfilled.

