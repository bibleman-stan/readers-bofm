# m119: finite trailing reason clauses as ordinary clause seams (SEAM_M119), measured (2026-12-03)

**Ruling.** m119 (atu-method 68d7135; Stan: "for m119, let's follow the literature and split in a more nuanced fashion"). a21's join is lifted for a finite trailing reason clause opened by *for* or *because*, and a22's in-sentence reason-for goes with it. Purpose (*that … may/might*, *lest*) and infinitival purpose keep a21's join at ordinary seams. The switch is `SEAM_M119` (default off).

**Against the current default engine** (so only m119's own effect shows): **272 verses gain a break; none loses one** (`removal_check.py`: 0 pure removals, 272 adds).

**Skousen** (`skousen_column.py --exclude-overridden`): 35 overridden or pinned verses in the diff left out; 236 compared, 1 skipped. Of 256 breaks changed, **229 move toward him and 27 away**; 209 verses net toward, 25 net away.

**Stan's anchors:**
- **Mosiah 26:17 *because thou hast established*, one of Stan's a19 joins, now SPLITS.** His earlier mark joins this reason clause; m119 now splits it. That conflict is for Stan.
- Mosiah 2:26 gains one break beyond Stan's (*/ for I am also of the dust*; Skousen splits there too).
- *Corrected:* Mosiah 18:9 does **not** change under m119. Its lines are identical in the shipped edition, the current default and SEAM_M119. The "one more break" came from comparing against an anchor file made earlier in the day.
- Mosiah 26:17 and 2:26 are now **m121** for Stan (atu-method 83206b9).

**Not in this run:** the purpose keep-reason's long-line ceiling (m119 item 2, under SEAM_W57D, below 18 words per Stan's pilot), and the a36 sentence-initial *For* count (item 4). Both follow.

## The diff (m119 against the current default)

### 1 nephi 1:15

before:
    And after this manner was the language of my father in the praising of his God; for his soul did rejoice,
    and his whole heart was filled, because of the things which he had seen,
    yea, which the Lord had shown unto him.

after:
    And after this manner was the language of my father in the praising of his God;
    for his soul did rejoice,
    and his whole heart was filled, because of the things which he had seen,
    yea, which the Lord had shown unto him.

### 1 nephi 2:12

before:
    And thus Laman and Lemuel, being the eldest, did murmur against their father.
    And they did murmur because they knew not the dealings of that God who had created them.

after:
    And thus Laman and Lemuel, being the eldest, did murmur against their father.
    And they did murmur
    because they knew not the dealings of that God who had created them.

### 1 nephi 2:19

before:
    And it came to pass that the Lord spake unto me, saying:
    Blessed art thou, Nephi, because of thy faith, for thou hast sought me diligently, with lowliness of heart.

after:
    And it came to pass that the Lord spake unto me, saying:
    Blessed art thou, Nephi, because of thy faith,
    for thou hast sought me diligently, with lowliness of heart.

### 1 nephi 3:6

before:
    Therefore go, my son,
    and thou shalt be favored of the Lord, because thou hast not murmured.

after:
    Therefore go, my son,
    and thou shalt be favored of the Lord,
    because thou hast not murmured.

### 1 nephi 3:28

before:
    And it came to pass that Laman was angry with me, and also with my father; and also was Lemuel, for he hearkened unto the words of Laman.
    Wherefore Laman and Lemuel did speak many hard words unto us,
    their younger brothers,
    and they did smite us
    even with a rod.

after:
    And it came to pass that Laman was angry with me, and also with my father; and also was Lemuel,
    for he hearkened unto the words of Laman.
    Wherefore Laman and Lemuel did speak many hard words unto us,
    their younger brothers,
    and they did smite us
    even with a rod.

### 1 nephi 4:7

before:
    Nevertheless I went forth,
    and as I came near unto the house of Laban
    I beheld a man,
    and he had fallen to the earth before me, for he was drunken with wine.

after:
    Nevertheless I went forth,
    and as I came near unto the house of Laban
    I beheld a man,
    and he had fallen to the earth before me,
    for he was drunken with wine.

### 1 nephi 5:1

before:
    And it came to pass that after we had come down into the wilderness unto our father,
    behold, he was filled with joy,
    and also my mother, Sariah,
    was exceedingly glad, for she truly had mourned because of us.

after:
    And it came to pass that after we had come down into the wilderness unto our father,
    behold, he was filled with joy,
    and also my mother, Sariah, was exceedingly glad,
    for she truly had mourned because of us.

### 1 nephi 7:16

before:
    And it came to pass that when I, Nephi, had spoken these words unto my brethren,
    they were angry with me.
    And it came to pass that they did lay their hands upon me,
    for behold, they were exceedingly wroth,
    and they did bind me with cords, for they sought to take away my life,
    that they might leave me in the wilderness to be devoured by wild beasts.

after:
    And it came to pass that when I, Nephi, had spoken these words unto my brethren,
    they were angry with me.
    And it came to pass that they did lay their hands upon me,
    for behold, they were exceedingly wroth,
    and they did bind me with cords,
    for they sought to take away my life, that they might leave me in the wilderness to be devoured by wild beasts.

### 1 nephi 11:6

before:
    And when I had spoken these words,
    the Spirit cried with a loud voice, saying:
    Hosanna to the Lord, the most high God;
    for he is God over all the earth, yea, even above all.
    And blessed art thou,
    Nephi, because thou believest in the Son of the most high God;
    wherefore, thou shalt behold the things which thou hast desired.

after:
    And when I had spoken these words,
    the Spirit cried with a loud voice, saying:
    Hosanna to the Lord, the most high God;
    for he is God over all the earth, yea, even above all.
    And blessed art thou, Nephi,
    because thou believest in the Son of the most high God;
    wherefore, thou shalt behold the things which thou hast desired.

### 1 nephi 11:12

before:
    And it came to pass that he said unto me: Look!
    And I looked as if to look upon him,
    and I saw him not; for he had gone from before my presence.

after:
    And it came to pass that he said unto me: Look!
    And I looked as if to look upon him,
    and I saw him not;
    for he had gone from before my presence.

### 1 nephi 12:10

before:
    And these twelve ministers whom thou beholdest shall judge thy seed.
    And, behold, they are righteous forever; for because of their faith in the Lamb of God their garments are made white in his blood.

after:
    And these twelve ministers whom thou beholdest shall judge thy seed.
    And, behold, they are righteous forever;
    for because of their faith in the Lamb of God their garments are made white in his blood.

### 1 nephi 13:41

before:
    And they must come according to the words which shall be established by the mouth of the Lamb;
    and the words of the Lamb shall be made known in the records of thy seed, as well as in the records of the twelve apostles of the Lamb;
    wherefore they both shall be established in one; for there is one God
    and one Shepherd over all the earth.

after:
    And they must come according to the words which shall be established by the mouth of the Lamb;
    and the words of the Lamb shall be made known in the records of thy seed, as well as in the records of the twelve apostles of the Lamb;
    wherefore they both shall be established in one;
    for there is one God and one Shepherd over all the earth.

### 1 nephi 16:35

before:
    And it came to pass that the daughters of Ishmael did mourn exceedingly, because of the loss of their father,
    and because of their afflictions in the wilderness;
    and they did murmur against my father, because he had brought them out of the land of Jerusalem, saying:
    Our father is dead;
    yea, and we have wandered much in the wilderness,
    and we have suffered much affliction, hunger, thirst, and fatigue;
    and after all these sufferings we must perish in the wilderness with hunger.

after:
    And it came to pass that the daughters of Ishmael did mourn exceedingly, because of the loss of their father,
    and because of their afflictions in the wilderness;
    and they did murmur against my father,
    because he had brought them out of the land of Jerusalem, saying:
    Our father is dead;
    yea, and we have wandered much in the wilderness,
    and we have suffered much affliction, hunger, thirst, and fatigue;
    and after all these sufferings we must perish in the wilderness with hunger.

### 1 nephi 17:12

before:
    For the Lord had not hitherto suffered that we should make much fire,
    as we journeyed in the wilderness; for he said:
    I will make thy food become sweet, that ye cook it not;

after:
    For the Lord had not hitherto suffered that we should make much fire,
    as we journeyed in the wilderness;
    for he said:
    I will make thy food become sweet, that ye cook it not;

### 1 nephi 17:17

before:
    And when my brethren saw that I was about to build a ship,
    they began to murmur against me, saying:
    Our brother is a fool, for he thinketh that he can build a ship;
    yea, and he also thinketh that he can cross these great waters.

after:
    And when my brethren saw that I was about to build a ship,
    they began to murmur against me, saying:
    Our brother is a fool,
    for he thinketh that he can build a ship;
    yea, and he also thinketh that he can cross these great waters.

### 1 nephi 17:39

before:
    He ruleth high in the heavens, for it is his throne,
    and this earth is his footstool.

after:
    He ruleth high in the heavens,
    for it is his throne,
    and this earth is his footstool.

### 1 nephi 17:41

before:
    And he did straiten them in the wilderness with his rod; for they hardened their hearts,
    even as ye have;
    and the Lord straitened them because of their iniquity.
    He sent fiery flying serpents among them;
    and after they were bitten
    he prepared a way that they might be healed;
    and the labor which they had to perform
    was to look;
    and because of the simpleness of the way,
    or the easiness of it, there were many who perished.

after:
    And he did straiten them in the wilderness with his rod;
    for they hardened their hearts,
    even as ye have;
    and the Lord straitened them because of their iniquity.
    He sent fiery flying serpents among them;
    and after they were bitten
    he prepared a way that they might be healed;
    and the labor which they had to perform
    was to look;
    and because of the simpleness of the way,
    or the easiness of it, there were many who perished.

### 1 nephi 19:24

before:
    Wherefore I spake unto them, saying:
    Hear ye the words of the prophet,
    ye who are a remnant of the house of Israel,
    a branch who have been broken off;
    hear ye the words of the prophet, which were written unto all the house of Israel,
    and liken them unto yourselves,
    that ye may have hope as well as your brethren from whom ye have been broken off; for after this manner has the prophet written.

after:
    Wherefore I spake unto them, saying:
    Hear ye the words of the prophet,
    ye who are a remnant of the house of Israel,
    a branch who have been broken off;
    hear ye the words of the prophet, which were written unto all the house of Israel,
    and liken them unto yourselves,
    that ye may have hope as well as your brethren from whom ye have been broken off;
    for after this manner has the prophet written.

### 1 nephi 20:4

before:
    And I did it because I knew that thou art obstinate,
    and thy neck is an iron sinew, and thy brow brass;

after:
    And I did it
    because I knew that thou art obstinate,
    and thy neck is an iron sinew, and thy brow brass;

### 1 nephi 20:8

before:
    Yea, and thou heardest not;
    yea, thou knewest not;
    yea, from that time thine ear was not opened; for I knew that thou wouldst deal very treacherously,
    and wast called a transgressor from the womb.

after:
    Yea, and thou heardest not;
    yea, thou knewest not;
    yea, from that time thine ear was not opened;
    for I knew that thou wouldst deal very treacherously,
    and wast called a transgressor from the womb.

### 1 nephi 22:22

before:
    And the righteous need not fear, for they are those who shall not be confounded.
    But it is the kingdom of the devil, which shall be built up
    among the children of men, which kingdom is established
    among them which are in the flesh--

after:
    And the righteous need not fear,
    for they are those who shall not be confounded.
    But it is the kingdom of the devil, which shall be built up
    among the children of men, which kingdom is established
    among them which are in the flesh--

### 1 nephi 22:26

before:
    And because of the righteousness of his people, Satan has no power;
    wherefore, he cannot be loosed for the space of many years; for he hath no power over the hearts of the people,
    for they dwell in righteousness,
    and the Holy One of Israel reigneth.

after:
    And because of the righteousness of his people, Satan has no power;
    wherefore, he cannot be loosed for the space of many years;
    for he hath no power over the hearts of the people,
    for they dwell in righteousness,
    and the Holy One of Israel reigneth.

### 1 nephi 22:29

before:
    And now I, Nephi,
    make an end; for I durst not speak further as yet concerning these things.

after:
    And now I, Nephi,
    make an end;
    for I durst not speak further as yet concerning these things.

### 2 nephi 2:6

before:
    Wherefore, redemption cometh in and through the Holy Messiah; for he is full of grace and truth.

after:
    Wherefore, redemption cometh in and through the Holy Messiah;
    for he is full of grace and truth.

### 2 nephi 2:14

before:
    And now, my sons,
    I speak unto you these things for your profit and learning; for there is a God,
    and he hath created all things, both the heavens and the earth,
    and all things that in them are, both things to act
    and things to be acted upon.

after:
    And now, my sons,
    I speak unto you these things for your profit and learning;
    for there is a God,
    and he hath created all things, both the heavens and the earth,
    and all things that in them are, both things to act
    and things to be acted upon.

### 2 nephi 2:23

before:
    And they would have had no children;
    wherefore they would have remained in a state of innocence,
    having no joy, for they knew no misery;
    doing no good, for they knew no sin.

after:
    And they would have had no children;
    wherefore they would have remained in a state of innocence,
    having no joy,
    for they knew no misery;
    doing no good,
    for they knew no sin.

### 2 nephi 3:8

before:
    And I will give unto him a commandment that he shall do none other work, save the work which I shall command him.
    And I will make him great in mine eyes; for he shall do my work.

after:
    And I will give unto him a commandment that he shall do none other work, save the work which I shall command him.
    And I will make him great in mine eyes;
    for he shall do my work.

### 2 nephi 3:17

before:
    And the Lord hath said:
    I will raise up a Moses;
    and I will give power unto him in a rod;
    and I will give judgment unto him in writing.
    Yet I will not loose his tongue, that he shall speak much, for I will not make him mighty in speaking.
    But I will write unto him my law, by the finger of mine own hand;
    and I will make a spokesman for him.

after:
    And the Lord hath said:
    I will raise up a Moses;
    and I will give power unto him in a rod;
    and I will give judgment unto him in writing.
    Yet I will not loose his tongue, that he shall speak much,
    for I will not make him mighty in speaking.
    But I will write unto him my law, by the finger of mine own hand;
    and I will make a spokesman for him.

### 2 nephi 3:19

before:
    And the words which he shall write shall be the words which are expedient
    in my wisdom should go forth unto the fruit of thy loins.
    And it shall be as if the fruit of thy loins had cried unto them from the dust; for I know their faith.

after:
    And the words which he shall write shall be the words which are expedient
    in my wisdom should go forth unto the fruit of thy loins.
    And it shall be as if the fruit of thy loins had cried unto them from the dust;
    for I know their faith.

### 2 nephi 5:11

before:
    And the Lord was with us;
    and we did prosper exceedingly; for we did sow seed,
    and we did reap again in abundance.
    And we began to raise flocks, and herds, and animals of every kind.

after:
    And the Lord was with us;
    and we did prosper exceedingly;
    for we did sow seed,
    and we did reap again in abundance.
    And we began to raise flocks, and herds, and animals of every kind.

### 2 nephi 6:3

before:
    Nevertheless, I speak unto you again; for I am desirous for the welfare of your souls.
    Yea, mine anxiety is great for you;
    and ye yourselves know that it ever has been.
    For I have exhorted you with all diligence;
    and I have taught you the words of my father;
    and I have spoken unto you concerning all things which are written,
    from the creation of the world.

after:
    Nevertheless, I speak unto you again;
    for I am desirous for the welfare of your souls.
    Yea, mine anxiety is great for you;
    and ye yourselves know that it ever has been.
    For I have exhorted you with all diligence;
    and I have taught you the words of my father;
    and I have spoken unto you concerning all things which are written,
    from the creation of the world.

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
    Wherefore, after they are driven to and fro,
    for thus saith the angel,
    many shall be afflicted in the flesh,
    and shall not be suffered to perish,
    because of the prayers of the faithful;
    they shall be scattered, and smitten, and hated;
    nevertheless, the Lord will be merciful unto them, that when they shall come to the knowledge of their Redeemer,
    they shall be gathered together again to the lands of their inheritance.

### 2 nephi 7:2

before:
    Wherefore, when I came,
    there was no man;
    when I called, yea, there was none to answer.
    O house of Israel, is my hand shortened at all that it cannot redeem,
    or have I no power to deliver?
    Behold, at my rebuke I dry up the sea,
    I make their rivers a wilderness and their fish to stink because the waters are dried up,
    and they die because of thirst.

after:
    Wherefore, when I came,
    there was no man;
    when I called, yea, there was none to answer.
    O house of Israel, is my hand shortened at all that it cannot redeem,
    or have I no power to deliver?
    Behold, at my rebuke I dry up the sea,
    I make their rivers a wilderness and their fish to stink
    because the waters are dried up,
    and they die because of thirst.

### 2 nephi 9:17

before:
    O the greatness and the justice of our God! For he executeth all his words,
    and they have gone forth out of his mouth,
    and his law must be fulfilled.

after:
    O the greatness and the justice of our God!
    For he executeth all his words,
    and they have gone forth out of his mouth,
    and his law must be fulfilled.

### 2 nephi 9:28

before:
    O that cunning plan of the evil one!
    O the vainness, and the frailties, and the foolishness of men!
    When they are learned
    they think they are wise,
    and they hearken not unto the counsel of God, for they set it aside,
    supposing they know of themselves,
    wherefore, their wisdom is foolishness
    and it profiteth them not.
    And they shall perish.

after:
    O that cunning plan of the evil one!
    O the vainness, and the frailties, and the foolishness of men!
    When they are learned
    they think they are wise,
    and they hearken not unto the counsel of God,
    for they set it aside,
    supposing they know of themselves,
    wherefore, their wisdom is foolishness
    and it profiteth them not.
    And they shall perish.

### 2 nephi 9:34

before:
    Wo unto the liar, for he shall be thrust down to hell.

after:
    Wo unto the liar,
    for he shall be thrust down to hell.

### 2 nephi 9:40

before:
    O, my beloved brethren, give ear to my words.
    Remember the greatness of the Holy One of Israel.
    Do not say that I have spoken hard things against you;
    for if ye do,
    ye will revile against the truth;
    for I have spoken the words of your Maker.
    I know that the words of truth are hard against all uncleanness;
    but the righteous fear them not, for they love the truth and are not shaken.

after:
    O, my beloved brethren, give ear to my words.
    Remember the greatness of the Holy One of Israel.
    Do not say that I have spoken hard things against you;
    for if ye do,
    ye will revile against the truth;
    for I have spoken the words of your Maker.
    I know that the words of truth are hard against all uncleanness;
    but the righteous fear them not,
    for they love the truth and are not shaken.

### 2 nephi 10:9

before:
    Yea, the kings of the Gentiles shall be nursing fathers unto them,
    and their queens shall become nursing mothers;
    wherefore, the promises of the Lord are great unto the Gentiles, for he hath spoken it,
    and who can dispute?

after:
    Yea, the kings of the Gentiles shall be nursing fathers unto them,
    and their queens shall become nursing mothers;
    wherefore, the promises of the Lord are great unto the Gentiles,
    for he hath spoken it,
    and who can dispute?

### 2 nephi 12:3

before:
    And many people shall go and say, Come ye, and let us go up to the mountain of the Lord,
    to the house of the God of Jacob;
    and he will teach us of his ways,
    and we will walk in his paths; for out of Zion shall go forth the law,
    and the word of the Lord from Jerusalem.

after:
    And many people shall go and say, Come ye, and let us go up to the mountain of the Lord,
    to the house of the God of Jacob;
    and he will teach us of his ways,
    and we will walk in his paths;
    for out of Zion shall go forth the law,
    and the word of the Lord from Jerusalem.

### 2 nephi 12:13

before:
    Yea, and the day of the Lord shall come upon all the cedars of Lebanon, for they are high
    and lifted up;
    and upon all the oaks of Bashan;

after:
    Yea, and the day of the Lord shall come upon all the cedars of Lebanon,
    for they are high and lifted up;
    and upon all the oaks of Bashan;

### 2 nephi 13:9

before:
    The show of their countenance doth witness against them,
    and doth declare their sin to be even as Sodom,
    and they cannot hide it.
    Wo unto their souls, for they have rewarded evil unto themselves!

after:
    The show of their countenance doth witness against them,
    and doth declare their sin to be even as Sodom,
    and they cannot hide it.
    Wo unto their souls,
    for they have rewarded evil unto themselves!

### 2 nephi 13:11

before:
    Wo unto the wicked, for they shall perish;
    for the reward of their hands shall be upon them!

after:
    Wo unto the wicked,
    for they shall perish;
    for the reward of their hands shall be upon them!

### 2 nephi 15:13

before:
    Therefore, my people are gone into captivity, because they have no knowledge;
    and their honorable men are famished,
    and their multitude dried up with thirst.

after:
    Therefore, my people are gone into captivity,
    because they have no knowledge;
    and their honorable men are famished,
    and their multitude dried up with thirst.

### 2 nephi 16:12

before:
    And the Lord have removed men far away, for there shall be a great forsaking in the midst of the land.

after:
    And the Lord have removed men far away,
    for there shall be a great forsaking in the midst of the land.

### 2 nephi 18:10

before:
    Take counsel together,
    and it shall come to naught;
    speak the word,
    and it shall not stand; for God is with us.

after:
    Take counsel together,
    and it shall come to naught;
    speak the word,
    and it shall not stand;
    for God is with us.

### 2 nephi 19:17

before:
    Therefore the Lord shall have no joy in their young men,
    neither shall have mercy on their fatherless and widows; for every one of them is a hypocrite and an evildoer,
    and every mouth speaketh folly.
    For all this his anger is not turned away,
    but his hand is stretched out still.

after:
    Therefore the Lord shall have no joy in their young men,
    neither shall have mercy on their fatherless and widows;
    for every one of them is a hypocrite and an evildoer,
    and every mouth speaketh folly.
    For all this his anger is not turned away,
    but his hand is stretched out still.

### 2 nephi 22:5

before:
    Sing unto the Lord; for he hath done excellent things;
    this is known in all the earth.

after:
    Sing unto the Lord;
    for he hath done excellent things;
    this is known in all the earth.

### 2 nephi 23:3

before:
    I have commanded my sanctified ones,
    I have also called my mighty ones, for mine anger is not upon them that rejoice in my highness.

after:
    I have commanded my sanctified ones,
    I have also called my mighty ones,
    for mine anger is not upon them that rejoice in my highness.

### 2 nephi 24:20

before:
    Thou shalt not be joined with them in burial, because thou hast destroyed thy land
    and slain thy people;
    the seed of evil-doers shall never be renowned.

after:
    Thou shalt not be joined with them in burial,
    because thou hast destroyed thy land
    and slain thy people;
    the seed of evil-doers shall never be renowned.

### 2 nephi 24:29

before:
    Rejoice not thou, whole Palestina,
    because the rod of him that smote thee is broken; for out of the serpent's root shall come forth a cockatrice,
    and his fruit shall be a fiery flying serpent.

after:
    Rejoice not thou, whole Palestina,
    because the rod of him that smote thee is broken;
    for out of the serpent's root shall come forth a cockatrice,
    and his fruit shall be a fiery flying serpent.

### 2 nephi 25:5

before:
    Yea, and my soul delighteth in the words of Isaiah, for I came out from Jerusalem,
    and mine eyes hath beheld the things of the Jews,
    and I know that the Jews do understand the things of the prophets,
    and there is none other people that understand the things which were spoken unto the Jews like unto them, save it be that they are taught
    after the manner of the things of the Jews.

after:
    Yea, and my soul delighteth in the words of Isaiah,
    for I came out from Jerusalem,
    and mine eyes hath beheld the things of the Jews,
    and I know that the Jews do understand the things of the prophets,
    and there is none other people that understand the things which were spoken unto the Jews like unto them, save it be that they are taught
    after the manner of the things of the Jews.

### 2 nephi 25:18

before:
    Wherefore, he shall bring forth his words unto them,
    which words shall judge them at the last day,
    for they shall be given them for the purpose of convincing them of the true Messiah, who was rejected by them;
    and unto the convincing of them that they need not look forward any more for a Messiah to come, for there should not any come,
    save it should be a false Messiah which should deceive the people;
    for there is save one Messiah
    spoken of by the prophets,
    and that Messiah is he who should be rejected of the Jews.

after:
    Wherefore, he shall bring forth his words unto them,
    which words shall judge them at the last day,
    for they shall be given them for the purpose of convincing them of the true Messiah, who was rejected by them;
    and unto the convincing of them that they need not look forward any more for a Messiah to come,
    for there should not any come,
    save it should be a false Messiah which should deceive the people;
    for there is save one Messiah
    spoken of by the prophets,
    and that Messiah is he who should be rejected of the Jews.

### 2 nephi 26:10

before:
    And when these things have passed away
    a speedy destruction cometh unto my people; for, notwithstanding the pains of my soul, I have seen it;
    wherefore, I know that it shall come to pass;
    and they sell themselves for naught;
    for, for the reward of their pride and their foolishness they shall reap destruction;
    for because they yield unto the devil
    and choose works of darkness rather than light,
    therefore they must go down to hell.

after:
    And when these things have passed away
    a speedy destruction cometh unto my people;
    for, notwithstanding the pains of my soul, I have seen it;
    wherefore, I know that it shall come to pass;
    and they sell themselves for naught;
    for, for the reward of their pride and their foolishness they shall reap destruction;
    for because they yield unto the devil
    and choose works of darkness rather than light,
    therefore they must go down to hell.

### 2 nephi 26:17

before:
    For thus saith the Lord God:
    They shall write the things which shall be done among them,
    and they shall be written and sealed up in a book,
    and those who have dwindled in unbelief shall not have them, for they seek to destroy the things of God.

after:
    For thus saith the Lord God:
    They shall write the things which shall be done among them,
    and they shall be written and sealed up in a book,
    and those who have dwindled in unbelief shall not have them,
    for they seek to destroy the things of God.

### 2 nephi 26:24

before:
    He doeth not anything save it be for the benefit of the world; for he loveth the world,
    even that he layeth down his own life
    that he may draw all men unto him.
    Wherefore, he commandeth none that they shall not partake of his salvation.

after:
    He doeth not anything save it be for the benefit of the world;
    for he loveth the world,
    even that he layeth down his own life
    that he may draw all men unto him.
    Wherefore, he commandeth none that they shall not partake of his salvation.

### 2 nephi 26:31

before:
    But the laborer in Zion shall labor for Zion; for if they labor for money they shall perish.

after:
    But the laborer in Zion shall labor for Zion;
    for if they labor for money they shall perish.

### 2 nephi 27:17

before:
    And the man shall say:
    I cannot bring the book, for it is sealed.

after:
    And the man shall say:
    I cannot bring the book,
    for it is sealed.

### 2 nephi 27:20

before:
    Then shall the Lord God say unto him:
    The learned shall not read them, for they have rejected them,
    and I am able to do mine own work;
    wherefore thou shalt read the words which I shall give unto thee.

after:
    Then shall the Lord God say unto him:
    The learned shall not read them,
    for they have rejected them,
    and I am able to do mine own work;
    wherefore thou shalt read the words which I shall give unto thee.

### 2 nephi 28:13

before:
    They rob the poor because of their fine sanctuaries;
    they rob the poor because of their fine clothing;
    and they persecute the meek
    and the poor in heart, because in their pride they are puffed up.

after:
    They rob the poor because of their fine sanctuaries;
    they rob the poor because of their fine clothing;
    and they persecute the meek and the poor in heart,
    because in their pride they are puffed up.

### 2 nephi 28:14

before:
    They wear stiff necks and high heads;
    yea, and because of pride, and wickedness, and abominations, and whoredoms,
    they have all gone astray
    save it be a few, who are the humble followers of Christ;
    nevertheless, they are led, that in many instances they do err because they are taught by the precepts of men.

after:
    They wear stiff necks and high heads;
    yea, and because of pride, and wickedness, and abominations, and whoredoms,
    they have all gone astray
    save it be a few, who are the humble followers of Christ;
    nevertheless, they are led, that in many instances they do err
    because they are taught by the precepts of men.

### 2 nephi 28:22

before:
    And behold, others he flattereth away,
    and telleth them there is no hell;
    and he saith unto them:
    I am no devil, for there is none
    --and thus he whispereth in their ears,
    until he grasps them with his awful chains,
    from whence there is no deliverance.

after:
    And behold, others he flattereth away,
    and telleth them there is no hell;
    and he saith unto them:
    I am no devil,
    for there is none
    --and thus he whispereth in their ears,
    until he grasps them with his awful chains,
    from whence there is no deliverance.

### 2 nephi 28:29

before:
    Wo be unto him that shall say:
    We have received the word of God,
    and we need no more of the word of God, for we have enough!

after:
    Wo be unto him that shall say:
    We have received the word of God,
    and we need no more of the word of God,
    for we have enough!

### 2 nephi 29:5

before:
    O ye Gentiles, have ye remembered the Jews, mine ancient covenant people?
    Nay; but ye have cursed them, and have hated them,
    and have not sought to recover them.
    But behold, I will return all these things upon your own heads; for I the Lord have not forgotten my people.

after:
    O ye Gentiles, have ye remembered the Jews, mine ancient covenant people?
    Nay; but ye have cursed them, and have hated them,
    and have not sought to recover them.
    But behold, I will return all these things upon your own heads;
    for I the Lord have not forgotten my people.

### 2 nephi 29:8

before:
    Wherefore murmur ye, because that ye shall receive more of my word?
    Know ye not that the testimony of two nations is a witness unto you
    that I am God,
    that I remember one nation like unto another?
    Wherefore, I speak the same words unto one nation like unto another.
    And when the two nations shall run together
    the testimony of the two nations shall run together also.

after:
    Wherefore murmur ye,
    because that ye shall receive more of my word?
    Know ye not that the testimony of two nations is a witness unto you
    that I am God,
    that I remember one nation like unto another?
    Wherefore, I speak the same words unto one nation like unto another.
    And when the two nations shall run together
    the testimony of the two nations shall run together also.

### 2 nephi 30:6

before:
    And then shall they rejoice; for they shall know that it is a blessing unto them from the hand of God;
    and their scales of darkness shall begin to fall from their eyes;
    and many generations shall not pass away among them,
    save they shall be a pure and a delightsome people.

after:
    And then shall they rejoice;
    for they shall know that it is a blessing unto them from the hand of God;
    and their scales of darkness shall begin to fall from their eyes;
    and many generations shall not pass away among them,
    save they shall be a pure and a delightsome people.

### 2 nephi 30:15

before:
    They shall not hurt nor destroy in all my holy mountain; for the earth shall be full of the knowledge of the Lord
    as the waters cover the sea.

after:
    They shall not hurt nor destroy in all my holy mountain;
    for the earth shall be full of the knowledge of the Lord
    as the waters cover the sea.

### 2 nephi 31:19

before:
    And now, my beloved brethren,
    after ye have gotten into this strait and narrow path,
    I would ask if all is done?
    Behold, I say unto you, Nay; for ye have not come thus far save it
    were by the word of Christ with unshaken faith in him,
    relying wholly upon the merits of him who is mighty to save.

after:
    And now, my beloved brethren,
    after ye have gotten into this strait and narrow path,
    I would ask if all is done?
    Behold, I say unto you, Nay;
    for ye have not come thus far save it
    were by the word of Christ with unshaken faith in him,
    relying wholly upon the merits of him who is mighty to save.

### 2 nephi 33:6

before:
    I glory in plainness;
    I glory in truth;
    I glory in my Jesus, for he hath redeemed my soul from hell.

after:
    I glory in plainness;
    I glory in truth;
    I glory in my Jesus,
    for he hath redeemed my soul from hell.

### 2 nephi 33:8

before:
    I have charity for the Jew
    --I say Jew, because I mean them from whence I came.

after:
    I have charity for the Jew
    --I say Jew,
    because I mean them from whence I came.

### 2 nephi 33:10

before:
    And now, my beloved brethren, and also Jew, and all ye ends of the earth, hearken unto these words
    and believe in Christ;
    and if ye believe not in these words believe in Christ.
    And if ye shall believe in Christ
    ye will believe in these words, for they are the words of Christ,
    and he hath given them unto me;
    and they teach all men that they should do good.

after:
    And now, my beloved brethren, and also Jew, and all ye ends of the earth, hearken unto these words
    and believe in Christ;
    and if ye believe not in these words believe in Christ.
    And if ye shall believe in Christ
    ye will believe in these words,
    for they are the words of Christ,
    and he hath given them unto me;
    and they teach all men that they should do good.

### 2 nephi 33:14

before:
    And you that will not partake of the goodness of God,
    and respect the words of the Jews,
    and also my words,
    and the words which shall proceed forth out of the mouth of the Lamb of God,
    behold, I bid you an everlasting farewell, for these words shall condemn you at the last day.

after:
    And you that will not partake of the goodness of God,
    and respect the words of the Jews,
    and also my words,
    and the words which shall proceed forth out of the mouth of the Lamb of God,
    behold, I bid you an everlasting farewell,
    for these words shall condemn you at the last day.

### jacob 2:20

before:
    And now, my brethren, I have spoken unto you concerning pride;
    and those of you which have afflicted your neighbor,
    and persecuted him because ye were proud in your hearts,
    of the things which God hath given you, what say ye of it?

after:
    And now, my brethren, I have spoken unto you concerning pride;
    and those of you which have afflicted your neighbor,
    and persecuted him
    because ye were proud in your hearts,
    of the things which God hath given you, what say ye of it?

### jacob 2:23

before:
    But the word of God burdens me because of your grosser crimes. For behold, thus saith the Lord:
    This people begin to wax in iniquity;
    they understand not the scriptures, for they seek to excuse themselves in committing whoredoms,
    because of the things which were written concerning David, and Solomon his son.

after:
    But the word of God burdens me because of your grosser crimes. For behold, thus saith the Lord:
    This people begin to wax in iniquity;
    they understand not the scriptures,
    for they seek to excuse themselves in committing whoredoms,
    because of the things which were written concerning David, and Solomon his son.

### jacob 2:34

before:
    And now behold, my brethren,
    ye know that these commandments were given to our father, Lehi;
    wherefore, ye have known them before;
    and ye have come unto great condemnation; for ye have done these things which ye ought not to have done.

after:
    And now behold, my brethren,
    ye know that these commandments were given to our father, Lehi;
    wherefore, ye have known them before;
    and ye have come unto great condemnation;
    for ye have done these things which ye ought not to have done.

### jacob 5:37

before:
    But behold, the wild branches have grown and have overrun the roots thereof;
    and because that the wild branches have overcome the roots thereof
    it hath brought forth much evil fruit;
    and because that it hath brought forth so much evil fruit thou beholdest that it beginneth to perish;
    and it will soon become ripened, that it may be cast into the fire,
    except we should do something for it to preserve it.

after:
    But behold, the wild branches have grown and have overrun the roots thereof;
    and because that the wild branches have overcome the roots thereof
    it hath brought forth much evil fruit;
    and because that it hath brought forth so much evil fruit thou beholdest that it beginneth to perish;
    and it will soon become ripened, that it may be cast into the fire,
    except we should do something
    for it to preserve it.

### jacob 5:51

before:
    And the Lord said:
    Yea, I will spare it a little longer, for it grieveth me that I should lose the trees of my vineyard.

after:
    And the Lord said:
    Yea, I will spare it a little longer,
    for it grieveth me that I should lose the trees of my vineyard.

### jacob 5:75

before:
    And it came to pass that when the Lord of the vineyard saw that his fruit was good,
    and that his vineyard was no more corrupt,
    he called up his servants,
    and said unto them:
    Behold, for this last time have we nourished my vineyard;
    and thou beholdest that I have done according to my will;
    and I have preserved the natural fruit,
    that it is good,
    even like as it was in the beginning.
    And blessed art thou; for because ye have been diligent in laboring with me in my vineyard,
    and have kept my commandments,
    and have brought unto me again the natural fruit,
    that my vineyard is no more corrupted,
    and the bad is cast away,
    behold ye shall have joy with me because of the fruit of my vineyard.

after:
    And it came to pass that when the Lord of the vineyard saw that his fruit was good,
    and that his vineyard was no more corrupt,
    he called up his servants,
    and said unto them:
    Behold, for this last time have we nourished my vineyard;
    and thou beholdest that I have done according to my will;
    and I have preserved the natural fruit,
    that it is good,
    even like as it was in the beginning.
    And blessed art thou;
    for because ye have been diligent in laboring with me in my vineyard,
    and have kept my commandments,
    and have brought unto me again the natural fruit,
    that my vineyard is no more corrupted,
    and the bad is cast away,
    behold ye shall have joy with me because of the fruit of my vineyard.

### jacob 6:4

before:
    And how merciful is our God unto us, for he remembereth the house of Israel,
    both roots and branches;
    and he stretches forth his hands unto them all the day long;
    and they are a stiffnecked and a gainsaying people;
    but as many as will not harden their hearts shall be saved in the kingdom of God.

after:
    And how merciful is our God unto us,
    for he remembereth the house of Israel, both roots and branches;
    and he stretches forth his hands unto them all the day long;
    and they are a stiffnecked and a gainsaying people;
    but as many as will not harden their hearts shall be saved in the kingdom of God.

### jacob 6:6

before:
    Yea, today, if ye will hear his voice,
    harden not your hearts; for why will ye die?

after:
    Yea, today, if ye will hear his voice,
    harden not your hearts;
    for why will ye die?

### jacob 7:11

before:
    And I said unto him:
    Then ye do not understand them; for they truly testify of Christ.
    Behold, I say unto you that none of the prophets have written, nor prophesied,
    save they have spoken concerning this Christ.

after:
    And I said unto him:
    Then ye do not understand them;
    for they truly testify of Christ.
    Behold, I say unto you that none of the prophets have written, nor prophesied,
    save they have spoken concerning this Christ.

### jacob 7:12

before:
    And this is not all
    --it has been made manifest unto me, for I have heard and seen;
    and it also has been made manifest unto me by the power of the Holy Ghost;
    wherefore, I know if there should be no atonement made all mankind must be lost.

after:
    And this is not all
    --it has been made manifest unto me,
    for I have heard and seen;
    and it also has been made manifest unto me by the power of the Holy Ghost;
    wherefore, I know if there should be no atonement made all mankind must be lost.

### jacob 7:14

before:
    And I said unto him:
    What am I that I should tempt God to show unto thee a sign in the thing which thou knowest to be true?
    Yet thou wilt deny it, because thou art of the devil.
    Nevertheless, not my will be done; but if God shall smite thee, let that be a sign unto thee that he has power, both in heaven
    and in earth;
    and also, that Christ shall come.
    And thy will, O Lord, be done, and not mine.

after:
    And I said unto him:
    What am I that I should tempt God to show unto thee a sign in the thing which thou knowest to be true?
    Yet thou wilt deny it,
    because thou art of the devil.
    Nevertheless, not my will be done; but if God shall smite thee, let that be a sign unto thee that he has power, both in heaven
    and in earth;
    and also, that Christ shall come.
    And thy will, O Lord, be done, and not mine.

### jacob 7:24

before:
    And it came to pass that many means were devised to reclaim and restore the Lamanites to the knowledge of the truth;
    but it all was vain, for they delighted in wars and bloodshed,
    and they had an eternal hatred against us, their brethren.
    And they sought by the power of their arms
    to destroy us continually.

after:
    And it came to pass that many means were devised to reclaim and restore the Lamanites to the knowledge of the truth;
    but it all was vain,
    for they delighted in wars and bloodshed,
    and they had an eternal hatred against us, their brethren.
    And they sought by the power of their arms
    to destroy us continually.

### omni 1:9

before:
    Now I, Chemish,
    write what few things I write, in the same book with my brother;
    for behold, I saw the last which he wrote, that he wrote it with his own hand;
    and he wrote it in the day that he delivered them unto me.
    And after this manner we keep the records, for it is according to the commandments of our fathers.
    And I make an end.

after:
    Now I, Chemish,
    write what few things I write, in the same book with my brother;
    for behold, I saw the last which he wrote, that he wrote it with his own hand;
    and he wrote it in the day that he delivered them unto me.
    And after this manner we keep the records,
    for it is according to the commandments of our fathers.
    And I make an end.

### mosiah 1:4

before:
    For it were not possible that our father, Lehi,
    could have remembered all these things, to have taught them to his children,
    except it were for the help of these plates; for he having been taught in the language of the Egyptians
    therefore he could read these engravings,
    and teach them to his children, that thereby they could teach them to their children,
    and so fulfilling the commandments of God,
    even down to this present time.

after:
    For it were not possible that our father, Lehi,
    could have remembered all these things, to have taught them to his children,
    except it were for the help of these plates;
    for he having been taught in the language of the Egyptians
    therefore he could read these engravings,
    and teach them to his children, that thereby they could teach them to their children,
    and so fulfilling the commandments of God,
    even down to this present time.

### mosiah 2:16

before:
    Behold, I say unto you that because I said unto you that I had spent my days in your service,
    I do not desire to boast, for I have only been in the service of God.

after:
    Behold, I say unto you that because I said unto you that I had spent my days in your service,
    I do not desire to boast,
    for I have only been in the service of God.

### mosiah 2:26

before:
    And I,
    even I, whom ye call your king, am no better than ye yourselves are; for I am also of the dust.
    And ye behold that I am old,
    and am about to yield up this mortal frame to its mother earth.

after:
    And I,
    even I, whom ye call your king, am no better than ye yourselves are;
    for I am also of the dust.
    And ye behold that I am old,
    and am about to yield up this mortal frame to its mother earth.

### mosiah 2:37

before:
    I say unto you, that the man that doeth this, the same cometh out in open rebellion against God;
    therefore he listeth to obey the evil spirit,
    and becometh an enemy to all righteousness;
    therefore, the Lord has no place in him, for he dwelleth not in unholy temples.

after:
    I say unto you, that the man that doeth this, the same cometh out in open rebellion against God;
    therefore he listeth to obey the evil spirit,
    and becometh an enemy to all righteousness;
    therefore, the Lord has no place in him,
    for he dwelleth not in unholy temples.

### mosiah 3:1

before:
    And again my brethren,
    I would call your attention, for I have somewhat more to speak unto you;
    for behold, I have things to tell you concerning that which is to come.

after:
    And again my brethren, I would call your attention,
    for I have somewhat more to speak unto you;
    for behold, I have things to tell you concerning that which is to come.

### mosiah 4:22

before:
    And if ye judge the man who putteth up his petition to you for your substance that he perish not,
    and condemn him,
    how much more just will be your condemnation for withholding your substance,
    which doth not belong to you but to God,
    to whom also your life belongeth;
    and yet ye put up no petition,
    nor repent of the thing which thou hast done.

after:
    And if ye judge the man who putteth up his petition to you for your substance that he perish not,
    and condemn him,
    how much more just will be your condemnation
    for withholding your substance,
    which doth not belong to you but to God,
    to whom also your life belongeth;
    and yet ye put up no petition,
    nor repent of the thing which thou hast done.

### mosiah 4:24

before:
    And again, I say unto the poor,
    ye who have not and yet have sufficient,
    that ye remain from day to day; I mean all you who deny the beggar, because ye have not;
    I would that ye say in your hearts that:
    I give not because I have not,
    but if I had
    I would give.

after:
    And again, I say unto the poor,
    ye who have not and yet have sufficient,
    that ye remain from day to day; I mean all you who deny the beggar, because ye have not;
    I would that ye say in your hearts that:
    I give not
    because I have not,
    but if I had
    I would give.

### mosiah 4:29

before:
    And finally, I cannot tell you all the things whereby ye may commit sin; for there are divers ways and means,
    even so many that I cannot number them.

after:
    And finally, I cannot tell you all the things whereby ye may commit sin;
    for there are divers ways and means,
    even so many that I cannot number them.

### mosiah 7:16

before:
    And now, king Limhi commanded his guards that they should no more bind Ammon nor his brethren,
    but caused that they should go to the hill which was north of Shilom,
    and bring their brethren into the city,
    that thereby they might eat, and drink, and rest themselves from the labors of their journey; for they had suffered many things;
    they had suffered hunger, thirst, and fatigue.

after:
    And now, king Limhi commanded his guards that they should no more bind Ammon nor his brethren,
    but caused that they should go to the hill which was north of Shilom,
    and bring their brethren into the city,
    that thereby they might eat, and drink, and rest themselves from the labors of their journey;
    for they had suffered many things;
    they had suffered hunger, thirst, and fatigue.

### mosiah 8:13

before:
    Now Ammon said unto him:
    I can assuredly tell thee, O king,
    of a man that can translate the records;
    for he has wherewith that he can look,
    and translate all records that are of ancient date;
    and it is a gift from God.
    And the things are called interpreters,
    and no man can look in them
    except he be commanded, lest he should look for that he ought not
    and he should perish.
    And whosoever is commanded to look in them,
    the same is called seer.

after:
    Now Ammon said unto him:
    I can assuredly tell thee, O king,
    of a man that can translate the records;
    for he has wherewith that he can look,
    and translate all records that are of ancient date;
    and it is a gift from God.
    And the things are called interpreters,
    and no man can look in them
    except he be commanded, lest he should look
    for that he ought not
    and he should perish.
    And whosoever is commanded to look in them,
    the same is called seer.

### mosiah 9:3

before:
    And yet, I being over-zealous to inherit the land of our fathers,
    collected as many as were desirous to go up to possess the land,
    and started again on our journey into the wilderness to go up to the land;
    but we were smitten with famine
    and sore afflictions; for we were slow to remember the Lord our God.

after:
    And yet, I being over-zealous to inherit the land of our fathers,
    collected as many as were desirous to go up to possess the land,
    and started again on our journey into the wilderness to go up to the land;
    but we were smitten with famine and sore afflictions;
    for we were slow to remember the Lord our God.

### mosiah 11:20

before:
    And it came to pass that there was a man among them whose name was Abinadi;
    and he went forth among them,
    and began to prophesy, saying:
    Behold, thus saith the Lord,
    and thus hath he commanded me, saying, Go forth,
    and say unto this people, thus saith the Lord--
    Wo be unto this people, for I have seen their abominations, and their wickedness, and their whoredoms;
    and except they repent
    I will visit them in mine anger.

after:
    And it came to pass that there was a man among them whose name was Abinadi;
    and he went forth among them,
    and began to prophesy, saying:
    Behold, thus saith the Lord,
    and thus hath he commanded me, saying, Go forth,
    and say unto this people, thus saith the Lord--
    Wo be unto this people,
    for I have seen their abominations, and their wickedness, and their whoredoms;
    and except they repent
    I will visit them in mine anger.

### mosiah 12:22

before:
    Thy watchmen shall lift up the voice;
    with the voice together shall they sing; for they shall see eye to eye when the Lord shall bring again Zion;

after:
    Thy watchmen shall lift up the voice;
    with the voice together shall they sing;
    for they shall see eye to eye when the Lord shall bring again Zion;

### mosiah 13:3

before:
    Touch me not,
    for God shall smite you
    if ye lay your hands upon me, for I have not delivered the message which the Lord sent me to deliver;
    neither have I told you that which ye requested that I should tell;
    therefore, God will not suffer that I shall be destroyed at this time.

after:
    Touch me not,
    for God shall smite you
    if ye lay your hands upon me,
    for I have not delivered the message which the Lord sent me to deliver;
    neither have I told you that which ye requested that I should tell;
    therefore, God will not suffer that I shall be destroyed at this time.

### mosiah 13:11

before:
    And now I read unto you the remainder of the commandments of God, for I perceive that they are not written in your hearts;
    I perceive that ye have studied and taught iniquity the most part of your lives.

after:
    And now I read unto you the remainder of the commandments of God,
    for I perceive that they are not written in your hearts;
    I perceive that ye have studied and taught iniquity the most part of your lives.

### mosiah 13:15

before:
    Thou shalt not take the name of the Lord thy God in vain; for the Lord will not hold him guiltless
    that taketh his name in vain.

after:
    Thou shalt not take the name of the Lord thy God in vain;
    for the Lord will not hold him guiltless
    that taketh his name in vain.

### mosiah 13:25

before:
    And it came to pass that after Abinadi had made an end of these sayings that he said unto them:
    Have ye taught this people that they should observe to do all these things for to keep these commandments?

after:
    And it came to pass that after Abinadi had made an end of these sayings that he said unto them:
    Have ye taught this people that they should observe to do all these things
    for to keep these commandments?

### mosiah 14:9

before:
    And he made his grave with the wicked,
    and with the rich in his death; because he had done no evil,
    neither was any deceit in his mouth.

after:
    And he made his grave with the wicked,
    and with the rich in his death;
    because he had done no evil,
    neither was any deceit in his mouth.

### mosiah 14:11

before:
    He shall see the travail of his soul, and shall be satisfied;
    by his knowledge shall my righteous servant justify many; for he shall bear their iniquities.

after:
    He shall see the travail of his soul, and shall be satisfied;
    by his knowledge shall my righteous servant justify many;
    for he shall bear their iniquities.

### mosiah 15:27

before:
    Therefore ought ye not to tremble?
    For salvation cometh to none such;
    for the Lord hath redeemed none such;
    yea, neither can the Lord redeem such; for he cannot deny himself;
    for he cannot deny justice when it has its claim.

after:
    Therefore ought ye not to tremble?
    For salvation cometh to none such;
    for the Lord hath redeemed none such;
    yea, neither can the Lord redeem such;
    for he cannot deny himself;
    for he cannot deny justice when it has its claim.

### mosiah 15:29

before:
    Yea, Lord, thy watchmen shall lift up their voice;
    with the voice together shall they sing; for they shall see eye to eye, when the Lord shall bring again Zion.

after:
    Yea, Lord, thy watchmen shall lift up their voice;
    with the voice together shall they sing;
    for they shall see eye to eye, when the Lord shall bring again Zion.

### mosiah 16:2

before:
    And then shall the wicked be cast out,
    and they shall have cause to howl, and weep, and wail,
    and gnash their teeth; and this because they would not hearken unto the voice of the Lord;
    therefore the Lord redeemeth them not.

after:
    And then shall the wicked be cast out,
    and they shall have cause to howl, and weep, and wail,
    and gnash their teeth;
    and this because they would not hearken unto the voice of the Lord;
    therefore the Lord redeemeth them not.

### mosiah 16:12

before:
    Having gone according to their own carnal wills and desires;
    having never called upon the Lord while the arms of mercy were extended towards them; for the arms of mercy were extended towards them,
    and they would not;
    they being warned of their iniquities
    and yet they would not depart from them;
    and they were commanded to repent
    and yet they would not repent.

after:
    Having gone according to their own carnal wills and desires;
    having never called upon the Lord while the arms of mercy were extended towards them;
    for the arms of mercy were extended towards them,
    and they would not;
    they being warned of their iniquities
    and yet they would not depart from them;
    and they were commanded to repent
    and yet they would not repent.

### mosiah 17:9

before:
    Now Abinadi said unto him:
    I say unto you, I will not recall the words which I have spoken unto you concerning this people, for they are true;
    and that ye may know of their surety I have suffered myself that I have fallen into your hands.

after:
    Now Abinadi said unto him:
    I say unto you, I will not recall the words which I have spoken unto you concerning this people,
    for they are true;
    and that ye may know of their surety I have suffered myself that I have fallen into your hands.

### mosiah 17:20

before:
    And now, when Abinadi had said these words,
    he fell, having suffered death by fire;
    yea, having been put to death because he would not deny the commandments of God,
    having sealed the truth of his words by his death.

after:
    And now, when Abinadi had said these words,
    he fell, having suffered death by fire;
    yea, having been put to death
    because he would not deny the commandments of God,
    having sealed the truth of his words by his death.

### mosiah 19:7

before:
    And now the king cried out in the anguish of his soul, saying:
    Gideon, spare me, for the Lamanites are upon us,
    and they will destroy us;
    yea, they will destroy my people.

after:
    And now the king cried out in the anguish of his soul, saying:
    Gideon, spare me,
    for the Lamanites are upon us,
    and they will destroy us;
    yea, they will destroy my people.

### mosiah 20:21

before:
    For are not the words of Abinadi fulfilled,
    which he prophesied against us--and all this because we would not hearken unto the words of the Lord,
    and turn from our iniquities?

after:
    For are not the words of Abinadi fulfilled,
    which he prophesied against us--and all this
    because we would not hearken unto the words of the Lord,
    and turn from our iniquities?

### mosiah 21:10

before:
    Now there were a great many widows in the land,
    and they did cry mightily from day to day, for a great fear of the Lamanites had come upon them.

after:
    Now there were a great many widows in the land,
    and they did cry mightily from day to day,
    for a great fear of the Lamanites had come upon them.

### mosiah 21:29

before:
    Yet Ammon and his brethren were filled with sorrow because so many of their brethren had been slain;

after:
    Yet Ammon and his brethren were filled with sorrow
    because so many of their brethren had been slain;

### mosiah 21:31

before:
    Yea, they did mourn for their departure, for they knew not whither
    they had fled.
    Now they would have gladly joined with them, for they themselves had entered into a covenant with God
    to serve him
    and keep his commandments.

after:
    Yea, they did mourn for their departure,
    for they knew not whither
    they had fled.
    Now they would have gladly joined with them,
    for they themselves had entered into a covenant with God
    to serve him
    and keep his commandments.

### mosiah 23:11

before:
    Nevertheless, in this I do not glory, for I am unworthy to glory of myself.

after:
    Nevertheless, in this I do not glory,
    for I am unworthy to glory of myself.

### mosiah 24:13

before:
    And it came to pass that the voice of the Lord came to them in their afflictions, saying:
    Lift up your heads
    and be of good comfort, for I know of the covenant which ye have made unto me;
    and I will covenant with my people
    and deliver them out of bondage.

after:
    And it came to pass that the voice of the Lord came to them in their afflictions, saying:
    Lift up your heads and be of good comfort,
    for I know of the covenant which ye have made unto me;
    and I will covenant with my people
    and deliver them out of bondage.

### mosiah 24:16

before:
    And it came to pass that so great
    was their faith and their patience that the voice of the Lord came unto them again, saying:
    Be of good comfort, for on the morrow I will deliver you out of bondage.

after:
    And it came to pass that so great
    was their faith and their patience that the voice of the Lord came unto them again, saying:
    Be of good comfort,
    for on the morrow I will deliver you out of bondage.

### mosiah 24:20

before:
    And Alma and his people departed into the wilderness;
    and when they had traveled all day
    they pitched their tents in a valley,
    and they called the valley Alma, because he led their way in the wilderness.

after:
    And Alma and his people departed into the wilderness;
    and when they had traveled all day
    they pitched their tents in a valley,
    and they called the valley Alma,
    because he led their way in the wilderness.

### mosiah 26:17

before:
    And blessed art thou because thou hast established a church among this people;
    and they shall be established,
    and they shall be my people.

after:
    And blessed art thou
    because thou hast established a church among this people;
    and they shall be established,
    and they shall be my people.

### mosiah 27:10

before:
    And now it came to pass that while he was going about to destroy the church of God, for he did go about secretly with the sons of Mosiah
    seeking to destroy the church,
    and to lead astray the people of the Lord, contrary to the commandments of God,
    or even the king--

after:
    And now it came to pass that while he was going about to destroy the church of God,
    for he did go about secretly with the sons of Mosiah
    seeking to destroy the church,
    and to lead astray the people of the Lord, contrary to the commandments of God,
    or even the king--

### mosiah 27:13

before:
    Nevertheless he cried again, saying:
    Alma, arise and stand forth, for why persecutest thou the church of God?
    For the Lord hath said:
    This is my church,
    and I will establish it;
    and nothing shall overthrow it,
    save it is the transgression of my people.

after:
    Nevertheless he cried again, saying:
    Alma, arise and stand forth,
    for why persecutest thou the church of God?
    For the Lord hath said:
    This is my church,
    and I will establish it;
    and nothing shall overthrow it,
    save it is the transgression of my people.

### mosiah 27:20

before:
    And they rehearsed unto his father all that had happened unto them;
    and his father rejoiced, for he knew that it was the power of God.

after:
    And they rehearsed unto his father all that had happened unto them;
    and his father rejoiced,
    for he knew that it was the power of God.

### mosiah 28:4

before:
    And thus did the Spirit of the Lord work upon them, for they were the very vilest of sinners.
    And the Lord saw fit in his infinite mercy to spare them;
    nevertheless they suffered much anguish of soul because of their iniquities,
    suffering much and fearing that they should be cast off forever.

after:
    And thus did the Spirit of the Lord work upon them,
    for they were the very vilest of sinners.
    And the Lord saw fit in his infinite mercy to spare them;
    nevertheless they suffered much anguish of soul because of their iniquities,
    suffering much and fearing that they should be cast off forever.

### mosiah 29:20

before:
    But behold, he did deliver them because they did humble themselves before him;
    and because they cried mightily unto him
    he did deliver them out of bondage;
    and thus doth the Lord work with his power in all cases among the children of men,
    extending the arm of mercy towards them that put their trust in him.

after:
    But behold, he did deliver them
    because they did humble themselves before him;
    and because they cried mightily unto him
    he did deliver them out of bondage;
    and thus doth the Lord work with his power in all cases among the children of men,
    extending the arm of mercy towards them that put their trust in him.

### alma 3:2

before:
    Now many women and children had been slain with the sword, and also many of their flocks and their herds;
    and also many of their fields of grain were destroyed, for they were trodden down by the hosts of men.

after:
    Now many women and children had been slain with the sword, and also many of their flocks and their herds;
    and also many of their fields of grain were destroyed,
    for they were trodden down by the hosts of men.

### alma 3:4

before:
    And the Amlicites were distinguished from the Nephites, for they had marked themselves with red in their foreheads after the manner of the Lamanites;
    nevertheless they had not shorn their heads like unto the Lamanites.

after:
    And the Amlicites were distinguished from the Nephites,
    for they had marked themselves with red in their foreheads after the manner of the Lamanites;
    nevertheless they had not shorn their heads like unto the Lamanites.

### alma 3:13

before:
    Now we will return again to the Amlicites, for they also had a mark set upon them;
    yea, they set the mark upon themselves,
    yea, even a mark of red upon their foreheads.

after:
    Now we will return again to the Amlicites,
    for they also had a mark set upon them;
    yea, they set the mark upon themselves,
    yea, even a mark of red upon their foreheads.

### alma 5:25

before:
    I say unto you, Nay;
    except ye make our Creator a liar from the beginning,
    or suppose that he is a liar from the beginning,
    ye cannot suppose that such can have place in the kingdom of heaven;
    but they shall be cast out for they are the children of the kingdom of the devil.

after:
    I say unto you, Nay;
    except ye make our Creator a liar from the beginning,
    or suppose that he is a liar from the beginning,
    ye cannot suppose that such can have place in the kingdom of heaven;
    but they shall be cast out
    for they are the children of the kingdom of the devil.

### alma 5:31

before:
    Wo unto such an one, for he is not prepared,
    and the time is at hand that he must repent
    or he cannot be saved!

after:
    Wo unto such an one,
    for he is not prepared,
    and the time is at hand that he must repent
    or he cannot be saved!

### alma 5:41

before:
    Therefore, if a man bringeth forth good works
    he hearkeneth unto the voice of the good shepherd,
    and he doth follow him;
    but whosoever bringeth forth evil works,
    the same becometh a child of the devil, for he hearkeneth unto his voice,
    and doth follow him.

after:
    Therefore, if a man bringeth forth good works
    he hearkeneth unto the voice of the good shepherd,
    and he doth follow him;
    but whosoever bringeth forth evil works,
    the same becometh a child of the devil,
    for he hearkeneth unto his voice,
    and doth follow him.

### alma 8:26

before:
    And now, Amulek, because thou hast fed me and taken me in,
    thou art blessed;
    for I was an hungered,
    for I had fasted many days.

after:
    And now, Amulek,
    because thou hast fed me and taken me in,
    thou art blessed;
    for I was an hungered,
    for I had fasted many days.

### alma 8:29

before:
    And the word came to Alma, saying:
    Go; and also say unto my servant Amulek, go forth
    and prophesy unto this people,
    saying--Repent ye, for thus saith the Lord,
    except ye repent I will visit this people in mine anger;
    yea, and I will not turn my fierce anger away.

after:
    And the word came to Alma, saying:
    Go; and also say unto my servant Amulek, go forth
    and prophesy unto this people,
    saying--Repent ye,
    for thus saith the Lord,
    except ye repent I will visit this people in mine anger;
    yea, and I will not turn my fierce anger away.

### alma 9:5

before:
    Now they knew not that God could do such marvelous works, for they were a hard-hearted and a stiffnecked people.

after:
    Now they knew not that God could do such marvelous works,
    for they were a hard-hearted and a stiffnecked people.

### alma 9:24

before:
    For behold, the promises of the Lord are extended to the Lamanites,
    but they are not unto you
    if ye transgress; for has not the Lord expressly promised and firmly decreed,
    that if ye will rebel against him that ye shall utterly be destroyed from off the face of the earth?

after:
    For behold, the promises of the Lord are extended to the Lamanites,
    but they are not unto you
    if ye transgress;
    for has not the Lord expressly promised and firmly decreed,
    that if ye will rebel against him that ye shall utterly be destroyed from off the face of the earth?

### alma 10:5

before:
    Nevertheless, after all this, I never have known much of the ways of the Lord, and his mysteries and marvelous power.
    I said
    I never had known much of these things;
    but behold, I mistake, for I have seen much of his mysteries
    and his marvelous power;
    yea, even in the preservation of the lives of this people.

after:
    Nevertheless, after all this, I never have known much of the ways of the Lord, and his mysteries and marvelous power.
    I said
    I never had known much of these things;
    but behold, I mistake,
    for I have seen much of his mysteries and his marvelous power;
    yea, even in the preservation of the lives of this people.

### alma 10:6

before:
    Nevertheless, I did harden my heart, for I was called many times
    and I would not hear;
    therefore I knew concerning these things,
    yet I would not know;
    therefore I went on rebelling against God,
    in the wickedness of my heart, even until the fourth day of this seventh month, which is in the tenth year of the reign of the judges.

after:
    Nevertheless, I did harden my heart,
    for I was called many times
    and I would not hear;
    therefore I knew concerning these things,
    yet I would not know;
    therefore I went on rebelling against God,
    in the wickedness of my heart, even until the fourth day of this seventh month, which is in the tenth year of the reign of the judges.

### alma 11:4

before:
    Now these are the names of the different pieces of their gold,
    and of their silver, according to their value.
    And the names are given by the Nephites, for they did not reckon after the manner of the Jews who were at Jerusalem;
    neither did they measure after the manner of the Jews;
    but they altered their reckoning and their measure, according to the minds and the circumstances of the people,
    in every generation, until the reign of the judges, they having been established by king Mosiah.

after:
    Now these are the names of the different pieces of their gold,
    and of their silver, according to their value.
    And the names are given by the Nephites,
    for they did not reckon after the manner of the Jews who were at Jerusalem;
    neither did they measure after the manner of the Jews;
    but they altered their reckoning and their measure, according to the minds and the circumstances of the people,
    in every generation, until the reign of the judges, they having been established by king Mosiah.

### alma 11:34

before:
    And Zeezrom said again:
    Shall he save his people in their sins?
    And Amulek answered
    and said unto him:
    I say unto you he shall not, for it is impossible for him to deny his word.

after:
    And Zeezrom said again:
    Shall he save his people in their sins?
    And Amulek answered
    and said unto him:
    I say unto you he shall not,
    for it is impossible for him to deny his word.

### alma 11:36

before:
    Now Amulek saith again unto him:
    Behold thou hast lied, for thou sayest that I spake as though I had authority to command God
    because I said he shall not save his people in their sins.

after:
    Now Amulek saith again unto him:
    Behold thou hast lied,
    for thou sayest that I spake as though I had authority to command God
    because I said he shall not save his people in their sins.

### alma 13:18

before:
    But Melchizedek having exercised mighty faith,
    and received the office of the high priesthood according to the holy order of God,
    did preach repentance unto his people.
    And behold, they did repent;
    and Melchizedek did establish peace in the land in his days;
    therefore he was called the prince of peace, for he was the king of Salem;
    and he did reign under his father.

after:
    But Melchizedek having exercised mighty faith,
    and received the office of the high priesthood according to the holy order of God,
    did preach repentance unto his people.
    And behold, they did repent;
    and Melchizedek did establish peace in the land in his days;
    therefore he was called the prince of peace,
    for he was the king of Salem;
    and he did reign under his father.

### alma 14:15

before:
    Behold, ye see that ye had not power to save those who had been cast into the fire;
    neither has God saved them because they were of thy faith.
    And the judge smote them again upon their cheeks,
    and asked: What say ye for yourselves?

after:
    Behold, ye see that ye had not power to save those who had been cast into the fire;
    neither has God saved them
    because they were of thy faith.
    And the judge smote them again upon their cheeks,
    and asked: What say ye for yourselves?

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
    And now so great was the scent thereof that the people did not go in to possess the land of Ammonihah for many years.
    And it was called Desolation of Nehors;
    for they were of the profession of Nehor, who were slain;
    and their lands remained desolate.

### alma 17:2

before:
    Now these sons of Mosiah were with Alma at the time the angel first appeared unto him;
    therefore Alma did rejoice exceedingly
    to see his brethren;
    and what added more to his joy,
    they were still his brethren in the Lord;
    yea, and they had waxed strong in the knowledge of the truth; for they were men of a sound understanding
    and they had searched the scriptures diligently, that they might know the word of God.

after:
    Now these sons of Mosiah were with Alma at the time the angel first appeared unto him;
    therefore Alma did rejoice exceedingly
    to see his brethren;
    and what added more to his joy,
    they were still his brethren in the Lord;
    yea, and they had waxed strong in the knowledge of the truth;
    for they were men of a sound understanding
    and they had searched the scriptures diligently, that they might know the word of God.

### alma 17:35

before:
    Therefore they did not fear Ammon, for they supposed that one of their men could slay him according to their pleasure,
    for they knew not that the Lord had promised Mosiah that he would deliver his sons out of their hands;
    neither did they know anything concerning the Lord;
    therefore they delighted in the destruction of their brethren;
    and for this cause they stood to scatter the flocks of the king.

after:
    Therefore they did not fear Ammon,
    for they supposed that one of their men could slay him according to their pleasure,
    for they knew not that the Lord had promised Mosiah that he would deliver his sons out of their hands;
    neither did they know anything concerning the Lord;
    therefore they delighted in the destruction of their brethren;
    and for this cause they stood to scatter the flocks of the king.

### alma 18:3

before:
    And they answered the king, and said:
    Whether he be the Great Spirit or a man,
    we know not;
    but this much we do know, that he cannot be slain by the enemies of the king;
    neither can they scatter the king's flocks when he is with us,
    because of his expertness and great strength;
    therefore, we know that he is a friend to the king.
    And now, O king,
    we do not believe that a man has such great power, for we know he cannot be slain.

after:
    And they answered the king, and said:
    Whether he be the Great Spirit or a man,
    we know not;
    but this much we do know, that he cannot be slain by the enemies of the king;
    neither can they scatter the king's flocks when he is with us,
    because of his expertness and great strength;
    therefore, we know that he is a friend to the king.
    And now, O king,
    we do not believe that a man has such great power,
    for we know he cannot be slain.

### alma 18:32

before:
    And Ammon said:
    Yea, and he looketh down upon all the children of men;
    and he knows all the thoughts and intents of the heart; for by his hand were they all created from the beginning.

after:
    And Ammon said:
    Yea, and he looketh down upon all the children of men;
    and he knows all the thoughts and intents of the heart;
    for by his hand were they all created from the beginning.

### alma 18:39

before:
    But this is not all; for he expounded unto them the plan of redemption, which was prepared from the foundation of the world;
    and he also made known unto them concerning the coming of Christ,
    and all the works of the Lord did he make known unto them.

after:
    But this is not all;
    for he expounded unto them the plan of redemption, which was prepared from the foundation of the world;
    and he also made known unto them concerning the coming of Christ,
    and all the works of the Lord did he make known unto them.

### alma 19:20

before:
    But others rebuked them, saying:
    The king hath brought this evil upon his house, because he slew his servants who had had their flocks scattered at the waters of Sebus.

after:
    But others rebuked them, saying:
    The king hath brought this evil upon his house,
    because he slew his servants who had had their flocks scattered at the waters of Sebus.

### alma 20:27

before:
    And I will also grant unto thee that thy brethren may be cast out of prison,
    and thou and thy brethren may come unto me, in my kingdom; for I shall greatly desire to see thee.
    For the king was greatly astonished at the words which he had spoken,
    and also at the words which had been spoken by his son Lamoni,
    therefore he was desirous to learn them.

after:
    And I will also grant unto thee that thy brethren may be cast out of prison,
    and thou and thy brethren may come unto me, in my kingdom;
    for I shall greatly desire to see thee.
    For the king was greatly astonished at the words which he had spoken,
    and also at the words which had been spoken by his son Lamoni,
    therefore he was desirous to learn them.

### alma 20:29

before:
    And when Ammon did meet them
    he was exceedingly sorrowful, for behold they were naked,
    and their skins were worn exceedingly because of being bound with strong cords.
    And they also had suffered hunger, thirst, and all kinds of afflictions;
    nevertheless they were patient in all their sufferings.

after:
    And when Ammon did meet them
    he was exceedingly sorrowful,
    for behold they were naked,
    and their skins were worn exceedingly
    because of being bound with strong cords.
    And they also had suffered hunger, thirst, and all kinds of afflictions;
    nevertheless they were patient in all their sufferings.

### alma 24:13

before:
    Behold, I say unto you, Nay, let us retain our swords that they be not stained with the blood of our brethren; for perhaps,
    if we should stain our swords again
    they can no more be washed bright
    through the blood of the Son of our great God, which shall be shed for the atonement of our sins.

after:
    Behold, I say unto you, Nay, let us retain our swords that they be not stained with the blood of our brethren;
    for perhaps, if we should stain our swords again
    they can no more be washed bright
    through the blood of the Son of our great God, which shall be shed for the atonement of our sins.

### alma 24:25

before:
    And it came to pass that they threw down their weapons of war,
    and they would not take them again, for they were stung for the murders which they had committed;
    and they came down even as their brethren,
    relying upon the mercies of those whose arms were lifted to slay them.

after:
    And it came to pass that they threw down their weapons of war,
    and they would not take them again,
    for they were stung for the murders which they had committed;
    and they came down even as their brethren,
    relying upon the mercies of those whose arms were lifted to slay them.

### alma 26:12

before:
    Yea, I know that I am nothing;
    as to my strength I am weak;
    therefore I will not boast of myself,
    but I will boast of my God, for in his strength I can do all things;
    yea, behold, many mighty miracles we have wrought in this land, for which we will praise his name forever.

after:
    Yea, I know that I am nothing;
    as to my strength I am weak;
    therefore I will not boast of myself,
    but I will boast of my God,
    for in his strength I can do all things;
    yea, behold, many mighty miracles we have wrought in this land, for which we will praise his name forever.

### alma 26:16

before:
    Therefore, let us glory,
    yea, we will glory in the Lord;
    yea, we will rejoice, for our joy is full;
    yea, we will praise our God forever.
    Behold, who can glory too much in the Lord?
    Yea, who can say too much of his great power, and of his mercy, and of his long-suffering towards the children of men?
    Behold, I say unto you, I cannot say the smallest part which I feel.

after:
    Therefore, let us glory,
    yea, we will glory in the Lord;
    yea, we will rejoice,
    for our joy is full;
    yea, we will praise our God forever.
    Behold, who can glory too much in the Lord?
    Yea, who can say too much of his great power, and of his mercy, and of his long-suffering towards the children of men?
    Behold, I say unto you, I cannot say the smallest part which I feel.

### alma 27:12

before:
    Get this people out of this land,
    that they perish not;
    for Satan has great hold on the hearts of the Amalekites, who do stir up the Lamanites to anger against their brethren
    to slay them;
    therefore get thee out of this land;
    and blessed are this people in this generation, for I will preserve them.

after:
    Get this people out of this land,
    that they perish not;
    for Satan has great hold on the hearts of the Amalekites, who do stir up the Lamanites to anger against their brethren
    to slay them;
    therefore get thee out of this land;
    and blessed are this people in this generation,
    for I will preserve them.

### alma 27:27

before:
    And they were among the people of Nephi,
    and also numbered among the people who were of the church of God.
    And they were also distinguished for their zeal towards God, and also towards men; for they were perfectly honest and upright in all things;
    and they were firm in the faith of Christ,
    even unto the end.

after:
    And they were among the people of Nephi,
    and also numbered among the people who were of the church of God.
    And they were also distinguished for their zeal towards God, and also towards men;
    for they were perfectly honest and upright in all things;
    and they were firm in the faith of Christ,
    even unto the end.

### alma 28:11

before:
    And the bodies of many thousands are laid low in the earth,
    while the bodies of many thousands are moldering in heaps upon the face of the earth;
    yea, and many thousands are mourning for the loss of their kindred, because they have reason to fear, according to the promises of the Lord,
    that they are consigned to a state of endless wo.

after:
    And the bodies of many thousands are laid low in the earth,
    while the bodies of many thousands are moldering in heaps upon the face of the earth;
    yea, and many thousands are mourning for the loss of their kindred,
    because they have reason to fear, according to the promises of the Lord,
    that they are consigned to a state of endless wo.

### alma 30:53

before:
    But behold, the devil hath deceived me;
    for he appeared unto me in the form of an angel,
    and said unto me:
    Go and reclaim this people,
    for they have all gone astray after an unknown God.
    And he said unto me:
    There is no God;
    yea, and he taught me that which I should say.
    And I have taught his words;
    and I taught them because they were pleasing unto the carnal mind;
    and I taught them,
    even until I had much success, insomuch that I verily believed that they were true;
    and for this cause I withstood the truth,
    even until I have brought this great curse upon me.

after:
    But behold, the devil hath deceived me;
    for he appeared unto me in the form of an angel,
    and said unto me:
    Go and reclaim this people,
    for they have all gone astray after an unknown God.
    And he said unto me:
    There is no God;
    yea, and he taught me that which I should say.
    And I have taught his words;
    and I taught them
    because they were pleasing unto the carnal mind;
    and I taught them,
    even until I had much success, insomuch that I verily believed that they were true;
    and for this cause I withstood the truth,
    even until I have brought this great curse upon me.

### alma 31:28

before:
    Behold, O my God,
    their costly apparel,
    and their ringlets, and their bracelets,
    and their ornaments of gold,
    and all their precious things
    which they are ornamented with;
    and behold, their hearts are set upon them,
    and yet they cry unto thee and say
    --We thank thee, O God, for we are a chosen people unto thee,
    while others shall perish.

after:
    Behold, O my God,
    their costly apparel,
    and their ringlets, and their bracelets,
    and their ornaments of gold,
    and all their precious things
    which they are ornamented with;
    and behold, their hearts are set upon them,
    and yet they cry unto thee and say
    --We thank thee,
    O God, for we are a chosen people unto thee,
    while others shall perish.

### alma 31:38

before:
    And the Lord provided for them that they should hunger not,
    neither should they thirst;
    yea, and he also gave them strength, that they should suffer no manner of afflictions,
    save it were swallowed up in the joy of Christ.
    Now this was according to the prayer of Alma; and this because he prayed in faith.

after:
    And the Lord provided for them that they should hunger not,
    neither should they thirst;
    yea, and he also gave them strength, that they should suffer no manner of afflictions,
    save it were swallowed up in the joy of Christ.
    Now this was according to the prayer of Alma; and this
    because he prayed in faith.

### alma 32:6

before:
    And now when Alma heard this,
    he turned him about, his face immediately towards him,
    and he beheld with great joy; for he beheld that their afflictions had truly humbled them,
    and that they were in a preparation to hear the word.

after:
    And now when Alma heard this,
    he turned him about, his face immediately towards him,
    and he beheld with great joy;
    for he beheld that their afflictions had truly humbled them,
    and that they were in a preparation to hear the word.

### alma 32:18

before:
    Now I ask, is this faith?
    Behold, I say unto you, Nay; for if a man knoweth a thing he hath no cause to believe,
    for he knoweth it.

after:
    Now I ask, is this faith?
    Behold, I say unto you, Nay;
    for if a man knoweth a thing he hath no cause to believe,
    for he knoweth it.

### alma 32:24

before:
    And now, my beloved brethren,
    as ye have desired to know of me what ye shall do because ye are afflicted and cast out--
    now I do not desire that ye should suppose that I mean to judge you only according to that which is true--

after:
    And now, my beloved brethren,
    as ye have desired to know of me what ye shall do
    because ye are afflicted and cast out--
    now I do not desire that ye should suppose that I mean to judge you only according to that which is true--

### alma 32:25

before:
    For I do not mean that ye all of you
    have been compelled to humble yourselves;
    for I verily believe that there are some among you who would humble themselves, let them be in whatsoever circumstances they might.

after:
    For I do not mean that ye all of you
    have been compelled to humble yourselves;
    for I verily
    believe that there are some among you who would humble themselves, let them be in whatsoever circumstances they might.

### alma 32:30

before:
    But behold, as the seed swelleth, and sprouteth, and beginneth to grow,
    then you must needs say that the seed is good; for behold it swelleth, and sprouteth, and beginneth to grow.
    And now, behold, will not this strengthen your faith?
    Yea, it will strengthen your faith: for ye will say
    I know that this is a good seed;
    for behold it sprouteth and beginneth to grow.

after:
    But behold, as the seed swelleth, and sprouteth, and beginneth to grow,
    then you must needs say that the seed is good; for behold it swelleth, and sprouteth, and beginneth to grow.
    And now, behold, will not this strengthen your faith?
    Yea, it will strengthen your faith:
    for ye will say
    I know that this is a good seed;
    for behold it sprouteth and beginneth to grow.

### alma 32:35

before:
    O then, is not this real?
    I say unto you, Yea, because it is light;
    and whatsoever is light, is good, because it is discernible,
    therefore ye must know that it is good;
    and now behold, after ye have tasted this light
    is your knowledge perfect?

after:
    O then, is not this real?
    I say unto you, Yea, because it is light;
    and whatsoever is light, is good,
    because it is discernible,
    therefore ye must know that it is good;
    and now behold, after ye have tasted this light
    is your knowledge perfect?

### alma 32:39

before:
    Now, this is not because the seed was not good,
    neither is it because the fruit thereof would not be desirable;
    but it is because your ground is barren,
    and ye will not nourish the tree,
    therefore ye cannot have the fruit thereof.

after:
    Now, this is not because the seed was not good,
    neither is it
    because the fruit thereof would not be desirable;
    but it is because your ground is barren,
    and ye will not nourish the tree,
    therefore ye cannot have the fruit thereof.

### alma 33:2

before:
    And Alma said unto them:
    Behold, ye have said that ye could not worship your God because ye are cast out of your synagogues.
    But behold, I say unto you, if ye suppose that ye cannot worship God,
    ye do greatly err,
    and ye ought to search the scriptures;
    if ye suppose that they have taught you this,
    ye do not understand them.

after:
    And Alma said unto them:
    Behold, ye have said that ye could not worship your God
    because ye are cast out of your synagogues.
    But behold, I say unto you, if ye suppose that ye cannot worship God,
    ye do greatly err,
    and ye ought to search the scriptures;
    if ye suppose that they have taught you this,
    ye do not understand them.

### alma 33:4

before:
    For he said:
    Thou art merciful, O God, for thou hast heard my prayer,
    even when I was in the wilderness;
    yea, thou wast merciful
    when I prayed concerning those who were mine enemies,
    and thou didst turn them to me.

after:
    For he said:
    Thou art merciful,
    O God, for thou hast heard my prayer,
    even when I was in the wilderness;
    yea, thou wast merciful
    when I prayed concerning those who were mine enemies,
    and thou didst turn them to me.

### alma 33:11

before:
    And thou didst hear me because of mine afflictions and my sincerity;
    and it is because of thy Son that thou hast been thus merciful unto me,
    therefore I will cry unto thee in all mine afflictions, for in thee is my joy;
    for thou hast turned thy judgments away from me, because of thy Son.

after:
    And thou didst hear me because of mine afflictions and my sincerity;
    and it is because of thy Son that thou hast been thus merciful unto me,
    therefore I will cry unto thee in all mine afflictions,
    for in thee is my joy;
    for thou hast turned thy judgments away from me, because of thy Son.

### alma 34:18

before:
    Yea, cry unto him for mercy; for he is mighty to save.

after:
    Yea, cry unto him for mercy;
    for he is mighty to save.

### alma 36:7

before:
    And behold, he spake unto us, as it were the voice of thunder,
    and the whole earth did tremble beneath our feet;
    and we all fell to the earth, for the fear of the Lord came upon us.

after:
    And behold, he spake unto us, as it were the voice of thunder,
    and the whole earth did tremble beneath our feet;
    and we all fell to the earth,
    for the fear of the Lord came upon us.

### alma 36:12

before:
    But I was racked with eternal torment, for my soul was harrowed up to the greatest degree
    and racked with all my sins.

after:
    But I was racked with eternal torment,
    for my soul was harrowed up to the greatest degree
    and racked with all my sins.

### alma 36:28

before:
    And I know that he will raise me up at the last day, to dwell with him in glory;
    yea, and I will praise him forever, for he has brought our fathers out of Egypt,
    and he has swallowed up the Egyptians in the Red Sea;
    and he led them by his power into the promised land;
    yea, and he has delivered them out of bondage and captivity from time to time.

after:
    And I know that he will raise me up at the last day, to dwell with him in glory;
    yea, and I will praise him forever,
    for he has brought our fathers out of Egypt,
    and he has swallowed up the Egyptians in the Red Sea;
    and he led them by his power into the promised land;
    yea, and he has delivered them out of bondage and captivity from time to time.

### alma 38:13

before:
    Do not pray
    as the Zoramites do, for ye have seen that they pray to be heard of men,
    and to be praised for their wisdom.

after:
    Do not pray
    as the Zoramites do,
    for ye have seen that they pray to be heard of men,
    and to be praised for their wisdom.

### alma 40:26

before:
    But behold, an awful death cometh upon the wicked; for they die as to things pertaining to things of righteousness;
    for they are unclean,
    and no unclean thing can inherit the kingdom of God;
    but they are cast out, and consigned to partake of the fruits of their labors or their works, which have been evil;
    and they drink the dregs of a bitter cup.

after:
    But behold, an awful death cometh upon the wicked;
    for they die as to things pertaining to things of righteousness;
    for they are unclean,
    and no unclean thing can inherit the kingdom of God;
    but they are cast out, and consigned to partake of the fruits of their labors or their works, which have been evil;
    and they drink the dregs of a bitter cup.

### alma 41:10

before:
    Do not suppose, because it has been spoken concerning restoration, that ye shall be restored from sin to happiness.
    Behold, I say unto you, wickedness never was happiness.

after:
    Do not suppose,
    because it has been spoken concerning restoration, that ye shall be restored from sin to happiness.
    Behold, I say unto you, wickedness never was happiness.

### alma 47:5

before:
    And now he had got the command of those parts of the Lamanites who were in favor of the king;
    and he sought to gain favor of those who were not obedient;
    therefore he went forward to the place which was called Onidah, for thither had all the Lamanites fled;
    for they discovered the army coming,
    and, supposing that they were coming to destroy them,
    therefore they fled to Onidah, to the place of arms.

after:
    And now he had got the command of those parts of the Lamanites who were in favor of the king;
    and he sought to gain favor of those who were not obedient;
    therefore he went forward to the place which was called Onidah,
    for thither had all the Lamanites fled;
    for they discovered the army coming,
    and, supposing that they were coming to destroy them,
    therefore they fled to Onidah, to the place of arms.

### alma 48:23

before:
    Now, they were sorry to take up arms against the Lamanites, because they did not delight in the shedding of blood;
    yea, and this was not all
    --they were sorry to be the means of sending so many of their brethren out of this world
    into an eternal world, unprepared to meet their God.

after:
    Now, they were sorry to take up arms against the Lamanites,
    because they did not delight in the shedding of blood;
    yea, and this was not all
    --they were sorry to be the means of sending so many of their brethren out of this world
    into an eternal world, unprepared to meet their God.

### alma 49:15

before:
    And now, behold, this was wisdom in Moroni; for he had supposed that they would be frightened at the city Ammonihah;
    and as the city of Noah had hitherto been the weakest part of the land,
    therefore they would march thither to battle;
    and thus it was according to his desires.

after:
    And now, behold, this was wisdom in Moroni;
    for he had supposed that they would be frightened at the city Ammonihah;
    and as the city of Noah had hitherto been the weakest part of the land,
    therefore they would march thither to battle;
    and thus it was according to his desires.

### alma 51:6

before:
    And those who were desirous that Pahoran should remain chief judge over the land
    took upon them the name of freemen;
    and thus was the division among them, for the freemen had sworn or covenanted
    to maintain their rights and the privileges of their religion by a free government.

after:
    And those who were desirous that Pahoran should remain chief judge over the land
    took upon them the name of freemen;
    and thus was the division among them,
    for the freemen had sworn or covenanted
    to maintain their rights and the privileges of their religion by a free government.

### alma 52:8

before:
    And Moroni also sent orders unto him that he should retain all the prisoners who fell
    into his hands; for as the Lamanites had taken many prisoners,
    that he should retain all the prisoners of the Lamanites
    as a ransom for those whom the Lamanites had taken.

after:
    And Moroni also sent orders unto him that he should retain all the prisoners who fell
    into his hands;
    for as the Lamanites had taken many prisoners,
    that he should retain all the prisoners of the Lamanites
    as a ransom for those whom the Lamanites had taken.

### alma 52:28

before:
    And now behold, when the chief captains of the Lamanites had beheld Lehi with his army coming against them,
    they fled in much confusion,
    lest perhaps they should not obtain the city Mulek
    before Lehi should overtake them; for they were wearied because of their march,
    and the men of Lehi were fresh.

after:
    And now behold, when the chief captains of the Lamanites had beheld Lehi with his army coming against them,
    they fled in much confusion,
    lest perhaps they should not obtain the city Mulek
    before Lehi should overtake them;
    for they were wearied because of their march,
    and the men of Lehi were fresh.

### alma 53:21

before:
    Yea, they were men of truth and soberness, for they had been taught to keep the commandments of God
    and to walk uprightly before him.

after:
    Yea, they were men of truth and soberness,
    for they had been taught to keep the commandments of God
    and to walk uprightly before him.

### alma 54:10

before:
    But, But, as the Lord liveth,
    our armies shall come upon you
    except ye withdraw,
    and ye shall soon be visited with death, for we will retain our cities and our lands;
    yea, and we will maintain our religion and the cause of our God.

after:
    But, But, as the Lord liveth,
    our armies shall come upon you
    except ye withdraw,
    and ye shall soon be visited with death,
    for we will retain our cities and our lands;
    yea, and we will maintain our religion and the cause of our God.

### alma 54:16

before:
    I am Ammoron, the king of the Lamanites;
    I am the brother of Amalickiah whom ye have murdered.
    Behold, I will avenge his blood upon you,
    yea, and I will come upon you with my armies for I fear not your threatenings.

after:
    I am Ammoron, the king of the Lamanites;
    I am the brother of Amalickiah whom ye have murdered.
    Behold, I will avenge his blood upon you,
    yea, and I will come upon you with my armies
    for I fear not your threatenings.

### alma 55:20

before:
    But he had obtained his desires; for he had armed those prisoners of the Nephites who were within the wall of the city,
    and had given them power to gain possession of those parts which were within the walls.

after:
    But he had obtained his desires;
    for he had armed those prisoners of the Nephites who were within the wall of the city,
    and had given them power to gain possession of those parts which were within the walls.

### alma 56:4

before:
    Now I need not rehearse unto you concerning their traditions or their unbelief, for thou knowest concerning all these things--

after:
    Now I need not rehearse unto you concerning their traditions or their unbelief,
    for thou knowest concerning all these things--

### alma 60:18

before:
    But why should I say much concerning this matter? For we know not
    but what ye yourselves are seeking for authority.
    We know not
    but what ye are also traitors to your country.

after:
    But why should I say much concerning this matter?
    For we know not
    but what ye yourselves are seeking for authority.
    We know not
    but what ye are also traitors to your country.

### alma 60:19

before:
    Or is it that ye have neglected us because ye are in the heart of our country
    and ye are surrounded by security,
    that ye do not cause food to be sent unto us,
    and also men to strengthen our armies?

after:
    Or is it that ye have neglected us
    because ye are in the heart of our country
    and ye are surrounded by security,
    that ye do not cause food to be sent unto us,
    and also men to strengthen our armies?

### helaman 1:4

before:
    Now these are not all the sons of Pahoran (for he had many),
    but these are they who did contend for the judgment-seat;
    therefore, they did cause three divisions among the people.

after:
    Now these are not all the sons of Pahoran
    (for he had many),
    but these are they who did contend for the judgment-seat;
    therefore, they did cause three divisions among the people.

### helaman 2:9

before:
    Now this did please Kishkumen exceedingly, for he did suppose that he should accomplish his design;
    but behold, the servant of Helaman,
    as they were going forth unto the judgment-seat,
    did stab Kishkumen
    even to the heart,
    that he fell dead without a groan.
    And he ran
    and told Helaman all the things which he had seen,
    and heard, and done.

after:
    Now this did please Kishkumen exceedingly,
    for he did suppose that he should accomplish his design;
    but behold, the servant of Helaman,
    as they were going forth unto the judgment-seat,
    did stab Kishkumen
    even to the heart,
    that he fell dead without a groan.
    And he ran
    and told Helaman all the things which he had seen,
    and heard, and done.

### helaman 7:15

before:
    And because of my mourning and lamentation ye have gathered yourselves together, and do marvel;
    yea, and ye have great need to marvel;
    yea, ye ought to marvel because ye are given away that the devil has got so great hold upon your hearts.

after:
    And because of my mourning and lamentation ye have gathered yourselves together, and do marvel;
    yea, and ye have great need to marvel;
    yea, ye ought to marvel
    because ye are given away that the devil has got so great hold upon your hearts.

### helaman 8:4

before:
    And those judges were angry with him
    because he spake plainly unto them concerning their secret works of darkness;
    nevertheless, they durst not lay their own hands upon him, for they feared the people lest they should cry out against them.

after:
    And those judges were angry with him
    because he spake plainly unto them concerning their secret works of darkness;
    nevertheless, they durst not lay their own hands upon him,
    for they feared the people lest they should cry out against them.

### helaman 8:22

before:
    Our father Lehi
    was driven out of Jerusalem because he testified of these things.
    Nephi also testified of these things, and also almost all of our fathers,
    even down to this time;
    yea, they have testified of the coming of Christ, and have looked forward,
    and have rejoiced in his day which is to come.

after:
    Our father Lehi was driven out of Jerusalem
    because he testified of these things.
    Nephi also testified of these things, and also almost all of our fathers,
    even down to this time;
    yea, they have testified of the coming of Christ, and have looked forward,
    and have rejoiced in his day which is to come.

### helaman 12:15

before:
    And thus, according to his word the earth goeth back,
    and it appeareth unto man that the sun standeth still;
    yea, and behold, this is so; for surely it is the earth that moveth and not the sun.

after:
    And thus, according to his word the earth goeth back,
    and it appeareth unto man that the sun standeth still;
    yea, and behold, this is so;
    for surely it is the earth that moveth and not the sun.

### helaman 13:21

before:
    Behold ye, the people of this great city,
    and hearken unto my words;
    yea, hearken unto the words which the Lord saith;
    for behold, he saith that ye are cursed because of your riches,
    and also are your riches cursed because ye have set your hearts upon them,
    and have not hearkened unto the words of him who gave them unto you.

after:
    Behold ye, the people of this great city,
    and hearken unto my words;
    yea, hearken unto the words which the Lord saith;
    for behold, he saith that ye are cursed because of your riches,
    and also are your riches cursed
    because ye have set your hearts upon them,
    and have not hearkened unto the words of him who gave them unto you.

### helaman 13:32

before:
    And in the days of your poverty ye shall cry unto the Lord;
    and in vain shall ye cry, for your desolation is already come upon you,
    and your destruction is made sure;
    and then shall ye weep and howl in that day,
    saith the Lord of Hosts.
    And then shall ye lament, and say:

after:
    And in the days of your poverty ye shall cry unto the Lord;
    and in vain shall ye cry,
    for your desolation is already come upon you,
    and your destruction is made sure;
    and then shall ye weep and howl in that day,
    saith the Lord of Hosts.
    And then shall ye lament, and say:

### helaman 14:4

before:
    Therefore, there shall be one day and a night and a day,
    as if it were one day
    and there were no night;
    and this shall be unto you for a sign; for ye shall know of the rising of the sun and also of its setting;
    therefore they shall know of a surety that there shall be two days and a night;
    nevertheless the night shall not be darkened;
    and it shall be the night
    before he is born.

after:
    Therefore, there shall be one day and a night and a day,
    as if it were one day
    and there were no night;
    and this shall be unto you for a sign;
    for ye shall know of the rising of the sun and also of its setting;
    therefore they shall know of a surety that there shall be two days and a night;
    nevertheless the night shall not be darkened;
    and it shall be the night
    before he is born.

### helaman 15:3

before:
    Yea, wo unto this people who are called the people of Nephi
    except they shall repent,
    when they shall see all these signs and wonders which shall be showed unto them;
    for behold, they have been a chosen people of the Lord;
    yea, the people of Nephi hath he loved,
    and also hath he chastened them;
    yea, in the days of their iniquities hath he chastened them because he loveth them.

after:
    Yea, wo unto this people who are called the people of Nephi
    except they shall repent,
    when they shall see all these signs and wonders which shall be showed unto them;
    for behold, they have been a chosen people of the Lord;
    yea, the people of Nephi hath he loved,
    and also hath he chastened them;
    yea, in the days of their iniquities hath he chastened them
    because he loveth them.

### helaman 16:6

before:
    But the more part of them did not believe in the words of Samuel;
    therefore when they saw that they could not hit him with their stones and their arrows,
    they cried unto their captains, saying:
    Take this fellow
    and bind him, for behold he hath a devil;
    and because of the power of the devil which is in him we cannot hit him with our stones and our arrows;
    therefore take him
    and bind him,
    and away with him.

after:
    But the more part of them did not believe in the words of Samuel;
    therefore when they saw that they could not hit him with their stones and their arrows,
    they cried unto their captains, saying:
    Take this fellow and bind him,
    for behold he hath a devil;
    and because of the power of the devil which is in him we cannot hit him with our stones and our arrows;
    therefore take him
    and bind him,
    and away with him.

### helaman 16:20

before:
    But behold, we know that this is a wicked tradition, which has been handed down unto us by our fathers,
    to cause us that we should believe in some great and marvelous thing which should come to pass, but not among us,
    but in a land which is far distant, a land
    which we know not;
    therefore they can keep us in ignorance, for we cannot witness with our own eyes that they are true.

after:
    But behold, we know that this is a wicked tradition, which has been handed down unto us by our fathers,
    to cause us that we should believe in some great and marvelous thing which should come to pass, but not among us,
    but in a land which is far distant, a land
    which we know not;
    therefore they can keep us in ignorance,
    for we cannot witness with our own eyes that they are true.

### 3 nephi 1:15

before:
    And it came to pass that the words which came unto Nephi were fulfilled,
    according as they had been spoken;
    for behold, at the going down of the sun
    there was no darkness;
    and the people began to be astonished because there was no darkness when the night came.

after:
    And it came to pass that the words which came unto Nephi were fulfilled,
    according as they had been spoken;
    for behold, at the going down of the sun
    there was no darkness;
    and the people began to be astonished
    because there was no darkness when the night came.

### 3 nephi 3:21

before:
    But Gidgiddoni saith unto them:
    The Lord forbid; for if we should go up against them
    the Lord would deliver us into their hands;
    therefore we will prepare ourselves in the center of our lands,
    and we will gather all our armies together,
    and we will not go against them,
    but we will wait till they shall come against us;
    therefore as the Lord liveth,
    if we do this
    he will deliver them into our hands.

after:
    But Gidgiddoni saith unto them:
    The Lord forbid;
    for if we should go up against them
    the Lord would deliver us into their hands;
    therefore we will prepare ourselves in the center of our lands,
    and we will gather all our armies together,
    and we will not go against them,
    but we will wait till they shall come against us;
    therefore as the Lord liveth,
    if we do this
    he will deliver them into our hands.

### 3 nephi 4:10

before:
    But in this thing they were disappointed, for the Nephites did not fear them;
    but they did fear their God
    and did supplicate him for protection;
    therefore, when the armies of Giddianhi did rush upon them
    they were prepared to meet them;
    yea, in the strength of the Lord they did receive them.

after:
    But in this thing they were disappointed,
    for the Nephites did not fear them;
    but they did fear their God
    and did supplicate him for protection;
    therefore, when the armies of Giddianhi did rush upon them
    they were prepared to meet them;
    yea, in the strength of the Lord they did receive them.

### 3 nephi 4:18

before:
    But behold, this was an advantage to the Nephites; for it was impossible for the robbers to lay siege sufficiently long
    to have any effect upon the Nephites, because of their much provision which they had laid up in store,

after:
    But behold, this was an advantage to the Nephites;
    for it was impossible for the robbers to lay siege sufficiently long
    to have any effect upon the Nephites, because of their much provision which they had laid up in store,

### 3 nephi 6:18

before:
    Now they did not sin ignorantly, for they knew the will of God concerning them,
    for it had been taught unto them;
    therefore they did wilfully rebel against God.

after:
    Now they did not sin ignorantly,
    for they knew the will of God concerning them,
    for it had been taught unto them;
    therefore they did wilfully rebel against God.

### 3 nephi 7:5

before:
    Now all this was done,
    and there were no wars as yet among them;
    and all this iniquity had come upon the people because they did yield themselves unto the power of Satan.

after:
    Now all this was done,
    and there were no wars as yet among them;
    and all this iniquity had come upon the people
    because they did yield themselves unto the power of Satan.

### 3 nephi 9:13

before:
    O all ye that are spared because ye were more righteous
    than they, will ye not now return unto me,
    and repent of your sins,
    and be converted, that I may heal you?

after:
    O all ye that are spared
    because ye were more righteous
    than they, will ye not now return unto me,
    and repent of your sins,
    and be converted, that I may heal you?

### 3 nephi 9:19

before:
    And ye shall offer up unto me no more the shedding of blood;
    yea, your sacrifices and your burnt offerings shall be done away, for I will accept none of your sacrifices
    and your burnt offerings.

after:
    And ye shall offer up unto me no more the shedding of blood;
    yea, your sacrifices and your burnt offerings shall be done away,
    for I will accept none of your sacrifices and your burnt offerings.

### 3 nephi 10:16

before:
    Yea, the prophet Zenos did testify of these things,
    and also Zenock spake concerning these things, because they testified particularly concerning us, who are the remnant of their seed.

after:
    Yea, the prophet Zenos did testify of these things,
    and also Zenock spake concerning these things,
    because they testified particularly concerning us, who are the remnant of their seed.

### 3 nephi 11:3

before:
    And it came to pass that while they were thus conversing one with another,
    they heard a voice
    as if it came out of heaven;
    and they cast their eyes round about, for they understood not the voice which they heard;
    and it was not a harsh voice,
    neither was it a loud voice;
    nevertheless, and notwithstanding it being a small voice
    it did pierce them that did hear to the center,
    insomuch that there was no part of their frame that it did not cause to quake;
    yea, it did pierce them to the very soul,
    and did cause their hearts to burn.

after:
    And it came to pass that while they were thus conversing one with another,
    they heard a voice
    as if it came out of heaven;
    and they cast their eyes round about,
    for they understood not the voice which they heard;
    and it was not a harsh voice,
    neither was it a loud voice;
    nevertheless, and notwithstanding it being a small voice
    it did pierce them that did hear to the center,
    insomuch that there was no part of their frame that it did not cause to quake;
    yea, it did pierce them to the very soul,
    and did cause their hearts to burn.

### 3 nephi 11:35

before:
    Verily, verily, I say unto you, that this is my doctrine,
    and I bear record of it from the Father;
    and whoso believeth in me believeth in the Father also;
    and unto him will the Father bear record of me, for he will visit him with fire
    and with the Holy Ghost.

after:
    Verily, verily, I say unto you, that this is my doctrine,
    and I bear record of it from the Father;
    and whoso believeth in me believeth in the Father also;
    and unto him will the Father bear record of me,
    for he will visit him with fire and with the Holy Ghost.

### 3 nephi 12:4

before:
    And again, blessed are all they that mourn, for they shall be comforted.

after:
    And again, blessed are all they that mourn,
    for they shall be comforted.

### 3 nephi 12:5

before:
    And blessed are the meek, for they shall inherit the earth.

after:
    And blessed are the meek,
    for they shall inherit the earth.

### 3 nephi 12:6

before:
    And blessed are all they who do hunger and thirst after righteousness, for they shall be filled with the Holy Ghost.

after:
    And blessed are all they who do hunger and thirst after righteousness,
    for they shall be filled with the Holy Ghost.

### 3 nephi 12:7

before:
    And blessed are the merciful, for they shall obtain mercy.

after:
    And blessed are the merciful,
    for they shall obtain mercy.

### 3 nephi 12:8

before:
    And blessed are
    all the pure in heart, for they shall see God.

after:
    And blessed are
    all the pure in heart,
    for they shall see God.

### 3 nephi 12:9

before:
    And blessed are
    all the peacemakers, for they shall be called the children of God.

after:
    And blessed are all the peacemakers,
    for they shall be called the children of God.

### 3 nephi 13:24

before:
    No man can serve two masters; for either he will hate the one
    and love the other,
    or else he will hold to the one
    and despise the other.
    Ye cannot serve God and Mammon.

after:
    No man can serve two masters;
    for either he will hate the one
    and love the other,
    or else he will hold to the one
    and despise the other.
    Ye cannot serve God and Mammon.

### 3 nephi 13:26

before:
    Behold the fowls of the air, for they sow not,
    neither do they reap nor gather into barns;
    yet your heavenly Father feedeth them.
    Are ye not much better than they?

after:
    Behold the fowls of the air,
    for they sow not,
    neither do they reap nor gather into barns;
    yet your heavenly Father feedeth them.
    Are ye not much better than they?

### 3 nephi 13:34

before:
    Take therefore no thought for the morrow, for the morrow shall take thought for the things of itself.
    Sufficient is the day unto the evil thereof.

after:
    Take therefore no thought for the morrow,
    for the morrow shall take thought
    for the things of itself.
    Sufficient is the day unto the evil thereof.

### 3 nephi 14:25

before:
    And the rain descended,
    and the floods came, and the winds blew,
    and beat upon that house;
    and it fell not, for it was founded upon a rock.

after:
    And the rain descended,
    and the floods came, and the winds blew,
    and beat upon that house;
    and it fell not,
    for it was founded upon a rock.

### 3 nephi 15:6

before:
    Behold, I do not destroy the prophets, for as many as have not been fulfilled in me,
    verily I say unto you, shall all be fulfilled.

after:
    Behold, I do not destroy the prophets,
    for as many as have not been fulfilled in me,
    verily I say unto you, shall all be fulfilled.

### 3 nephi 15:10

before:
    Behold, I have given unto you the commandments;
    therefore keep my commandments.
    And this is the law and the prophets, for they truly testified of me.

after:
    Behold, I have given unto you the commandments;
    therefore keep my commandments.
    And this is the law and the prophets,
    for they truly testified of me.

### 3 nephi 15:22

before:
    And they understood me not, for they supposed it had been the Gentiles;
    for they understood not that the Gentiles should be converted through their preaching.

after:
    And they understood me not,
    for they supposed it had been the Gentiles;
    for they understood not that the Gentiles should be converted through their preaching.

### 3 nephi 16:18

before:
    Thy watchmen shall lift up the voice;
    with the voice together shall they sing, for they shall see eye to eye when the Lord shall bring again Zion.

after:
    Thy watchmen shall lift up the voice;
    with the voice together shall they sing,
    for they shall see eye to eye when the Lord shall bring again Zion.

### 3 nephi 17:7

before:
    Have ye any that are sick among you?
    Bring them hither.
    Have ye any that are lame, or blind, or halt, or maimed, or leprous, or that are withered, or that are deaf,
    or that are afflicted in any manner?
    Bring them hither
    and I will heal them, for I have compassion upon you;
    my bowels are filled with mercy.

after:
    Have ye any that are sick among you?
    Bring them hither.
    Have ye any that are lame, or blind, or halt, or maimed, or leprous, or that are withered, or that are deaf,
    or that are afflicted in any manner?
    Bring them hither
    and I will heal them,
    for I have compassion upon you;
    my bowels are filled with mercy.

### 3 nephi 18:35

before:
    And now I go unto the Father, because it is expedient that I should go unto the Father for your sakes.

after:
    And now I go unto the Father,
    because it is expedient that I should go unto the Father for your sakes.

### 3 nephi 19:24

before:
    And it came to pass that when Jesus had thus prayed unto the Father,
    he came unto his disciples,
    and behold, they did still continue, without ceasing,
    to pray unto him;
    and they did not multiply many words, for it was given unto them what they should pray,
    and they were filled with desire.

after:
    And it came to pass that when Jesus had thus prayed unto the Father,
    he came unto his disciples,
    and behold, they did still continue, without ceasing,
    to pray unto him;
    and they did not multiply many words,
    for it was given unto them what they should pray,
    and they were filled with desire.

### 3 nephi 20:32

before:
    Then shall their watchmen lift up their voice,
    and with the voice together shall they sing; for they shall see eye to eye.

after:
    Then shall their watchmen lift up their voice,
    and with the voice together shall they sing;
    for they shall see eye to eye.

### 3 nephi 21:10

before:
    But behold, the life of my servant shall be in my hand;
    therefore they shall not hurt him,
    although he shall be marred because of them.
    Yet I will heal him, for I will show unto them that my wisdom is greater than the cunning of the devil.

after:
    But behold, the life of my servant shall be in my hand;
    therefore they shall not hurt him,
    although he shall be marred because of them.
    Yet I will heal him,
    for I will show unto them that my wisdom is greater than the cunning of the devil.

### 3 nephi 21:29

before:
    And they shall go out from all nations;
    and they shall not go out in haste,
    nor go by flight, for I will go before them,
    saith the Father,
    and I will be their rearward.

after:
    And they shall go out from all nations;
    and they shall not go out in haste,
    nor go by flight,
    for I will go before them,
    saith the Father,
    and I will be their rearward.

### 3 nephi 24:9

before:
    Ye are cursed with a curse, for ye have robbed me,
    even this whole nation.

after:
    Ye are cursed with a curse,
    for ye have robbed me,
    even this whole nation.

### 3 nephi 27:30

before:
    And now, behold, my joy is great,
    even unto fulness, because of you, and also this generation;
    yea, and even the Father rejoiceth,
    and also all the holy angels, because of you and this generation; for none of them are lost.

after:
    And now, behold, my joy is great,
    even unto fulness, because of you, and also this generation;
    yea, and even the Father rejoiceth,
    and also all the holy angels, because of you and this generation;
    for none of them are lost.

### 3 nephi 28:3

before:
    And he said unto them:
    Blessed are ye because ye desired this thing of me;
    therefore, after that ye are seventy
    and two years old
    ye shall come unto me in my kingdom;
    and with me ye shall find rest.

after:
    And he said unto them:
    Blessed are ye
    because ye desired this thing of me;
    therefore, after that ye are seventy
    and two years old
    ye shall come unto me in my kingdom;
    and with me ye shall find rest.

### 3 nephi 28:5

before:
    And they sorrowed in their hearts, for they durst not speak unto him the thing which they desired.

after:
    And they sorrowed in their hearts,
    for they durst not speak unto him the thing which they desired.

### 3 nephi 28:7

before:
    Therefore, more blessed are ye, for ye shall never taste of death;
    but ye shall live to behold all the doings of the Father unto the children of men,
    even until all things shall be fulfilled according to the will of the Father, when I shall come in my glory
    with the powers of heaven.

after:
    Therefore, more blessed
    are ye, for ye shall never taste of death;
    but ye shall live to behold all the doings of the Father unto the children of men,
    even until all things shall be fulfilled according to the will of the Father, when I shall come in my glory
    with the powers of heaven.

### 3 nephi 28:19

before:
    And they were cast into prison by them who did not belong to the church.
    And the prisons could not hold them, for they were rent in twain.

after:
    And they were cast into prison by them who did not belong to the church.
    And the prisons could not hold them,
    for they were rent in twain.

### 3 nephi 28:25

before:
    Behold, I was about to write the names of those who were never to taste of death,
    but the Lord forbade;
    therefore I write them not, for they are hid from the world.

after:
    Behold, I was about to write the names of those who were never to taste of death,
    but the Lord forbade;
    therefore I write them not,
    for they are hid from the world.

### 4 nephi 1:34

before:
    Nevertheless, the people did harden their hearts, for they were led by many priests
    and false prophets
    to build up many churches,
    and to do all manner of iniquity.
    And they did smite upon the people of Jesus;
    but the people of Jesus did not smite again.
    And thus they did dwindle in unbelief and wickedness, from year to year,
    even until two hundred and thirty years had passed away.

after:
    Nevertheless, the people did harden their hearts,
    for they were led by many priests and false prophets
    to build up many churches,
    and to do all manner of iniquity.
    And they did smite upon the people of Jesus;
    but the people of Jesus did not smite again.
    And thus they did dwindle in unbelief and wickedness, from year to year,
    even until two hundred and thirty years had passed away.

### mormon 2:19

before:
    And wo is me because of their wickedness; for my heart has been filled with sorrow because of their wickedness,
    all my days;
    nevertheless, I know that I shall be lifted up at the last day.

after:
    And wo is me because of their wickedness;
    for my heart has been filled with sorrow because of their wickedness,
    all my days;
    nevertheless, I know that I shall be lifted up at the last day.

### mormon 4:13

before:
    And it came to pass that the Lamanites did take possession of the city Desolation, and this because their number did exceed the number of the Nephites.

after:
    And it came to pass that the Lamanites did take possession of the city Desolation,
    and this because their number did exceed the number of the Nephites.

### mormon 5:12

before:
    Now these things are written unto the remnant of the house of Jacob;
    and they are written after this manner, because it is known of God that wickedness will not bring them forth unto them;
    and they are to be hid up unto the Lord that they may come forth in his own due time.

after:
    Now these things are written unto the remnant of the house of Jacob;
    and they are written after this manner,
    because it is known of God that wickedness will not bring them forth unto them;
    and they are to be hid up unto the Lord that they may come forth in his own due time.

### mormon 8:5

before:
    Behold, my father hath made this record,
    and he hath written the intent thereof.
    And behold, I would write it also
    if I had room upon the plates,
    but I have not;
    and ore I have none, for I am alone.
    My father hath been slain in battle, and all my kinsfolk,
    and I have not friends nor whither to go;
    and how long the Lord will suffer that I may live I know not.

after:
    Behold, my father hath made this record,
    and he hath written the intent thereof.
    And behold, I would write it also
    if I had room upon the plates,
    but I have not;
    and ore I have none,
    for I am alone.
    My father hath been slain in battle, and all my kinsfolk,
    and I have not friends nor whither to go;
    and how long the Lord will suffer that I may live I know not.

### mormon 8:24

before:
    And he knoweth their prayers, that they were in behalf of their brethren.
    And he knoweth their faith, for in his name could they remove mountains;
    and in his name could they cause the earth to shake;
    and by the power of his word did they cause prisons to tumble to the earth;
    yea, even the fiery furnace could not harm them, neither wild beasts
    nor poisonous serpents, because of the power of his word.

after:
    And he knoweth their prayers, that they were in behalf of their brethren.
    And he knoweth their faith,
    for in his name could they remove mountains;
    and in his name could they cause the earth to shake;
    and by the power of his word did they cause prisons to tumble to the earth;
    yea, even the fiery furnace could not harm them, neither wild beasts
    nor poisonous serpents, because of the power of his word.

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
    and it mattereth not,
    for the Lord will uphold such at the last day.
    But wo unto such,
    for they are in the gall of bitterness
    and in the bonds of iniquity.

### ether 2:15

before:
    And the brother of Jared repented of the evil which he had done,
    and did call upon the name of the Lord for his brethren who were with him.
    And the Lord said unto him:
    I will forgive thee and thy brethren of their sins;
    but thou shalt not sin any more, for ye shall remember that my Spirit will not always strive with man;
    wherefore, if ye will sin
    until ye are fully ripe
    ye shall be cut off from the presence of the Lord.
    And these are my thoughts upon the land which I shall give you for your inheritance;
    for it shall be a land choice above all other lands.

after:
    And the brother of Jared repented of the evil which he had done,
    and did call upon the name of the Lord for his brethren who were with him.
    And the Lord said unto him:
    I will forgive thee and thy brethren of their sins;
    but thou shalt not sin any more,
    for ye shall remember that my Spirit will not always strive with man;
    wherefore, if ye will sin
    until ye are fully ripe
    ye shall be cut off from the presence of the Lord.
    And these are my thoughts upon the land which I shall give you for your inheritance;
    for it shall be a land choice above all other lands.

### ether 2:23

before:
    And the Lord said unto the brother of Jared:
    What will ye that I should do that ye may have light in your vessels?
    For behold, ye cannot have windows, for they will be dashed in pieces;
    neither shall ye take fire with you, for ye shall not go by the light of fire.

after:
    And the Lord said unto the brother of Jared:
    What will ye that I should do that ye may have light in your vessels?
    For behold, ye cannot have windows,
    for they will be dashed in pieces;
    neither shall ye take fire with you,
    for ye shall not go by the light of fire.

### ether 2:24

before:
    For behold, ye shall be as a whale in the midst of the sea;
    for the mountain waves shall dash upon you.
    Nevertheless, I will bring you up again out of the depths of the sea; for the winds have gone forth out of my mouth,
    and also the rains and the floods have I sent forth.

after:
    For behold, ye shall be as a whale in the midst of the sea;
    for the mountain waves shall dash upon you.
    Nevertheless, I will bring you up again out of the depths of the sea;
    for the winds have gone forth out of my mouth,
    and also the rains and the floods have I sent forth.

### ether 3:6

before:
    And it came to pass that when the brother of Jared had said these words,
    behold, the Lord stretched forth his hand
    and touched the stones one by one with his finger.
    And the veil was taken from off the eyes of the brother of Jared,
    and he saw the finger of the Lord;
    and it was as the finger of a man, like unto flesh and blood;
    and the brother of Jared fell down before the Lord, for he was struck with fear.

after:
    And it came to pass that when the brother of Jared had said these words,
    behold, the Lord stretched forth his hand
    and touched the stones one by one with his finger.
    And the veil was taken from off the eyes of the brother of Jared,
    and he saw the finger of the Lord;
    and it was as the finger of a man, like unto flesh and blood;
    and the brother of Jared fell down before the Lord,
    for he was struck with fear.

### ether 3:15

before:
    And never have I showed myself unto man whom I have created, for never has man believed in me
    as thou hast.
    Seest thou that ye are created after mine own image?
    Yea, even all men were created in the beginning after mine own image.

after:
    And never have I showed myself unto man whom I have created,
    for never has man believed in me
    as thou hast.
    Seest thou that ye are created after mine own image?
    Yea, even all men were created in the beginning after mine own image.

### ether 3:26

before:
    For he had said unto him in times before, that if he would believe in him that he could show unto him all things--it should be shown unto him;
    therefore the Lord could not withhold anything from him, for he knew that the Lord could show him all things.

after:
    For he had said unto him in times before, that if he would believe in him that he could show unto him all things--it should be shown unto him;
    therefore the Lord could not withhold anything from him,
    for he knew that the Lord could show him all things.

### ether 5:1

before:
    And now I, Moroni,
    have written the words which were commanded me, according to my memory;
    and I have told you the things which I have sealed up; therefore touch them not
    in order that ye may translate; for that thing is forbidden you,
    except by and by it shall be wisdom in God.

after:
    And now I, Moroni,
    have written the words which were commanded me, according to my memory;
    and I have told you the things which I have sealed up; therefore touch them not in order that ye may translate;
    for that thing is forbidden you,
    except by and by it shall be wisdom in God.

### ether 9:20

before:
    And thus the Lord did pour out his blessings upon this land, which was choice above all other lands;
    and he commanded that whoso should possess the land should possess it unto the Lord,
    or they should be destroyed
    when they were ripened in iniquity; for upon such, saith the Lord:
    I will pour out the fulness of my wrath.

after:
    And thus the Lord did pour out his blessings upon this land, which was choice above all other lands;
    and he commanded that whoso should possess the land should possess it unto the Lord,
    or they should be destroyed
    when they were ripened in iniquity;
    for upon such, saith the Lord:
    I will pour out the fulness of my wrath.

### ether 10:2

before:
    And it came to pass that Shez did remember the destruction of his fathers,
    and he did build up a righteous kingdom; for he remembered what the Lord had done in bringing Jared and his brother across the deep;
    and he did walk in the ways of the Lord;
    and he begat sons and daughters.

after:
    And it came to pass that Shez did remember the destruction of his fathers,
    and he did build up a righteous kingdom;
    for he remembered what the Lord had done in bringing Jared and his brother across the deep;
    and he did walk in the ways of the Lord;
    and he begat sons and daughters.

### ether 10:5

before:
    And it came to pass that Riplakish did not do that which was right in the sight of the Lord, for he did have many wives and concubines,
    and did lay that upon men's shoulders which was grievous to be borne;
    yea, he did tax them with heavy taxes;
    and with the taxes he did build many spacious buildings.

after:
    And it came to pass that Riplakish did not do that which was right in the sight of the Lord,
    for he did have many wives and concubines,
    and did lay that upon men's shoulders which was grievous to be borne;
    yea, he did tax them with heavy taxes;
    and with the taxes he did build many spacious buildings.

### ether 11:2

before:
    And it came to pass that the prophets were rejected by the people,
    and they fled unto Com for protection, for the people sought to destroy them.

after:
    And it came to pass that the prophets were rejected by the people,
    and they fled unto Com for protection,
    for the people sought to destroy them.

### ether 12:7

before:
    For it was by faith that Christ showed himself unto our fathers,
    after he had risen from the dead;
    and he showed not himself unto them
    until after they had faith in him;
    wherefore, it must needs be that some had faith in him, for he showed himself not unto the world.

after:
    For it was by faith that Christ showed himself unto our fathers,
    after he had risen from the dead;
    and he showed not himself unto them
    until after they had faith in him;
    wherefore, it must needs be that some had faith in him,
    for he showed himself not unto the world.

### ether 12:20

before:
    And behold, we have seen in this record that one of these was the brother of Jared; for so great was his faith in God,
    that when God put forth his finger
    he could not hide it from the sight of the brother of Jared,
    because of his word which he had spoken unto him, which word he had obtained by faith.

after:
    And behold, we have seen in this record that one of these was the brother of Jared;
    for so great was his faith in God,
    that when God put forth his finger
    he could not hide it from the sight of the brother of Jared,
    because of his word which he had spoken unto him, which word he had obtained by faith.

### ether 12:21

before:
    And after the brother of Jared had beheld the finger of the Lord, because of the promise which the brother of Jared had obtained by faith,
    the Lord could not withhold anything from his sight;
    wherefore he showed him all things, for he could no longer be kept without the veil.

after:
    And after the brother of Jared had beheld the finger of the Lord, because of the promise which the brother of Jared had obtained by faith,
    the Lord could not withhold anything from his sight;
    wherefore he showed him all things,
    for he could no longer be kept without the veil.

### ether 12:24

before:
    And thou hast made us that we could write but little, because of the awkwardness of our hands.
    Behold, thou hast not made us mighty
    in writing like unto the brother of Jared, for thou madest him that the things which he wrote were mighty
    even as thou art,
    unto the overpowering of man to read them.

after:
    And thou hast made us that we could write but little, because of the awkwardness of our hands.
    Behold, thou hast not made us mighty
    in writing like unto the brother of Jared,
    for thou madest him that the things which he wrote were mighty
    even as thou art,
    unto the overpowering of man to read them.

### ether 12:31

before:
    For thus didst thou manifest thyself unto thy disciples; for after they had faith,
    and did speak in thy name, thou didst show thyself unto them in great power.

after:
    For thus didst thou manifest thyself unto thy disciples;
    for after they had faith,
    and did speak in thy name, thou didst show thyself unto them in great power.

### ether 13:7

before:
    For as Joseph brought his father down into the land of Egypt, even so he died there;
    wherefore, the Lord brought a remnant of the seed of Joseph out of the land of Jerusalem,
    that he might be merciful unto the seed of Joseph that they should perish not,
    even as he was merciful unto the father of Joseph that he should perish not.

after:
    For as Joseph brought his father down into the land of Egypt,
    even so he died there;
    wherefore, the Lord brought a remnant of the seed of Joseph out of the land of Jerusalem,
    that he might be merciful unto the seed of Joseph that they should perish not,
    even as he was merciful unto the father of Joseph that he should perish not.

### moroni 2:2

before:
    And he called them by name, saying:
    Ye shall call on the Father in my name, in mighty prayer;
    and after ye have done this ye shall have power that to him upon whom ye shall lay your hands,
    ye shall give the Holy Ghost;
    and in my name shall ye give it, for thus do mine apostles.

after:
    And he called them by name, saying:
    Ye shall call on the Father in my name, in mighty prayer;
    and after ye have done this ye shall have power that to him upon whom ye shall lay your hands,
    ye shall give the Holy Ghost;
    and in my name shall ye give it,
    for thus do mine apostles.

### moroni 7:18

before:
    And now, my brethren,
    seeing that ye know the light by which ye may judge, which light is the light of Christ,
    see that ye do not judge wrongfully; for with that same judgment which ye judge ye shall also be judged.

after:
    And now, my brethren,
    seeing that ye know the light by which ye may judge, which light is the light of Christ,
    see that ye do not judge wrongfully;
    for with that same judgment which ye judge ye shall also be judged.

### moroni 7:27

before:
    Wherefore, my beloved brethren, have miracles ceased because Christ hath ascended into heaven,
    and hath sat down on the right hand of God,
    to claim of the Father his rights of mercy which he hath upon the children of men?

after:
    Wherefore, my beloved brethren, have miracles ceased
    because Christ hath ascended into heaven,
    and hath sat down on the right hand of God,
    to claim of the Father his rights of mercy which he hath upon the children of men?

### moroni 7:38

before:
    For no man can be saved, according to the words of Christ,
    save they shall have faith in his name;
    wherefore, if these things have ceased,
    then has faith ceased also; and awful is the state of man, for they are as though there had been no redemption made.

after:
    For no man can be saved, according to the words of Christ,
    save they shall have faith in his name;
    wherefore, if these things have ceased,
    then has faith ceased also; and awful is the state of man,
    for they are as though there had been no redemption made.

### moroni 8:4

before:
    And now, my son,
    I speak unto you concerning that which grieveth me exceedingly; for it grieveth me that there should disputations rise among you.

after:
    And now, my son,
    I speak unto you concerning that which grieveth me exceedingly;
    for it grieveth me that there should disputations rise among you.

### moroni 8:8

before:
    Listen to the words of Christ, your Redeemer, your Lord and your God.
    Behold, I came into the world not to call the righteous but sinners to repentance;
    the whole need no physician,
    but they that are sick;
    wherefore, little children are whole, for they are not capable of committing sin;
    wherefore the curse of Adam is taken from them in me,
    that it hath no power over them;
    and the law of circumcision is done away in me.

after:
    Listen to the words of Christ, your Redeemer, your Lord and your God.
    Behold, I came into the world not to call the righteous but sinners to repentance;
    the whole need no physician,
    but they that are sick;
    wherefore, little children are whole,
    for they are not capable of committing sin;
    wherefore the curse of Adam is taken from them in me,
    that it hath no power over them;
    and the law of circumcision is done away in me.

### moroni 8:15

before:
    For awful is the wickedness to suppose that God saveth one child because of baptism,
    and the other must perish because he hath no baptism.

after:
    For awful is the wickedness to suppose that God saveth one child because of baptism,
    and the other must perish
    because he hath no baptism.

### moroni 10:25

before:
    And wo be unto the children of men
    if this be the case; for there shall be none that doeth good among you,
    no not one.
    For if there be one among you that doeth good,
    he shall work by the power and gifts of God.

after:
    And wo be unto the children of men
    if this be the case;
    for there shall be none that doeth good among you,
    no not one.
    For if there be one among you that doeth good,
    he shall work by the power and gifts of God.

