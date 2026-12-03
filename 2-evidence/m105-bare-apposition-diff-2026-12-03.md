# m105: a bare-name apposition opens no seam - the preview diff (2026-12-03)

**Why.** Stan flagged 1 Ne 16:1 on the live site: *And now it came to pass that after I, Nephi, / had made an end of speaking …* ("I nephi what?"). The trace:
- The break before *had* was an S-f resumption seam after the apposition *Nephi*, scored 6: rank 1, "interruption" +1, "new referent" +1 (a misfire on *an end*), size pressure +3.
- `seam_probe.py` opens S-c / S-f around every appos, and `seam_sim.py`'s m105 gate checks the aside's content only for acl, never for appos. So any apposition let a subject end a line.
- m105's exception needs a nonrestrictive aside with content of its own (the relative of Mosiah 18:1; a20 / a63's *X, even X*). A bare name is neither.

**Scale.** The shipped edition ends **94 lines** on a subject plus a bare-name apposition (*I, Nephi,* / *my father, Lehi,* …). The base layout has none: the ship introduced them all.

**The fix.** `SEAM_M105_BARE`, not yet the default: a bare-name apposition on a subject opens no seam on either side. Stan's anchors: no change.

**Whole book vs the shipped edition** (`removal_check.py`): 93 verses; 85 pure removals; **8 move a break** (listed first below, for the over-merge audit):
- better: 1 Ne 1:4 (*(my father, Lehi, having dwelt …)* now whole), Alma 56:9 (*I, Helaman, did march …*);
- fine: 1 Ne 13:19 *were delivered / by the power of God*, Ether 1:1, 2 Ne 5:17, 2 Ne 31:1;
- worse: 4 Ne 1:23 *spread / upon all the face of the land* (a phrase cut) and Mosiah 2:30 *a king / and a ruler over you* (a pair split; before, it split the subject *my son Mosiah / is a king*).

**Not fixed here.** 1 Ne 16:1's expected break before *behold* is missing because of a parse error atu-nlp-wiki found. The fronted *after …* clause is parsed as the formula's ccomp, and *they said* hangs on *behold* (parataxis), so no S-d edge exists. 20 AICTP clauses carry that second subordinator. It is a parse-repair class, to be gold-scored under m109 before it counts.

93 verses change.

### 1 nephi 1:4

before:
    For it came to pass in the commencement of the first year of the reign of Zedekiah,
    king of Judah, (my father, Lehi,
    having dwelt at Jerusalem in all his days);
    and in that same year there came many prophets, prophesying unto the people that they must repent,
    or the great city Jerusalem must be destroyed.

after:
    For it came to pass in the commencement of the first year of the reign of Zedekiah,
    king of Judah,
    (my father, Lehi, having dwelt at Jerusalem in all his days);
    and in that same year there came many prophets, prophesying unto the people that they must repent,
    or the great city Jerusalem must be destroyed.

### 1 nephi 1:16

before:
    And now I, Nephi,
    do not make a full account of the things which my father hath written,
    for he hath written many things which he saw in visions and in dreams;
    and he also hath written many things which he prophesied
    and spake unto his children, of which I shall not make a full account.

after:
    And now I, Nephi, do not make a full account of the things which my father hath written,
    for he hath written many things which he saw in visions and in dreams;
    and he also hath written many things which he prophesied
    and spake unto his children, of which I shall not make a full account.

### 1 nephi 1:20

before:
    And when the Jews heard these things
    they were angry with him;
    yea, even as with the prophets of old, whom they had cast out, and stoned, and slain;
    and they also sought his life, that they might take it away.
    But behold, I, Nephi,
    will show unto you that the tender mercies of the Lord are over all those whom he hath chosen, because of their faith, to make them mighty
    even unto the power of deliverance.

after:
    And when the Jews heard these things
    they were angry with him;
    yea, even as with the prophets of old, whom they had cast out, and stoned, and slain;
    and they also sought his life, that they might take it away.
    But behold, I, Nephi, will show unto you that the tender mercies of the Lord are over all those whom he hath chosen, because of their faith, to make them mighty
    even unto the power of deliverance.

### 1 nephi 3:1

before:
    And it came to pass that I, Nephi,
    returned from speaking with the Lord, to the tent of my father.

after:
    And it came to pass that I, Nephi, returned from speaking with the Lord, to the tent of my father.

### 1 nephi 4:31

before:
    And now I, Nephi,
    being a man large in stature,
    and also having received much strength of the Lord,
    therefore I did seize upon the servant of Laban,
    and held him, that he should not flee.

after:
    And now I, Nephi, being a man large in stature,
    and also having received much strength of the Lord,
    therefore I did seize upon the servant of Laban,
    and held him, that he should not flee.

### 1 nephi 5:1

before:
    And it came to pass that after we had come down into the wilderness unto our father,
    behold, he was filled with joy,
    and also my mother, Sariah,
    was exceedingly glad, for she truly had mourned because of us.

after:
    And it came to pass that after we had come down into the wilderness unto our father,
    behold, he was filled with joy,
    and also my mother, Sariah, was exceedingly glad, for she truly had mourned because of us.

### 1 nephi 5:10

before:
    And after they had given thanks unto the God of Israel,
    my father, Lehi,
    took the records which were engraven upon the plates of brass,
    and he did search them from the beginning.

after:
    And after they had given thanks unto the God of Israel,
    my father, Lehi, took the records which were engraven upon the plates of brass,
    and he did search them from the beginning.

### 1 nephi 6:1

before:
    And now I, Nephi,
    do not give the genealogy of my fathers in this part of my record;
    neither at any time shall I give it after upon these plates which I am writing;
    for it is given in the record which has been kept by my father;
    wherefore, I do not write it in this work.

after:
    And now I, Nephi, do not give the genealogy of my fathers in this part of my record;
    neither at any time shall I give it after upon these plates which I am writing;
    for it is given in the record which has been kept by my father;
    wherefore, I do not write it in this work.

### 1 nephi 7:1

before:
    And now I would that ye might know, that after my father, Lehi,
    had made an end of prophesying concerning his seed,
    it came to pass that the Lord spake unto him again,
    saying that it was not meet for him,
    Lehi, that he should take his family into the wilderness alone;
    but that his sons should take daughters to wife,
    that they might raise up seed unto the Lord in the land of promise.

after:
    And now I would that ye might know, that after my father, Lehi, had made an end of prophesying concerning his seed,
    it came to pass that the Lord spake unto him again,
    saying that it was not meet for him,
    Lehi, that he should take his family into the wilderness alone;
    but that his sons should take daughters to wife,
    that they might raise up seed unto the Lord in the land of promise.

### 1 nephi 7:3

before:
    And it came to pass that I, Nephi,
    did again, with my brethren,
    go forth into the wilderness to go up to Jerusalem.

after:
    And it came to pass that I, Nephi, did again, with my brethren, go forth into the wilderness to go up to Jerusalem.

### 1 nephi 10:1

before:
    And now I, Nephi,
    proceed to give an account upon these plates of my proceedings, and my reign and ministry;
    wherefore, to proceed with mine account,
    I must speak somewhat of the things of my father, and also of my brethren.

after:
    And now I, Nephi, proceed to give an account upon these plates of my proceedings, and my reign and ministry;
    wherefore, to proceed with mine account,
    I must speak somewhat of the things of my father, and also of my brethren.

### 1 nephi 12:12

before:
    And I, Nephi,
    also saw many of the fourth generation who passed away in righteousness.

after:
    And I, Nephi, also saw many of the fourth generation who passed away in righteousness.

### 1 nephi 13:16

before:
    And it came to pass that I, Nephi,
    beheld that the Gentiles who had gone forth out of captivity did humble themselves before the Lord;
    and the power of the Lord was with them.

after:
    And it came to pass that I, Nephi, beheld that the Gentiles who had gone forth out of captivity did humble themselves before the Lord;
    and the power of the Lord was with them.

### 1 nephi 13:19

before:
    And I, Nephi,
    beheld that the Gentiles that had gone out of captivity were delivered by the power of God out of the hands of all other nations.

after:
    And I, Nephi, beheld that the Gentiles that had gone out of captivity were delivered
    by the power of God out of the hands of all other nations.

### 1 nephi 14:14

before:
    And it came to pass that I, Nephi,
    beheld the power of the Lamb of God, that it descended upon the saints of the church of the Lamb,
    and upon the covenant people of the Lord, who were scattered upon all the face of the earth;
    and they were armed with righteousness
    and with the power of God in great glory.

after:
    And it came to pass that I, Nephi, beheld the power of the Lamb of God, that it descended upon the saints of the church of the Lamb,
    and upon the covenant people of the Lord, who were scattered upon all the face of the earth;
    and they were armed with righteousness
    and with the power of God in great glory.

### 1 nephi 14:27

before:
    And I, Nephi,
    heard and bear record, that the name of the apostle of the Lamb was John,
    according to the word of the angel.

after:
    And I, Nephi, heard and bear record, that the name of the apostle of the Lamb was John,
    according to the word of the angel.

### 1 nephi 14:28

before:
    And behold, I, Nephi,
    am forbidden that I should write the remainder of the things which I saw and heard;
    wherefore the things which I have written sufficeth me;
    and I have written
    but a small part of the things which I saw.

after:
    And behold, I, Nephi, am forbidden that I should write the remainder of the things which I saw and heard;
    wherefore the things which I have written sufficeth me;
    and I have written
    but a small part of the things which I saw.

### 1 nephi 15:25

before:
    Wherefore, I, Nephi,
    did exhort them to give heed unto the word of the Lord;
    yea, I did exhort them with all the energies of my soul,
    and with all the faculty which I possessed, that they would give heed to the word of God
    and remember to keep his commandments always in all things.

after:
    Wherefore, I, Nephi, did exhort them to give heed unto the word of the Lord;
    yea, I did exhort them with all the energies of my soul,
    and with all the faculty which I possessed, that they would give heed to the word of God
    and remember to keep his commandments always in all things.

### 1 nephi 16:1

before:
    And now it came to pass that after I, Nephi,
    had made an end of speaking to my brethren, behold they said unto me:
    Thou hast declared unto us hard things, more than we are able to bear.

after:
    And now it came to pass that after I, Nephi, had made an end of speaking to my brethren, behold they said unto me:
    Thou hast declared unto us hard things, more than we are able to bear.

### 1 nephi 16:4

before:
    And it came to pass that I, Nephi,
    did exhort my brethren, with all diligence, to keep the commandments of the Lord.

after:
    And it came to pass that I, Nephi, did exhort my brethren, with all diligence, to keep the commandments of the Lord.

### 1 nephi 16:28

before:
    And it came to pass that I, Nephi,
    beheld the pointers which were in the ball, that they did work
    according to the faith and diligence and heed which we did give unto them.

after:
    And it came to pass that I, Nephi, beheld the pointers which were in the ball, that they did work
    according to the faith and diligence and heed which we did give unto them.

### 1 nephi 16:30

before:
    And it came to pass that I, Nephi,
    did go forth up into the top of the mountain, according to the directions which were given upon the ball.

after:
    And it came to pass that I, Nephi, did go forth up into the top of the mountain, according to the directions which were given upon the ball.

### 1 nephi 17:7

before:
    And it came to pass that after I, Nephi,
    had been in the land of Bountiful for the space of many days,
    the voice of the Lord came unto me, saying:
    Arise, and get thee into the mountain.
    And it came to pass that I arose
    and went up into the mountain,
    and cried unto the Lord.

after:
    And it came to pass that after I, Nephi, had been in the land of Bountiful for the space of many days,
    the voice of the Lord came unto me, saying:
    Arise, and get thee into the mountain.
    And it came to pass that I arose
    and went up into the mountain,
    and cried unto the Lord.

### 1 nephi 17:11

before:
    And it came to pass that I, Nephi,
    did make a bellows wherewith to blow the fire, of the skins of beasts;
    and after I had made a bellows, that I might have wherewith to blow the fire,
    I did smite two stones together that I might make fire.

after:
    And it came to pass that I, Nephi, did make a bellows wherewith to blow the fire, of the skins of beasts;
    and after I had made a bellows, that I might have wherewith to blow the fire,
    I did smite two stones together that I might make fire.

### 1 nephi 17:49

before:
    And it came to pass that I, Nephi,
    said unto them that they should murmur no more against their father;
    neither should they withhold their labor from me,
    for God had commanded me that I should build a ship.

after:
    And it came to pass that I, Nephi, said unto them that they should murmur no more against their father;
    neither should they withhold their labor from me,
    for God had commanded me that I should build a ship.

### 1 nephi 17:52

before:
    And it came to pass that I, Nephi,
    said many things unto my brethren, insomuch that they were confounded
    and could not contend against me;
    neither durst they lay their hands upon me
    nor touch me with their fingers,
    even for the space of many days.
    Now they durst not do this lest they should wither before me,
    so powerful was the Spirit of God;
    and thus it had wrought upon them.

after:
    And it came to pass that I, Nephi, said many things unto my brethren, insomuch that they were confounded
    and could not contend against me;
    neither durst they lay their hands upon me
    nor touch me with their fingers,
    even for the space of many days.
    Now they durst not do this lest they should wither before me,
    so powerful was the Spirit of God;
    and thus it had wrought upon them.

### 1 nephi 18:2

before:
    Now I, Nephi,
    did not work the timbers after the manner which was learned by men,
    neither did I build the ship after the manner of men;
    but I did build it after the manner which the Lord had shown unto me;
    wherefore, it was not after the manner of men.

after:
    Now I, Nephi, did not work the timbers after the manner which was learned by men,
    neither did I build the ship after the manner of men;
    but I did build it after the manner which the Lord had shown unto me;
    wherefore, it was not after the manner of men.

### 1 nephi 18:17

before:
    Now my father, Lehi,
    had said many things unto them, and also unto the sons of Ishmael;
    but, behold, they did breathe out much threatenings against anyone that should speak for me;
    and my parents being stricken in years,
    and having suffered much grief because of their children,
    they were brought down,
    yea, even upon their sick-beds.

after:
    Now my father, Lehi, had said many things unto them, and also unto the sons of Ishmael;
    but, behold, they did breathe out much threatenings against anyone that should speak for me;
    and my parents being stricken in years,
    and having suffered much grief because of their children,
    they were brought down,
    yea, even upon their sick-beds.

### 1 nephi 18:22

before:
    And it came to pass that I, Nephi,
    did guide the ship,
    that we sailed again towards the promised land.

after:
    And it came to pass that I, Nephi, did guide the ship, that we sailed again towards the promised land.

### 1 nephi 19:4

before:
    Wherefore, I, Nephi,
    did make a record
    upon the other plates, which gives an account, or which gives a greater account of the wars and contentions and destructions of my people.
    And this have I done, and commanded my people what they should do
    after I was gone;
    and that these plates should be handed down from one generation to another, or from one prophet to another, until further commandments of the Lord.

after:
    Wherefore, I, Nephi, did make a record
    upon the other plates, which gives an account, or which gives a greater account of the wars and contentions and destructions of my people.
    And this have I done, and commanded my people what they should do
    after I was gone;
    and that these plates should be handed down from one generation to another, or from one prophet to another, until further commandments of the Lord.

### 1 nephi 19:18

before:
    And I, Nephi,
    have written these things unto my people, that perhaps I might persuade them that they would remember the Lord their Redeemer.

after:
    And I, Nephi, have written these things unto my people, that perhaps I might persuade them that they would remember the Lord their Redeemer.

### 1 nephi 22:1

before:
    And now it came to pass that after I, Nephi,
    had read these things which were engraven upon the plates of brass,
    my brethren came unto me
    and said unto me:
    What meaneth these things which ye have read?
    Behold, are they to be understood according to things which are spiritual, which shall come to pass according to the spirit and not the flesh?

after:
    And now it came to pass that after I, Nephi, had read these things which were engraven upon the plates of brass,
    my brethren came unto me
    and said unto me:
    What meaneth these things which ye have read?
    Behold, are they to be understood according to things which are spiritual, which shall come to pass according to the spirit and not the flesh?

### 1 nephi 22:21

before:
    And now I, Nephi,
    declare unto you, that this prophet of whom Moses spake was the Holy One of Israel;
    wherefore, he shall execute judgment in righteousness.

after:
    And now I, Nephi, declare unto you, that this prophet of whom Moses spake was the Holy One of Israel;
    wherefore, he shall execute judgment in righteousness.

### 1 nephi 22:27

before:
    And now behold, I, Nephi,
    say unto you that all these things must come according to the flesh.

after:
    And now behold, I, Nephi, say unto you that all these things must come according to the flesh.

### 1 nephi 22:29

before:
    And now I, Nephi,
    make an end; for I durst not speak further as yet concerning these things.

after:
    And now I, Nephi, make an end; for I durst not speak further as yet concerning these things.

### 2 nephi 1:1

before:
    And now it came to pass that after I, Nephi,
    had made an end of teaching my brethren,
    our father, Lehi, also spake many things unto them,
    and rehearsed unto them, how great things the Lord had done for them in bringing them out of the land of Jerusalem.

after:
    And now it came to pass that after I, Nephi, had made an end of teaching my brethren,
    our father, Lehi, also spake many things unto them,
    and rehearsed unto them, how great things the Lord had done for them in bringing them out of the land of Jerusalem.

### 2 nephi 1:9

before:
    Wherefore, I, Lehi,
    have obtained a promise, that inasmuch as those whom the Lord God shall bring out of the land of Jerusalem shall keep his commandments,
    they shall prosper upon the face of this land;
    and they shall be kept from all other nations, that they may possess this land unto themselves.
    And if it so be that they shall keep his commandments they shall be blessed upon the face of this land,
    and there shall be none to molest them,
    nor to take away the land of their inheritance;
    and they shall dwell safely forever.

after:
    Wherefore, I, Lehi, have obtained a promise, that inasmuch as those whom the Lord God shall bring out of the land of Jerusalem shall keep his commandments,
    they shall prosper upon the face of this land;
    and they shall be kept from all other nations, that they may possess this land unto themselves.
    And if it so be that they shall keep his commandments they shall be blessed upon the face of this land,
    and there shall be none to molest them,
    nor to take away the land of their inheritance;
    and they shall dwell safely forever.

### 2 nephi 3:22

before:
    And now, behold, my son Joseph,
    after this manner did my father of old prophesy.

after:
    And now, behold, my son Joseph, after this manner did my father of old prophesy.

### 2 nephi 4:1

before:
    And now, I, Nephi,
    speak concerning the prophecies of which my father hath spoken, concerning Joseph, who was carried into Egypt.

after:
    And now, I, Nephi, speak concerning the prophecies of which my father hath spoken, concerning Joseph, who was carried into Egypt.

### 2 nephi 4:12

before:
    And it came to pass after my father, Lehi,
    had spoken unto all his household, according to the feelings of his heart and the Spirit of the Lord which was in him,
    he waxed old.
    And it came to pass that he died, and was buried.

after:
    And it came to pass after my father, Lehi, had spoken unto all his household, according to the feelings of his heart and the Spirit of the Lord which was in him, he waxed old.
    And it came to pass that he died, and was buried.

### 2 nephi 5:1

before:
    Behold, it came to pass that I, Nephi,
    did cry much unto the Lord my God, because of the anger of my brethren.

after:
    Behold, it came to pass that I, Nephi, did cry much unto the Lord my God, because of the anger of my brethren.

### 2 nephi 5:6

before:
    Wherefore, it came to pass that I, Nephi,
    did take my family, and also Zoram and his family, and Sam,
    mine elder brother
    and his family, and Jacob and Joseph, my younger brethren, and also my sisters, and all those who would go with me.
    And all those who would go with me were those who believed in the warnings and the revelations of God;
    wherefore, they did hearken unto my words.

after:
    Wherefore, it came to pass that I, Nephi, did take my family, and also Zoram and his family, and Sam,
    mine elder brother
    and his family, and Jacob and Joseph, my younger brethren, and also my sisters, and all those who would go with me.
    And all those who would go with me were those who believed in the warnings and the revelations of God;
    wherefore, they did hearken unto my words.

### 2 nephi 5:12

before:
    And I, Nephi,
    had also brought the records which were engraven upon the plates of brass;
    and also the ball, or compass, which was prepared for my father by the hand of the Lord, according to that which is written.

after:
    And I, Nephi, had also brought the records which were engraven upon the plates of brass;
    and also the ball, or compass, which was prepared for my father by the hand of the Lord, according to that which is written.

### 2 nephi 5:16

before:
    And I, Nephi,
    did build a temple;
    and I did construct it after
    the manner of the temple of Solomon save it were not built of so many precious things;
    for they were not to be found upon the land,
    wherefore, it could not be built like unto Solomon's temple.
    But the manner of the construction was like unto the temple of Solomon;
    and the workmanship thereof was exceedingly fine.

after:
    And I, Nephi, did build a temple;
    and I did construct it after
    the manner of the temple of Solomon save it were not built of so many precious things;
    for they were not to be found upon the land,
    wherefore, it could not be built like unto Solomon's temple.
    But the manner of the construction was like unto the temple of Solomon;
    and the workmanship thereof was exceedingly fine.

### 2 nephi 5:17

before:
    And it came to pass that I, Nephi,
    did cause my people to be industrious, and to labor with their hands.

after:
    And it came to pass that I, Nephi, did cause my people to be industrious,
    and to labor with their hands.

### 2 nephi 5:29

before:
    And I, Nephi,
    had kept the records upon my plates, which I had made, of my people thus far.

after:
    And I, Nephi, had kept the records upon my plates, which I had made, of my people thus far.

### 2 nephi 11:2

before:
    And now I, Nephi,
    write more of the words of Isaiah, for my soul delighteth in his words.
    For I will liken his words unto my people,
    and I will send them forth unto all my children,
    for he verily saw my Redeemer,
    even as I have seen him.

after:
    And now I, Nephi, write more of the words of Isaiah, for my soul delighteth in his words.
    For I will liken his words unto my people,
    and I will send them forth unto all my children,
    for he verily saw my Redeemer,
    even as I have seen him.

### 2 nephi 25:1

before:
    Now I, Nephi,
    do speak somewhat concerning the words which I have written, which have been spoken by the mouth of Isaiah.
    For behold, Isaiah spake many things which were hard for many of my people to understand;
    for they know not concerning the manner of prophesying among the Jews.

after:
    Now I, Nephi, do speak somewhat concerning the words which I have written, which have been spoken by the mouth of Isaiah.
    For behold, Isaiah spake many things which were hard for many of my people to understand;
    for they know not concerning the manner of prophesying among the Jews.

### 2 nephi 25:6

before:
    But behold, I, Nephi,
    have not taught my children after the manner of the Jews;
    but behold, I, of myself, have dwelt at Jerusalem,
    wherefore I know concerning the regions round about;
    and I have made mention unto my children concerning the judgments of God, which hath come to pass among the Jews,
    unto my children, according to all that which Isaiah hath spoken,
    and I do not write them.

after:
    But behold, I, Nephi, have not taught my children after the manner of the Jews;
    but behold, I, of myself, have dwelt at Jerusalem,
    wherefore I know concerning the regions round about;
    and I have made mention unto my children concerning the judgments of God, which hath come to pass among the Jews,
    unto my children, according to all that which Isaiah hath spoken,
    and I do not write them.

### 2 nephi 31:1

before:
    And now I, Nephi,
    make an end of my prophesying unto you, my beloved brethren.
    And I cannot write
    but a few things, which I know must surely come to pass;
    neither can I write
    but a few of the words of my brother Jacob.

after:
    And now I, Nephi, make an end of my prophesying unto you,
    my beloved brethren.
    And I cannot write
    but a few things, which I know must surely come to pass;
    neither can I write
    but a few of the words of my brother Jacob.

### 2 nephi 33:1

before:
    And now I, Nephi,
    cannot write all the things which were taught among my people;
    neither am I mighty in writing, like unto speaking;
    for when a man speaketh by the power of the Holy Ghost
    the power of the Holy Ghost carrieth it unto the hearts of the children of men.

after:
    And now I, Nephi, cannot write all the things which were taught among my people;
    neither am I mighty in writing, like unto speaking;
    for when a man speaketh by the power of the Holy Ghost
    the power of the Holy Ghost carrieth it unto the hearts of the children of men.

### jacob 2:2

before:
    Now, my beloved brethren,
    I, Jacob, according to the responsibility which I am under to God, to magnify mine office with soberness, and that I might rid my garments of your sins,
    I come up into the temple this day that I might declare unto you the word of God.

after:
    Now, my beloved brethren, I, Jacob, according to the responsibility which I am under to God, to magnify mine office with soberness, and that I might rid my garments of your sins,
    I come up into the temple this day that I might declare unto you the word of God.

### jacob 4:1

before:
    Now behold, it came to pass that I, Jacob,
    having ministered much unto my people in word,
    (and I cannot write
    but a little of my words, because of the difficulty of engraving our words upon plates)
    and we know that the things which we write upon plates must remain;

after:
    Now behold, it came to pass that I, Jacob, having ministered much unto my people in word,
    (and I cannot write
    but a little of my words, because of the difficulty of engraving our words upon plates)
    and we know that the things which we write upon plates must remain;

### enos 1:1

before:
    Behold, it came to pass that I, Enos,
    knowing my father that he was a just man
    --for he taught me in his language, and also in the nurture and admonition of the Lord
    --and blessed be the name of my God for it--

after:
    Behold, it came to pass that I, Enos, knowing my father that he was a just man
    --for he taught me in his language, and also in the nurture and admonition of the Lord
    --and blessed be the name of my God for it--

### enos 1:17

before:
    And I, Enos,
    knew it would be according to the covenant which he had made;
    wherefore my soul did rest.

after:
    And I, Enos, knew it would be according to the covenant which he had made;
    wherefore my soul did rest.

### enos 1:19

before:
    And now it came to pass that I, Enos,
    went about among the people of Nephi, prophesying of things to come,
    and testifying of the things which I had heard and seen.

after:
    And now it came to pass that I, Enos, went about among the people of Nephi, prophesying of things to come,
    and testifying of the things which I had heard and seen.

### jarom 1:1

before:
    Now behold, I, Jarom,
    write a few words according to the commandment of my father, Enos, that our genealogy may be kept.

after:
    Now behold, I, Jarom, write a few words according to the commandment of my father, Enos, that our genealogy may be kept.

### omni 1:1

before:
    Behold, it came to pass that I,
    Omni, being commanded by my father, Jarom, that I should write somewhat upon these plates, to preserve our genealogy--

after:
    Behold, it came to pass that I, Omni, being commanded by my father, Jarom, that I should write somewhat upon these plates, to preserve our genealogy--

### omni 1:4

before:
    And now I, Amaron,
    write the things whatsoever I write, which are few, in the book of my father.

after:
    And now I, Amaron, write the things whatsoever I write, which are few, in the book of my father.

### omni 1:9

before:
    Now I, Chemish,
    write what few things I write, in the same book with my brother;
    for behold, I saw the last which he wrote, that he wrote it with his own hand;
    and he wrote it in the day that he delivered them unto me.
    And after this manner we keep the records, for it is according to the commandments of our fathers.
    And I make an end.

after:
    Now I, Chemish, write what few things I write, in the same book with my brother;
    for behold, I saw the last which he wrote, that he wrote it with his own hand;
    and he wrote it in the day that he delivered them unto me.
    And after this manner we keep the records, for it is according to the commandments of our fathers.
    And I make an end.

### omni 1:30

before:
    And I, Amaleki,
    had a brother, who also went with them;
    and I have not since known concerning them.
    And I am about to lie down in my grave;
    and these plates are full.
    And I make an end of my speaking.

after:
    And I, Amaleki, had a brother, who also went with them;
    and I have not since known concerning them.
    And I am about to lie down in my grave;
    and these plates are full.
    And I make an end of my speaking.

### words of mormon 1:1

before:
    And now I, Mormon,
    being about to deliver up the record which I have been making into the hands of my son Moroni,
    behold I have witnessed almost all the destruction of my people, the Nephites.

after:
    And now I, Mormon, being about to deliver up the record which I have been making into the hands of my son Moroni,
    behold I have witnessed almost all the destruction of my people, the Nephites.

### words of mormon 1:9

before:
    And now I, Mormon,
    proceed to finish out my record, which I take from the plates of Nephi;
    and I make it according to the knowledge and the understanding which God has given me.

after:
    And now I, Mormon, proceed to finish out my record, which I take from the plates of Nephi;
    and I make it according to the knowledge and the understanding which God has given me.

### words of mormon 1:11

before:
    And they were handed down from king Benjamin, from generation to generation
    until they have fallen into my hands.
    And I, Mormon,
    pray to God that they may be preserved from this time henceforth.
    And I know that they will be preserved;
    for there are great things written upon them, out of which my people and their brethren shall be judged at the great and last day,
    according to the word of God which is written.

after:
    And they were handed down from king Benjamin, from generation to generation
    until they have fallen into my hands.
    And I, Mormon, pray to God that they may be preserved from this time henceforth.
    And I know that they will be preserved;
    for there are great things written upon them, out of which my people and their brethren shall be judged at the great and last day,
    according to the word of God which is written.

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
    For it were not possible that our father, Lehi, could have remembered all these things, to have taught them to his children,
    except it were for the help of these plates; for he having been taught in the language of the Egyptians
    therefore he could read these engravings,
    and teach them to his children, that thereby they could teach them to their children,
    and so fulfilling the commandments of God,
    even down to this present time.

### mosiah 2:14

before:
    And even I, myself,
    have labored with mine own hands that I might serve you,
    and that ye should not be laden with taxes,
    and that there should nothing come upon you which was grievous to be borne--
    and of all these things which I have spoken, ye yourselves are witnesses this day.

after:
    And even I, myself, have labored with mine own hands that I might serve you,
    and that ye should not be laden with taxes,
    and that there should nothing come upon you which was grievous to be borne--
    and of all these things which I have spoken, ye yourselves are witnesses this day.

### mosiah 2:30

before:
    For even at this time, my whole frame doth tremble exceedingly while attempting to speak unto you;
    but the Lord God doth support me,
    and hath suffered me that I should speak unto you, and hath commanded me that I should declare unto you this day, that my son Mosiah
    is a king and a ruler over you.

after:
    For even at this time, my whole frame doth tremble exceedingly while attempting to speak unto you;
    but the Lord God doth support me,
    and hath suffered me that I should speak unto you, and hath commanded me that I should declare unto you this day, that my son Mosiah is a king
    and a ruler over you.

### alma 5:61

before:
    And now I, Alma,
    do command you in the language of him who hath commanded me, that ye observe to do the words which I have spoken unto you.

after:
    And now I, Alma, do command you in the language of him who hath commanded me, that ye observe to do the words which I have spoken unto you.

### alma 9:1

before:
    And again, I, Alma,
    having been commanded of God that I should take Amulek
    and go forth
    and preach again unto this people,
    or the people who were in the city of Ammonihah, it came to pass as I began to preach unto them,
    they began to contend with me, saying:

after:
    And again, I, Alma, having been commanded of God that I should take Amulek
    and go forth
    and preach again unto this people,
    or the people who were in the city of Ammonihah, it came to pass as I began to preach unto them,
    they began to contend with me, saying:

### alma 9:9

before:
    Do ye not remember that our father, Lehi,
    was brought out of Jerusalem by the hand of God?
    Do ye not remember that they were all led by him through the wilderness?

after:
    Do ye not remember that our father, Lehi, was brought out of Jerusalem by the hand of God?
    Do ye not remember that they were all led by him through the wilderness?

### alma 9:31

before:
    Now it came to pass that when I, Alma,
    had spoken these words,
    behold, the people were wroth with me
    because I said unto them that they were a hard-hearted
    and a stiffnecked people.

after:
    Now it came to pass that when I, Alma, had spoken these words, behold, the people were wroth with me
    because I said unto them that they were a hard-hearted
    and a stiffnecked people.

### alma 13:15

before:
    And it was this same Melchizedek to whom Abraham paid tithes;
    yea, even our father Abraham
    paid tithes of one-tenth part of all he possessed.

after:
    And it was this same Melchizedek to whom Abraham paid tithes;
    yea, even our father Abraham paid tithes of one-tenth part of all he possessed.

### alma 27:22

before:
    And it came to pass that the voice of the people came, saying:
    Behold, we will give up the land of Jershon, which is on the east by the sea, which joins the land Bountiful, which is on the south of the land Bountiful;
    and this land Jershon
    is the land which we will give unto our brethren for an inheritance.

after:
    And it came to pass that the voice of the people came, saying:
    Behold, we will give up the land of Jershon, which is on the east by the sea, which joins the land Bountiful, which is on the south of the land Bountiful;
    and this land Jershon is the land which we will give unto our brethren for an inheritance.

### alma 56:9

before:
    But behold, here is one thing in which we may have great joy.
    For behold, in the twenty and sixth year, I, Helaman,
    did march at the head of these two thousand young men to the city of Judea,
    to assist Antipus,
    whom ye had appointed a leader over the people of that part of the land.

after:
    But behold, here is one thing in which we may have great joy.
    For behold, in the twenty and sixth year,
    I, Helaman, did march at the head of these two thousand young men to the city of Judea,
    to assist Antipus,
    whom ye had appointed a leader over the people of that part of the land.

### alma 60:34

before:
    And now behold, I, Moroni,
    am constrained, according to the covenant which I have made to keep the commandments of my God;
    therefore I would that ye should adhere to the word of God,
    and send speedily unto me of your provisions and of your men, and also to Helaman.

after:
    And now behold, I, Moroni, am constrained, according to the covenant which I have made to keep the commandments of my God;
    therefore I would that ye should adhere to the word of God,
    and send speedily unto me of your provisions and of your men, and also to Helaman.

### helaman 8:22

before:
    Our father Lehi
    was driven out of Jerusalem because he testified of these things.
    Nephi also testified of these things, and also almost all of our fathers,
    even down to this time;
    yea, they have testified of the coming of Christ, and have looked forward,
    and have rejoiced in his day which is to come.

after:
    Our father Lehi was driven out of Jerusalem because he testified of these things.
    Nephi also testified of these things, and also almost all of our fathers,
    even down to this time;
    yea, they have testified of the coming of Christ, and have looked forward,
    and have rejoiced in his day which is to come.

### helaman 9:36

before:
    And then shall he say unto you, that I, Nephi,
    know nothing concerning the matter save it
    were given unto me by the power of God.
    And then shall ye know that I am an honest man, and that I am sent unto you from God.

after:
    And then shall he say unto you, that I, Nephi, know nothing concerning the matter save it
    were given unto me by the power of God.
    And then shall ye know that I am an honest man, and that I am sent unto you from God.

### 3 nephi 10:17

before:
    Behold, our father Jacob
    also testified concerning a remnant of the seed of Joseph.
    And behold, are not we a remnant of the seed of Joseph?
    And these things which testify of us, are they not written upon the plates of brass which our father Lehi brought out of Jerusalem?

after:
    Behold, our father Jacob also testified concerning a remnant of the seed of Joseph.
    And behold, are not we a remnant of the seed of Joseph?
    And these things which testify of us, are they not written upon the plates of brass which our father Lehi brought out of Jerusalem?

### 3 nephi 26:12

before:
    Therefore I, Mormon,
    do write the things which have been commanded me of the Lord.
    And now I, Mormon,
    make an end of my sayings,
    and proceed to write the things which have been commanded me.

after:
    Therefore I, Mormon, do write the things which have been commanded me of the Lord.
    And now I, Mormon, make an end of my sayings,
    and proceed to write the things which have been commanded me.

### 3 nephi 28:24

before:
    And now I, Mormon,
    make an end of speaking concerning these things for a time.

after:
    And now I, Mormon, make an end of speaking concerning these things for a time.

### 4 nephi 1:23

before:
    And now I, Mormon,
    would that ye should know that the people had multiplied, insomuch that they were spread upon all the face of the land,
    and that they had become exceedingly rich, because of their prosperity in Christ.

after:
    And now I, Mormon, would that ye should know that the people had multiplied, insomuch that they were spread
    upon all the face of the land,
    and that they had become exceedingly rich, because of their prosperity in Christ.

### mormon 1:1

before:
    And now I, Mormon,
    make a record of the things which I have both seen and heard,
    and call it the Book of Mormon.

after:
    And now I, Mormon, make a record of the things which I have both seen and heard,
    and call it the Book of Mormon.

### mormon 4:23

before:
    And now I, Mormon,
    seeing that the Lamanites were about to overthrow the land,
    therefore I did go to the hill Shim,
    and did take up all the records which Ammaron had hid up unto the Lord.

after:
    And now I, Mormon, seeing that the Lamanites were about to overthrow the land,
    therefore I did go to the hill Shim,
    and did take up all the records which Ammaron had hid up unto the Lord.

### mormon 5:8

before:
    And now behold, I, Mormon,
    do not desire to harrow up the souls of men
    in casting before them such an awful scene of blood and carnage as was laid before mine eyes;
    but I, knowing that these things must surely be made known, and that all things which are hid must be revealed upon the house-tops--

after:
    And now behold, I, Mormon, do not desire to harrow up the souls of men
    in casting before them such an awful scene of blood and carnage as was laid before mine eyes;
    but I, knowing that these things must surely be made known, and that all things which are hid must be revealed upon the house-tops--

### mormon 6:2

before:
    And I, Mormon,
    wrote an epistle unto the king of the Lamanites,
    and desired of him that he would grant unto us that we might gather together our people unto the land of Cumorah,
    by a hill which was called Cumorah,
    and there we could give them battle.

after:
    And I, Mormon, wrote an epistle unto the king of the Lamanites,
    and desired of him that he would grant unto us that we might gather together our people unto the land of Cumorah,
    by a hill which was called Cumorah,
    and there we could give them battle.

### ether 1:1

before:
    And now I, Moroni,
    proceed to give an account of those ancient inhabitants who were destroyed by the hand of the Lord upon the face of this north country.

after:
    And now I, Moroni, proceed to give an account of those ancient inhabitants who were destroyed
    by the hand of the Lord upon the face of this north country.

### ether 5:1

before:
    And now I, Moroni,
    have written the words which were commanded me, according to my memory;
    and I have told you the things which I have sealed up; therefore touch them not
    in order that ye may translate; for that thing is forbidden you,
    except by and by it shall be wisdom in God.

after:
    And now I, Moroni, have written the words which were commanded me, according to my memory;
    and I have told you the things which I have sealed up; therefore touch them not
    in order that ye may translate; for that thing is forbidden you,
    except by and by it shall be wisdom in God.

### ether 6:1

before:
    And now I, Moroni,
    proceed to give the record of Jared and his brother.

after:
    And now I, Moroni, proceed to give the record of Jared and his brother.

### ether 8:20

before:
    And now I, Moroni,
    do not write the manner of their oaths and combinations,
    for it hath been made known unto me that they are had among all people,
    and they are had among the Lamanites.

after:
    And now I, Moroni, do not write the manner of their oaths and combinations,
    for it hath been made known unto me that they are had among all people,
    and they are had among the Lamanites.

### ether 8:26

before:
    Wherefore, I, Moroni,
    am commanded to write these things that evil may be done away,
    and that the time may come that Satan may have no power upon the hearts of the children of men,
    but that they may be persuaded to do good continually,
    that they may come unto the fountain of all righteousness and be saved.

after:
    Wherefore, I, Moroni, am commanded to write these things that evil may be done away,
    and that the time may come that Satan may have no power upon the hearts of the children of men,
    but that they may be persuaded to do good continually,
    that they may come unto the fountain of all righteousness and be saved.

### ether 13:1

before:
    And now I, Moroni,
    proceed to finish my record concerning the destruction of the people of whom I have been writing.

after:
    And now I, Moroni, proceed to finish my record concerning the destruction of the people of whom I have been writing.

### moroni 7:1

before:
    And now I, Moroni,
    write a few of the words of my father Mormon, which he spake concerning faith, hope, and charity;
    for after this manner did he speak unto the people, as he taught them in the synagogue which they had built
    for the place of worship.

after:
    And now I, Moroni, write a few of the words of my father Mormon, which he spake concerning faith, hope, and charity;
    for after this manner did he speak unto the people, as he taught them in the synagogue which they had built
    for the place of worship.

### moroni 8:2

before:
    My beloved son, Moroni,
    I rejoice exceedingly that your Lord Jesus Christ hath been mindful of you,
    and hath called you to his ministry, and to his holy work.

after:
    My beloved son, Moroni, I rejoice exceedingly that your Lord Jesus Christ hath been mindful of you,
    and hath called you to his ministry, and to his holy work.

