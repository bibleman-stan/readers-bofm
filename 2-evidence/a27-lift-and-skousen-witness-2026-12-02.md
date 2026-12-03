# Lifting a27, and Skousen as a witness (2026-12-02)

Two questions from Stan, 2026-12-02: *"I'm becoming less convinced that if-then constructs need to be on a single line in most instances"* (decision **a72**), and whether Skousen's lines should become a weight in the matrix (decision **a71**). Nothing here is published.

## How this was measured

- **Simulation:** the w37 engine (`5-machinery/scripts/seam_sim.py`), read-aloud band, at the state of this commit (a27 applied at its own seam only, f6a2b76; the w60 rebuild of D4 and the participle seam). It was run twice: as it stands, and with `SEAM_A27=0`, which removes a27's fronted-*if* join-default and changes nothing else.
- **Skousen:** his sense-lines (`data/text-files/v1-skousen-breaks/`, gitignored, local) as an **outside witness** (framework §2 step 4), on the 6,592 verses whose words match ours exactly (`5-machinery/scripts/skousen_witness.py`). **Counts only.** No list of his break positions is written here, and no line below is marked as agreeing with him: with the public text, that would reconstruct his arrangement.

## Lifting a27

- **110 verses change; +114 lines book-wide** (26,996 → 27,110). No verse loses a line.
- Every must-not case and every a19 join still holds, including Stan's Mosiah 2:21 join (*"…yet ye would be unprofitable servants"*). Stan's Mosiah 18 layouts are all still met.
- **Skousen breaks at 63% of the 117 added places.** For comparison, he breaks at 73% of the simulation's breaks overall (below).
- **Both halves short.** The wiki asked for this check (Croft's spoken data, below). Of the 114 added breaks that split one line into two, 10 have both halves under 6 words:
  - Mosiah 4:24 *but if I had / I would give.*
  - Alma 12:23 *If thou eat / thou shalt surely die.*
  - Alma 18:21 *whatsoever thou desirest / I will give unto thee;*
  - Alma 20:23 *If thou wilt spare me / I will grant unto thee*
  - Alma 30:10 *and if he robbed / he was also punished;* and *and if he stole / he was also punished;*
  - Alma 37:46 *and if we will look / we may live forever.*
  - Helaman 5:12 *whereon if men build / they cannot fall.*
  - Helaman 11:14 *If this people repent / I will spare them.*
  - 2 Ne 9:24 *and endure to the end, / they must be damned;* (the end of a longer *if*-part)
- *Fixed already, whatever is decided:* a27's code used to hold breaks **inside** the *if*-part too ("for if he listeth to obey him, and remaineth / and dieth in his sins", Mosiah 2:33), and missed real sites where *if* stood later in a line. It now acts only at the seam a27 names (f6a2b76: 62 verses gain lines, 23 lose one, net +44).

## The wiki's reading (atu-nlp-wiki, read in its raw sources, 2026-12-02)

**For lifting:**
- Scheppers p.75: *"Subordinate clauses introduced by relative pronouns, indirect interrogatives or subordinating conjunctions seem to be cola by default."*
- A fronted conditional is a point of departure: Levinsohn's "conditional point of departure" (James 1:5), and his situation parameter names discontinuities of "conditions". The *if* / main break is therefore both a clause seam (S-a) and a seam after a fronted element (S-d).
- *Caveat (w54):* the time-and-place point scores the break *before* a frame, so the break after the *if*-clause gets no extra point. It stands on the ordinary clause default, which is what lifting gives it.

**For joining short ones:**
- Croft's spoken data, via Scheppers p.30: *"Other complex constructions (clefts, conditionals ...) 29% broken"*. About 7 in 10 conversational conditionals are one unit.
- Scheppers p.31 n.38: *"Two clauses within a single IU are rare and mostly restricted to cases in which both are short. The most frequent types of patterns are … (ii) conditioned clause + conditional clause (e.g. 'I will if I can')."*

**The wiki's conclusion:** the sources support lifting, provided short pairs are still joined by size and not by a construction rule. The size-first engine does that in most cases (Mosiah 2:21 still joins); the 10 pairs above are where it does not. **No theory objection to lifting. The decision is Stan's.**

## Where Skousen breaks and the simulation does not

| | count |
|---|---|
| Skousen's breaks (word-identical verses) | 22,231 |
| … that the simulation also has | 14,862 (67%) |
| the simulation's breaks Skousen lacks | 5,497 |

The breaks he has and we lack, by the first word of his line:

| first word | count | share |
|---|---|---|
| that | 1,288 | 17.5% |
| which | 627 | 8.5% |
| and | 602 | 8.2% |
| for | 376 | 5.1% |
| who | 306 | 4.2% |
| to | 269 | 3.7% |
| because | 214 | 2.9% |
| in | 200 | 2.7% |
| the | 186 | 2.5% |
| according | 141 | 1.9% |
| insomuch | 122 | 1.7% |
| when | 117 | 1.6% |
| if | 41 | 0.6% |

**What it points at.** The largest gaps are places where our own rulings hold a join. Purpose *that*, reason *for* and *because*, and *insomuch* are the a21–a23 join-defaults. *Which*, *who* and defining *that* fall under the relative-clause bar (w47, a70). This is a pointer, not a verdict: a witness measures and never activates (framework §2 step 4). It shows where to look for a class we may be getting wrong.

## Every verse lifting a27 changes

Only the lines that differ are shown.

### 1 Nephi 4:32

| a27 kept (today) | a27 lifted |
|---|---|
| even so that if he would hearken unto our words, we would spare his life. | even so that if he would hearken unto our words,<br>we would spare his life. |

### 1 Nephi 4:34

| a27 kept (today) | a27 lifted |
|---|---|
| Therefore, if thou wilt go down into the wilderness to my father thou shalt have place with us. | Therefore, if thou wilt go down into the wilderness to my father<br>thou shalt have place with us. |

### 1 Nephi 7:15

| a27 kept (today) | a27 lifted |
|---|---|
| Now behold, I say unto you that if ye will return unto Jerusalem ye shall also perish with them. | Now behold, I say unto you that if ye will return unto Jerusalem<br>ye shall also perish with them. |

### 1 Nephi 14:5

| a27 kept (today) | a27 lifted |
|---|---|
| Thou hast beheld that if the Gentiles repent it shall be well with them; | Thou hast beheld that if the Gentiles repent<br>it shall be well with them; |

### 1 Nephi 15:11

| a27 kept (today) | a27 lifted |
|---|---|
| believing that ye shall receive, with diligence in keeping my commandments, surely these things shall be made known unto you. | believing that ye shall receive, with diligence in keeping my commandments,<br>surely these things shall be made known unto you. |

### 1 Nephi 17:50

| a27 kept (today) | a27 lifted |
|---|---|
| If God had commanded me to do all things I could do them.<br>If he should command me that I should say unto this water, be thou earth, it should be earth; | If God had commanded me to do all things<br>I could do them.<br>If he should command me that I should say unto this water, be thou earth,<br>it should be earth; |

### 2 Nephi 1:28

| a27 kept (today) | a27 lifted |
|---|---|
| And if ye will hearken unto him I leave unto you a blessing, | And if ye will hearken unto him<br>I leave unto you a blessing, |

### 2 Nephi 2:11

| a27 kept (today) | a27 lifted |
|---|---|
| wherefore, if it should be one body it must needs remain as dead, | wherefore, if it should be one body<br>it must needs remain as dead, |

### 2 Nephi 2:13

| a27 kept (today) | a27 lifted |
|---|---|
| And if there be no righteousness there be no happiness.<br>And if there be no righteousness nor happiness there be no punishment nor misery.<br>And if these things are not there is no God. | And if there be no righteousness<br>there be no happiness.<br>And if there be no righteousness nor happiness<br>there be no punishment nor misery.<br>And if these things are not<br>there is no God. |

### 2 Nephi 4:5

| a27 kept (today) | a27 lifted |
|---|---|
| for behold, I know that if ye are brought up in the way ye should go ye will not depart from it. | for behold, I know that if ye are brought up in the way ye should go<br>ye will not depart from it. |

### 2 Nephi 5:33

| a27 kept (today) | a27 lifted |
|---|---|
| And if my people desire to know the more particular part of the history of my people they must search mine other plates. | And if my people desire to know the more particular part of the history of my people<br>they must search mine other plates. |

### 2 Nephi 9:24

| a27 kept (today) | a27 lifted |
|---|---|
| and endure to the end, they must be damned; | and endure to the end,<br>they must be damned; |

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
| and if it so be that we are guilty, God will beat us<br>with a few stripes, | and if it so be that we are guilty,<br>God will beat us with a few stripes, |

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
| Wherefore, if ye shall press forward, feasting upon the word of Christ, | Wherefore, if ye shall press forward,<br>feasting upon the word of Christ, |

### 2 Nephi 33:10

| a27 kept (today) | a27 lifted |
|---|---|
| And if ye shall believe in Christ ye will believe in these words, for they are the words of Christ, | And if ye shall believe in Christ<br>ye will believe in these words, for they are the words of Christ, |

### Jacob 2:14

| a27 kept (today) | a27 lifted |
|---|---|
| and if ye persist in these things his judgments must speedily come unto you. | and if ye persist in these things<br>his judgments must speedily come unto you. |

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

### Mosiah 2:18

| a27 kept (today) | a27 lifted |
|---|---|
| and if I, whom ye call your king, do labor to serve you, | and if I, whom ye call your king,<br>do labor to serve you, |

### Mosiah 2:19

| a27 kept (today) | a27 lifted |
|---|---|
| and yet has been in the service of God, do merit any thanks from you, | and yet has been in the service of God,<br>do merit any thanks from you, |

### Mosiah 2:22

| a27 kept (today) | a27 lifted |
|---|---|
| and he has promised you that if ye would keep his commandments ye should prosper in the land; | and he has promised you that if ye would keep his commandments<br>ye should prosper in the land; |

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
| If my people shall sow filthiness they shall reap the east wind, | If my people shall sow filthiness<br>they shall reap the east wind, |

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

### Mosiah 16:14

| a27 kept (today) | a27 lifted |
|---|---|
| Therefore, if ye teach the law of Moses, also teach that it is a shadow of those things which are to come-- | Therefore, if ye teach the law of Moses,<br>also teach that it is a shadow of those things which are to come-- |

### Alma 5:28

| a27 kept (today) | a27 lifted |
|---|---|
| I say unto you, if ye are not ye are not prepared to meet God. | I say unto you, if ye are not<br>ye are not prepared to meet God. |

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
| if ye are not born again ye cannot inherit the kingdom of heaven; | if ye are not born again<br>ye cannot inherit the kingdom of heaven; |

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
| whatsoever thou desirest I will give unto thee;<br>and if it were needed, I would guard thee with my armies; | whatsoever thou desirest<br>I will give unto thee;<br>and if it were needed,<br>I would guard thee with my armies; |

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
| And also, what is this that Ammon said--If ye will repent ye shall be saved,<br>and if ye will not repent, ye shall be cast off at the last day? | And also, what is this that Ammon said--If ye will repent<br>ye shall be saved,<br>and if ye will not repent,<br>ye shall be cast off at the last day? |

### Alma 22:18

| a27 kept (today) | a27 lifted |
|---|---|
| and if there is a God, and if thou art God, | and if there is a God,<br>and if thou art God, |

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
| Now, if ye give place, that a seed may be planted in your heart, behold, if it be a true seed,<br>if ye do not cast it out by your unbelief, that ye will resist the Spirit of the Lord, | Now, if ye give place, that a seed may be planted in your heart,<br>behold, if it be a true seed,<br>if ye do not cast it out by your unbelief,<br>that ye will resist the Spirit of the Lord, |

### Alma 32:37

| a27 kept (today) | a27 lifted |
|---|---|
| And now behold, if ye nourish it with much care it will get root, | And now behold, if ye nourish it with much care<br>it will get root, |

### Alma 33:2

| a27 kept (today) | a27 lifted |
|---|---|
| But behold, I say unto you, if ye suppose that ye cannot worship God, ye do greatly err, | But behold, I say unto you, if ye suppose that ye cannot worship God,<br>ye do greatly err, |

### Alma 33:14

| a27 kept (today) | a27 lifted |
|---|---|
| If ye have, how can ye disbelieve on the Son of God? | If ye have,<br>how can ye disbelieve on the Son of God? |

### Alma 34:11

| a27 kept (today) | a27 lifted |
|---|---|
| Now, if a man murdereth, behold will our law, which is just, take the life of his brother? | Now, if a man murdereth,<br>behold will our law, which is just, take the life of his brother? |

### Alma 36:5

| a27 kept (today) | a27 lifted |
|---|---|
| Now, behold, I say unto you, if I had not been born of God I should not have known these things; | Now, behold, I say unto you, if I had not been born of God<br>I should not have known these things; |

### Alma 36:9

| a27 kept (today) | a27 lifted |
|---|---|
| If thou wilt of thyself be destroyed, seek no more to destroy the church of God. | If thou wilt of thyself be destroyed,<br>seek no more to destroy the church of God. |

### Alma 37:5

| a27 kept (today) | a27 lifted |
|---|---|
| And now behold, if they are kept they must retain their brightness; | And now behold, if they are kept<br>they must retain their brightness; |

### Alma 37:13

| a27 kept (today) | a27 lifted |
|---|---|
| --but if ye keep not his commandments ye shall be cut off from his presence. | --but if ye keep not his commandments<br>ye shall be cut off from his presence. |

### Alma 37:22

| a27 kept (today) | a27 lifted |
|---|---|
| therefore the Lord said, if they did not repent they should be destroyed from off the face of the earth. | therefore the Lord said, if they did not repent<br>they should be destroyed from off the face of the earth. |

### Alma 37:37

| a27 kept (today) | a27 lifted |
|---|---|
| and if ye do these things, ye shall be lifted up at the last day. | and if ye do these things,<br>ye shall be lifted up at the last day. |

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

### Alma 42:11

| a27 kept (today) | a27 lifted |
|---|---|
| (laying it aside) as soon as they were dead | (laying it aside)<br>as soon as they were dead |

### Alma 43:10

| a27 kept (today) | a27 lifted |
|---|---|
| into the hands of the Lamanites, that whosoever should worship God in spirit | into the hands of the Lamanites,<br>that whosoever should worship God in spirit |

### Alma 43:11

| a27 kept (today) | a27 lifted |
|---|---|
| --therefore, if they should fall into the hands of the Lamanites they would be destroyed. | --therefore, if they should fall into the hands of the Lamanites<br>they would be destroyed. |

### Alma 52:37

| a27 kept (today) | a27 lifted |
|---|---|
| If ye will bring forth your weapons of war<br>and deliver them up, behold we will forbear shedding your blood. | If ye will bring forth your weapons of war and deliver them up,<br>behold we will forbear shedding your blood. |

### Alma 54:12

| a27 kept (today) | a27 lifted |
|---|---|
| And behold, if ye do not this, I will come against you with my armies; | And behold, if ye do not this,<br>I will come against you with my armies; |

### Alma 54:21

| a27 kept (today) | a27 lifted |
|---|---|
| but if it so be that there is such a being, we know not but that he hath made us as well as you. | but if it so be that there is such a being,<br>we know not but that he hath made us as well as you. |

### Alma 56:47

| a27 kept (today) | a27 lifted |
|---|---|
| yea, they had been taught by their mothers, that if they did not doubt, God would deliver them. | yea, they had been taught by their mothers, that if they did not doubt,<br>God would deliver them. |

### Alma 60:11

| a27 kept (today) | a27 lifted |
|---|---|
| Behold, if ye have supposed this ye have supposed in vain. | Behold, if ye have supposed this<br>ye have supposed in vain. |

### Alma 60:12

| a27 kept (today) | a27 lifted |
|---|---|
| I say unto you, if ye have supposed this ye have supposed in vain; | I say unto you, if ye have supposed this<br>ye have supposed in vain; |

### Alma 60:27

| a27 kept (today) | a27 lifted |
|---|---|
| yea, if there be even a spark of freedom remaining, behold I will stir up insurrections among you, | yea, if there be even a spark of freedom remaining,<br>behold I will stir up insurrections among you, |

### Alma 60:33

| a27 kept (today) | a27 lifted |
|---|---|
| If those whom ye have appointed your governors do not repent of their sins and iniquities, ye shall go up to battle against them. | If those whom ye have appointed your governors do not repent of their sins and iniquities,<br>ye shall go up to battle against them. |

### Helaman 5:12

| a27 kept (today) | a27 lifted |
|---|---|
| whereon if men build they cannot fall. | whereon if men build<br>they cannot fall. |

### Helaman 6:27

| a27 kept (today) | a27 lifted |
|---|---|
| that if he would murder his brother<br>Abel it should not be known unto the world. | that if he would murder his brother Abel<br>it should not be known unto the world. |

### Helaman 8:9

| a27 kept (today) | a27 lifted |
|---|---|
| Yea, and behold, if he had not been a prophet he could not have testified concerning those things. | Yea, and behold, if he had not been a prophet<br>he could not have testified concerning those things. |

### Helaman 11:14

| a27 kept (today) | a27 lifted |
|---|---|
| If this people repent I will spare them. | If this people repent<br>I will spare them. |

### Helaman 13:25

| a27 kept (today) | a27 lifted |
|---|---|
| If our days had been in the days of our fathers of old, we would not have slain the prophets; | If our days had been in the days of our fathers of old,<br>we would not have slain the prophets; |

### Helaman 14:29

| a27 kept (today) | a27 lifted |
|---|---|
| and also if they are condemned they bring upon themselves their own condemnation. | and also if they are condemned<br>they bring upon themselves their own condemnation. |

### Helaman 15:17

| a27 kept (today) | a27 lifted |
|---|---|
| If they will not repent, and observe to do my will, I will utterly destroy them, | If they will not repent, and observe to do my will,<br>I will utterly destroy them, |

### 3 Nephi 3:4

| a27 kept (today) | a27 lifted |
|---|---|
| therefore if they should come down against you they would visit you with utter destruction. | therefore if they should come down against you<br>they would visit you with utter destruction. |

### 3 Nephi 3:8

| a27 kept (today) | a27 lifted |
|---|---|
| if ye will do this, with an oath, ye shall not be destroyed; | if ye will do this, with an oath,<br>ye shall not be destroyed; |

### 3 Nephi 3:21

| a27 kept (today) | a27 lifted |
|---|---|
| if we do this he will deliver them into our hands. | if we do this<br>he will deliver them into our hands. |

### 3 Nephi 9:14

| a27 kept (today) | a27 lifted |
|---|---|
| Yea, verily I say unto you, if ye will come unto me ye shall have eternal life. | Yea, verily I say unto you, if ye will come unto me<br>ye shall have eternal life. |

### 3 Nephi 12:13

| a27 kept (today) | a27 lifted |
|---|---|
| but if the salt shall lose its savor wherewith shall the earth be salted? | but if the salt shall lose its savor<br>wherewith shall the earth be salted? |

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

### 3 Nephi 20:16

| a27 kept (today) | a27 lifted |
|---|---|
| who, if he goeth through both treadeth down and teareth in pieces, and none can deliver. | who, if he goeth through both treadeth down and teareth in pieces,<br>and none can deliver. |

### 3 Nephi 21:12

| a27 kept (today) | a27 lifted |
|---|---|
| who, if he go through both treadeth down and teareth in pieces, and none can deliver. | who, if he go through both treadeth down and teareth in pieces,<br>and none can deliver. |

### 3 Nephi 29:4

| a27 kept (today) | a27 lifted |
|---|---|
| if ye shall spurn at his doings he will cause that it shall soon overtake you. | if ye shall spurn at his doings<br>he will cause that it shall soon overtake you. |

### Ether 12:27

| a27 kept (today) | a27 lifted |
|---|---|
| And if men come unto me I will show unto them their weakness. | And if men come unto me<br>I will show unto them their weakness. |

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
| and condemn it not, ye certainly will be a child of Christ. | and condemn it not,<br>ye certainly will be a child of Christ. |

### Moroni 7:33

| a27 kept (today) | a27 lifted |
|---|---|
| If ye will have faith in me ye shall have power to do whatsoever thing | If ye will have faith in me<br>ye shall have power to do whatsoever thing |

### Moroni 7:35

| a27 kept (today) | a27 lifted |
|---|---|
| and if they are true has the day of miracles ceased? | and if they are true<br>has the day of miracles ceased? |

### Moroni 8:5

| a27 kept (today) | a27 lifted |
|---|---|
| For, if I have learned the truth, there have been disputations among you concerning the baptism of your little children. | For, if I have learned the truth,<br>there have been disputations among you concerning the baptism of your little children. |

### Moroni 8:13

| a27 kept (today) | a27 lifted |
|---|---|
| Wherefore, if little children could not be saved without baptism, these must have gone to an endless hell. | Wherefore, if little children could not be saved without baptism,<br>these must have gone to an endless hell. |

### Moroni 10:20

| a27 kept (today) | a27 lifted |
|---|---|
| and if there must be hope there must also be charity. | and if there must be hope<br>there must also be charity. |

### Moroni 10:23

| a27 kept (today) | a27 lifted |
|---|---|
| If ye have faith ye can do all things which are expedient unto me. | If ye have faith<br>ye can do all things which are expedient unto me. |

