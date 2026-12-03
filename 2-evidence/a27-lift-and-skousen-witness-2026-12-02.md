# Lifting a27, and Skousen as a witness (2026-12-02)

Two questions from Stan, 2026-12-02: *"I'm becoming less convinced that if-then constructs need to be on a single line in most instances"* (decision **a72**), and whether Skousen's lines should become a weight in the matrix (decision **a71**). Nothing here is published.

## How this was measured

- **Simulation:** the w37 engine (`5-machinery/scripts/seam_sim.py`), read-aloud band, run twice: as it stands, and with `SEAM_A27=0`, which removes a27's fronted-*if* join-default and changes nothing else. The two comma-keyed rules of bf84e1b are **off** in both runs (framework: punctuation has zero force; being rebuilt).
- **Skousen:** his sense-lines (`data/text-files/v1-skousen-breaks/`, gitignored, local) as an **outside witness** (framework §2 step 4), on the 6,592 verses whose words match ours exactly (`5-machinery/scripts/skousen_witness.py`). **Counts only.** No list of his break positions is written here, and no line below is marked as agreeing with him: with the public text, that would reconstruct his arrangement.

## Lifting a27

- **140 verses change; +157 lines book-wide** (26,900 → 27,057).
- Every must-not case and every a19 join still holds, including Stan's Mosiah 2:21 join (*"…yet ye would be unprofitable servants"*).
- **Skousen breaks at 61% of the 157 added places.** For comparison, he breaks at 73% of the simulation's breaks overall (below).
- **The engine applies a27 more widely than the ruling.** a27 governs the seam between the *if*-part and its main clause. The engine also holds breaks *inside* the *if*-part ("for if he listeth to obey him, and remaineth / and dieth in his sins", Mosiah 2:33). Some of the 140 verses are those.

## Where Skousen breaks and the simulation does not

| | count |
|---|---|
| Skousen's breaks (word-identical verses) | 22,231 |
| … that the simulation also has | 14,800 (67%) |
| the simulation's breaks Skousen lacks | 5,463 |

The breaks he has and we lack, by the first word of his line:

| first word | count | share |
|---|---|---|
| that | 1,287 | 17.3% |
| which | 627 | 8.4% |
| and | 621 | 8.4% |
| for | 379 | 5.1% |
| who | 308 | 4.1% |
| to | 271 | 3.6% |
| because | 214 | 2.9% |
| in | 203 | 2.7% |
| the | 187 | 2.5% |
| according | 141 | 1.9% |
| insomuch | 122 | 1.6% |
| when | 117 | 1.6% |
| if | 42 | 0.6% |

**What it points at.** The largest gaps are the places our own rulings hold a join. Purpose *that*, reason *for* and *because*, and *insomuch* are the a21–a23 join-defaults; *which*, *who* and defining *that* are the relative-clause bar (w47, a70). This is a pointer, not a verdict: a witness measures and never activates (framework §2 step 4). It says where to look for a class we may be getting wrong.

## Every verse lifting a27 changes

Only the lines that differ are shown.

### 1 Nephi 4:34

| a27 kept (today) | a27 lifted |
|---|---|
| Therefore, if thou wilt go down into the wilderness to my father thou shalt have place with us. | Therefore, if thou wilt go down into the wilderness to my father<br>thou shalt have place with us. |

### 1 Nephi 7:15

| a27 kept (today) | a27 lifted |
|---|---|
| And now, if ye have choice, go up to the land, and remember the words which I speak unto you, that if ye go | And now, if ye have choice, go up to the land,<br>and remember the words which I speak unto you, that if ye go |

### 1 Nephi 10:18

| a27 kept (today) | a27 lifted |
|---|---|
| if it so be that they repent and come unto him. | if it so be that they repent<br>and come unto him. |

### 1 Nephi 16:3

| a27 kept (today) | a27 lifted |
|---|---|
| if ye were righteous and were willing to hearken to the truth, | if ye were righteous<br>and were willing to hearken to the truth, |

### 1 Nephi 17:3

| a27 kept (today) | a27 lifted |
|---|---|
| And if it so be that the children of men keep the commandments of God he doth nourish them, and strengthen them, and provide means | And if it so be that the children of men keep the commandments of God he doth nourish them,<br>and strengthen them,<br>and provide means |

### 1 Nephi 17:50

| a27 kept (today) | a27 lifted |
|---|---|
| If God had commanded me to do all things I could do them.<br>If he should command me that I should say unto this water, be thou earth, it should be earth; | If God had commanded me to do all things<br>I could do them.<br>If he should command me that I should say unto this water, be thou earth,<br>it should be earth; |

### 1 Nephi 17:51

| a27 kept (today) | a27 lifted |
|---|---|
| And now, if the Lord has such great power, and has wrought so many miracles among the children of men, | And now, if the Lord has such great power,<br>and has wrought so many miracles among the children of men, |

### 1 Nephi 22:31

| a27 kept (today) | a27 lifted |
|---|---|
| Wherefore, if ye shall be obedient to the commandments, and endure to the end, | Wherefore, if ye shall be obedient to the commandments,<br>and endure to the end, |

### 2 Nephi 1:28

| a27 kept (today) | a27 lifted |
|---|---|
| And if ye will hearken unto him I leave unto you a blessing, | And if ye will hearken unto him<br>I leave unto you a blessing, |

### 2 Nephi 2:11

| a27 kept (today) | a27 lifted |
|---|---|
| If not so, my firstborn in the wilderness, righteousness could not be brought to pass, neither wickedness, neither holiness nor misery, neither good nor bad. | If not so, my firstborn in the wilderness, righteousness could not be brought to pass,<br>neither wickedness, neither holiness nor misery,<br>neither good nor bad. |

### 2 Nephi 2:13

| a27 kept (today) | a27 lifted |
|---|---|
| And if there be no righteousness there be no happiness.<br>And if there be no righteousness nor happiness there be no punishment nor misery.<br>And if these things are not there is no God. | And if there be no righteousness<br>there be no happiness.<br>And if there be no righteousness nor happiness<br>there be no punishment nor misery.<br>And if these things are not<br>there is no God. |

### 2 Nephi 4:26

| a27 kept (today) | a27 lifted |
|---|---|
| if the Lord in his condescension unto the children of men hath visited men in so much mercy, | if the Lord in his condescension unto the children of men<br>hath visited men in so much mercy, |

### 2 Nephi 5:33

| a27 kept (today) | a27 lifted |
|---|---|
| And if my people desire to know the more particular part of the history of my people they must search mine other plates. | And if my people desire to know the more particular part of the history of my people<br>they must search mine other plates. |

### 2 Nephi 9:7

| a27 kept (today) | a27 lifted |
|---|---|
| And if so, this flesh must have laid down to rot and to crumble to its mother earth, | And if so, this flesh must have laid down to rot<br>and to crumble to its mother earth, |

### 2 Nephi 17:9

| a27 kept (today) | a27 lifted |
|---|---|
| If ye will not believe surely ye shall not be established. | If ye will not believe surely<br>ye shall not be established. |

### 2 Nephi 18:20

| a27 kept (today) | a27 lifted |
|---|---|
| and if they speak not according to this word, it is because there is no light in them. | and if they speak not according to this word,<br>it is because there is no light in them. |

### 2 Nephi 25:29

| a27 kept (today) | a27 lifted |
|---|---|
| and if ye do this ye shall in nowise be cast out. | and if ye do this<br>ye shall in nowise be cast out. |

### 2 Nephi 28:6

| a27 kept (today) | a27 lifted |
|---|---|
| if they shall say there is a miracle wrought by the hand of the Lord, believe it not; | if they shall say there is a miracle wrought by the hand of the Lord,<br>believe it not; |

### 2 Nephi 28:8

| a27 kept (today) | a27 lifted |
|---|---|
| and if it so be that we are guilty, God will beat us with a few stripes, | and if it so be that we are guilty,<br>God will beat us with a few stripes, |

### 2 Nephi 28:17

| a27 kept (today) | a27 lifted |
|---|---|
| But behold, if the inhabitants of the earth shall repent of their wickedness and abominations they shall not be destroyed, | But behold, if the inhabitants of the earth shall repent of their wickedness and abominations<br>they shall not be destroyed, |

### 2 Nephi 31:5

| a27 kept (today) | a27 lifted |
|---|---|
| And now, if the Lamb of God, he being holy, should have need to be baptized by water, | And now, if the Lamb of God, he being holy,<br>should have need to be baptized by water, |

### 2 Nephi 31:20

| a27 kept (today) | a27 lifted |
|---|---|
| Wherefore, if ye shall press forward, feasting upon the word of Christ, and endure to the end, behold, thus saith the Father: | Wherefore, if ye shall press forward,<br>feasting upon the word of Christ,<br>and endure to the end,<br>behold, thus saith the Father: |

### 2 Nephi 33:10

| a27 kept (today) | a27 lifted |
|---|---|
| And if ye shall believe in Christ ye will believe in these words, for they are the words of Christ, | And if ye shall believe in Christ<br>ye will believe in these words, for they are the words of Christ, |

### Jacob 1:4

| a27 kept (today) | a27 lifted |
|---|---|
| And if there were preaching which was sacred, or revelation which was great, or prophesying, | And if there were preaching which was sacred,<br>or revelation which was great, or prophesying, |

### Jacob 2:14

| a27 kept (today) | a27 lifted |
|---|---|
| and if ye persist in these things his judgments must speedily come unto you. | and if ye persist in these things<br>his judgments must speedily come unto you. |

### Jacob 2:30

| a27 kept (today) | a27 lifted |
|---|---|
| For if I will, saith the Lord of Hosts, raise up seed unto me, I will command my people; | For if I will, saith the Lord of Hosts, raise up seed unto me,<br>I will command my people; |

### Jacob 4:18

| a27 kept (today) | a27 lifted |
|---|---|
| if I do not, by any means, get shaken from my firmness in the Spirit, and stumble because of my over anxiety for you. | if I do not, by any means, get shaken from my firmness in the Spirit,<br>and stumble because of my over anxiety for you. |

### Jacob 5:18

| a27 kept (today) | a27 lifted |
|---|---|
| Now, if we had not grafted in these branches, the tree thereof would have perished. | Now, if we had not grafted in these branches,<br>the tree thereof would have perished. |

### Jacob 6:6

| a27 kept (today) | a27 lifted |
|---|---|
| Yea, today, if ye will hear his voice, harden not your hearts; for why will ye die? | Yea, today, if ye will hear his voice,<br>harden not your hearts; for why will ye die? |

### Jacob 7:9

| a27 kept (today) | a27 lifted |
|---|---|
| If there should be a Christ, I would not deny him; | If there should be a Christ,<br>I would not deny him; |

### Enos 1:13

| a27 kept (today) | a27 lifted |
|---|---|
| And now behold, this was the desire which I desired of him--that if it should so be, that my people, the Nephites, should fall into transgression, and by any means be destroyed, | And now behold, this was the desire which I desired of him--that if it should so be, that my people, the Nephites, should fall into transgression,<br>and by any means be destroyed, |

### Mosiah 2:18

| a27 kept (today) | a27 lifted |
|---|---|
| and if I, whom ye call your king, do labor to serve you, | and if I, whom ye call your king,<br>do labor to serve you, |

### Mosiah 2:31

| a27 kept (today) | a27 lifted |
|---|---|
| even so if ye shall keep the commandments of my son, or the commandments of God which shall be delivered unto you by him, | even so if ye shall keep the commandments of my son,<br>or the commandments of God which shall be delivered unto you by him, |

### Mosiah 2:33

| a27 kept (today) | a27 lifted |
|---|---|
| for if he listeth to obey him, and remaineth and dieth in his sins, | for if he listeth to obey him, and remaineth<br>and dieth in his sins, |

### Mosiah 2:38

| a27 kept (today) | a27 lifted |
|---|---|
| Therefore if that man repenteth not, and remaineth and dieth an enemy to God, | Therefore if that man repenteth not, and remaineth<br>and dieth an enemy to God, |

### Mosiah 4:22

| a27 kept (today) | a27 lifted |
|---|---|
| And if ye judge the man who putteth up his petition to you for your substance that he perish not, and condemn him, | And if ye judge the man who putteth up his petition to you for your substance that he perish not,<br>and condemn him, |

### Mosiah 4:24

| a27 kept (today) | a27 lifted |
|---|---|
| but if I had I would give. | but if I had<br>I would give. |

### Mosiah 7:30

| a27 kept (today) | a27 lifted |
|---|---|
| If my people shall sow filthiness they shall reap the chaff thereof in the whirlwind; | If my people shall sow filthiness<br>they shall reap the chaff thereof in the whirlwind; |

### Mosiah 7:31

| a27 kept (today) | a27 lifted |
|---|---|
| If my people shall sow filthiness they shall reap the east wind, which bringeth immediate destruction. | If my people shall sow filthiness<br>they shall reap the east wind,<br>which bringeth immediate destruction. |

### Mosiah 7:33

| a27 kept (today) | a27 lifted |
|---|---|
| if ye do this, he will, according to his own will and pleasure, deliver you out of bondage. | if ye do this,<br>he will, according to his own will and pleasure, deliver you out of bondage. |

### Mosiah 12:12

| a27 kept (today) | a27 lifted |
|---|---|
| if the wind bloweth, it is driven forth upon the face of the land. | if the wind bloweth,<br>it is driven forth upon the face of the land. |

### Mosiah 12:29

| a27 kept (today) | a27 lifted |
|---|---|
| If ye teach the law of Moses why do ye not keep it? Why do ye set your hearts upon riches? | If ye teach the law of Moses<br>why do ye not keep it? Why do ye set your hearts upon riches? |

### Mosiah 12:33

| a27 kept (today) | a27 lifted |
|---|---|
| I know if ye keep the commandments of God ye shall be saved; | I know if ye keep the commandments of God<br>ye shall be saved; |

### Mosiah 16:7

| a27 kept (today) | a27 lifted |
|---|---|
| And if Christ had not risen from the dead, or have broken the bands of death that the grave should have no victory, | And if Christ had not risen from the dead,<br>or have broken the bands of death that the grave should have no victory, |

### Mosiah 16:11

| a27 kept (today) | a27 lifted |
|---|---|
| and if they be evil, to the resurrection of endless damnation, being delivered up to the devil, who hath subjected them, | and if they be evil, to the resurrection of endless damnation, being delivered up to the devil,<br>who hath subjected them, |

### Mosiah 16:14

| a27 kept (today) | a27 lifted |
|---|---|
| Therefore, if ye teach the law of Moses, also teach that it is a shadow of those things which are to come-- | Therefore, if ye teach the law of Moses,<br>also teach that it is a shadow of those things which are to come-- |

### Mosiah 26:29

| a27 kept (today) | a27 lifted |
|---|---|
| and if he confess his sins before thee and me, and repenteth in the sincerity of his heart, | and if he confess his sins before thee and me,<br>and repenteth in the sincerity of his heart, |

### Mosiah 29:9

| a27 kept (today) | a27 lifted |
|---|---|
| And if my son should turn again to his pride and vain things | And if my son should turn again to his pride<br>and vain things |

### Alma 5:39

| a27 kept (today) | a27 lifted |
|---|---|
| And now if ye are not the sheep of the good shepherd, of what fold are ye? | And now if ye are not the sheep of the good shepherd,<br>of what fold are ye? |

### Alma 5:59

| a27 kept (today) | a27 lifted |
|---|---|
| And behold, if a wolf enter his flock doth he not drive him out? | And behold, if a wolf enter his flock<br>doth he not drive him out? |

### Alma 7:14

| a27 kept (today) | a27 lifted |
|---|---|
| if ye are not born again ye cannot inherit the kingdom of heaven; therefore come and be baptized unto repentance, | if ye are not born again<br>ye cannot inherit the kingdom of heaven;<br>therefore come and be baptized unto repentance, |

### Alma 9:11

| a27 kept (today) | a27 lifted |
|---|---|
| Yea, and if it had not been for his matchless power, and his mercy, | Yea, and if it had not been for his matchless power,<br>and his mercy, |

### Alma 9:28

| a27 kept (today) | a27 lifted |
|---|---|
| and if they have been evil they shall reap the damnation of their souls, according to the power and captivation of the devil. | and if they have been evil<br>they shall reap the damnation of their souls, according to the power and captivation of the devil. |

### Alma 12:23

| a27 kept (today) | a27 lifted |
|---|---|
| If thou eat thou shalt surely die. | If thou eat<br>thou shalt surely die. |

### Alma 13:4

| a27 kept (today) | a27 lifted |
|---|---|
| while, if it had not been for this they might have had as great privilege as their brethren. | while, if it had not been for this<br>they might have had as great privilege as their brethren. |

### Alma 13:20

| a27 kept (today) | a27 lifted |
|---|---|
| if ye will wrest them it shall be to your own destruction. | if ye will wrest them<br>it shall be to your own destruction. |

### Alma 14:20

| a27 kept (today) | a27 lifted |
|---|---|
| If ye have such great power why do ye not deliver yourselves? | If ye have such great power<br>why do ye not deliver yourselves? |

### Alma 15:8

| a27 kept (today) | a27 lifted |
|---|---|
| If thou believest in the redemption of Christ thou canst be healed. | If thou believest in the redemption of Christ<br>thou canst be healed. |

### Alma 18:21

| a27 kept (today) | a27 lifted |
|---|---|
| and if it were needed, I would guard thee with my armies; | and if it were needed,<br>I would guard thee with my armies; |

### Alma 18:43

| a27 kept (today) | a27 lifted |
|---|---|
| as if he were dead for the space of two days and two nights; | as if he were dead for the space of two days<br>and two nights; |

### Alma 20:17

| a27 kept (today) | a27 lifted |
|---|---|
| but if thou shouldst fall at this time, in thine anger, thy soul could not be saved. | but if thou shouldst fall at this time, in thine anger,<br>thy soul could not be saved. |

### Alma 20:23

| a27 kept (today) | a27 lifted |
|---|---|
| If thou wilt spare me I will grant unto thee | If thou wilt spare me<br>I will grant unto thee |

### Alma 22:6

| a27 kept (today) | a27 lifted |
|---|---|
| and if ye will not repent, ye shall be cast off at the last day? | and if ye will not repent,<br>ye shall be cast off at the last day? |

### Alma 22:16

| a27 kept (today) | a27 lifted |
|---|---|
| If thou desirest this thing, if thou wilt bow down before God, | If thou desirest this thing,<br>if thou wilt bow down before God, |

### Alma 22:18

| a27 kept (today) | a27 lifted |
|---|---|
| and if there is a God, and if thou art God, | and if there is a God,<br>and if thou art God, |

### Alma 24:16

| a27 kept (today) | a27 lifted |
|---|---|
| if our brethren seek to destroy us, behold, we will hide away our swords, | if our brethren seek to destroy us,<br>behold, we will hide away our swords, |

### Alma 27:8

| a27 kept (today) | a27 lifted |
|---|---|
| Yea, if the Lord saith unto us go, we will go down unto our brethren, | Yea, if the Lord saith unto us go,<br>we will go down unto our brethren, |

### Alma 27:10

| a27 kept (today) | a27 lifted |
|---|---|
| and if he saith unto us go, we will go; | and if he saith unto us go,<br>we will go; |

### Alma 30:10

| a27 kept (today) | a27 lifted |
|---|---|
| and if he robbed he was also punished;<br>and if he stole he was also punished; | and if he robbed<br>and if he stole |

### Alma 30:47

| a27 kept (today) | a27 lifted |
|---|---|
| therefore if thou shalt deny again, behold God shall smite thee, | therefore if thou shalt deny again,<br>behold God shall smite thee, |

### Alma 32:21

| a27 kept (today) | a27 lifted |
|---|---|
| therefore if ye have faith ye hope for things which are not seen, which are true. | therefore if ye have faith<br>ye hope for things which are not seen, which are true. |

### Alma 32:28

| a27 kept (today) | a27 lifted |
|---|---|
| Now, if ye give place, that a seed may be planted in your heart, behold, if it be a true seed, or a good seed, | Now, if ye give place, that a seed may be planted in your heart,<br>behold, if it be a true seed,<br>or a good seed, |

### Alma 33:14

| a27 kept (today) | a27 lifted |
|---|---|
| If ye have, how can ye disbelieve on the Son of God? | If ye have,<br>how can ye disbelieve on the Son of God? |

### Alma 34:11

| a27 kept (today) | a27 lifted |
|---|---|
| Now, if a man murdereth, behold will our law, which is just, take the life of his brother? | Now, if a man murdereth,<br>behold will our law, which is just, take the life of his brother? |

### Alma 36:9

| a27 kept (today) | a27 lifted |
|---|---|
| If thou wilt of thyself be destroyed, seek no more to destroy the church of God. | If thou wilt of thyself be destroyed,<br>seek no more to destroy the church of God. |

### Alma 37:12

| a27 kept (today) | a27 lifted |
|---|---|
| if I only say they are preserved for a wise purpose, which purpose is known unto God; | if I only say they are preserved<br>for a wise purpose, which purpose is known unto God; |

### Alma 37:13

| a27 kept (today) | a27 lifted |
|---|---|
| --but if ye keep not his commandments ye shall be cut off from his presence. | --but if ye keep not his commandments<br>ye shall be cut off from his presence. |

### Alma 37:37

| a27 kept (today) | a27 lifted |
|---|---|
| and if ye do these things, ye shall be lifted up at the last day. | and if ye do these things,<br>ye shall be lifted up at the last day. |

### Alma 37:40

| a27 kept (today) | a27 lifted |
|---|---|
| therefore, if they had faith to believe that God could cause that those spindles should point the way they should go, behold, it was done; | therefore, if they had faith to believe that God could cause that those spindles should point the way they should go,<br>behold, it was done; |

### Alma 37:46

| a27 kept (today) | a27 lifted |
|---|---|
| and if we will look we may live forever. | and if we will look<br>we may live forever. |

### Alma 38:6

| a27 kept (today) | a27 lifted |
|---|---|
| for if I had not been born of God I should not have known these things. | for if I had not been born of God<br>I should not have known these things. |

### Alma 41:4

| a27 kept (today) | a27 lifted |
|---|---|
| And if their works are evil they shall be restored unto them for evil. | And if their works are evil<br>they shall be restored unto them for evil. |

### Alma 41:6

| a27 kept (today) | a27 lifted |
|---|---|
| If he hath repented of his sins, and desired righteousness until the end of his days, even so he shall be rewarded unto righteousness. | If he hath repented of his sins, and desired righteousness until the end of his days,<br>even so he shall be rewarded unto righteousness. |

### Alma 42:5

| a27 kept (today) | a27 lifted |
|---|---|
| For behold, if Adam had put forth his hand immediately, and partaken of the tree of life, | For behold, if Adam had put forth his hand immediately,<br>and partaken of the tree of life, |

### Alma 42:28

| a27 kept (today) | a27 lifted |
|---|---|
| If he has desired to do evil, and has not repented in his days, | If he has desired to do evil,<br>and has not repented in his days, |

### Alma 43:11

| a27 kept (today) | a27 lifted |
|---|---|
| --therefore, if they should fall into the hands of the Lamanites they would be destroyed. | --therefore, if they should fall into the hands of the Lamanites<br>they would be destroyed. |

### Alma 44:6

| a27 kept (today) | a27 lifted |
|---|---|
| if ye will go your way and come not again to war against us. | if ye will go your way<br>and come not again to war against us. |

### Alma 46:5

| a27 kept (today) | a27 lifted |
|---|---|
| that if they would support him and establish him to be their king | that if they would support him<br>and establish him to be their king |

### Alma 46:21

| a27 kept (today) | a27 lifted |
|---|---|
| if they should transgress the commandments of God, or fall into transgression, | if they should transgress the commandments of God,<br>or fall into transgression, |

### Alma 52:37

| a27 kept (today) | a27 lifted |
|---|---|
| If ye will bring forth your weapons of war and deliver them up, behold we will forbear shedding your blood. | If ye will bring forth your weapons of war and deliver them up,<br>behold we will forbear shedding your blood. |

### Alma 54:12

| a27 kept (today) | a27 lifted |
|---|---|
| And behold, if ye do not this, I will come against you with my armies; | And behold, if ye do not this,<br>I will come against you with my armies; |

### Alma 54:21

| a27 kept (today) | a27 lifted |
|---|---|
| but if it so be that there is such a being, we know not but that he hath made us as well as you. | but if it so be that there is such a being,<br>we know not but that he hath made us as well as you. |

### Alma 60:11

| a27 kept (today) | a27 lifted |
|---|---|
| Behold, if ye have supposed this ye have supposed in vain. | Behold, if ye have supposed this<br>ye have supposed in vain. |

### Alma 60:27

| a27 kept (today) | a27 lifted |
|---|---|
| yea, if there be even a spark of freedom remaining, behold I will stir up insurrections among you, | yea, if there be even a spark of freedom remaining,<br>behold I will stir up insurrections among you, |

### Alma 60:33

| a27 kept (today) | a27 lifted |
|---|---|
| If those whom ye have appointed your governors do not repent of their sins and iniquities, ye shall go up to battle against them. | If those whom ye have appointed your governors do not repent of their sins and iniquities,<br>ye shall go up to battle against them. |

### Alma 61:11

| a27 kept (today) | a27 lifted |
|---|---|
| if they would not rise up in rebellion and take the sword against us. | if they would not rise up in rebellion<br>and take the sword against us. |

### Helaman 5:12

| a27 kept (today) | a27 lifted |
|---|---|
| whereon if men build they cannot fall. | whereon if men build<br>they cannot fall. |

### Helaman 11:14

| a27 kept (today) | a27 lifted |
|---|---|
| If this people repent I will spare them. | If this people repent<br>I will spare them. |

### Helaman 11:16

| a27 kept (today) | a27 lifted |
|---|---|
| And if so, O Lord, thou canst bless them according to thy words which thou hast said. | And if so, O Lord,<br>thou canst bless them according to thy words which thou hast said. |

### Helaman 13:26

| a27 kept (today) | a27 lifted |
|---|---|
| if a prophet come among you and declareth unto you the word of the Lord, which testifieth of your sins and iniquities, | if a prophet come among you<br>and declareth unto you the word of the Lord, which testifieth of your sins and iniquities, |

### Helaman 13:27

| a27 kept (today) | a27 lifted |
|---|---|
| --and if a man shall come among you and say this, ye will receive him, and say that he is a prophet. | --and if a man shall come among you<br>and say this, ye will receive him,<br>and say that he is a prophet. |

### Helaman 14:29

| a27 kept (today) | a27 lifted |
|---|---|
| and also if they are condemned they bring upon themselves their own condemnation. | and also if they are condemned<br>they bring upon themselves their own condemnation. |

### Helaman 15:17

| a27 kept (today) | a27 lifted |
|---|---|
| If they will not repent, and observe to do my will, I will utterly destroy them, saith the Lord, | If they will not repent, and observe to do my will,<br>I will utterly destroy them,<br>saith the Lord, |

### Helaman 16:18

| a27 kept (today) | a27 lifted |
|---|---|
| if so, and he be the Son of God, the Father of heaven and of earth, | if so, and he be the Son of God,<br>the Father of heaven and of earth, |

### 3 Nephi 3:4

| a27 kept (today) | a27 lifted |
|---|---|
| therefore if they should come down against you they would visit you with utter destruction. | therefore if they should come down against you<br>they would visit you with utter destruction. |

### 3 Nephi 3:8

| a27 kept (today) | a27 lifted |
|---|---|
| if ye will do this, with an oath, ye shall not be destroyed; | if ye will do this, with an oath,<br>ye shall not be destroyed; |

### 3 Nephi 12:13

| a27 kept (today) | a27 lifted |
|---|---|
| but if the salt shall lose its savor wherewith shall the earth be salted? | but if the salt shall lose its savor<br>wherewith shall the earth be salted? |

### 3 Nephi 12:23

| a27 kept (today) | a27 lifted |
|---|---|
| Therefore, if ye shall come unto me, or shall desire to come unto me, | Therefore, if ye shall come unto me,<br>or shall desire to come unto me, |

### 3 Nephi 13:14

| a27 kept (today) | a27 lifted |
|---|---|
| For, if ye forgive men their trespasses your heavenly Father will also forgive you; | For, if ye forgive men their trespasses<br>your heavenly Father will also forgive you; |

### 3 Nephi 14:9

| a27 kept (today) | a27 lifted |
|---|---|
| who, if his son ask bread, will give him a stone? | who, if his son ask bread,<br>will give him a stone? |

### 3 Nephi 14:10

| a27 kept (today) | a27 lifted |
|---|---|
| Or if he ask a fish, will he give him a serpent? | Or if he ask a fish,<br>will he give him a serpent? |

### 3 Nephi 14:11

| a27 kept (today) | a27 lifted |
|---|---|
| If ye then, being evil, know how to give good gifts unto your children, | If ye then, being evil, know how<br>to give good gifts unto your children, |

### 3 Nephi 16:4

| a27 kept (today) | a27 lifted |
|---|---|
| that if it so be that my people at Jerusalem, they who have seen me and been with me in my ministry, | that if it so be that my people at Jerusalem,<br>they who have seen me and been with me in my ministry, |

### 3 Nephi 16:15

| a27 kept (today) | a27 lifted |
|---|---|
| But if they will not turn unto me, and hearken unto my voice, | But if they will not turn unto me,<br>and hearken unto my voice, |

### 3 Nephi 18:29

| a27 kept (today) | a27 lifted |
|---|---|
| therefore if ye know that a man is unworthy to eat and drink of my flesh and blood | therefore if ye know that a man is unworthy to eat<br>and drink of my flesh and blood |

### 3 Nephi 20:16

| a27 kept (today) | a27 lifted |
|---|---|
| who, if he goeth through both treadeth down and teareth in pieces, and none can deliver. | who, if he goeth through both treadeth down and teareth in pieces,<br>and none can deliver. |

### 3 Nephi 21:12

| a27 kept (today) | a27 lifted |
|---|---|
| who, if he go through both treadeth down and teareth in pieces, and none can deliver. | who, if he go through both treadeth down and teareth in pieces,<br>and none can deliver. |

### 3 Nephi 26:5

| a27 kept (today) | a27 lifted |
|---|---|
| If they be good, to the resurrection of everlasting life; and if they be evil, | If they be good, to the resurrection of everlasting life;<br>and if they be evil, |

### 3 Nephi 27:11

| a27 kept (today) | a27 lifted |
|---|---|
| But if it be not built upon my gospel, and is built upon the works of men, or upon the works of the devil, | But if it be not built upon my gospel,<br>and is built upon the works of men,<br>or upon the works of the devil, |

### 3 Nephi 29:4

| a27 kept (today) | a27 lifted |
|---|---|
| if ye shall spurn at his doings he will cause that it shall soon overtake you. | if ye shall spurn at his doings<br>he will cause that it shall soon overtake you. |

### Mormon 9:10

| a27 kept (today) | a27 lifted |
|---|---|
| And now, if ye have imagined up unto yourselves a god who doth vary, | And now, if ye have imagined up unto yourselves<br>a god who doth vary, |

### Mormon 9:29

| a27 kept (today) | a27 lifted |
|---|---|
| and if ye do this, and endure to the end, | and if ye do this,<br>and endure to the end, |

### Ether 2:12

| a27 kept (today) | a27 lifted |
|---|---|
| if they will but serve the God of the land, who is Jesus Christ, who hath been manifested by the things which we have written. | if they will but serve the God of the land, who is Jesus Christ,<br>who hath been manifested by the things which we have written. |

### Ether 5:5

| a27 kept (today) | a27 lifted |
|---|---|
| And if it so be that they repent and come unto the Father in the name of Jesus, | And if it so be that they repent<br>and come unto the Father in the name of Jesus, |

### Ether 12:27

| a27 kept (today) | a27 lifted |
|---|---|
| And if men come unto me I will show unto them their weakness.<br>for if they humble themselves before me, and have faith in me, | And if men come unto me<br>I will show unto them their weakness.<br>for if they humble themselves before me,<br>and have faith in me, |

### Moroni 7:6

| a27 kept (today) | a27 lifted |
|---|---|
| for if he offereth a gift, or prayeth unto God, | for if he offereth a gift,<br>or prayeth unto God, |

### Moroni 7:8

| a27 kept (today) | a27 lifted |
|---|---|
| For behold, if a man being evil giveth a gift, he doeth it grudgingly; | For behold, if a man being evil giveth a gift,<br>he doeth it grudgingly; |

### Moroni 7:11

| a27 kept (today) | a27 lifted |
|---|---|
| and if he follow Christ he cannot be a servant of the devil. | and if he follow Christ<br>he cannot be a servant of the devil. |

### Moroni 7:19

| a27 kept (today) | a27 lifted |
|---|---|
| and if ye will lay hold upon every good thing, and condemn it not, ye certainly will be a child of Christ. | and if ye will lay hold upon every good thing,<br>and condemn it not,<br>ye certainly will be a child of Christ. |

### Moroni 7:33

| a27 kept (today) | a27 lifted |
|---|---|
| If ye will have faith in me ye shall have power to do whatsoever thing is expedient in me. | If ye will have faith in me<br>ye shall have power to do whatsoever thing<br>is expedient in me. |

### Moroni 7:35

| a27 kept (today) | a27 lifted |
|---|---|
| and if they are true has the day of miracles ceased? | and if they are true<br>has the day of miracles ceased? |

### Moroni 8:5

| a27 kept (today) | a27 lifted |
|---|---|
| For, if I have learned the truth, there have been disputations among you concerning the baptism of your little children. | For, if I have learned the truth,<br>there have been disputations among you concerning the baptism of your little children. |

### Moroni 8:12

| a27 kept (today) | a27 lifted |
|---|---|
| if not so, God is a partial God, and also a changeable God, | if not so, God is a partial God,<br>and also a changeable God, |

### Moroni 8:13

| a27 kept (today) | a27 lifted |
|---|---|
| Wherefore, if little children could not be saved without baptism, these must have gone to an endless hell. | Wherefore, if little children could not be saved without baptism,<br>these must have gone to an endless hell. |

### Moroni 10:4

| a27 kept (today) | a27 lifted |
|---|---|
| and if ye shall ask with a sincere heart, with real intent, having faith in Christ, | and if ye shall ask<br>with a sincere heart, with real intent, having faith in Christ, |

### Moroni 10:20

| a27 kept (today) | a27 lifted |
|---|---|
| and if there must be hope there must also be charity. | and if there must be hope<br>there must also be charity. |

### Moroni 10:23

| a27 kept (today) | a27 lifted |
|---|---|
| If ye have faith ye can do all things which are expedient unto me. | If ye have faith<br>ye can do all things which are expedient unto me. |

### Moroni 10:25

| a27 kept (today) | a27 lifted |
|---|---|
| if this be the case; for there shall be none that doeth good among you, no not one. | if this be the case; for there shall be none that doeth good among you,<br>no not one. |

### Moroni 10:32

| a27 kept (today) | a27 lifted |
|---|---|
| and if by the grace of God ye are perfect in Christ, ye can in nowise deny the power of God. | and if by the grace of God ye are perfect in Christ,<br>ye can in nowise deny the power of God. |

### Moroni 10:33

| a27 kept (today) | a27 lifted |
|---|---|
| And again, if ye by the grace of God are perfect in Christ, and deny not his power, | And again, if ye by the grace of God are perfect in Christ,<br>and deny not his power, |

