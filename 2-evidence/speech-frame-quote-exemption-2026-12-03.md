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

