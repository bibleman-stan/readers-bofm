# Fix 1: the speech-frame bar exempts direct quotation (SEAM_QUOTE), measured (2026-12-03)

**Why.** The class-2 audit (923963f) found that the speech-frame bar flagged 1,254 published boundaries, and Skousen breaks at 1,162 of them. atu-method ruled this an engine defect: step 2 (a) bars a speech frame from its *content clause*, but "a quotative frame before distinct direct discourse is not barred" (§2.1 complement-vs-quote; m33).

**The test** (`seam_sim.direct_quote`, behind `SEAM_QUOTE`; it never reads punctuation):
- a quote opening with *that*, *whether* or *if* is a content clause, and binds;
- a first-person performative frame (*I say*, *we declare*) binds;
- otherwise the quote stands when its first words show their own speaker: first- or second-person forms, *here* / *now*, an imperative, or an opening *O*, *behold*, *wo* …
- In doubt the BoFM reads indirect (a42) and binds.

**Known limit:** a first-person form that belongs to the frame's own speaker (1 Ne 3:5) cannot be told apart from a quote's own.

**Calibration** (in-script, on the published boundaries; both pass):
- 1 Ne 1:13 *And he read, saying: / Wo, wo …* is exempt;
- Alma 9:18 *I say unto you / that if ye persist* stays barred.

Stan's anchors are unchanged.

## Results

- **The bar audit** with the switch on: the speech-frame count falls **1,254 → 416**, and Skousen still breaks at 376 of those 416. Most are third-person quotes with no person shift to detect (*And he said unto them: / The Lord …*).
- **The complement bar rises 110 → 282.** The parse makes a direct quote the ccomp of *said*, so once the speech-frame bar exempts a quote, the complement bar catches it. **It is over-broad for direct quotation in the same way**, and needs the same exemption: a second engine defect, not an edition breach.
- **Live simulation:** with the switch on, against the shipped edition, **77 verses** change (3 pure removals, 74 adds or moves), nearly all a new break after a speech frame. Skousen: 76 compared; of 100 breaks changed, 62 toward him and 38 away; 43 verses net toward, 27 net away.

## The simulation diff

### 1 nephi 2:16

before:
    And it came to pass that I, Nephi, being exceedingly young, nevertheless being large in stature,
    and also having great desires to know of the mysteries of God, wherefore, I did cry unto the Lord;
    and behold he did visit me,
    and did soften my heart that I did believe all the words which had been spoken by my father;
    wherefore, I did not rebel against him like unto my brothers.

after:
    And it came to pass that I, Nephi, being exceedingly young, nevertheless being large in stature,
    and also having great desires to know of the mysteries of God,
    wherefore, I did cry unto the Lord;
    and behold he did visit me,
    and did soften my heart that I did believe all the words which had been spoken by my father;
    wherefore, I did not rebel against him like unto my brothers.

### 1 nephi 10:15

before:
    And after this manner of language did my father prophesy
    and speak unto my brethren, and also many more things which I do not write in this book;
    for I have written as many of them as were expedient for me in mine other book.

after:
    And after this manner of language did my father prophesy
    and speak unto my brethren,
    and also many more things which I do not write in this book;
    for I have written as many of them as were expedient for me in mine other book.

### 1 nephi 11:1

before:
    For it came to pass after I had desired to know the things that my father had seen,
    and believing that the Lord was able to make them known unto me, as I sat pondering in mine heart
    I was caught away in the Spirit of the Lord,
    yea, into an exceedingly high mountain, which I never had before seen,
    and upon which I never had before set my foot.

after:
    For it came to pass after I had desired to know the things that my father had seen,
    and believing that the Lord was able to make them known unto me,
    as I sat pondering in mine heart
    I was caught away in the Spirit of the Lord,
    yea, into an exceedingly high mountain, which I never had before seen,
    and upon which I never had before set my foot.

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
    And I beheld multitudes of people who were sick, and who were afflicted with all manner of diseases, and with devils
    and unclean spirits;
    and the angel spake
    and showed all these things unto me.
    And they were healed by the power of the Lamb of God;
    and the devils and the unclean spirits were cast out.

### 1 nephi 13:41

before:
    And they must come according to the words which shall be established by the mouth of the Lamb;
    and the words of the Lamb shall be made known in the records of thy seed, as well as in the records of the twelve apostles of the Lamb;
    wherefore they both shall be established in one; for there is one God
    and one Shepherd over all the earth.

after:
    And they must come according to the words which shall be established by the mouth of the Lamb;
    and the words of the Lamb shall be made known
    in the records of thy seed,
    as well as in the records of the twelve apostles of the Lamb;
    wherefore they both shall be established in one; for there is one God
    and one Shepherd over all the earth.

### 1 nephi 16:1

before:
    And now it came to pass that after I, Nephi,
    had made an end of speaking to my brethren, behold they said unto me:
    Thou hast declared unto us hard things, more than we are able to bear.

after:
    And now it came to pass that after I, Nephi,
    had made an end of speaking to my brethren,
    behold they said unto me:
    Thou hast declared unto us hard things, more than we are able to bear.

### 1 nephi 18:6

before:
    And it came to pass that on the morrow, after we had prepared all things, much fruits
    and meat from the wilderness, and honey in abundance, and provisions according to that which the Lord had commanded us, we did go down into the ship, with all our loading
    and our seeds,
    and whatsoever thing we had brought with us, every one according to his age;
    wherefore, we did all go down into the ship, with our wives and our children.

after:
    And it came to pass that on the morrow, after we had prepared all things, much fruits
    and meat from the wilderness, and honey in abundance, and provisions according to that which the Lord had commanded us,
    we did go down into the ship, with all our loading
    and our seeds,
    and whatsoever thing we had brought with us, every one according to his age;
    wherefore, we did all go down into the ship, with our wives and our children.

### 1 nephi 19:2

before:
    And I knew not at the time when I made them that I should be commanded of the Lord to make these plates; wherefore, the record of my father,
    and the genealogy of his fathers,
    and the more part of all our proceedings in the wilderness are engraven upon those first plates of which I have spoken;
    wherefore, the things which transpired before I made these plates
    are, of a truth, more particularly made mention upon the first plates.

after:
    And I knew not at the time when I made them that I should be commanded of the Lord
    to make these plates;
    wherefore, the record of my father, and the genealogy of his fathers,
    and the more part of all our proceedings in the wilderness are engraven upon those first plates of which I have spoken;
    wherefore, the things which transpired before I made these plates
    are, of a truth, more particularly made mention upon the first plates.

### 1 nephi 20:20

before:
    Go ye forth of Babylon,
    flee ye from the Chaldeans,
    with a voice of singing declare ye, tell this, utter to the end of the earth; say ye:
    The Lord hath redeemed his servant Jacob.

after:
    Go ye forth of Babylon,
    flee ye from the Chaldeans,
    with a voice of singing declare ye,
    tell this, utter to the end of the earth; say ye:
    The Lord hath redeemed his servant Jacob.

### 2 nephi 4:14

before:
    For I, Nephi, was constrained to speak unto them, according to his word;
    for I had spoken many things unto them, and also my father,
    before his death; many of which sayings are written upon mine other plates; for a more history part are written upon mine other plates.

after:
    For I, Nephi, was constrained to speak unto them, according to his word;
    for I had spoken many things unto them, and also my father,
    before his death; many of which sayings are written upon mine other plates;
    for a more history part are written upon mine other plates.

### 2 nephi 7:4

before:
    The Lord God hath given me the tongue of the learned, that I should know how
    to speak a word in season unto thee, O house of Israel.
    When ye are weary he waketh morning by morning.
    He waketh mine ear to hear as the learned.

after:
    The Lord God hath given me the tongue of the learned, that I should know how
    to speak a word in season unto thee,
    O house of Israel.
    When ye are weary he waketh morning by morning.
    He waketh mine ear to hear as the learned.

### 2 nephi 10:7

before:
    But behold, thus saith the Lord God:
    When the day cometh that they shall believe in me, that I am Christ, then have I covenanted with their fathers
    that they shall be restored in the flesh, upon the earth, unto the lands of their inheritance.

after:
    But behold, thus saith the Lord God:
    When the day cometh that they shall believe in me, that I am Christ,
    then have I covenanted with their fathers
    that they shall be restored in the flesh, upon the earth, unto the lands of their inheritance.

### 2 nephi 12:3

before:
    And many people shall go and say, Come ye, and let us go up to the mountain of the Lord,
    to the house of the God of Jacob;
    and he will teach us of his ways,
    and we will walk in his paths; for out of Zion shall go forth the law,
    and the word of the Lord from Jerusalem.

after:
    And many people shall go and say,
    Come ye, and let us go up to the mountain of the Lord,
    to the house of the God of Jacob;
    and he will teach us of his ways,
    and we will walk in his paths; for out of Zion shall go forth the law,
    and the word of the Lord from Jerusalem.

### 2 nephi 17:13

before:
    And he said:
    Hear ye now, O house of David;
    is it a small thing for you to weary men,
    but will ye weary my God also?

after:
    And he said:
    Hear ye now,
    O house of David;
    is it a small thing for you to weary men,
    but will ye weary my God also?

### 2 nephi 25:3

before:
    Wherefore, I write unto my people, unto all those that shall receive
    hereafter these things which I write, that they may know the judgments of God, that they come upon all nations,
    according to the word which he hath spoken.

after:
    Wherefore, I write unto my people,
    unto all those that shall receive hereafter these things which I write, that they may know the judgments of God, that they come upon all nations,
    according to the word which he hath spoken.

### 2 nephi 27:22

before:
    Wherefore, when thou hast read the words which I have commanded thee, and obtained the witnesses which I have promised unto thee,
    then shalt thou seal up the book again,
    and hide it up unto me, that I may preserve the words which thou hast not read,
    until I shall see fit in mine own wisdom to reveal all things unto the children of men.

after:
    Wherefore, when thou hast read the words which I have commanded thee,
    and obtained the witnesses which I have promised unto thee,
    then shalt thou seal up the book again,
    and hide it up unto me, that I may preserve the words which thou hast not read,
    until I shall see fit in mine own wisdom to reveal all things unto the children of men.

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
    But behold, I will show unto them,
    saith the Lord of Hosts, that I know all their works.
    For shall the work say of him that made it,
    he made me not? Or shall the thing framed
    say of him that framed it,
    he had no understanding?

### 2 nephi 28:1

before:
    And now, behold, my brethren,
    I have spoken unto you, according as the Spirit hath constrained me;
    wherefore, I know that they must surely come to pass.

after:
    And now, behold, my brethren, I have spoken unto you,
    according as the Spirit hath constrained me;
    wherefore, I know that they must surely come to pass.

### 2 nephi 29:10

before:
    Wherefore, because that ye have a Bible
    ye need not suppose that it contains all my words; neither need ye suppose that I have not caused more to be written.

after:
    Wherefore, because that ye have a Bible
    ye need not suppose that it contains all my words;
    neither need ye suppose that I have not caused more to be written.

### 2 nephi 31:4

before:
    Wherefore, I would that ye should remember that I have spoken unto you concerning that prophet which the Lord showed unto me, that should baptize the Lamb of God,
    which should take away the sins of the world.

after:
    Wherefore, I would that ye should remember that I have spoken unto you
    concerning that prophet which the Lord showed unto me, that should baptize the Lamb of God,
    which should take away the sins of the world.

### jacob 2:22

before:
    And now I make an end of speaking unto you concerning this pride.
    And were it not that I must speak unto you concerning a grosser crime, my heart would rejoice exceedingly because of you.

after:
    And now I make an end of speaking unto you concerning this pride.
    And were it not that I must speak unto you concerning a grosser crime,
    my heart would rejoice exceedingly because of you.

### jacob 5:8

before:
    And behold, saith the Lord of the vineyard, I take away many of these young and tender branches,
    and I will graft them whithersoever I will;
    and it mattereth not that if it so be that the root of this tree will perish,
    I may preserve the fruit thereof unto myself;
    wherefore, I will take these young and tender branches,
    and I will graft them whithersoever I will.

after:
    And behold, saith the Lord of the vineyard,
    I take away many of these young and tender branches,
    and I will graft them whithersoever I will;
    and it mattereth not that if it so be that the root of this tree will perish,
    I may preserve the fruit thereof unto myself;
    wherefore, I will take these young and tender branches,
    and I will graft them whithersoever I will.

### jacob 5:22

before:
    And the Lord of the vineyard said unto him:
    Counsel me not;
    I knew that it was a poor spot of ground;
    wherefore, I said unto thee, I have nourished it this long time,
    and thou beholdest that it hath brought forth much fruit.

after:
    And the Lord of the vineyard said unto him:
    Counsel me not;
    I knew that it was a poor spot of ground;
    wherefore, I said unto thee,
    I have nourished it this long time,
    and thou beholdest that it hath brought forth much fruit.

### jacob 5:43

before:
    And behold this last, whose branch hath withered away, I did plant in a good spot of ground;
    yea, even that which was choice unto me above all other parts of the land of my vineyard.

after:
    And behold this last, whose branch hath withered away,
    I did plant in a good spot of ground;
    yea, even that which was choice unto me above all other parts of the land of my vineyard.

### jacob 7:16

before:
    And it came to pass that he said unto the people:
    Gather together on the morrow,
    for I shall die;
    wherefore, I desire to speak unto the people before I shall die.

after:
    And it came to pass that he said unto the people:
    Gather together on the morrow,
    for I shall die;
    wherefore, I desire to speak unto the people
    before I shall die.

### omni 1:1

before:
    Behold, it came to pass that I,
    Omni, being commanded by my father, Jarom, that I should write somewhat upon these plates, to preserve our genealogy--

after:
    Behold, it came to pass that I, Omni, being commanded by my father,
    Jarom, that I should write somewhat upon these plates, to preserve our genealogy--

### words of mormon 1:3

before:
    And now, I speak somewhat concerning that which I have written;
    for after I had made an abridgment from the plates of Nephi, down to the reign of this king Benjamin,
    of whom Amaleki spake, I searched among the records which had been delivered into my hands,
    and I found these plates, which contained this small account of the prophets, from Jacob down to the reign of this king Benjamin,
    and also many of the words of Nephi.

after:
    And now, I speak somewhat concerning that which I have written;
    for after I had made an abridgment from the plates of Nephi, down to the reign of this king Benjamin,
    of whom Amaleki spake,
    I searched among the records which had been delivered into my hands,
    and I found these plates, which contained this small account of the prophets, from Jacob down to the reign of this king Benjamin,
    and also many of the words of Nephi.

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
    that ye remain from day to day;
    I mean all you who deny the beggar,
    because ye have not;
    I would that ye say in your hearts that:
    I give not because I have not,
    but if I had
    I would give.

### mosiah 7:13

before:
    For I am assured that if ye had known me ye would not have suffered that I should have worn these bands.
    For I am Ammon,
    and am a descendant of Zarahemla,
    and have come up out of the land of Zarahemla
    to inquire concerning our brethren, whom Zeniff brought up out of that land.

after:
    For I am assured that if ye had known me
    ye would not have suffered that I should have worn these bands.
    For I am Ammon,
    and am a descendant of Zarahemla,
    and have come up out of the land of Zarahemla
    to inquire concerning our brethren, whom Zeniff brought up out of that land.

### mosiah 12:1

before:
    And it came to pass that after the space of two years that Abinadi came among them in disguise, that they knew him not,
    and began to prophesy among them, saying:
    Thus has the Lord commanded me, saying--Abinadi, go
    and prophesy unto this my people,
    for they have hardened their hearts against my words;
    they have repented not of their evil doings;
    therefore, I will visit them in my anger,
    yea, in my fierce anger will I visit them in their iniquities and abominations.

after:
    And it came to pass that after the space of two years that Abinadi came among them in disguise, that they knew him not,
    and began to prophesy among them, saying:
    Thus has the Lord commanded me,
    saying--Abinadi, go
    and prophesy unto this my people,
    for they have hardened their hearts against my words;
    they have repented not of their evil doings;
    therefore, I will visit them in my anger,
    yea, in my fierce anger will I visit them in their iniquities and abominations.

### mosiah 12:21

before:
    How beautiful upon the mountains
    are the feet of him that bringeth good tidings; that publisheth peace; that bringeth good tidings of good; that publisheth salvation; that saith unto Zion, Thy God reigneth;

after:
    How beautiful upon the mountains
    are the feet of him that bringeth good tidings; that publisheth peace; that bringeth good tidings of good; that publisheth salvation; that saith unto Zion,
    Thy God reigneth;

### mosiah 12:37

before:
    Now Abinadi said unto them, Have ye done all this?
    I say unto you, Nay, ye have not.
    And have ye taught this people that they should do all these things?
    I say unto you, Nay, ye have not.

after:
    Now Abinadi said unto them,
    Have ye done all this?
    I say unto you, Nay, ye have not.
    And have ye taught this people that they should do all these things?
    I say unto you, Nay, ye have not.

### mosiah 17:9

before:
    Now Abinadi said unto him:
    I say unto you, I will not recall the words which I have spoken unto you concerning this people, for they are true;
    and that ye may know of their surety I have suffered myself that I have fallen into your hands.

after:
    Now Abinadi said unto him:
    I say unto you, I will not recall the words which I have spoken unto you concerning this people, for they are true;
    and that ye may know of their surety
    I have suffered myself that I have fallen into your hands.

### mosiah 24:14

before:
    And I will also ease the burdens which are put upon your shoulders, that even you cannot feel them upon your backs,
    even while you are in bondage;
    and this will I do that ye may stand as witnesses for me hereafter,
    and that ye may know of a surety that I, the Lord God, do visit my people in their afflictions.

after:
    And I will also ease the burdens which are put upon your shoulders, that even you cannot feel them upon your backs,
    even while you are in bondage;
    and this will I do that ye may stand as witnesses for me hereafter,
    and that ye may know of a surety that I, the Lord God,
    do visit my people in their afflictions.

### alma 5:50

before:
    Yea, thus saith the Spirit:
    Repent, all ye ends of the earth, for the kingdom of heaven is soon at hand;
    yea, the Son of God cometh in his glory,
    in his might, majesty, power, and dominion.
    Yea, my beloved brethren, I say unto you, that the Spirit saith:
    Behold the glory of the King of all the earth;
    and also the King of heaven shall very soon shine forth among all the children of men.

after:
    Yea, thus saith the Spirit:
    Repent, all ye ends of the earth, for the kingdom of heaven is soon at hand;
    yea, the Son of God cometh in his glory,
    in his might, majesty, power, and dominion.
    Yea, my beloved brethren,
    I say unto you, that the Spirit saith:
    Behold the glory of the King of all the earth;
    and also the King of heaven shall very soon shine forth among all the children of men.

### alma 7:1

before:
    Behold my beloved brethren,
    seeing that I have been permitted to come unto you,
    therefore I attempt to address you in my language;
    yea, by my own mouth,
    seeing that it is the first time that I have spoken unto you by the words of my mouth, I having been wholly confined
    to the judgment-seat,
    having had much business that I could not come unto you.

after:
    Behold my beloved brethren,
    seeing that I have been permitted to come unto you,
    therefore I attempt to address you in my language;
    yea, by my own mouth,
    seeing that it is the first time that I have spoken unto you
    by the words of my mouth,
    I having been wholly confined to the judgment-seat,
    having had much business that I could not come unto you.

### alma 7:18

before:
    For as I said unto you from the beginning, that I had much desire that ye were not in the state of dilemma like your brethren,
    even so I have found that my desires have been gratified.

after:
    For as I said unto you
    from the beginning,
    that I had much desire that ye were not in the state of dilemma like your brethren,
    even so I have found that my desires have been gratified.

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
    and prophesy unto this people, saying--Repent ye, for thus saith the Lord,
    except ye repent I will visit this people in mine anger;
    yea, and I will not turn my fierce anger away.

### alma 11:36

before:
    Now Amulek saith again unto him:
    Behold thou hast lied, for thou sayest that I spake as though I had authority to command God
    because I said he shall not save his people in their sins.

after:
    Now Amulek saith again unto him:
    Behold thou hast lied, for thou sayest that I spake
    as though I had authority to command God because I said he shall not save his people in their sins.

### alma 17:29

before:
    Now they wept because of the fear of being slain.
    Now when Ammon saw this his heart
    was swollen within him with joy;
    for, said he, I will show forth my power unto these my fellow-servants, or the power which is in me, in restoring these flocks unto the king,
    that I may win the hearts of these my fellow-servants,
    that I may lead them to believe in my words.

after:
    Now they wept because of the fear of being slain.
    Now when Ammon saw this his heart
    was swollen within him with joy;
    for, said he,
    I will show forth my power unto these my fellow-servants, or the power which is in me, in restoring these flocks unto the king,
    that I may win the hearts of these my fellow-servants,
    that I may lead them to believe in my words.

### alma 20:5

before:
    And Ammon said unto him:
    No one hath told me, save it be God;
    and he said unto me--Go
    and deliver thy brethren,
    for they are in prison in the land of Middoni.

after:
    And Ammon said unto him:
    No one hath told me, save it be God;
    and he said unto me--Go and deliver thy brethren,
    for they are in prison in the land of Middoni.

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
    Thou also sayest,
    except we repent we shall perish.
    How knowest thou the thought and intent of our hearts?
    How knowest thou that we have cause to repent?
    How knowest thou that we are not a righteous people?
    Behold, we have built sanctuaries,
    and we do assemble ourselves together to worship God.
    We do believe that God will save all men.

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

### alma 24:14

before:
    And the great God has had mercy on us,
    and made these things known unto us that we might not perish;
    yea, and he has made these things known unto us beforehand,
    because he loveth our souls
    as well as he loveth our children;
    therefore, in his mercy he doth visit us by his angels, that the plan of salvation might be made known unto us as well as unto future generations.

after:
    And the great God has had mercy on us,
    and made these things known unto us that we might not perish;
    yea, and he has made these things known unto us beforehand,
    because he loveth our souls
    as well as he loveth our children;
    therefore, in his mercy he doth visit us by his angels, that the plan of salvation might be made known
    unto us as well as unto future generations.

### alma 26:23

before:
    Now do ye remember, my brethren, that we said unto our brethren in the land of Zarahemla,
    we go up to the land of Nephi, to preach unto our brethren, the Lamanites,
    and they laughed us to scorn?

after:
    Now do ye remember,
    my brethren, that we said unto our brethren in the land of Zarahemla,
    we go up to the land of Nephi, to preach unto our brethren, the Lamanites,
    and they laughed us to scorn?

### alma 30:44

before:
    But Alma said unto him:
    Thou hast had signs enough;
    will ye tempt your God?
    Will ye say, Show unto me a sign, when ye have the testimony of all these thy brethren,
    and also all the holy prophets?
    The scriptures are laid before thee, yea,
    and all things denote
    there is a God;
    yea, even the earth,
    and all things that are upon the face of it, yea, and its motion,
    yea, and also all the planets which move in their regular form do witness that there is a Supreme Creator.

after:
    But Alma said unto him:
    Thou hast had signs enough;
    will ye tempt your God?
    Will ye say,
    Show unto me a sign, when ye have the testimony of all these thy brethren,
    and also all the holy prophets?
    The scriptures are laid before thee, yea,
    and all things denote
    there is a God;
    yea, even the earth,
    and all things that are upon the face of it, yea, and its motion,
    yea, and also all the planets which move in their regular form do witness that there is a Supreme Creator.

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

### alma 34:30

before:
    And now, my brethren, I would that, after ye have received so many witnesses,
    seeing that the holy scriptures testify of these things, ye come forth
    and bring fruit unto repentance.

after:
    And now, my brethren, I would that, after ye have received so many witnesses,
    seeing that the holy scriptures testify of these things,
    ye come forth
    and bring fruit unto repentance.

### alma 34:34

before:
    Ye cannot say, when ye are brought to that awful crisis, that I will repent,
    that I will return to my God.
    Nay, ye cannot say this; for that same spirit which doth possess your bodies
    at the time that ye go out of this life, that same spirit will have power to possess your body in that eternal world.

after:
    Ye cannot say, when ye are brought to that awful crisis, that I will repent,
    that I will return to my God.
    Nay, ye cannot say this;
    for that same spirit which doth possess your bodies
    at the time that ye go out of this life, that same spirit will have power to possess your body in that eternal world.

### alma 36:26

before:
    For because of the word which he has imparted unto me, behold, many have been born of God, and have tasted
    as I have tasted,
    and have seen eye to eye
    as I have seen;
    therefore they do know of these things of which I have spoken, as I do know;
    and the knowledge which I have is of God.

after:
    For because of the word which he has imparted unto me, behold, many have been born of God, and have tasted
    as I have tasted,
    and have seen eye to eye
    as I have seen;
    therefore they do know of these things of which I have spoken,
    as I do know;
    and the knowledge which I have is of God.

### alma 36:30

before:
    But behold, my son, this is not all;
    for ye ought to know as I do know, that inasmuch as ye shall keep the commandments of God
    ye shall prosper in the land;
    and ye ought to know also, that inasmuch
    as ye will not keep the commandments of God
    ye shall be cut off from his presence.
    Now this is according to his word.

after:
    But behold, my son, this is not all; for ye ought to know
    as I do know, that inasmuch as ye shall keep the commandments of God
    ye shall prosper in the land;
    and ye ought to know also, that inasmuch
    as ye will not keep the commandments of God
    ye shall be cut off from his presence.
    Now this is according to his word.

### alma 39:10

before:
    And I command you to take it upon you
    to counsel with your elder brothers in your undertakings; for behold, thou art in thy youth,
    and ye stand in need to be nourished by your brothers.
    And give heed to their counsel.

after:
    And I command you to take it upon you
    to counsel with your elder brothers in your undertakings;
    for behold, thou art in thy youth,
    and ye stand in need to be nourished by your brothers.
    And give heed to their counsel.

### alma 45:9

before:
    But behold, I have somewhat to prophesy unto thee;
    but what I prophesy unto thee ye shall not make known;
    yea, what I prophesy unto thee shall not be made known, even until the prophecy is fulfilled;
    therefore write the words which I shall say.

after:
    But behold, I have somewhat to prophesy unto thee;
    but what I prophesy unto thee ye shall not make known;
    yea, what I prophesy unto thee shall not be made known,
    even until the prophecy is fulfilled;
    therefore write the words which I shall say.

### alma 46:40

before:
    And there were some who died with fevers, which at some seasons of the year were very frequent in the land--but not so much so with fevers,
    because of the excellent qualities of the many plants and roots which God had prepared to remove the cause of diseases, to which men were subject by the nature of the climate--

after:
    And there were some who died with fevers, which at some seasons of the year were very frequent in the land--but not so much so with fevers, because of the excellent qualities of the many plants and roots which God had prepared to remove the cause of diseases, to which men were subject by the nature of the climate--

### alma 56:44

before:
    Therefore what say ye, my sons, will ye go against them to battle?

after:
    Therefore what say
    ye, my sons, will ye go against them to battle?

### helaman 5:9

before:
    O remember, remember, my sons, the words which king Benjamin spake unto his people;
    yea, remember that there is no other way nor means
    whereby man can be saved, only through the atoning blood of Jesus Christ, who shall come;
    yea, remember that he cometh to redeem the world.

after:
    O remember, remember,
    my sons, the words which king Benjamin spake unto his people;
    yea, remember that there is no other way nor means
    whereby man can be saved, only through the atoning blood of Jesus Christ, who shall come;
    yea, remember that he cometh to redeem the world.

### helaman 9:14

before:
    We ran and came to the place of the judgment-seat,
    and when we saw all things
    even as Nephi had testified, we were astonished insomuch that we fell to the earth;
    and when we were recovered from our astonishment, behold they cast us into prison.

after:
    We ran and came to the place of the judgment-seat,
    and when we saw all things
    even as Nephi had testified,
    we were astonished insomuch that we fell to the earth;
    and when we were recovered from our astonishment, behold they cast us into prison.

### helaman 9:20

before:
    Saying unto him:
    Thou art confederate;
    who is this man that hath done this murder?
    Now tell us, and acknowledge thy fault; saying, Behold here is money;
    and also we will grant unto thee thy life
    if thou wilt tell us, and acknowledge the agreement which thou hast made with him.

after:
    Saying unto him:
    Thou art confederate;
    who is this man that hath done this murder?
    Now tell us,
    and acknowledge thy fault;
    saying, Behold here is money;
    and also we will grant unto thee thy life
    if thou wilt tell us,
    and acknowledge the agreement which thou hast made with him.

### helaman 13:27

before:
    But behold, if a man shall come among you and shall say: Do this,
    and there is no iniquity;
    do that
    and ye shall not suffer;
    yea, he will say:
    Walk after the pride of your own hearts;
    yea, walk after the pride of your eyes, and do
    whatsoever your heart desireth
    --and if a man shall come among you
    and say this, ye will receive him,
    and say that he is a prophet.

after:
    But behold, if a man shall come among you and shall say: Do this,
    and there is no iniquity;
    do that
    and ye shall not suffer;
    yea, he will say:
    Walk after the pride of your own hearts;
    yea, walk after the pride of your eyes, and do
    whatsoever your heart desireth
    --and if a man shall come among you
    and say this,
    ye will receive him, and say that he is a prophet.

### helaman 13:28

before:
    Yea, ye will lift him up,
    and ye will give unto him of your substance;
    ye will give unto him of your gold, and of your silver,
    and ye will clothe him with costly apparel;
    and because he speaketh flattering words unto you,
    and he saith that all is well, then ye will not find fault with him.

after:
    Yea, ye will lift him up,
    and ye will give unto him of your substance;
    ye will give unto him of your gold, and of your silver,
    and ye will clothe him with costly apparel;
    and because he speaketh flattering words unto you,
    and he saith that all is well,
    then ye will not find fault with him.

### helaman 14:26

before:
    And behold, thus hath the angel spoken unto me; for he said unto me that there should be thunderings
    and lightnings for the space of many hours.

after:
    And behold, thus hath the angel spoken unto me;
    for he said unto me that there should be thunderings and lightnings
    for the space of many hours.

### helaman 14:30

before:
    And now remember, remember, my brethren, that whosoever perisheth, perisheth unto himself;
    and whosoever doeth iniquity, doeth it unto himself;
    for behold, ye are free;
    ye are permitted to act for yourselves;
    for behold, God hath given unto you a knowledge
    and he hath made you free.

after:
    And now remember,
    remember, my brethren, that whosoever perisheth, perisheth unto himself;
    and whosoever doeth iniquity, doeth it unto himself;
    for behold, ye are free;
    ye are permitted to act for yourselves;
    for behold, God hath given unto you a knowledge
    and he hath made you free.

### helaman 16:18

before:
    That it is not reasonable that such a being as a Christ shall come;
    if so, and he be the Son of God,
    the Father of heaven and of earth,
    as it has been spoken, why will he not show himself unto us as well as unto them who shall be at Jerusalem?

after:
    That it is not reasonable that such a being as a Christ shall come;
    if so, and he be the Son of God,
    the Father of heaven and of earth,
    as it has been spoken,
    why will he not show himself unto us
    as well as unto them who shall be at Jerusalem?

### 3 nephi 11:28

before:
    And according as I have commanded you thus shall ye baptize.
    And there shall be no disputations among you,
    as there have hitherto been;
    neither shall there be disputations among you concerning the points of my doctrine,
    as there have hitherto been.

after:
    And according as I have commanded you
    thus shall ye baptize.
    And there shall be no disputations among you,
    as there have hitherto been;
    neither shall there be disputations among you concerning the points of my doctrine,
    as there have hitherto been.

### 3 nephi 12:20

before:
    Therefore come unto me and be ye saved;
    for verily I say unto you, that except ye shall keep my commandments, which I have commanded you at this time, ye shall in no case enter into the kingdom of heaven.

after:
    Therefore come unto me and be ye saved;
    for verily I say unto you, that except ye shall keep my commandments, which I have commanded you at this time,
    ye shall in no case enter into the kingdom of heaven.

### 3 nephi 14:23

before:
    And then will I profess unto them:
    I never knew you;
    depart from me, ye that work iniquity.

after:
    And then will I profess unto them:
    I never knew you;
    depart from me,
    ye that work iniquity.

### 3 nephi 16:7

before:
    Behold, because of their belief in me,
    saith the Father, and because of the unbelief of you, O house of Israel, in the latter day shall the truth come unto the Gentiles, that the fulness of these things shall be made known unto them.

after:
    Behold, because of their belief in me, saith the Father,
    and because of the unbelief of you, O house of Israel, in the latter day shall the truth come unto the Gentiles, that the fulness of these things shall be made known unto them.

### 3 nephi 16:12

before:
    And I will show unto thee, O house of Israel, that the Gentiles shall not have power over you;
    but I will remember my covenant unto you, O house of Israel,
    and ye shall come unto the knowledge of the fulness of my gospel.

after:
    And I will show unto thee, O house of Israel, that the Gentiles shall not have power over you;
    but I will remember my covenant unto you,
    O house of Israel,
    and ye shall come unto the knowledge of the fulness of my gospel.

### 3 nephi 17:2

before:
    I perceive that ye are weak, that ye cannot understand all my words which I am commanded of the Father to speak unto you at this time.

after:
    I perceive that ye are weak, that ye cannot understand all my words which I am commanded of the Father
    to speak unto you at this time.

### 3 nephi 17:16

before:
    And after this manner do they bear record:
    The eye hath never seen,
    neither hath the ear heard, before, so great and marvelous things as we saw
    and heard Jesus speak unto the Father;

after:
    And after this manner do they bear record:
    The eye hath never seen,
    neither hath the ear heard, before,
    so great and marvelous things as we saw
    and heard Jesus speak unto the Father;

### 3 nephi 21:3

before:
    Verily, verily, I say unto you, when these things shall be made known unto them of the Father, and shall come forth of the Father, from them unto you;

after:
    Verily, verily, I say unto you, when these things shall be made known unto them of the Father,
    and shall come forth of the Father, from them unto you;

### mormon 9:29

before:
    See that ye are not baptized unworthily; see that ye partake not of the sacrament of Christ unworthily;
    but see that ye do all things in worthiness,
    and do it in the name of Jesus Christ,
    the Son of the living God;
    and if ye do this,
    and endure to the end,
    ye will in nowise be cast out.

after:
    See that ye are not baptized unworthily;
    see that ye partake not of the sacrament of Christ unworthily;
    but see that ye do all things in worthiness,
    and do it in the name of Jesus Christ,
    the Son of the living God;
    and if ye do this,
    and endure to the end,
    ye will in nowise be cast out.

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

### ether 4:7

before:
    And in that day that they shall exercise faith in me, saith the Lord,
    even as the brother of Jared did, that they may become sanctified in me, then will I manifest unto them the things which the brother of Jared saw, even to the unfolding unto them
    all my revelations,
    saith Jesus Christ, the Son of God,
    the Father of the heavens and of the earth,
    and all things that in them are.

after:
    And in that day that they shall exercise faith in me, saith the Lord,
    even as the brother of Jared did, that they may become sanctified in me,
    then will I manifest unto them the things which the brother of Jared saw, even to the unfolding unto them
    all my revelations,
    saith Jesus Christ, the Son of God,
    the Father of the heavens and of the earth,
    and all things that in them are.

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
    and I have told you the things which I have sealed up;
    therefore touch them not in order that ye may translate; for that thing is forbidden you,
    except by and by it shall be wisdom in God.

### ether 8:24

before:
    Wherefore, the Lord commandeth you, when ye shall see these things come among you that ye shall awake
    to a sense of your awful situation, because of this secret combination which shall be among you;
    or wo be unto it, because of the blood of them who have been slain; for they cry from the dust for vengeance upon it,
    and also upon those who built it up.

after:
    Wherefore, the Lord commandeth you,
    when ye shall see these things
    come among you that ye shall awake
    to a sense of your awful situation, because of this secret combination which shall be among you;
    or wo be unto it, because of the blood of them who have been slain; for they cry from the dust for vengeance upon it,
    and also upon those who built it up.

### ether 12:31

before:
    For thus didst thou manifest thyself unto thy disciples; for after they had faith,
    and did speak in thy name, thou didst show thyself unto them in great power.

after:
    For thus didst thou manifest thyself unto thy disciples; for after they had faith,
    and did speak in thy name,
    thou didst show thyself unto them in great power.


## Update: SEAM_QUOTE now limits the complement bar too (atu-method, folded in)

The parse makes a direct quotation the ccomp of its speech verb, so once the speech-frame bar exempted a quote, the complement bar (`grammar_bar`, rel ccomp) caught it. The same `direct_quote` test now limits that bar as well, for speech verbs only (`SPEECH_VERBS`). Stan's anchors are unchanged.

**bar_audit, both bars limited:**
- speech frame: 416 (Skousen breaks at 376);
- **complement: 282 → 101** (Skousen breaks at 95).

**Live simulation, both bars, against the shipped edition: 98 verses** (3 pure removals, 95 adds or moves).
- **Skousen, with overridden and pinned verses left out** (26 verses in the diff are overridden or pinned): 71 compared; of the breaks changed, 62 toward him and 32 away; 44 verses net toward, 22 net away.

**Stan's two short quotations, from his pilot (listed separately; a read-aloud call under step 3, not a bar):**
- **Alma 10:9** *And the angel said unto me he is a holy man;*: joined in the shipped edition, as Stan kept it. SEAM_QUOTE leaves it alone.
- **1 Ne 13:2** *And the angel said unto me: / What beholdest thou?*: split in the shipped edition by the generator. Stan kept it joined. SEAM_QUOTE doesn't change it (it allows the split; it doesn't make it). Whether a short quote joins is step 3's read-aloud test.

## The simulation diff (both bars)

### 1 nephi 1:4

before:
    For it came to pass in the commencement of the first year
    of the reign of Zedekiah, king of Judah,
    (my father, Lehi, having dwelt at Jerusalem in all his days);
    and in that same year there came many prophets, prophesying unto the people
    that they must repent, or the great city Jerusalem must be destroyed.

after:
    For it came to pass in the commencement of the first year of the reign of Zedekiah,
    king of Judah, (my father, Lehi,
    having dwelt at Jerusalem in all his days);
    and in that same year there came many prophets, prophesying unto the people that they must repent,
    or the great city Jerusalem must be destroyed.

### 1 nephi 1:5

before:
    Wherefore it came to pass that my father, Lehi, as he went forth prayed unto the Lord,
    yea, even with all his heart, in behalf of his people.

after:
    Wherefore it came to pass that my father, Lehi,
    as he went forth
    prayed unto the Lord,
    yea, even with all his heart, in behalf of his people.

### 1 nephi 2:16

before:
    And it came to pass that I, Nephi, being exceedingly young, nevertheless being large in stature,
    and also having great desires to know of the mysteries of God, wherefore, I did cry unto the Lord;
    and behold he did visit me,
    and did soften my heart that I did believe all the words which had been spoken by my father;
    wherefore, I did not rebel against him like unto my brothers.

after:
    And it came to pass that I, Nephi, being exceedingly young, nevertheless being large in stature,
    and also having great desires to know of the mysteries of God,
    wherefore, I did cry unto the Lord;
    and behold he did visit me,
    and did soften my heart that I did believe all the words which had been spoken by my father;
    wherefore, I did not rebel against him like unto my brothers.

### 1 nephi 10:15

before:
    And after this manner of language did my father prophesy
    and speak unto my brethren, and also many more things which I do not write in this book;
    for I have written as many of them as were expedient for me in mine other book.

after:
    And after this manner of language did my father prophesy
    and speak unto my brethren,
    and also many more things which I do not write in this book;
    for I have written as many of them as were expedient for me in mine other book.

### 1 nephi 11:1

before:
    For it came to pass after I had desired to know the things that my father had seen,
    and believing that the Lord was able to make them known unto me, as I sat pondering in mine heart
    I was caught away in the Spirit of the Lord,
    yea, into an exceedingly high mountain, which I never had before seen,
    and upon which I never had before set my foot.

after:
    For it came to pass after I had desired to know the things that my father had seen,
    and believing that the Lord was able to make them known unto me,
    as I sat pondering in mine heart
    I was caught away in the Spirit of the Lord,
    yea, into an exceedingly high mountain, which I never had before seen,
    and upon which I never had before set my foot.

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
    And I beheld multitudes of people who were sick, and who were afflicted with all manner of diseases, and with devils
    and unclean spirits;
    and the angel spake
    and showed all these things unto me.
    And they were healed by the power of the Lamb of God;
    and the devils and the unclean spirits were cast out.

### 1 nephi 13:41

before:
    And they must come according to the words which shall be established by the mouth of the Lamb;
    and the words of the Lamb shall be made known in the records of thy seed, as well as in the records of the twelve apostles of the Lamb;
    wherefore they both shall be established in one; for there is one God
    and one Shepherd over all the earth.

after:
    And they must come according to the words which shall be established by the mouth of the Lamb;
    and the words of the Lamb shall be made known
    in the records of thy seed,
    as well as in the records of the twelve apostles of the Lamb;
    wherefore they both shall be established in one; for there is one God
    and one Shepherd over all the earth.

### 1 nephi 16:1

before:
    And now it came to pass that after I, Nephi,
    had made an end of speaking to my brethren, behold they said unto me:
    Thou hast declared unto us hard things, more than we are able to bear.

after:
    And now it came to pass that after I, Nephi,
    had made an end of speaking to my brethren,
    behold they said unto me:
    Thou hast declared unto us hard things, more than we are able to bear.

### 1 nephi 17:10

before:
    And it came to pass that the Lord told me whither I should go to find ore, that I might make tools.

after:
    And it came to pass that the Lord told me
    whither I should go to find ore, that I might make tools.

### 1 nephi 18:6

before:
    And it came to pass that on the morrow, after we had prepared all things, much fruits
    and meat from the wilderness, and honey in abundance, and provisions according to that which the Lord had commanded us, we did go down into the ship, with all our loading
    and our seeds,
    and whatsoever thing we had brought with us, every one according to his age;
    wherefore, we did all go down into the ship, with our wives and our children.

after:
    And it came to pass that on the morrow, after we had prepared all things, much fruits
    and meat from the wilderness, and honey in abundance, and provisions according to that which the Lord had commanded us,
    we did go down into the ship, with all our loading
    and our seeds,
    and whatsoever thing we had brought with us, every one according to his age;
    wherefore, we did all go down into the ship, with our wives and our children.

### 1 nephi 19:2

before:
    And I knew not at the time when I made them that I should be commanded of the Lord to make these plates; wherefore, the record of my father,
    and the genealogy of his fathers,
    and the more part of all our proceedings in the wilderness are engraven upon those first plates of which I have spoken;
    wherefore, the things which transpired before I made these plates
    are, of a truth, more particularly made mention upon the first plates.

after:
    And I knew not at the time when I made them that I should be commanded of the Lord
    to make these plates;
    wherefore, the record of my father, and the genealogy of his fathers,
    and the more part of all our proceedings in the wilderness are engraven upon those first plates of which I have spoken;
    wherefore, the things which transpired before I made these plates
    are, of a truth, more particularly made mention upon the first plates.

### 1 nephi 20:20

before:
    Go ye forth of Babylon,
    flee ye from the Chaldeans,
    with a voice of singing declare ye, tell this, utter to the end of the earth; say ye:
    The Lord hath redeemed his servant Jacob.

after:
    Go ye forth of Babylon,
    flee ye from the Chaldeans,
    with a voice of singing declare ye,
    tell this, utter to the end of the earth; say ye:
    The Lord hath redeemed his servant Jacob.

### 2 nephi 3:9

before:
    And he shall be great like unto Moses, whom I have said I would raise up unto you,
    to deliver my people,
    O house of Israel.

after:
    And he shall be great like unto Moses, whom I have said
    I would raise up unto you,
    to deliver my people,
    O house of Israel.

### 2 nephi 4:14

before:
    For I, Nephi, was constrained to speak unto them, according to his word;
    for I had spoken many things unto them, and also my father,
    before his death; many of which sayings are written upon mine other plates; for a more history part are written upon mine other plates.

after:
    For I, Nephi, was constrained to speak unto them, according to his word;
    for I had spoken many things unto them, and also my father,
    before his death; many of which sayings are written upon mine other plates;
    for a more history part are written upon mine other plates.

### 2 nephi 7:4

before:
    The Lord God hath given me the tongue of the learned, that I should know how
    to speak a word in season unto thee, O house of Israel.
    When ye are weary he waketh morning by morning.
    He waketh mine ear to hear as the learned.

after:
    The Lord God hath given me the tongue of the learned, that I should know how
    to speak a word in season unto thee,
    O house of Israel.
    When ye are weary he waketh morning by morning.
    He waketh mine ear to hear as the learned.

### 2 nephi 10:7

before:
    But behold, thus saith the Lord God:
    When the day cometh that they shall believe in me, that I am Christ, then have I covenanted with their fathers
    that they shall be restored in the flesh, upon the earth, unto the lands of their inheritance.

after:
    But behold, thus saith the Lord God:
    When the day cometh that they shall believe in me, that I am Christ,
    then have I covenanted with their fathers
    that they shall be restored in the flesh, upon the earth, unto the lands of their inheritance.

### 2 nephi 12:3

before:
    And many people shall go and say, Come ye, and let us go up to the mountain of the Lord,
    to the house of the God of Jacob;
    and he will teach us of his ways,
    and we will walk in his paths; for out of Zion shall go forth the law,
    and the word of the Lord from Jerusalem.

after:
    And many people shall go and say,
    Come ye, and let us go up to the mountain of the Lord,
    to the house of the God of Jacob;
    and he will teach us of his ways,
    and we will walk in his paths; for out of Zion shall go forth the law,
    and the word of the Lord from Jerusalem.

### 2 nephi 16:7

before:
    And he laid it upon my mouth,
    and said: Lo, this has touched thy lips;
    and thine iniquity is taken away,
    and thy sin purged.

after:
    And he laid it upon my mouth,
    and said: Lo,
    this has touched thy lips;
    and thine iniquity is taken away,
    and thy sin purged.

### 2 nephi 17:13

before:
    And he said:
    Hear ye now, O house of David;
    is it a small thing for you to weary men,
    but will ye weary my God also?

after:
    And he said:
    Hear ye now,
    O house of David;
    is it a small thing for you to weary men,
    but will ye weary my God also?

### 2 nephi 25:3

before:
    Wherefore, I write unto my people, unto all those that shall receive
    hereafter these things which I write, that they may know the judgments of God, that they come upon all nations,
    according to the word which he hath spoken.

after:
    Wherefore, I write unto my people,
    unto all those that shall receive hereafter these things which I write, that they may know the judgments of God, that they come upon all nations,
    according to the word which he hath spoken.

### 2 nephi 27:22

before:
    Wherefore, when thou hast read the words which I have commanded thee, and obtained the witnesses which I have promised unto thee,
    then shalt thou seal up the book again,
    and hide it up unto me, that I may preserve the words which thou hast not read,
    until I shall see fit in mine own wisdom to reveal all things unto the children of men.

after:
    Wherefore, when thou hast read the words which I have commanded thee,
    and obtained the witnesses which I have promised unto thee,
    then shalt thou seal up the book again,
    and hide it up unto me, that I may preserve the words which thou hast not read,
    until I shall see fit in mine own wisdom to reveal all things unto the children of men.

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
    But behold, I will show unto them,
    saith the Lord of Hosts, that I know all their works.
    For shall the work say of him that made it,
    he made me not? Or shall the thing framed
    say of him that framed it,
    he had no understanding?

### 2 nephi 28:1

before:
    And now, behold, my brethren,
    I have spoken unto you, according as the Spirit hath constrained me;
    wherefore, I know that they must surely come to pass.

after:
    And now, behold, my brethren, I have spoken unto you,
    according as the Spirit hath constrained me;
    wherefore, I know that they must surely come to pass.

### 2 nephi 29:10

before:
    Wherefore, because that ye have a Bible
    ye need not suppose that it contains all my words; neither need ye suppose that I have not caused more to be written.

after:
    Wherefore, because that ye have a Bible
    ye need not suppose that it contains all my words;
    neither need ye suppose that I have not caused more to be written.

### 2 nephi 31:4

before:
    Wherefore, I would that ye should remember that I have spoken unto you concerning that prophet which the Lord showed unto me, that should baptize the Lamb of God,
    which should take away the sins of the world.

after:
    Wherefore, I would that ye should remember that I have spoken unto you
    concerning that prophet which the Lord showed unto me, that should baptize the Lamb of God,
    which should take away the sins of the world.

### 2 nephi 31:17

before:
    Wherefore, do the things which I have told you I have seen that your Lord and your Redeemer should do;
    for, for this cause have they been shown unto me, that ye might know the gate by which ye should enter.
    For the gate by which ye should enter is repentance and baptism by water;
    and then cometh a remission of your sins by fire
    and by the Holy Ghost.

after:
    Wherefore, do the things which I have told you
    I have seen that your Lord and your Redeemer should do;
    for, for this cause have they been shown unto me, that ye might know the gate by which ye should enter.
    For the gate by which ye should enter is repentance and baptism by water;
    and then cometh a remission of your sins by fire
    and by the Holy Ghost.

### jacob 2:22

before:
    And now I make an end of speaking unto you concerning this pride.
    And were it not that I must speak unto you concerning a grosser crime, my heart would rejoice exceedingly because of you.

after:
    And now I make an end of speaking unto you concerning this pride.
    And were it not that I must speak unto you concerning a grosser crime,
    my heart would rejoice exceedingly because of you.

### jacob 2:30

before:
    For if I will, saith the Lord of Hosts, raise up seed unto me,
    I will command my people;
    otherwise they shall hearken unto these things.

after:
    For if I will, saith the Lord of Hosts,
    raise up seed unto me,
    I will command my people;
    otherwise they shall hearken unto these things.

### jacob 5:8

before:
    And behold, saith the Lord of the vineyard, I take away many of these young and tender branches,
    and I will graft them whithersoever I will;
    and it mattereth not that if it so be that the root of this tree will perish,
    I may preserve the fruit thereof unto myself;
    wherefore, I will take these young and tender branches,
    and I will graft them whithersoever I will.

after:
    And behold, saith the Lord of the vineyard,
    I take away many of these young and tender branches,
    and I will graft them whithersoever I will;
    and it mattereth not that if it so be that the root of this tree will perish,
    I may preserve the fruit thereof unto myself;
    wherefore, I will take these young and tender branches,
    and I will graft them whithersoever I will.

### jacob 5:22

before:
    And the Lord of the vineyard said unto him:
    Counsel me not;
    I knew that it was a poor spot of ground;
    wherefore, I said unto thee, I have nourished it this long time,
    and thou beholdest that it hath brought forth much fruit.

after:
    And the Lord of the vineyard said unto him:
    Counsel me not;
    I knew that it was a poor spot of ground;
    wherefore, I said unto thee,
    I have nourished it this long time,
    and thou beholdest that it hath brought forth much fruit.

### jacob 5:43

before:
    And behold this last, whose branch hath withered away, I did plant in a good spot of ground;
    yea, even that which was choice unto me above all other parts of the land of my vineyard.

after:
    And behold this last, whose branch hath withered away,
    I did plant in a good spot of ground;
    yea, even that which was choice unto me above all other parts of the land of my vineyard.

### jacob 7:16

before:
    And it came to pass that he said unto the people:
    Gather together on the morrow,
    for I shall die;
    wherefore, I desire to speak unto the people before I shall die.

after:
    And it came to pass that he said unto the people:
    Gather together on the morrow,
    for I shall die;
    wherefore, I desire to speak unto the people
    before I shall die.

### omni 1:1

before:
    Behold, it came to pass that I,
    Omni, being commanded by my father, Jarom, that I should write somewhat upon these plates, to preserve our genealogy--

after:
    Behold, it came to pass that I, Omni, being commanded by my father,
    Jarom, that I should write somewhat upon these plates, to preserve our genealogy--

### words of mormon 1:3

before:
    And now, I speak somewhat concerning that which I have written;
    for after I had made an abridgment from the plates of Nephi, down to the reign of this king Benjamin,
    of whom Amaleki spake, I searched among the records which had been delivered into my hands,
    and I found these plates, which contained this small account of the prophets, from Jacob down to the reign of this king Benjamin,
    and also many of the words of Nephi.

after:
    And now, I speak somewhat concerning that which I have written;
    for after I had made an abridgment from the plates of Nephi, down to the reign of this king Benjamin,
    of whom Amaleki spake,
    I searched among the records which had been delivered into my hands,
    and I found these plates, which contained this small account of the prophets, from Jacob down to the reign of this king Benjamin,
    and also many of the words of Nephi.

### mosiah 2:10

before:
    I have not commanded you to come up hither that ye should fear me, or that ye should think that I of myself am more than a mortal man.

after:
    I have not commanded you to come up hither that ye should fear me,
    or that ye should think that I of myself am more than a mortal man.

### mosiah 3:4

before:
    For the Lord hath heard thy prayers, and hath judged of thy righteousness,
    and hath sent me to declare unto thee that thou mayest rejoice; and that thou mayest declare unto thy people, that they may also be filled with joy.

after:
    For the Lord hath heard thy prayers, and hath judged of thy righteousness,
    and hath sent me to declare unto thee that thou mayest rejoice;
    and that thou mayest declare unto thy people, that they may also be filled with joy.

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
    that ye remain from day to day;
    I mean all you who deny the beggar,
    because ye have not;
    I would that ye say in your hearts that:
    I give not because I have not,
    but if I had
    I would give.

### mosiah 5:11

before:
    And I would that ye should remember also, that this is the name that I said I should give unto you that never should be blotted out,
    except it be through transgression;
    therefore, take heed that ye do not transgress, that the name be not blotted out of your hearts.

after:
    And I would that ye should remember also, that this is the name that I said
    I should give unto you that never should be blotted out,
    except it be through transgression;
    therefore, take heed that ye do not transgress, that the name be not blotted out of your hearts.

### mosiah 7:13

before:
    For I am assured that if ye had known me ye would not have suffered that I should have worn these bands.
    For I am Ammon,
    and am a descendant of Zarahemla,
    and have come up out of the land of Zarahemla
    to inquire concerning our brethren, whom Zeniff brought up out of that land.

after:
    For I am assured that if ye had known me
    ye would not have suffered that I should have worn these bands.
    For I am Ammon,
    and am a descendant of Zarahemla,
    and have come up out of the land of Zarahemla
    to inquire concerning our brethren, whom Zeniff brought up out of that land.

### mosiah 12:1

before:
    And it came to pass that after the space of two years that Abinadi came among them in disguise, that they knew him not,
    and began to prophesy among them, saying:
    Thus has the Lord commanded me, saying--Abinadi, go
    and prophesy unto this my people,
    for they have hardened their hearts against my words;
    they have repented not of their evil doings;
    therefore, I will visit them in my anger,
    yea, in my fierce anger will I visit them in their iniquities and abominations.

after:
    And it came to pass that after the space of two years that Abinadi came among them in disguise, that they knew him not,
    and began to prophesy among them, saying:
    Thus has the Lord commanded me,
    saying--Abinadi, go
    and prophesy unto this my people,
    for they have hardened their hearts against my words;
    they have repented not of their evil doings;
    therefore, I will visit them in my anger,
    yea, in my fierce anger will I visit them in their iniquities and abominations.

### mosiah 12:21

before:
    How beautiful upon the mountains
    are the feet of him that bringeth good tidings; that publisheth peace; that bringeth good tidings of good; that publisheth salvation; that saith unto Zion, Thy God reigneth;

after:
    How beautiful upon the mountains
    are the feet of him that bringeth good tidings; that publisheth peace; that bringeth good tidings of good; that publisheth salvation; that saith unto Zion,
    Thy God reigneth;

### mosiah 12:37

before:
    Now Abinadi said unto them, Have ye done all this?
    I say unto you, Nay, ye have not.
    And have ye taught this people that they should do all these things?
    I say unto you, Nay, ye have not.

after:
    Now Abinadi said unto them,
    Have ye done all this?
    I say unto you, Nay, ye have not.
    And have ye taught this people that they should do all these things?
    I say unto you, Nay, ye have not.

### mosiah 17:9

before:
    Now Abinadi said unto him:
    I say unto you, I will not recall the words which I have spoken unto you concerning this people, for they are true;
    and that ye may know of their surety I have suffered myself that I have fallen into your hands.

after:
    Now Abinadi said unto him:
    I say unto you, I will not recall the words which I have spoken unto you concerning this people, for they are true;
    and that ye may know of their surety
    I have suffered myself that I have fallen into your hands.

### mosiah 18:23

before:
    And he commanded them that they should observe the sabbath day, and keep it holy,
    and also every day they should give thanks to the Lord their God.

after:
    And he commanded them that they should observe the sabbath day,
    and keep it holy,
    and also every day they should give thanks to the Lord their God.

### mosiah 18:25

before:
    And there was one day in every week that was set apart that they should gather themselves together
    to teach the people, and to worship the Lord their God,
    and also, as often as it was in their power, to assemble themselves together.

after:
    And there was one day in every week that was set apart that they should gather themselves together
    to teach the people,
    and to worship the Lord their God,
    and also, as often as it was in their power, to assemble themselves together.

### mosiah 24:14

before:
    And I will also ease the burdens which are put upon your shoulders, that even you cannot feel them upon your backs,
    even while you are in bondage;
    and this will I do that ye may stand as witnesses for me hereafter,
    and that ye may know of a surety that I, the Lord God, do visit my people in their afflictions.

after:
    And I will also ease the burdens which are put upon your shoulders, that even you cannot feel them upon your backs,
    even while you are in bondage;
    and this will I do that ye may stand as witnesses for me hereafter,
    and that ye may know of a surety that I, the Lord God,
    do visit my people in their afflictions.

### alma 5:26

before:
    And now behold, I say unto you, my brethren, if ye have experienced a change of heart,
    and if ye have felt to sing the song of redeeming love,
    I would ask, can ye feel so now?

after:
    And now behold, I say unto you, my brethren, if ye have experienced a change of heart,
    and if ye have felt to sing the song of redeeming love,
    I would ask,
    can ye feel so now?

### alma 5:50

before:
    Yea, thus saith the Spirit:
    Repent, all ye ends of the earth, for the kingdom of heaven is soon at hand;
    yea, the Son of God cometh in his glory,
    in his might, majesty, power, and dominion.
    Yea, my beloved brethren, I say unto you, that the Spirit saith:
    Behold the glory of the King of all the earth;
    and also the King of heaven shall very soon shine forth among all the children of men.

after:
    Yea, thus saith the Spirit:
    Repent, all ye ends of the earth, for the kingdom of heaven is soon at hand;
    yea, the Son of God cometh in his glory,
    in his might, majesty, power, and dominion.
    Yea, my beloved brethren,
    I say unto you, that the Spirit saith:
    Behold the glory of the King of all the earth;
    and also the King of heaven shall very soon shine forth among all the children of men.

### alma 7:1

before:
    Behold my beloved brethren,
    seeing that I have been permitted to come unto you,
    therefore I attempt to address you in my language;
    yea, by my own mouth,
    seeing that it is the first time that I have spoken unto you by the words of my mouth, I having been wholly confined
    to the judgment-seat,
    having had much business that I could not come unto you.

after:
    Behold my beloved brethren,
    seeing that I have been permitted to come unto you,
    therefore I attempt to address you in my language;
    yea, by my own mouth,
    seeing that it is the first time that I have spoken unto you
    by the words of my mouth,
    I having been wholly confined to the judgment-seat,
    having had much business that I could not come unto you.

### alma 7:18

before:
    For as I said unto you from the beginning, that I had much desire that ye were not in the state of dilemma like your brethren,
    even so I have found that my desires have been gratified.

after:
    For as I said unto you
    from the beginning,
    that I had much desire that ye were not in the state of dilemma like your brethren,
    even so I have found that my desires have been gratified.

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
    and prophesy unto this people, saying--Repent ye, for thus saith the Lord,
    except ye repent I will visit this people in mine anger;
    yea, and I will not turn my fierce anger away.

### alma 11:36

before:
    Now Amulek saith again unto him:
    Behold thou hast lied, for thou sayest that I spake as though I had authority to command God
    because I said he shall not save his people in their sins.

after:
    Now Amulek saith again unto him:
    Behold thou hast lied, for thou sayest that I spake
    as though I had authority to command God because I said he shall not save his people in their sins.

### alma 17:29

before:
    Now they wept because of the fear of being slain.
    Now when Ammon saw this his heart
    was swollen within him with joy;
    for, said he, I will show forth my power unto these my fellow-servants, or the power which is in me, in restoring these flocks unto the king,
    that I may win the hearts of these my fellow-servants,
    that I may lead them to believe in my words.

after:
    Now they wept because of the fear of being slain.
    Now when Ammon saw this his heart
    was swollen within him with joy;
    for, said he,
    I will show forth my power unto these my fellow-servants, or the power which is in me, in restoring these flocks unto the king,
    that I may win the hearts of these my fellow-servants,
    that I may lead them to believe in my words.

### alma 20:5

before:
    And Ammon said unto him:
    No one hath told me, save it be God;
    and he said unto me--Go
    and deliver thy brethren,
    for they are in prison in the land of Middoni.

after:
    And Ammon said unto him:
    No one hath told me, save it be God;
    and he said unto me--Go and deliver thy brethren,
    for they are in prison in the land of Middoni.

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
    Thou also sayest,
    except we repent we shall perish.
    How knowest thou the thought and intent of our hearts?
    How knowest thou that we have cause to repent?
    How knowest thou that we are not a righteous people?
    Behold, we have built sanctuaries,
    and we do assemble ourselves together to worship God.
    We do believe that God will save all men.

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

### alma 24:14

before:
    And the great God has had mercy on us,
    and made these things known unto us that we might not perish;
    yea, and he has made these things known unto us beforehand,
    because he loveth our souls
    as well as he loveth our children;
    therefore, in his mercy he doth visit us by his angels, that the plan of salvation might be made known unto us as well as unto future generations.

after:
    And the great God has had mercy on us,
    and made these things known unto us that we might not perish;
    yea, and he has made these things known unto us beforehand,
    because he loveth our souls
    as well as he loveth our children;
    therefore, in his mercy he doth visit us by his angels, that the plan of salvation might be made known
    unto us as well as unto future generations.

### alma 26:2

before:
    And now, I ask, what great blessings has he bestowed upon us?
    Can ye tell?

after:
    And now, I ask,
    what great blessings has he bestowed upon us?
    Can ye tell?

### alma 26:23

before:
    Now do ye remember, my brethren, that we said unto our brethren in the land of Zarahemla,
    we go up to the land of Nephi, to preach unto our brethren, the Lamanites,
    and they laughed us to scorn?

after:
    Now do ye remember,
    my brethren, that we said unto our brethren in the land of Zarahemla,
    we go up to the land of Nephi, to preach unto our brethren, the Lamanites,
    and they laughed us to scorn?

### alma 30:44

before:
    But Alma said unto him:
    Thou hast had signs enough;
    will ye tempt your God?
    Will ye say, Show unto me a sign, when ye have the testimony of all these thy brethren,
    and also all the holy prophets?
    The scriptures are laid before thee, yea,
    and all things denote
    there is a God;
    yea, even the earth,
    and all things that are upon the face of it, yea, and its motion,
    yea, and also all the planets which move in their regular form do witness that there is a Supreme Creator.

after:
    But Alma said unto him:
    Thou hast had signs enough;
    will ye tempt your God?
    Will ye say,
    Show unto me a sign, when ye have the testimony of all these thy brethren,
    and also all the holy prophets?
    The scriptures are laid before thee, yea,
    and all things denote
    there is a God;
    yea, even the earth,
    and all things that are upon the face of it, yea, and its motion,
    yea, and also all the planets which move in their regular form do witness that there is a Supreme Creator.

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

### alma 34:30

before:
    And now, my brethren, I would that, after ye have received so many witnesses,
    seeing that the holy scriptures testify of these things, ye come forth
    and bring fruit unto repentance.

after:
    And now, my brethren, I would that, after ye have received so many witnesses,
    seeing that the holy scriptures testify of these things,
    ye come forth
    and bring fruit unto repentance.

### alma 34:34

before:
    Ye cannot say, when ye are brought to that awful crisis, that I will repent,
    that I will return to my God.
    Nay, ye cannot say this; for that same spirit which doth possess your bodies
    at the time that ye go out of this life, that same spirit will have power to possess your body in that eternal world.

after:
    Ye cannot say,
    when ye are brought to that awful crisis,
    that I will repent,
    that I will return to my God.
    Nay, ye cannot say this;
    for that same spirit which doth possess your bodies
    at the time that ye go out of this life, that same spirit will have power to possess your body in that eternal world.

### alma 36:26

before:
    For because of the word which he has imparted unto me, behold, many have been born of God, and have tasted
    as I have tasted,
    and have seen eye to eye
    as I have seen;
    therefore they do know of these things of which I have spoken, as I do know;
    and the knowledge which I have is of God.

after:
    For because of the word which he has imparted unto me, behold, many have been born of God, and have tasted
    as I have tasted,
    and have seen eye to eye
    as I have seen;
    therefore they do know of these things of which I have spoken,
    as I do know;
    and the knowledge which I have is of God.

### alma 36:30

before:
    But behold, my son, this is not all;
    for ye ought to know as I do know, that inasmuch as ye shall keep the commandments of God
    ye shall prosper in the land;
    and ye ought to know also, that inasmuch
    as ye will not keep the commandments of God
    ye shall be cut off from his presence.
    Now this is according to his word.

after:
    But behold, my son, this is not all; for ye ought to know
    as I do know, that inasmuch as ye shall keep the commandments of God
    ye shall prosper in the land;
    and ye ought to know also, that inasmuch
    as ye will not keep the commandments of God
    ye shall be cut off from his presence.
    Now this is according to his word.

### alma 39:10

before:
    And I command you to take it upon you
    to counsel with your elder brothers in your undertakings; for behold, thou art in thy youth,
    and ye stand in need to be nourished by your brothers.
    And give heed to their counsel.

after:
    And I command you to take it upon you
    to counsel with your elder brothers in your undertakings;
    for behold, thou art in thy youth,
    and ye stand in need to be nourished by your brothers.
    And give heed to their counsel.

### alma 45:9

before:
    But behold, I have somewhat to prophesy unto thee;
    but what I prophesy unto thee ye shall not make known;
    yea, what I prophesy unto thee shall not be made known, even until the prophecy is fulfilled;
    therefore write the words which I shall say.

after:
    But behold, I have somewhat to prophesy unto thee;
    but what I prophesy unto thee ye shall not make known;
    yea, what I prophesy unto thee shall not be made known,
    even until the prophecy is fulfilled;
    therefore write the words which I shall say.

### alma 46:40

before:
    And there were some who died with fevers, which at some seasons of the year were very frequent in the land--but not so much so with fevers,
    because of the excellent qualities of the many plants and roots which God had prepared to remove the cause of diseases, to which men were subject by the nature of the climate--

after:
    And there were some who died with fevers, which at some seasons of the year were very frequent in the land--but not so much so with fevers, because of the excellent qualities of the many plants and roots which God had prepared to remove the cause of diseases, to which men were subject by the nature of the climate--

### alma 54:11

before:
    But behold, it supposeth me that I talk to you concerning these things in vain;
    or it supposeth me that thou art a child of hell;
    therefore I will close my epistle by telling you that I will not exchange prisoners, save it be on conditions that ye will deliver up a man
    and his wife
    and his children, for one prisoner;
    if this be the case that ye will do it,
    I will exchange.

after:
    But behold, it supposeth me that I talk to you concerning these things in vain;
    or it supposeth me that thou art a child of hell;
    therefore I will close my epistle by telling you that I will not exchange prisoners,
    save it be on conditions that ye will deliver up a man and his wife and his children, for one prisoner;
    if this be the case that ye will do it,
    I will exchange.

### alma 56:44

before:
    Therefore what say ye, my sons, will ye go against them to battle?

after:
    Therefore what say
    ye, my sons, will ye go against them to battle?

### helaman 5:9

before:
    O remember, remember, my sons, the words which king Benjamin spake unto his people;
    yea, remember that there is no other way nor means
    whereby man can be saved, only through the atoning blood of Jesus Christ, who shall come;
    yea, remember that he cometh to redeem the world.

after:
    O remember, remember,
    my sons, the words which king Benjamin spake unto his people;
    yea, remember that there is no other way nor means
    whereby man can be saved, only through the atoning blood of Jesus Christ, who shall come;
    yea, remember that he cometh to redeem the world.

### helaman 9:14

before:
    We ran and came to the place of the judgment-seat,
    and when we saw all things
    even as Nephi had testified, we were astonished insomuch that we fell to the earth;
    and when we were recovered from our astonishment, behold they cast us into prison.

after:
    We ran and came to the place of the judgment-seat,
    and when we saw all things
    even as Nephi had testified,
    we were astonished insomuch that we fell to the earth;
    and when we were recovered from our astonishment, behold they cast us into prison.

### helaman 9:20

before:
    Saying unto him:
    Thou art confederate;
    who is this man that hath done this murder?
    Now tell us, and acknowledge thy fault; saying, Behold here is money;
    and also we will grant unto thee thy life
    if thou wilt tell us, and acknowledge the agreement which thou hast made with him.

after:
    Saying unto him:
    Thou art confederate;
    who is this man that hath done this murder?
    Now tell us,
    and acknowledge thy fault;
    saying, Behold here is money;
    and also we will grant unto thee thy life
    if thou wilt tell us,
    and acknowledge the agreement which thou hast made with him.

### helaman 13:14

before:
    But behold, it is for the righteous' sake that it is spared.
    But behold, the time cometh,
    saith the Lord, that when ye shall cast out the righteous from among you, then shall ye be ripe for destruction;
    yea, wo be unto this great city, because of the wickedness and abominations which are in her.

after:
    But behold, it is for the righteous' sake that it is spared.
    But behold, the time cometh,
    saith the Lord, that when ye shall cast out the righteous from among you,
    then shall ye be ripe for destruction;
    yea, wo be unto this great city, because of the wickedness and abominations which are in her.

### helaman 13:27

before:
    But behold, if a man shall come among you and shall say: Do this,
    and there is no iniquity;
    do that
    and ye shall not suffer;
    yea, he will say:
    Walk after the pride of your own hearts;
    yea, walk after the pride of your eyes, and do
    whatsoever your heart desireth
    --and if a man shall come among you
    and say this, ye will receive him,
    and say that he is a prophet.

after:
    But behold, if a man shall come among you and shall say: Do this,
    and there is no iniquity;
    do that
    and ye shall not suffer;
    yea, he will say:
    Walk after the pride of your own hearts;
    yea, walk after the pride of your eyes, and do
    whatsoever your heart desireth
    --and if a man shall come among you
    and say this,
    ye will receive him, and say that he is a prophet.

### helaman 13:28

before:
    Yea, ye will lift him up,
    and ye will give unto him of your substance;
    ye will give unto him of your gold, and of your silver,
    and ye will clothe him with costly apparel;
    and because he speaketh flattering words unto you,
    and he saith that all is well, then ye will not find fault with him.

after:
    Yea, ye will lift him up,
    and ye will give unto him of your substance;
    ye will give unto him of your gold, and of your silver,
    and ye will clothe him with costly apparel;
    and because he speaketh flattering words unto you,
    and he saith that all is well,
    then ye will not find fault with him.

### helaman 14:26

before:
    And behold, thus hath the angel spoken unto me; for he said unto me that there should be thunderings
    and lightnings for the space of many hours.

after:
    And behold, thus hath the angel spoken unto me;
    for he said unto me that there should be thunderings and lightnings
    for the space of many hours.

### helaman 14:30

before:
    And now remember, remember, my brethren, that whosoever perisheth, perisheth unto himself;
    and whosoever doeth iniquity, doeth it unto himself;
    for behold, ye are free;
    ye are permitted to act for yourselves;
    for behold, God hath given unto you a knowledge
    and he hath made you free.

after:
    And now remember,
    remember, my brethren, that whosoever perisheth, perisheth unto himself;
    and whosoever doeth iniquity, doeth it unto himself;
    for behold, ye are free;
    ye are permitted to act for yourselves;
    for behold, God hath given unto you a knowledge
    and he hath made you free.

### helaman 16:18

before:
    That it is not reasonable that such a being as a Christ shall come;
    if so, and he be the Son of God,
    the Father of heaven and of earth,
    as it has been spoken, why will he not show himself unto us as well as unto them who shall be at Jerusalem?

after:
    That it is not reasonable that such a being as a Christ shall come;
    if so, and he be the Son of God,
    the Father of heaven and of earth,
    as it has been spoken,
    why will he not show himself unto us
    as well as unto them who shall be at Jerusalem?

### 3 nephi 11:28

before:
    And according as I have commanded you thus shall ye baptize.
    And there shall be no disputations among you,
    as there have hitherto been;
    neither shall there be disputations among you concerning the points of my doctrine,
    as there have hitherto been.

after:
    And according as I have commanded you
    thus shall ye baptize.
    And there shall be no disputations among you,
    as there have hitherto been;
    neither shall there be disputations among you concerning the points of my doctrine,
    as there have hitherto been.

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

### 3 nephi 12:20

before:
    Therefore come unto me and be ye saved;
    for verily I say unto you, that except ye shall keep my commandments, which I have commanded you at this time, ye shall in no case enter into the kingdom of heaven.

after:
    Therefore come unto me and be ye saved;
    for verily I say unto you, that except ye shall keep my commandments, which I have commanded you at this time,
    ye shall in no case enter into the kingdom of heaven.

### 3 nephi 14:23

before:
    And then will I profess unto them:
    I never knew you;
    depart from me, ye that work iniquity.

after:
    And then will I profess unto them:
    I never knew you;
    depart from me,
    ye that work iniquity.

### 3 nephi 16:7

before:
    Behold, because of their belief in me,
    saith the Father, and because of the unbelief of you, O house of Israel, in the latter day shall the truth come unto the Gentiles, that the fulness of these things shall be made known unto them.

after:
    Behold, because of their belief in me, saith the Father,
    and because of the unbelief of you, O house of Israel, in the latter day shall the truth come unto the Gentiles, that the fulness of these things shall be made known unto them.

### 3 nephi 16:12

before:
    And I will show unto thee, O house of Israel, that the Gentiles shall not have power over you;
    but I will remember my covenant unto you, O house of Israel,
    and ye shall come unto the knowledge of the fulness of my gospel.

after:
    And I will show unto thee, O house of Israel, that the Gentiles shall not have power over you;
    but I will remember my covenant unto you,
    O house of Israel,
    and ye shall come unto the knowledge of the fulness of my gospel.

### 3 nephi 16:13

before:
    But if the Gentiles will repent and return unto me,
    saith the Father, behold they shall be numbered among my people,
    O house of Israel.

after:
    But if the Gentiles will repent and return unto me,
    saith the Father,
    behold they shall be numbered among my people, O house of Israel.

### 3 nephi 17:2

before:
    I perceive that ye are weak, that ye cannot understand all my words which I am commanded of the Father to speak unto you at this time.

after:
    I perceive that ye are weak, that ye cannot understand all my words which I am commanded of the Father
    to speak unto you at this time.

### 3 nephi 17:16

before:
    And after this manner do they bear record:
    The eye hath never seen,
    neither hath the ear heard, before, so great and marvelous things as we saw
    and heard Jesus speak unto the Father;

after:
    And after this manner do they bear record:
    The eye hath never seen,
    neither hath the ear heard, before,
    so great and marvelous things as we saw
    and heard Jesus speak unto the Father;

### 3 nephi 19:29

before:
    Father, I pray not for the world, but for those whom thou hast given me out of the world,
    because of their faith, that they may be purified in me,
    that I may be in them as thou, Father, art in me,
    that we may be one,
    that I may be glorified in them.

after:
    Father, I pray not for the world,
    but for those whom thou hast given me out of the world, because of their faith, that they may be purified in me,
    that I may be in them as thou, Father, art in me,
    that we may be one,
    that I may be glorified in them.

### 3 nephi 21:3

before:
    Verily, verily, I say unto you, when these things shall be made known unto them of the Father, and shall come forth of the Father, from them unto you;

after:
    Verily, verily, I say unto you, when these things shall be made known unto them of the Father,
    and shall come forth of the Father, from them unto you;

### 3 nephi 27:5

before:
    Have they not read the scriptures, which say ye must take upon you the name of Christ, which is my name?
    For by this name shall ye be called at the last day;

after:
    Have they not read the scriptures, which say
    ye must take upon you the name of Christ, which is my name?
    For by this name shall ye be called at the last day;

### mormon 9:29

before:
    See that ye are not baptized unworthily; see that ye partake not of the sacrament of Christ unworthily;
    but see that ye do all things in worthiness,
    and do it in the name of Jesus Christ,
    the Son of the living God;
    and if ye do this,
    and endure to the end,
    ye will in nowise be cast out.

after:
    See that ye are not baptized unworthily;
    see that ye partake not of the sacrament of Christ unworthily;
    but see that ye do all things in worthiness,
    and do it in the name of Jesus Christ,
    the Son of the living God;
    and if ye do this,
    and endure to the end,
    ye will in nowise be cast out.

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

### ether 4:7

before:
    And in that day that they shall exercise faith in me, saith the Lord,
    even as the brother of Jared did, that they may become sanctified in me, then will I manifest unto them the things which the brother of Jared saw, even to the unfolding unto them
    all my revelations,
    saith Jesus Christ, the Son of God,
    the Father of the heavens and of the earth,
    and all things that in them are.

after:
    And in that day that they shall exercise faith in me, saith the Lord,
    even as the brother of Jared did, that they may become sanctified in me,
    then will I manifest unto them the things which the brother of Jared saw, even to the unfolding unto them
    all my revelations,
    saith Jesus Christ, the Son of God,
    the Father of the heavens and of the earth,
    and all things that in them are.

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
    and I have told you the things which I have sealed up;
    therefore touch them not in order that ye may translate; for that thing is forbidden you,
    except by and by it shall be wisdom in God.

### ether 8:24

before:
    Wherefore, the Lord commandeth you, when ye shall see these things come among you that ye shall awake
    to a sense of your awful situation, because of this secret combination which shall be among you;
    or wo be unto it, because of the blood of them who have been slain; for they cry from the dust for vengeance upon it,
    and also upon those who built it up.

after:
    Wherefore, the Lord commandeth you,
    when ye shall see these things
    come among you that ye shall awake
    to a sense of your awful situation, because of this secret combination which shall be among you;
    or wo be unto it, because of the blood of them who have been slain; for they cry from the dust for vengeance upon it,
    and also upon those who built it up.

### ether 12:31

before:
    For thus didst thou manifest thyself unto thy disciples; for after they had faith,
    and did speak in thy name, thou didst show thyself unto them in great power.

after:
    For thus didst thou manifest thyself unto thy disciples; for after they had faith,
    and did speak in thy name,
    thou didst show thyself unto them in great power.

### moroni 7:21

before:
    And now I come to that faith, of which I said I would speak; and I will tell you the way whereby ye may lay hold on every good thing.

after:
    And now I come to that faith, of which I said
    I would speak; and I will tell you the way whereby ye may lay hold on every good thing.


## Rebuild on the two-lens verdict (both FAIL on fb27985): the 8 classes

`direct_quote` is rebuilt on atu-method's eight classes:
- (6) speech verbs only, at all three sites;
- (2) a relative-clause frame binds;
- (8) a parenthetical frame (*saith the Lord*, *said he*) does not lift;
- (7) a first-person non-past speech frame is performative and binds;
- (4) a bar is lifted only at the quote's own first word, never inside it. The quote root is the frame's dependent that holds the first word after the break, including an obl (*saying: Wo, wo, unto Jerusalem*);
- (3) a complementizer on the quote anywhere binds;
- (1) the shift is read in the quote's FIRST clause only, the frame speaker's own person excluded, and a backshifted modal or perfect with that person marks indirect speech;
- (5) an opening *O* or *behold* (an address) is no quote opener.

Calibration passes (1 Ne 1:13 exempt, Alma 9:18 barred). The parse carries no morphological features, so tense and mood fall back to word forms.

**Against the flag-off run (as atu-method requires): 13 verses** in the oral band, 16 breaks added and **1 removed**: Hel 14:26 loses "thunderings / and lightnings" (corrected 2026-12-03; the first report said "all adds (0 removals)", which was false). The A1 dash drop no longer occurs. **Silent band** (not reported at first): 5 verses, 6 added and 1 removed - 2 Ne 4:14, Alma 30:44, Hel 13:28, Hel 14:26 (the same removal), Ether 8:24. **Skousen** (settled file, 20a597f; 4 overridden or pinned verses left out): 9 compared, 13 breaks changed, 9 toward and 4 away.

**Against the atomicity auditor's 100 tagged additions** (its probe.json):

| cause tag | still added | now gone |
|---|---|---|
| BACKSHIFT? | 0 | 10 |
| NONSPEECH-GOV | 0 | 23 |
| REL-FRAME | 0 | 19 |
| SAME-SPEAKER | 0 | 8 |
| LATE-DEIXIS | 3 | 23 |
| WH-OPEN | 1 | 4 |
| (untagged) | 8 | 26 |

**Reading it.** The failure classes are nearly gone (4 left), but most untagged additions went with them. The test is now conservative: it under-exempts, which the in-doubt rule tolerates (a42: binds) but which loses real quotations. Over-merge is at stake in one place (Hel 14:26's removed break, in both bands).

## The diff (flag on against flag off)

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
    And I beheld multitudes of people who were sick, and who were afflicted with all manner of diseases, and with devils
    and unclean spirits;
    and the angel spake
    and showed all these things unto me.
    And they were healed by the power of the Lamb of God;
    and the devils and the unclean spirits were cast out.

### 2 nephi 4:14

before:
    For I, Nephi, was constrained to speak unto them, according to his word;
    for I had spoken many things unto them, and also my father,
    before his death; many of which sayings are written upon mine other plates; for a more history part are written upon mine other plates.

after:
    For I, Nephi, was constrained to speak unto them, according to his word;
    for I had spoken many things unto them, and also my father,
    before his death; many of which sayings are written upon mine other plates;
    for a more history part are written upon mine other plates.

### 2 nephi 16:7

before:
    And he laid it upon my mouth,
    and said: Lo, this has touched thy lips;
    and thine iniquity is taken away,
    and thy sin purged.

after:
    And he laid it upon my mouth,
    and said: Lo,
    this has touched thy lips;
    and thine iniquity is taken away,
    and thy sin purged.

### jacob 5:8

before:
    And behold, saith the Lord of the vineyard, I take away many of these young and tender branches,
    and I will graft them whithersoever I will;
    and it mattereth not that if it so be that the root of this tree will perish,
    I may preserve the fruit thereof unto myself;
    wherefore, I will take these young and tender branches,
    and I will graft them whithersoever I will.

after:
    And behold, saith the Lord of the vineyard,
    I take away many of these young and tender branches,
    and I will graft them whithersoever I will;
    and it mattereth not that if it so be that the root of this tree will perish,
    I may preserve the fruit thereof unto myself;
    wherefore, I will take these young and tender branches,
    and I will graft them whithersoever I will.

### jacob 7:16

before:
    And it came to pass that he said unto the people:
    Gather together on the morrow,
    for I shall die;
    wherefore, I desire to speak unto the people before I shall die.

after:
    And it came to pass that he said unto the people:
    Gather together on the morrow,
    for I shall die;
    wherefore, I desire to speak unto the people
    before I shall die.

### mosiah 12:37

before:
    Now Abinadi said unto them, Have ye done all this?
    I say unto you, Nay, ye have not.
    And have ye taught this people that they should do all these things?
    I say unto you, Nay, ye have not.

after:
    Now Abinadi said unto them,
    Have ye done all this?
    I say unto you, Nay, ye have not.
    And have ye taught this people that they should do all these things?
    I say unto you, Nay, ye have not.

### alma 5:50

before:
    Yea, thus saith the Spirit:
    Repent, all ye ends of the earth, for the kingdom of heaven is soon at hand;
    yea, the Son of God cometh in his glory,
    in his might, majesty, power, and dominion.
    Yea, my beloved brethren, I say unto you, that the Spirit saith:
    Behold the glory of the King of all the earth;
    and also the King of heaven shall very soon shine forth among all the children of men.

after:
    Yea, thus saith the Spirit:
    Repent, all ye ends of the earth, for the kingdom of heaven is soon at hand;
    yea, the Son of God cometh in his glory,
    in his might, majesty, power, and dominion.
    Yea, my beloved brethren,
    I say unto you, that the Spirit saith:
    Behold the glory of the King of all the earth;
    and also the King of heaven shall very soon shine forth among all the children of men.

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
    Thou also sayest,
    except we repent we shall perish.
    How knowest thou the thought and intent of our hearts?
    How knowest thou that we have cause to repent?
    How knowest thou that we are not a righteous people?
    Behold, we have built sanctuaries,
    and we do assemble ourselves together to worship God.
    We do believe that God will save all men.

### alma 30:44

before:
    But Alma said unto him:
    Thou hast had signs enough;
    will ye tempt your God?
    Will ye say, Show unto me a sign, when ye have the testimony of all these thy brethren,
    and also all the holy prophets?
    The scriptures are laid before thee, yea,
    and all things denote
    there is a God;
    yea, even the earth,
    and all things that are upon the face of it, yea, and its motion,
    yea, and also all the planets which move in their regular form do witness that there is a Supreme Creator.

after:
    But Alma said unto him:
    Thou hast had signs enough;
    will ye tempt your God?
    Will ye say,
    Show unto me a sign, when ye have the testimony of all these thy brethren,
    and also all the holy prophets?
    The scriptures are laid before thee, yea,
    and all things denote
    there is a God;
    yea, even the earth,
    and all things that are upon the face of it, yea, and its motion,
    yea, and also all the planets which move in their regular form do witness that there is a Supreme Creator.

### helaman 9:20

before:
    Saying unto him:
    Thou art confederate;
    who is this man that hath done this murder?
    Now tell us, and acknowledge thy fault; saying, Behold here is money;
    and also we will grant unto thee thy life
    if thou wilt tell us, and acknowledge the agreement which thou hast made with him.

after:
    Saying unto him:
    Thou art confederate;
    who is this man that hath done this murder?
    Now tell us,
    and acknowledge thy fault; saying,
    Behold here is money;
    and also we will grant unto thee thy life
    if thou wilt tell us, and acknowledge the agreement which thou hast made with him.

### helaman 13:28

before:
    Yea, ye will lift him up,
    and ye will give unto him of your substance;
    ye will give unto him of your gold, and of your silver,
    and ye will clothe him with costly apparel;
    and because he speaketh flattering words unto you,
    and he saith that all is well, then ye will not find fault with him.

after:
    Yea, ye will lift him up,
    and ye will give unto him of your substance;
    ye will give unto him of your gold, and of your silver,
    and ye will clothe him with costly apparel;
    and because he speaketh flattering words unto you,
    and he saith that all is well,
    then ye will not find fault with him.

### helaman 14:26

before:
    And behold, thus hath the angel spoken unto me; for he said unto me that there should be thunderings
    and lightnings for the space of many hours.

after:
    And behold, thus hath the angel spoken unto me;
    for he said unto me that there should be thunderings and lightnings
    for the space of many hours.

### ether 8:24

before:
    Wherefore, the Lord commandeth you, when ye shall see these things come among you that ye shall awake
    to a sense of your awful situation, because of this secret combination which shall be among you;
    or wo be unto it, because of the blood of them who have been slain; for they cry from the dust for vengeance upon it,
    and also upon those who built it up.

after:
    Wherefore, the Lord commandeth you,
    when ye shall see these things
    come among you that ye shall awake
    to a sense of your awful situation, because of this secret combination which shall be among you;
    or wo be unto it, because of the blood of them who have been slain; for they cry from the dust for vengeance upon it,
    and also upon those who built it up.


## Verdict on v2 (atu-method's two-lens audit, 2026-12-03): FAIL, flag stays off

- **Over-merge lens:** passes with exclusions.
- **Atomicity lens:** fails. 4 of the 16 added breaks are fragments: Alma 5:50, Alma 21:6, and both breaks in Ether 8:24. Two more are unsure: 2 Ne 16:7 and Hel 9:20a.
- **The open classes:**
  - (1) person is read from the grammatical subject, not the speaker;
  - (9) the quote root can be any dependent after the verb (obl, advcl, parataxis, conj, ccomp, xcomp).
- **The rebuild (v3)** follows atu-method's six fixes, with a strengthened calibration: Mosiah 12:37 must be licensed; Alma 21:6, Alma 5:50, Ether 8:24 and Hel 9:2 must not lift.

## v3 (2026-12-03): rebuilt on the six fixes, plus three classes the runs exposed

**What changed in `direct_quote`** (seam_sim.py; default off; the default output is byte-identical, checked on both bands):

*atu-method's six fixes:*
- **(9)** The quote root must be a ccomp, parataxis or obj of the frame. An obl counts only when it opens on a quote opener (1 Ne 1:13 "Wo"). An advcl, conj or xcomp never counts.
- **(10)** The frame verb must come before the break.
- **(1')** Person is read against the speaker:
  - under a *thou / ye* subject, the first person belongs to the speaker;
  - a person form inside the frame itself ("spoken unto me") belongs to the frame.
- **(3')** A complementizer on any clausal dependent of the frame after the break binds.
- **(4')** An interjection or quote opener between the frame and the quote root is the quote's first word, wherever the parse hangs it. In 2 Ne 16:7 the parse hangs "Lo" on "laid".
- **The calibration is strengthened:**
  - Mosiah 12:37 must actually be *licensed* ("unto them, / Have ye");
  - Alma 21:6, Alma 5:50, Ether 8:24 and Hel 9:2 must record no lift at all;
  - 2 Ne 16:7 must not break after "Lo,".

*New classes, each found in a run:*
- **(11) A frame whose speech slot is already filled before the break** does not lift. The slot is filled by a content clause or a noun object. Example: Hel 13:28, "he saith that all is well, / then ye will not find fault", where the parse hangs the main clause on "saith".
- **(12) An imperative read from structure.** The live parse carries no mood features, so the test is a quote-initial bare verb with no subject, auxiliary or subordinator. Example: Alma 30:44, "Will ye say, / Show unto me a sign".
- **(13) A passive frame names no speaker.** Example: Alma 63:12, "were written and sent forth …, / save it were", where the parse tags *save* as a bare verb.

**Corpus-wide lifts: 7**, against v2's 28. By quote-root relation: parataxis 6, ccomp 1 (the lift list each run writes to its output folder):

| verse | frame | the lift | effect |
|---|---|---|---|
| Mosiah 12:37 | said | "Now Abinadi said unto them, / Have ye done all this?" | changes the output |
| Alma 30:44 | say | "Will ye say, / Show unto me a sign" | changes the output |
| Hel 9:20 | saying | "acknowledge thy fault; saying, / Behold here is money" (9:20b) | changes the output |
| Hel 11:14 | said | "when I said, / Let there be a famine" | changes the output |
| Alma 20:5 | said | "unto me-- / Go" | see below |
| Mosiah 11:20 | saying | — | no change in output |
| Alma 11:25 | saidst | — | no change in output; held for the dash split |

Of v2's atomicity failures, none lifts now: 1 Ne 11:31, 2 Ne 4:14, Jacob 7:16, Alma 5:50, Alma 21:6, Hel 13:28, Hel 14:26, Ether 8:24, and Hel 9:20a ("Now tell us, / and acknowledge"). 2 Ne 16:7 keeps its published lines: the lift now sits at "Lo", and the 3-word floor refuses "and said: /".

**Lost against v2 (the in-doubt rule binds):** Jacob 5:8. The parse makes "the Lord of the vineyard" the *object* of "saith", so (11) reads the slot as filled. It is also a postposed-subject frame, which class (8) excludes anyway.

**Against the flag-off run:**

| band | verses | breaks added | breaks removed |
|---|---|---|---|
| oral | 5 | 4 | 1 |
| silent | 2 | 2 | 0 |

- Oral changes: Mosiah 12:37, Alma 30:44, Hel 9:20, Hel 11:14 add; Alma 20:5 removes one.
- Silent changes: Alma 30:44, Hel 11:14.
- **The one removal is Alma 20:5, a dash interaction, not a join of frame and quote.**
  - The lift licenses the break before "Go", inside the dash-glued token "me--Go".
  - With `SEAM_DASH_SPLIT` off, A1 drops that break silently, and the line falls back to "unto me--Go and deliver thy brethren," (the old "Go / and deliver" break is gone).
  - With `SEAM_QUOTE=1 SEAM_DASH_SPLIT=1` the verse reads "and he said unto me-- / Go and deliver thy brethren," as Skousen has it.
  - So SEAM_QUOTE should ship only with, or after, SEAM_DASH_SPLIT.

**Skousen** (settled file; overridden or pinned verses left out — Alma 30:44 is overridden):
- oral: 4 compared, 4 breaks changed, 4 toward / 0 away;
- silent: 1 compared, 1 toward / 0 away.

Default off. Back to both lenses.

## v3 verdict and the v3.1 follow-ups (2026-12-03)

**atu-method's combined verdict on v3 (669b871): PASS-WITH-EXCLUSIONS.**
- Over-merge excludes Alma 20:5 alone. Without the dash split, the live "me--Go / and deliver" break is removed and nothing replaces it. **QUOTE ships only with or after DASH_SPLIT.**
- Atomicity: pass, 7 of 7 lifts.

**Notes the over-merge lens asked for:**
- The Alma 20:5 break is live in v5-published.
- SPLIT_DROPS is the only place the A1 drop shows.
- Under QUOTE alone, Alma 11:25 has a second drop. That verse's change waits for its release from DASH_HELD.
- With both flags on: 5 verses change, Skousen 5 toward / 0 away. With the dash split alone: the 46-verse dash diff.

**v3.1** (same flag):
1. **(14) framework l.214's exception.** A narrator quoting his own earlier words is a separate speech event. Under a past first-person frame, if the quote's first verb is present-anchored (un-backshifted), its first person is the quoted self. The live parse has no morphology, so "present-anchored" is read from the form: a present auxiliary, or a bare / -eth / -est / -s verb.
   - 1 Ne 11:17 "And I said unto him: / I know that he loveth his children" is now **licensed**: it is the canon's worked case, scored on the published boundary.
   - **Measured: it lifts one new verse, Jacob 5:22**, "wherefore, I said unto thee, / I have nourished it this long time". Skousen keeps that line whole (1 away), as the lens predicted.
2. **(1'') Backshift anywhere, clause by clause.**
   - A backshifted modal or perfect with a first- or third-person subject, in any clause of the reported words, marks indirect speech.
   - A *may / might* inside a *that* purpose clause is not a backshift marker. Hel 11:14 "Let there be a famine, that … might cease" stays lifted; this is calibrated.
   - An addressee spoken of in the third person ("said unto him … he should") also marks indirect speech.
   - Tense backshift without a modal or perfect is not read: a past verb in a quote is not by itself a backshift, and the parse carries no tense.
3. **N1.** O / behold / lo never pass test (12). Alma 11:25 no longer lifts, with no output change.
4. **N2.** Test (13) counts a frame as passive only with a form of *be*. The inverted active perfect is active: "thus hath the angel spoken" (Hel 14:26), "thus hath the Lord commanded me" (Hel 14:9).

**Lifts corpus-wide: 7** (parataxis 6, ccomp 1): Mosiah 12:37, Alma 20:5, Alma 30:44, Hel 9:20, Hel 11:14, Mosiah 11:20, and Jacob 5:22 (new). Alma 11:25 drops out under N1.

**v3.1 against v3:** one verse changes, Jacob 5:22 (+1). Alma 54:10 and Hel 1:24 appear in a raw diff only because the duplicate-word fix (c137a00) shifted their offsets.

**v3.1 against flag off:**

| band | verses | change | Skousen toward / away |
|---|---|---|---|
| oral | 6 | +5 / −1 | 4 / 1 (Jacob 5:22); Alma 30:44 overridden, left out |
| silent | 2 | +2 | 1 / 0 |

The one oral removal is Alma 20:5, which DASH_SPLIT resolves.

**Recall misses** (parse classes, later; on Open-Work): Mormon 8:31, 2 Ne 12:3, 2 Ne 32:3 ("feast" tagged NOUN), Alma 8:29 (a conj root).

## v3.2 (2026-12-03): (14) only in the narrator's voice

**atu-method's verdict on v3.1: PASS-WITH-EXCLUSION, Jacob 5:22.** Its "wherefore, I said unto thee, / I have nourished it this long time" is inside the Lord's own quoted speech. It is not narration, and no earlier saying is recorded for it to quote. In doubt it is a performative-like frame, which l.61 bars cutting from its content, and Skousen keeps the line whole.

**The fix.** (14) applies only when the frame is in the narrator's voice. It does not apply if the frame verb descends from an earlier speech verb, or if a speech verb comes before it in the verse (an a17 quote split leaves the quotation in a later sentence). This is `_inside_quotation`. Verse records the verse's sentences for it.

**Calibration:**
- 1 Ne 11:17 is still licensed (on its published boundary);
- Jacob 5:22 records no lift;
- Hel 11:14 still lifts.

**Against v3.1:** one verse changes, Jacob 5:22, which loses the v3.1 break. Nothing else changes in either band. **Lifts: 6** (parataxis 5, ccomp 1).
