# SEAM_CONJ_CLAUSE on the folded parse: reach report (2026-12-05)

The switch is FW-SEAM-SA's w83 sentence ("A coordinated conjunct with a subject of its own is a clause conjunct … Every rule that reads the parse's coordination tests the conjunct's own subject, not its `conj` label"; `atu-method/1-method/framework.md` l.25). It stays **default off**; nothing here is published. This is the reach for atu-method's two lenses, on the live parse after the Stage A fold (f280ef7) and the 3 Ne 19:2 re-fold (924f5b1).

## What the switch does now (code)

- **F1** - `seam_probe.clause_conjunct` / `clause_conjunct_subject` (seam_probe.py l.72-170): a conjunct is a clause conjunct when its head is verbal (a verb, an auxiliary, or anything with a cop / aux child), finite (not *to*, not a bare *-ing*, not a *being / having* chain), has a real subject of its own (not a relative pronoun), nothing of its own stands before that subject but a coordinator, adverb, subordinator, discourse word or fronted adverbial (negative inversion after *neither / nor* allowed), and it is not inside a relative clause; read through a lone *behold*. Plus ruling (6): the verbless *and this / that because | for …*. seam_sim types its seam S-a (`_clause_conj_at`, seam_sim.py ~l.5703, used at ~l.4206).
- **F2** - removed (atu-method's narrowing, d788ba9): a gapped or noun-phrase conjunct is no clause for the S-a default; it keeps its licence as S-b (framework l.301, m37 (a)).
- **F3** - the S-b block (seam_sim.py ~l.4352): at a clause conjunct the list holds drop (m84's member weight, w48's hold, the series weights); a clause conjunct never counts toward a series' three (`is_member`); the seam's own positives stay.
- **F4** - `pair_modal` (seam_sim.py ~l.871 and ~l.910): a clause conjunct is no member of a pair under one auxiliary, and is not counted as one.

## Changed in this commit

1. **(6) on the folded tree** (seam_probe.py): the audit writes *and this because of their unbelief* in UD's own verbless-clause shape (the nominal heads the conjunct, *this* is its nsubj, *because* its case), so the ruled (6) no longer found Morm 5:15 / Alma 59:12 / Hel 13:23 and the calibration failed. The same construction is now read in that shape too. Hel 13:23's watch now types S-a.
2. **F5** - the m106 misparse guard in `pair_site` ("a pair hung as xcomp / ccomp under a verb that is itself a likely member") counted every `conj` under the governor. With the switch on it now tests the conjunct's own subject (w83), so a clause conjunct such as Alma 19:5's *and some say …* under *would* no longer makes *would* "a likely member".
3. **The three raw subject tests** (the candidate opener ~l.520, the §17.80 restatement pair ~l.560, the noun-pair bar ~l.2082) read "any nsubj / csubj / expl child". With the switch on they now call the shared F1 test, so the narrowed rule (finite head, real subject, the seam opening the clause) holds at every site.
4. **Calibration** (seam_sim.py, the CONJ_CLAUSE block):
   - must-find: Mosiah 2:24, where the question is typed S-a with the switch on and S-b with it off, and in both bands *therefore, of what have ye to boast?* is its own line straight after *and are, and will be, forever and ever;* (Stan 2026-12-05; ledger CLAUSE_SEAM_TYPED_AS_MEMBER).
   - must-pass: 3 Ne 30:2, where the coordinated imperatives *and repent … / and come … / and be baptized … / and be filled …* get no S-a from the switch (no overt subject; atu-method's ruling 2026-12-04).
5. **A V2_SHARED must-find re-anchored on a frozen fixture**: Alma 19:5's *go in and see my husband* join (asserted only with CONJ_CLAUSE on) was written on *go* as root and *would* its aux. The fold made *would* the root and *go* its ccomp, so the must-find now asserts on the frozen pre-fold tree, by the procedure atu-method ruled on 2026-12-05. The tree was frozen from `v0-cache.2026-12-05-fold-bak` with the audit overlay emptied, and the live shape is logged. On the live tree the pair passes `pair_site` and its guards (F5), but `_line_is_pair` refuses the host line *I would that ye should go in*. That is a V2 gap, not this switch's.

## Calibration

`SEAM_CONJ_CLAUSE=1 seam_sim.py` runs every calibration and passes (exit 0). With the switch off the run is unchanged: every edit is gated on the switch.

## Mechanisms in the diff

- **The clause seam taken** (the intended effect): *and this because …*, *and thus ended …*, *and there shall be …*, *and behold he …*, *neither should they …*, Mosiah 2:24's question.
- **The w48 hold lifted on a pair**: where the third "member" of a series was a clause conjunct, the series is now two, so w48's all-or-none -2 no longer holds a short verb-phrase pair together. The pair seam then scores like any S-b with its own dependent and splits (Ether 12:25, 3 Ne 15:9, 3 Ne 26:16, 1 Ne 17:52, Mosiah 8:8, Alma 32:33).
- **The series +1 lifted**: the D4 series +1, and w48's "already broken" +2, no longer reach a seam whose series counted a clause conjunct, so some member breaks join (2 Ne 15:14, 2 Ne 24:2, Jacob 3:6, Mosiah 19:6, Alma 14:22).

## Verses for the lenses (the engine's choice is in doubt)

- **2 Ne 33:10**: the address *my beloved brethren, and also Jew, and all ye ends of the earth* is cut before its third member. The parse makes *ends* the nsubj of the imperative *hearken*, so F1 reads a subject of its own; a vocative is no subject. This is a parse fault (lever 2 / a61), not the rule. A forced split.
- **Alma 14:22**: *And they did withhold food from them that they might hunger, and water that they might thirst;* is joined. The published text breaks before the gapped parallel *and water that they might thirst*. Over-merge risk: the join happens only because the series +1 is lifted.
- **3 Ne 14:6**: *lest they trample them under their feet, / and turn again / and rend you.* Here w48's "members alike" splits the short pair *turn again and rend you*, while the *lest* purpose seam joins.
- **Mosiah 10:13** and **Ether 7:4**: the clause seam is right, but it strands a three-word line (*and all this*, *and went over*). Each sits next to a break that was already in the published text (*and all this / because that Nephi …*; *and went over / and dwelt …*). The defect is that neighbouring break, not the new seam.

## Totals and every changed verse

Builds: `seam_sim.py` default and `SEAM_CONJ_CLAUSE=1`, diffed by `5-machinery/scripts/switch_reach.py` (per break: whether the published text breaks there; whether the verse is in `ud-fold-held.txt`, which publish keeps at its published lines). Skousen is given as counts only (his break positions are never committed).

## oral: 86 verses changed (53 of them UD-fold held)

Breaks added 79 (42 where the published text breaks), removed 20 (15 where the published text breaks): toward the published text 47, away 52. Skousen (counts only): toward 70, away 29.

### 1nephi 1:6

| published | switch off | switch on |
|---|---|---|
| And it came to pass as he prayed unto the Lord, | And it came to pass as he prayed unto the Lord, | And it came to pass as he prayed unto the Lord, |
| there came a pillar of fire and dwelt upon a rock before him; | there came a pillar of fire and dwelt upon a rock before him; | there came a pillar of fire and dwelt upon a rock before him; |
| and he saw and heard much; and because of the things which he saw and heard he did quake and tremble exceedingly. | and he saw and heard much; and because of the things which he saw and heard he did quake and tremble exceedingly. | and he saw and heard much; |
|  |  | and because of the things which he saw and heard he did quake and tremble exceedingly. |

- added: `and heard much; / and because of` - in the published text: no

### 1nephi 3:15

| published | switch off | switch on |
|---|---|---|
| But behold I said unto them | But behold I said unto them | But behold I said unto them |
| that: As the Lord liveth, and as we live, | that: As the Lord liveth, and as we live, | that: As the Lord liveth, |
| we will not go down unto our father in the wilderness | we will not go down unto our father in the wilderness | and as we live, |
| until we have accomplished the thing which the Lord hath commanded us. | until we have accomplished the thing which the Lord hath commanded us. | we will not go down unto our father in the wilderness |
|  |  | until we have accomplished the thing which the Lord hath commanded us. |

- added: `the Lord liveth, / and as we` - in the published text: no

### 1nephi 3:25

| published | switch off | switch on |
|---|---|---|
| And it came to pass that when Laban saw our property, and that it was exceedingly great, | And it came to pass that when Laban saw our property, and that it was exceedingly great, | And it came to pass that when Laban saw our property, |
| he did lust after it, | he did lust after it, | and that it was exceedingly great, |
| insomuch that he thrust us out, | insomuch that he thrust us out, | he did lust after it, |
| and sent his servants to slay us, that he might obtain our property. | and sent his servants to slay us, that he might obtain our property. | insomuch that he thrust us out, |
|  |  | and sent his servants to slay us, that he might obtain our property. |

- added: `saw our property, / and that it` - in the published text: no

### 1nephi 3:29

| published | switch off | switch on |
|---|---|---|
| And it came to pass as they smote us with a rod, | And it came to pass as they smote us with a rod, | And it came to pass as they smote us with a rod, |
| behold, an angel of the Lord came | behold, an angel of the Lord came | behold, an angel of the Lord came |
| and stood before them, | and stood before them, | and stood before them, |
| and he spake unto them, saying: | and he spake unto them, saying: | and he spake unto them, saying: |
| Why do ye smite your younger brother with a rod? | Why do ye smite your younger brother with a rod? | Why do ye smite your younger brother with a rod? |
| Know ye not that the Lord hath chosen him to be a ruler over you, and this because of your iniquities? | Know ye not that the Lord hath chosen him to be a ruler over you, and this because of your iniquities? | Know ye not that the Lord hath chosen him to be a ruler over you, |
| Behold ye shall go up to Jerusalem again, | Behold ye shall go up to Jerusalem again, | and this because of your iniquities? |
| and the Lord will deliver Laban into your hands. | and the Lord will deliver Laban into your hands. | Behold ye shall go up to Jerusalem again, |
|  |  | and the Lord will deliver Laban into your hands. |

- added: `ruler over you, / and this because` - in the published text: no

### 1nephi 4:2 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| Therefore let us go up; | Therefore let us go up; | Therefore let us go up; |
| let us be strong like unto Moses; | let us be strong like unto Moses; | let us be strong like unto Moses; |
| for he truly spake unto the waters of the Red Sea | for he truly spake unto the waters of the Red Sea | for he truly spake unto the waters of the Red Sea |
| and they divided hither and thither, | and they divided hither and thither, | and they divided hither and thither, |
| and our fathers came through, out of captivity, on dry ground, | and our fathers came through, out of captivity, on dry ground, and the armies of Pharaoh did follow | and our fathers came through, out of captivity, on dry ground, |
| and the armies of Pharaoh did follow | and were drowned in the waters of the Red Sea. | and the armies of Pharaoh did follow |
| and were drowned in the waters of the Red Sea. |  | and were drowned in the waters of the Red Sea. |

- added: `on dry ground, / and the armies` - in the published text: yes

### 1nephi 4:28

| published | switch off | switch on |
|---|---|---|
| And it came to pass that when Laman saw me | And it came to pass that when Laman saw me | And it came to pass that when Laman saw me |
| he was exceedingly frightened, and also Lemuel and Sam. | he was exceedingly frightened, and also Lemuel and Sam. | he was exceedingly frightened, and also Lemuel and Sam. |
| And they fled from before my presence; | And they fled from before my presence; | And they fled from before my presence; |
| for they supposed it was Laban, and that he had slain me | for they supposed it was Laban, and that he had slain me | for they supposed it was Laban, |
| and had sought to take away their lives also. | and had sought to take away their lives also. | and that he had slain me |
|  |  | and had sought to take away their lives also. |

- added: `it was Laban, / and that he` - in the published text: no

### 1nephi 13:29 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| And after these plain and precious things were taken away | And after these plain and precious things were taken away | And after these plain and precious things were taken away |
| it goeth forth unto all the nations of the Gentiles; | it goeth forth unto all the nations of the Gentiles; and after it goeth forth unto all the nations of the Gentiles, | it goeth forth unto all the nations of the Gentiles; |
| and after it goeth forth unto all the nations of the Gentiles, | yea, even across the many waters which thou hast seen with the Gentiles which have gone forth out of captivity, | and after it goeth forth unto all the nations of the Gentiles, |
| yea, even across the many waters which thou hast seen with the Gentiles which have gone forth out of captivity, | thou seest | yea, even across the many waters which thou hast seen with the Gentiles which have gone forth out of captivity, |
| thou seest | --because of the many plain and precious things which have been taken out of the book, which were plain | thou seest |
| --because of the many plain and precious things which have been taken out of the book, which were plain | unto the understanding of the children of men, | --because of the many plain and precious things which have been taken out of the book, which were plain |
| unto the understanding of the children of men, | according to the plainness which is in the Lamb of God--because of these things which are taken away | unto the understanding of the children of men, |
| according to the plainness which is in the Lamb of God--because of these things which are taken away | out of the gospel of the Lamb, | according to the plainness which is in the Lamb of God--because of these things which are taken away |
| out of the gospel of the Lamb, | an exceedingly great many do stumble, | out of the gospel of the Lamb, |
| an exceedingly great many do stumble, | yea, insomuch that Satan hath great power over them. | an exceedingly great many do stumble, |
| yea, insomuch that Satan hath great power over them. |  | yea, insomuch that Satan hath great power over them. |

- added: `of the Gentiles; / and after it` - in the published text: yes

### 1nephi 15:20 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| And I did rehearse unto them the words of Isaiah, who spake concerning the restoration of the Jews, | And I did rehearse unto them the words of Isaiah, who spake concerning the restoration of the Jews, or of the house of Israel; | And I did rehearse unto them the words of Isaiah, who spake concerning the restoration of the Jews, or of the house of Israel; |
| or of the house of Israel; | and after they were restored | and after they were restored |
| and after they were restored | they should no more be confounded, neither should they be scattered again. | they should no more be confounded, |
| they should no more be confounded, | And it came to pass that I did speak many words unto my brethren, that they were pacified | neither should they be scattered again. |
| neither should they be scattered again. | and did humble themselves before the Lord. | And it came to pass that I did speak many words unto my brethren, that they were pacified |
| And it came to pass that I did speak many words unto my brethren, that they were pacified |  | and did humble themselves before the Lord. |
| and did humble themselves before the Lord. |  |  |

- added: `more be confounded, / neither should they` - in the published text: yes

### 1nephi 17:52 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| And it came to pass that I, Nephi, said many things unto my brethren, | And it came to pass that I, Nephi, said many things unto my brethren, | And it came to pass that I, Nephi, said many things unto my brethren, |
| insomuch that they were confounded | insomuch that they were confounded and could not contend against me; | insomuch that they were confounded |
| and could not contend against me; | neither durst they lay their hands upon me | and could not contend against me; |
| neither durst they lay their hands upon me | nor touch me with their fingers, | neither durst they lay their hands upon me |
| nor touch me with their fingers, | even for the space of many days. | nor touch me with their fingers, |
| even for the space of many days. | Now they durst not do this lest they should wither before me, | even for the space of many days. |
| Now they durst not do this lest they should wither before me, | so powerful was the Spirit of God; | Now they durst not do this lest they should wither before me, |
| so powerful was the Spirit of God; | and thus it had wrought upon them. | so powerful was the Spirit of God; |
| and thus it had wrought upon them. |  | and thus it had wrought upon them. |

- added: `they were confounded / and could not` - in the published text: yes

### 1nephi 20:5 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| And I have even from the beginning declared to thee; | And I have even from the beginning declared to thee; | And I have even from the beginning declared to thee; |
| before it came to pass I showed them thee; | before it came to pass I showed them thee; | before it came to pass I showed them thee; |
| and I showed them for fear | and I showed them for fear | and I showed them for fear |
| lest thou shouldst say | lest thou shouldst say | lest thou shouldst say |
| --Mine idol hath done them, | --Mine idol hath done them, and my graven image, | --Mine idol hath done them, |
| and my graven image, | and my molten image hath commanded them. | and my graven image, |
| and my molten image hath commanded them. |  | and my molten image hath commanded them. |

- added: `hath done them, / and my graven` - in the published text: yes

### 1nephi 20:20 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| Go ye forth of Babylon, | Go ye forth of Babylon, flee ye from the Chaldeans, | Go ye forth of Babylon, |
| flee ye from the Chaldeans, | with a voice of singing declare ye, tell this, utter to the end of the earth; say ye: | flee ye from the Chaldeans, |
| with a voice of singing declare ye, tell this, utter to the end of the earth; say ye: | The Lord hath redeemed his servant Jacob. | with a voice of singing declare ye, tell this, utter to the end of the earth; say ye: |
| The Lord hath redeemed his servant Jacob. |  | The Lord hath redeemed his servant Jacob. |

- added: `forth of Babylon, / flee ye from` - in the published text: yes

### 2nephi 1:9 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| Wherefore, I, Lehi, have obtained a promise, that inasmuch as those whom the Lord God shall bring out of the land of Jerusalem shall keep his commandments, | Wherefore, I, Lehi, have obtained a promise, that inasmuch as those whom the Lord God shall bring out of the land of Jerusalem shall keep his commandments, | Wherefore, I, Lehi, have obtained a promise, that inasmuch as those whom the Lord God shall bring out of the land of Jerusalem shall keep his commandments, |
| they shall prosper upon the face of this land; | they shall prosper upon the face of this land; | they shall prosper upon the face of this land; |
| and they shall be kept from all other nations, that they may possess this land unto themselves. | and they shall be kept from all other nations, that they may possess this land unto themselves. | and they shall be kept from all other nations, that they may possess this land unto themselves. |
| And if it so be that they shall keep his commandments they shall be blessed upon the face of this land, | And if it so be that they shall keep his commandments | And if it so be that they shall keep his commandments |
| and there shall be none to molest them, | they shall be blessed upon the face of this land, and there shall be none to molest them, | they shall be blessed upon the face of this land, |
| nor to take away the land of their inheritance; | nor to take away the land of their inheritance; | and there shall be none to molest them, |
| and they shall dwell safely forever. | and they shall dwell safely forever. | nor to take away the land of their inheritance; |
|  |  | and they shall dwell safely forever. |

- added: `of this land, / and there shall` - in the published text: yes

### 2nephi 15:14

| published | switch off | switch on |
|---|---|---|
| Therefore, hell hath enlarged herself, | Therefore, hell hath enlarged herself, | Therefore, hell hath enlarged herself, and opened her mouth without measure; |
| and opened her mouth without measure; | and opened her mouth without measure; | and their glory, and their multitude, and their pomp, and he that rejoiceth, shall descend into it. |
| and their glory, and their multitude, and their pomp, and he that rejoiceth, shall descend into it. | and their glory, and their multitude, and their pomp, and he that rejoiceth, shall descend into it. |  |

- removed: `hath enlarged herself, / and opened her` - in the published text: yes

### 2nephi 24:2

| published | switch off | switch on |
|---|---|---|
| And the people shall take them | And the people shall take them | And the people shall take them and bring them to their place; |
| and bring them to their place; | and bring them to their place; | yea, from far unto the ends of the earth; |
| yea, from far unto the ends of the earth; | yea, from far unto the ends of the earth; | and they shall return to their lands of promise. |
| and they shall return to their lands of promise. | and they shall return to their lands of promise. | And the house of Israel shall possess them, |
| And the house of Israel shall possess them, | And the house of Israel shall possess them, | and the land of the Lord shall be for servants and handmaids; |
| and the land of the Lord shall be for servants and handmaids; | and the land of the Lord shall be for servants and handmaids; | and they shall take them captives unto whom they were captives; |
| and they shall take them captives unto whom they were captives; | and they shall take them captives unto whom they were captives; | and they shall rule over their oppressors. |
| and they shall rule over their oppressors. | and they shall rule over their oppressors. |  |

- removed: `shall take them / and bring them` - in the published text: yes

### 2nephi 28:5 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| And they deny the power of God, the Holy One of Israel; | And they deny the power of God, the Holy One of Israel; | And they deny the power of God, the Holy One of Israel; |
| and they say unto the people: | and they say unto the people: | and they say unto the people: |
| Hearken unto us, | Hearken unto us, and hear ye our precept; | Hearken unto us, |
| and hear ye our precept; | for behold there is no God today, | and hear ye our precept; |
| for behold there is no God today, | for the Lord and the Redeemer hath done his work, | for behold there is no God today, |
| for the Lord and the Redeemer hath done his work, | and he hath given his power unto men; | for the Lord and the Redeemer hath done his work, |
| and he hath given his power unto men; |  | and he hath given his power unto men; |

- added: `Hearken unto us, / and hear ye` - in the published text: yes

### 2nephi 28:22

| published | switch off | switch on |
|---|---|---|
| And behold, others he flattereth away, | And behold, others he flattereth away, | And behold, others he flattereth away, and telleth them there is no hell; |
| and telleth them there is no hell; | and telleth them there is no hell; | and he saith unto them: |
| and he saith unto them: | and he saith unto them: | I am no devil, |
| I am no devil, | I am no devil, | for there is none |
| for there is none | for there is none | --and thus he whispereth in their ears, |
| --and thus he whispereth in their ears, | --and thus he whispereth in their ears, | until he grasps them with his awful chains, |
| until he grasps them with his awful chains, | until he grasps them with his awful chains, | from whence there is no deliverance. |
| from whence there is no deliverance. | from whence there is no deliverance. |  |

- removed: `he flattereth away, / and telleth them` - in the published text: yes

### 2nephi 32:4 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| Wherefore, now after I have spoken these words, | Wherefore, now after I have spoken these words, | Wherefore, now after I have spoken these words, |
| if ye cannot understand them | if ye cannot understand them | if ye cannot understand them |
| it will be because ye ask not, | it will be because ye ask not, neither do ye knock; | it will be because ye ask not, |
| neither do ye knock; | wherefore, ye are not brought into the light, | neither do ye knock; |
| wherefore, ye are not brought into the light, | but must perish in the dark. | wherefore, ye are not brought into the light, |
| but must perish in the dark. |  | but must perish in the dark. |

- added: `ye ask not, / neither do ye` - in the published text: yes

### 2nephi 33:10

| published | switch off | switch on |
|---|---|---|
| And now, my beloved brethren, and also Jew, and all ye ends of the earth, hearken unto these words | And now, my beloved brethren, and also Jew, and all ye ends of the earth, hearken unto these words | And now, my beloved brethren, and also Jew, |
| and believe in Christ; | and believe in Christ; | and all ye ends of the earth, hearken unto these words |
| and if ye believe not in these words believe in Christ. | and if ye believe not in these words believe in Christ. | and believe in Christ; |
| And if ye shall believe in Christ | And if ye shall believe in Christ | and if ye believe not in these words believe in Christ. |
| ye will believe in these words, | ye will believe in these words, | And if ye shall believe in Christ |
| for they are the words of Christ, | for they are the words of Christ, | ye will believe in these words, |
| and he hath given them unto me; | and he hath given them unto me; | for they are the words of Christ, |
| and they teach all men that they should do good. | and they teach all men that they should do good. | and he hath given them unto me; |
|  |  | and they teach all men that they should do good. |

- added: `and also Jew, / and all ye` - in the published text: no

### jacob 3:6

| published | switch off | switch on |
|---|---|---|
| And now, this commandment they observe to keep; | And now, this commandment they observe to keep; | And now, this commandment they observe to keep; |
| wherefore, because of this observance, | wherefore, because of this observance, | wherefore, because of this observance, |
| in keeping this commandment, | in keeping this commandment, | in keeping this commandment, |
| the Lord God will not destroy them, | the Lord God will not destroy them, | the Lord God will not destroy them, but will be merciful unto them; |
| but will be merciful unto them; | but will be merciful unto them; | and one day they shall become a blessed people. |
| and one day they shall become a blessed people. | and one day they shall become a blessed people. |  |

- removed: `not destroy them, / but will be` - in the published text: yes

### jacob 5:4

| published | switch off | switch on |
|---|---|---|
| And it came to pass that the master of the vineyard went forth, | And it came to pass that the master of the vineyard went forth, | And it came to pass that the master of the vineyard went forth, |
| and he saw that his olive tree began to decay; | and he saw that his olive tree began to decay; | and he saw that his olive tree began to decay; |
| and he said: | and he said: | and he said: |
| I will prune it, | I will prune it, | I will prune it, |
| and dig about it, | and dig about it, | and dig about it, |
| and nourish it, that perhaps it may shoot forth young and tender branches, and it perish not. | and nourish it, that perhaps it may shoot forth young and tender branches, and it perish not. | and nourish it, that perhaps it may shoot forth young and tender branches, |
|  |  | and it perish not. |

- added: `and tender branches, / and it perish` - in the published text: no

### jacob 7:26 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| And it came to pass that I, Jacob, began to be old; | And it came to pass that I, Jacob, began to be old; | And it came to pass that I, Jacob, began to be old; |
| and the record of this people being kept on the other plates of Nephi, wherefore, I conclude this record, | and the record of this people being kept on the other plates of Nephi, | and the record of this people being kept on the other plates of Nephi, |
| declaring that I have written according to the best of my knowledge, | wherefore, I conclude this record, | wherefore, I conclude this record, |
| by saying that the time passed away with us, | declaring that I have written according to the best of my knowledge, | declaring that I have written according to the best of my knowledge, |
| and also our lives passed away like | by saying that the time passed away with us, and also our lives passed away | by saying that the time passed away with us, |
| as it were unto us a dream, | like as it were unto us a dream, | and also our lives passed away |
| we being a lonesome | we being a lonesome | like as it were unto us a dream, |
| and a solemn people, wanderers, cast out from Jerusalem, born in tribulation, in a wilderness, | and a solemn people, wanderers, cast out from Jerusalem, | we being a lonesome |
| and hated of our brethren, which caused wars and contentions; | born in tribulation, in a wilderness, | and a solemn people, wanderers, cast out from Jerusalem, |
| wherefore, we did mourn out our days. | and hated of our brethren, which caused wars and contentions; | born in tribulation, in a wilderness, |
|  | wherefore, we did mourn out our days. | and hated of our brethren, which caused wars and contentions; |
|  |  | wherefore, we did mourn out our days. |

- added: `away with us, / and also our` - in the published text: yes

### enos 1:13 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| And now behold, this was the desire which I desired of him-- | And now behold, this was the desire which I desired of him--that if it should so be, that my people, the Nephites, | And now behold, this was the desire which I desired of him--that if it should so be, that my people, the Nephites, |
| that if it should so be, that my people, the Nephites, should fall into transgression, | should fall into transgression, and by any means be destroyed, | should fall into transgression, |
| and by any means be destroyed, | and the Lamanites should not be destroyed, | and by any means be destroyed, |
| and the Lamanites should not be destroyed, | that the Lord God would preserve a record of my people, the Nephites; | and the Lamanites should not be destroyed, |
| that the Lord God would preserve a record of my people, the Nephites; | even if it so be by the power of his holy arm, | that the Lord God would preserve a record of my people, the Nephites; |
| even if it so be by the power of his holy arm, | that it might be brought forth at some future day unto the Lamanites, | even if it so be by the power of his holy arm, |
| that it might be brought forth at some future day unto the Lamanites, | that, perhaps, they might be brought unto salvation-- | that it might be brought forth at some future day unto the Lamanites, |
| that, perhaps, they might be brought unto salvation-- |  | that, perhaps, they might be brought unto salvation-- |

- added: `fall into transgression, / and by any` - in the published text: yes

### omni 1:26

| published | switch off | switch on |
|---|---|---|
| And now, my beloved brethren, I would that ye should come unto Christ, who is the Holy One of Israel, | And now, my beloved brethren, I would that ye should come unto Christ, who is the Holy One of Israel, | And now, my beloved brethren, I would that ye should come unto Christ, who is the Holy One of Israel, |
| and partake of his salvation, and the power of his redemption. | and partake of his salvation, and the power of his redemption. | and partake of his salvation, and the power of his redemption. |
| Yea, come unto him, | Yea, come unto him, | Yea, come unto him, |
| and offer your whole souls | and offer your whole souls | and offer your whole souls as an offering unto him, |
| as an offering unto him, and continue in fasting and praying, | as an offering unto him, and continue in fasting and praying, | and continue in fasting and praying, |
| and endure to the end; | and endure to the end; | and endure to the end; |
| and as the Lord liveth | and as the Lord liveth | and as the Lord liveth |
| ye will be saved. | ye will be saved. | ye will be saved. |

- added: `offering unto him, / and continue in` - in the published text: no
- removed: `your whole souls / as an offering` - in the published text: yes

### mosiah 2:10 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| I have not commanded you to come up hither that ye should fear me, or that ye should think that I of myself am more than a mortal man. | I have not commanded you to come up hither | I have not commanded you to come up hither |
|  | that ye should fear me, or that ye should think that I of myself am more than a mortal man. | that ye should fear me, |
|  |  | or that ye should think that I of myself am more than a mortal man. |

- added: `should fear me, / or that ye` - in the published text: no

### mosiah 2:24 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| And secondly, he doth require that ye should do as he hath commanded you; | And secondly, he doth require that ye should do as he hath commanded you; | And secondly, he doth require that ye should do as he hath commanded you; |
| for which if ye do, | for which if ye do, | for which if ye do, |
| he doth immediately bless you; | he doth immediately bless you; | he doth immediately bless you; |
| and therefore he hath paid you. | and therefore he hath paid you. | and therefore he hath paid you. |
| And ye are still indebted unto him, | And ye are still indebted unto him, | And ye are still indebted unto him, |
| and are, and will be, forever and ever; therefore, of what have ye to boast? | and are, and will be, forever and ever; therefore, | and are, and will be, forever and ever; |
|  | of what have ye to boast? | therefore, of what have ye to boast? |

- added: `forever and ever; / therefore, of what` - in the published text: no
- removed: `and ever; therefore, / of what have` - in the published text: no

### mosiah 3:18 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| For behold he judgeth, and his judgment is just; | For behold he judgeth, and his judgment is just; | For behold he judgeth, |
| and the infant perisheth not that dieth in his infancy; | and the infant perisheth not that dieth in his infancy; | and his judgment is just; |
| but men drink damnation to their own souls | but men drink damnation to their own souls | and the infant perisheth not that dieth in his infancy; |
| except they humble themselves | except they humble themselves | but men drink damnation to their own souls |
| and become as little children, | and become as little children, | except they humble themselves |
| and believe that salvation was, and is, and is to come, in and through the atoning blood of Christ, | and believe that salvation was, and is, | and become as little children, |
| the Lord Omnipotent. | and is to come, in and through the atoning blood of Christ, | and believe that salvation was, and is, |
|  | the Lord Omnipotent. | and is to come, in and through the atoning blood of Christ, |
|  |  | the Lord Omnipotent. |

- added: `behold he judgeth, / and his judgment` - in the published text: no

### mosiah 8:8 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| And they were lost in the wilderness for the space of many days, | And they were lost in the wilderness for the space of many days, | And they were lost in the wilderness for the space of many days, |
| yet they were diligent, | yet they were diligent, and found not the land of Zarahemla | yet they were diligent, |
| and found not the land of Zarahemla | but returned to this land, | and found not the land of Zarahemla |
| but returned to this land, | having traveled in a land among many waters, | but returned to this land, |
| having traveled in a land among many waters, | having discovered a land which was covered with bones of men, and of beasts, | having traveled in a land among many waters, |
| having discovered a land which was covered with bones of men, and of beasts, | and was also covered with ruins of buildings of every kind, | having discovered a land which was covered with bones of men, and of beasts, |
| and was also covered with ruins of buildings of every kind, | having discovered a land which had been peopled | and was also covered with ruins of buildings of every kind, |
| having discovered a land which had been peopled | with a people who were as numerous as the hosts of Israel. | having discovered a land which had been peopled |
| with a people who were as numerous as the hosts of Israel. |  | with a people who were as numerous as the hosts of Israel. |

- added: `they were diligent, / and found not` - in the published text: yes

### mosiah 10:13

| published | switch off | switch on |
|---|---|---|
| And again, that they were wronged while in the land of their first inheritance, | And again, that they were wronged while in the land of their first inheritance, | And again, that they were wronged while in the land of their first inheritance, |
| after they had crossed the sea, and all this | after they had crossed the sea, and all this | after they had crossed the sea, |
| because that Nephi was more faithful in keeping the commandments of the Lord | because that Nephi was more faithful in keeping the commandments of the Lord | and all this |
| --therefore he was favored of the Lord, | --therefore he was favored of the Lord, | because that Nephi was more faithful in keeping the commandments of the Lord |
| for the Lord heard his prayers | for the Lord heard his prayers | --therefore he was favored of the Lord, |
| and answered them, | and answered them, | for the Lord heard his prayers |
| and he took the lead of their journey in the wilderness. | and he took the lead of their journey in the wilderness. | and answered them, |
|  |  | and he took the lead of their journey in the wilderness. |

- added: `crossed the sea, / and all this` - in the published text: no

### mosiah 11:19 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| And now, because of this great victory they were lifted up in the pride of their hearts; | And now, because of this great victory they were lifted up in the pride of their hearts; | And now, because of this great victory they were lifted up in the pride of their hearts; |
| they did boast in their own strength, | they did boast in their own strength, | they did boast in their own strength, |
| saying that their fifty could stand against thousands of the Lamanites; | saying that their fifty could stand against thousands of the Lamanites; | saying that their fifty could stand against thousands of the Lamanites; |
| and thus they did boast, | and thus they did boast, | and thus they did boast, |
| and did delight in blood, | and did delight in blood, and the shedding of the blood of their brethren, and this because of the wickedness of their king and priests. | and did delight in blood, and the shedding of the blood of their brethren, |
| and the shedding of the blood of their brethren, |  | and this because of the wickedness of their king and priests. |
| and this because of the wickedness of their king and priests. |  |  |

- added: `of their brethren, / and this because` - in the published text: yes

### mosiah 11:27

| published | switch off | switch on |
|---|---|---|
| Now when king Noah had heard of the words which Abinadi had spoken unto the people, he was also wroth; | Now when king Noah had heard of the words which Abinadi had spoken unto the people, he was also wroth; | Now when king Noah had heard of the words which Abinadi had spoken unto the people, he was also wroth; |
| and he said: | and he said: | and he said: |
| Who is Abinadi, | Who is Abinadi, | Who is Abinadi, |
| that I and my people should be judged of him, or who is the Lord, that shall bring upon my people such great affliction? | that I and my people should be judged of him, or who is the Lord, that shall bring upon my people such great affliction? | that I and my people should be judged of him, |
|  |  | or who is the Lord, that shall bring upon my people such great affliction? |

- added: `judged of him, / or who is` - in the published text: no

### mosiah 12:12

| published | switch off | switch on |
|---|---|---|
| And again, he saith | And again, he saith | And again, he saith |
| thou shalt be as the blossoms of a thistle, which, when it is fully ripe, | thou shalt be as the blossoms of a thistle, which, when it is fully ripe, | thou shalt be as the blossoms of a thistle, which, when it is fully ripe, |
| if the wind bloweth, | if the wind bloweth, | if the wind bloweth, |
| it is driven forth upon the face of the land. | it is driven forth upon the face of the land. | it is driven forth upon the face of the land. |
| And he pretendeth the Lord hath spoken it. | And he pretendeth the Lord hath spoken it. | And he pretendeth the Lord hath spoken it. |
| And he saith | And he saith | And he saith |
| all this shall come upon thee | all this shall come upon thee | all this shall come upon thee |
| except thou repent, and this because of thine iniquities. | except thou repent, and this because of thine iniquities. | except thou repent, |
|  |  | and this because of thine iniquities. |

- added: `except thou repent, / and this because` - in the published text: no

### mosiah 14:4 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| Surely he has borne our griefs, | Surely he has borne our griefs, | Surely he has borne our griefs, and carried our sorrows; |
| and carried our sorrows; | and carried our sorrows; | yet we did esteem him stricken, smitten of God, and afflicted. |
| yet we did esteem him stricken, | yet we did esteem him stricken, smitten of God, and afflicted. |  |
| smitten of God, and afflicted. |  |  |

- removed: `borne our griefs, / and carried our` - in the published text: yes

### mosiah 19:6

| published | switch off | switch on |
|---|---|---|
| And Gideon pursued after him | And Gideon pursued after him | And Gideon pursued after him and was about to get upon the tower to slay the king, |
| and was about to get upon the tower to slay the king, | and was about to get upon the tower to slay the king, | and the king cast his eyes round about towards the land of Shemlon, |
| and the king cast his eyes round about towards the land of Shemlon, | and the king cast his eyes round about towards the land of Shemlon, | and behold, the army of the Lamanites were within the borders of the land. |
| and behold, the army of the Lamanites were within the borders of the land. | and behold, the army of the Lamanites were within the borders of the land. |  |

- removed: `pursued after him / and was about` - in the published text: yes

### mosiah 20:21 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| For are not the words of Abinadi fulfilled, | For are not the words of Abinadi fulfilled, which he prophesied against us--and all this | For are not the words of Abinadi fulfilled, which he prophesied against us-- |
| which he prophesied against us--and all this because we would not hearken unto the words of the Lord, | because we would not hearken unto the words of the Lord, | and all this because we would not hearken unto the words of the Lord, |
| and turn from our iniquities? | and turn from our iniquities? | and turn from our iniquities? |

- added: `prophesied against us-- / and all this` - in the published text: no
- removed: `and all this / because we would` - in the published text: no

### mosiah 21:15 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| And now the Lord was slow to hear their cry because of their iniquities; | And now the Lord was slow to hear their cry because of their iniquities; | And now the Lord was slow to hear their cry because of their iniquities; |
| nevertheless the Lord did hear their cries, | nevertheless the Lord did hear their cries, and began to soften the hearts of the Lamanites | nevertheless the Lord did hear their cries, |
| and began to soften the hearts of the Lamanites | that they began to ease their burdens; | and began to soften the hearts of the Lamanites |
| that they began to ease their burdens; | yet the Lord did not see fit to deliver them out of bondage. | that they began to ease their burdens; |
| yet the Lord did not see fit to deliver them out of bondage. |  | yet the Lord did not see fit to deliver them out of bondage. |

- added: `hear their cries, / and began to` - in the published text: yes

### mosiah 25:13 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| And now all the people of Zarahemla were numbered with the Nephites, | And now all the people of Zarahemla were numbered with the Nephites, and this because the kingdom had been conferred upon none | And now all the people of Zarahemla were numbered with the Nephites, |
| and this because the kingdom had been conferred upon none | but those who were descendants of Nephi. | and this because the kingdom had been conferred upon none |
| but those who were descendants of Nephi. |  | but those who were descendants of Nephi. |

- added: `with the Nephites, / and this because` - in the published text: yes

### mosiah 29:12 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| Now it is better that a man should be judged of God than of man, | Now it is better that a man should be judged of God than of man, | Now it is better that a man should be judged of God than of man, |
| for the judgments of God | for the judgments of God are always just, but the judgments of man are not always just. | for the judgments of God are always just, |
| are always just, |  | but the judgments of man are not always just. |
| but the judgments of man are not always just. |  |  |

- added: `are always just, / but the judgments` - in the published text: yes

### mosiah 29:47 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| And thus ended the reign of the kings over the people of Nephi; | And thus ended the reign of the kings over the people of Nephi; and thus ended the days of Alma, | And thus ended the reign of the kings over the people of Nephi; |
| and thus ended the days of Alma, | who was the founder of their church. | and thus ended the days of Alma, |
| who was the founder of their church. |  | who was the founder of their church. |

- added: `people of Nephi; / and thus ended` - in the published text: yes

### alma 3:3 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| And now as many of the Lamanites and the Amlicites who had been slain upon the bank of the river Sidon were cast into the waters of Sidon; | And now as many of the Lamanites and the Amlicites who had been slain upon the bank of the river Sidon | And now as many of the Lamanites and the Amlicites who had been slain upon the bank of the river Sidon |
| and behold their bones are in the depths of the sea, | were cast into the waters of Sidon; and behold their bones are in the depths of the sea, | were cast into the waters of Sidon; |
| and they are many. | and they are many. | and behold their bones are in the depths of the sea, |
|  |  | and they are many. |

- added: `waters of Sidon; / and behold their` - in the published text: yes

### alma 10:24 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| And now it came to pass that the people were more angry with Amulek, | And now it came to pass that the people were more angry with Amulek, and they cried out, saying: | And now it came to pass that the people were more angry with Amulek, |
| and they cried out, saying: | This man doth revile against our laws which are just, | and they cried out, saying: |
| This man doth revile against our laws which are just, | and our wise lawyers whom we have selected. | This man doth revile against our laws which are just, |
| and our wise lawyers whom we have selected. |  | and our wise lawyers whom we have selected. |

- added: `angry with Amulek, / and they cried` - in the published text: yes

### alma 14:22 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| And many such things, | And many such things, | And many such things, |
| yea, all manner of such things did they say unto them; | yea, all manner of such things did they say unto them; | yea, all manner of such things did they say unto them; |
| and thus they did mock them for many days. | and thus they did mock them for many days. | and thus they did mock them for many days. |
| And they did withhold food from them that they might hunger, | And they did withhold food from them that they might hunger, | And they did withhold food from them that they might hunger, and water that they might thirst; |
| and water that they might thirst; | and water that they might thirst; | and they also did take from them their clothes |
| and they also did take from them their clothes that they were naked; | and they also did take from them their clothes | that they were naked; |
| and thus they were bound with strong cords, | that they were naked; | and thus they were bound with strong cords, |
| and confined in prison. | and thus they were bound with strong cords, | and confined in prison. |
|  | and confined in prison. |  |

- removed: `they might hunger, / and water that` - in the published text: yes

### alma 19:18 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| And they began to assemble themselves together unto the house of the king. | And they began to assemble themselves together unto the house of the king. | And they began to assemble themselves together unto the house of the king. |
| And there came a multitude, and to their astonishment, they beheld the king, | And there came a multitude, and to their astonishment, they beheld the king, and the queen, and their servants prostrate upon the earth, | And there came a multitude, |
| and the queen, and their servants prostrate upon the earth, | and they all lay there | and to their astonishment, they beheld the king, and the queen, and their servants prostrate upon the earth, |
| and they all lay there | as though they were dead; | and they all lay there |
| as though they were dead; | and they also saw Ammon, | as though they were dead; |
| and they also saw Ammon, | and behold, he was a Nephite. | and they also saw Ammon, |
| and behold, he was a Nephite. |  | and behold, he was a Nephite. |

- added: `came a multitude, / and to their` - in the published text: no

### alma 19:30

| published | switch off | switch on |
|---|---|---|
| And when she had said this, she clasped her hands, | And when she had said this, she clasped her hands, | And when she had said this, she clasped her hands, |
| being filled with joy, | being filled with joy, | being filled with joy, |
| speaking many words which were not understood; | speaking many words which were not understood; | speaking many words which were not understood; |
| and when she had done this, | and when she had done this, | and when she had done this, |
| she took the king, Lamoni, by the hand, and behold he arose | she took the king, Lamoni, by the hand, and behold he arose | she took the king, Lamoni, by the hand, |
| and stood upon his feet. | and stood upon his feet. | and behold he arose and stood upon his feet. |

- added: `by the hand, / and behold he` - in the published text: no
- removed: `behold he arose / and stood upon` - in the published text: yes

### alma 19:33 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| And it came to pass that when Ammon arose | And it came to pass that when Ammon arose | And it came to pass that when Ammon arose |
| he also administered unto them, | he also administered unto them, and also did all the servants of Lamoni; | he also administered unto them, |
| and also did all the servants of Lamoni; | and they did all declare unto the people the selfsame thing--that their hearts had been changed; | and also did all the servants of Lamoni; |
| and they did all declare unto the people the selfsame thing--that their hearts had been changed; | that they had no more desire to do evil. | and they did all declare unto the people the selfsame thing--that their hearts had been changed; |
| that they had no more desire to do evil. |  | that they had no more desire to do evil. |

- added: `administered unto them, / and also did` - in the published text: yes

### alma 22:18 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| O God, Aaron hath told me that there is a God; | O God, Aaron hath told me that there is a God; | O God, Aaron hath told me that there is a God; |
| and if there is a God, | and if there is a God, and if thou art God, | and if there is a God, |
| and if thou art God, | wilt thou make thyself known unto me, | and if thou art God, |
| wilt thou make thyself known unto me, | and I will give away all my sins to know thee, and that I may be raised from the dead, | wilt thou make thyself known unto me, |
| and I will give away all my sins to know thee, and that I may be raised from the dead, | and be saved at the last day. | and I will give away all my sins to know thee, and that I may be raised from the dead, |
| and be saved at the last day. | And now when the king had said these words, | and be saved at the last day. |
| And now when the king had said these words, | he was struck | And now when the king had said these words, |
| he was struck | as if he were dead. | he was struck |
| as if he were dead. |  | as if he were dead. |

- added: `is a God, / and if thou` - in the published text: yes

### alma 22:19 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| And it came to pass that his servants ran | And it came to pass that his servants ran | And it came to pass that his servants ran |
| and told the queen all that had happened unto the king. | and told the queen all that had happened unto the king. | and told the queen all that had happened unto the king. |
| And she came in unto the king; | And she came in unto the king; and when she saw him lay | And she came in unto the king; |
| and when she saw him lay | as if he were dead, | and when she saw him lay |
| as if he were dead, and also Aaron and his brethren standing as though they had been the cause of his fall, | and also Aaron and his brethren standing | as if he were dead, |
| she was angry with them, | as though they had been the cause of his fall, | and also Aaron and his brethren standing |
| and commanded that her servants, or the servants of the king, should take them | she was angry with them, | as though they had been the cause of his fall, |
| and slay them. | and commanded that her servants, or the servants of the king, should take them | she was angry with them, |
|  | and slay them. | and commanded that her servants, or the servants of the king, should take them |
|  |  | and slay them. |

- added: `unto the king; / and when she` - in the published text: yes

### alma 30:6

| published | switch off | switch on |
|---|---|---|
| But it came to pass in the latter end of the seventeenth year, there came a man into the land of Zarahemla, and he was Anti-Christ, | But it came to pass in the latter end of the seventeenth year, there came a man into the land of Zarahemla, and he was Anti-Christ, | But it came to pass in the latter end of the seventeenth year, there came a man into the land of Zarahemla, |
| for he began to preach unto the people against the prophecies which had been spoken by the prophets, concerning the coming of Christ. | for he began to preach unto the people against the prophecies which had been spoken by the prophets, concerning the coming of Christ. | and he was Anti-Christ, |
|  |  | for he began to preach unto the people against the prophecies which had been spoken by the prophets, concerning the coming of Christ. |

- added: `land of Zarahemla, / and he was` - in the published text: no

### alma 30:9

| published | switch off | switch on |
|---|---|---|
| Now if a man desired to serve God, | Now if a man desired to serve God, | Now if a man desired to serve God, |
| it was his privilege; or rather, | it was his privilege; or rather, | it was his privilege; |
| if he believed in God | if he believed in God | or rather, if he believed in God |
| it was his privilege to serve him; | it was his privilege to serve him; | it was his privilege to serve him; |
| but if he did not believe in him | but if he did not believe in him | but if he did not believe in him |
| there was no law to punish him. | there was no law to punish him. | there was no law to punish him. |

- added: `was his privilege; / or rather, if` - in the published text: no
- removed: `privilege; or rather, / if he believed` - in the published text: yes

### alma 31:38 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| And the Lord provided for them that they should hunger not, | And the Lord provided for them that they should hunger not, | And the Lord provided for them that they should hunger not, |
| neither should they thirst; | neither should they thirst; | neither should they thirst; |
| yea, and he also gave them strength, that they should suffer no manner of afflictions, | yea, and he also gave them strength, | yea, and he also gave them strength, |
| save it were swallowed up in the joy of Christ. | that they should suffer no manner of afflictions, | that they should suffer no manner of afflictions, |
| Now this was according to the prayer of Alma; and this because he prayed in faith. | save it were swallowed up in the joy of Christ. | save it were swallowed up in the joy of Christ. |
|  | Now this was according to the prayer of Alma; and this because he prayed in faith. | Now this was according to the prayer of Alma; |
|  |  | and this because he prayed in faith. |

- added: `prayer of Alma; / and this because` - in the published text: no

### alma 32:33 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| And now, behold, because ye have tried the experiment, | And now, behold, because ye have tried the experiment, and planted the seed, | And now, behold, because ye have tried the experiment, |
| and planted the seed, | and it swelleth and sprouteth, | and planted the seed, |
| and it swelleth and sprouteth, | and beginneth to grow, | and it swelleth and sprouteth, |
| and beginneth to grow, | ye must needs know that the seed is good. | and beginneth to grow, |
| ye must needs know that the seed is good. |  | ye must needs know that the seed is good. |

- added: `tried the experiment, / and planted the` - in the published text: yes

### alma 33:10

| published | switch off | switch on |
|---|---|---|
| Yea, and thou hast also heard me | Yea, and thou hast also heard me | Yea, and thou hast also heard me |
| when I have been cast out and have been despised by mine enemies; | when I have been cast out and have been despised by mine enemies; | when I have been cast out and have been despised by mine enemies; |
| yea, thou didst hear my cries, | yea, thou didst hear my cries, | yea, thou didst hear my cries, and wast angry with mine enemies, |
| and wast angry with mine enemies, | and wast angry with mine enemies, | and thou didst visit them in thine anger with speedy destruction. |
| and thou didst visit them in thine anger with speedy destruction. | and thou didst visit them in thine anger with speedy destruction. |  |

- removed: `hear my cries, / and wast angry` - in the published text: yes

### alma 34:13 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| Therefore, it is expedient that there should be a great and last sacrifice, | Therefore, it is expedient that there should be a great and last sacrifice, | Therefore, it is expedient that there should be a great and last sacrifice, |
| and then shall there be, or it is expedient | and then shall there be, or it is expedient there should be, | and then shall there be, |
| there should be, | a stop to the shedding of blood; | or it is expedient there should be, |
| a stop to the shedding of blood; | then shall the law of Moses be fulfilled; | a stop to the shedding of blood; |
| then shall the law of Moses be fulfilled; | yea, it shall be all fulfilled, every jot and tittle, | then shall the law of Moses be fulfilled; |
| yea, it shall be all fulfilled, every jot and tittle, | and none shall have passed away. | yea, it shall be all fulfilled, every jot and tittle, |
| and none shall have passed away. |  | and none shall have passed away. |

- added: `shall there be, / or it is` - in the published text: no

### alma 48:15 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| And this was their faith, that by so doing God would prosper them in the land, | And this was their faith, that by so doing | And this was their faith, that by so doing |
| or in other words, if they were faithful in keeping the commandments of God that he would prosper them in the land; | God would prosper them in the land, or in other words, | God would prosper them in the land, |
| yea, warn them to flee, | if they were faithful in keeping the commandments of God | or in other words, |
| or to prepare for war, according to their danger; | that he would prosper them in the land; | if they were faithful in keeping the commandments of God |
|  | yea, warn them to flee, | that he would prosper them in the land; |
|  | or to prepare for war, according to their danger; | yea, warn them to flee, |
|  |  | or to prepare for war, according to their danger; |

- added: `in the land, / or in other` - in the published text: yes

### alma 51:6 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| And those who were desirous that Pahoran should remain chief judge over the land | And those who were desirous that Pahoran should remain chief judge over the land | And those who were desirous that Pahoran should remain chief judge over the land |
| took upon them the name of freemen; | took upon them the name of freemen; and thus was the division among them, | took upon them the name of freemen; |
| and thus was the division among them, | for the freemen had sworn or covenanted to maintain their rights and the privileges of their religion by a free government. | and thus was the division among them, |
| for the freemen had sworn or covenanted |  | for the freemen had sworn or covenanted to maintain their rights and the privileges of their religion by a free government. |
| to maintain their rights and the privileges of their religion by a free government. |  |  |

- added: `name of freemen; / and thus was` - in the published text: yes

### alma 60:12 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| Do ye suppose that, because so many of your brethren have been killed | Do ye suppose that, because so many of your brethren have been killed | Do ye suppose that, because so many of your brethren have been killed |
| it is because of their wickedness? | it is because of their wickedness? | it is because of their wickedness? |
| I say unto you, if ye have supposed this | I say unto you, if ye have supposed this | I say unto you, if ye have supposed this |
| ye have supposed in vain; | ye have supposed in vain; | ye have supposed in vain; |
| for I say unto you, there are many who have fallen by the sword; | for I say unto you, there are many who have fallen by the sword; and behold it is to your condemnation; | for I say unto you, there are many who have fallen by the sword; |
| and behold it is to your condemnation; |  | and behold it is to your condemnation; |

- added: `by the sword; / and behold it` - in the published text: yes

### helaman 9:13

| published | switch off | switch on |
|---|---|---|
| And it came to pass that the judges desired that they should be brought; | And it came to pass that the judges desired that they should be brought; | And it came to pass that the judges desired that they should be brought; |
| and they were brought, and behold they were the five who were sent; | and they were brought, and behold they were the five who were sent; | and they were brought, |
| and behold the judges inquired of them | and behold the judges inquired of them | and behold they were the five who were sent; |
| to know concerning the matter, | to know concerning the matter, | and behold the judges inquired of them |
| and they told them all that they had done, saying: | and they told them all that they had done, saying: | to know concerning the matter, |
|  |  | and they told them all that they had done, saying: |

- added: `they were brought, / and behold they` - in the published text: no

### helaman 16:2 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| But as many as there were who did not believe in the words of Samuel were angry with him; | But as many as there were who did not believe in the words of Samuel were angry with him; | But as many as there were who did not believe in the words of Samuel were angry with him; |
| and they cast stones at him upon the wall, | and they cast stones at him upon the wall, and also many shot arrows at him | and they cast stones at him upon the wall, |
| and also many shot arrows at him | as he stood upon the wall; | and also many shot arrows at him |
| as he stood upon the wall; | but the Spirit of the Lord was with him, | as he stood upon the wall; |
| but the Spirit of the Lord was with him, | insomuch that they could not hit him with their stones neither with their arrows. | but the Spirit of the Lord was with him, |
| insomuch that they could not hit him with their stones neither with their arrows. |  | insomuch that they could not hit him with their stones neither with their arrows. |

- added: `upon the wall, / and also many` - in the published text: yes

### helaman 16:8 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| And behold, he was never heard of more among the Nephites; | And behold, he was never heard of more among the Nephites; and thus were the affairs of the people. | And behold, he was never heard of more among the Nephites; |
| and thus were the affairs of the people. |  | and thus were the affairs of the people. |

- added: `among the Nephites; / and thus were` - in the published text: yes

### 3nephi 1:19 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| And it came to pass that there was no darkness in all that night, | And it came to pass that there was no darkness in all that night, but it was as light as though it was mid-day. | And it came to pass that there was no darkness in all that night, |
| but it was as light as though it was mid-day. | And it came to pass that the sun did rise in the morning again, according to its proper order; | but it was as light as though it was mid-day. |
| And it came to pass that the sun did rise in the morning again, according to its proper order; | and they knew that it was the day that the Lord should be born, | And it came to pass that the sun did rise in the morning again, according to its proper order; |
| and they knew that it was the day that the Lord should be born, because of the sign which had been given. | because of the sign which had been given. | and they knew that it was the day that the Lord should be born, |
|  |  | because of the sign which had been given. |

- added: `all that night, / but it was` - in the published text: yes

### 3nephi 2:10 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| And it came to pass that the people did still remain in wickedness, notwithstanding the much preaching and prophesying which was sent among them; | And it came to pass that the people did still remain in wickedness, notwithstanding the much preaching and prophesying which was sent among them; | And it came to pass that the people did still remain in wickedness, notwithstanding the much preaching and prophesying which was sent among them; |
| and thus passed away the tenth year also; | and thus passed away the tenth year also; and the eleventh year also passed away in iniquity. | and thus passed away the tenth year also; |
| and the eleventh year also passed away in iniquity. |  | and the eleventh year also passed away in iniquity. |

- added: `tenth year also; / and the eleventh` - in the published text: yes

### 3nephi 6:4 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| And they began again to prosper and to wax great; | And they began again to prosper and to wax great; | And they began again to prosper and to wax great; |
| and the twenty and sixth and seventh years passed away, | and the twenty and sixth and seventh years passed away, and there was great order in the land; | and the twenty and sixth and seventh years passed away, |
| and there was great order in the land; | and they had formed their laws according to equity and justice. | and there was great order in the land; |
| and they had formed their laws according to equity and justice. |  | and they had formed their laws according to equity and justice. |

- added: `years passed away, / and there was` - in the published text: yes

### 3nephi 7:13 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| And so speedy was their march that it could not be impeded | And so speedy was their march that it could not be impeded | And so speedy was their march that it could not be impeded |
| until they had gone forth out of the reach of the people. | until they had gone forth out of the reach of the people. | until they had gone forth out of the reach of the people. |
| And thus ended the thirtieth year; | And thus ended the thirtieth year; and thus were the affairs of the people of Nephi. | And thus ended the thirtieth year; |
| and thus were the affairs of the people of Nephi. |  | and thus were the affairs of the people of Nephi. |

- added: `the thirtieth year; / and thus were` - in the published text: yes

### 3nephi 8:1

| published | switch off | switch on |
|---|---|---|
| And now it came to pass that according to our record, and we know our record to be true, | And now it came to pass that according to our record, and we know our record to be true, | And now it came to pass that according to our record, |
| for behold, it was a just man who did keep the record | for behold, it was a just man who did keep the record | and we know our record to be true, |
| --for he truly did many miracles in the name of Jesus; | --for he truly did many miracles in the name of Jesus; | for behold, it was a just man who did keep the record |
| and there was not any man who could do a miracle in the name of Jesus | and there was not any man who could do a miracle in the name of Jesus | --for he truly did many miracles in the name of Jesus; |
| save he were cleansed every whit from his iniquity-- | save he were cleansed every whit from his iniquity-- | and there was not any man who could do a miracle in the name of Jesus |
|  |  | save he were cleansed every whit from his iniquity-- |

- added: `to our record, / and we know` - in the published text: no

### 3nephi 9:16

| published | switch off | switch on |
|---|---|---|
| I came unto my own, and my own received me not. | I came unto my own, and my own received me not. | I came unto my own, |
| And the scriptures concerning my coming are fulfilled. | And the scriptures concerning my coming are fulfilled. | and my own received me not. |
|  |  | And the scriptures concerning my coming are fulfilled. |

- added: `unto my own, / and my own` - in the published text: no

### 3nephi 11:22 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| And again the Lord called others, | And again the Lord called others, | And again the Lord called others, |
| and said unto them likewise; | and said unto them likewise; | and said unto them likewise; |
| and he gave unto them power to baptize. | and he gave unto them power to baptize. | and he gave unto them power to baptize. |
| And he said unto them: | And he said unto them: | And he said unto them: |
| On this wise shall ye baptize; | On this wise shall ye baptize; and there shall be no disputations among you. | On this wise shall ye baptize; |
| and there shall be no disputations among you. |  | and there shall be no disputations among you. |

- added: `shall ye baptize; / and there shall` - in the published text: yes

### 3nephi 14:6 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| Give not that which is holy unto the dogs, | Give not that which is holy unto the dogs, | Give not that which is holy unto the dogs, |
| neither cast ye your pearls before swine, lest they trample them under their feet, | neither cast ye your pearls before swine, | neither cast ye your pearls before swine, lest they trample them under their feet, |
| and turn again and rend you. | lest they trample them under their feet, and turn again and rend you. | and turn again |
|  |  | and rend you. |

- added: `under their feet, / and turn again` - in the published text: yes
- added: `and turn again / and rend you.` - in the published text: no
- removed: `pearls before swine, / lest they trample` - in the published text: no

### 3nephi 14:13 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| Enter ye in at the strait gate; | Enter ye in at the strait gate; | Enter ye in at the strait gate; |
| for wide is the gate, | for wide is the gate, and broad is the way, which leadeth to destruction, | for wide is the gate, |
| and broad is the way, which leadeth to destruction, | and many there be who go in thereat; | and broad is the way, which leadeth to destruction, |
| and many there be who go in thereat; |  | and many there be who go in thereat; |

- added: `is the gate, / and broad is` - in the published text: yes

### 3nephi 14:25

| published | switch off | switch on |
|---|---|---|
| And the rain descended, | And the rain descended, | And the rain descended, |
| and the floods came, and the winds blew, | and the floods came, and the winds blew, | and the floods came, |
| and beat upon that house; | and beat upon that house; | and the winds blew, and beat upon that house; |
| and it fell not, | and it fell not, | and it fell not, |
| for it was founded upon a rock. | for it was founded upon a rock. | for it was founded upon a rock. |

- added: `the floods came, / and the winds` - in the published text: no
- removed: `the winds blew, / and beat upon` - in the published text: yes

### 3nephi 14:27

| published | switch off | switch on |
|---|---|---|
| And the rain descended, | And the rain descended, | And the rain descended, |
| and the floods came, and the winds blew, | and the floods came, and the winds blew, | and the floods came, |
| and beat upon that house; | and beat upon that house; | and the winds blew, and beat upon that house; |
| and it fell, and great was the fall of it. | and it fell, and great was the fall of it. | and it fell, |
|  |  | and great was the fall of it. |

- added: `the floods came, / and the winds` - in the published text: no
- added: `and it fell, / and great was` - in the published text: no
- removed: `the winds blew, / and beat upon` - in the published text: yes

### 3nephi 15:9

| published | switch off | switch on |
|---|---|---|
| Behold, I am the law, and the light. | Behold, I am the law, and the light. | Behold, I am the law, and the light. |
| Look unto me, and endure to the end, | Look unto me, and endure to the end, | Look unto me, |
| and ye shall live; | and ye shall live; | and endure to the end, |
| for unto him that endureth to the end will I give eternal life. | for unto him that endureth to the end will I give eternal life. | and ye shall live; |
|  |  | for unto him that endureth to the end will I give eternal life. |

- added: `Look unto me, / and endure to` - in the published text: no

### 3nephi 17:15 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| And when he had said these words, | And when he had said these words, | And when he had said these words, |
| he himself also knelt upon the earth; | he himself also knelt upon the earth; and behold he prayed unto the Father, | he himself also knelt upon the earth; |
| and behold he prayed unto the Father, | and the things which he prayed cannot be written, | and behold he prayed unto the Father, |
| and the things which he prayed cannot be written, | and the multitude did bear record who heard him. | and the things which he prayed cannot be written, |
| and the multitude did bear record who heard him. |  | and the multitude did bear record who heard him. |

- added: `upon the earth; / and behold he` - in the published text: yes

### 3nephi 18:8 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| And it came to pass that when he said these words, | And it came to pass that when he said these words, | And it came to pass that when he said these words, |
| he commanded his disciples that they should take of the wine of the cup | he commanded his disciples that they should take of the wine of the cup | he commanded his disciples that they should take of the wine of the cup |
| and drink of it, | and drink of it, | and drink of it, |
| and that they should also give unto the multitude that they might drink of it. | and that they should also give unto the multitude | and that they should also give unto the multitude that they might drink of it. |
|  | that they might drink of it. |  |

- removed: `unto the multitude / that they might` - in the published text: no

### 3nephi 18:13

| published | switch off | switch on |
|---|---|---|
| But whoso among you shall do more or less than these are not built upon my rock, | But whoso among you shall do more or less than these are not built upon my rock, | But whoso among you shall do more or less than these are not built upon my rock, |
| but are built upon a sandy foundation; | but are built upon a sandy foundation; | but are built upon a sandy foundation; |
| and when the rain descends, | and when the rain descends, | and when the rain descends, |
| and the floods come, and the winds blow, | and the floods come, and the winds blow, | and the floods come, |
| and beat upon them, | and beat upon them, | and the winds blow, and beat upon them, |
| they shall fall, | they shall fall, | they shall fall, |
| and the gates of hell are ready open to receive them. | and the gates of hell are ready open to receive them. | and the gates of hell are ready open to receive them. |

- added: `the floods come, / and the winds` - in the published text: no
- removed: `the winds blow, / and beat upon` - in the published text: yes

### 3nephi 18:32 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| Nevertheless, ye shall not cast him out of your synagogues, or your places of worship, | Nevertheless, ye shall not cast him out of your synagogues, or your places of worship, | Nevertheless, ye shall not cast him out of your synagogues, or your places of worship, |
| for unto such shall ye continue to minister; | for unto such shall ye continue to minister; | for unto such shall ye continue to minister; |
| for ye know not but what they will return and repent, | for ye know not but what they will return and repent, | for ye know not but what they will return and repent, |
| and come unto me with full purpose of heart, | and come unto me with full purpose of heart, and I shall heal them; | and come unto me with full purpose of heart, |
| and I shall heal them; | and ye shall be the means of bringing salvation unto them. | and I shall heal them; |
| and ye shall be the means of bringing salvation unto them. |  | and ye shall be the means of bringing salvation unto them. |

- added: `purpose of heart, / and I shall` - in the published text: yes

### 3nephi 19:27

| published | switch off | switch on |
|---|---|---|
| And he turned from them again, | And he turned from them again, | And he turned from them again, and went a little way off |
| and went a little way off | and went a little way off | and bowed himself to the earth; |
| and bowed himself to the earth; | and bowed himself to the earth; | and he prayed again unto the Father, saying: |
| and he prayed again unto the Father, saying: | and he prayed again unto the Father, saying: |  |

- removed: `from them again, / and went a` - in the published text: yes

### 3nephi 26:16

| published | switch off | switch on |
|---|---|---|
| Behold, it came to pass on the morrow that the multitude gathered themselves together, | Behold, it came to pass on the morrow that the multitude gathered themselves together, | Behold, it came to pass on the morrow that the multitude gathered themselves together, |
| and they both saw and heard these children; | and they both saw and heard these children; | and they both saw and heard these children; |
| yea, even babes did open their mouths and utter marvelous things; | yea, even babes did open their mouths and utter marvelous things; | yea, even babes did open their mouths |
| and the things which they did utter were forbidden that there should not any man write them. | and the things which they did utter were forbidden that there should not any man write them. | and utter marvelous things; |
|  |  | and the things which they did utter were forbidden that there should not any man write them. |

- added: `open their mouths / and utter marvelous` - in the published text: no

### 3nephi 28:10 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| And for this cause ye shall have fulness of joy; | And for this cause ye shall have fulness of joy; | And for this cause ye shall have fulness of joy; |
| and ye shall sit down in the kingdom of my Father; | and ye shall sit down in the kingdom of my Father; | and ye shall sit down in the kingdom of my Father; |
| yea, your joy shall be full, | yea, your joy shall be full, | yea, your joy shall be full, |
| even as the Father hath given me fulness of joy; | even as the Father hath given me fulness of joy; | even as the Father hath given me fulness of joy; |
| and ye shall be even as I am, and I am even as the Father; and the Father and I are one; | and ye shall be | and ye shall be |
|  | even as I am, and I am even as the Father; and the Father and I are one; | even as I am, and I am even as the Father; |
|  |  | and the Father and I are one; |

- added: `as the Father; / and the Father` - in the published text: no

### 4nephi 1:14

| published | switch off | switch on |
|---|---|---|
| And it came to pass that the seventy and first year passed away, and also the seventy and second year, | And it came to pass that the seventy and first year passed away, and also the seventy and second year, | And it came to pass that the seventy and first year passed away, |
| yea, and in fine, till the seventy and ninth year had passed away; | yea, and in fine, till the seventy and ninth year had passed away; | and also the seventy and second year, |
| yea, even an hundred years had passed away, | yea, even an hundred years had passed away, | yea, and in fine, till the seventy and ninth year had passed away; |
| and the disciples of Jesus, whom he had chosen, had all gone to the paradise of God, | and the disciples of Jesus, whom he had chosen, had all gone to the paradise of God, | yea, even an hundred years had passed away, |
| save it were the three who should tarry; | save it were the three who should tarry; | and the disciples of Jesus, whom he had chosen, had all gone to the paradise of God, |
| and there were other disciples ordained in their stead; | and there were other disciples ordained in their stead; | save it were the three who should tarry; |
| and also many of that generation had passed away. | and also many of that generation had passed away. | and there were other disciples ordained in their stead; |
|  |  | and also many of that generation had passed away. |

- added: `year passed away, / and also the` - in the published text: no

### 4nephi 1:40 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| And it came to pass that two hundred and forty and four years had passed away, | And it came to pass that two hundred and forty and four years had passed away, and thus were the affairs of the people. | And it came to pass that two hundred and forty and four years had passed away, |
| and thus were the affairs of the people. | And the more wicked part of the people did wax strong, | and thus were the affairs of the people. |
| And the more wicked part of the people did wax strong, | and became exceedingly more numerous than were the people of God. | And the more wicked part of the people did wax strong, |
| and became exceedingly more numerous than were the people of God. |  | and became exceedingly more numerous than were the people of God. |

- added: `had passed away, / and thus were` - in the published text: yes

### mormon 5:15 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| And also that the seed of this people may more fully believe his gospel, which shall go forth unto them from the Gentiles; | And also that the seed of this people may more fully believe his gospel, which shall go forth unto them from the Gentiles; | And also that the seed of this people may more fully believe his gospel, which shall go forth unto them from the Gentiles; |
| for this people shall be scattered, | for this people shall be scattered, and shall become a dark, a filthy, | for this people shall be scattered, |
| and shall become a dark, a filthy, and a loathsome people, beyond the description of that which ever hath been amongst us, | and a loathsome people, beyond the description of that which ever hath been amongst us, | and shall become a dark, a filthy, |
| yea, even that which hath been among the Lamanites, | yea, even that which hath been among the Lamanites, and this because of their unbelief and idolatry. | and a loathsome people, beyond the description of that which ever hath been amongst us, |
| and this because of their unbelief and idolatry. |  | yea, even that which hath been among the Lamanites, |
|  |  | and this because of their unbelief and idolatry. |

- added: `shall be scattered, / and shall become` - in the published text: yes
- added: `among the Lamanites, / and this because` - in the published text: yes

### mormon 5:24 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| Therefore, repent ye, | Therefore, repent ye, and humble yourselves before him, | Therefore, repent ye, |
| and humble yourselves before him, lest he shall come out in justice against you-- | lest he shall come out in justice against you-- | and humble yourselves before him, lest he shall come out in justice against you-- |
| lest a remnant of the seed of Jacob shall go forth among you as a lion, | lest a remnant of the seed of Jacob shall go forth among you as a lion, | lest a remnant of the seed of Jacob shall go forth among you as a lion, |
| and tear you in pieces, | and tear you in pieces, | and tear you in pieces, |
| and there is none to deliver. | and there is none to deliver. | and there is none to deliver. |

- added: `Therefore, repent ye, / and humble yourselves` - in the published text: yes
- removed: `yourselves before him, / lest he shall` - in the published text: no

### mormon 8:41 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| Behold, the sword of vengeance hangeth over you; | Behold, the sword of vengeance hangeth over you; and the time soon cometh that he avengeth the blood of the saints upon you, | Behold, the sword of vengeance hangeth over you; |
| and the time soon cometh that he avengeth the blood of the saints upon you, | for he will not suffer their cries any longer. | and the time soon cometh that he avengeth the blood of the saints upon you, |
| for he will not suffer their cries any longer. |  | for he will not suffer their cries any longer. |

- added: `hangeth over you; / and the time` - in the published text: yes

### ether 7:4

| published | switch off | switch on |
|---|---|---|
| And when Corihor was thirty and two years old | And when Corihor was thirty and two years old | And when Corihor was thirty and two years old |
| he rebelled against his father, and went over | he rebelled against his father, and went over | he rebelled against his father, |
| and dwelt in the land of Nehor; | and dwelt in the land of Nehor; | and went over |
| and he begat sons and daughters, | and he begat sons and daughters, | and dwelt in the land of Nehor; |
| and they became exceedingly fair; | and they became exceedingly fair; | and he begat sons and daughters, |
| wherefore Corihor drew away many people after him. | wherefore Corihor drew away many people after him. | and they became exceedingly fair; |
|  |  | wherefore Corihor drew away many people after him. |

- added: `against his father, / and went over` - in the published text: no

### ether 12:25

| published | switch off | switch on |
|---|---|---|
| Thou hast also made our words powerful and great, | Thou hast also made our words powerful and great, | Thou hast also made our words powerful and great, |
| even that we cannot write them; | even that we cannot write them; | even that we cannot write them; |
| wherefore, when we write | wherefore, when we write | wherefore, when we write |
| we behold our weakness, and stumble because of the placing of our words; | we behold our weakness, and stumble because of the placing of our words; | we behold our weakness, |
| and I fear lest the Gentiles shall mock at our words. | and I fear lest the Gentiles shall mock at our words. | and stumble because of the placing of our words; |
|  |  | and I fear lest the Gentiles shall mock at our words. |

- added: `behold our weakness, / and stumble because` - in the published text: no

### ether 14:2 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| Wherefore every man did cleave unto that which was his own, with his hands, | Wherefore every man did cleave unto that which was his own, with his hands, and would not borrow neither would he lend; | Wherefore every man did cleave unto that which was his own, with his hands, and would not borrow |
| and would not borrow neither would he lend; | and every man kept the hilt of his sword in his right hand, | neither would he lend; |
| and every man kept the hilt of his sword in his right hand, | in the defence of his property | and every man kept the hilt of his sword in his right hand, |
| in the defence of his property | and his own life and of his wives and children. | in the defence of his property |
| and his own life and of his wives and children. |  | and his own life and of his wives and children. |

- added: `would not borrow / neither would he` - in the published text: no

### moroni 7:38

| published | switch off | switch on |
|---|---|---|
| For no man can be saved, according to the words of Christ, | For no man can be saved, according to the words of Christ, | For no man can be saved, according to the words of Christ, |
| save they shall have faith in his name; | save they shall have faith in his name; | save they shall have faith in his name; |
| wherefore, if these things have ceased, | wherefore, if these things have ceased, | wherefore, if these things have ceased, |
| then has faith ceased also; and awful is the state of man, | then has faith ceased also; and awful is the state of man, | then has faith ceased also; |
| for they are as though there had been no redemption made. | for they are as though there had been no redemption made. | and awful is the state of man, |
|  |  | for they are as though there had been no redemption made. |

- added: `faith ceased also; / and awful is` - in the published text: no

## silent: 119 verses changed (64 of them UD-fold held)

Breaks added 94 (66 where the published text breaks), removed 58 (46 where the published text breaks): toward the published text 78, away 74. Skousen (counts only): toward 101, away 51.

### 1nephi 1:6

| published | switch off | switch on |
|---|---|---|
| And it came to pass as he prayed unto the Lord, | And it came to pass as he prayed unto the Lord, | And it came to pass as he prayed unto the Lord, |
| there came a pillar of fire and dwelt upon a rock before him; | there came a pillar of fire and dwelt upon a rock before him; | there came a pillar of fire and dwelt upon a rock before him; |
| and he saw and heard much; and because of the things which he saw and heard he did quake and tremble exceedingly. | and he saw and heard much; and because of the things which he saw and heard he did quake and tremble exceedingly. | and he saw and heard much; |
|  |  | and because of the things which he saw and heard he did quake and tremble exceedingly. |

- added: `and heard much; / and because of` - in the published text: no

### 1nephi 3:25

| published | switch off | switch on |
|---|---|---|
| And it came to pass that when Laban saw our property, and that it was exceedingly great, | And it came to pass that when Laban saw our property, and that it was exceedingly great, | And it came to pass that when Laban saw our property, |
| he did lust after it, | he did lust after it, | and that it was exceedingly great, he did lust after it, |
| insomuch that he thrust us out, | insomuch that he thrust us out, and sent his servants to slay us, that he might obtain our property. | insomuch that he thrust us out, and sent his servants to slay us, that he might obtain our property. |
| and sent his servants to slay us, that he might obtain our property. |  |  |

- added: `saw our property, / and that it` - in the published text: no
- removed: `was exceedingly great, / he did lust` - in the published text: yes

### 1nephi 3:29

| published | switch off | switch on |
|---|---|---|
| And it came to pass as they smote us with a rod, | And it came to pass as they smote us with a rod, | And it came to pass as they smote us with a rod, |
| behold, an angel of the Lord came | behold, an angel of the Lord came and stood before them, | behold, an angel of the Lord came and stood before them, |
| and stood before them, | and he spake unto them, saying: | and he spake unto them, saying: |
| and he spake unto them, saying: | Why do ye smite your younger brother with a rod? | Why do ye smite your younger brother with a rod? |
| Why do ye smite your younger brother with a rod? | Know ye not that the Lord hath chosen him to be a ruler over you, and this because of your iniquities? | Know ye not that the Lord hath chosen him to be a ruler over you, |
| Know ye not that the Lord hath chosen him to be a ruler over you, and this because of your iniquities? | Behold ye shall go up to Jerusalem again, | and this because of your iniquities? |
| Behold ye shall go up to Jerusalem again, | and the Lord will deliver Laban into your hands. | Behold ye shall go up to Jerusalem again, |
| and the Lord will deliver Laban into your hands. |  | and the Lord will deliver Laban into your hands. |

- added: `ruler over you, / and this because` - in the published text: no

### 1nephi 4:2 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| Therefore let us go up; | Therefore let us go up; let us be strong like unto Moses; | Therefore let us go up; let us be strong like unto Moses; |
| let us be strong like unto Moses; | for he truly spake unto the waters of the Red Sea | for he truly spake unto the waters of the Red Sea |
| for he truly spake unto the waters of the Red Sea | and they divided hither and thither, | and they divided hither and thither, |
| and they divided hither and thither, | and our fathers came through, out of captivity, on dry ground, and the armies of Pharaoh did follow | and our fathers came through, out of captivity, on dry ground, |
| and our fathers came through, out of captivity, on dry ground, | and were drowned in the waters of the Red Sea. | and the armies of Pharaoh did follow and were drowned in the waters of the Red Sea. |
| and the armies of Pharaoh did follow |  |  |
| and were drowned in the waters of the Red Sea. |  |  |

- added: `on dry ground, / and the armies` - in the published text: yes
- removed: `Pharaoh did follow / and were drowned` - in the published text: yes

### 1nephi 4:18

| published | switch off | switch on |
|---|---|---|
| Therefore I did obey the voice of the Spirit, | Therefore I did obey the voice of the Spirit, | Therefore I did obey the voice of the Spirit, and took Laban by the hair of the head, |
| and took Laban by the hair of the head, | and took Laban by the hair of the head, | and I smote off his head with his own sword. |
| and I smote off his head with his own sword. | and I smote off his head with his own sword. |  |

- removed: `of the Spirit, / and took Laban` - in the published text: yes

### 1nephi 4:28

| published | switch off | switch on |
|---|---|---|
| And it came to pass that when Laman saw me | And it came to pass that when Laman saw me | And it came to pass that when Laman saw me |
| he was exceedingly frightened, and also Lemuel and Sam. | he was exceedingly frightened, and also Lemuel and Sam. | he was exceedingly frightened, and also Lemuel and Sam. |
| And they fled from before my presence; | And they fled from before my presence; | And they fled from before my presence; for they supposed it was Laban, |
| for they supposed it was Laban, and that he had slain me | for they supposed it was Laban, and that he had slain me | and that he had slain me and had sought to take away their lives also. |
| and had sought to take away their lives also. | and had sought to take away their lives also. |  |

- added: `it was Laban, / and that he` - in the published text: no
- removed: `before my presence; / for they supposed` - in the published text: yes
- removed: `had slain me / and had sought` - in the published text: yes

### 1nephi 4:33 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| And I spake unto him, | And I spake unto him, | And I spake unto him, |
| even with an oath, | even with an oath, | even with an oath, |
| that he need not fear; that he should be a free man like unto us | that he need not fear; that he should be a free man like unto us | that he need not fear; |
| if he would go down in the wilderness with us. | if he would go down in the wilderness with us. | that he should be a free man like unto us |
|  |  | if he would go down in the wilderness with us. |

- added: `need not fear; / that he should` - in the published text: no

### 1nephi 12:7 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| And I also saw and bear record that the Holy Ghost fell upon twelve others; | And I also saw | And I also saw and bear record that the Holy Ghost fell upon twelve others; |
| and they were ordained of God, and chosen. | and bear record that the Holy Ghost fell upon twelve others; | and they were ordained of God, and chosen. |
|  | and they were ordained of God, and chosen. |  |

- removed: `I also saw / and bear record` - in the published text: no

### 1nephi 13:29 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| And after these plain and precious things were taken away | And after these plain and precious things were taken away | And after these plain and precious things were taken away |
| it goeth forth unto all the nations of the Gentiles; | it goeth forth unto all the nations of the Gentiles; and after it goeth forth unto all the nations of the Gentiles, | it goeth forth unto all the nations of the Gentiles; |
| and after it goeth forth unto all the nations of the Gentiles, | yea, even across the many waters which thou hast seen with the Gentiles which have gone forth out of captivity, | and after it goeth forth unto all the nations of the Gentiles, |
| yea, even across the many waters which thou hast seen with the Gentiles which have gone forth out of captivity, | thou seest | yea, even across the many waters which thou hast seen with the Gentiles which have gone forth out of captivity, |
| thou seest | --because of the many plain and precious things which have been taken out of the book, which were plain | thou seest |
| --because of the many plain and precious things which have been taken out of the book, which were plain | unto the understanding of the children of men, | --because of the many plain and precious things which have been taken out of the book, which were plain |
| unto the understanding of the children of men, | according to the plainness which is in the Lamb of God--because of these things which are taken away | unto the understanding of the children of men, |
| according to the plainness which is in the Lamb of God--because of these things which are taken away | out of the gospel of the Lamb, | according to the plainness which is in the Lamb of God--because of these things which are taken away |
| out of the gospel of the Lamb, | an exceedingly great many do stumble, | out of the gospel of the Lamb, |
| an exceedingly great many do stumble, | yea, insomuch that Satan hath great power over them. | an exceedingly great many do stumble, |
| yea, insomuch that Satan hath great power over them. |  | yea, insomuch that Satan hath great power over them. |

- added: `of the Gentiles; / and after it` - in the published text: yes

### 1nephi 13:34 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| And it came to pass that the angel of the Lord spake unto me, saying: | And it came to pass that the angel of the Lord spake unto me, saying: | And it came to pass that the angel of the Lord spake unto me, saying: |
| Behold, saith the Lamb of God, | Behold, saith the Lamb of God, | Behold, saith the Lamb of God, |
| after I have visited the remnant of the house of Israel | after I have visited the remnant of the house of Israel | after I have visited the remnant of the house of Israel |
| --and this remnant of whom I speak is the seed of thy father-- | --and this remnant of whom I speak is the seed of thy father-- | --and this remnant of whom I speak is the seed of thy father-- |
| wherefore, after I have visited them in judgment, | wherefore, after I have visited them in judgment, | wherefore, after I have visited them in judgment, and smitten them by the hand of the Gentiles, |
| and smitten them by the hand of the Gentiles, | and smitten them by the hand of the Gentiles, | and after the Gentiles do stumble exceedingly, |
| and after the Gentiles do stumble exceedingly, | and after the Gentiles do stumble exceedingly, | because of the most plain and precious parts of the gospel of the Lamb which have been kept back |
| because of the most plain and precious parts of the gospel of the Lamb which have been kept back | because of the most plain and precious parts of the gospel of the Lamb which have been kept back | by that abominable church, which is the mother of harlots, |
| by that abominable church, which is the mother of harlots, | by that abominable church, which is the mother of harlots, | saith the Lamb |
| saith the Lamb | saith the Lamb | --I will be merciful unto the Gentiles in that day, |
| --I will be merciful unto the Gentiles in that day, | --I will be merciful unto the Gentiles in that day, | insomuch that I will bring forth unto them, in mine own power, much of my gospel, which shall be plain and precious, |
| insomuch that I will bring forth unto them, in mine own power, | insomuch that I will bring forth unto them, in mine own power, much of my gospel, which shall be plain and precious, | saith the Lamb. |
| much of my gospel, which shall be plain and precious, | saith the Lamb. |  |
| saith the Lamb. |  |  |

- removed: `them in judgment, / and smitten them` - in the published text: yes

### 1nephi 15:20 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| And I did rehearse unto them the words of Isaiah, who spake concerning the restoration of the Jews, | And I did rehearse unto them the words of Isaiah, who spake concerning the restoration of the Jews, or of the house of Israel; | And I did rehearse unto them the words of Isaiah, who spake concerning the restoration of the Jews, or of the house of Israel; |
| or of the house of Israel; | and after they were restored | and after they were restored they should no more be confounded, |
| and after they were restored | they should no more be confounded, neither should they be scattered again. | neither should they be scattered again. |
| they should no more be confounded, | And it came to pass that I did speak many words unto my brethren, that they were pacified | And it came to pass that I did speak many words unto my brethren, that they were pacified |
| neither should they be scattered again. | and did humble themselves before the Lord. | and did humble themselves before the Lord. |
| And it came to pass that I did speak many words unto my brethren, that they were pacified |  |  |
| and did humble themselves before the Lord. |  |  |

- added: `more be confounded, / neither should they` - in the published text: yes
- removed: `they were restored / they should no` - in the published text: yes

### 1nephi 21:24 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| For shall the prey be taken from the mighty, or the lawful captives delivered? | For shall the prey be taken from the mighty, or the lawful captives delivered? | For shall the prey be taken from the mighty, |
|  |  | or the lawful captives delivered? |

- added: `from the mighty, / or the lawful` - in the published text: no

### 2nephi 1:9 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| Wherefore, I, Lehi, have obtained a promise, that inasmuch as those whom the Lord God shall bring out of the land of Jerusalem shall keep his commandments, | Wherefore, I, Lehi, have obtained a promise, that inasmuch as those whom the Lord God shall bring out of the land of Jerusalem shall keep his commandments, | Wherefore, I, Lehi, have obtained a promise, that inasmuch as those whom the Lord God shall bring out of the land of Jerusalem shall keep his commandments, |
| they shall prosper upon the face of this land; | they shall prosper upon the face of this land; | they shall prosper upon the face of this land; |
| and they shall be kept from all other nations, that they may possess this land unto themselves. | and they shall be kept from all other nations, that they may possess this land unto themselves. | and they shall be kept from all other nations, that they may possess this land unto themselves. |
| And if it so be that they shall keep his commandments they shall be blessed upon the face of this land, | And if it so be that they shall keep his commandments | And if it so be that they shall keep his commandments |
| and there shall be none to molest them, | they shall be blessed upon the face of this land, and there shall be none to molest them, | they shall be blessed upon the face of this land, |
| nor to take away the land of their inheritance; | nor to take away the land of their inheritance; | and there shall be none to molest them, nor to take away the land of their inheritance; |
| and they shall dwell safely forever. | and they shall dwell safely forever. | and they shall dwell safely forever. |

- added: `of this land, / and there shall` - in the published text: yes
- removed: `to molest them, / nor to take` - in the published text: yes

### 2nephi 6:6

| published | switch off | switch on |
|---|---|---|
| And now, these are the words: | And now, these are the words: | And now, these are the words: |
| Thus saith the Lord God: | Thus saith the Lord God: | Thus saith the Lord God: |
| Behold, I will lift up mine hand to the Gentiles, | Behold, I will lift up mine hand to the Gentiles, | Behold, I will lift up mine hand to the Gentiles, and set up my standard to the people; |
| and set up my standard to the people; | and set up my standard to the people; | and they shall bring thy sons in their arms, |
| and they shall bring thy sons in their arms, | and they shall bring thy sons in their arms, | and thy daughters shall be carried upon their shoulders. |
| and thy daughters shall be carried upon their shoulders. | and thy daughters shall be carried upon their shoulders. |  |

- removed: `to the Gentiles, / and set up` - in the published text: yes

### 2nephi 6:16 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| For shall the prey be taken from the mighty, or the lawful captive delivered? | For shall the prey be taken from the mighty, or the lawful captive delivered? | For shall the prey be taken from the mighty, |
|  |  | or the lawful captive delivered? |

- added: `from the mighty, / or the lawful` - in the published text: no

### 2nephi 7:2 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| Wherefore, when I came, | Wherefore, when I came, there was no man; | Wherefore, when I came, there was no man; |
| there was no man; | when I called, yea, there was none to answer. | when I called, yea, there was none to answer. |
| when I called, yea, there was none to answer. | O house of Israel, is my hand shortened at all | O house of Israel, is my hand shortened at all |
| O house of Israel, is my hand shortened at all that it cannot redeem, | that it cannot redeem, | that it cannot redeem, or have I no power to deliver? |
| or have I no power to deliver? | or have I no power to deliver? | Behold, at my rebuke I dry up the sea, |
| Behold, at my rebuke I dry up the sea, | Behold, at my rebuke I dry up the sea, | I make their rivers a wilderness and their fish to stink because the waters are dried up, |
| I make their rivers a wilderness and their fish to stink because the waters are dried up, | I make their rivers a wilderness and their fish to stink because the waters are dried up, | and they die because of thirst. |
| and they die because of thirst. | and they die because of thirst. |  |

- removed: `it cannot redeem, / or have I` - in the published text: yes

### 2nephi 9:15 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| And it shall come to pass that when all men shall have passed from this first death unto life, | And it shall come to pass that when all men shall have passed from this first death unto life, insomuch as they have become immortal, | And it shall come to pass that when all men shall have passed from this first death unto life, insomuch as they have become immortal, |
| insomuch as they have become immortal, | they must appear before the judgment-seat of the Holy One of Israel; and then cometh the judgment, | they must appear before the judgment-seat of the Holy One of Israel; |
| they must appear before the judgment-seat of the Holy One of Israel; | and then must they be judged according to the holy judgment of God. | and then cometh the judgment, |
| and then cometh the judgment, |  | and then must they be judged according to the holy judgment of God. |
| and then must they be judged according to the holy judgment of God. |  |  |

- added: `One of Israel; / and then cometh` - in the published text: yes

### 2nephi 9:23

| published | switch off | switch on |
|---|---|---|
| And he commandeth all men that they must repent, | And he commandeth all men that they must repent, | And he commandeth all men that they must repent, and be baptized in his name, |
| and be baptized in his name, | and be baptized in his name, | having perfect faith in the Holy One of Israel, |
| having perfect faith in the Holy One of Israel, | having perfect faith in the Holy One of Israel, | or they cannot be saved in the kingdom of God. |
| or they cannot be saved in the kingdom of God. | or they cannot be saved in the kingdom of God. |  |

- removed: `they must repent, / and be baptized` - in the published text: yes

### 2nephi 13:9

| published | switch off | switch on |
|---|---|---|
| The show of their countenance doth witness against them, | The show of their countenance doth witness against them, | The show of their countenance doth witness against them, and doth declare their sin to be even as Sodom, |
| and doth declare their sin to be even as Sodom, | and doth declare their sin to be even as Sodom, | and they cannot hide it. |
| and they cannot hide it. | and they cannot hide it. | Wo unto their souls, for they have rewarded evil unto themselves! |
| Wo unto their souls, | Wo unto their souls, for they have rewarded evil unto themselves! |  |
| for they have rewarded evil unto themselves! |  |  |

- removed: `witness against them, / and doth declare` - in the published text: yes

### 2nephi 18:9

| published | switch off | switch on |
|---|---|---|
| Associate yourselves, O ye people, | Associate yourselves, O ye people, | Associate yourselves, O ye people, |
| and ye shall be broken in pieces; | and ye shall be broken in pieces; | and ye shall be broken in pieces; and give ear all ye of far countries; gird yourselves, |
| and give ear all ye of far countries; gird yourselves, | and give ear all ye of far countries; gird yourselves, | and ye shall be broken in pieces; gird yourselves, |
| and ye shall be broken in pieces; gird yourselves, | and ye shall be broken in pieces; gird yourselves, | and ye shall be broken in pieces. |
| and ye shall be broken in pieces. | and ye shall be broken in pieces. |  |

- removed: `broken in pieces; / and give ear` - in the published text: yes

### 2nephi 19:3

| published | switch off | switch on |
|---|---|---|
| Thou hast multiplied the nation, | Thou hast multiplied the nation, and increased the joy | Thou hast multiplied the nation, and increased the joy |
| and increased the joy | --they joy before thee according to the joy in harvest, and as men rejoice | --they joy before thee according to the joy in harvest, |
| --they joy before thee according to the joy in harvest, | when they divide the spoil. | and as men rejoice when they divide the spoil. |
| and as men rejoice |  |  |
| when they divide the spoil. |  |  |

- added: `joy in harvest, / and as men` - in the published text: yes
- removed: `as men rejoice / when they divide` - in the published text: yes

### 2nephi 19:5

| published | switch off | switch on |
|---|---|---|
| For every battle of the warrior is with confused noise, | For every battle of the warrior is with confused noise, and garments rolled in blood; | For every battle of the warrior is with confused noise, |
| and garments rolled in blood; | but this shall be with burning and fuel of fire. | and garments rolled in blood; |
| but this shall be with burning and fuel of fire. |  | but this shall be with burning and fuel of fire. |

- added: `with confused noise, / and garments rolled` - in the published text: yes

### 2nephi 20:13

| published | switch off | switch on |
|---|---|---|
| For he saith: | For he saith: | For he saith: |
| By the strength of my hand and by my wisdom I have done these things; | By the strength of my hand and by my wisdom I have done these things; | By the strength of my hand and by my wisdom I have done these things; |
| for I am prudent; | for I am prudent; | for I am prudent; |
| and I have moved the borders of the people, | and I have moved the borders of the people, | and I have moved the borders of the people, and have robbed their treasures, |
| and have robbed their treasures, | and have robbed their treasures, | and I have put down the inhabitants like a valiant man; |
| and I have put down the inhabitants like a valiant man; | and I have put down the inhabitants like a valiant man; |  |

- removed: `of the people, / and have robbed` - in the published text: yes

### 2nephi 25:29

| published | switch off | switch on |
|---|---|---|
| And now behold, I say unto you that the right way is to believe in Christ, | And now behold, I say unto you that the right way is to believe in Christ, | And now behold, I say unto you that the right way is to believe in Christ, |
| and deny him not; | and deny him not; | and deny him not; |
| and Christ is the Holy One of Israel; | and Christ is the Holy One of Israel; | and Christ is the Holy One of Israel; |
| wherefore ye must bow down before him, | wherefore ye must bow down before him, | wherefore ye must bow down before him, and worship him with all your might, mind, and strength, |
| and worship him with all your might, mind, and strength, | and worship him with all your might, mind, and strength, and your whole soul; | and your whole soul; |
| and your whole soul; | and if ye do this ye shall in nowise be cast out. | and if ye do this ye shall in nowise be cast out. |
| and if ye do this |  |  |
| ye shall in nowise be cast out. |  |  |

- added: `mind, and strength, / and your whole` - in the published text: yes
- removed: `down before him, / and worship him` - in the published text: yes

### 2nephi 26:28

| published | switch off | switch on |
|---|---|---|
| Behold, hath the Lord commanded any that they should not partake of his goodness? | Behold, hath the Lord commanded any that they should not partake of his goodness? | Behold, hath the Lord commanded any that they should not partake of his goodness? |
| Behold I say unto you, Nay; | Behold I say unto you, Nay; but all men are privileged the one like unto the other, | Behold I say unto you, Nay; |
| but all men are privileged the one like unto the other, | and none are forbidden. | but all men are privileged the one like unto the other, |
| and none are forbidden. |  | and none are forbidden. |

- added: `unto you, Nay; / but all men` - in the published text: yes

### 2nephi 26:32 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| And again, the Lord God hath commanded that men should not murder; that they should not lie; | And again, the Lord God hath commanded that men should not murder; that they should not lie; | And again, the Lord God hath commanded that men should not murder; |
| that they should not steal; | that they should not steal; | that they should not lie; |
| that they should not take the name of the Lord their God in vain; | that they should not take the name of the Lord their God in vain; | that they should not steal; |
| that they should not envy; | that they should not envy; | that they should not take the name of the Lord their God in vain; |
| that they should not have malice; | that they should not have malice; | that they should not envy; |
| that they should not contend one with another; | that they should not contend one with another; | that they should not have malice; |
| that they should not commit whoredoms; | that they should not commit whoredoms; | that they should not contend one with another; |
| and that they should do none of these things; | and that they should do none of these things; | that they should not commit whoredoms; |
| for whoso doeth them shall perish. | for whoso doeth them shall perish. | and that they should do none of these things; |
|  |  | for whoso doeth them shall perish. |

- added: `should not murder; / that they should` - in the published text: no

### 2nephi 28:23 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| Yea, they are grasped with death, and hell; and death, and hell, and the devil, | Yea, they are grasped with death, and hell; and death, and hell, and the devil, | Yea, they are grasped with death, and hell; |
| and all that have been seized therewith must stand before the throne of God, | and all that have been seized therewith must stand before the throne of God, | and death, and hell, and the devil, |
| and be judged according to their works, from whence they must go into the place prepared for them, | and be judged according to their works, from whence they must go into the place prepared for them, | and all that have been seized therewith must stand before the throne of God, |
| even a lake of fire and brimstone, which is endless torment. | even a lake of fire and brimstone, which is endless torment. | and be judged according to their works, from whence they must go into the place prepared for them, |
|  |  | even a lake of fire and brimstone, which is endless torment. |

- added: `death, and hell; / and death, and` - in the published text: no

### 2nephi 29:9 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| And I do this that I may prove unto many that I am the same yesterday, today, and forever; | And I do this | And I do this that I may prove unto many that I am the same yesterday, today, and forever; |
| and that I speak forth my words according to mine own pleasure. | that I may prove unto many that I am the same yesterday, today, and forever; | and that I speak forth my words according to mine own pleasure. |
| And because that I have spoken one word ye need not suppose that I cannot speak another; for my work is not yet finished; | and that I speak forth my words according to mine own pleasure. | And because that I have spoken one word |
| neither shall it be until the end of man, neither from that time henceforth and forever. | And because that I have spoken one word | ye need not suppose that I cannot speak another; for my work is not yet finished; |
|  | ye need not suppose that I cannot speak another; for my work is not yet finished; | neither shall it be until the end of man, neither from that time henceforth and forever. |
|  | neither shall it be until the end of man, neither from that time henceforth and forever. |  |

- removed: `I do this / that I may` - in the published text: no

### 2nephi 33:10

| published | switch off | switch on |
|---|---|---|
| And now, my beloved brethren, and also Jew, and all ye ends of the earth, hearken unto these words | And now, my beloved brethren, and also Jew, and all ye ends of the earth, hearken unto these words | And now, my beloved brethren, and also Jew, |
| and believe in Christ; | and believe in Christ; | and all ye ends of the earth, hearken unto these words |
| and if ye believe not in these words believe in Christ. | and if ye believe not in these words believe in Christ. | and believe in Christ; |
| And if ye shall believe in Christ | And if ye shall believe in Christ | and if ye believe not in these words believe in Christ. |
| ye will believe in these words, | ye will believe in these words, for they are the words of Christ, | And if ye shall believe in Christ ye will believe in these words, |
| for they are the words of Christ, | and he hath given them unto me; | for they are the words of Christ, |
| and he hath given them unto me; | and they teach all men that they should do good. | and he hath given them unto me; |
| and they teach all men that they should do good. |  | and they teach all men that they should do good. |

- added: `and also Jew, / and all ye` - in the published text: no
- added: `in these words, / for they are` - in the published text: yes
- removed: `believe in Christ / ye will believe` - in the published text: yes

### jacob 3:1

| published | switch off | switch on |
|---|---|---|
| But behold, I, Jacob, would speak unto you that are pure in heart. | But behold, I, Jacob, would speak unto you that are pure in heart. | But behold, I, Jacob, would speak unto you that are pure in heart. |
| Look unto God with firmness of mind, | Look unto God with firmness of mind, | Look unto God with firmness of mind, and pray unto him with exceeding faith, |
| and pray unto him with exceeding faith, | and pray unto him with exceeding faith, | and he will console you in your afflictions, |
| and he will console you in your afflictions, | and he will console you in your afflictions, | and he will plead your cause, and send down justice upon those who seek your destruction. |
| and he will plead your cause, | and he will plead your cause, and send down justice upon those who seek your destruction. |  |
| and send down justice upon those who seek your destruction. |  |  |

- removed: `firmness of mind, / and pray unto` - in the published text: yes

### jacob 3:5 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| Behold, the Lamanites your brethren, whom ye hate because of their filthiness and the cursing which hath come upon their skins, | Behold, the Lamanites your brethren, whom ye hate because of their filthiness and the cursing which hath come upon their skins, | Behold, the Lamanites your brethren, whom ye hate because of their filthiness and the cursing which hath come upon their skins, |
| are more righteous than you; | are more righteous than you; | are more righteous than you; |
| for they have not forgotten the commandment of the Lord, which was given unto our father-- | for they have not forgotten the commandment of the Lord, which was given unto our father--that they should have save it were one wife, | for they have not forgotten the commandment of the Lord, which was given unto our father--that they should have save it were one wife, |
| that they should have save it were one wife, | and concubines they should have none, and there should not be whoredoms committed among them. | and concubines they should have none, |
| and concubines they should have none, and there should not be whoredoms committed among them. |  | and there should not be whoredoms committed among them. |

- added: `should have none, / and there should` - in the published text: no

### jacob 5:4

| published | switch off | switch on |
|---|---|---|
| And it came to pass that the master of the vineyard went forth, | And it came to pass that the master of the vineyard went forth, | And it came to pass that the master of the vineyard went forth, |
| and he saw that his olive tree began to decay; | and he saw that his olive tree began to decay; | and he saw that his olive tree began to decay; |
| and he said: | and he said: | and he said: |
| I will prune it, | I will prune it, and dig about it, | I will prune it, and dig about it, |
| and dig about it, | and nourish it, that perhaps it may shoot forth young and tender branches, and it perish not. | and nourish it, that perhaps it may shoot forth young and tender branches, |
| and nourish it, that perhaps it may shoot forth young and tender branches, and it perish not. |  | and it perish not. |

- added: `and tender branches, / and it perish` - in the published text: no

### jacob 7:26 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| And it came to pass that I, Jacob, began to be old; | And it came to pass that I, Jacob, began to be old; | And it came to pass that I, Jacob, began to be old; |
| and the record of this people being kept on the other plates of Nephi, wherefore, I conclude this record, | and the record of this people being kept on the other plates of Nephi, | and the record of this people being kept on the other plates of Nephi, |
| declaring that I have written according to the best of my knowledge, | wherefore, I conclude this record, | wherefore, I conclude this record, |
| by saying that the time passed away with us, | declaring that I have written according to the best of my knowledge, | declaring that I have written according to the best of my knowledge, |
| and also our lives passed away like | by saying that the time passed away with us, and also our lives passed away | by saying that the time passed away with us, |
| as it were unto us a dream, | like as it were unto us a dream, | and also our lives passed away |
| we being a lonesome | we being a lonesome and a solemn people, wanderers, cast out from Jerusalem, | like as it were unto us a dream, |
| and a solemn people, wanderers, cast out from Jerusalem, born in tribulation, in a wilderness, | born in tribulation, in a wilderness, | we being a lonesome and a solemn people, wanderers, cast out from Jerusalem, |
| and hated of our brethren, which caused wars and contentions; | and hated of our brethren, which caused wars and contentions; | born in tribulation, in a wilderness, |
| wherefore, we did mourn out our days. | wherefore, we did mourn out our days. | and hated of our brethren, which caused wars and contentions; |
|  |  | wherefore, we did mourn out our days. |

- added: `away with us, / and also our` - in the published text: yes

### enos 1:13 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| And now behold, this was the desire which I desired of him-- | And now behold, this was the desire which I desired of him--that if it should so be, that my people, the Nephites, | And now behold, this was the desire which I desired of him--that if it should so be, that my people, the Nephites, |
| that if it should so be, that my people, the Nephites, should fall into transgression, | should fall into transgression, and by any means be destroyed, | should fall into transgression, |
| and by any means be destroyed, | and the Lamanites should not be destroyed, | and by any means be destroyed, |
| and the Lamanites should not be destroyed, | that the Lord God would preserve a record of my people, the Nephites; | and the Lamanites should not be destroyed, |
| that the Lord God would preserve a record of my people, the Nephites; | even if it so be by the power of his holy arm, | that the Lord God would preserve a record of my people, the Nephites; |
| even if it so be by the power of his holy arm, | that it might be brought forth at some future day unto the Lamanites, | even if it so be by the power of his holy arm, |
| that it might be brought forth at some future day unto the Lamanites, | that, perhaps, they might be brought unto salvation-- | that it might be brought forth at some future day unto the Lamanites, |
| that, perhaps, they might be brought unto salvation-- |  | that, perhaps, they might be brought unto salvation-- |

- added: `fall into transgression, / and by any` - in the published text: yes

### mosiah 2:10 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| I have not commanded you to come up hither that ye should fear me, or that ye should think that I of myself am more than a mortal man. | I have not commanded you to come up hither | I have not commanded you to come up hither |
|  | that ye should fear me, or that ye should think that I of myself am more than a mortal man. | that ye should fear me, |
|  |  | or that ye should think that I of myself am more than a mortal man. |

- added: `should fear me, / or that ye` - in the published text: no

### mosiah 2:24 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| And secondly, he doth require that ye should do as he hath commanded you; | And secondly, he doth require that ye should do as he hath commanded you; | And secondly, he doth require that ye should do as he hath commanded you; |
| for which if ye do, | for which if ye do, | for which if ye do, |
| he doth immediately bless you; | he doth immediately bless you; | he doth immediately bless you; |
| and therefore he hath paid you. | and therefore he hath paid you. | and therefore he hath paid you. |
| And ye are still indebted unto him, | And ye are still indebted unto him, | And ye are still indebted unto him, |
| and are, and will be, forever and ever; therefore, of what have ye to boast? | and are, and will be, forever and ever; therefore, | and are, and will be, forever and ever; |
|  | of what have ye to boast? | therefore, of what have ye to boast? |

- added: `forever and ever; / therefore, of what` - in the published text: no
- removed: `and ever; therefore, / of what have` - in the published text: no

### mosiah 11:16

| published | switch off | switch on |
|---|---|---|
| And it came to pass that the Lamanites began to come in upon his people, upon small numbers, | And it came to pass that the Lamanites began to come in upon his people, upon small numbers, | And it came to pass that the Lamanites began to come in upon his people, upon small numbers, |
| and to slay them in their fields, | and to slay them in their fields, and while they were tending their flocks. | and to slay them in their fields, |
| and while they were tending their flocks. |  | and while they were tending their flocks. |

- added: `in their fields, / and while they` - in the published text: yes

### mosiah 11:19 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| And now, because of this great victory they were lifted up in the pride of their hearts; | And now, because of this great victory they were lifted up in the pride of their hearts; | And now, because of this great victory they were lifted up in the pride of their hearts; |
| they did boast in their own strength, | they did boast in their own strength, | they did boast in their own strength, |
| saying that their fifty could stand against thousands of the Lamanites; | saying that their fifty could stand against thousands of the Lamanites; | saying that their fifty could stand against thousands of the Lamanites; |
| and thus they did boast, | and thus they did boast, | and thus they did boast, and did delight in blood, and the shedding of the blood of their brethren, |
| and did delight in blood, | and did delight in blood, and the shedding of the blood of their brethren, and this because of the wickedness of their king and priests. | and this because of the wickedness of their king and priests. |
| and the shedding of the blood of their brethren, |  |  |
| and this because of the wickedness of their king and priests. |  |  |

- added: `of their brethren, / and this because` - in the published text: yes
- removed: `they did boast, / and did delight` - in the published text: yes

### mosiah 11:25

| published | switch off | switch on |
|---|---|---|
| And except they repent in sackcloth and ashes, | And except they repent in sackcloth and ashes, and cry mightily to the Lord their God, | And except they repent in sackcloth and ashes, and cry mightily to the Lord their God, |
| and cry mightily to the Lord their God, | I will not hear their prayers, | I will not hear their prayers, |
| I will not hear their prayers, | neither will I deliver them out of their afflictions; and thus saith the Lord, | neither will I deliver them out of their afflictions; |
| neither will I deliver them out of their afflictions; | and thus hath he commanded me. | and thus saith the Lord, |
| and thus saith the Lord, |  | and thus hath he commanded me. |
| and thus hath he commanded me. |  |  |

- added: `of their afflictions; / and thus saith` - in the published text: yes

### mosiah 11:27

| published | switch off | switch on |
|---|---|---|
| Now when king Noah had heard of the words which Abinadi had spoken unto the people, he was also wroth; | Now when king Noah had heard of the words which Abinadi had spoken unto the people, he was also wroth; | Now when king Noah had heard of the words which Abinadi had spoken unto the people, he was also wroth; |
| and he said: | and he said: | and he said: |
| Who is Abinadi, | Who is Abinadi, | Who is Abinadi, that I and my people should be judged of him, |
| that I and my people should be judged of him, or who is the Lord, that shall bring upon my people such great affliction? | that I and my people should be judged of him, or who is the Lord, that shall bring upon my people such great affliction? | or who is the Lord, that shall bring upon my people such great affliction? |

- added: `judged of him, / or who is` - in the published text: no
- removed: `Who is Abinadi, / that I and` - in the published text: yes

### mosiah 18:23 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| And he commanded them that they should observe the sabbath day, and keep it holy, | And he commanded them that they should observe the sabbath day, | And he commanded them that they should observe the sabbath day, and keep it holy, |
| and also every day they should give thanks to the Lord their God. | and keep it holy, | and also every day they should give thanks to the Lord their God. |
|  | and also every day they should give thanks to the Lord their God. |  |

- removed: `the sabbath day, / and keep it` - in the published text: no

### mosiah 20:13

| published | switch off | switch on |
|---|---|---|
| And they took him | And they took him and bound up his wounds, and brought him before Limhi, and said: | And they took him and bound up his wounds, and brought him before Limhi, and said: |
| and bound up his wounds, | Behold, here is the king of the Lamanites; | Behold, here is the king of the Lamanites; |
| and brought him before Limhi, and said: | he having received a wound | he having received a wound |
| Behold, here is the king of the Lamanites; | has fallen among their dead, | has fallen among their dead, |
| he having received a wound | and they have left him; | and they have left him; |
| has fallen among their dead, | and behold, we have brought him before you; | and behold, we have brought him before you; and now let us slay him. |
| and they have left him; | and now let us slay him. |  |
| and behold, we have brought him before you; |  |  |
| and now let us slay him. |  |  |

- removed: `him before you; / and now let` - in the published text: yes

### mosiah 20:21 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| For are not the words of Abinadi fulfilled, | For are not the words of Abinadi fulfilled, which he prophesied against us--and all this | For are not the words of Abinadi fulfilled, which he prophesied against us-- |
| which he prophesied against us--and all this because we would not hearken unto the words of the Lord, | because we would not hearken unto the words of the Lord, and turn from our iniquities? | and all this because we would not hearken unto the words of the Lord, and turn from our iniquities? |
| and turn from our iniquities? |  |  |

- added: `prophesied against us-- / and all this` - in the published text: no
- removed: `and all this / because we would` - in the published text: no

### mosiah 25:13 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| And now all the people of Zarahemla were numbered with the Nephites, | And now all the people of Zarahemla were numbered with the Nephites, and this because the kingdom had been conferred upon none | And now all the people of Zarahemla were numbered with the Nephites, |
| and this because the kingdom had been conferred upon none | but those who were descendants of Nephi. | and this because the kingdom had been conferred upon none but those who were descendants of Nephi. |
| but those who were descendants of Nephi. |  |  |

- added: `with the Nephites, / and this because` - in the published text: yes
- removed: `conferred upon none / but those who` - in the published text: yes

### mosiah 29:12 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| Now it is better that a man should be judged of God than of man, | Now it is better that a man should be judged of God than of man, | Now it is better that a man should be judged of God than of man, |
| for the judgments of God | for the judgments of God are always just, but the judgments of man are not always just. | for the judgments of God are always just, |
| are always just, |  | but the judgments of man are not always just. |
| but the judgments of man are not always just. |  |  |

- added: `are always just, / but the judgments` - in the published text: yes

### mosiah 29:47 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| And thus ended the reign of the kings over the people of Nephi; | And thus ended the reign of the kings over the people of Nephi; and thus ended the days of Alma, | And thus ended the reign of the kings over the people of Nephi; |
| and thus ended the days of Alma, | who was the founder of their church. | and thus ended the days of Alma, |
| who was the founder of their church. |  | who was the founder of their church. |

- added: `people of Nephi; / and thus ended` - in the published text: yes

### alma 3:3 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| And now as many of the Lamanites and the Amlicites who had been slain upon the bank of the river Sidon were cast into the waters of Sidon; | And now as many of the Lamanites and the Amlicites who had been slain upon the bank of the river Sidon | And now as many of the Lamanites and the Amlicites who had been slain upon the bank of the river Sidon |
| and behold their bones are in the depths of the sea, | were cast into the waters of Sidon; and behold their bones are in the depths of the sea, | were cast into the waters of Sidon; |
| and they are many. | and they are many. | and behold their bones are in the depths of the sea, |
|  |  | and they are many. |

- added: `waters of Sidon; / and behold their` - in the published text: yes

### alma 5:7

| published | switch off | switch on |
|---|---|---|
| Behold, he changed their hearts; | Behold, he changed their hearts; | Behold, he changed their hearts; |
| yea, he awakened them out of a deep sleep, | yea, he awakened them out of a deep sleep, | yea, he awakened them out of a deep sleep, |
| and they awoke unto God. | and they awoke unto God. | and they awoke unto God. |
| Behold, they were in the midst of darkness; | Behold, they were in the midst of darkness; | Behold, they were in the midst of darkness; |
| nevertheless, their souls were illuminated by the light of the everlasting word; | nevertheless, their souls were illuminated by the light of the everlasting word; | nevertheless, their souls were illuminated by the light of the everlasting word; |
| yea, they were encircled about by the bands of death, | yea, they were encircled about by the bands of death, and the chains of hell, | yea, they were encircled about by the bands of death, |
| and the chains of hell, | and an everlasting destruction did await them. | and the chains of hell, |
| and an everlasting destruction did await them. |  | and an everlasting destruction did await them. |

- added: `bands of death, / and the chains` - in the published text: yes

### alma 11:46

| published | switch off | switch on |
|---|---|---|
| Now, when Amulek had finished these words | Now, when Amulek had finished these words | Now, when Amulek had finished these words |
| the people began again to be astonished, | the people began again to be astonished, | the people began again to be astonished, |
| and also Zeezrom began to tremble. | and also Zeezrom began to tremble. | and also Zeezrom began to tremble. |
| And thus ended the words of Amulek, | And thus ended the words of Amulek, or this is all that I have written. | And thus ended the words of Amulek, |
| or this is all that I have written. |  | or this is all that I have written. |

- added: `words of Amulek, / or this is` - in the published text: yes

### alma 14:24 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| And the chief judge stood before them, | And the chief judge stood before them, | And the chief judge stood before them, |
| and smote them again, | and smote them again, | and smote them again, |
| and said unto them: | and said unto them: | and said unto them: |
| If ye have the power of God deliver yourselves from these bands, | If ye have the power of God | If ye have the power of God deliver yourselves from these bands, |
| and then we will believe that the Lord will destroy this people according to your words. | deliver yourselves from these bands, | and then we will believe that the Lord will destroy this people according to your words. |
|  | and then we will believe that the Lord will destroy this people according to your words. |  |

- removed: `power of God / deliver yourselves from` - in the published text: no

### alma 17:31

| published | switch off | switch on |
|---|---|---|
| And it came to pass that he flattered them by his words, saying: | And it came to pass that he flattered them by his words, saying: | And it came to pass that he flattered them by his words, saying: |
| My brethren, be of good cheer | My brethren, be of good cheer | My brethren, be of good cheer and let us go in search of the flocks, |
| and let us go in search of the flocks, | and let us go in search of the flocks, | and we will gather them together and bring them back unto the place of water; |
| and we will gather them together | and we will gather them together and bring them back unto the place of water; | and thus we will preserve the flocks unto the king |
| and bring them back unto the place of water; | and thus we will preserve the flocks unto the king | and he will not slay us. |
| and thus we will preserve the flocks unto the king | and he will not slay us. |  |
| and he will not slay us. |  |  |

- removed: `of good cheer / and let us` - in the published text: yes

### alma 19:18 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| And they began to assemble themselves together unto the house of the king. | And they began to assemble themselves together unto the house of the king. | And they began to assemble themselves together unto the house of the king. |
| And there came a multitude, and to their astonishment, they beheld the king, | And there came a multitude, and to their astonishment, they beheld the king, and the queen, and their servants prostrate upon the earth, | And there came a multitude, |
| and the queen, and their servants prostrate upon the earth, | and they all lay there as though they were dead; | and to their astonishment, they beheld the king, and the queen, and their servants prostrate upon the earth, |
| and they all lay there | and they also saw Ammon, | and they all lay there as though they were dead; |
| as though they were dead; | and behold, he was a Nephite. | and they also saw Ammon, |
| and they also saw Ammon, |  | and behold, he was a Nephite. |
| and behold, he was a Nephite. |  |  |

- added: `came a multitude, / and to their` - in the published text: no

### alma 19:24

| published | switch off | switch on |
|---|---|---|
| And it came to pass that when the multitude beheld that the man had fallen dead, who lifted the sword to slay Ammon, | And it came to pass that when the multitude beheld that the man had fallen dead, who lifted the sword to slay Ammon, | And it came to pass that when the multitude beheld that the man had fallen dead, who lifted the sword to slay Ammon, |
| fear came upon them all, | fear came upon them all, and they durst not put forth their hands to touch him | fear came upon them all, |
| and they durst not put forth their hands to touch him | or any of those who had fallen; | and they durst not put forth their hands to touch him or any of those who had fallen; |
| or any of those who had fallen; | and they began to marvel again among themselves what could be the cause of this great power, | and they began to marvel again among themselves what could be the cause of this great power, |
| and they began to marvel again among themselves what could be the cause of this great power, | or what all these things could mean. | or what all these things could mean. |
| or what all these things could mean. |  |  |

- added: `upon them all, / and they durst` - in the published text: yes
- removed: `to touch him / or any of` - in the published text: yes

### alma 19:30

| published | switch off | switch on |
|---|---|---|
| And when she had said this, she clasped her hands, | And when she had said this, she clasped her hands, | And when she had said this, she clasped her hands, |
| being filled with joy, | being filled with joy, speaking many words which were not understood; | being filled with joy, speaking many words which were not understood; |
| speaking many words which were not understood; | and when she had done this, | and when she had done this, |
| and when she had done this, | she took the king, Lamoni, by the hand, and behold he arose and stood upon his feet. | she took the king, Lamoni, by the hand, |
| she took the king, Lamoni, by the hand, and behold he arose |  | and behold he arose and stood upon his feet. |
| and stood upon his feet. |  |  |

- added: `by the hand, / and behold he` - in the published text: no

### alma 19:33 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| And it came to pass that when Ammon arose | And it came to pass that when Ammon arose | And it came to pass that when Ammon arose he also administered unto them, |
| he also administered unto them, | he also administered unto them, and also did all the servants of Lamoni; | and also did all the servants of Lamoni; |
| and also did all the servants of Lamoni; | and they did all declare unto the people the selfsame thing--that their hearts had been changed; | and they did all declare unto the people the selfsame thing--that their hearts had been changed; |
| and they did all declare unto the people the selfsame thing--that their hearts had been changed; | that they had no more desire to do evil. | that they had no more desire to do evil. |
| that they had no more desire to do evil. |  |  |

- added: `administered unto them, / and also did` - in the published text: yes
- removed: `when Ammon arose / he also administered` - in the published text: yes

### alma 22:19 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| And it came to pass that his servants ran | And it came to pass that his servants ran and told the queen all that had happened unto the king. | And it came to pass that his servants ran and told the queen all that had happened unto the king. |
| and told the queen all that had happened unto the king. | And she came in unto the king; and when she saw him lay | And she came in unto the king; |
| And she came in unto the king; | as if he were dead, | and when she saw him lay as if he were dead, |
| and when she saw him lay | and also Aaron and his brethren standing | and also Aaron and his brethren standing |
| as if he were dead, and also Aaron and his brethren standing as though they had been the cause of his fall, | as though they had been the cause of his fall, | as though they had been the cause of his fall, |
| she was angry with them, | she was angry with them, | she was angry with them, |
| and commanded that her servants, or the servants of the king, should take them | and commanded that her servants, or the servants of the king, should take them and slay them. | and commanded that her servants, or the servants of the king, should take them and slay them. |
| and slay them. |  |  |

- added: `unto the king; / and when she` - in the published text: yes
- removed: `saw him lay / as if he` - in the published text: yes

### alma 25:6 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| For many of them, | For many of them, | For many of them, |
| after having suffered much loss and so many afflictions, | after having suffered much loss and so many afflictions, | after having suffered much loss and so many afflictions, |
| began to be stirred up in remembrance of the words which Aaron and his brethren had preached to them in their land; | began to be stirred up in remembrance of the words which Aaron and his brethren had preached to them in their land; | began to be stirred up in remembrance of the words which Aaron and his brethren had preached to them in their land; |
| therefore they began to disbelieve the traditions of their fathers, | therefore they began to disbelieve the traditions of their fathers, | therefore they began to disbelieve the traditions of their fathers, and to believe in the Lord, |
| and to believe in the Lord, and that he gave great power unto the Nephites; | and to believe in the Lord, and that he gave great power unto the Nephites; | and that he gave great power unto the Nephites; |
| and thus there were many of them converted in the wilderness. | and thus there were many of them converted in the wilderness. | and thus there were many of them converted in the wilderness. |

- added: `in the Lord, / and that he` - in the published text: no
- removed: `of their fathers, / and to believe` - in the published text: yes

### alma 30:6

| published | switch off | switch on |
|---|---|---|
| But it came to pass in the latter end of the seventeenth year, there came a man into the land of Zarahemla, and he was Anti-Christ, | But it came to pass in the latter end of the seventeenth year, there came a man into the land of Zarahemla, and he was Anti-Christ, | But it came to pass in the latter end of the seventeenth year, there came a man into the land of Zarahemla, |
| for he began to preach unto the people against the prophecies which had been spoken by the prophets, concerning the coming of Christ. | for he began to preach unto the people against the prophecies which had been spoken by the prophets, concerning the coming of Christ. | and he was Anti-Christ, |
|  |  | for he began to preach unto the people against the prophecies which had been spoken by the prophets, concerning the coming of Christ. |

- added: `land of Zarahemla, / and he was` - in the published text: no

### alma 32:5 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| And they came unto Alma; | And they came unto Alma; and the one who was the foremost among them said unto him: | And they came unto Alma; |
| and the one who was the foremost among them said unto him: | Behold, what shall these my brethren do, | and the one who was the foremost among them said unto him: |
| Behold, what shall these my brethren do, | for they are despised of all men because of their poverty, | Behold, what shall these my brethren do, |
| for they are despised of all men because of their poverty, | yea, and more especially by our priests; | for they are despised of all men because of their poverty, |
| yea, and more especially by our priests; | for they have cast us out of our synagogues which we have labored abundantly to build with our own hands; | yea, and more especially by our priests; |
| for they have cast us out of our synagogues which we have labored abundantly | and they have cast us out because of our exceeding poverty; | for they have cast us out of our synagogues which we have labored abundantly to build with our own hands; |
| to build with our own hands; | and we have no place to worship our God; | and they have cast us out because of our exceeding poverty; |
| and they have cast us out because of our exceeding poverty; | and behold, what shall we do? | and we have no place to worship our God; |
| and we have no place to worship our God; |  | and behold, what shall we do? |
| and behold, what shall we do? |  |  |

- added: `came unto Alma; / and the one` - in the published text: yes

### alma 32:12

| published | switch off | switch on |
|---|---|---|
| I say unto you, it is well that ye are cast out of your synagogues, that ye may be humble, | I say unto you, it is well that ye are cast out of your synagogues, that ye may be humble, | I say unto you, it is well that ye are cast out of your synagogues, that ye may be humble, |
| and that ye may learn wisdom; | and that ye may learn wisdom; | and that ye may learn wisdom; |
| for it is necessary that ye should learn wisdom; | for it is necessary that ye should learn wisdom; | for it is necessary that ye should learn wisdom; |
| for it is because that ye are cast out, | for it is because that ye are cast out, that ye are despised of your brethren | for it is because that ye are cast out, |
| that ye are despised of your brethren | because of your exceeding poverty, that ye are brought to a lowliness of heart; | that ye are despised of your brethren |
| because of your exceeding poverty, | for ye are necessarily brought to be humble. | because of your exceeding poverty, |
| that ye are brought to a lowliness of heart; |  | that ye are brought to a lowliness of heart; |
| for ye are necessarily brought to be humble. |  | for ye are necessarily brought to be humble. |

- added: `are cast out, / that ye are` - in the published text: yes
- added: `your exceeding poverty, / that ye are` - in the published text: yes

### alma 32:34 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| And now, behold, is your knowledge perfect? | And now, behold, is your knowledge perfect? | And now, behold, is your knowledge perfect? |
| Yea, your knowledge is perfect in that thing, | Yea, your knowledge is perfect in that thing, | Yea, your knowledge is perfect in that thing, |
| and your faith is dormant; | and your faith is dormant; | and your faith is dormant; |
| and this because you know, | and this because you know, | and this because you know, |
| for ye know that the word hath swelled your souls, | for ye know that the word hath swelled your souls, | for ye know that the word hath swelled your souls, |
| and ye also know that it hath sprouted up, that your understanding doth begin to be enlightened, | and ye also know that it hath sprouted up, that your understanding doth begin to be enlightened, | and ye also know that it hath sprouted up, |
| and your mind doth begin to expand. | and your mind doth begin to expand. | that your understanding doth begin to be enlightened, |
|  |  | and your mind doth begin to expand. |

- added: `hath sprouted up, / that your understanding` - in the published text: no

### alma 33:20

| published | switch off | switch on |
|---|---|---|
| But few understood the meaning of those things, | But few understood the meaning of those things, and this because of the hardness of their hearts. | But few understood the meaning of those things, |
| and this because of the hardness of their hearts. | But there were many who were so hardened that they would not look, | and this because of the hardness of their hearts. |
| But there were many who were so hardened that they would not look, | therefore they perished. | But there were many who were so hardened that they would not look, |
| therefore they perished. | Now the reason they would not look is because they did not believe that it would heal them. | therefore they perished. |
| Now the reason they would not look is because they did not believe that it would heal them. |  | Now the reason they would not look is because they did not believe that it would heal them. |

- added: `of those things, / and this because` - in the published text: yes

### alma 34:10 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| For it is expedient that there should be a great and last sacrifice; | For it is expedient that there should be a great and last sacrifice; | For it is expedient that there should be a great and last sacrifice; |
| yea, not a sacrifice of man, | yea, not a sacrifice of man, neither of beast, neither of any manner of fowl; | yea, not a sacrifice of man, neither of beast, neither of any manner of fowl; |
| neither of beast, neither of any manner of fowl; | for it shall not be a human sacrifice; but it must be an infinite and eternal sacrifice. | for it shall not be a human sacrifice; |
| for it shall not be a human sacrifice; |  | but it must be an infinite and eternal sacrifice. |
| but it must be an infinite and eternal sacrifice. |  |  |

- added: `a human sacrifice; / but it must` - in the published text: yes

### alma 34:35

| published | switch off | switch on |
|---|---|---|
| For behold, if ye have procrastinated the day of your repentance even until death, behold, ye have become subjected to the spirit of the devil, | For behold, if ye have procrastinated the day of your repentance even until death, behold, ye have become subjected to the spirit of the devil, | For behold, if ye have procrastinated the day of your repentance even until death, behold, ye have become subjected to the spirit of the devil, |
| and he doth seal you his; | and he doth seal you his; | and he doth seal you his; |
| therefore, the Spirit of the Lord hath withdrawn from you, | therefore, the Spirit of the Lord hath withdrawn from you, | therefore, the Spirit of the Lord hath withdrawn from you, and hath no place in you, |
| and hath no place in you, | and hath no place in you, | and the devil hath all power over you; |
| and the devil hath all power over you; | and the devil hath all power over you; | and this is the final state of the wicked. |
| and this is the final state of the wicked. | and this is the final state of the wicked. |  |

- removed: `withdrawn from you, / and hath no` - in the published text: yes

### alma 37:7

| published | switch off | switch on |
|---|---|---|
| And the Lord God doth work by means to bring about his great and eternal purposes; | And the Lord God doth work by means to bring about his great and eternal purposes; | And the Lord God doth work by means to bring about his great and eternal purposes; |
| and by very small means the Lord doth confound the wise | and by very small means the Lord doth confound the wise | and by very small means the Lord doth confound the wise and bringeth about the salvation of many souls. |
| and bringeth about the salvation of many souls. | and bringeth about the salvation of many souls. |  |

- removed: `confound the wise / and bringeth about` - in the published text: yes

### alma 42:23 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| But God ceaseth not to be God, | But God ceaseth not to be God, | But God ceaseth not to be God, |
| and mercy claimeth | and mercy claimeth | and mercy claimeth |
| the penitent, and mercy cometh because of the atonement; and the atonement bringeth to pass the resurrection of the dead; | the penitent, and mercy cometh because of the atonement; and the atonement bringeth to pass | the penitent, and mercy cometh because of the atonement; |
| and the resurrection of the dead bringeth back men into the presence of God; | the resurrection of the dead; | and the atonement bringeth to pass |
| and thus they are restored into his presence, to be judged according to their works, according to the law and justice. | and the resurrection of the dead bringeth back men into the presence of God; | the resurrection of the dead; |
|  | and thus they are restored into his presence, to be judged according to their works, according to the law and justice. | and the resurrection of the dead bringeth back men into the presence of God; |
|  |  | and thus they are restored into his presence, to be judged according to their works, according to the law and justice. |

- added: `of the atonement; / and the atonement` - in the published text: no

### alma 51:6 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| And those who were desirous that Pahoran should remain chief judge over the land | And those who were desirous that Pahoran should remain chief judge over the land | And those who were desirous that Pahoran should remain chief judge over the land |
| took upon them the name of freemen; | took upon them the name of freemen; and thus was the division among them, | took upon them the name of freemen; |
| and thus was the division among them, | for the freemen had sworn or covenanted to maintain their rights and the privileges of their religion by a free government. | and thus was the division among them, |
| for the freemen had sworn or covenanted |  | for the freemen had sworn or covenanted to maintain their rights and the privileges of their religion by a free government. |
| to maintain their rights and the privileges of their religion by a free government. |  |  |

- added: `name of freemen; / and thus was` - in the published text: yes

### alma 56:16

| published | switch off | switch on |
|---|---|---|
| Yea, and they were depressed in body as well as in spirit, | Yea, and they were depressed in body as well as in spirit, | Yea, and they were depressed in body as well as in spirit, |
| for they had fought valiantly by day | for they had fought valiantly by day | for they had fought valiantly by day and toiled by night to maintain their cities; |
| and toiled by night to maintain their cities; | and toiled by night to maintain their cities; | and thus they had suffered great afflictions of every kind. |
| and thus they had suffered great afflictions of every kind. | and thus they had suffered great afflictions of every kind. |  |

- removed: `valiantly by day / and toiled by` - in the published text: yes

### alma 56:37 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| Yea, even to a considerable distance, | Yea, even to a considerable distance, | Yea, even to a considerable distance, |
| insomuch that when they saw the army of Antipus pursuing them, | insomuch that when they saw the army of Antipus pursuing them, with their might, | insomuch that when they saw the army of Antipus pursuing them, with their might, |
| with their might, | they did not turn to the right nor to the left, | they did not turn to the right nor to the left, |
| they did not turn to the right nor to the left, | but pursued their march in a straight course after us; and, as we suppose, | but pursued their march in a straight course after us; |
| but pursued their march in a straight course after us; | it was their intent to slay us | and, as we suppose, it was their intent to slay us |
| and, as we suppose, it was their intent to slay us | before Antipus should overtake them, | before Antipus should overtake them, |
| before Antipus should overtake them, | and this that they might not be surrounded by our people. | and this that they might not be surrounded by our people. |
| and this that they might not be surrounded by our people. |  |  |

- added: `course after us; / and, as we` - in the published text: yes
- removed: `as we suppose, / it was their` - in the published text: no

### alma 60:12 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| Do ye suppose that, because so many of your brethren have been killed | Do ye suppose that, because so many of your brethren have been killed | Do ye suppose that, because so many of your brethren have been killed |
| it is because of their wickedness? | it is because of their wickedness? | it is because of their wickedness? |
| I say unto you, if ye have supposed this | I say unto you, if ye have supposed this | I say unto you, if ye have supposed this |
| ye have supposed in vain; | ye have supposed in vain; | ye have supposed in vain; |
| for I say unto you, there are many who have fallen by the sword; | for I say unto you, there are many who have fallen by the sword; and behold it is to your condemnation; | for I say unto you, there are many who have fallen by the sword; |
| and behold it is to your condemnation; |  | and behold it is to your condemnation; |

- added: `by the sword; / and behold it` - in the published text: yes

### helaman 1:30

| published | switch off | switch on |
|---|---|---|
| And it came to pass that Moronihah did head them in their retreat, | And it came to pass that Moronihah did head them in their retreat, | And it came to pass that Moronihah did head them in their retreat, |
| and did give unto them battle, | and did give unto them battle, | and did give unto them battle, |
| insomuch that it became an exceedingly bloody battle; | insomuch that it became an exceedingly bloody battle; | insomuch that it became an exceedingly bloody battle; |
| yea, many were slain, | yea, many were slain, and among the number who were slain Coriantumr was also found. | yea, many were slain, |
| and among the number who were slain Coriantumr was also found. |  | and among the number who were slain Coriantumr was also found. |

- added: `many were slain, / and among the` - in the published text: yes

### helaman 9:14 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| We ran and came to the place of the judgment-seat, | We ran and came to the place of the judgment-seat, and when we saw all things | We ran and came to the place of the judgment-seat, |
| and when we saw all things | even as Nephi had testified, we were astonished | and when we saw all things |
| even as Nephi had testified, we were astonished | insomuch that we fell to the earth; | even as Nephi had testified, we were astonished |
| insomuch that we fell to the earth; | and when we were recovered from our astonishment, | insomuch that we fell to the earth; |
| and when we were recovered from our astonishment, behold they cast us into prison. | behold they cast us into prison. | and when we were recovered from our astonishment, |
|  |  | behold they cast us into prison. |

- added: `of the judgment-seat, / and when we` - in the published text: yes

### helaman 9:41

| published | switch off | switch on |
|---|---|---|
| And there were others who said: | And there were others who said: | And there were others who said: |
| Behold, he is a god, | Behold, he is a god, | Behold, he is a god, |
| for except he was a god | for except he was a god he could not know of all things. | for except he was a god he could not know of all things. |
| he could not know of all things. | For behold, he has told us the thoughts of our hearts, | For behold, he has told us the thoughts of our hearts, and also has told us things; |
| For behold, he has told us the thoughts of our hearts, | and also has told us things; | and even he has brought unto our knowledge the true murderer of our chief judge. |
| and also has told us things; | and even he has brought unto our knowledge the true murderer of our chief judge. |  |
| and even he has brought unto our knowledge the true murderer of our chief judge. |  |  |

- removed: `of our hearts, / and also has` - in the published text: yes

### helaman 11:21

| published | switch off | switch on |
|---|---|---|
| And it came to pass that the seventy and sixth year did end in peace. | And it came to pass that the seventy and sixth year did end in peace. | And it came to pass that the seventy and sixth year did end in peace. |
| And the seventy and seventh year began in peace; | And the seventy and seventh year began in peace; | And the seventy and seventh year began in peace; |
| and the church did spread throughout the face of all the land; | and the church did spread throughout the face of all the land; | and the church did spread throughout the face of all the land; |
| and the more part of the people, both the Nephites and the Lamanites, | and the more part of the people, both the Nephites and the Lamanites, did belong to the church; | and the more part of the people, both the Nephites and the Lamanites, did belong to the church; |
| did belong to the church; | and they did have exceedingly great peace in the land; and thus ended the seventy and seventh year. | and they did have exceedingly great peace in the land; |
| and they did have exceedingly great peace in the land; |  | and thus ended the seventy and seventh year. |
| and thus ended the seventy and seventh year. |  |  |

- added: `in the land; / and thus ended` - in the published text: yes

### helaman 14:20

| published | switch off | switch on |
|---|---|---|
| But behold, as I said unto you concerning another sign, | But behold, as I said unto you concerning another sign, a sign of his death, | But behold, as I said unto you concerning another sign, a sign of his death, |
| a sign of his death, | behold, in that day that he shall suffer death the sun shall be darkened and refuse to give his light unto you; | behold, in that day that he shall suffer death the sun shall be darkened and refuse to give his light unto you; |
| behold, in that day that he shall suffer death the sun shall be darkened and refuse to give his light unto you; | and also the moon and the stars; and there shall be no light upon the face of this land, | and also the moon and the stars; |
| and also the moon and the stars; | even from the time that he shall suffer death, for the space of three days, | and there shall be no light upon the face of this land, |
| and there shall be no light upon the face of this land, | to the time that he shall rise again from the dead. | even from the time that he shall suffer death, for the space of three days, |
| even from the time that he shall suffer death, for the space of three days, |  | to the time that he shall rise again from the dead. |
| to the time that he shall rise again from the dead. |  |  |

- added: `and the stars; / and there shall` - in the published text: yes

### helaman 14:25

| published | switch off | switch on |
|---|---|---|
| And many graves shall be opened, | And many graves shall be opened, | And many graves shall be opened, and shall yield up many of their dead; |
| and shall yield up many of their dead; | and shall yield up many of their dead; | and many saints shall appear unto many. |
| and many saints shall appear unto many. | and many saints shall appear unto many. |  |

- removed: `shall be opened, / and shall yield` - in the published text: yes

### helaman 15:9 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| And ye know also that they have buried their weapons of war, | And ye know also that they have buried their weapons of war, | And ye know also that they have buried their weapons of war, |
| and they fear to take them up lest by any means they should sin; | and they fear to take them up lest by any means they should sin; | and they fear to take them up lest by any means they should sin; |
| yea, ye can see that they fear to sin | yea, ye can see that they fear to sin | yea, ye can see that they fear to sin |
| --for behold they will suffer themselves that they be trodden down and slain by their enemies, | --for behold they will suffer themselves that they be trodden down and slain by their enemies, | --for behold they will suffer themselves that they be trodden down and slain by their enemies, |
| and will not lift their swords against them, and this because of their faith in Christ. | and will not lift their swords against them, | and will not lift their swords against them, and this because of their faith in Christ. |
|  | and this because of their faith in Christ. |  |

- removed: `swords against them, / and this because` - in the published text: no

### helaman 16:2 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| But as many as there were who did not believe in the words of Samuel were angry with him; | But as many as there were who did not believe in the words of Samuel were angry with him; | But as many as there were who did not believe in the words of Samuel were angry with him; |
| and they cast stones at him upon the wall, | and they cast stones at him upon the wall, and also many shot arrows at him | and they cast stones at him upon the wall, |
| and also many shot arrows at him | as he stood upon the wall; | and also many shot arrows at him as he stood upon the wall; |
| as he stood upon the wall; | but the Spirit of the Lord was with him, | but the Spirit of the Lord was with him, |
| but the Spirit of the Lord was with him, | insomuch that they could not hit him with their stones neither with their arrows. | insomuch that they could not hit him with their stones neither with their arrows. |
| insomuch that they could not hit him with their stones neither with their arrows. |  |  |

- added: `upon the wall, / and also many` - in the published text: yes
- removed: `arrows at him / as he stood` - in the published text: yes

### helaman 16:8 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| And behold, he was never heard of more among the Nephites; | And behold, he was never heard of more among the Nephites; and thus were the affairs of the people. | And behold, he was never heard of more among the Nephites; |
| and thus were the affairs of the people. |  | and thus were the affairs of the people. |

- added: `among the Nephites; / and thus were` - in the published text: yes

### 3nephi 2:10 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| And it came to pass that the people did still remain in wickedness, notwithstanding the much preaching and prophesying which was sent among them; | And it came to pass that the people did still remain in wickedness, notwithstanding the much preaching and prophesying which was sent among them; | And it came to pass that the people did still remain in wickedness, notwithstanding the much preaching and prophesying which was sent among them; |
| and thus passed away the tenth year also; | and thus passed away the tenth year also; and the eleventh year also passed away in iniquity. | and thus passed away the tenth year also; |
| and the eleventh year also passed away in iniquity. |  | and the eleventh year also passed away in iniquity. |

- added: `tenth year also; / and the eleventh` - in the published text: yes

### 3nephi 2:19 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| And thus ended the fifteenth year, | And thus ended the fifteenth year, and thus were the people in a state of many afflictions; | And thus ended the fifteenth year, |
| and thus were the people in a state of many afflictions; | and the sword of destruction did hang over them, | and thus were the people in a state of many afflictions; |
| and the sword of destruction did hang over them, | insomuch that they were about to be smitten down by it, | and the sword of destruction did hang over them, |
| insomuch that they were about to be smitten down by it, and this because of their iniquity. | and this because of their iniquity. | insomuch that they were about to be smitten down by it, |
|  |  | and this because of their iniquity. |

- added: `the fifteenth year, / and thus were` - in the published text: yes

### 3nephi 6:4 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| And they began again to prosper and to wax great; | And they began again to prosper and to wax great; | And they began again to prosper and to wax great; |
| and the twenty and sixth and seventh years passed away, | and the twenty and sixth and seventh years passed away, and there was great order in the land; | and the twenty and sixth and seventh years passed away, |
| and there was great order in the land; | and they had formed their laws according to equity and justice. | and there was great order in the land; |
| and they had formed their laws according to equity and justice. |  | and they had formed their laws according to equity and justice. |

- added: `years passed away, / and there was` - in the published text: yes

### 3nephi 6:9

| published | switch off | switch on |
|---|---|---|
| And thus passed away the twenty and eighth year, | And thus passed away the twenty and eighth year, and the people had continual peace. | And thus passed away the twenty and eighth year, |
| and the people had continual peace. |  | and the people had continual peace. |

- added: `and eighth year, / and the people` - in the published text: yes

### 3nephi 7:13 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| And so speedy was their march that it could not be impeded | And so speedy was their march that it could not be impeded | And so speedy was their march that it could not be impeded |
| until they had gone forth out of the reach of the people. | until they had gone forth out of the reach of the people. | until they had gone forth out of the reach of the people. |
| And thus ended the thirtieth year; | And thus ended the thirtieth year; and thus were the affairs of the people of Nephi. | And thus ended the thirtieth year; |
| and thus were the affairs of the people of Nephi. |  | and thus were the affairs of the people of Nephi. |

- added: `the thirtieth year; / and thus were` - in the published text: yes

### 3nephi 9:17

| published | switch off | switch on |
|---|---|---|
| And as many as have received me, to them have I given to become the sons of God; | And as many as have received me, to them have I given to become the sons of God; | And as many as have received me, to them have I given to become the sons of God; |
| and even so will I to as many as shall believe on my name, | and even so will I to as many as shall believe on my name, | and even so will I to as many as shall believe on my name, |
| for behold, by me redemption cometh, | for behold, by me redemption cometh, and in me is the law of Moses fulfilled. | for behold, by me redemption cometh, |
| and in me is the law of Moses fulfilled. |  | and in me is the law of Moses fulfilled. |

- added: `me redemption cometh, / and in me` - in the published text: yes

### 3nephi 10:19

| published | switch off | switch on |
|---|---|---|
| Showing his body unto them, | Showing his body unto them, and ministering unto them; and an account of his ministry shall be given hereafter. | Showing his body unto them, and ministering unto them; |
| and ministering unto them; | Therefore for this time I make an end of my sayings. | and an account of his ministry shall be given hereafter. |
| and an account of his ministry shall be given hereafter. |  | Therefore for this time I make an end of my sayings. |
| Therefore for this time I make an end of my sayings. |  |  |

- added: `ministering unto them; / and an account` - in the published text: yes

### 3nephi 11:22 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| And again the Lord called others, | And again the Lord called others, | And again the Lord called others, |
| and said unto them likewise; | and said unto them likewise; | and said unto them likewise; |
| and he gave unto them power to baptize. | and he gave unto them power to baptize. | and he gave unto them power to baptize. |
| And he said unto them: | And he said unto them: | And he said unto them: |
| On this wise shall ye baptize; | On this wise shall ye baptize; and there shall be no disputations among you. | On this wise shall ye baptize; |
| and there shall be no disputations among you. |  | and there shall be no disputations among you. |

- added: `shall ye baptize; / and there shall` - in the published text: yes

### 3nephi 12:24

| published | switch off | switch on |
|---|---|---|
| Go thy way unto thy brother, | Go thy way unto thy brother, and first be reconciled to thy brother, | Go thy way unto thy brother, and first be reconciled to thy brother, |
| and first be reconciled to thy brother, | and then come unto me with full purpose of heart, and I will receive you. | and then come unto me with full purpose of heart, |
| and then come unto me with full purpose of heart, |  | and I will receive you. |
| and I will receive you. |  |  |

- added: `purpose of heart, / and I will` - in the published text: yes

### 3nephi 12:42

| published | switch off | switch on |
|---|---|---|
| Give to him that asketh thee, | Give to him that asketh thee, and from him that would borrow of thee turn thou not away. | Give to him that asketh thee, |
| and from him that would borrow of thee turn thou not away. |  | and from him that would borrow of thee turn thou not away. |

- added: `that asketh thee, / and from him` - in the published text: yes

### 3nephi 14:6 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| Give not that which is holy unto the dogs, | Give not that which is holy unto the dogs, neither cast ye your pearls before swine, | Give not that which is holy unto the dogs, |
| neither cast ye your pearls before swine, lest they trample them under their feet, | lest they trample them under their feet, and turn again and rend you. | neither cast ye your pearls before swine, lest they trample them under their feet, and turn again |
| and turn again and rend you. |  | and rend you. |

- added: `unto the dogs, / neither cast ye` - in the published text: yes
- added: `and turn again / and rend you.` - in the published text: no
- removed: `pearls before swine, / lest they trample` - in the published text: no

### 3nephi 14:13 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| Enter ye in at the strait gate; | Enter ye in at the strait gate; | Enter ye in at the strait gate; for wide is the gate, |
| for wide is the gate, | for wide is the gate, and broad is the way, which leadeth to destruction, | and broad is the way, which leadeth to destruction, |
| and broad is the way, which leadeth to destruction, | and many there be who go in thereat; | and many there be who go in thereat; |
| and many there be who go in thereat; |  |  |

- added: `is the gate, / and broad is` - in the published text: yes
- removed: `the strait gate; / for wide is` - in the published text: yes

### 3nephi 15:17

| published | switch off | switch on |
|---|---|---|
| That other sheep I have which are not of this fold; | That other sheep I have which are not of this fold; | That other sheep I have which are not of this fold; |
| them also I must bring, | them also I must bring, | them also I must bring, |
| and they shall hear my voice; | and they shall hear my voice; and there shall be one fold, and one shepherd. | and they shall hear my voice; |
| and there shall be one fold, and one shepherd. |  | and there shall be one fold, and one shepherd. |

- added: `hear my voice; / and there shall` - in the published text: yes

### 3nephi 15:21

| published | switch off | switch on |
|---|---|---|
| And verily I say unto you, that ye are they of whom I said: | And verily I say unto you, that ye are they of whom I said: | And verily I say unto you, that ye are they of whom I said: |
| Other sheep I have which are not of this fold; | Other sheep I have which are not of this fold; | Other sheep I have which are not of this fold; |
| them also I must bring, | them also I must bring, | them also I must bring, |
| and they shall hear my voice; | and they shall hear my voice; and there shall be one fold, and one shepherd. | and they shall hear my voice; |
| and there shall be one fold, and one shepherd. |  | and there shall be one fold, and one shepherd. |

- added: `hear my voice; / and there shall` - in the published text: yes

### 3nephi 16:3 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| But I have received a commandment of the Father that I shall go unto them, and that they shall hear my voice, | But I have received a commandment of the Father that I shall go unto them, | But I have received a commandment of the Father that I shall go unto them, |
| and shall be numbered among my sheep, | and that they shall hear my voice, | and that they shall hear my voice, and shall be numbered among my sheep, |
| that there may be one fold and one shepherd; | and shall be numbered among my sheep, | that there may be one fold and one shepherd; |
| therefore I go to show myself unto them. | that there may be one fold and one shepherd; | therefore I go to show myself unto them. |
|  | therefore I go to show myself unto them. |  |

- removed: `hear my voice, / and shall be` - in the published text: yes

### 3nephi 17:12

| published | switch off | switch on |
|---|---|---|
| So they brought their little children | So they brought their little children | So they brought their little children and set them down upon the ground round about him, |
| and set them down upon the ground round about him, | and set them down upon the ground round about him, | and Jesus stood in the midst; |
| and Jesus stood in the midst; | and Jesus stood in the midst; | and the multitude gave way till they had all been brought unto him. |
| and the multitude gave way | and the multitude gave way till they had all been brought unto him. |  |
| till they had all been brought unto him. |  |  |

- removed: `their little children / and set them` - in the published text: yes

### 3nephi 17:15 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| And when he had said these words, | And when he had said these words, | And when he had said these words, |
| he himself also knelt upon the earth; | he himself also knelt upon the earth; and behold he prayed unto the Father, | he himself also knelt upon the earth; |
| and behold he prayed unto the Father, | and the things which he prayed cannot be written, | and behold he prayed unto the Father, |
| and the things which he prayed cannot be written, | and the multitude did bear record who heard him. | and the things which he prayed cannot be written, |
| and the multitude did bear record who heard him. |  | and the multitude did bear record who heard him. |

- added: `upon the earth; / and behold he` - in the published text: yes

### 3nephi 18:8 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| And it came to pass that when he said these words, | And it came to pass that when he said these words, | And it came to pass that when he said these words, |
| he commanded his disciples that they should take of the wine of the cup | he commanded his disciples that they should take of the wine of the cup | he commanded his disciples that they should take of the wine of the cup and drink of it, |
| and drink of it, | and drink of it, and that they should also give unto the multitude | and that they should also give unto the multitude that they might drink of it. |
| and that they should also give unto the multitude that they might drink of it. | that they might drink of it. |  |

- added: `drink of it, / and that they` - in the published text: yes
- removed: `of the cup / and drink of` - in the published text: yes
- removed: `unto the multitude / that they might` - in the published text: no

### 3nephi 19:2

| published | switch off | switch on |
|---|---|---|
| And it was noised abroad among the people immediately, | And it was noised abroad among the people immediately, | And it was noised abroad among the people immediately, |
| before it was yet dark, | before it was yet dark, | before it was yet dark, that the multitude had seen Jesus, |
| that the multitude had seen Jesus, | that the multitude had seen Jesus, and that he had ministered unto them, | and that he had ministered unto them, |
| and that he had ministered unto them, | and that he would also show himself on the morrow unto the multitude. | and that he would also show himself on the morrow unto the multitude. |
| and that he would also show himself on the morrow unto the multitude. |  |  |

- added: `had seen Jesus, / and that he` - in the published text: yes
- removed: `was yet dark, / that the multitude` - in the published text: yes

### 3nephi 19:30

| published | switch off | switch on |
|---|---|---|
| And when Jesus had spoken these words | And when Jesus had spoken these words | And when Jesus had spoken these words he came again unto his disciples; |
| he came again unto his disciples; | he came again unto his disciples; and behold they did pray steadfastly, without ceasing, unto him; | and behold they did pray steadfastly, without ceasing, unto him; |
| and behold they did pray steadfastly, without ceasing, unto him; | and he did smile upon them again; and behold they were white, even as Jesus. | and he did smile upon them again; |
| and he did smile upon them again; |  | and behold they were white, even as Jesus. |
| and behold they were white, even as Jesus. |  |  |

- added: `unto his disciples; / and behold they` - in the published text: yes
- added: `upon them again; / and behold they` - in the published text: yes
- removed: `spoken these words / he came again` - in the published text: yes

### 3nephi 28:10 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| And for this cause ye shall have fulness of joy; | And for this cause ye shall have fulness of joy; | And for this cause ye shall have fulness of joy; |
| and ye shall sit down in the kingdom of my Father; | and ye shall sit down in the kingdom of my Father; | and ye shall sit down in the kingdom of my Father; |
| yea, your joy shall be full, | yea, your joy shall be full, | yea, your joy shall be full, |
| even as the Father hath given me fulness of joy; | even as the Father hath given me fulness of joy; | even as the Father hath given me fulness of joy; |
| and ye shall be even as I am, and I am even as the Father; and the Father and I are one; | and ye shall be | and ye shall be |
|  | even as I am, and I am even as the Father; and the Father and I are one; | even as I am, and I am even as the Father; |
|  |  | and the Father and I are one; |

- added: `as the Father; / and the Father` - in the published text: no

### 3nephi 28:22

| published | switch off | switch on |
|---|---|---|
| And twice were they cast into a den of wild beasts; | And twice were they cast into a den of wild beasts; | And twice were they cast into a den of wild beasts; |
| and behold they did play with the beasts | and behold they did play with the beasts as a child with a suckling lamb, | and behold they did play with the beasts as a child with a suckling lamb, and received no harm. |
| as a child with a suckling lamb, | and received no harm. |  |
| and received no harm. |  |  |

- removed: `a suckling lamb, / and received no` - in the published text: yes

### mormon 5:15 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| And also that the seed of this people may more fully believe his gospel, which shall go forth unto them from the Gentiles; | And also that the seed of this people may more fully believe his gospel, which shall go forth unto them from the Gentiles; | And also that the seed of this people may more fully believe his gospel, which shall go forth unto them from the Gentiles; |
| for this people shall be scattered, | for this people shall be scattered, and shall become a dark, a filthy, | for this people shall be scattered, |
| and shall become a dark, a filthy, and a loathsome people, beyond the description of that which ever hath been amongst us, | and a loathsome people, beyond the description of that which ever hath been amongst us, | and shall become a dark, a filthy, |
| yea, even that which hath been among the Lamanites, | yea, even that which hath been among the Lamanites, and this because of their unbelief and idolatry. | and a loathsome people, beyond the description of that which ever hath been amongst us, |
| and this because of their unbelief and idolatry. |  | yea, even that which hath been among the Lamanites, and this because of their unbelief and idolatry. |

- added: `shall be scattered, / and shall become` - in the published text: yes

### mormon 5:24 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| Therefore, repent ye, | Therefore, repent ye, and humble yourselves before him, | Therefore, repent ye, and humble yourselves before him, lest he shall come out in justice against you-- |
| and humble yourselves before him, lest he shall come out in justice against you-- | lest he shall come out in justice against you-- | lest a remnant of the seed of Jacob shall go forth among you as a lion, |
| lest a remnant of the seed of Jacob shall go forth among you as a lion, | lest a remnant of the seed of Jacob shall go forth among you as a lion, | and tear you in pieces, |
| and tear you in pieces, | and tear you in pieces, | and there is none to deliver. |
| and there is none to deliver. | and there is none to deliver. |  |

- removed: `yourselves before him, / lest he shall` - in the published text: no

### mormon 7:9 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| For behold, this is written for the intent that ye may believe that; | For behold, this is written for the intent that ye may believe that; and if ye believe that | For behold, this is written for the intent that ye may believe that; |
| and if ye believe that ye will believe this also; and if ye believe this ye will know concerning your fathers, and also the marvelous works which were wrought | ye will believe this also; and if ye believe this | and if ye believe that ye will believe this also; |
| by the power of God among them. | ye will know concerning your fathers, and also the marvelous works which were wrought by the power of God among them. | and if ye believe this |
|  |  | ye will know concerning your fathers, and also the marvelous works which were wrought by the power of God among them. |

- added: `may believe that; / and if ye` - in the published text: yes
- added: `believe this also; / and if ye` - in the published text: no
- removed: `ye believe that / ye will believe` - in the published text: no

### mormon 8:41 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| Behold, the sword of vengeance hangeth over you; | Behold, the sword of vengeance hangeth over you; and the time soon cometh that he avengeth the blood of the saints upon you, | Behold, the sword of vengeance hangeth over you; |
| and the time soon cometh that he avengeth the blood of the saints upon you, | for he will not suffer their cries any longer. | and the time soon cometh that he avengeth the blood of the saints upon you, |
| for he will not suffer their cries any longer. |  | for he will not suffer their cries any longer. |

- added: `hangeth over you; / and the time` - in the published text: yes

### mormon 9:15 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| And now, O all ye that have imagined up unto yourselves | And now, O all ye that have imagined up unto yourselves a god who can do no miracles, | And now, O all ye that have imagined up unto yourselves a god who can do no miracles, |
| a god who can do no miracles, I would ask of you, | I would ask of you, | I would ask of you, |
| have all these things passed, of which I have spoken? | have all these things passed, of which I have spoken? | have all these things passed, of which I have spoken? |
| Has the end come yet? | Has the end come yet? | Has the end come yet? |
| Behold I say unto you, Nay; | Behold I say unto you, Nay; and God has not ceased to be a God of miracles. | Behold I say unto you, Nay; |
| and God has not ceased to be a God of miracles. |  | and God has not ceased to be a God of miracles. |

- added: `unto you, Nay; / and God has` - in the published text: yes

### ether 2:22

| published | switch off | switch on |
|---|---|---|
| And he cried again unto the Lord saying: | And he cried again unto the Lord saying: | And he cried again unto the Lord saying: |
| O Lord, behold I have done even as thou hast commanded me; | O Lord, behold I have done even as thou hast commanded me; | O Lord, behold I have done even as thou hast commanded me; |
| and I have prepared the vessels for my people, | and I have prepared the vessels for my people, and behold there is no light in them. | and I have prepared the vessels for my people, |
| and behold there is no light in them. | Behold, O Lord, wilt thou suffer that we shall cross this great water in darkness? | and behold there is no light in them. |
| Behold, O Lord, wilt thou suffer that we shall cross this great water in darkness? |  | Behold, O Lord, wilt thou suffer that we shall cross this great water in darkness? |

- added: `for my people, / and behold there` - in the published text: yes

### ether 3:3

| published | switch off | switch on |
|---|---|---|
| Behold, O Lord, thou hast smitten us because of our iniquity, | Behold, O Lord, thou hast smitten us because of our iniquity, | Behold, O Lord, thou hast smitten us because of our iniquity, and hast driven us forth, |
| and hast driven us forth, | and hast driven us forth, | and for these many years we have been in the wilderness; |
| and for these many years we have been in the wilderness; | and for these many years we have been in the wilderness; | nevertheless, thou hast been merciful unto us. |
| nevertheless, thou hast been merciful unto us. | nevertheless, thou hast been merciful unto us. | O Lord, look upon me in pity, and turn away thine anger from this thy people, |
| O Lord, look upon me in pity, | O Lord, look upon me in pity, and turn away thine anger from this thy people, | and suffer not that they shall go forth across this raging deep in darkness; |
| and turn away thine anger from this thy people, | and suffer not that they shall go forth across this raging deep in darkness; | but behold these things which I have molten out of the rock. |
| and suffer not that they shall go forth across this raging deep in darkness; | but behold these things which I have molten out of the rock. |  |
| but behold these things which I have molten out of the rock. |  |  |

- removed: `of our iniquity, / and hast driven` - in the published text: yes

### ether 3:4 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| And I know, O Lord, that thou hast all power, and can do | And I know, O Lord, that thou hast all power, | And I know, O Lord, that thou hast all power, |
| whatsoever thou wilt for the benefit of man; | and can do whatsoever thou wilt for the benefit of man; | and can do whatsoever thou wilt for the benefit of man; |
| therefore touch these stones, | therefore touch these stones, O Lord, with thy finger, | therefore touch these stones, O Lord, with thy finger, and prepare them that they may shine forth in darkness; |
| O Lord, with thy finger, | and prepare them that they may shine forth in darkness; | and they shall shine forth unto us in the vessels which we have prepared, that we may have light |
| and prepare them that they may shine forth in darkness; | and they shall shine forth unto us in the vessels which we have prepared, that we may have light | while we shall cross the sea. |
| and they shall shine forth unto us in the vessels which we have prepared, that we may have light | while we shall cross the sea. |  |
| while we shall cross the sea. |  |  |

- removed: `with thy finger, / and prepare them` - in the published text: yes

### ether 7:4

| published | switch off | switch on |
|---|---|---|
| And when Corihor was thirty and two years old | And when Corihor was thirty and two years old | And when Corihor was thirty and two years old |
| he rebelled against his father, and went over | he rebelled against his father, and went over and dwelt in the land of Nehor; | he rebelled against his father, and went over |
| and dwelt in the land of Nehor; | and he begat sons and daughters, | and dwelt in the land of Nehor; |
| and he begat sons and daughters, | and they became exceedingly fair; | and he begat sons and daughters, |
| and they became exceedingly fair; | wherefore Corihor drew away many people after him. | and they became exceedingly fair; |
| wherefore Corihor drew away many people after him. |  | wherefore Corihor drew away many people after him. |

- added: `and went over / and dwelt in` - in the published text: yes

### ether 13:5

| published | switch off | switch on |
|---|---|---|
| And he spake also concerning the house of Israel, | And he spake also concerning the house of Israel, | And he spake also concerning the house of Israel, |
| and the Jerusalem from whence Lehi should come-- | and the Jerusalem from whence Lehi should come-- | and the Jerusalem from whence Lehi should come-- |
| after it should be destroyed | after it should be destroyed it should be built up again, | after it should be destroyed it should be built up again, |
| it should be built up again, | a holy city unto the Lord; | a holy city unto the Lord; |
| a holy city unto the Lord; | wherefore, it could not be a new Jerusalem | wherefore, it could not be a new Jerusalem |
| wherefore, it could not be a new Jerusalem | for it had been in a time of old; | for it had been in a time of old; |
| for it had been in a time of old; | but it should be built up again, | but it should be built up again, and become a holy city of the Lord; |
| but it should be built up again, | and become a holy city of the Lord; | and it should be built unto the house of Israel-- |
| and become a holy city of the Lord; | and it should be built unto the house of Israel-- |  |
| and it should be built unto the house of Israel-- |  |  |

- removed: `built up again, / and become a` - in the published text: yes

### ether 14:2 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| Wherefore every man did cleave unto that which was his own, with his hands, | Wherefore every man did cleave unto that which was his own, with his hands, and would not borrow neither would he lend; | Wherefore every man did cleave unto that which was his own, with his hands, and would not borrow |
| and would not borrow neither would he lend; | and every man kept the hilt of his sword in his right hand, in the defence of his property | neither would he lend; |
| and every man kept the hilt of his sword in his right hand, | and his own life and of his wives and children. | and every man kept the hilt of his sword in his right hand, in the defence of his property |
| in the defence of his property |  | and his own life and of his wives and children. |
| and his own life and of his wives and children. |  |  |

- added: `would not borrow / neither would he` - in the published text: no

### ether 14:29 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| And it came to pass that they came forth, | And it came to pass that they came forth, but were driven again; | And it came to pass that they came forth, but were driven again; |
| but were driven again; | and they came the second time, and they were driven again the second time. | and they came the second time, |
| and they came the second time, | And it came to pass that they came again the third time, and the battle became exceedingly sore. | and they were driven again the second time. |
| and they were driven again the second time. |  | And it came to pass that they came again the third time, and the battle became exceedingly sore. |
| And it came to pass that they came again the third time, |  |  |
| and the battle became exceedingly sore. |  |  |

- added: `the second time, / and they were` - in the published text: yes

### moroni 7:29 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| And because he hath done this, my beloved brethren, | And because he hath done this, my beloved brethren, have miracles ceased? | And because he hath done this, my beloved brethren, have miracles ceased? |
| have miracles ceased? | Behold I say unto you, Nay; neither have angels ceased to minister unto the children of men. | Behold I say unto you, Nay; |
| Behold I say unto you, Nay; neither have angels ceased to minister unto the children of men. |  | neither have angels ceased to minister unto the children of men. |

- added: `unto you, Nay; / neither have angels` - in the published text: no

### moroni 7:36 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| Or have angels ceased to appear unto the children of men? | Or have angels ceased to appear unto the children of men? | Or have angels ceased to appear unto the children of men? |
| Or has he withheld the power of the Holy Ghost from them? | Or has he withheld the power of the Holy Ghost from them? | Or has he withheld the power of the Holy Ghost from them? |
| Or will he, so long as time shall last, or the earth shall stand, or there shall be one man upon the face thereof to be saved? | Or will he, so long as time shall last, or the earth shall stand, | Or will he, so long as time shall last, |
|  | or there shall be one man upon the face thereof to be saved? | or the earth shall stand, |
|  |  | or there shall be one man upon the face thereof to be saved? |

- added: `time shall last, / or the earth` - in the published text: no

### moroni 7:41

| published | switch off | switch on |
|---|---|---|
| And what is it | And what is it that ye shall hope for? | And what is it that ye shall hope for? |
| that ye shall hope for? | Behold I say unto you that ye shall have hope through the atonement of Christ | Behold I say unto you that ye shall have hope through the atonement of Christ |
| Behold I say unto you that ye shall have hope through the atonement of Christ | and the power of his resurrection, | and the power of his resurrection, |
| and the power of his resurrection, | to be raised unto life eternal, | to be raised unto life eternal, and this because of your faith in him according to the promise. |
| to be raised unto life eternal, | and this because of your faith in him according to the promise. |  |
| and this because of your faith in him according to the promise. |  |  |

- removed: `unto life eternal, / and this because` - in the published text: yes

### moroni 8:18

| published | switch off | switch on |
|---|---|---|
| For I know that God is not a partial God, | For I know that God is not a partial God, | For I know that God is not a partial God, neither a changeable being; |
| neither a changeable being; | neither a changeable being; | but he is unchangeable from all eternity to all eternity. |
| but he is unchangeable from all eternity to all eternity. | but he is unchangeable from all eternity to all eternity. |  |

- removed: `a partial God, / neither a changeable` - in the published text: yes

### moroni 9:25 - UD-fold held (publish keeps its published lines)

| published | switch off | switch on |
|---|---|---|
| My son, be faithful in Christ; | My son, be faithful in Christ; and may not the things which I have written grieve thee, | My son, be faithful in Christ; |
| and may not the things which I have written grieve thee, to weigh thee down unto death; | to weigh thee down unto death; | and may not the things which I have written grieve thee, |
| but may Christ lift thee up, and may his sufferings and death, | but may Christ lift thee up, | to weigh thee down unto death; |
| and the showing his body unto our fathers, and his mercy and long-suffering, | and may his sufferings and death, and the showing his body unto our fathers, and his mercy and long-suffering, and the hope of his glory and of eternal life, rest in your mind forever. | but may Christ lift thee up, |
| and the hope of his glory and of eternal life, rest in your mind forever. |  | and may his sufferings and death, and the showing his body unto our fathers, and his mercy and long-suffering, and the hope of his glory and of eternal life, rest in your mind forever. |

- added: `faithful in Christ; / and may not` - in the published text: yes

### moroni 10:17

| published | switch off | switch on |
|---|---|---|
| And all these gifts come by the Spirit of Christ; | And all these gifts come by the Spirit of Christ; and they come unto every man severally, | And all these gifts come by the Spirit of Christ; |
| and they come unto every man severally, | according as he will. | and they come unto every man severally, according as he will. |
| according as he will. |  |  |

- added: `Spirit of Christ; / and they come` - in the published text: yes
- removed: `every man severally, / according as he` - in the published text: yes

