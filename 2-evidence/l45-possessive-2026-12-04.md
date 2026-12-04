# l.45 possessive fix alone (SEAM_W84 part poss), 2026-12-04

Framework l.45: "What does not count: … a determiner, a possessive." w48's phrase test and the own-dependent weight read a possessive ("**our** silver") as a dependent of the member's own; the fix stops that, with no weight changed. Measured vs the shipped switches (increment 8), overridden verses excluded:

| band | verses | breaks | Skousen check half | Skousen fit half | lines of 3 words or fewer |
|---|---|---|---|---|---|
| oral | 46 | +9 / -80 | 21 / 12 (63%) | 32 / 13 (71%) | 803 -> 772 |
| silent | 26 | +15 / -33 | 11 / 5 (68%) | 16 / 9 (64%) | 457 -> 453 |

Stan's ANCHORS_SPLIT lines: none lost; STAN_OV and pinned verses unchanged.

## Oral diff (- shipped, + fix)
```
== 1_nephi 3:22
   - and we did gather together our gold,
   - and our silver,
   - and our precious things.
   + and we did gather together our gold, and our silver, and our precious things.
== 1_nephi 4:1
   - then why not mightier than Laban
   - and his fifty,
   + then why not mightier than Laban and his fifty,
== 2_nephi 5:14
   - for I knew their hatred towards me
   - and my children
   - and those who were called my people.
   + for I knew their hatred towards me and my children and those who were called my people.
== 2_nephi 33:14
   - and respect the words of the Jews,
   - and also my words,
   + and respect the words of the Jews, and also my words,
== mosiah 2:5
   - consisting of his wife,
   - and his sons,
   - and his daughters, and their sons,
   - and their daughters, from the eldest down to the youngest,
   + consisting of his wife, and his sons, and his daughters, and their sons, and their daughters, from the eldest down to the youngest,
== mosiah 4:6
   - and his matchless power,
   - and his wisdom, and his patience,
   - and his long-suffering towards the children of men; and also, the atonement
   + and his matchless power, and his wisdom, and his patience,
   + and his long-suffering towards the children of men;
   + and also, the atonement
== mosiah 13:18
   - thou shalt not do any work, thou,
   - nor thy son,
   - nor thy daughter, thy man-servant,
   - nor thy maid-servant,
   - nor thy cattle,
   + thou shalt not do any work, thou, nor thy son, nor thy daughter, thy man-servant,
   + nor thy maid-servant, nor thy cattle,
== mosiah 13:24
   - thou shalt not covet thy neighbor's wife,
   - nor his man-servant,
   - nor his maid-servant,
   - nor his ox, nor his ass,
   + thou shalt not covet thy neighbor's wife, nor his man-servant, nor his maid-servant, nor his ox, nor his ass,
== mosiah 19:15
   - even one half of all they possessed,
   - one half of their gold,
   - and their silver, and all their precious things,
   + even one half of all they possessed, one half of their gold, and their silver,
   + and all their precious things,
== mosiah 23:13
   - yea, even out of the hands of king Noah
   - and his people,
   - and also from the bonds of iniquity,
   + yea, even out of the hands of king Noah and his people, and also from the bonds of iniquity,
== mosiah 25:6
   - And he also read the account of Alma
   - and his brethren,
   + And he also read the account of Alma and his brethren,
== mosiah 25:21
   - every church having their priests
   - and their teachers,
   - and every priest preaching the word
   + every church having their priests and their teachers, and every priest preaching the word
== alma 3:5
   - and also their armor, which was girded about them, and their bows,
   - and their arrows,
   - and their stones, and their slings,
   - and so forth.
   + and also their armor, which was girded about them, and their bows, and their arrows, and their stones, and their slings, and so forth.
== alma 4:6
   - and their fine-twined linen, and because of their many flocks and herds,
   + and their fine-twined linen,
   + and because of their many flocks and herds,
== alma 9:11
   - Yea, and if it had not been for his matchless power,
   - and his mercy,
   - and his long-suffering towards us,
   + Yea, and if it had not been for his matchless power, and his mercy, and his long-suffering towards us,
== alma 15:16
   - he being rejected by those who were once his friends and also by his father
   - and his kindred;
   + he being rejected by those who were once his friends and also by his father and his kindred;
== alma 18:37
   - (for it was unto the king
   - and to his servants)
   - all the journeyings of their fathers in the wilderness,
   + (for it was unto the king and to his servants) all the journeyings of their fathers in the wilderness,
== alma 26:36
   - for this is my life
   - and my light,
   - my joy and my salvation,
   - and my redemption from everlasting wo.
   + for this is my life and my light, my joy and my salvation, and my redemption from everlasting wo.
== alma 28:8
   - their sufferings in the land,
   - their sorrows, and their afflictions,
   + their sufferings in the land, their sorrows, and their afflictions,
== alma 30:28
   - and have brought them to believe, by their traditions
   - and their dreams
   - and their whims and their visions
   + and have brought them to believe, by their traditions and their dreams and their whims and their visions
== alma 32:42
   - And because of your diligence
   - and your faith
   - and your patience with the word in nourishing it, that it may take root in you,
   + And because of your diligence and your faith and your patience with the word in nourishing it,
   + that it may take root in you,
== alma 35:14
   - and they have taken up arms to defend themselves,
   - and their wives, and children, and their lands.
   + and they have taken up arms to defend themselves, and their wives, and children, and their lands.
== alma 37:27
   - And now, my son, I command you that ye retain all their oaths,
   - and their covenants,
   - and their agreements in their secret abominations;
   + And now, my son, I command you that ye retain all their oaths, and their covenants, and their agreements in their secret abominations;
== alma 38:3
   - I say unto you, my son, that I have had great joy in thee already, because of thy faithfulness
   - and thy diligence,
   - and thy patience and thy long-suffering among the people of the Zoramites.
   + I say unto you, my son, that I have had great joy in thee already, because of thy faithfulness and thy diligence, and thy patience
   + and thy long-suffering among the people of the Zoramites.
== alma 42:26
   - And thus cometh about the salvation
   - and the redemption of men,
   - and also their destruction and misery.
   + And thus cometh about the salvation and the redemption of men, and also their destruction and misery.
== alma 43:45
   - but they were fighting for their homes
   - and their liberties,
   - their wives and their children,
   + but they were fighting for their homes and their liberties, their wives and their children,
== alma 43:47
   - to defend themselves,
   - and their families, and their lands, their country, and their rights, and their religion.
   + to defend themselves, and their families, and their lands, their country, and their rights, and their religion.
== alma 44:4
   - and unto our faith,
   - and our religion;
   + and unto our faith, and our religion;
== alma 44:8
   - and delivered up his sword
   - and his cimeter,
   - and his bow into the hands of Moroni,
   + and delivered up his sword and his cimeter, and his bow into the hands of Moroni,
== alma 50:21
   - yea, their murderings,
   - and their plunderings, their idolatry, their whoredoms,
   - and their abominations, which were among themselves, which brought upon them their wars and their destructions.
   + yea, their murderings, and their plunderings, their idolatry, their whoredoms, and their abominations, which were among themselves, which brought upon them their wars
   + and their destructions.
== alma 54:11
   - and his wife
   - and his children, for one prisoner;
   + and his wife and his children, for one prisoner;
== alma 56:28
   - And thus we were prepared with ten thousand men,
   - and provisions for them,
   - and also for their wives and their children.
   + And thus we were prepared with ten thousand men, and provisions for them, and also for their wives and their children.
== alma 58:12
   - and to maintain our lands,
   - and our possessions, and our wives, and our children,
   - and the cause of our liberty.
   + and to maintain our lands, and our possessions, and our wives, and our children, and the cause of our liberty.
== alma 62:35
   - insomuch that he considered that Ammoron, and Amalickiah
   - his brother, had been the cause of this great and lasting war between them
   + insomuch that he considered that Ammoron, and Amalickiah his brother, had been the cause of this great and lasting war between them
== helaman 3:9
   - yea, their cities, and their temples,
   - and their synagogues, and their sanctuaries,
   - and all manner of their buildings.
   + yea, their cities, and their temples, and their synagogues, and their sanctuaries, and all manner of their buildings.
== helaman 6:30
   - and doth hand down their plots,
   - and their oaths, and their covenants,
   - and their plans of awful wickedness, from generation to generation
   + and doth hand down their plots, and their oaths, and their covenants, and their plans of awful wickedness, from generation to generation
== helaman 12:2
   - yea, in the increase of their fields,
   - their flocks and their herds, and in gold, and in silver,
   + yea, in the increase of their fields, their flocks and their herds, and in gold, and in silver,
== helaman 13:23
   - hath the Lord God caused that a curse should come upon the land,
   - and also upon your riches,
   - and this because of your iniquities.
   + hath the Lord God caused that a curse should come upon the land, and also upon your riches, and this because of your iniquities.
== 3_nephi 4:1
   - and to sally forth from the hills, and out of the mountains, and the wilderness,
   - and their strongholds,
   - and their secret places,
   + and to sally forth from the hills, and out of the mountains, and the wilderness, and their strongholds, and their secret places,
== 3_nephi 6:2
   - therefore they did take with them all that they had not devoured, of all their grain of every kind,
   - and their gold, and their silver,
   + therefore they did take with them all that they had not devoured, of all their grain of every kind, and their gold, and their silver,
== 3_nephi 15:24
   - But behold, ye have both heard my voice,
   - and seen me;
   + But behold, ye have both heard my voice, and seen me;
== 3_nephi 17:9
   - all the multitude, with one accord, did go forth with their sick
   - and their afflicted,
   - and their lame,
   - and with their blind, and with their dumb,
   + all the multitude, with one accord, did go forth with their sick and their afflicted, and their lame, and with their blind,
   + and with their dumb,
== mormon 2:12
   - And it came to pass that when I, Mormon, saw their lamentation
   - and their mourning
   - and their sorrow before the Lord,
   + And it came to pass that when I, Mormon, saw their lamentation and their mourning and their sorrow before the Lord,
== ether 5:4
   - and this work, in the which shall be shown forth the power of God
   - and also his word, of which the Father, and the Son,
   - and the Holy Ghost bear record--
   + and this work, in the which shall be shown forth the power of God and also his word,
   + of which the Father, and the Son, and the Holy Ghost bear record--
== ether 8:14
   - And it came to pass that they all sware unto him, by the God of heaven, and also by the heavens, and also by the earth,
   - and by their heads,
   + And it came to pass that they all sware unto him, by the God of heaven, and also by the heavens,
   + and also by the earth, and by their heads,
== ether 14:2
   - and his own life
   - and of his wives and children.
   + and his own life and of his wives and children.
```

## Silent diff
```
== mosiah 2:5
   - consisting of his wife, and his sons, and his daughters, and their sons,
   - and their daughters, from the eldest down to the youngest,
   + consisting of his wife, and his sons, and his daughters, and their sons, and their daughters, from the eldest down to the youngest,
== mosiah 4:6
   - and his matchless power, and his wisdom, and his patience,
   - and his long-suffering towards the children of men; and also, the atonement
   + and his matchless power, and his wisdom, and his patience, and his long-suffering towards the children of men;
   + and also, the atonement
== mosiah 11:3
   - and a fifth part of their fatlings; and also a fifth part of all their grain.
   + and a fifth part of their fatlings;
   + and also a fifth part of all their grain.
== mosiah 13:18
   - But the seventh day, the sabbath of the Lord thy God, thou shalt not do any work, thou,
   - nor thy son, nor thy daughter, thy man-servant,
   + But the seventh day, the sabbath of the Lord thy God,
   + thou shalt not do any work, thou, nor thy son, nor thy daughter, thy man-servant,
== mosiah 13:24
   - thou shalt not covet thy neighbor's wife, nor his man-servant,
   - nor his maid-servant,
   - nor his ox, nor his ass, nor anything that is thy neighbor's.
   + thou shalt not covet thy neighbor's wife, nor his man-servant, nor his maid-servant, nor his ox, nor his ass,
   + nor anything that is thy neighbor's.
== mosiah 19:15
   - even one half of all they possessed,
   - one half of their gold, and their silver, and all their precious things,
   + even one half of all they possessed, one half of their gold, and their silver,
   + and all their precious things,
== alma 3:5
   - and also their armor, which was girded about them, and their bows,
   - and their arrows, and their stones, and their slings,
   - and so forth.
   + and also their armor, which was girded about them, and their bows, and their arrows, and their stones, and their slings, and so forth.
== alma 4:6
   - and their fine-twined linen, and because of their many flocks and herds, and their gold and their silver,
   + and their fine-twined linen,
   + and because of their many flocks and herds, and their gold and their silver,
== alma 9:11
   - Yea, and if it had not been for his matchless power, and his mercy,
   - and his long-suffering towards us,
   + Yea, and if it had not been for his matchless power, and his mercy, and his long-suffering towards us,
== alma 18:37
   - (for it was unto the king and to his servants)
   - all the journeyings of their fathers in the wilderness,
   + (for it was unto the king and to his servants) all the journeyings of their fathers in the wilderness,
== alma 28:8
   - And this is the account of Ammon and his brethren,
   - their journeyings in the land of Nephi, their sufferings in the land,
   - their sorrows, and their afflictions, and their incomprehensible joy,
   + And this is the account of Ammon and his brethren, their journeyings in the land of Nephi,
   + their sufferings in the land, their sorrows, and their afflictions, and their incomprehensible joy,
== alma 32:42
   - And because of your diligence and your faith
   - and your patience with the word in nourishing it, that it may take root in you,
   + And because of your diligence and your faith and your patience with the word in nourishing it, that it may take root in you,
== alma 37:27
   - And now, my son, I command you that ye retain all their oaths, and their covenants,
   - and their agreements in their secret abominations;
   + And now, my son, I command you that ye retain all their oaths, and their covenants, and their agreements in their secret abominations;
== alma 38:3
   - I say unto you, my son, that I have had great joy in thee already, because of thy faithfulness
   - and thy diligence,
   - and thy patience and thy long-suffering among the people of the Zoramites.
   + I say unto you, my son, that I have had great joy in thee already, because of thy faithfulness and thy diligence, and thy patience
   + and thy long-suffering among the people of the Zoramites.
== alma 50:21
   - yea, their murderings,
   - and their plunderings, their idolatry, their whoredoms,
   - and their abominations, which were among themselves, which brought upon them their wars and their destructions.
   + yea, their murderings, and their plunderings, their idolatry, their whoredoms, and their abominations, which were among themselves, which brought upon them their wars
   + and their destructions.
== alma 56:28
   - And thus we were prepared with ten thousand men,
   - and provisions for them, and also for their wives and their children.
   + And thus we were prepared with ten thousand men, and provisions for them, and also for their wives and their children.
== alma 58:12
   - and to maintain our lands, and our possessions, and our wives, and our children,
   - and the cause of our liberty.
   + and to maintain our lands, and our possessions, and our wives, and our children, and the cause of our liberty.
== alma 62:35
   - insomuch that he considered that Ammoron, and Amalickiah
   - his brother, had been the cause of this great and lasting war between them
   + insomuch that he considered that Ammoron, and Amalickiah his brother, had been the cause of this great and lasting war between them
== helaman 6:30
   - and doth hand down their plots, and their oaths, and their covenants,
   - and their plans of awful wickedness, from generation to generation
   + and doth hand down their plots, and their oaths, and their covenants, and their plans of awful wickedness, from generation to generation
== helaman 13:23
   - For this cause hath the Lord God caused that a curse should come upon the land,
   - and also upon your riches,
   - and this because of your iniquities.
   + For this cause
   + hath the Lord God caused that a curse should come upon the land, and also upon your riches, and this because of your iniquities.
== 3_nephi 4:1
   - and to sally forth from the hills, and out of the mountains, and the wilderness, and their strongholds,
   - and their secret places,
   + and to sally forth from the hills, and out of the mountains, and the wilderness, and their strongholds, and their secret places,
== 3_nephi 6:2
   - therefore they did take with them all that they had not devoured, of all their grain of every kind,
   - and their gold, and their silver,
   + therefore they did take with them all that they had not devoured, of all their grain of every kind, and their gold, and their silver,
== 3_nephi 17:9
   - all the multitude, with one accord, did go forth with their sick
   - and their afflicted,
   - and their lame,
   - and with their blind, and with their dumb, and with all them that were afflicted in any manner;
   + all the multitude, with one accord, did go forth with their sick and their afflicted, and their lame, and with their blind,
   + and with their dumb,
   + and with all them that were afflicted in any manner;
== ether 1:41
   - Go to and gather together thy flocks,
   - both male and female, of every kind;
   + Go to and gather together thy flocks, both male and female, of every kind;
== ether 5:4
   - and the testimony of three, and this work, in the which shall be shown forth the power of God
   - and also his word, of which the Father, and the Son,
   - and the Holy Ghost bear record--
   + and the testimony of three,
   + and this work, in the which shall be shown forth the power of God and also his word,
   + of which the Father, and the Son, and the Holy Ghost bear record--
== ether 8:14
   - And it came to pass that they all sware unto him, by the God of heaven, and also by the heavens, and also by the earth,
   - and by their heads, that whoso should vary from the assistance which Akish desired
   + And it came to pass that they all sware unto him, by the God of heaven, and also by the heavens,
   + and also by the earth, and by their heads, that whoso should vary from the assistance which Akish desired
```
