# a53 Class 3 — where the rules break and the pin joins: the criterion (2026-12-01)

Stan (2026-12-01): *"give me a better criterion for breaking/not breaking based on our method as it stands; outsourcing to me is the wrong answer; i will weigh in as A weight, not the only one."*

**Class 3** is `RULES-BREAK · PARATACTIC · other` in [`pin-classes-2026-12-01.md`](pin-classes-2026-12-01.md): 84 places where the rules break before a coordinated or juxtaposed member and the pin joins it.

## The criterion — the method's own tests, applied in order

No new weight is needed. The method as it stands decides every place but four; the first test that applies decides.

1. **Guard (framework §2.1, forward closure).** A break that cuts a word from the head of its own clause — a subject from its verb, a fronted phrase or adverb from its verb, a number from its number — leaves a line that is not grammatically complete. **Join.** Most of these are parse errors that hide the cut (the parser hangs *whoso / whosoever / whatsoever* clauses, and *Here* in "Here am I", as separate clauses), so the fix is a parse repair, not a weight. A dislocated subject or topic phrase with no verb of its own fails the same way ("these, ‖ where have they been?"; Jacob 2:20; Ether 5:4).
2. **A form of address or a hortatory word stays on its frame's line** (framework §2, item 1: "O Jacob, and Israel my called"; "Repent, all ye ends of the earth"; "go to"). **Join.**
3. **A single remnant is a coordinated phrase, not a line** (§2.1, m37 (b)): "into the holes of the rocks, and into the caves of the earth". The exception — both members heavy, each with a clause of its own (m40) — breaks; a clause trailing only the last member still joins. **Join** (unless m40).
4. **A bare member, or a series under one shared modal or inside a relative clause, stays together** (m37 (c), m39, and a30's own exclusions): "I looked and beheld", "I will trust, and not be afraid", "he that knoweth the will of God and doeth it not". **Join.**
5. **A member that shares the subject and carries its own complement takes a line** (a30 in narration; in heightened speech by a53 Class 2): "they hardened their hearts / and blinded their minds, / and reviled against Moses". **Break.**
6. **A clause with its own subject, or a heavy parallel clause, takes a line** (a53 Class 1, *Method: break*; m40; register-weighted parallelism, m47): "what ye shall eat, / or what ye shall drink". **Break.**

## Result

| test | places | the method says | the pin |
|---|---:|---|---|
| 1 guard cut | 30 | join | agrees (rule defect) |
| 2 address | 5 | join | agrees (rule defect) |
| 3 single remnant | 14 | join | agrees (rule defect) |
| 3 both members heavy (m40) | 2 | break | differs (pin drift) |
| 4 bare / shared modal / relative series | 9 | join | agrees (rule defect) |
| 5 a30 member | 12 | break | differs (pin drift) |
| 6 own clause | 7 | break | differs (pin drift) |
| ? in doubt | 5 | hold | — |

**58 of 84** places: the method agrees with the pin — the rules are wrong there, and the fix is a rule or parse-repair class (tests 1–4), never a per-verse pin. **21**: the method breaks where the pin joins — the pin has drifted (w27) and the break stands. **5** wait: participial members (m45, awaiting its §7.3 audit) and one free relative (*whithersoever I will*, Jacob 5:13), and 3 Nephi 6:17, where the rules' break is right in kind but falls after the *and* ("should--and ‖ thus").

**Applied:** the pin takes the break at every *break* row (`5-machinery/scripts/apply_pin_class3.py`). The *join* rows keep their pins until the rule classes are fixed.

Sorted by Claude reading each place against tests 1–6 (the parse misleads too often in this class for a script to sort it); Stan's view enters as one weight on any row.

## Every place

| # | verse | the break | test | method |
|---:|---|---|---|---|
| 1 | 1nephi 17:30 | …the Lord their God, their Redeemer, **‖** going before them, leading them by day… | ? in doubt | hold |
| 2 | 1nephi 17:30 | …God, their Redeemer, going before them, **‖** leading them by day and giving light… | ? in doubt | hold |
| 3 | 1nephi 17:30 | …to receive, they hardened their hearts **‖** and blinded their minds, and reviled against… | 5 a30 member | break |
| 4 | 1nephi 17:30 | …their hearts and blinded their minds, **‖** and reviled against Moses and against the… | 5 a30 member | break |
| 5 | 1nephi 17:44 | …in your hearts and ye are **‖** like unto them.… | 1 guard cut | join |
| 6 | 1nephi 17:48 | …consuming of my flesh; and whoso **‖** shall lay his hands upon me shall… | 1 guard cut | join |
| 7 | 1nephi 17:48 | …shall lay his hands upon me **‖** shall wither even as a dried reed;… | 1 guard cut | join |
| 8 | 1nephi 12:1 | …of thy brethren. And I looked **‖** and beheld the land of promise; and… | 4 bare / shared modal / relative series | join |
| 9 | 1nephi 10:17 | …which he saw in a vision, **‖** and also the things which he spake… | 3 both members heavy (m40) | break |
| 10 | 1nephi 10:17 | …that I might see, and hear, **‖** and know of these things, by the… | 4 bare / shared modal / relative series | join |
| 11 | 1nephi 10:6 | …lost and in a fallen state, **‖** and ever would be save they should… | 5 a30 member | break |
| 12 | 1nephi 14:30 | …all the things which I saw **‖** are not written, the things which I… | 1 guard cut | join |
| 13 | 1nephi 20:12 | …Hearken unto me, O Jacob, **‖** and Israel my called, for I am… | 2 address | join |
| 14 | 1nephi 17:7 | …Lord came unto me, saying: Arise, **‖** and get thee into the mountain. And… | 4 bare / shared modal / relative series | join |
| 15 | 1nephi 21:21 | …Behold, I was left alone; these, **‖** where have they been?… | 1 guard cut | join |
| 16 | 2nephi 9:53 | …great the covenants of the Lord, **‖** and how great his condescensions unto the… | 6 own clause | break |
| 17 | 2nephi 33:10 | …my beloved brethren, and also Jew, **‖** and all ye ends of the earth,… | 2 address | join |
| 18 | 2nephi 12:19 | …into the holes of the rocks, **‖** and into the caves of the earth,… | 3 single remnant | join |
| 19 | 2nephi 28:30 | …say, We have enough, from them **‖** shall be taken away even that which… | 1 guard cut | join |
| 20 | 2nephi 22:2 | …is my salvation; I will trust, **‖** and not be afraid; for the Lord… | 4 bare / shared modal / relative series | join |
| 21 | 2nephi 28:16 | …revile against that which is good, **‖** and say that it is of no… | 5 a30 member | break |
| 22 | 2nephi 16:8 | …for us? Then I said: Here **‖** am I; send me.… | 1 guard cut | join |
| 23 | 2nephi 7:5 | …ear, and I was not rebellious, **‖** neither turned away back.… | 4 bare / shared modal / relative series | join |
| 24 | 3nephi 4:10 | …but they did fear their God **‖** and did supplicate him for protection; therefore,… | 5 a30 member | break |
| 25 | 3nephi 24:14 | …It is vain to serve God, **‖** and what doth it profit that we… | 6 own clause | break |
| 26 | 3nephi 24:14 | …vain to serve God, and what **‖** doth it profit that we have kept… | 1 guard cut | join |
| 27 | 3nephi 6:17 | …whithersoever he desired to carry them, **‖** and to do whatsoever iniquity he desired… | 3 both members heavy (m40) | break |
| 28 | 3nephi 6:17 | …whatsoever iniquity he desired they should--and **‖** thus in the commencement of this, the… | ? in doubt | hold |
| 29 | 3nephi 15:6 | …have not been fulfilled in me, **‖** verily I say unto you, shall all… | 1 guard cut | join |
| 30 | 3nephi 16:4 | …been with me in my ministry, **‖** do not ask the Father in my… | 2 address | join |
| 31 | 3nephi 12:1 | …had spoken these words unto Nephi, **‖** and to those who had been called,… | 3 single remnant | join |
| 32 | 3nephi 19:25 | …Jesus; and behold the whiteness thereof **‖** did exceed all the whiteness, yea, even… | 1 guard cut | join |
| 33 | 3nephi 4:13 | …and thus they did pursue them **‖** and did slay them, to the borders… | 5 a30 member | break |
| 34 | 3nephi 5:6 | …which there was so much wickedness, **‖** and so many murders committed.… | 3 single remnant | join |
| 35 | 3nephi 3:25 | …they did dwell in one land, **‖** and in one body, and they did… | 3 single remnant | join |
| 36 | 3nephi 13:25 | …your life, what ye shall eat, **‖** or what ye shall drink; nor yet… | 6 own clause | break |
| 37 | 3nephi 11:5 | …time they did hear the voice, **‖** and did open their ears to hear… | 5 a30 member | break |
| 38 | 3nephi 12:32 | …shall marry her who is divorced **‖** committeth adultery.… | 1 guard cut | join |
| 39 | 4nephi 1:19 | …it upon the plates of Nephi) **‖** died, and his son Amos kept it… | 1 guard cut | join |
| 40 | alma 2:24 | …Minon, above the land of Zarahemla, **‖** in the course of the land of… | 3 single remnant | join |
| 41 | alma 19:17 | …having been converted to the Lord, **‖** and never having made it known, therefore,… | ? in doubt | hold |
| 42 | alma 19:17 | …Lamoni had fallen to the earth, **‖** and also her mistress, the queen, and… | 3 single remnant | join |
| 43 | alma 56:44 | …Therefore **‖** what say ye, my sons, will ye… | 1 guard cut | join |
| 44 | alma 14:28 | …save it were Alma and Amulek, **‖** was slain; and they straightway came forth… | 1 guard cut | join |
| 45 | alma 43:23 | …knowing of the prophecies of Alma, **‖** sent certain men unto him, desiring him… | 1 guard cut | join |
| 46 | alma 3:2 | …had been slain with the sword, **‖** and also many of their flocks and… | 3 single remnant | join |
| 47 | alma 34:36 | …he dwelleth not in unholy temples, **‖** but in the hearts of the righteous… | 6 own clause | break |
| 48 | alma 63:4 | …to the amount of five thousand **‖** and four hundred men, with their wives… | 1 guard cut | join |
| 49 | alma 42:27 | …Therefore, O my son, **‖** whosoever will come may come and partake… | 1 guard cut | join |
| 50 | alma 5:50 | …Yea, thus saith the Spirit: Repent, **‖** all ye ends of the earth, for… | 2 address | join |
| 51 | alma 32:19 | …that knoweth the will of God **‖** and doeth it not, than he that… | 4 bare / shared modal / relative series | join |
| 52 | alma 32:26 | …their surety at first, unto perfection, **‖** any more than faith is a perfect… | 1 guard cut | join |
| 53 | alma 32:35 | …is light; and whatsoever is light, **‖** is good, because it is discernible, therefore… | 1 guard cut | join |
| 54 | alma 32:42 | …are filled, that ye hunger not, **‖** neither shall ye thirst.… | 6 own clause | break |
| 55 | alma 11:39 | …Father of heaven and of earth, **‖** and all things which in them are;… | 3 single remnant | join |
| 56 | alma 55:24 | …He took them prisoners of war, **‖** and took possession of the city, and… | 5 a30 member | break |
| 57 | alma 55:24 | …and took possession of the city, **‖** and caused that all the prisoners should… | 5 a30 member | break |
| 58 | alma 1:4 | …the Lord had created all men, **‖** and had also redeemed all men; and,… | 5 a30 member | break |
| 59 | alma 27:26 | …down into the land of Jershon, **‖** and took possession of the land of… | 5 a30 member | break |
| 60 | alma 13:25 | …let it be sooner or later, **‖** in it I will rejoice.… | 6 own clause | break |
| 61 | alma 3:11 | …in the tradition of the Lamanites, **‖** but believed those records which were brought… | 4 bare / shared modal / relative series | join |
| 62 | alma 3:11 | …out of the land of Jerusalem, **‖** and also in the tradition of their… | 3 single remnant | join |
| 63 | alma 3:11 | …commandments of God and kept them, **‖** were called the Nephites, or the people… | 1 guard cut | join |
| 64 | enos 1:8 | …in the flesh; wherefore, go to, **‖** thy faith hath made thee whole.… | 2 address | join |
| 65 | enos 1:23 | …was nothing short of these things, **‖** and exceedingly great plainness of speech, would… | 3 single remnant | join |
| 66 | ether 5:4 | …of God and also his word, **‖** of which the Father, and the Son,… | 1 guard cut | join |
| 67 | ether 10:1 | …Heth had perished by the famine, **‖** and all his household save it were… | 3 single remnant | join |
| 68 | helaman 3:9 | …land northward did dwell in tents, **‖** and in houses of cement, and they… | 3 single remnant | join |
| 69 | helaman 5:8 | …which we have reason to suppose **‖** hath been given to our fathers.… | 1 guard cut | join |
| 70 | helaman 12:2 | …of precious things of every kind **‖** and art; sparing their lives, and delivering… | 1 guard cut | join |
| 71 | helaman 12:5 | …pride; yea, how quick to boast, **‖** and do all manner of that which… | 4 bare / shared modal / relative series | join |
| 72 | helaman 14:30 | …unto himself; and whosoever doeth iniquity, **‖** doeth it unto himself; for behold, ye… | 1 guard cut | join |
| 73 | helaman 9:5 | …the people; therefore they did quake, **‖** and had fallen to the earth.… | 4 bare / shared modal / relative series | join |
| 74 | jacob 5:13 | …the nethermost part of my vineyard, **‖** whithersoever I will, it mattereth not unto… | ? in doubt | hold |
| 75 | jacob 3:5 | …father--that they should have save it **‖** were one wife, and concubines they should… | 1 guard cut | join |
| 76 | jacob 3:5 | …have save it were one wife, **‖** and concubines they should have none, and… | 6 own clause | break |
| 77 | jacob 2:20 | …things which God hath given you, **‖** what say ye of it?… | 1 guard cut | join |
| 78 | mosiah 9:2 | …a treaty with them; but he **‖** being an austere and a blood-thirsty man… | 1 guard cut | join |
| 79 | mosiah 9:2 | …an austere and a blood-thirsty man **‖** commanded that I should be slain; but… | 1 guard cut | join |
| 80 | mosiah 29:23 | …causeth to be destroyed; and whosoever **‖** doth rebel against him he will send… | 1 guard cut | join |
| 81 | mosiah 4:2 | …God, who created heaven and earth, **‖** and all things; who shall come down… | 3 single remnant | join |
| 82 | mosiah 27:30 | …I rejected my Redeemer, **‖** and denied that which had been spoken… | 5 a30 member | break |
| 83 | mosiah 27:32 | …time forward to teach the people, **‖** and those who were with Alma at… | 3 single remnant | join |
| 84 | mosiah 8:7 | …my people, I caused that forty **‖** and three of my people should take… | 1 guard cut | join |
