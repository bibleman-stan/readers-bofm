# The override breaks where the engine opens no seam (2026-12-03)

For atu-nlp-wiki's data request (atu-method, 2026-12-03): every break an override makes where seam_sim finds no candidate seam at all, so the wiki can sort them by the seam type each one needs. Each row: the verse, three words either side of the break, the engine-alone lines (generator without overrides, then seam_sim at default switches), and who set the override (override_provenance.py: batch / gold (a43) / stan = hand-set / stan-rule). Skousen is left out (third-party arrangement); his side is counted only in override-classes-2026-12-03.md.

**40 breaks in 34 verses.**

**Correction (2026-12-03): breaks 4-8 (Jacob 3:3) are withdrawn.** Without its override the generator garbles that verse ("But, But, wo, wo,"), so the engine-alone words differ from the override's and the offsets were misread: 3 of the 5 do not even fall on a token boundary of the engine's text. The numbering is kept, because atu-nlp-wiki's sort (ed0feff) refers to it. The valid list is **35 breaks in 33 verses**. Jacob 3:3's breaks (the inserted clause at 7 and 8) are real override breaks, but the engine alone cannot be compared on them until the generator stops garbling the verse.

### 1. 1nephi 21:9 - `prisoners: Go forth; / to them that` (batch)

engine alone:
    That thou mayest say to the prisoners:
    Go forth; to them that sit in darkness:
    Show yourselves.
    They shall feed in the ways,
    and their pastures shall be in all high places.

### 2. 1nephi 21:25 - `saith the Lord, / even the captives` (batch)

engine alone:
    But thus saith
    the Lord, even the captives of the mighty shall be taken away,
    and the prey of the terrible shall be delivered;
    for I will contend with him that contendeth with thee,
    and I will save thy children.

### 3. 1nephi 3:15 - `said unto them / that: As the` (batch)

engine alone:
    But behold I said unto them that:
    As the Lord liveth,
    and as we live,
    we will not go down unto our father in the wilderness
    until we have accomplished the thing which the Lord hath commanded us.

### 4. jacob 3:3 - `day before God; / for except ye` (batch)

engine alone:
    But, But, wo, wo,
    unto you that are not pure in heart, that are filthy this day before God; for except ye repent
    the land is cursed for your sakes;
    and the Lamanites, which are not filthy like unto you,
    nevertheless they are cursed with a sore cursing,
    shall scourge you
    even unto destruction.

### 5. jacob 3:3 - `except ye repent / the land is` (batch)

engine alone:
    But, But, wo, wo,
    unto you that are not pure in heart, that are filthy this day before God; for except ye repent
    the land is cursed for your sakes;
    and the Lamanites, which are not filthy like unto you,
    nevertheless they are cursed with a sore cursing,
    shall scourge you
    even unto destruction.

### 6. jacob 3:3 - `for your sakes; / and the Lamanites,` (batch)

engine alone:
    But, But, wo, wo,
    unto you that are not pure in heart, that are filthy this day before God; for except ye repent
    the land is cursed for your sakes;
    and the Lamanites, which are not filthy like unto you,
    nevertheless they are cursed with a sore cursing,
    shall scourge you
    even unto destruction.

### 7. jacob 3:3 - `like unto you, / nevertheless they are` (batch)

engine alone:
    But, But, wo, wo,
    unto you that are not pure in heart, that are filthy this day before God; for except ye repent
    the land is cursed for your sakes;
    and the Lamanites, which are not filthy like unto you,
    nevertheless they are cursed with a sore cursing,
    shall scourge you
    even unto destruction.

### 8. jacob 3:3 - `a sore cursing, / shall scourge you` (batch)

engine alone:
    But, But, wo, wo,
    unto you that are not pure in heart, that are filthy this day before God; for except ye repent
    the land is cursed for your sakes;
    and the Lamanites, which are not filthy like unto you,
    nevertheless they are cursed with a sore cursing,
    shall scourge you
    even unto destruction.

### 9. alma 63:4 - `and their children, / departed out of` (batch)

engine alone:
    And it came to pass that in the thirty and seventh year of the reign of the judges, there was a large company of men,
    even to the amount of five thousand
    and four hundred men, with their wives and their children, departed out of the land of Zarahemla into the land which was northward.

### 10. alma 42:2 - `thing unto thee. / For behold, after` (batch)

engine alone:
    Now behold, my son,
    I will explain this thing unto thee. For behold, after the Lord God sent our first parents forth from the garden of Eden,
    to till the ground,
    from whence
    they were taken--
    yea, he drew out the man,
    and he placed at the east end of the garden of Eden, cherubim,
    and a flaming sword which turned every way, to keep the tree of life--

### 11. alma 17:25 - `said unto him: / Nay, but I` (batch)

engine alone:
    But Ammon said unto him: Nay,
    but I will be thy servant.
    Therefore Ammon became a servant to king Lamoni.
    And it came to pass that he was set among other servants to watch the flocks of Lamoni, according to the custom of the Lamanites.

### 12. alma 32:13 - `blessed are ye; / for a man` (gold)

engine alone:
    And now, because ye are compelled to be humble blessed are
    ye; for a man sometimes,
    if he is compelled to be humble,
    seeketh repentance; and now surely, whosoever repenteth shall find mercy;
    and he that findeth mercy
    and endureth to the end the same shall be saved.

### 13. alma 32:41 - `the fruit thereof, / it shall take` (gold)

engine alone:
    But if ye will nourish the word,
    yea, nourish the tree
    as it beginneth to grow, by your faith with great diligence,
    and with patience, looking forward to the fruit thereof, it shall take root;
    and behold it shall be a tree springing up unto everlasting life.

### 14. alma 12:15 - `judgments are just; / that he is` (stan)

engine alone:
    But this cannot be; we must come forth
    and stand before him in his glory,
    and in his power, and in his might, majesty, and dominion,
    and acknowledge to our everlasting shame that all his judgments are
    just; that he is just in all his works,
    and that he is merciful unto the children of men,
    and that he has all power to save every man that believeth on his name
    and bringeth forth fruit meet for repentance.

### 15. alma 30:40 - `Christ cometh not? / I say unto` (batch)

engine alone:
    And now what evidence have ye that there is no God,
    or that Christ cometh not? I say unto you that ye have none, save it be your word only.

### 16. alma 61:7 - `come unto us, / insomuch that those` (batch)

engine alone:
    And they have come unto us, insomuch
    that those who have risen up in rebellion against us are set at defiance,
    yea, insomuch that they do fear us
    and durst not come out against us to battle.

### 17. alma 34:34 - `to my God. / Nay, ye cannot` (batch)

engine alone:
    Ye cannot say, when ye are brought to that awful crisis, that I will repent, that I will return to my God. Nay,
    ye cannot say this; for that same spirit which doth possess your bodies
    at the time that ye go out of this life, that same spirit will have power to possess your body in that eternal world.

### 18. alma 11:39 - `in them are; / he is the` (batch)

engine alone:
    And Amulek said unto him:
    Yea, he is the very Eternal Father of heaven and of earth,
    and all things which in them are; he is the beginning and the end, the first and the last;

### 19. alma 12:21 - `which saith that / God placed cherubim` (stan)

engine alone:
    What does the scripture mean,
    which saith that God placed cherubim
    and a flaming sword on the east of the garden of Eden,
    lest our first parents should enter and partake of the fruit of the tree of life, and live forever?
    And thus we see that there was no possible chance that they should live forever.

### 20. helaman 12:2 - `kind and art; / sparing their lives,` (batch)

engine alone:
    Yea, and we may see at the very time when he doth prosper his people,
    yea, in the increase of their fields,
    their flocks and their herds, and in gold, and in silver,
    and in all manner of precious things of every kind
    and art; sparing their lives,
    and delivering them out of the hands of their enemies;
    softening the hearts of their enemies that they should not declare wars against them;
    yea, and in fine, doing all things for the welfare and happiness of his people;
    yea, then is the time that they do harden their hearts,
    and do forget the Lord their God,
    and do trample under their feet the Holy One--
    yea, and this because of their ease, and their exceedingly great prosperity.

### 21. helaman 5:17 - `with great power, / insomuch that they` (batch)

engine alone:
    And it came to pass that they did preach with great power, insomuch that they did confound many of those dissenters who had gone over from the Nephites, insomuch that they came forth
    and did confess their sins
    and were baptized unto repentance,
    and immediately returned to the Nephites
    to endeavor to repair unto them the wrongs which they had done.

### 22. helaman 5:17 - `from the Nephites, / insomuch that they` (batch)

engine alone:
    And it came to pass that they did preach with great power, insomuch that they did confound many of those dissenters who had gone over from the Nephites, insomuch that they came forth
    and did confess their sins
    and were baptized unto repentance,
    and immediately returned to the Nephites
    to endeavor to repair unto them the wrongs which they had done.

### 23. 3nephi 12:1 - `had been called, / (now the number` (batch)

engine alone:
    And it came to pass that when Jesus had spoken these words unto Nephi,
    and to those who had been called, (now the number of them who had been called, and received power and authority
    to baptize, was twelve) and behold, he stretched forth his hand unto the multitude,
    and cried unto them, saying:
    Blessed are ye
    if ye shall give heed unto the words of these twelve whom I have chosen from among you to minister unto you,
    and to be your servants;
    and unto them I have given power that they may baptize you with water;
    and after that ye are baptized with water, behold, I will baptize you with fire
    and with the Holy Ghost;
    therefore blessed are ye
    if ye shall believe in me and be baptized,
    after that ye have seen me and know that I am.

### 24. 3nephi 12:1 - `baptize, was twelve) / and behold, he` (batch)

engine alone:
    And it came to pass that when Jesus had spoken these words unto Nephi,
    and to those who had been called, (now the number of them who had been called, and received power and authority
    to baptize, was twelve) and behold, he stretched forth his hand unto the multitude,
    and cried unto them, saying:
    Blessed are ye
    if ye shall give heed unto the words of these twelve whom I have chosen from among you to minister unto you,
    and to be your servants;
    and unto them I have given power that they may baptize you with water;
    and after that ye are baptized with water, behold, I will baptize you with fire
    and with the Holy Ghost;
    therefore blessed are ye
    if ye shall believe in me and be baptized,
    after that ye have seen me and know that I am.

### 25. 3nephi 22:14 - `and from terror / for it shall` (batch)

engine alone:
    In righteousness shalt thou be established;
    thou shalt be far from oppression
    for thou shalt not fear, and from terror for it shall not come near thee.

### 26. 3nephi 24:18 - `and the wicked, / between him that` (batch)

engine alone:
    Then shall ye return and discern between the righteous and the wicked, between him that serveth God
    and him that serveth him not.

### 27. 3nephi 3:25 - `in one body, / and they did` (batch)

engine alone:
    And they did fortify themselves against their enemies;
    and they did dwell in one land,
    and in one body, and they did fear the words which had been spoken by Lachoneus, insomuch that they did repent of all their sins;
    and they did put up their prayers unto the Lord their God,
    that he would deliver them in the time that their enemies should come down against them to battle.

### 28. ether 10:1 - `descendant of Heth-- / for Heth had` (batch)

engine alone:
    And it came to pass that Shez, who was a descendant of Heth--for Heth had perished by the famine,
    and all his household save it were Shez--
    wherefore, Shez began to build up again a broken people.

### 29. moroni 10:8 - `the same God. / And there are` (batch)

engine alone:
    And again, I exhort you,
    my brethren, that ye deny not the gifts of God,
    for they are many;
    and they come from the same God. And there are different ways that these gifts are administered;
    but it is the same God who worketh all in all;
    and they are given by the manifestations of the Spirit of God unto men,
    to profit them.

### 30. 2nephi 9:53 - `children of men; / and because of` (stan-rule)

engine alone:
    And behold how great the covenants of the Lord,
    and how great his condescensions unto the children of men; and because of his greatness, and his grace and mercy,
    he has promised unto us that our seed shall not utterly be destroyed, according to the flesh,
    but that he would preserve them;
    and in future generations they shall become a righteous branch unto the house of Israel.

### 31. 2nephi 28:21 - `in Zion; yea, / Zion prospereth, all` (batch)

engine alone:
    And others will he pacify, and lull them away into carnal security, that they will say:
    All is well in Zion;
    yea, Zion prospereth,
    all is well
    --and thus the devil cheateth their souls,
    and leadeth them away carefully down to hell.

### 32. 2nephi 24:31 - `cry, O city; / thou, whole Palestina,` (batch)

engine alone:
    Howl, O gate; cry, O city; thou, whole Palestina, art dissolved;
    for there shall come from the north a smoke,
    and none shall be alone in his appointed times.

### 33. 2nephi 13:24 - `girdle, a rent; / and instead of` (batch)

engine alone:
    And it shall come to pass,
    instead of sweet smell there shall be stink; and instead of a girdle, a rent; and instead of well set hair, baldness;
    and instead of a stomacher, a girding of sackcloth; burning instead of beauty.

### 34. 2nephi 16:13 - `shall be eaten, / as a teil` (batch)

engine alone:
    But yet there shall be a tenth,
    and they shall return,
    and shall be eaten, as a teil tree, and as an oak whose substance is in them
    when they cast their leaves;
    so the holy seed shall be the substance thereof.

### 35. 2nephi 28:32 - `God of Hosts! / For notwithstanding I` (batch)

engine alone:
    Wo be unto the Gentiles,
    saith the Lord God of Hosts! For notwithstanding I shall lengthen out mine arm unto them from day to day,
    they will deny me;
    nevertheless, I will be merciful unto them,
    saith the Lord God,
    if they will repent and come unto me;
    for mine arm is lengthened out all the day long,
    saith the Lord God of Hosts.

### 36. mosiah 18:8 - `called his people, / and are willing` (stan)

engine alone:
    And it came to pass that he said unto them:
    Behold, here are the waters of Mormon (for thus were they called)
    and now, as ye are desirous to come into the fold of God,
    and to be called his people, and are willing to bear one another's burdens,
    that they may be light;

### 37. mosiah 19:7 - `his soul, saying: / Gideon, spare me,` (batch)

engine alone:
    And now the king cried out in the anguish of his soul,
    saying: Gideon, spare me, for the Lamanites are upon us,
    and they will destroy us;
    yea, they will destroy my people.

### 38. mosiah 28:17 - `the great tower, / at the time` (batch)

engine alone:
    Now after Mosiah had finished translating these records,
    behold, it gave an account of the people who were destroyed, from the time that they were destroyed back
    to the building of the great tower, at the time the Lord confounded the language of the people
    and they were scattered abroad upon the face of all the earth,
    yea, and even from that time back until the creation of Adam.

### 39. jarom 1:9 - `fathers, saying that: / Inasmuch as ye` (batch)

engine alone:
    And thus being prepared to meet the Lamanites,
    they did not prosper against us.
    But the word of the Lord was verified,
    which he spake unto our fathers,
    saying that: Inasmuch
    as ye will keep my commandments
    ye shall prosper in the land.

### 40. omni 1:6 - `fathers, saying that: / Inasmuch as ye` (batch)

engine alone:
    For the Lord would not suffer,
    after he had led them out of the land of Jerusalem
    and kept and preserved them
    from falling into the hands of their enemies,
    yea, he would not suffer that the words should not be verified,
    which he spake unto our fathers,
    saying that: Inasmuch
    as ye will not keep my commandments
    ye shall not prosper in the land.

