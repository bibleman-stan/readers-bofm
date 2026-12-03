# Purpose infinitives and splits inside fronted frames (for atu-nlp-wiki w57, Mosiah 18:32)

Measured 2026-12-03 on the simulation's current output (read-aloud band, engine f207757 + e3b95fa, pair
rule off). Asked by atu-nlp-wiki after Stan flagged Mosiah 18:32 ("these longer temporal frames really
are kind of irreducible"). No canon change; w57 is Stan's. Script: a scratch script, not kept (logic
quoted below).

## 1. a21 does not see a purpose to-infinitive anywhere, not only inside a relative clause

The simulation's join-default for reason / purpose fires on the openers because, for, lest, insomuch,
and that + may / might (`seam_sim.py`, score: `ow & {"because", "for", "lest", "insomuch"} or ("that" in
ow and aux & {"may", "might", ...})`). A to-infinitive purpose clause ("to hear the word of the Lord") is
never recognised, wherever it sits. Canon already joins it: BOFM-R7 says *"Non-finite infinitival purpose
adjuncts (bare to + VERB) are out of scope and merge with their matrix motion verb."* The simulation has
no detector carrying that, so S-a takes the break.

**288 breaks** in the simulation fall before a to-infinitive adverbial clause; **50** of them inside a
relative clause (Mosiah 18:7 "gathered together at the place of Mormon, / to hear the words of Alma";
Mosiah 7:9 "who came up out of the land of Zarahemla / to inherit this land"; Mosiah 6:1), 238 not. Not
every one is purpose: the parse labels some infinitival complements advcl, so a detector needs a purpose
test (a motion or gathering verb, or no infinitive-taking governor) before it joins.

## 2. Breaks inside a fronted frame

A break is inside a fronted frame when it falls within the words of an obl or advcl that stands before
its verb. Broadly, **477 breaks in 316 verses**:

| the new line opens with | frame | breaks | verses |
|---|---|---|---|
| a coordinator | fronted clause (if / when / after …) | 203 | 145 |
| other | fronted clause | 121 | 104 |
| a participle | fronted clause | 35 | 27 |
| a coordinator | fronted phrase | 30 | 23 |
| other | fronted phrase | 28 | 27 |
| yea / even | fronted clause | 23 | 21 |
| a relative word | fronted clause | 18 | 18 |
| to | fronted clause | 13 | 12 |
| a participle | fronted phrase | 3 | 3 |
| to | fronted phrase | 2 | 2 |
| yea / even | fronted phrase | 1 | 1 |

Most are inside fronted conditions and time clauses with coordinated members ("if ye were righteous /
and were willing to hearken"), which w48 and the series rules lay out; they are not length splits.

**The class Stan names - a fronted time phrase (obl headed by day / days / year / time / commencement …)
- is split in 6 verses, 10 breaks:**

```
1nephi 1:4 | commencement(obl) | t of the first year of the reign of Zedekiah, / king of Judah, (my father, Lehi,
mosiah 18:32 | day(obl) | that they were assembling themselves together / to hear the word of the Lord
alma 30:2 | year(obl) | he days of fasting, and mourning, and prayer, / (and it was in the sixteenth year of the reig
alma 36:16 | days(obl) | And now, for three days / and for three nights was I racked, even with 
3nephi 16:10 | day(obl) | hen the Gentiles shall sin against my gospel, / and shall reject the fulness of my gospel,
3nephi 16:10 | day(obl) | and shall reject the fulness of my gospel, / and shall be lifted up in the pride of their 
3nephi 16:10 | day(obl) |  the pride of their hearts above all nations, / and above all the people of the whole earth,
3nephi 16:10 | day(obl) | and above all the people of the whole earth, / and shall be filled with all manner of lyings
3nephi 16:10 | day(obl) |  of lyings, and of deceits, and of mischiefs, / and all manner of hypocrisy, and murders, and
ether 13:18 | year(obl) |  pass that in the first year that Ether dwelt / in the cavity of a rock, there were many peop
```

## Lists

```
(1) breaks before a to-infinitive adverbial: 288 (50 inside a relative clause, 238 not)
(2) breaks inside a fronted frame (obl / advcl before its verb): 477 in 316 verses

## (1) inside a relative clause
1nephi 10:7 | ning a prophet who should come before the Messiah, / to prepare the way of the Lord--
1nephi 12:2 | to pass that I beheld multitudes gathered together / to battle, one against the other;
1nephi 21:5 | med me from the womb that I should be his servant, / to bring Jacob again to him--though Israel be not 
2nephi 2:29 | giveth the spirit of the devil power to captivate, / to bring you down to hell, that he may reign over 
2nephi 3:9 | Moses, whom I have said I would raise up unto you, / to deliver my people,
jacob 2:9 | strict commandment which I have received from God, / to admonish you according to your crimes, to enlar
enos 1:20 | ecord that the people of Nephi did seek diligently / to restore the Lamanites unto the true faith in Go
mosiah 6:1 | all those who had entered into a covenant with God / to keep his commandments.
mosiah 7:9 | who came up out of the land of Zarahemla / to inherit this land,
mosiah 9:2 |  of us that were spared, to the land of Zarahemla, / to relate that tale to their wives and their child
mosiah 13:30 | ich they were to observe strictly from day to day, / to keep them in remembrance of God and their duty 
mosiah 18:7 | y number gathered together at the place of Mormon, / to hear the words of Alma.
mosiah 18:25 |  apart that they should gather themselves together / to teach the people,
mosiah 18:32 |  day that they were assembling themselves together / to hear the word of the Lord
alma 1:2 |  judgment-seat, there was a man brought before him / to be judged,
alma 3:26 | or whether they were bad, / to reap eternal happiness
alma 6:5 | of the privilege of assembling themselves together / to hear the word of God.
alma 7:15 | and enter into a covenant with him / to keep his commandments,
alma 9:6 |  no more authority than one man among this people, / to declare unto them the truth of such great and m
alma 11:1 | abored to judge those who were brought before them / to be judged.
alma 13:24 | ose of preparing the hearts of the children of men / to receive his word at the time of his coming in h
alma 16:11 | as the scent thereof that the people did not go in / to possess the land of Ammonihah for many years.
alma 19:26 | was a monster, who had been sent from the Nephites / to torment them.
alma 19:27 | e who said that Ammon was sent by the Great Spirit / to afflict them because of their iniquities;
alma 27:4 | as though they were angels sent from God / to save them from everlasting destruction--
alma 27:12 | r up the Lamanites to anger against their brethren / to slay them;
alma 31:1 | their leader, was leading the hearts of the people / to bow down to dumb idols,
alma 31:7 | es of those who went with him among the Zoramites, / to preach unto them the word.
alma 32:5 | of our synagogues which we have labored abundantly / to build with our own hands;
alma 33:22 | resurrection, that all men shall stand before him, / to be judged at the last and judgment day, accordi
alma 52:19 | do to cause the Lamanites to come out against them / to battle; or that they might by some means flatte
alma 53:16 | nant that they would not take their weapons of war / to defend themselves against their enemies;
alma 53:18 | and took their weapons of war / to defend their country.
alma 57:4 |  their other cities, which they had possession of, / to fortify them;
helaman 2:4 | ingly expert in many words, and also in his craft, / to carry on the secret work of murder and of robbe
helaman 3:3 | and went forth unto the land northward / to inherit the land.
helaman 5:11 | And he hath power given unto him from the Father / to redeem them from their sins because of repentan
helaman 5:26 | shown unto you that ye cannot lay your hands on us / to slay us.
helaman 6:29 |  same being who put it into the heart of Gadianton / to still carry on the work of darkness, and of sec
helaman 16:3 | his words, insomuch that they went away unto Nephi / to be baptized.
3nephi 1:22 | o be lyings sent forth among the people, by Satan, / to harden their hearts,
3nephi 1:29 | and their flattering words, / to join those Gadianton robbers.
3nephi 3:22 | inted that they should gather themselves together, / to defend themselves against their enemies.
3nephi 6:28 |  covenant was given and administered by the devil, / to combine against all righteousness.
3nephi 12:1 |  had been called, and received power and authority / to baptize, was twelve)
3nephi 26:4 | nd all nations and tongues shall stand before God, / to be judged of their works,
mormon 3:4 |  me to know that they were preparing to come again / to battle against us.
mormon 5:4 | into the country which lay before us, / to destroy the inhabitants of our land.
ether 3:14 |  who was prepared from the foundation of the world / to redeem my people.
ether 14:22 | n, and children strewed upon the face of the land, / to become a prey to the worms of the flesh.

## (1) not inside a relative clause
1nephi 2:11 | and had led them out of the land of Jerusalem, / to leave the land of their inheritance, and their 
1nephi 5:6 | yed in the wilderness up to the land of Jerusalem, / to obtain the record of the Jews.
1nephi 11:11 | And I said unto him: / To know the interpretation thereof
1nephi 11:28 | and the multitudes were gathered together / to hear him;
1nephi 11:34 | des of the earth, that they were gathered together / to fight against the apostles of the Lamb; for thu
1nephi 11:35 |  behold the house of Israel hath gathered together / to fight against the twelve apostles of the Lamb.
1nephi 13:17 |  together upon the waters, and upon the land also, / to battle against them.
1nephi 14:13 |  the earth, among all the nations of the Gentiles, / to fight against the Lamb of God.
1nephi 15:33 | erefore, they must be brought to stand before God, / to be judged of their works;
1nephi 16:18 | And it came to pass that as I, Nephi, went forth / to slay food,
1nephi 17:48 | and as they came forth / to lay their hands upon me
1nephi 19:10 | as a man, into the hands of wicked men, / to be lifted up, according to the words of Zenock,
1nephi 19:12 | by the Spirit of God, / to exclaim: The God of nature suffers.
1nephi 21:8 | give thee my servant for a covenant of the people, / to establish the earth, to cause to inherit the de
2nephi 2:7 | Behold, he offereth himself a sacrifice for sin, / to answer the ends of the law, unto all those who 
2nephi 2:10 | wherefore, they stand in the presence of him, / to be judged of him according to the truth and hol
2nephi 2:10 | osition to that of the happiness which is affixed, / to answer the ends of the atonement--
2nephi 2:26 | knowing good from evil; / to act for themselves
2nephi 5:3 | or it belongs unto us, who are the elder brethren, / to rule over this people.
2nephi 5:21 | the Lord God did cause a skin of blackness / to come upon them.
2nephi 5:31 | Wherefore, I, Nephi, / to be obedient to the commandments of the Lord,
2nephi 9:4 | or I know that ye have searched much, many of you, / to know of things to come;
2nephi 9:7 | and to crumble to its mother earth, / to rise no more.
2nephi 9:9 | and we become devils, angels to a devil, / to be shut out from the presence of our God,
2nephi 17:3 | Go forth now / to meet Ahaz, thou and Shearjashub thy son,
2nephi 23:5 | and the weapons of his indignation, / to destroy the whole land.
2nephi 23:9 | and fierce anger, / to lay the land desolate;
2nephi 24:9 | Hell from beneath is moved for thee / to meet thee at thy coming;
2nephi 25:23 | For we labor diligently to write, / to persuade our children, and also our brethren,
2nephi 30:8 |  among all nations, kindreds, tongues, and people, / to bring about the restoration of his people upon 
2nephi 31:5 | ng holy, should have need to be baptized by water, / to fulfil all righteousness, O then,
jacob 1:8 | e could persuade all men not to rebel against God, / to provoke him to anger,
jacob 1:8 | wherefore, I, Jacob, take it upon me / to fulfil the commandment of my brother Nephi.
jacob 2:8 | And it supposeth me that they have come up hither / to hear the pleasing word of God,
jacob 3:11 | f hell that ye may not become angels to the devil, / to be cast into that lake of fire and brimstone wh
jacob 4:3 | and we labor diligently / to engraven these words upon plates,
jacob 5:46 | and these I had hoped to preserve, / to have laid up fruit thereof against the season, 
jacob 7:24 | And they sought by the power of their arms / to destroy us continually.
words-of-mormon 1:7 | wherefore, he worketh in me / to do according to his will.
words-of-mormon 1:13 |  the Lamanites came down out of the land of Nephi, / to battle against his people.
mosiah 1:17 | hey were smitten with famine and sore afflictions, / to stir them up in remembrance of their duty.
mosiah 1:18 | hat thereby they might gather themselves together, / to go up to the temple to hear the words which his
mosiah 2:9 | for I have not commanded you to come up hither / to trifle with the words which I shall speak,
mosiah 2:11 | ve been kept and preserved by his matchless power, / to serve you with all the might, mind and strength
mosiah 3:13 | t his holy prophets among all the children of men, / to declare these things to every kindred, nation, 
mosiah 5:5 |  are willing to enter into a covenant with our God / to do his will,
mosiah 7:2 |  strong men might go up to the land of Lehi-Nephi, / to inquire concerning their brethren.
mosiah 7:13 | and have come up out of the land of Zarahemla / to inquire concerning our brethren, whom Zeniff br
mosiah 9:10 |  was the cunning and the craftiness of king Laman, / to bring my people into bondage,
mosiah 9:17 | Yea, in the strength of the Lord did we go forth / to battle against the Lamanites;
mosiah 10:9 | should gather themselves together / to go to battle against the Lamanites;
mosiah 11:6 |  his people; thus did the people labor exceedingly / to support iniquity.
mosiah 11:29 | and they sought from that time forward / to take him.
mosiah 16:10 | d shall be brought to stand before the bar of God, / to be judged of him according to their works wheth
mosiah 18:6 |  to pass that as many as believed him went thither / to hear his words.
mosiah 19:18 | that Gideon sent men into the wilderness secretly, / to search for the king and those that were with hi
mosiah 20:7 | and they went up to the land of Nephi / to destroy the people of Limhi.
mosiah 20:24 | Let us go forth / to meet my people, without arms;
mosiah 21:7 | and went forth against the Lamanites / to drive them out of their land.
mosiah 21:11 | s did stir up the remainder of the people of Limhi / to anger against the Lamanites;
mosiah 21:31 | ey themselves had entered into a covenant with God / to serve him
mosiah 21:32 | and also many of his people, / to serve him
mosiah 23:2 | at the people of king Noah could not overtake them / to destroy them.
mosiah 23:33 | who were the daughters of the Lamanites, / to plead with their brethren, that they should not
mosiah 24:11 | and he put guards over them / to watch them,
mosiah 27:33 | xhorting them with long-suffering and much travail / to keep the commandments of God.
mosiah 28:6 | f he should let his sons go up among the Lamanites / to preach the word.
mosiah 29:14 | ll the power and faculties which I have possessed, / to teach you the commandments of God,
mosiah 29:16 |  not expedient that ye should have a king or kings / to rule over you.
mosiah 29:39 | heir voices concerning who should be their judges, / to judge them according to the law which had been 
alma 1:7 | And it came to pass as he was going, / to preach to those who believed on his word,
alma 1:10 | and was brought before Alma, / to be judged according to the crimes which he had 
alma 2:6 | And thus they did assemble themselves together / to cast in their voices concerning the matter;
alma 2:27 | s it were, as the sands of the sea, came upon them / to destroy them.
alma 4:19 | that he might preach the word of God unto them, / to stir them up in remembrance of their duty,
alma 5:3 |  Alma, having been consecrated by my father, Alma, / to be a high priest over the church of God,
alma 5:3 | he having power and authority from God / to do these things,
alma 5:15 | uption raised in incorruption, to stand before God / to be judged according to the deeds which have bee
alma 6:1 | laying on his hands according to the order of God, / to preside and watch over the church.
alma 8:1 | yea, he returned to his own house at Zarahemla / to rest himself from the labors which he had perfo
alma 8:30 | and also Amulek, among the people, / to declare the words of God unto them;
alma 9:7 | And they stood forth / to lay their hands on me;
alma 10:17 | for ye are laying traps and snares / to catch the holy ones of God.
alma 10:25 | urselves unto him that he may have power over you, / to blind your eyes,
alma 12:8 | and are brought to stand before God / to be judged according to their works?
alma 12:12 | and being brought before the bar of God, / to be judged according to our works.
alma 12:14 | if we could command the rocks and the mountains / to fall upon us
alma 12:14 | to fall upon us / to hide us from his presence.
alma 13:1 |  holy order, which was after the order of his Son, / to teach these things unto the people.
alma 16:15 | d also many more who had been chosen for the work, / to preach the word throughout all the land.
alma 16:16 | id pour out his Spirit on all the face of the land / to prepare the minds of the children of men,
alma 17:2 | therefore Alma did rejoice exceedingly / to see his brethren;
alma 17:4 | r words many were brought before the altar of God, / to call on his name and confess their sins before 
alma 17:8 | erness with their numbers which they had selected, / to go up to the land of Nephi,
alma 17:8 | to go up to the land of Nephi, / to preach the word of God unto the Lamanites.
alma 17:9 | Lord would grant unto them a portion of his Spirit / to go with them,
alma 17:12 |  them, took courage to go forth unto the Lamanites / to declare unto them the word of God.
alma 18:7 | of these Lamanites to stand by the waters of Sebus / to scatter the flocks of the people, that thereby 
alma 19:7 | Therefore, he went in / to see the king
alma 19:22 | d went forth that he might let it fall upon Ammon, / to slay him;
alma 21:5 | ore, as Aaron entered into one of their synagogues / to preach unto the people,
alma 21:6 | and we do assemble ourselves together / to worship God.
alma 21:15 | And they went forth again / to declare the word,
alma 22:4 | he has gone to the land of Ishmael, / to teach the people of Lamoni.
alma 22:7 | uaries, that they may assemble themselves together / to worship him.
alma 23:2 | them, that they should not lay their hands on them / to bind them,
alma 23:4 |  teachers throughout the land among the Lamanites, / to preach and to teach the word of God among them;
alma 24:5 |  up with him saw the preparations of the Lamanites / to destroy their brethren,
alma 24:7 | the Nephites, unto us / to preach unto us,
alma 24:8 | t God that he has given us a portion of his Spirit / to soften our hearts,
alma 25:13 | and many of them came over / to dwell in the land of Ishmael and the land of Ne
alma 26:3 |  we have been made instruments in the hands of God / to bring about this great work.
alma 26:23 | we go up to the land of Nephi, / to preach unto our brethren, the Lamanites,
alma 27:24 | hat they will give us a portion of their substance / to assist us that we may maintain our armies.
alma 27:29 | before they would take the sword or cimeter / to smite them.
alma 29:8 |  unto all nations, of their own nation and tongue, / to teach his word,
alma 30:18 | yea, leading away many women, and also men, / to commit whoredoms--telling them that when a man 
alma 30:19 | ow this man went over to the land of Jershon also, / to preach these things among the people of Ammon, 
alma 30:23 | to usurp power and authority over them, / to keep them in ignorance, that they may not lift 
alma 31:10 | would they observe the performances of the church, / to continue in prayer and supplication to God dail
alma 31:22 | and that their hearts were not stolen away / to believe in things to come, which they knew noth
alma 34:3 | and he hath spoken somewhat unto you / to prepare your minds;
alma 34:7 | and also he has appealed unto Moses, / to prove that these things are true.
alma 34:8 |  that Christ shall come among the children of men, / to take upon him the transgressions of his people,
alma 34:15 | this being the intent of this last sacrifice, / to bring about the bowels of mercy, which overpowe
alma 36:15 | not be brought to stand in the presence of my God, / to be judged of my deeds.
alma 36:17 | a Son of God, / to atone for the sins of the world.
alma 39:10 | And I command you to take it upon you / to counsel with your elder brothers in your undert
alma 39:16 | that they may prepare the minds of their children / to hear the word at the time of his coming.
alma 42:15 | ore God himself atoneth for the sins of the world, / to bring about the plan of mercy,
alma 42:15 | to bring about the plan of mercy, / to appease the demands of justice, that God might 
alma 43:13 | to the Nephites a large portion of their substance / to support their armies;
alma 43:26 | rter of the land should gather themselves together / to battle against the Lamanites,
alma 43:26 | to battle against the Lamanites, / to defend their lands and their country, their rig
alma 43:47 | e were the Nephites contending with the Lamanites, / to defend themselves,
alma 44:16 | id stir up the remainder of his soldiers to anger, / to contend more powerfully against the Nephites.
alma 45:22 | Therefore, Helaman and his brethren went forth / to establish the church again in all the land,
alma 46:31 | nd marched out with his tents into the wilderness, / to cut off the course of Amalickiah in the wildern
alma 46:34 | rding to his will with the armies of the Nephites, / to establish and to exercise authority over them.
alma 47:1 | that they should gather themselves together again / to go to battle against the Nephites.
alma 47:22 | malickiah caused that his servants should go forth / to meet the king.
alma 47:33 | esired him that he should bring witnesses with him / to testify concerning the death of the king.
alma 48:8 | throwing up banks of earth round about / to enclose his armies,
alma 48:8 | and also building walls of stone / to encircle them about, round about their cities a
alma 49:2 | and they had cast up dirt round about / to shield them from the arrows and the stones of t
alma 49:8 | Now they were prepared for the Lamanites, / to battle after the manner of the instructions of 
alma 49:20 | strongest men, with their swords and their slings, / to smite down all who should attempt to come into 
alma 49:21 | and began to contend with the Nephites, / to get into their place of security;
alma 49:25 | e to pass that they returned to the land of Nephi, / to inform their king, Amalickiah, who was a Nephit
alma 50:33 |  with their camp, to head the people of Morianton, / to stop their flight into the land northward.
alma 51:6 | mong them, for the freemen had sworn or covenanted / to maintain their rights and the privileges of the
alma 51:18 | nsomuch that as they did lift their weapons of war / to fight against the men of Moroni
alma 52:7 | until Moroni had sent a large number of men / to strengthen his army.
alma 52:17 | and returned again to the city Bountiful, / to wait for the coming of Moroni, that he might re
alma 53:1 | and Moroni placed men over them / to guard them
alma 56:5 | and we have come forth / to defend our country.
alma 56:9 | these two thousand young men to the city of Judea, / to assist Antipus,
alma 56:22 | t came to pass that we kept spies out round about, / to watch the movements of the Lamanites, that they
alma 56:22 | s, that they might not pass us by night nor by day / to make an attack upon our other cities which were
alma 56:23 | efore we were desirous, if they should pass by us, / to fall upon them in their rear,
alma 56:57 | that we could guard them / to keep them from the armies of the Lamanites,
alma 57:16 | and gave them charge over our prisoners / to go down to the land of Zarahemla.
alma 58:4 | s did send an embassy to the governor of our land, / to acquaint him concerning the affairs of our peop
alma 58:8 | d this is all the assistance which we did receive, / to defend ourselves and our country
alma 58:22 | save a few guards only, / to be led away into the wilderness.
alma 59:3 | g that he should cause men to be gathered together / to strengthen Helaman, or the armies of Helaman,
alma 60:25 | behold I will leave a part of my freemen / to maintain this part of our land,
alma 62:12 | y of six thousand men should be sent unto Helaman, / to assist him in preserving that part of the land.
alma 62:20 | and came upon the top of the wall / to spy out in what part of the city the Lamanites 
alma 62:21 |  should prepare in haste strong cords and ladders, / to be let down from the top of the wall into the i
alma 62:44 | and Helaman did take upon him again / to preach unto the people the word of God;
alma 63:2 | and he did observe to do good continually, / to keep the commandments of the Lord his God;
helaman 1:13 | s appointed, according to the voice of the people, / to be a chief judge
helaman 1:17 | at they should march down to the land of Zarahemla / to battle against the Nephites.
helaman 1:18 | nites durst not come into the heart of their lands / to attack that great city Zarahemla.
helaman 5:4 | and took it upon him / to preach the word of God all the remainder of his
helaman 5:14 | keeping the commandments of God, / to teach the word of God among all the people of N
helaman 5:17 | and immediately returned to the Nephites / to endeavor to repair unto them the wrongs which t
helaman 6:5 | ing down many of them into the depths of humility, / to be the humble followers of God and the Lamb.
helaman 6:6 |  also Nephi and Lehi went into the land northward, / to preach unto the people.
helaman 6:8 | s they did have free intercourse one with another, / to buy and to sell,
helaman 6:13 | oth, of fine-twined linen and cloth of every kind, / to clothe their nakedness.
helaman 6:20 | and they did use every means in their power / to destroy them off the face of the earth.
helaman 6:28 | being who put it into the hearts of the people / to build a tower sufficiently high that they might
helaman 7:7 | then were his people easy to be entreated, firm / to keep the commandments of God,
helaman 9:10 | morrow the people did assemble themselves together / to mourn and to fast,
helaman 9:13 | and behold the judges inquired of them / to know concerning the matter,
helaman 11:4 |  O Lord, rather let there be a famine in the land, / to stir them up in remembrance of the Lord their G
helaman 13:1 | while the Lamanites did observe strictly / to keep the commandments of God, according to the 
helaman 14:15 | ehooveth him and becometh expedient that he dieth, / to bring to pass the resurrection of the dead,
helaman 16:7 | And as they went forth / to lay their hands on him,
helaman 16:20 | which has been handed down unto us by our fathers, / to cause us that we should believe in some great a
3nephi 1:13 | be given, and on the morrow come I into the world, / to show unto the world that I will fulfil all that
3nephi 1:14 | Behold, I come unto my own, / to fulfil all things which I have made known unto 
3nephi 2:2 |  was wrought by men and by the power of the devil, / to lead away
3nephi 2:12 | of their lives and their women and their children, / to take up arms against those Gadianton robbers,
3nephi 3:14 | e Nephites, should be placed as guards round about / to watch them,
3nephi 3:17 | hief captains over all the armies of the Nephites, / to command them at the time that the robbers shoul
3nephi 4:18 | ble for the robbers to lay siege sufficiently long / to have any effect upon the Nephites, because of t
3nephi 6:15 | ad great power, unto the stirring up of the people / to do all manner of iniquity,
3nephi 6:16 |  thus Satan did lead away the hearts of the people / to do all manner of iniquity;
3nephi 6:26 | t they were taken and brought up before the judge, / to be judged of the crime which they had done, acc
3nephi 6:30 | and they did covenant one with another / to destroy the governor,
3nephi 9:7 | ers have I caused to come up in the stead thereof, / to hide their wickedness and abominations from bef
3nephi 9:8 | ereof have I buried up in the depths of the earth, / to hide their wickedness and abominations from bef
3nephi 11:40 | and the gates of hell stand open / to receive such
3nephi 14:5 | and then shalt thou see clearly / to cast the mote out of thy brother's eye.
3nephi 16:14 |  suffer my people, who are of the house of Israel, / to go through among them,
3nephi 19:24 |  behold, they did still continue, without ceasing, / to pray unto him;
3nephi 21:27 | ng all the dispersed of my people, with the Father / to prepare the way
3nephi 27:14 | even so should men be lifted up by the Father, / to stand before me, to be judged of their works,
3nephi 28:40 | and to be received into the kingdom of the Father / to go no more out,
4nephi 1:26 | nd they began to build up churches unto themselves / to get gain,
4nephi 1:34 | and false prophets / to build up many churches,
mormon 3:7 |  Lamanites did come down to the city of Desolation / to battle against us;
mormon 3:11 | I, Mormon, did utterly refuse from this time forth / to be a commander and a leader of this people,
mormon 6:21 |  ye must stand before the judgment-seat of Christ, / to be judged according to your works;
mormon 7:7 | im to dwell in the presence of God in his kingdom, / to sing ceaseless praises with the choirs above, u
mormon 8:3 | and I even remain alone / to write the sad tale of the destruction of my peo
mormon 8:33 | why have ye built up churches unto yourselves / to get gain?
ether 8:16 | And they were kept up by the power of the devil / to administer these oaths unto the people, to keep
ether 8:16 | eep them in darkness, to help such as sought power / to gain power,
ether 9:26 | th began to embrace the secret plans again of old, / to destroy his father.
ether 10:19 | Wherefore they did go into the land southward, / to hunt food for the people of the land,
ether 10:23 | wherefore, they did cast up mighty heaps of earth / to get ore, of gold, and of silver, and of iron, a
ether 10:33 | and sought again / to destroy the kingdom.
ether 11:21 |  Lord God would send or bring forth another people / to possess the land, by his power, after the manne
ether 12:33 | that thou mightest take it again / to prepare a place for the children of men.
ether 14:28 | and did sound a trumpet unto the armies of Shiz / to invite them forth to battle.
ether 15:17 |  came to pass that on the morrow they did go again / to battle, and great and terrible was that day;
moroni 4:3 | we ask thee in the name of thy Son, Jesus Christ, / to bless and sanctify this bread
moroni 6:4 |  remembered and nourished by the good word of God, / to keep them in the right way, to keep them contin
moroni 6:6 | And they did meet together oft / to partake of bread and wine, in remembrance of th
moroni 7:22 |  sent angels to minister unto the children of men, / to make manifest concerning the coming of Christ;
moroni 7:27 | and hath sat down on the right hand of God, / to claim of the Father his rights of mercy which h
moroni 7:41 | and the power of his resurrection, / to be raised unto life eternal,
moroni 10:8 |  the manifestations of the Spirit of God unto men, / to profit them.
moroni 10:34 | and I am brought forth triumphant through the air, / to meet you before the pleasing bar of the great J

## (2) inside a fronted frame
1nephi 1:4 | commencement(obl) | t of the first year of the reign of Zedekiah, / king of Judah, (my father, Lehi,
1nephi 1:18 | shown(advcl) | o many marvelous things unto my father, Lehi, / yea, concerning the destruction of Jerusalem,
1nephi 3:18 | dwell(advcl) | refore, if my father should dwell in the land / after he hath been commanded to flee out of t
1nephi 4:31 | man(advcl) | And now I, Nephi, / being a man large in stature,
1nephi 4:31 | man(advcl) | being a man large in stature, / and also having received much strength of the
1nephi 4:32 | hearken(advcl) |  him, that if he would hearken unto my words, / as the Lord liveth,
1nephi 4:32 | hearken(advcl) | as the Lord liveth, / and as I live,
1nephi 7:1 | made(advcl) | at ye might know, that after my father, Lehi, / had made an end of prophesying concerning his
1nephi 7:17 | faith(obl) |  to pass that I prayed unto the Lord, saying: / O Lord, according to my faith which is in the
1nephi 8:36 | things(obl) | he said unto us, / because of these things which he saw in a vis
1nephi 8:38 | preached(advcl) | And after he had preached unto them, / and also prophesied unto them of many things,
1nephi 10:3 | destroyed(advcl) | be destroyed, even that great city Jerusalem, / and many be carried away captive into Babylon
1nephi 10:3 | destroyed(advcl) | nd many be carried away captive into Babylon, / according to the own due time of the Lord,
1nephi 10:11 | slain(advcl) | And after they had slain the Messiah, / who should come,
1nephi 10:11 | slain(advcl) | who should come, / and after he had been slain
1nephi 12:19 | pride(obl) | and because of the pride of my seed, / and the temptations of the devil, I beheld th
1nephi 13:35 | destroyed(advcl) |  shall be destroyed, and dwindle in unbelief, / and also the seed of thy brethren,
1nephi 14:17 | cometh(advcl) | ay cometh that the wrath of God is poured out / upon the mother of harlots, which is the grea
1nephi 15:11 | harden(advcl) | ath said?--If ye will not harden your hearts, / and ask me in faith,
1nephi 15:11 | harden(advcl) | and ask me in faith, / believing that ye shall receive, with diligen
1nephi 15:13 | dwindled(advcl) | hen our seed shall have dwindled in unbelief, / yea, for the space of many years, and many ge
1nephi 16:3 | righteous(advcl) | if ye were righteous / and were willing to hearken to the truth,
1nephi 16:3 | righteous(advcl) | and were willing to hearken to the truth, / and give heed unto it, that ye might walk upr
1nephi 17:3 | keep(advcl) | the commandments of God he doth nourish them, / and strengthen them,
1nephi 17:3 | keep(advcl) | and strengthen them, / and provide means
1nephi 17:3 | keep(advcl) | and provide means / whereby they can accomplish the thing which h
1nephi 17:7 | land(advcl) | And it came to pass that after I, Nephi, / had been in the land of Bountiful for the spa
1nephi 17:30 | led(advcl) | eemer, going before them, leading them by day / and giving light unto them by night,
1nephi 17:30 | led(advcl) | and giving light unto them by night, / and doing all things for them which were expe
1nephi 17:41 | simpleness(obl) | and because of the simpleness of the way, / or the easiness of it, there were many who pe
1nephi 17:48 | came(advcl) | and as they came forth / to lay their hands upon me
1nephi 17:51 | has(advcl) | And now, if the Lord has such great power, / and has wrought so many miracles among the ch
1nephi 18:4 | finished(advcl) | e to pass that after I had finished the ship, / according to the word of the Lord,
1nephi 18:6 | prepared(advcl) | after we had prepared all things, much fruits / and meat from the wilderness, and honey in ab
1nephi 18:18 | grief(obl) | Because of their grief and much sorrow, / and the iniquity of my brethren, they were br
1nephi 19:23 | persuade(advcl) | hem which were written in the books of Moses; / but that I might more fully persuade them to 
1nephi 19:23 | read(advcl) | de them to believe in the Lord their Redeemer / I did read unto them that which was written b
1nephi 21:20 | lost(advcl) | The children whom thou shalt have, / after thou hast lost the first,
1nephi 22:1 | read(advcl) | And now it came to pass that after I, Nephi, / had read these things which were engraven upo
1nephi 22:31 | obedient(advcl) |  if ye shall be obedient to the commandments, / and endure to the end,
2nephi 1:1 | made(advcl) | And now it came to pass that after I, Nephi, / had made an end of teaching my brethren,
2nephi 1:10 | cometh(advcl) | e cometh that they shall dwindle in unbelief, / after they have received so great blessings f
2nephi 1:10 | cometh(advcl) |  so great blessings from the hand of the Lord / --having a knowledge of the creation of the e
2nephi 1:10 | cometh(advcl) | ge of the creation of the earth, and all men, / knowing the great and marvelous works of the 
2nephi 1:10 | cometh(advcl) | s of the Lord from the creation of the world; / having power given them to do all things by f
2nephi 1:10 | cometh(advcl) | g power given them to do all things by faith; / having all the commandments from the beginnin
2nephi 1:10 | cometh(advcl) | ving all the commandments from the beginning, / and having been brought by his infinite goodn
2nephi 1:24 | him(advcl) | n bringing us forth into the land of promise; / for were it not for him,
2nephi 2:13 | say(advcl) | And if ye shall say there is no law, / ye shall also say there is no sin.
2nephi 2:13 | say(advcl) | ye shall also say there is no sin. / If ye shall say there is no sin,
2nephi 2:13 | say(advcl) | If ye shall say there is no sin, / ye shall also say there is no righteousness.
2nephi 2:13 | say(advcl) | ye shall also say there is no righteousness. / And if there be no righteousness there be no 
2nephi 2:13 | say(advcl) | re be no righteousness there be no happiness. / And if there be no righteousness nor happines
2nephi 2:13 | say(advcl) |  happiness there be no punishment nor misery. / And if these things are not there is no God.
2nephi 2:13 | say(advcl) | And if these things are not there is no God. / And if there is no God
2nephi 2:13 | say(advcl) | And if there is no God / we are not,
2nephi 2:13 | say(advcl) | we are not, / neither the earth;
2nephi 2:13 | say(advcl) | neither the earth; / for there could have been no creation of thin
2nephi 2:13 | say(advcl) |  there could have been no creation of things, / neither to act
2nephi 2:13 | say(advcl) | neither to act / nor to be acted upon;
2nephi 2:13 | say(advcl) | nor to be acted upon; / wherefore, all things must have vanished away
2nephi 2:15 | created(advcl) | after he had created our first parents, / and the beasts of the field
2nephi 2:15 | created(advcl) | and the beasts of the field / and the fowls of the air,
2nephi 2:15 | created(advcl) | and the fowls of the air, / and in fine, all things which are created,
2nephi 2:18 | fallen(advcl) | And because he had fallen from heaven, / and had become miserable forever,
2nephi 2:26 | act(advcl) | to act for themselves / and not to be acted upon,
2nephi 3:15 | thing(obl) | which the Lord shall bring forth by his hand, / by the power of the Lord shall bring my peopl
2nephi 4:14 | death(obl) | en many things unto them, and also my father, / before his death; many of which sayings are w
2nephi 4:26 | visited(advcl) | O then, if I have seen so great things, / if the Lord in his condescension unto the chi
2nephi 6:10 | hardened(advcl) | And after they have hardened their hearts / and stiffened their necks against the Holy On
2nephi 6:12 | repent(advcl) | they shall repent and fight not against Zion, / and do not unite themselves to that great and
2nephi 9:24 | repent(advcl) | they will not repent and believe in his name, / and be baptized in his name,
2nephi 9:24 | repent(advcl) | and be baptized in his name, / and endure to the end, they must be damned;
2nephi 9:44 | judged(advcl) | at the last day, when all men shall be judged / of their works,
2nephi 9:48 | holy(advcl) | unto you of holiness; but as ye are not holy, / and ye look upon me as a teacher,
2nephi 9:53 | great(advcl) |  his condescensions unto the children of men; / and because of his greatness,
2nephi 9:53 | great(advcl) | and because of his greatness, / and his grace and mercy, he has promised unto
2nephi 12:21 | go(advcl) | To go into the clefts of the rocks, / and into the tops of the ragged rocks, for th
2nephi 15:30 | look(advcl) | and if they look unto the land, / behold, darkness and sorrow,
2nephi 17:16 | know(advcl) | For before the child shall know / to refuse the evil
2nephi 17:16 | know(advcl) | to refuse the evil / and choose the good,
2nephi 20:15 | shake(advcl) | ld shake itself against them that lift it up, / or as if the staff should lift up itself as i
2nephi 20:20 | escaped(advcl) | that the remnant of Israel, / and such as are escaped of the house of Jacob
2nephi 25:16 | scourged(advcl) | And after they have been scattered, / and the Lord God hath scourged them by other 
2nephi 25:16 | scourged(advcl) | er nations for the space of many generations, / yea, even down from generation to generation 
2nephi 25:16 | scourged(advcl) | they shall be persuaded to believe in Christ, / the Son of God,
2nephi 25:16 | scourged(advcl) | the Son of God, / and the atonement, which is infinite for all 
2nephi 25:16 | scourged(advcl) |  atonement, which is infinite for all mankind / --and when that day shall come that they shal
2nephi 25:16 | scourged(advcl) | shall come that they shall believe in Christ, / and worship the Father in his name, with pure
2nephi 25:16 | scourged(advcl) | n his name, with pure hearts and clean hands, / and look not forward any more for another Mes
2nephi 25:20 | liveth(advcl) | And as the Lord God liveth / that brought Israel up out of the land of Egy
2nephi 25:20 | liveth(advcl) | t brought Israel up out of the land of Egypt, / and gave unto Moses power that he should heal
2nephi 25:20 | liveth(advcl) | o Moses power that he should heal the nations / after they had been bitten by the poisonous s
2nephi 25:20 | liveth(advcl) | ey had been bitten by the poisonous serpents, / if they would cast their eyes unto the serpen
2nephi 25:20 | liveth(advcl) | he serpent which he did raise up before them, / and also gave him power that he should smite 
2nephi 25:20 | liveth(advcl) |  gave him power that he should smite the rock / and the water should come forth;
2nephi 25:20 | true(advcl) |  say unto you, that as these things are true, / and as the Lord God liveth,
2nephi 27:26 | wisdom(obl) | yea, a marvelous work and a wonder, / for the wisdom of their wise and learned shal
2nephi 28:12 | pride(obl) | ause of pride, and because of false teachers, / and false doctrine, their churches have becom
2nephi 28:30 | learn(advcl) | and lend an ear unto my counsel, / for they shall learn wisdom;
2nephi 30:1 | I(obl) | re more righteous than the Gentiles shall be. / For behold, except ye shall keep the commandm
2nephi 30:1 | I(obl) |  except ye shall keep the commandments of God / ye shall all likewise perish;
2nephi 30:1 | I(obl) | ye shall all likewise perish; / and because of the words which have been spok
2nephi 31:13 | follow(advcl) | l follow the Son, with full purpose of heart, / acting no hypocrisy and no deception before G
2nephi 31:13 | follow(advcl) | ing no hypocrisy and no deception before God, / but with real intent,
2nephi 31:13 | follow(advcl) | but with real intent, / repenting of your sins,
2nephi 31:13 | follow(advcl) | repenting of your sins, / witnessing unto the Father that ye are willin
2nephi 31:13 | follow(advcl) | ake upon you the name of Christ, by baptism-- / yea, by following your Lord and your Savior d
2nephi 31:13 | follow(advcl) | our Lord and your Savior down into the water, / according to his word,
2nephi 32:4 | understand(advcl) | erefore, now after I have spoken these words, / if ye cannot understand them
2nephi 32:5 | enter(advcl) | unto you that if ye will enter in by the way, / and receive the Holy Ghost,
jacob 1:4 | were(advcl) | And if there were preaching which was sacred, / or revelation which was great, or prophesying
jacob 1:5 | faith(obl) | For because of faith / and great anxiety, it truly had been made man
jacob 2:5 | help(obl) | he help of the all-powerful Creator of heaven / and earth I can tell you concerning your thou
jacob 5:45 | plucked(advcl) | and a part thereof brought forth wild fruit; / and because I plucked not the branches thereo
jacob 5:45 | plucked(advcl) | nd because I plucked not the branches thereof / and cast them into the fire,
jacob 6:7 | nourished(advcl) | e have been nourished by the good word of God / all the day long,
jacob 7:21 | witnessed(advcl) | tude had witnessed that he spake these things / as he was about to give up the ghost,
enos 1:13 | power(advcl) | preserve a record of my people, the Nephites; / even if it so be by the power of his holy arm
enos 1:15 | believing(advcl) | Whatsoever thing ye shall ask in faith, / believing that ye shall receive in the name o
jarom 1:2 | small(advcl) | And as these plates are small, / and as these things are written for the inten
jarom 1:10 | keep(advcl) | that if they did not keep the commandments, / but should fall into transgression,
omni 1:6 | led(advcl) | For the Lord would not suffer, / after he had led them out of the land of Jeru
omni 1:6 | led(advcl) |  he had led them out of the land of Jerusalem / and kept and preserved them
omni 1:6 | led(advcl) | and kept and preserved them / from falling into the hands of their enemies,
words-of-mormon 1:1 | about(advcl) | And now I, Mormon, / being about to deliver up the record which I 
words-of-mormon 1:3 | made(advcl) | phi, down to the reign of this king Benjamin, / of whom Amaleki spake, I searched among the r
words-of-mormon 1:16 | been(advcl) | alse preachers and teachers among the people, / and all these having been punished according 
words-of-mormon 1:16 | been(advcl) | ving been punished according to their crimes; / and after there having been much contention
words-of-mormon 1:16 | been(advcl) | and after there having been much contention / and many dissensions away unto the Lamanites,
words-of-mormon 1:18 | laboring(advcl) | efore, with the help of these, king Benjamin, / by laboring with all the might of his body an
mosiah 1:13 | fall(advcl) | e of the Lord should fall into transgression, / and become a wicked and an adulterous people,
mosiah 2:7 | multitude(obl) | For the multitude / being so great that king Benjamin could not t
mosiah 2:19 | call(advcl) | nd behold also, if I, whom ye call your king, / who has spent his days in your service,
mosiah 2:19 | call(advcl) | who has spent his days in your service, / and yet has been in the service of God, do me
mosiah 2:27 | said(advcl) | re, as I said unto you that I had served you, / walking with a clear conscience before God,
mosiah 2:31 | kept(advcl) | ommandments of my father, and have prospered, / and have been kept from falling into the hand
mosiah 2:31 | keep(advcl) |  if ye shall keep the commandments of my son, / or the commandments of God which shall be del
mosiah 2:36 | known(advcl) |  known and have been taught all these things, / if ye should transgress and go contrary to th
mosiah 2:38 | repenteth(advcl) | fore if that man repenteth not, and remaineth / and dieth an enemy to God,
mosiah 2:40 | spoken(advcl) |  little children who can understand my words, / for I have spoken plainly unto you that ye mi
mosiah 4:21 | created(advcl) | And now, if God, who has created you, / on whom you are dependent
mosiah 4:21 | created(advcl) | on whom you are dependent / for your lives and for all that ye have and a
mosiah 4:26 | sake(obl) | he sake of retaining a remission of your sins / from day to day,
mosiah 4:30 | watch(advcl) | our thoughts, and your words, and your deeds, / and observe the commandments of God,
mosiah 4:30 | watch(advcl) | and observe the commandments of God, / and continue in the faith of what ye have hea
mosiah 4:30 | watch(advcl) | have heard concerning the coming of our Lord, / even unto the end of your lives,
mosiah 5:3 | goodness(obl) | , also, through the infinite goodness of God, / and the manifestations of his Spirit, have gr
mosiah 7:33 | turn(advcl) |  turn to the Lord with full purpose of heart, / and put your trust in him,
mosiah 7:33 | turn(advcl) | and put your trust in him, / and serve him with all diligence of mind,
mosiah 9:11 | dwelt(advcl) | elt in the land for the space of twelve years / that king Laman began to grow uneasy, lest by
mosiah 9:16 | arrows(obl) | th cimeters, and with clubs, and with slings, / and with all manner of weapons which we could
mosiah 11:21 | repent(advcl) | And except they repent / and turn to the Lord their God,
mosiah 15:26 | ought(advcl) | and tremble before God, / for ye ought to tremble;
mosiah 16:6 | come(advcl) | nd now if Christ had not come into the world, / speaking of things to come
mosiah 16:6 | come(advcl) | speaking of things to come / as though they had already come,
mosiah 16:7 | risen(advcl) | And if Christ had not risen from the dead, / or have broken the bands of death that the gr
mosiah 16:7 | risen(advcl) |  death that the grave should have no victory, / and that death should have no sting,
mosiah 18:27 | him(obl) | he should impart more abundantly; / and of him that had but little, but little sh
mosiah 18:32 | day(obl) | that they were assembling themselves together / to hear the word of the Lord
mosiah 19:19 | slain(advcl) | if their wives and their children were slain, / and also those that had tarried with them,
mosiah 19:26 | son(advcl) | being the son of the king, / having the kingdom conferred upon him by the 
mosiah 20:4 | tarried(advcl) | And having tarried in the wilderness, / and having discovered the daughters of the La
mosiah 20:5 | were(advcl) | And when there were / but few of them gathered together to dance,
mosiah 20:17 | captain(advcl) | Now when Gideon had heard these things, / he being the king's captain,
mosiah 21:24 | found(advcl) | But when he found that they were not, / but that they were his brethren,
mosiah 21:24 | found(advcl) | but that they were his brethren, / and had come from the land of Zarahemla,
mosiah 23:1 | warned(advcl) | the armies of king Noah would come upon them, / and having made it known to his people,
mosiah 23:13 | delivered(advcl) | vered by the power of God out of these bonds; / yea, even out of the hands of king Noah
mosiah 23:13 | delivered(advcl) | yea, even out of the hands of king Noah / and his people,
mosiah 23:13 | delivered(advcl) | and his people, / and also from the bonds of iniquity,
mosiah 25:10 | thought(advcl) | hey thought of the immediate goodness of God, / and his power in delivering Alma and his bret
mosiah 25:11 | thought(advcl) |  again, when they thought upon the Lamanites, / who were their brethren, of their sinful and 
mosiah 26:29 | confess(advcl) | nd if he confess his sins before thee and me, / and repenteth in the sincerity of his heart,
mosiah 27:28 | wading(advcl) | eless, after wading through much tribulation, / repenting nigh unto death,
mosiah 29:5 | esteem(advcl) | Behold, O ye my people, or my brethren, / for I esteem you as such,
mosiah 29:7 | be(advcl) |  fear there would rise contentions among you. / And who knoweth but what my son, to whom the 
mosiah 29:9 | turn(advcl) | And if my son should turn again to his pride / and vain things
mosiah 29:13 | possible(advcl) | hat you could have just men to be your kings, / who would establish the laws of God,
mosiah 29:13 | possible(advcl) | who would establish the laws of God, / and judge this people according to his comman
mosiah 29:13 | have(advcl) | ye could have men for your kings who would do / even as my father Benjamin did for this peopl
mosiah 29:28 | have(advcl) | And now if ye have judges, / and they do not judge you according to the la
alma 3:1 | buried(advcl) | tes who were not slain by the weapons of war, / after having buried those who had been slain-
alma 5:3 | consecrated(advcl) | , having been consecrated by my father, Alma, / to be a high priest over the church of God,
alma 5:3 | consecrated(advcl) | to be a high priest over the church of God, / he having power and authority from God
alma 5:3 | consecrated(advcl) | he having power and authority from God / to do these things,
alma 5:37 | having(advcl) | nevertheless have gone astray, / as sheep having no shepherd,
alma 7:1 | seeing(advcl) | Behold my beloved brethren, / seeing that I have been permitted to come unt
alma 7:14 | saith(advcl) | o you that ye must repent, and be born again; / for the Spirit saith
alma 8:1 | had(advcl) | according as he had / before done in the land of Zarahemla,
alma 8:13 | said(advcl) | e had said this, and withstood all his words, / and reviled him,
alma 8:13 | said(advcl) | and reviled him, / and spit upon him,
alma 8:13 | said(advcl) | and spit upon him, / and caused that he should be cast out of thei
alma 9:11 | power(advcl) | d if it had not been for his matchless power, / and his mercy,
alma 9:11 | power(advcl) | and his mercy, / and his long-suffering towards us,
alma 9:18 | persist(advcl) | that if ye persist in your wickedness / that your days shall not be prolonged in the 
alma 9:18 | sent(advcl) | your days shall not be prolonged in the land, / for the Lamanites shall be sent upon you;
alma 9:22 | delivered(advcl) | d of the Lord; having been saved from famine, / and from sickness,
alma 9:22 | delivered(advcl) | and from sickness, / and all manner of diseases of every kind;
alma 9:22 | delivered(advcl) | and all manner of diseases of every kind; / and they having waxed strong in battle, that 
alma 9:22 | delivered(advcl) |  in battle, that they might not be destroyed; / having been brought out of bondage time after
alma 9:22 | delivered(advcl) |  been brought out of bondage time after time, / and having been kept and preserved until now;
alma 9:22 | delivered(advcl) | and having been kept and preserved until now; / and they have been prospered
alma 9:22 | delivered(advcl) | and they have been prospered / until they are rich in all manner of things--
alma 11:2 | owed(advcl) | Now if a man owed another, / and he would not pay that which he did owe,
alma 11:4 | generation(obl) | he minds and the circumstances of the people, / in every generation, until the reign of the j
alma 12:1 | seeing(advcl) | hat the words of Amulek had silenced Zeezrom, / for he beheld that Amulek had caught him in h
alma 12:37 | seeing(advcl) | seeing we know these things, / and they are true,
alma 13:3 | place(obl) | ount of their exceeding faith and good works; / in the first place being left to choose good 
alma 13:12 | sanctified(advcl) | ey, after being sanctified by the Holy Ghost, / having their garments made white,
alma 13:12 | sanctified(advcl) | having their garments made white, / being pure and spotless before God,
alma 13:25 | it(obl) | but let it be sooner or later, / in it I will rejoice.
alma 16:21 | established(advcl) |  land--having got the victory over the devil, / and the word of God being preached in its pur
alma 16:21 | established(advcl) | being preached in its purity in all the land, / and the Lord pouring out his blessings upon t
alma 18:2 | testified(advcl) |  testified to the things which they had seen, / and he had learned of the faithfulness of Amm
alma 18:2 | testified(advcl) | d he had learned of the faithfulness of Ammon / in preserving his flocks, and also of his gre
alma 18:21 | tell(advcl) | if thou wilt tell me concerning these things, / whatsoever thou desirest I will give unto the
alma 19:17 | converted(advcl) |  to the Lord, and never having made it known, / therefore, when she saw that all the servants
alma 19:17 | converted(advcl) | e servants of Lamoni had fallen to the earth, / and also her mistress, the queen, and the kin
alma 20:18 | slay(advcl) | for if thou shouldst slay thy son, / he being an innocent man,
alma 20:24 | grant(advcl) |  and also that Lamoni may retain his kingdom, / and that ye be not displeased with him,
alma 20:24 | grant(advcl) | and that ye be not displeased with him, / but grant that he may do according to his own
alma 20:26 | all(advcl) | t desired, that I would release thy brethren, / and suffer that my son Lamoni should retain h
alma 21:5 | entered(advcl) | as Aaron entered into one of their synagogues / to preach unto the people,
alma 21:5 | entered(advcl) | to preach unto the people, / and as he was speaking unto them,
alma 22:16 | desirest(advcl) | If thou desirest this thing, / if thou wilt bow down before God,
alma 22:16 | desirest(advcl) | if thou wilt bow down before God, / yea, if thou wilt repent of all thy sins,
alma 22:16 | desirest(advcl) | yea, if thou wilt repent of all thy sins, / and will bow down before God,
alma 22:16 | desirest(advcl) | and will bow down before God, / and call on his name in faith,
alma 24:5 | saw(advcl) | ith him saw the preparations of the Lamanites / to destroy their brethren,
alma 24:12 | taken(advcl) | since God hath taken away our stains, / and our swords have become bright,
alma 24:23 | saw(advcl) | their brethren would not flee from the sword, / neither would they turn aside to the right ha
alma 24:23 | saw(advcl) |  turn aside to the right hand or to the left, / but that they would lie down and perish,
alma 26:20 | were(advcl) | Oh, my soul, / almost as it were, fleeth at the thought.
alma 26:27 | depressed(advcl) | Now when our hearts were depressed, / and we were about to turn back,
alma 26:36 | boasting(advcl) | Now if this is boasting, / even so will I boast;
alma 27:1 | vain(advcl) | , after their many struggles to destroy them, / that it was in vain to seek their destruction
alma 27:4 | saw(advcl) | tion among those whom they so dearly beloved, / and among those who had so dearly beloved the
alma 27:4 | saw(advcl) |  among those who had so dearly beloved them-- / for they were treated
alma 27:4 | saw(advcl) | for they were treated / as though they were angels sent from God
alma 27:4 | saw(advcl) | as though they were angels sent from God / to save them from everlasting destruction--
alma 29:10 | see(advcl) | hen I see many of my brethren truly penitent, / and coming to the Lord their God,
alma 30:2 | year(obl) | he days of fasting, and mourning, and prayer, / (and it was in the sixteenth year of the reig
alma 30:29 | saw(advcl) | he chief judge saw the hardness of his heart, / yea, when they saw that he would revile even 
alma 30:59 | went(advcl) |  pass that as he went forth among the people, / yea, among a people who had separated themsel
alma 30:59 | went(advcl) | ho had separated themselves from the Nephites / and called themselves Zoramites,
alma 30:59 | went(advcl) | and called themselves Zoramites, / being led by a man whose name was Zoram--
alma 31:1 | received(advcl) |  leader, was leading the hearts of the people / to bow down to dumb idols,
alma 31:17 | holiness(obl) | elected to be cast by thy wrath down to hell; / for the which holiness, O God, we thank thee;
alma 32:14 | said(advcl) | , that because ye were compelled to be humble / ye were blessed,
alma 32:24 | desired(advcl) | And now, my beloved brethren, / as ye have desired to know of me what ye shal
alma 32:27 | awake(advcl) | , if ye will awake and arouse your faculties, / even to an experiment upon my words,
alma 32:27 | awake(advcl) | even to an experiment upon my words, / and exercise a particle of faith,
alma 32:28 | seed(advcl) |  in your heart, behold, if it be a true seed, / or a good seed,
alma 32:28 | cast(advcl) | or a good seed, / if ye do not cast it out by your unbelief, th
alma 32:40 | nourish(advcl) | And thus, if ye will not nourish the word, / looking forward with an eye of faith to the f
alma 32:41 | patience(obl) | and with patience, / looking forward to the fruit thereof,
alma 32:42 | diligence(obl) | And because of your diligence / and your faith
alma 32:42 | diligence(obl) | and your faith / and your patience with the word in nourishing
alma 33:7 | turn(advcl) | And when I did turn unto my closet, O Lord, / and prayed unto thee,
alma 34:28 | turn(advcl) | for after ye have done all these things, / if ye turn away the needy, and the naked,
alma 34:28 | turn(advcl) | if ye turn away the needy, and the naked, / and visit not the sick and afflicted,
alma 34:28 | turn(advcl) | and visit not the sick and afflicted, / and impart of your substance,
alma 34:28 | turn(advcl) | and impart of your substance, / if ye have, to those who stand in need--
alma 34:34 | spirit(obl) | at same spirit which doth possess your bodies / at the time that ye go out of this life, that
alma 36:1 | swear(advcl) | My son, give ear to my words; / for I swear unto you, that inasmuch
alma 36:1 | swear(advcl) | for I swear unto you, that inasmuch / as ye shall keep the commandments of God
alma 36:6 | went(advcl) | For I went about with the sons of Mosiah, / seeking to destroy the church of God;
alma 36:16 | days(obl) | And now, for three days / and for three nights was I racked, even with 
alma 36:17 | harrowed(advcl) |  pass that as I was thus racked with torment, / while I was harrowed up by the memory of my m
alma 37:16 | keep(advcl) | But if ye keep the commandments of God, / and do with these things which are sacred acc
alma 37:16 | appeal(advcl) | ding to that which the Lord doth command you, / (for you must appeal unto the Lord
alma 37:16 | appeal(advcl) | (for you must appeal unto the Lord / for all things whatsoever ye must do with the
alma 37:27 | peradventure(obl) | that they know them not, / lest peradventure they should fall into darkn
alma 37:43 | slothful(advcl) | rs were slothful to give heed to this compass / (now these things were temporal)
alma 37:46 | fathers(advcl) |  slothful because of the easiness of the way; / for so was it with our fathers;
alma 38:10 | begun(advcl) | And now, as ye have begun to teach the word / even so I would that ye should continue to te
alma 40:10 | cometh(advcl) | And when the time cometh / when all shall rise,
alma 40:11 | good(advcl) | yea, the spirits of all men, / whether they be good or evil,
alma 42:2 | sent(advcl) |  from the garden of Eden, to till the ground, / from whence they were taken--
alma 42:5 | put(advcl) | , if Adam had put forth his hand immediately, / and partaken of the tree of life,
alma 42:9 | die(advcl) | Therefore, as the soul could never die, / and the fall had brought upon all mankind
alma 42:9 | die(advcl) | and the fall had brought upon all mankind / a spiritual death as well as a temporal,
alma 42:21 | was(advcl) | And if there was no law given, / if men sinned what could justice do, or mercy
alma 42:28 | desired(advcl) | If he has desired to do evil, / and has not repented in his days,
alma 43:10 | fall(advcl) | For they knew that if they should fall / into the hands of the Lamanites, that whosoev
alma 43:35 | passed(advcl) |  as the Lamanites had passed the hill Riplah, / and came into the valley,
alma 43:35 | passed(advcl) | and came into the valley, / and began to cross the river Sidon,
alma 43:35 | passed(advcl) | and began to cross the river Sidon, / the army which was concealed on the south of 
alma 43:35 | passed(advcl) | ealed on the south of the hill, which was led / by a man whose name was Lehi,
alma 43:53 | saw(advcl) | e men of Lehi on the east of the river Sidon, / and the armies of Moroni on the west of the r
alma 43:53 | saw(advcl) | ies of Moroni on the west of the river Sidon, / that they were encircled about by the Nephite
alma 45:21 | wars(obl) | old, because of their wars with the Lamanites / and the many little dissensions and disturban
alma 46:21 | transgress(advcl) | ey should transgress the commandments of God, / or fall into transgression,
alma 46:21 | transgress(advcl) | or fall into transgression, / and be ashamed to take upon them the name of 
alma 46:24 | death(obl) | yea, let us remember the words of Jacob, / before his death, for behold, he saw that a p
alma 46:29 | saw(advcl) | ni were more numerous than the Amalickiahites / --and he also saw that his people were doubtf
alma 47:27 | come(advcl) | and when they had come to the spot, / and found the king lying in his gore,
alma 47:36 | having(advcl) | Now these dissenters, / having the same instruction and the same info
alma 49:13 | knew(advcl) | For they knew not that Moroni had fortified, / or had built forts of security,
alma 49:13 | city(obl) | or had built forts of security, / for every city in all the land round about;
alma 51:18 | lift(advcl) | ch that as they did lift their weapons of war / to fight against the men of Moroni
alma 51:22 | breaking(advcl) | he wars and contentions among his own people, / and subjecting them to peace and civilization
alma 51:22 | breaking(advcl) | nd subjecting them to peace and civilization, / and making regulations to prepare for war aga
alma 52:1 | awoke(advcl) | le of Nephi, behold, when the Lamanites awoke / on the first morning of the first month, beho
alma 52:23 | saw(advcl) | nd as Teancum saw the armies of the Lamanites / coming out against him
alma 52:24 | leading(advcl) | e Teancum was thus leading away the Lamanites / who were pursuing them in vain,
alma 52:36 | confused(advcl) | and the remainder of them, / being much confused,
alma 52:37 | bring(advcl) | If ye will bring forth your weapons of war / and deliver them up, behold we will forbear s
alma 53:3 | finished(advcl) | the Lamanites had finished burying their dead / and also the dead of the Nephites,
alma 54:8 | rejected(advcl) | But as ye have once rejected these things, / and have fought against the people of the Lor
alma 54:11 | case(advcl) | and his children, for one prisoner; / if this be the case that ye will do it,
alma 54:18 | lay(advcl) | nd now behold, if ye will lay down your arms, / and subject yourselves to be governed by thos
alma 55:15 | saw(advcl) | n and his men saw that they were all drunken, / and were in a deep sleep,
alma 56:37 | saw(advcl) | n they saw the army of Antipus pursuing them, / with their might,
alma 56:46 | called(advcl) | For as I had ever called them my sons / (for they were all of them very young)
alma 56:57 | guard(advcl) | that we could guard them / to keep them from the armies of the Lamanites
alma 57:25 | goodness(obl) | vertheless, according to the goodness of God, / and to our great astonishment,
alma 57:25 | goodness(obl) | and to our great astonishment, / and also the joy of our whole army, there was
alma 57:34 | fled(advcl) | And behold, when they had fled / and we could not overtake them,
alma 58:9 | means(obl) | re we were grieved and also filled with fear, / lest by any means the judgments of God should
alma 58:20 | passed(advcl) | o pass that when the Lamanites had passed by, / or when the army had passed by,
alma 59:1 | received(advcl) | he people of Nephi, after Moroni had received / and had read Helaman's epistle,
alma 59:5 | making(advcl) | ations to go against the Lamanites to battle, / behold, the people of Nephihah, who were gath
alma 59:7 | receiving(advcl) | yea, and receiving strength from day to day, / by the command of Ammoron
alma 59:9 | supposed(advcl) | e should be men sent to the city of Nephihah, / to the assistance of the people to maintain t
alma 59:9 | supposed(advcl) | t it was easier to keep the city from falling / into the hands of the Lamanites than to retak
alma 60:27 | be(advcl) |  any among you that has a desire for freedom, / yea, if there be even a spark of freedom rema
alma 62:24 | awoke(advcl) | And now, when the Lamanites awoke / and saw that the armies of Moroni were within
alma 62:40 | sake(obl) | nevertheless for the righteous' sake, / yea, because of the prayers of the righteous,
alma 62:42 | fortified(advcl) | and which were most exposed to the Lamanites, / until they were sufficiently strong,
helaman 1:22 | saw(advcl) | e was in possession of the city of Zarahemla, / and saw that the Nephites had fled before the
helaman 1:22 | saw(advcl) |  before them, and were slain, and were taken, / and were cast into prison,
helaman 1:22 | saw(advcl) | and were cast into prison, / and that he had obtained the possession of th
helaman 2:4 | was(advcl) | For there was one Gadianton, / who was exceedingly expert in many words, and
helaman 2:4 | was(advcl) |  expert in many words, and also in his craft, / to carry on the secret work of murder and of 
helaman 2:8 | known(advcl) | Helaman had known all the heart of Kishkumen, / and how
helaman 2:8 | known(advcl) | and how / that it was his object to murder,
helaman 2:8 | known(advcl) | that it was his object to murder, / and also that it was the object of all those 
helaman 2:8 | known(advcl) | all those who belonged to his band to murder, / and to rob,
helaman 2:8 | known(advcl) | and to rob, / and to gain power,
helaman 2:8 | known(advcl) | and to gain power, / (and this was their secret plan, and their co
helaman 5:12 | send(advcl) |  the devil shall send forth his mighty winds, / yea, his shafts in the whirlwind,
helaman 5:12 | send(advcl) | yea, his shafts in the whirlwind, / yea, when all his hail and his mighty storm s
helaman 5:24 | saw(advcl) |  when they saw that they were encircled about / with a pillar of fire,
helaman 5:24 | saw(advcl) | with a pillar of fire, / and that it burned them not,
helaman 6:27 | murder(advcl) | Yea, that same being who did plot with Cain, / that if he would murder his brother
helaman 6:27 | murder(advcl) | that if he would murder his brother / Abel it should not be known unto the world.
helaman 7:4 | seeing(advcl) |  usurped the power and authority of the land; / laying aside the commandments of God,
helaman 7:4 | seeing(advcl) | laying aside the commandments of God, / and not in the least aright before him;
helaman 7:4 | seeing(advcl) | and not in the least aright before him; / doing no justice unto the children of men;
helaman 7:19 | repent(advcl) | And behold, instead of gathering you, / except ye will repent, behold, he shall scatt
helaman 8:15 | look(advcl) | s should look upon the Son of God with faith, / having a contrite spirit,
helaman 8:24 | seeing(advcl) | And now, seeing ye know these things / and cannot deny them
helaman 8:24 | seeing(advcl) | and cannot deny them / except ye shall lie, therefore in this
helaman 8:25 | laying(advcl) | asures in heaven, where nothing doth corrupt, / and where nothing can come which is unclean,
helaman 9:2 | true(advcl) |  has said concerning the chief judge be true, / that he be dead,
helaman 9:5 | saw(advcl) | But now, when they saw they believed, / and fear came upon them lest all the judgment
helaman 9:14 | saw(advcl) | and when we saw all things / even as Nephi had testified, we were astonish
helaman 9:41 | god(advcl) | Behold, he is a god, / for except he was a god
helaman 11:9 | saw(advcl) | t when Nephi saw that the people had repented / and did humble themselves in sackcloth,
helaman 12:18 | hide(advcl) | ld, if a man hide up a treasure in the earth, / and the Lord shall say
helaman 12:18 | iniquity(obl) | --Let it be accursed, / because of the iniquity of him who hath hid i
helaman 12:20 | iniquities(obl) | And behold, if the Lord shall say unto a man / --Because of thine iniquities, thou shalt be 
helaman 13:12 | perceive(advcl) | yea, wo unto this great city, / for I perceive,
helaman 13:27 | come(advcl) |  shall come among you and shall say: Do this, / and there is no iniquity;
helaman 13:27 | come(advcl) | and there is no iniquity; / do that
helaman 13:27 | come(advcl) | do that / and ye shall not suffer;
helaman 13:27 | come(advcl) | --and if a man shall come among you / and say this, ye will receive him,
helaman 14:16 | fall(obl) | ll mankind, by the fall of Adam being cut off / from the presence of the Lord, are considered
helaman 14:19 | knowing(advcl) | lest by knowing these things / and not doing them
helaman 14:20 | said(advcl) | , as I said unto you concerning another sign, / a sign of his death,
helaman 14:27 | lasted(advcl) | t while the thunder and the lightning lasted, / and the tempest,
helaman 15:10 | believe(advcl) |  believe in that thing which they do believe, / for because of their firmness when they are o
helaman 16:1 | come(advcl) | and when they had come forth / and found him
helaman 16:7 | went(advcl) | And as they went forth / to lay their hands on him,
helaman 16:18 | spoken(advcl) | the Father of heaven and of earth, / as it has been spoken, why will he not show h
helaman 16:23 | signs(obl) | And notwithstanding the signs / and the wonders which were wrought among the 
helaman 16:23 | signs(obl) | ch were wrought among the people of the Lord, / and the many miracles which they did, Satan d
3nephi 1:15 | behold(obl) | according as they had been spoken; / for behold, at the going down of the sun
3nephi 2:18 | wickedness(obl) | use of the wickedness of the people of Nephi, / and their many contentions and dissensions, t
3nephi 3:15 | repent(advcl) | except ye repent of all your iniquities, / and cry unto the Lord,
3nephi 4:16 | cut(advcl) | cut off the people of Nephi from their lands, / and should hem them in on every side,
3nephi 4:16 | cut(advcl) | and should hem them in on every side, / and if they should cut them off from all thei
3nephi 4:24 | aware(advcl) | being aware of their design, / and knowing of their weakness because of the 
3nephi 4:28 | hanged(advcl) | And when they had hanged him / until he was dead
3nephi 7:12 | flattered(advcl) | until they were joined by dissenters, / (for he flattered them that there would be ma
3nephi 8:16 | went(advcl) | and whither they went / no man knoweth,
3nephi 8:19 | cease(advcl) | e lightnings, and the storm, and the tempest, / and the quakings of the earth did cease--for 
3nephi 9:11 | were(advcl) | And because they did cast them all out, / that there were none righteous among them,
3nephi 9:17 | behold(obl) | ill I to as many as shall believe on my name, / for behold, by me redemption cometh,
3nephi 10:19 | Showing(advcl) | Showing his body unto them, / and ministering unto them;
3nephi 11:16 | gone(advcl) | And when they had all gone forth / and had witnessed for themselves,
3nephi 12:1 | those(obl) | and to those who had been called, / (now the number of them who had been called, 
3nephi 12:1 | those(obl) | been called, and received power and authority / to baptize, was twelve)
3nephi 12:1 | those(obl) | to baptize, was twelve) / and behold, he stretched forth his hand unto 
3nephi 12:42 | him(obl) | Give to him that asketh thee, / and from him that would borrow of thee turn t
3nephi 14:24 | heareth(advcl) | herefore, whoso heareth these sayings of mine / and doeth them,
3nephi 16:9 | mercies(obl) |  the mercies of the Father unto the Gentiles, / and also the judgments of the Father upon my 
3nephi 16:10 | day(obl) | hen the Gentiles shall sin against my gospel, / and shall reject the fulness of my gospel,
3nephi 16:10 | day(obl) | and shall reject the fulness of my gospel, / and shall be lifted up in the pride of their 
3nephi 16:10 | day(obl) |  the pride of their hearts above all nations, / and above all the people of the whole earth,
3nephi 16:10 | day(obl) | and above all the people of the whole earth, / and shall be filled with all manner of lyings
3nephi 16:10 | day(obl) |  of lyings, and of deceits, and of mischiefs, / and all manner of hypocrisy, and murders, and
3nephi 16:15 | turn(advcl) | But if they will not turn unto me, / and hearken unto my voice,
3nephi 17:13 | brought(advcl) |  to pass that when they had all been brought, / and Jesus stood in the midst,
3nephi 18:29 | know(advcl) | fore if ye know that a man is unworthy to eat / and drink of my flesh and blood
3nephi 19:8 | ministered(advcl) | tered those same words which Jesus had spoken / --nothing varying from the words which Jesus 
3nephi 19:29 | those(obl) | ose whom thou hast given me out of the world, / because of their faith, that they may be puri
3nephi 20:11 | written(advcl) | hen the words of Isaiah should be fulfilled-- / behold they are written,
3nephi 22:10 | depart(advcl) | For the mountains shall depart / and the hills be removed,
3nephi 22:10 | depart(advcl) | and the hills be removed, / but my kindness shall not depart from thee,
3nephi 22:10 | depart(advcl) | but my kindness shall not depart from thee, / neither shall the covenant of my peace be rem
3nephi 23:6 | expounded(advcl) | had said these words he said unto them again, / after he had expounded all the scriptures unt
3nephi 26:9 | received(advcl) | t they should have first, to try their faith, / and if it shall so be that they shall believe
3nephi 27:11 | built(advcl) | But if it be not built upon my gospel, / and is built upon the works of men,
3nephi 27:11 | built(advcl) | and is built upon the works of men, / or upon the works of the devil,
3nephi 28:36 | spake(advcl) | e concerning those whom the Lord hath chosen, / yea, even three who were caught up into the h
4nephi 1:19 | kept(advcl) | ss that Nephi, he that kept this last record, / (and he kept it upon the plates of Nephi) die
mormon 1:5 | descendant(advcl) | being a descendant of Nephi, / (and my father's name was Mormon)
mormon 1:15 | years(advcl) | And I, being fifteen years of age / and being somewhat of a sober mind,
mormon 2:12 | saw(advcl) | ss that when I, Mormon, saw their lamentation / and their mourning
mormon 2:12 | saw(advcl) | and their mourning / and their sorrow before the Lord,
mormon 3:4 | making(advcl) | s that after this tenth year had passed away, / making, in the whole, three hundred and sixty
mormon 3:9 | thing(obl) | is great thing which my people, the Nephites, / had done, they began to boast in their own st
mormon 3:14 | sworn(advcl) | ad been forbidden them by our Lord and Savior / Jesus Christ, that they would go up unto thei
mormon 5:9 | come(advcl) | s must come unto the remnant of these people, / and also unto the Gentiles, who the Lord hath
mormon 5:9 | come(advcl) | he Lord hath said should scatter this people, / and this people should be counted as naught a
mormon 5:9 | come(advcl) | people should be counted as naught among them / --therefore I write a small abridgment,
mormon 5:9 | come(advcl) | --therefore I write a small abridgment, / daring not to give a full account of the thin
mormon 5:9 | come(advcl) | use of the commandment which I have received, / and also that ye might not have too great sor
mormon 5:11 | know(advcl) | For I know that such will sorrow / for the calamity of the house of Israel;
mormon 6:21 | righteous(advcl) | and if it so be / that ye are righteous,
mormon 8:26 | spoken(advcl) | And no one need say they shall not come, / for they surely shall, for the Lord hath spok
mormon 9:5 | brought(advcl) | edness before God, and also the glory of God, / and the holiness of Jesus Christ,
mormon 9:10 | imagined(advcl) | d now, if ye have imagined up unto yourselves / a god who doth vary,
mormon 9:10 | imagined(advcl) | a god who doth vary, / and in whom there is shadow of changing,
mormon 9:29 | do(advcl) | and if ye do this, / and endure to the end,
ether 1:3 | suppose(advcl) | And as I suppose / that the first part of this record, which spe
ether 1:3 | suppose(advcl) |  the creation of the world, and also of Adam, / and an account from that time
ether 1:3 | suppose(advcl) | and an account from that time / even to the great tower,
ether 1:3 | suppose(advcl) | even to the great tower, / and whatsoever things transpired among the ch
ether 2:15 | sin(advcl) | wherefore, if ye will sin / until ye are fully ripe
ether 3:17 | said(advcl) | And now, as I, Moroni, said / I could not make a full account of these thin
ether 3:21 | cometh(advcl) | ve seen and heard to go forth unto the world, / until the time cometh that I shall glorify my
ether 4:7 | did(advcl) | y shall exercise faith in me, saith the Lord, / even as the brother of Jared did, that they m
ether 4:15 | call(advcl) | on the Father in my name, with a broken heart / and a contrite spirit,
ether 5:5 | repent(advcl) | And if it so be that they repent / and come unto the Father in the name of Jesus
ether 7:4 | thirty(advcl) | And when Corihor was thirty / and two years old
ether 8:25 | cometh(advcl) | r it cometh to pass that whoso buildeth it up / seeketh to overthrow the freedom of all lands
ether 8:25 | cometh(advcl) | freedom of all lands, nations, and countries; / and it bringeth to pass the destruction of al
ether 8:25 | cometh(advcl) | ingeth to pass the destruction of all people, / for it is built up by the devil, who is the f
ether 8:25 | cometh(advcl) |  by the devil, who is the father of all lies; / even that same liar who beguiled our first pa
ether 8:25 | cometh(advcl) | hat same liar who beguiled our first parents, / yea, even that same liar who hath caused man 
ether 8:25 | cometh(advcl) |  of men that they have murdered the prophets, / and stoned them,
ether 8:25 | cometh(advcl) | and stoned them, / and cast them out from the beginning.
ether 12:27 | humble(advcl) | for if they humble themselves before me, / and have faith in me,
ether 12:31 | had(advcl) | unto thy disciples; for after they had faith, / and did speak in thy name, thou didst show th
ether 13:2 | receded(advcl) | of man; and that after the waters had receded / from off the face of this land
ether 13:16 | studied(advcl) | ving studied, himself, in all the arts of war / and all the cunning of the world,
ether 13:18 | year(obl) |  pass that in the first year that Ether dwelt / in the cavity of a rock, there were many peop
ether 14:1 | lay(advcl) | eople, in which, if a man should lay his tool / or his sword upon his shelf,
ether 14:1 | lay(advcl) | or his sword upon his shelf, / or upon the place whither he would keep it, b
ether 14:3 | space(obl) | And now, after the space of two years, / and after the death of Shared, behold, there 
ether 15:30 | leaned(advcl) | at when Coriantumr had leaned upon his sword, / that he rested a little,
ether 15:33 | part(obl) | and he finished his record; / (and the hundredth part I have not written) a
ether 15:34 | suffer(advcl) | Whether the Lord will that I be translated, / or that I suffer the will of the Lord in the 
moroni 6:4 | received(advcl) | nd after they had been received unto baptism, / and were wrought upon
moroni 6:4 | received(advcl) | and were wrought upon / and cleansed by the power of the Holy Ghost,
moroni 7:6 | offereth(advcl) | for if he offereth a gift, / or prayeth unto God,
moroni 7:16 | thing(obl) | for every thing which inviteth to do good, / and to persuade to believe in Christ,
moroni 7:22 | everlasting(advcl) | For behold, God knowing all things, / being from everlasting to everlasting,
moroni 7:25 | ministering(obl) | Wherefore, by the ministering of angels, / and by every word which proceeded forth out o
moroni 7:44 | meek(advcl) | and if a man be meek and lowly in heart, / and confesses by the power of the Holy Ghost 
moroni 10:3 | wisdom(advcl) | ort you that when ye shall read these things, / if it be wisdom in God that ye should read th
moroni 10:4 | ask(advcl) | and if ye shall ask with a sincere heart, / with real intent, having faith in Christ,
moroni 10:33 | perfect(advcl) | ye by the grace of God are perfect in Christ, / and deny not his power,
```

## 3. The R7 purpose-infinitive join, built behind a switch (SEAM_R7INF, default off)

atu-nlp-wiki (after this note): joining bare to + VERB purpose to its verb is canon R7 applied and does not
wait on w57, given a purpose test. Built as a join-default like a21's (-2, positive signs still split),
when: the unit is a to-infinitive adverbial; it FOLLOWS its verb (a21's trailing purpose; "Wherefore, I,
Nephi, to be obedient …" stays out); the verb is one of motion or gathering (PREP_VERBS' motion verbs,
PAIR_MOTION, gather, assemble - [ours] scope for "matrix motion verb"; an infinitive on any other verb may
be its complement); and no coordinated to-infinitive follows (a21 (ii): "to teach the people, / and to
worship the Lord their God", Mosiah 18:25, keeps Stan's layout).

Measured on: 70 verses join (25,482 -> 25,412), 0 parity mismatches, every anchor and must-not as
before; Mosiah 18:6 "went thither to hear his words", 18:7 "gathered together at the place of Mormon, to
hear the words of Alma", 18:32 "assembling themselves together to hear the word of the Lord". Off by
default until atu-method's two-lens audit; the default output is unchanged.

```
## 1_nephi 5:6 (4 -> 3)
  - while we journeyed in the wilderness up to the land of Jerusalem,
  - to obtain the record of the Jews.
  + while we journeyed in the wilderness up to the land of Jerusalem, to obtain the record of the Jews.
## 1_nephi 10:7 (2 -> 1)
  - And he spake also concerning a prophet who should come before the Messiah,
  - to prepare the way of the Lord--
  + And he spake also concerning a prophet who should come before the Messiah, to prepare the way of the Lord--
## 1_nephi 11:28 (5 -> 4)
  - and the multitudes were gathered together
  - to hear him;
  + and the multitudes were gathered together to hear him;
## 1_nephi 11:34 (4 -> 3)
  - I saw the multitudes of the earth, that they were gathered together
  - to fight against the apostles of the Lamb; for thus were the twelve
  + I saw the multitudes of the earth, that they were gathered together to fight against the apostles of the Lamb; for thus were the twelve
## 1_nephi 11:35 (6 -> 5)
  - yea, behold the house of Israel hath gathered together
  - to fight against the twelve apostles of the Lamb.
  + yea, behold the house of Israel hath gathered together to fight against the twelve apostles of the Lamb.
## 1_nephi 12:2 (5 -> 4)
  - And it came to pass that I beheld multitudes gathered together
  - to battle, one against the other;
  + And it came to pass that I beheld multitudes gathered together to battle, one against the other;
## 1_nephi 13:17 (2 -> 1)
  - And I beheld that their mother Gentiles were gathered together upon the waters, and upon the land also,
  - to battle against them.
  + And I beheld that their mother Gentiles were gathered together upon the waters, and upon the land also, to battle against them.
## 1_nephi 16:18 (6 -> 5)
  - And it came to pass that as I, Nephi, went forth
  - to slay food,
  + And it came to pass that as I, Nephi, went forth to slay food,
## 1_nephi 17:48 (11 -> 10)
  - and as they came forth
  - to lay their hands upon me
  + and as they came forth to lay their hands upon me
## 2_nephi 2:10 (5 -> 4)
  - wherefore, they stand in the presence of him,
  - to be judged of him according to the truth and holiness which is in him.
  + wherefore, they stand in the presence of him, to be judged of him according to the truth and holiness which is in him.
## 2_nephi 23:5 (4 -> 3)
  - and the weapons of his indignation,
  - to destroy the whole land.
  + and the weapons of his indignation, to destroy the whole land.
## 2_nephi 23:9 (4 -> 3)
  - and fierce anger,
  - to lay the land desolate;
  + and fierce anger, to lay the land desolate;
## jacob 2:8 (3 -> 2)
  - And it supposeth me that they have come up hither
  - to hear the pleasing word of God,
  + And it supposeth me that they have come up hither to hear the pleasing word of God,
## words_of_mormon 1:13 (6 -> 5)
  - And it came to pass also that the armies of the Lamanites came down out of the land of Nephi,
  - to battle against his people.
  + And it came to pass also that the armies of the Lamanites came down out of the land of Nephi, to battle against his people.
## mosiah 2:9 (9 -> 8)
  - for I have not commanded you to come up hither
  - to trifle with the words which I shall speak,
  + for I have not commanded you to come up hither to trifle with the words which I shall speak,
## mosiah 5:5 (5 -> 4)
  - And we are willing to enter into a covenant with our God
  - to do his will,
  + And we are willing to enter into a covenant with our God to do his will,
## mosiah 7:2 (2 -> 1)
  - And it came to pass that king Mosiah granted that sixteen of their strong men might go up to the land of Lehi-Nephi,
  - to inquire concerning their brethren.
  + And it came to pass that king Mosiah granted that sixteen of their strong men might go up to the land of Lehi-Nephi, to inquire concerning their brethren.
## mosiah 7:9 (7 -> 6)
  - who came up out of the land of Zarahemla
  - to inherit this land,
  + who came up out of the land of Zarahemla to inherit this land,
## mosiah 9:17 (4 -> 3)
  - Yea, in the strength of the Lord did we go forth
  - to battle against the Lamanites;
  + Yea, in the strength of the Lord did we go forth to battle against the Lamanites;
## mosiah 10:9 (6 -> 5)
  - should gather themselves together
  - to go to battle against the Lamanites;
  + should gather themselves together to go to battle against the Lamanites;
## mosiah 18:6 (2 -> 1)
  - And it came to pass that as many as believed him went thither
  - to hear his words.
  + And it came to pass that as many as believed him went thither to hear his words.
## mosiah 18:7 (5 -> 4)
  - And it came to pass after many days there were a goodly number gathered together at the place of Mormon,
  - to hear the words of Alma.
  + And it came to pass after many days there were a goodly number gathered together at the place of Mormon, to hear the words of Alma.
## mosiah 18:32 (6 -> 5)
  - Therefore on the day that they were assembling themselves together
  - to hear the word of the Lord
  + Therefore on the day that they were assembling themselves together to hear the word of the Lord
## mosiah 20:7 (4 -> 3)
  - and they went up to the land of Nephi
  - to destroy the people of Limhi.
  + and they went up to the land of Nephi to destroy the people of Limhi.
## mosiah 20:24 (5 -> 4)
  - Let us go forth
  - to meet my people, without arms;
  + Let us go forth to meet my people, without arms;
## mosiah 21:7 (4 -> 3)
  - and went forth against the Lamanites
  - to drive them out of their land.
  + and went forth against the Lamanites to drive them out of their land.
## mosiah 21:31 (5 -> 4)
  - Now they would have gladly joined with them, for they themselves had entered into a covenant with God
  - to serve him
  + Now they would have gladly joined with them, for they themselves had entered into a covenant with God to serve him
## mosiah 28:6 (4 -> 3)
  - if he should let his sons go up among the Lamanites
  - to preach the word.
  + if he should let his sons go up among the Lamanites to preach the word.
## alma 2:6 (3 -> 2)
  - And thus they did assemble themselves together
  - to cast in their voices concerning the matter;
  + And thus they did assemble themselves together to cast in their voices concerning the matter;
## alma 5:15 (5 -> 4)
  - and this corruption raised in incorruption, to stand before God
  - to be judged according to the deeds which have been done in the mortal body?
  + and this corruption raised in incorruption, to stand before God to be judged according to the deeds which have been done in the mortal body?
## alma 6:1 (4 -> 3)
  - by laying on his hands according to the order of God,
  - to preside and watch over the church.
  + by laying on his hands according to the order of God, to preside and watch over the church.
## alma 7:15 (7 -> 6)
  - and enter into a covenant with him
  - to keep his commandments,
  + and enter into a covenant with him to keep his commandments,
## alma 8:1 (7 -> 6)
  - yea, he returned to his own house at Zarahemla
  - to rest himself from the labors which he had performed.
  + yea, he returned to his own house at Zarahemla to rest himself from the labors which he had performed.
## alma 8:30 (4 -> 3)
  - and also Amulek, among the people,
  - to declare the words of God unto them;
  + and also Amulek, among the people, to declare the words of God unto them;
## alma 9:7 (5 -> 4)
  - And they stood forth
  - to lay their hands on me;
  + And they stood forth to lay their hands on me;
## alma 10:17 (8 -> 7)
  - for ye are laying traps and snares
  - to catch the holy ones of God.
  + for ye are laying traps and snares to catch the holy ones of God.
## alma 16:11 (6 -> 5)
  - And now so great was the scent thereof that the people did not go in
  - to possess the land of Ammonihah for many years.
  + And now so great was the scent thereof that the people did not go in to possess the land of Ammonihah for many years.
## alma 19:7 (6 -> 5)
  - Therefore, he went in
  - to see the king
  + Therefore, he went in to see the king
## alma 21:5 (9 -> 8)
  - Therefore, as Aaron entered into one of their synagogues
  - to preach unto the people,
  + Therefore, as Aaron entered into one of their synagogues to preach unto the people,
## alma 21:6 (8 -> 7)
  - and we do assemble ourselves together
  - to worship God.
  + and we do assemble ourselves together to worship God.
## alma 21:15 (4 -> 3)
  - And they went forth again
  - to declare the word,
  + And they went forth again to declare the word,
## alma 22:4 (4 -> 3)
  - he has gone to the land of Ishmael,
  - to teach the people of Lamoni.
  + he has gone to the land of Ishmael, to teach the people of Lamoni.
## alma 22:7 (9 -> 8)
  - and I have granted unto them that they should build sanctuaries, that they may assemble themselves together
  - to worship him.
  + and I have granted unto them that they should build sanctuaries, that they may assemble themselves together to worship him.
## alma 25:13 (5 -> 4)
  - and many of them came over
  - to dwell in the land of Ishmael and the land of Nephi,
  + and many of them came over to dwell in the land of Ishmael and the land of Nephi,
## alma 26:23 (4 -> 3)
  - we go up to the land of Nephi,
  - to preach unto our brethren, the Lamanites,
  + we go up to the land of Nephi, to preach unto our brethren, the Lamanites,
## alma 31:7 (5 -> 4)
  - and these are the names of those who went with him among the Zoramites,
  - to preach unto them the word.
  + and these are the names of those who went with him among the Zoramites, to preach unto them the word.
## alma 36:15 (3 -> 2)
  - that I might not be brought to stand in the presence of my God,
  - to be judged of my deeds.
  + that I might not be brought to stand in the presence of my God, to be judged of my deeds.
## alma 43:26 (4 -> 3)
  - And he caused that all the people in that quarter of the land should gather themselves together
  - to battle against the Lamanites,
  + And he caused that all the people in that quarter of the land should gather themselves together to battle against the Lamanites,
## alma 45:18 (5 -> 4)
  - he departed out of the land of Zarahemla,
  - as if to go into the land of Melek.
  + he departed out of the land of Zarahemla, as if to go into the land of Melek.
## alma 45:22 (4 -> 3)
  - Therefore, Helaman and his brethren went forth
  - to establish the church again in all the land,
  + Therefore, Helaman and his brethren went forth to establish the church again in all the land,
## alma 47:1 (8 -> 7)
  - that they should gather themselves together again
  - to go to battle against the Nephites.
  + that they should gather themselves together again to go to battle against the Nephites.
## alma 47:22 (6 -> 5)
  - Amalickiah caused that his servants should go forth
  - to meet the king.
  + Amalickiah caused that his servants should go forth to meet the king.
## alma 49:25 (4 -> 3)
  - And it came to pass that they returned to the land of Nephi,
  - to inform their king, Amalickiah, who was a Nephite by birth, concerning their great loss.
  + And it came to pass that they returned to the land of Nephi, to inform their king, Amalickiah, who was a Nephite by birth, concerning their great loss.
## alma 56:5 (3 -> 2)
  - and we have come forth
  - to defend our country.
  + and we have come forth to defend our country.
## alma 56:23 (7 -> 6)
  - therefore we were desirous, if they should pass by us,
  - to fall upon them in their rear,
  + therefore we were desirous, if they should pass by us, to fall upon them in their rear,
## alma 59:3 (4 -> 3)
  - desiring that he should cause men to be gathered together
  - to strengthen Helaman, or the armies of Helaman,
  + desiring that he should cause men to be gathered together to strengthen Helaman, or the armies of Helaman,
## helaman 1:17 (5 -> 4)
  - and did cause that they should march down to the land of Zarahemla
  - to battle against the Nephites.
  + and did cause that they should march down to the land of Zarahemla to battle against the Nephites.
## helaman 1:18 (3 -> 2)
  - for they had supposed that the Lamanites durst not come into the heart of their lands
  - to attack that great city Zarahemla.
  + for they had supposed that the Lamanites durst not come into the heart of their lands to attack that great city Zarahemla.
## helaman 5:14 (5 -> 4)
  - keeping the commandments of God,
  - to teach the word of God among all the people of Nephi,
  + keeping the commandments of God, to teach the word of God among all the people of Nephi,
## helaman 5:17 (7 -> 6)
  - and immediately returned to the Nephites
  - to endeavor to repair unto them the wrongs which they had done.
  + and immediately returned to the Nephites to endeavor to repair unto them the wrongs which they had done.
## helaman 6:6 (4 -> 3)
  - and also Nephi and Lehi went into the land northward,
  - to preach unto the people.
  + and also Nephi and Lehi went into the land northward, to preach unto the people.
## helaman 9:10 (3 -> 2)
  - And it came to pass that on the morrow the people did assemble themselves together
  - to mourn and to fast,
  + And it came to pass that on the morrow the people did assemble themselves together to mourn and to fast,
## helaman 16:3 (3 -> 2)
  - there were many more who did believe on his words, insomuch that they went away unto Nephi
  - to be baptized.
  + there were many more who did believe on his words, insomuch that they went away unto Nephi to be baptized.
## helaman 16:7 (6 -> 5)
  - And as they went forth
  - to lay their hands on him,
  + And as they went forth to lay their hands on him,
## 3_nephi 3:22 (6 -> 5)
  - until they had all gone forth to the place which had been appointed that they should gather themselves together,
  - to defend themselves against their enemies.
  + until they had all gone forth to the place which had been appointed that they should gather themselves together, to defend themselves against their enemies.
## 3_nephi 11:40 (7 -> 6)
  - and the gates of hell stand open
  - to receive such
  + and the gates of hell stand open to receive such
## mormon 3:7 (3 -> 2)
  - And it came to pass that in the three hundred and sixty and first year the Lamanites did come down to the city of Desolation
  - to battle against us;
  + And it came to pass that in the three hundred and sixty and first year the Lamanites did come down to the city of Desolation to battle against us;
## mormon 6:21 (7 -> 6)
  - and then ye must stand before the judgment-seat of Christ,
  - to be judged according to your works;
  + and then ye must stand before the judgment-seat of Christ, to be judged according to your works;
## ether 10:19 (6 -> 5)
  - Wherefore they did go into the land southward,
  - to hunt food for the people of the land,
  + Wherefore they did go into the land southward, to hunt food for the people of the land,
## ether 15:17 (5 -> 4)
  - And it came to pass that on the morrow they did go again
  - to battle, and great and terrible was that day;
  + And it came to pass that on the morrow they did go again to battle, and great and terrible was that day;
verses changed: 70
```

## 4. R7 round 2, on atu-method's two-lens audit of 7f7b740 (both lenses failed it)

Built (SEAM_R7INF, still off):
1. **Governor on the joined line** - checked after layout (the bc_failures shape, `r7_failures`): a hold
   is dropped when the governor ends on another line (Hel 5:14, 2 Ne 23:5, 23:9, Alma 8:30; R29 Excl. 5).
2. **The whole coordination** - no hold when any later purpose infinitive follows in the same clause,
   whatever its head, tag or "to": a conjunct that is a verb or carries its own "to" (Hel 9:10 "to mourn
   and to fast", "fast" tagged ADV), or any later "to" + verb before a clause with its own subject
   (Mosiah 5:5, Mosiah 21:31, Alma 43:26). Found on the way: a comma the parse hangs on the infinitive
   made its own "to" look like a later one (Mosiah 18:7 had lost its join); the infinitive's first word
   is now its first non-punctuation word.
3. **What it is: a join-default (a hold), as a21.** split_line skips a held seam unless the positive
   signs reach the threshold (2; 1 past the onset), or the line is forced past 25 words (`p is None`), as
   for every a21 site. The 18:32 / Alma 6:5 "tie" is that release: Alma 6:5's line is forced. The score's
   -2 is not what holds it; the join-default branch is.
4. **R7's own list** - `R7_MOTION` is now canon R7's closed `MOTION_VERBS`
   (`validate_rule_07_inf_merge_ud.py`), replacing the hand-written list: no lay, stand or enter, so
   "laying traps", "laying on his hands … to preside", "stand open" and "enter into a covenant … to do"
   (R29's noun-governor case) drop out.
5. **A later clause on the joined line** drops the hold: another sentence (1 Ne 11:34 "; for thus were
   the twelve"), a subject outside the infinitive's own words (where a clause with its own subject is
   never the infinitive's), or a clause coordinated with / set beside the governor or anything above it
   (Ether 15:17 "and great and terrible was that day": "day" a conj of "go", copula, no subject label).
6. **"as if"** opens an aside (Alma 45:18): no hold.
7. **Silent band and cap.** A held line past 26 words drops the hold (Mosiah 18:7, an anchor, is 26;
   under a73 "And it came to pass" is not counted, so Mormon 3:7 and Mosiah 7:2 are 24 and 23). The
   displacement veto, as m106's: a verse whose holds would move a break keeps its layout without them.
   Before it the silent band moved breaks in 5 verses (1 Ne 5:6, Mosiah 7:9, Mosiah 18:32, Alma 51:18,
   Alma 59:3); after it, none.

Calibration asserted (the switch refuses to run otherwise): joins Mosiah 18:32 and Alma 22:4 (canon's
example); leaves Hel 5:14, Mosiah 5:5, Hel 9:10, Ether 15:17, 1 Ne 11:34, Mosiah 18:25, Alma 45:18, Alma
43:26 exactly as laid out without it.

**Result:** read-aloud band 49 verses, every one a clean removal (25,482 -> 25,433), 0 added, 0 moved;
silent band 12 removals, 0 added, 0 moved; 0 parity mismatches; every anchor and must-not as before; the
default output unchanged. Mosiah 18:6, 18:7, 18:32 and Alma 22:4 join. Left to judgment, as the audit
said: Alma 49:25, Alma 5:15. Under-joins from wrong attachments (Mosiah 9:2, Alma 46:31, 52:17, 3 Ne 1:13)
are for after.

```
## 1_nephi 5:6 (4 -> 3)
  - while we journeyed in the wilderness up to the land of Jerusalem,
  - to obtain the record of the Jews.
  + while we journeyed in the wilderness up to the land of Jerusalem, to obtain the record of the Jews.
## 1_nephi 10:7 (2 -> 1)
  - And he spake also concerning a prophet who should come before the Messiah,
  - to prepare the way of the Lord--
  + And he spake also concerning a prophet who should come before the Messiah, to prepare the way of the Lord--
## 1_nephi 11:28 (5 -> 4)
  - and the multitudes were gathered together
  - to hear him;
  + and the multitudes were gathered together to hear him;
## 1_nephi 11:35 (6 -> 5)
  - yea, behold the house of Israel hath gathered together
  - to fight against the twelve apostles of the Lamb.
  + yea, behold the house of Israel hath gathered together to fight against the twelve apostles of the Lamb.
## 1_nephi 12:2 (5 -> 4)
  - And it came to pass that I beheld multitudes gathered together
  - to battle, one against the other;
  + And it came to pass that I beheld multitudes gathered together to battle, one against the other;
## 1_nephi 13:17 (2 -> 1)
  - And I beheld that their mother Gentiles were gathered together upon the waters, and upon the land also,
  - to battle against them.
  + And I beheld that their mother Gentiles were gathered together upon the waters, and upon the land also, to battle against them.
## 1_nephi 16:18 (6 -> 5)
  - And it came to pass that as I, Nephi, went forth
  - to slay food,
  + And it came to pass that as I, Nephi, went forth to slay food,
## 1_nephi 17:48 (11 -> 10)
  - and as they came forth
  - to lay their hands upon me
  + and as they came forth to lay their hands upon me
## jacob 2:8 (3 -> 2)
  - And it supposeth me that they have come up hither
  - to hear the pleasing word of God,
  + And it supposeth me that they have come up hither to hear the pleasing word of God,
## words_of_mormon 1:13 (6 -> 5)
  - And it came to pass also that the armies of the Lamanites came down out of the land of Nephi,
  - to battle against his people.
  + And it came to pass also that the armies of the Lamanites came down out of the land of Nephi, to battle against his people.
## mosiah 7:2 (2 -> 1)
  - And it came to pass that king Mosiah granted that sixteen of their strong men might go up to the land of Lehi-Nephi,
  - to inquire concerning their brethren.
  + And it came to pass that king Mosiah granted that sixteen of their strong men might go up to the land of Lehi-Nephi, to inquire concerning their brethren.
## mosiah 7:9 (7 -> 6)
  - who came up out of the land of Zarahemla
  - to inherit this land,
  + who came up out of the land of Zarahemla to inherit this land,
## mosiah 9:17 (4 -> 3)
  - Yea, in the strength of the Lord did we go forth
  - to battle against the Lamanites;
  + Yea, in the strength of the Lord did we go forth to battle against the Lamanites;
## mosiah 10:9 (6 -> 5)
  - should gather themselves together
  - to go to battle against the Lamanites;
  + should gather themselves together to go to battle against the Lamanites;
## mosiah 18:6 (2 -> 1)
  - And it came to pass that as many as believed him went thither
  - to hear his words.
  + And it came to pass that as many as believed him went thither to hear his words.
## mosiah 18:7 (5 -> 4)
  - And it came to pass after many days there were a goodly number gathered together at the place of Mormon,
  - to hear the words of Alma.
  + And it came to pass after many days there were a goodly number gathered together at the place of Mormon, to hear the words of Alma.
## mosiah 18:32 (6 -> 5)
  - Therefore on the day that they were assembling themselves together
  - to hear the word of the Lord
  + Therefore on the day that they were assembling themselves together to hear the word of the Lord
## mosiah 20:7 (4 -> 3)
  - and they went up to the land of Nephi
  - to destroy the people of Limhi.
  + and they went up to the land of Nephi to destroy the people of Limhi.
## mosiah 20:24 (5 -> 4)
  - Let us go forth
  - to meet my people, without arms;
  + Let us go forth to meet my people, without arms;
## mosiah 21:7 (4 -> 3)
  - and went forth against the Lamanites
  - to drive them out of their land.
  + and went forth against the Lamanites to drive them out of their land.
## mosiah 28:6 (4 -> 3)
  - if he should let his sons go up among the Lamanites
  - to preach the word.
  + if he should let his sons go up among the Lamanites to preach the word.
## alma 2:6 (3 -> 2)
  - And thus they did assemble themselves together
  - to cast in their voices concerning the matter;
  + And thus they did assemble themselves together to cast in their voices concerning the matter;
## alma 12:14 (9 -> 8)
  - to fall upon us
  - to hide us from his presence.
  + to fall upon us to hide us from his presence.
## alma 16:11 (6 -> 5)
  - And now so great was the scent thereof that the people did not go in
  - to possess the land of Ammonihah for many years.
  + And now so great was the scent thereof that the people did not go in to possess the land of Ammonihah for many years.
## alma 19:7 (6 -> 5)
  - Therefore, he went in
  - to see the king
  + Therefore, he went in to see the king
## alma 19:22 (6 -> 5)
  - and went forth that he might let it fall upon Ammon,
  - to slay him;
  + and went forth that he might let it fall upon Ammon, to slay him;
## alma 21:6 (8 -> 7)
  - and we do assemble ourselves together
  - to worship God.
  + and we do assemble ourselves together to worship God.
## alma 21:15 (4 -> 3)
  - And they went forth again
  - to declare the word,
  + And they went forth again to declare the word,
## alma 22:4 (4 -> 3)
  - he has gone to the land of Ishmael,
  - to teach the people of Lamoni.
  + he has gone to the land of Ishmael, to teach the people of Lamoni.
## alma 22:7 (9 -> 8)
  - and I have granted unto them that they should build sanctuaries, that they may assemble themselves together
  - to worship him.
  + and I have granted unto them that they should build sanctuaries, that they may assemble themselves together to worship him.
## alma 25:13 (5 -> 4)
  - and many of them came over
  - to dwell in the land of Ishmael and the land of Nephi,
  + and many of them came over to dwell in the land of Ishmael and the land of Nephi,
## alma 26:23 (4 -> 3)
  - we go up to the land of Nephi,
  - to preach unto our brethren, the Lamanites,
  + we go up to the land of Nephi, to preach unto our brethren, the Lamanites,
## alma 31:7 (5 -> 4)
  - and these are the names of those who went with him among the Zoramites,
  - to preach unto them the word.
  + and these are the names of those who went with him among the Zoramites, to preach unto them the word.
## alma 45:22 (4 -> 3)
  - Therefore, Helaman and his brethren went forth
  - to establish the church again in all the land,
  + Therefore, Helaman and his brethren went forth to establish the church again in all the land,
## alma 47:1 (8 -> 7)
  - that they should gather themselves together again
  - to go to battle against the Nephites.
  + that they should gather themselves together again to go to battle against the Nephites.
## alma 47:22 (6 -> 5)
  - Amalickiah caused that his servants should go forth
  - to meet the king.
  + Amalickiah caused that his servants should go forth to meet the king.
## alma 51:18 (5 -> 4)
  - insomuch that as they did lift their weapons of war
  - to fight against the men of Moroni
  + insomuch that as they did lift their weapons of war to fight against the men of Moroni
## alma 56:5 (3 -> 2)
  - and we have come forth
  - to defend our country.
  + and we have come forth to defend our country.
## alma 56:23 (7 -> 6)
  - therefore we were desirous, if they should pass by us,
  - to fall upon them in their rear,
  + therefore we were desirous, if they should pass by us, to fall upon them in their rear,
## alma 59:3 (4 -> 3)
  - desiring that he should cause men to be gathered together
  - to strengthen Helaman, or the armies of Helaman,
  + desiring that he should cause men to be gathered together to strengthen Helaman, or the armies of Helaman,
## helaman 1:17 (5 -> 4)
  - and did cause that they should march down to the land of Zarahemla
  - to battle against the Nephites.
  + and did cause that they should march down to the land of Zarahemla to battle against the Nephites.
## helaman 1:18 (3 -> 2)
  - for they had supposed that the Lamanites durst not come into the heart of their lands
  - to attack that great city Zarahemla.
  + for they had supposed that the Lamanites durst not come into the heart of their lands to attack that great city Zarahemla.
## helaman 6:6 (4 -> 3)
  - and also Nephi and Lehi went into the land northward,
  - to preach unto the people.
  + and also Nephi and Lehi went into the land northward, to preach unto the people.
## helaman 16:3 (3 -> 2)
  - there were many more who did believe on his words, insomuch that they went away unto Nephi
  - to be baptized.
  + there were many more who did believe on his words, insomuch that they went away unto Nephi to be baptized.
## helaman 16:7 (6 -> 5)
  - And as they went forth
  - to lay their hands on him,
  + And as they went forth to lay their hands on him,
## 3_nephi 3:22 (6 -> 5)
  - until they had all gone forth to the place which had been appointed that they should gather themselves together,
  - to defend themselves against their enemies.
  + until they had all gone forth to the place which had been appointed that they should gather themselves together, to defend themselves against their enemies.
## mormon 3:7 (3 -> 2)
  - And it came to pass that in the three hundred and sixty and first year the Lamanites did come down to the city of Desolation
  - to battle against us;
  + And it came to pass that in the three hundred and sixty and first year the Lamanites did come down to the city of Desolation to battle against us;
## mormon 8:3 (7 -> 6)
  - and I even remain alone
  - to write the sad tale of the destruction of my people.
  + and I even remain alone to write the sad tale of the destruction of my people.
## ether 10:19 (6 -> 5)
  - Wherefore they did go into the land southward,
  - to hunt food for the people of the land,
  + Wherefore they did go into the land southward, to hunt food for the people of the land,
verses changed: 49
```
