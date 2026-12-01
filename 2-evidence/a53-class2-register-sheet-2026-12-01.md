# a53 Class 2 — heightened speech: series members with their own complement (2026-12-01)

**Stan's ruling (2026-12-01, *Weigh by register*):** in heightened speech, a member of a series that shares one subject and carries its own object or complement takes a line, as a30 already does in narration; in plain narration a30 stands as it is. Built behind `BOFM_A53H=sib` (off by default); nothing is live until it is switched on.

**What the switch changes:** the one condition a30 adds for narration — both verbs in the past tense — is lifted inside a HEIGHTENED speech span (register v2, `5-machinery/scripts/register_spans.py`) for a member that is **parallel** to an earlier member. Everything else in a30 holds: a short verb + object pair stays together (Stan's Mosiah 18:10 "serve him and keep his commandments"), a series with a bare member or one shared auxiliary stays together (m37 (c)), a series inside a relative clause stays together.

**Why parallel members only — the variants were measured, not chosen by taste.** Read through the matrix, *weigh by register* means parallelism counts in heightened speech (D4 × register weight, m47). Three readings were built and run through the self-consistency audit (`boundary_matrix.py audit`; share of decided sites on the minority side of a mixed score vector — lower is more consistent):

| `BOFM_A53H` | which heightened members take a line | minority share |
|---|---|---:|
| off | none (a30 as it was) | 16.2% |
| `1` | every member with its own complement | 16.6% — less consistent |
| **`sib`** | **a third or later member: it repeats the relation of an earlier one (matrix D4)** | **16.0%** |
| `frame` | `sib`, or a member repeating the first one's verb + object frame | 16.3% |

`sib` is the one that makes the edition more consistent, and this sheet shows it. Caveat: the audit's D4 is graded the same way, so part of the gain is by construction; the grounding is the matrix's own rule (parallelism weighted by register) and the N=3 cliff (framework §2.1: a run of three or more keeps its lines). The second member of a pair is not counted as parallel by D4 today — whether it should be is a grading question for the wiki.

**Counts:** 51 verses change; 44 of them are not pinned (these would change on the site); 7 are pinned (the pin stays until the pins are reconciled). In the pinned verses the new breaks agree with the pin 2 times and the pin lacks them 6 times — the pins are one weight, not the arbiter (a53).

**Checks on every new break:** guard cuts (a word cut from its own clause's head): 1; lines under 3 words: 0.

## Every changed verse

### 1nephi 17:30 *(pinned — pin unchanged)* — ⚠ guard cut subject|predicate

| before | after |
|---|---|
| And notwithstanding they being led, / the / Lord / their God, their Redeemer, / going before them, / leading them by day and giving light unto them by night, and doing all things for them which were expedient for man to receive, / they hardened their hearts / and blinded their minds, / and reviled against Moses and against the true and living God. | And notwithstanding they being led,<br>the<br>Lord<br>their God, their Redeemer,<br>going before them,<br>leading them by day and giving light unto them by night,<br>and doing all things for them which were expedient for man to receive,<br>they hardened their hearts<br>and blinded their minds,<br>and reviled against Moses and against the true and living God. |

### 2nephi 6:12

| before | after |
|---|---|
| And blessed are the Gentiles, they of whom the prophet has written; / for behold, if it so be that they shall repent and fight not against Zion, and do not unite themselves to that great and abominable church, / they shall be saved; / for the Lord God will fulfil his covenants which he has made unto his children; / and for this cause the prophet has written these things. | And blessed are the Gentiles, they of whom the prophet has written;<br>for behold, if it so be that they shall repent and fight not against Zion,<br>and do not unite themselves to that great and abominable church,<br>they shall be saved;<br>for the Lord God will fulfil his covenants which he has made unto his children;<br>and for this cause the prophet has written these things. |

### 2nephi 10:20

| before | after |
|---|---|
| And now, my beloved brethren, seeing that our merciful God has given us so great knowledge concerning these things, let us remember him, and lay aside our sins, and not hang down our heads, / for we are not cast off; / nevertheless, we have been driven out of the land of our inheritance; / but we have been led to a better land, / for the Lord has made the sea our path, / and we are upon an isle of the sea. | And now, my beloved brethren, seeing that our merciful God has given us so great knowledge concerning these things, let us remember him, and lay aside our sins,<br>and not hang down our heads,<br>for we are not cast off;<br>nevertheless, we have been driven out of the land of our inheritance;<br>but we have been led to a better land,<br>for the Lord has made the sea our path,<br>and we are upon an isle of the sea. |

### 2nephi 12:10

| before | after |
|---|---|
| O ye wicked ones, enter into the rock, and hide thee in the dust, for the fear of the Lord and the glory of his majesty shall smite thee. | O ye wicked ones, enter into the rock, and hide thee in the dust,<br>for the fear of the Lord and the glory of his majesty shall smite thee. |

### 2nephi 15:19 *(pinned — pin unchanged)*

| before | after |
|---|---|
| That say: Let him make speed, hasten his work, that we may see it; and let the counsel of the Holy One of Israel draw nigh and come, that we may know it. | That say: Let him make speed, hasten his work, that we may see it;<br>and let the counsel of the Holy One of Israel draw nigh and come, that we may know it. |

### 2nephi 17:6

| before | after |
|---|---|
| Let us go up against Judah and vex it, and let us make a breach therein for us, and set a king in the midst of it, / yea, the son of Tabeal. | Let us go up against Judah and vex it, and let us make a breach therein for us,<br>and set a king in the midst of it,<br>yea, the son of Tabeal. |

### 2nephi 17:14

| before | after |
|---|---|
| Therefore, the Lord himself shall give you a sign / --Behold, a virgin shall conceive, and shall bear a son, and shall call his name Immanuel. | Therefore, the Lord himself shall give you a sign<br>--Behold, a virgin shall conceive, and shall bear a son,<br>and shall call his name Immanuel. |

### 2nephi 18:13

| before | after |
|---|---|
| Sanctify the Lord of Hosts himself, and let him be your fear, and let him be your dread. | Sanctify the Lord of Hosts himself, and let him be your fear,<br>and let him be your dread. |

### 2nephi 23:2

| before | after |
|---|---|
| Lift ye up a banner upon the high mountain, exalt the voice unto them, shake the hand, that they may go into the gates of the nobles. | Lift ye up a banner upon the high mountain, exalt the voice unto them,<br>shake the hand, that they may go into the gates of the nobles. |

### 2nephi 26:3

| before | after |
|---|---|
| And after the Messiah shall come there shall be signs given unto my people of his birth, and also of his death and resurrection; / and great and terrible shall that day be unto the wicked, / for they shall perish; / and they perish / because they cast out the prophets, and the saints, and stone them, and slay them; / wherefore the cry of the blood of the saints shall ascend up to God from the ground against them. | And after the Messiah shall come there shall be signs given unto my people of his birth, and also of his death and resurrection;<br>and great and terrible shall that day be unto the wicked,<br>for they shall perish;<br>and they perish<br>because they cast out the prophets, and the saints, and stone them,<br>and slay them;<br>wherefore the cry of the blood of the saints shall ascend up to God from the ground against them. |

### 2nephi 27:34

| before | after |
|---|---|
| But when he seeth his children, the work of my hands, in the midst of him, they shall sanctify my name, and sanctify the Holy One of Jacob, and shall fear the God of Israel. | But when he seeth his children, the work of my hands, in the midst of him, they shall sanctify my name, and sanctify the Holy One of Jacob,<br>and shall fear the God of Israel. |

### 2nephi 29:5

| before | after |
|---|---|
| O ye Gentiles, have ye remembered the Jews, mine ancient covenant people? / Nay; but ye have cursed them, and have hated them, and have not sought to recover them. / But behold, I will return all these things upon your own heads; for I the Lord have not forgotten my people. | O ye Gentiles, have ye remembered the Jews, mine ancient covenant people?<br>Nay; but ye have cursed them, and have hated them,<br>and have not sought to recover them.<br>But behold, I will return all these things upon your own heads; for I the Lord have not forgotten my people. |

### 2nephi 31:13

| before | after |
|---|---|
| Wherefore, my beloved brethren, I know that if ye shall follow the Son, with full purpose of heart, acting no hypocrisy and no deception before God, but with real intent, repenting of your sins, witnessing unto the Father that ye are willing to take upon you the name of Christ, by baptism-- / yea, by following your Lord and your Savior down into the water, according to his word, / behold, then shall ye receive the Holy Ghost; / yea, then cometh the baptism of fire and of the Holy Ghost; / and then can ye speak with the tongue of angels, and shout praises unto the Holy One of Israel. | Wherefore, my beloved brethren, I know that if ye shall follow the Son, with full purpose of heart, acting no hypocrisy and no deception before God,<br>but with real intent, repenting of your sins,<br>witnessing unto the Father that ye are willing to take upon you the name of Christ, by baptism--<br>yea, by following your Lord and your Savior down into the water,<br>according to his word,<br>behold, then shall ye receive the Holy Ghost;<br>yea, then cometh the baptism of fire and of the Holy Ghost;<br>and then can ye speak with the tongue of angels, and shout praises unto the Holy One of Israel. |

### jacob 5:64 *(pinned — pin unchanged)*

| before | after |
|---|---|
| Wherefore, dig about them, and prune them, and dung them once more, for the last time, for the end draweth nigh. / And if it be so that these last grafts shall grow, and bring forth the natural fruit, / then shall ye prepare the way for them, / that they may grow. | Wherefore, dig about them, and prune them,<br>and dung them once more, for the last time,<br>for the end draweth nigh.<br>And if it be so that these last grafts shall grow, and bring forth the natural fruit,<br>then shall ye prepare the way for them,<br>that they may grow. |

### mosiah 3:4

| before | after |
|---|---|
| For the Lord hath heard thy prayers, and hath judged of thy righteousness, and hath sent me to declare unto thee that thou mayest rejoice; and that thou mayest declare unto thy people, that they may also be filled with joy. | For the Lord hath heard thy prayers, and hath judged of thy righteousness,<br>and hath sent me to declare unto thee that thou mayest rejoice; and that thou mayest declare unto thy people, that they may also be filled with joy. |

### mosiah 3:5

| before | after |
|---|---|
| For behold, the time cometh, and is not far distant, that with power, the Lord Omnipotent who reigneth, who was, and is from all eternity to all eternity, shall come down from heaven among the children of men, and shall dwell in a tabernacle of clay, and shall go forth amongst men, working mighty miracles, such as healing the sick, raising the dead, causing the lame to walk, the blind to receive their sight, and the deaf to hear, and curing all manner of diseases. | For behold, the time cometh, and is not far distant, that with power, the Lord Omnipotent who reigneth, who was, and is from all eternity to all eternity, shall come down from heaven among the children of men, and shall dwell in a tabernacle of clay, and shall go forth amongst men, working mighty miracles, such as healing the sick, raising the dead,<br>causing the lame to walk, the blind to receive their sight, and the deaf to hear, and curing all manner of diseases. |

### mosiah 3:9

| before | after |
|---|---|
| And lo, he cometh unto his own, that salvation might come unto the children of men / even through faith on his name; / and even after all this they shall consider him a man, and say that he hath a devil, and shall scourge him, and shall crucify him. | And lo, he cometh unto his own, that salvation might come unto the children of men<br>even through faith on his name;<br>and even after all this they shall consider him a man, and say that he hath a devil,<br>and shall scourge him, and shall crucify him. |

### mosiah 4:11 *(pinned — pin unchanged)*

| before | after |
|---|---|
| And again I say unto you as I have said before, / that as ye have come to the knowledge of the glory of God, / or if ye have known of his goodness and have tasted of his love, and have received a remission of your sins, which causeth such exceedingly great joy in your souls, / even so I would that ye should remember, and always retain in remembrance, the greatness of God, and your own nothingness, and his goodness and long-suffering towards you, unworthy creatures, / and humble yourselves / even in the depths of humility, / calling on the name of the Lord daily, and standing steadfastly in the faith of that which is to come, which was spoken by the mouth of the angel. | And again I say unto you as I have said before,<br>that as ye have come to the knowledge of the glory of God,<br>or if ye have known of his goodness and have tasted of his love,<br>and have received a remission of your sins, which causeth such exceedingly great joy in your souls,<br>even so I would that ye should remember, and always retain in remembrance, the greatness of God, and your own nothingness, and his goodness and long-suffering towards you, unworthy creatures,<br>and humble yourselves<br>even in the depths of humility,<br>calling on the name of the Lord daily, and standing steadfastly in the faith of that which is to come, which was spoken by the mouth of the angel. |

### mosiah 4:20

| before | after |
|---|---|
| And behold, even at this time, ye have been calling on his name, and begging for a remission of your sins. / And has he suffered that ye have begged in vain? / Nay; he has poured out his Spirit upon you, and has caused that your hearts should be filled with joy, and has caused that your mouths should be stopped that ye could not find utterance, / so exceedingly great was your joy. | And behold, even at this time, ye have been calling on his name, and begging for a remission of your sins.<br>And has he suffered that ye have begged in vain?<br>Nay; he has poured out his Spirit upon you, and has caused that your hearts should be filled with joy,<br>and has caused that your mouths should be stopped that ye could not find utterance,<br>so exceedingly great was your joy. |

### mosiah 7:19

| before | after |
|---|---|
| Therefore, lift up your heads, and rejoice, and put your trust in God, in that God who was the God of Abraham, and Isaac, and Jacob; and also, that God who brought the children of Israel out of the land of Egypt, and caused that they should walk through the Red Sea on dry ground, and fed them with manna that they might not perish in the wilderness; / and many more things did he do for them. | Therefore, lift up your heads, and rejoice,<br>and put your trust in God,<br>in that God who was the God of Abraham, and Isaac, and Jacob; and also, that God who brought the children of Israel out of the land of Egypt,<br>and caused that they should walk through the Red Sea on dry ground,<br>and fed them with manna that they might not perish in the wilderness;<br>and many more things did he do for them. |

### mosiah 15:5

| before | after |
|---|---|
| And thus the flesh becoming subject to the Spirit, / or the Son to the Father, being one God, suffereth temptation, and yieldeth not to the temptation, but suffereth himself to be mocked, and scourged, and cast out, and disowned by his people. | And thus the flesh becoming subject to the Spirit,<br>or the Son to the Father, being one God, suffereth temptation, and yieldeth not to the temptation,<br>but suffereth himself to be mocked, and scourged, and cast out, and disowned by his people. |

### mosiah 15:9

| before | after |
|---|---|
| Having ascended into heaven, having the bowels of mercy; being filled with compassion towards the children of men; standing betwixt them and justice; having broken the bands of death, taken upon himself their iniquity and their transgressions, having redeemed them, and satisfied the demands of justice. | Having ascended into heaven, having the bowels of mercy; being filled with compassion towards the children of men; standing betwixt them and justice; having broken the bands of death, taken upon himself their iniquity and their transgressions,<br>having redeemed them, and satisfied the demands of justice. |

### mosiah 15:26

| before | after |
|---|---|
| But behold, and fear, and tremble before God, / for ye ought to tremble; / for the Lord redeemeth none such that rebel against him and die in their sins; / yea, even all those that have perished in their sins ever since the world began, that have wilfully rebelled against God, that have known the commandments of God, and would not keep them; / these are they that have no part in the first resurrection. | But behold, and fear, and tremble before God,<br>for ye ought to tremble;<br>for the Lord redeemeth none such that rebel against him and die in their sins;<br>yea, even all those that have perished in their sins ever since the world began, that have wilfully rebelled against God, that have known the commandments of God,<br>and would not keep them;<br>these are they that have no part in the first resurrection. |

### mosiah 16:2

| before | after |
|---|---|
| And then shall the wicked be cast out, / and they shall have cause to howl, and weep, and wail, and gnash their teeth; and this because they would not hearken unto the voice of the Lord; / therefore the Lord redeemeth them not. | And then shall the wicked be cast out,<br>and they shall have cause to howl, and weep, and wail,<br>and gnash their teeth; and this because they would not hearken unto the voice of the Lord;<br>therefore the Lord redeemeth them not. |

### mosiah 20:17

| before | after |
|---|---|
| Now when Gideon had heard these things, he being the king's captain, he went forth and said unto the king: / I pray thee forbear, and do not search this people, and lay not this thing to their charge. | Now when Gideon had heard these things, he being the king's captain, he went forth and said unto the king:<br>I pray thee forbear, and do not search this people,<br>and lay not this thing to their charge. |

### mosiah 26:20

| before | after |
|---|---|
| Thou art my servant; / and I covenant with thee that thou shalt have eternal life; / and thou shalt serve me and go forth in my name, and shalt gather together my sheep. | Thou art my servant;<br>and I covenant with thee that thou shalt have eternal life;<br>and thou shalt serve me and go forth in my name,<br>and shalt gather together my sheep. |

### mosiah 27:16 *(pinned — pin unchanged)*

| before | after |
|---|---|
| Now I say unto thee: Go, and remember the captivity of thy fathers in the land of Helam, and in the land of Nephi; and remember how great things he has done for them; / for they were in bondage, / and he has delivered them. / And now I say unto thee, Alma, go thy way, / and seek to destroy the church no more, / that their prayers may be answered, and this even if thou wilt of thyself be cast off. | Now I say unto thee: Go, and remember the captivity of thy fathers in the land of Helam, and in the land of Nephi;<br>and remember how great things he has done for them;<br>for they were in bondage,<br>and he has delivered them.<br>And now I say unto thee, Alma, go thy way,<br>and seek to destroy the church no more,<br>that their prayers may be answered, and this even if thou wilt of thyself be cast off. |

### mosiah 29:10

| before | after |
|---|---|
| And now let us be wise and look forward to these things, and do that which will make for the peace of this people. | And now let us be wise and look forward to these things,<br>and do that which will make for the peace of this people. |

### alma 26:22

| before | after |
|---|---|
| Yea, he that repenteth and exerciseth faith, and bringeth forth good works, and prayeth continually without ceasing / --unto such it is given to know the mysteries of God; / yea, unto such it shall be given to reveal things which never have been revealed; / yea, and it shall be given unto such to bring thousands of souls to repentance, even as it has been given unto us to bring these our brethren to repentance. | Yea, he that repenteth and exerciseth faith,<br>and bringeth forth good works,<br>and prayeth continually without ceasing<br>--unto such it is given to know the mysteries of God;<br>yea, unto such it shall be given to reveal things which never have been revealed;<br>yea, and it shall be given unto such to bring thousands of souls to repentance, even as it has been given unto us to bring these our brethren to repentance. |

### alma 32:33

| before | after |
|---|---|
| And now, behold, because ye have tried the experiment, and planted the seed, / and it swelleth and sprouteth, and beginneth to grow, / ye must needs know that the seed is good. | And now, behold, because ye have tried the experiment, and planted the seed,<br>and it swelleth and sprouteth,<br>and beginneth to grow,<br>ye must needs know that the seed is good. |

### alma 36:26

| before | after |
|---|---|
| For because of the word which he has imparted unto me, behold, many have been born of God, and have tasted as I have tasted, and have seen eye to eye as I have seen; / therefore they do know of these things of which I have spoken, as I do know; / and the knowledge which I have is of God. | For because of the word which he has imparted unto me, behold, many have been born of God, and have tasted as I have tasted,<br>and have seen eye to eye as I have seen;<br>therefore they do know of these things of which I have spoken, as I do know;<br>and the knowledge which I have is of God. |

### alma 60:25

| before | after |
|---|---|
| And except ye grant mine epistle, and come out and show unto me a true spirit of freedom, and strive to strengthen and fortify our armies, and grant unto them food for their support, behold I will leave a part of my freemen to maintain this part of our land, / and I will leave the strength and the blessings of God upon them, that none other power can operate against them-- | And except ye grant mine epistle, and come out<br>and show unto me a true spirit of freedom,<br>and strive to strengthen and fortify our armies,<br>and grant unto them food for their support,<br>behold I will leave a part of my freemen to maintain this part of our land,<br>and I will leave the strength and the blessings of God upon them, that none other power can operate against them-- |

### helaman 10:4

| before | after |
|---|---|
| Blessed art thou, Nephi, for those things which thou hast done; / for I have beheld how / thou hast with unwearyingness / declared the word, which I have given unto thee, unto this people. / And thou hast not feared them, and hast not sought thine own life, but hast sought my will, and to keep my commandments. | Blessed art thou, Nephi, for those things which thou hast done;<br>for I have beheld how<br>thou hast with unwearyingness<br>declared the word, which I have given unto thee, unto this people.<br>And thou hast not feared them, and hast not sought thine own life,<br>but hast sought my will, and to keep my commandments. |

### helaman 13:24

| before | after |
|---|---|
| Yea, wo unto this people, because of this time which has arrived, / that ye do cast out the prophets, / and do mock them, and cast stones at them, and do slay them, and do all manner of iniquity unto them, even as they did of old time. | Yea, wo unto this people, because of this time which has arrived,<br>that ye do cast out the prophets,<br>and do mock them, and cast stones at them,<br>and do slay them, and do all manner of iniquity unto them, even as they did of old time. |

### helaman 14:10

| before | after |
|---|---|
| And now, because I am a Lamanite, and have spoken unto you the words which the Lord hath commanded me, / and because it was hard against you, ye are angry with me and do seek to destroy me, and have cast me out from among you. | And now, because I am a Lamanite, and have spoken unto you the words which the Lord hath commanded me,<br>and because it was hard against you, ye are angry with me and do seek to destroy me,<br>and have cast me out from among you. |

### helaman 15:7

| before | after |
|---|---|
| And behold, ye do know of yourselves, for ye have witnessed it, that as many of them as are brought to the knowledge of the truth, and to know of the wicked and abominable traditions of their fathers, and are led to believe the holy scriptures, / yea, the prophecies of the holy prophets, which are written, / which leadeth them to faith on the Lord, / and unto repentance, which faith and repentance bringeth a change of heart unto them-- | And behold, ye do know of yourselves, for ye have witnessed it, that as many of them as are brought to the knowledge of the truth, and to know of the wicked and abominable traditions of their fathers,<br>and are led to believe the holy scriptures,<br>yea, the prophecies of the holy prophets, which are written,<br>which leadeth them to faith on the Lord,<br>and unto repentance, which faith and repentance bringeth a change of heart unto them-- |

### 3nephi 3:7

| before | after |
|---|---|
| Or in other words, yield yourselves up unto us, and unite with us and become acquainted with our secret works, and become our brethren that ye may be like unto us--not our slaves, but our brethren and partners of all our substance. | Or in other words, yield yourselves up unto us, and unite with us and become acquainted with our secret works,<br>and become our brethren that ye may be like unto us--not our slaves, but our brethren and partners of all our substance. |

### 3nephi 3:8

| before | after |
|---|---|
| And behold, I swear unto you, / if ye will do this, with an oath, ye shall not be destroyed; / but if ye will not do this, / I swear unto you with an oath, that on the morrow month I will command that my armies shall come down against you, / and they shall not stay their hand and shall spare not, but shall slay you, and shall let fall the sword upon you even until ye shall become extinct. | And behold, I swear unto you,<br>if ye will do this, with an oath, ye shall not be destroyed;<br>but if ye will not do this,<br>I swear unto you with an oath, that on the morrow month I will command that my armies shall come down against you,<br>and they shall not stay their hand and shall spare not,<br>but shall slay you,<br>and shall let fall the sword upon you even until ye shall become extinct. |

### 3nephi 12:11

| before | after |
|---|---|
| And blessed are ye when men shall revile you and persecute, and shall say all manner of evil against you falsely, for my sake; | And blessed are ye when men shall revile you and persecute,<br>and shall say all manner of evil against you falsely, for my sake; |

### 3nephi 17:3

| before | after |
|---|---|
| Therefore, go ye unto your homes, and ponder upon the things which I have said, and ask of the Father, in my name, that ye may understand, and prepare your minds for the morrow, / and I come unto you again. | Therefore, go ye unto your homes, and ponder upon the things which I have said,<br>and ask of the Father, in my name, that ye may understand, and prepare your minds for the morrow,<br>and I come unto you again. |

### 3nephi 20:41

| before | after |
|---|---|
| And then shall a cry go forth: / Depart ye, depart ye, go ye out from thence, touch not that which is unclean; go ye out of the midst of her; / be ye clean that bear the vessels of the Lord. | And then shall a cry go forth:<br>Depart ye, depart ye,<br>go ye out from thence,<br>touch not that which is unclean; go ye out of the midst of her;<br>be ye clean that bear the vessels of the Lord. |

### 3nephi 24:10 *(pinned — pin unchanged)*

| before | after |
|---|---|
| Bring ye all the tithes into the storehouse, / that there may be meat in my house; / and prove me now herewith, saith the Lord of Hosts, if I will not open you the windows of heaven, and pour you out a blessing / that there shall not be room enough to receive it. | Bring ye all the tithes into the storehouse,<br>that there may be meat in my house;<br>and prove me now herewith, saith the Lord of Hosts, if I will not open you the windows of heaven,<br>and pour you out a blessing<br>that there shall not be room enough to receive it. |

### mormon 7:8

| before | after |
|---|---|
| Therefore repent, and be baptized in the name of Jesus, and lay hold upon the gospel of Christ, which shall be set before you, not only in this record but also in the record which shall come unto the Gentiles from the Jews, / which record shall come from the Gentiles unto you. | Therefore repent, and be baptized in the name of Jesus,<br>and lay hold upon the gospel of Christ, which shall be set before you, not only in this record but also in the record which shall come unto the Gentiles from the Jews,<br>which record shall come from the Gentiles unto you. |

### mormon 9:20

| before | after |
|---|---|
| And the reason why he ceaseth to do miracles among the children of men is because that they dwindle in unbelief, and depart from the right way, and know not the God in whom they should trust. | And the reason why he ceaseth to do miracles among the children of men is because that they dwindle in unbelief, and depart from the right way,<br>and know not the God in whom they should trust. |

### mormon 9:27

| before | after |
|---|---|
| O then despise not, and wonder not, but hearken unto the words of the Lord, and ask the Father in the name of Jesus for what things soever ye shall stand in need. / Doubt not, but be believing, and begin as in times of old, and come unto the Lord with all your heart, and work out your own salvation with fear and trembling before him. | O then despise not, and wonder not, but hearken unto the words of the Lord,<br>and ask the Father in the name of Jesus for what things soever ye shall stand in need.<br>Doubt not, but be believing, and begin as in times of old, and come unto the Lord with all your heart, and work out your own salvation with fear and trembling before him. |

### ether 3:3

| before | after |
|---|---|
| Behold, O Lord, thou hast smitten us because of our iniquity, and hast driven us forth, / and for these many years we have been in the wilderness; / nevertheless, thou hast been merciful unto us. / O Lord, look upon me in pity, and turn away thine anger from this thy people, and suffer not that they shall go forth across this raging deep in darkness; but behold these things which I have molten out of the rock. | Behold, O Lord, thou hast smitten us because of our iniquity, and hast driven us forth,<br>and for these many years we have been in the wilderness;<br>nevertheless, thou hast been merciful unto us.<br>O Lord, look upon me in pity, and turn away thine anger from this thy people,<br>and suffer not that they shall go forth across this raging deep in darkness;<br>but behold these things which I have molten out of the rock. |

### moroni 7:12

| before | after |
|---|---|
| Wherefore, all things which are good cometh of God; / and that which is evil cometh of the devil; / for the devil is an enemy unto God, and fighteth against him continually, and inviteth and enticeth to sin, and to do that which is evil continually. | Wherefore, all things which are good cometh of God;<br>and that which is evil cometh of the devil;<br>for the devil is an enemy unto God, and fighteth against him continually, and inviteth and enticeth to sin,<br>and to do that which is evil continually. |

### moroni 7:17

| before | after |
|---|---|
| But whatsoever thing persuadeth men to do evil, and believe not in Christ, and deny him, and serve not God, / then ye may know with a perfect knowledge it is of the devil; / for after this manner doth the devil work, / for he persuadeth no man to do good, no, not one; neither do his angels; / neither do they who subject themselves unto him. | But whatsoever thing persuadeth men to do evil, and believe not in Christ,<br>and deny him,<br>and serve not God,<br>then ye may know with a perfect knowledge it is of the devil;<br>for after this manner doth the devil work,<br>for he persuadeth no man to do good, no, not one; neither do his angels;<br>neither do they who subject themselves unto him. |

### moroni 7:34

| before | after |
|---|---|
| And he hath said: / Repent all ye ends of the earth, and come unto me, and be baptized in my name, and have faith in me, that ye may be saved. | And he hath said:<br>Repent all ye ends of the earth, and come unto me, and be baptized in my name,<br>and have faith in me, that ye may be saved. |

### moroni 7:45

| before | after |
|---|---|
| And charity suffereth long, and is kind, and envieth not, and is not puffed up, seeketh not her own, is not easily provoked, thinketh no evil, and rejoiceth not in iniquity but rejoiceth in the truth, beareth all things, believeth all things, hopeth all things, endureth all things. | And charity suffereth long, and is kind, and envieth not, and is not puffed up,<br>seeketh not her own,<br>is not easily provoked, thinketh no evil, and rejoiceth not in iniquity but rejoiceth in the truth,<br>beareth all things, believeth all things, hopeth all things, endureth all things. |

### moroni 10:32 *(pinned — pin unchanged)*

| before | after |
|---|---|
| Yea, come unto Christ, and be perfected in him, and deny yourselves of all ungodliness; / and if ye shall deny yourselves of all ungodliness, and love God with all your might, mind and strength, / then is his grace sufficient for you, that by his grace ye may be perfect in Christ; / and if by the grace of God / ye are perfect in Christ, / ye can in nowise deny the power of God. | Yea, come unto Christ, and be perfected in him,<br>and deny yourselves of all ungodliness;<br>and if ye shall deny yourselves of all ungodliness, and love God with all your might, mind and strength,<br>then is his grace sufficient for you, that by his grace ye may be perfect in Christ;<br>and if by the grace of God<br>ye are perfect in Christ,<br>ye can in nowise deny the power of God. |

