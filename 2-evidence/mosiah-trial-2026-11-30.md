# Mosiah trial — approved rules applied (2026-11-30)

**Nothing here is deployed or committed.** The rules were applied as in-memory patches to the current code; hand-pins were switched off in both runs, so *before* = what the rules give today and *after* = what the approved rules give. Verses marked 📌 are hand-pinned: the site shows the pin, not either version.

Decisions applied: a1 (*yea / lo / or rather* amplifiers), a2 (*even*), a4 (*wo*), **a21** (a trailing *because / that…may / insomuch* clause **joins by default** and splits only for a structural reason — a stack of *that*-clauses, a parallel series, scope over a list, or a hinge into *therefore* — and never under a negation), a12(b) (an *if*-clause before its main clause may stand when both halves have their own subject; interim length test ≤ 16 words → joined), **a22(c)** (reason-*for* inside a sentence behaves like *because* — joins by default; *For* starting a sentence stands), the stranded-leader fix (G), a17 (a quotation starts its own line; the speaker's own *I say unto you* joins what follows), a18 (an amplifier closes where the main thought resumes), and a15 (review list below). a3 was reversed by a17; *verily* has 1 occurrence(s) in this book.

## Summary

| | before | after |
|---|---:|---:|
| lines | 1826 | 1950 |
| average words per line | 17.1 | 16.0 |
| verses changed | | 206 of 785 |


| new line opened by | count |
|---|---:|
| a1 yea | 54 |
| a22 for-clause joined | 32 |
| a2 even | 28 |
| a17 speaker's own words joined | 28 |
| a21 purpose (structural split) | 26 |
| a18 main thought resumes | 24 |
| a12 main clause after if | 22 |
| a17 quotation starts its own line | 16 |
| knock-on (a neighbouring split moved this break) | 11 |
| G stranded word moved | 8 |
| a21 reason (structural split) | 8 |
| a4 wo | 2 |
| a12 if-clause | 2 |

Verses where a line break disappeared with no explanation (side effects to check): none.

## What this trial does not cover — read before judging it

- **Rules already in the rulebook but not in the code** are not added here, so some of Stan's 2026-11-30 hand edits to chapter 18 do not appear: the three-or-more list rule (18:8 *to come / to be called / willing to bear*; 18:9 *comfort / and to stand*) and noun + *that* binding (18:10 *as a witness before him that ye have entered…*). Those are code-vs-rulebook fixes, separate from these decisions.
- **a17's detectors are text-level first versions.** *Own words*: a present-tense *I/we say / declare / testify (unto you) (that)* at the end of a line joins the next line. *Quotation*: a past or third-person speech verb (*said, saith, spake, cried, answered, saying*) followed by a capitalised quotation after a colon starts a new line — the colon here is a stand-in for the deixis test (does the *I/you* change?), which a production version must take from the parse, since punctuation has no force.
- **Detectors are first versions.** The *even* test is grammatical but heuristic. The stranded-word move skips a word followed by a full stop or semicolon (*"Yea."* as an answer, *"and behold;"* as a verb) — a punctuation guard used only for this cleanup, never to decide a break; a production version should use the parse.
- **Length decides nothing for reason/purpose clauses (a21).** *If*-clauses (a12) still use an interim test — joined when the combined line is ≤ 16 words, set from Stan's Mosiah 2:21 call (16 words, joined). Whether *if*-clauses should get a21's structural treatment too is open.
- **a22:** 45 reason-*for* clauses inside a sentence were joined to their main clause (lines marked `a22 for-clause joined`). Reason-*for* that the parse mis-tags as a preposition (*"for behold"*, *"for he"* — about a third, per the causal-marker audit) is not reached by this yet.
- **a21's structural tests are first versions:** stack = the clause just before is also a *that*-clause; parallel = two or more trailing *because*-clauses in the sentence (a chiastic *because…/…because* pair, as in 29:20, does not count); list = the main clause carries a series of 3+ members; hinge = the next word is *therefore / wherefore*; negation = the main clause carries *not / never / neither / nor / no*.
- 📌 verses are hand-pinned; the site shows the pin. They are sorted under a13.
- **A case to look at.** *Mosiah 15:7*: *"the flesh becoming subject / even unto death,"* separates *subject* from the phrase it needs (*subject unto death*) — the *even* test should probably not fire when the amplifier is the word's required complement.

## Flagged for a human (a5 length detector) — joined lines over 25 words

Lines that a join (a22 *for*, a17 *I say unto you*) made longer and that now exceed 25 words (≈ the 35-syllable limit in Marschall's research). Length never splits a line by itself (a5); these are listed so a person can judge whether the join over-merges. 17 lines.

- **7:16** · 60 words · `a22 for-clause joined` · And now, king Limhi commanded his guards that they should no more bind Ammon nor his brethren, but caused that they should go to the hill which was north of Shilom, and bring their brethren into the city, that thereby they might eat, and drink, and rest themselves from the labors of their journey; for they had suffered many things;
- **1:5** · 49 words · `a17 speaker's own words joined` · I say unto you, my sons, were it not for these things, which have been kept and preserved by the hand of God, that we might read and understand of his mysteries, and have his commandments always before our eyes, that even our fathers would have dwindled in unbelief,
- **2:21** · 42 words · `a17 speaker's own words joined` · I say unto you that if ye should serve him who has created you from the beginning, and is preserving you from day to day, by lending you breath, that ye may live and move and do according to your own will,
- **13:13** · 41 words · `a22 for-clause joined` · Thou shalt not bow down thyself unto them, nor serve them; for I the Lord thy God am a jealous God, visiting the iniquities of the fathers upon the children, unto the third and fourth generations of them that hate me;
- **13:32** · 41 words · `a17 speaker's own words joined` · I say unto you, Nay, they did not all understand the law; and this because of the hardness of their hearts; for they understood not that there could not any man be saved except it were through the redemption of God.
- **2:16** · 36 words · `a22 for-clause joined` · Behold, I say unto you that because I said unto you that I had spent my days in your service, I do not desire to boast, for I have only been in the service of God.
- **16:12** · 34 words · `a22 for-clause joined` · Having gone according to their own carnal wills and desires; having never called upon the Lord while the arms of mercy were extended towards them; for the arms of mercy were extended towards them,
- **4:2** · 33 words · `a22 for-clause joined` · and our hearts may be purified; for we believe in Jesus Christ, the Son of God, who created heaven and earth, and all things; who shall come down among the children of men.
- **4:17** · 32 words · `a22 for-clause joined` · therefore I will stay my hand, and will not give unto him of my food, nor impart unto him of my substance that he may not suffer, for his punishments are just --
- **9:2** · 31 words · `a22 for-clause joined` · but I was rescued by the shedding of much blood; for father fought against father, and brother against brother, until the greater number of our army was destroyed in the wilderness;
- **29:11** · 30 words · `a22 for-clause joined` · and we will newly arrange the affairs of this people, for we will appoint wise men to be judges, that will judge this people according to the commandments of God.
- **13:3** · 29 words · `a22 for-clause joined` · Touch me not, for God shall smite you if ye lay your hands upon me, for I have not delivered the message which the Lord sent me to deliver;
- **29:16** · 28 words · `a17 speaker's own words joined` · Now I say unto you, that because all men are not just it is not expedient that ye should have a king or kings to rule over you.
- **7:15** · 27 words · `a22 for-clause joined` · and we will be their slaves; for it is better that we be slaves to the Nephites than to pay tribute to the king of the Lamanites.
- **28:12** · 27 words · `a22 for-clause joined` · And this he did because of the great anxiety of his people; for they were desirous beyond measure to know concerning those people who had been destroyed.
- **5:14** · 26 words · `a17 speaker's own words joined` · I say unto you, Nay; he will not even suffer that he shall feed among his flocks, but will drive him away, and cast him out.
- **29:13** · 26 words · `a17 speaker's own words joined` · I say unto you, if this could always be the case then it would be expedient that ye should always have kings to rule over you.

## a21 — every structural split, and its reason

Each reason or purpose clause the approved rules split off, with the structural reason that licensed it. All others stay joined to their main clause.

| reason | count |
|---|---:|
| stack of that-clauses | 37 |
| explains a multi-clause statement | 37 |
| parallel series of because/for-clauses | 22 |
| hinge into therefore/wherefore | 6 |

- **1:2** · stack of that-clauses · *that thereby they might become men …*
- **1:2** · stack of that-clauses · *and that they might know concerning …*
- **1:7** · stack of that-clauses · *that ye may profit thereby …*
- **1:7** · stack of that-clauses · *that ye may prosper in the …*
- **1:10** · explains a multi-clause statement · *for on the morrow I shall …*
- **1:11** · explains a multi-clause statement · *and this I do because they …*
- **2:1** · stack of that-clauses · *that they might go up to …*
- **2:2** · explains a multi-clause statement · *for they had multiplied exceedingly and …*
- **2:8** · stack of that-clauses · *that they might also receive his …*
- **2:9** · explains a multi-clause statement · *for I have not commanded you …*
- **2:33** · parallel series of because/for-clauses · *for if he listeth to obey …*
- **2:33** · parallel series of because/for-clauses · *for he receiveth for his wages …*
- **2:36** · stack of that-clauses · *that it may have no place …*
- **2:41** · explains a multi-clause statement · *for the Lord God hath spoken …*
- **4:1** · explains a multi-clause statement · *for the fear of the Lord …*
- **4:27** · explains a multi-clause statement · *for it is not requisite that …*
- **4:27** · hinge into therefore/wherefore · *that thereby he might win the …*
- **5:5** · stack of that-clauses · *that we may not drink out …*
- **5:9** · parallel series of because/for-clauses · *for he shall know the name …*
- **5:9** · parallel series of because/for-clauses · *for he shall be called by …*
- **5:15** · stack of that-clauses · *that Christ , the Lord God …*
- **5:15** · stack of that-clauses · *that you may be brought to …*
- **5:15** · stack of that-clauses · *that ye may have everlasting salvation …*
- **7:1** · explains a multi-clause statement · *for his people had heard nothing …*
- **7:17** · stack of that-clauses · *that thereby they might gather themselves …*
- **8:1** · explains a multi-clause statement · *for he spake many things unto …*
- **8:5** · stack of that-clauses · *that he might read them …*
- **8:7** · stack of that-clauses · *that we might appeal unto our …*
- **8:12** · parallel series of because/for-clauses · *for , perhaps , they will …*
- **8:13** · parallel series of because/for-clauses · *for he has wherewith that he …*
- **9:5** · stack of that-clauses · *that I might know of the …*
- **9:5** · stack of that-clauses · *and that I might know if …*
- **9:17** · parallel series of because/for-clauses · *for I and my people did …*
- **9:17** · parallel series of because/for-clauses · *for we were awakened to a …*
- **10:1** · stack of that-clauses · *that thereby I might have weapons …*
- **10:5** · stack of that-clauses · *that we might clothe our nakedness …*
- **10:7** · stack of that-clauses · *that I might guard against them …*
- **10:7** · stack of that-clauses · *that they might not come upon …*
- **10:13** · stack of that-clauses · *because that Nephi was more faithful in …*
- **10:13** · parallel series of because/for-clauses · *for the Lord heard his prayers …*
- **10:14** · parallel series of because/for-clauses · *because they understood not the dealings of …*
- **10:14** · parallel series of because/for-clauses · *because they hardened their hearts against the …*
- **10:15** · explains a multi-clause statement · *because they said that he had …*
- **10:16** · parallel series of because/for-clauses · *because he departed into the wilderness as …*
- **10:16** · parallel series of because/for-clauses · *for they said that he robbed …*
- **10:18** · stack of that-clauses · *that they may destroy them …*
- **11:7** · parallel series of because/for-clauses · *because they were deceived by the …*
- **11:7** · parallel series of because/for-clauses · *for they did speak flattering things …*
- **11:28** · hinge into therefore/wherefore · *for he has said these things …*
- **12:1** · explains a multi-clause statement · *for they have hardened their hearts …*
- **12:3** · explains a multi-clause statement · *for he shall know that I …*
- **12:17** · stack of that-clauses · *that he might hold a council with …*
- **12:19** · stack of that-clauses · *that thereby they might have wherewith …*
- **12:31** · explains a multi-clause statement · *for ye have said that ye …*
- **13:1** · explains a multi-clause statement · *for he is mad …*
- **13:7** · explains a multi-clause statement · *because I tell you the truth concerning …*
- **13:29** · explains a multi-clause statement · *for they were a stiffnecked people …*
- **14:8** · parallel series of because/for-clauses · *for the transgressions of my people …*
- **14:12** · explains a multi-clause statement · *because he hath poured out his …*
- **15:27** · parallel series of because/for-clauses · *for the Lord hath redeemed none …*
- **17:2** · hinge into therefore/wherefore · *for he knew concerning the iniquity …*
- **17:11** · parallel series of because/for-clauses · *for he feared his word …*
- **17:11** · parallel series of because/for-clauses · *for he feared that the judgments …*
- **18:9** · stack of that-clauses · *that ye may have eternal life …*
- **18:10** · stack of that-clauses · *that he may pour out his …*
- **18:26** · stack of that-clauses · *that they might teach with power …*
- **19:14** · explains a multi-clause statement · *for they were charmed with the …*
- **19:24** · explains a multi-clause statement · *because their wives and their children …*
- **19:25** · stack of that-clauses · *that his people should not slay …*
- **19:28** · stack of that-clauses · *that they might not depart into …*
- **20:6** · explains a multi-clause statement · *for they thought it was the …*
- **20:10** · explains a multi-clause statement · *for they fought like lions for …*
- **20:15** · hinge into therefore/wherefore · *because thy people did carry away the …*
- **20:21** · explains a multi-clause statement · *because we would not hearken unto the …*
- **20:22** · hinge into therefore/wherefore · *for it is better that we …*
- **20:22** · hinge into therefore/wherefore · *than that we should lose our lives …*
- **21:5** · explains a multi-clause statement · *for the Lamanites had surrounded them …*
- **21:17** · stack of that-clauses · *that they might not perish with …*
- **21:21** · explains a multi-clause statement · *for they had come into the …*
- **23:6** · explains a multi-clause statement · *for he was beloved by his …*
- **24:21** · parallel series of because/for-clauses · *because he had been merciful unto them …*
- **24:21** · parallel series of because/for-clauses · *for they were in bondage …*
- **24:23** · explains a multi-clause statement · *for the Lamanites have awakened and …*
- **25:22** · explains a multi-clause statement · *for there was nothing preached in …*
- **26:13** · explains a multi-clause statement · *for he feared that he should …*
- **26:18** · explains a multi-clause statement · *for in my name shall they …*
- **26:33** · stack of that-clauses · *and that he might judge the …*
- **27:14** · explains a multi-clause statement · *for he has prayed with much …*
- **27:16** · explains a multi-clause statement · *for they were in bondage …*
- **27:18** · explains a multi-clause statement · *for with their own eyes they …*
- **27:22** · stack of that-clauses · *-- that the eyes of the people …*
- **28:1** · stack of that-clauses · *that they might preach the things which …*
- **28:2** · stack of that-clauses · *that they might also be brought …*
- **28:2** · stack of that-clauses · *that they might become friendly to …*
- **28:2** · stack of that-clauses · *and that there should be no …*
- **28:3** · explains a multi-clause statement · *for they could not bear that …*
- **28:7** · explains a multi-clause statement · *for many shall believe on their …*
- **28:10** · explains a multi-clause statement · *for there was not any of …*
- **29:5** · explains a multi-clause statement · *-- for ye are desirous to have …*
- **29:8** · explains a multi-clause statement · *for we have no right to …*
- **29:34** · stack of that-clauses · *that every man might bear his …*
- **29:40** · parallel series of because/for-clauses · *for they did not look upon …*

## If-clauses (a12) — interim length test

Every new break before or after an *if*-clause, with the length of the line it would rejoin. At the interim setting (≤ 16 words) 3 of 5 rejoined.

| combined words | breaks |
|---|---:|
| ≤8 | 1 |
| 9–12 | 0 |
| 13–16 | 2 |
| 17–20 | 1 |
| 21+ | 1 |

**Borderline cases (9–16 words)** — where the threshold actually bites:

- **2:38** (14 words, joined): *Therefore* / *if that man repenteth not, and remaineth and dieth an enemy to God,*
- **23:8** (16 words, joined): *Nevertheless,* / *if it were possible that ye could always have just men to be your kings*

## a15 review list — possible reason clauses a human should judge

Found by text pattern (a human decides; the parse cannot tell these senses apart). Mid-line only.

- **1:13** · *as* · and he will no more preserve them by his matchless and marvelous power, as he has hitherto preserved our fathers.
- **1:17** · *as* · Therefore, as they were unfaithful they did not prosper nor progress in their journey, but were driven back, and incurred the displeasure of God upon them;
- **1:18** · *as* · And now, it came to pass that Mosiah went and did as his father had commanded him, and proclaimed unto all the people who were in the land of Zarahemla that thereby they might gather themselves together, to go up to the temple to hear the words which his father should speak unto them.
- **2:1** · *as* · And it came to pass that after Mosiah had done as his father had commanded him, and had made a proclamation throughout all the land, that the people gathered themselves together throughout all the land,
- **2:12** · *as* · I say unto you that as I have been suffered to spend my days in your service,
- **2:24** · *as* · And secondly, he doth require that ye should do as he hath commanded you;
- **2:25** · *as* · Ye cannot say that ye are even as much as the dust of the earth;
- **2:27** · *as* · Therefore, as I said unto you that I had served you, walking with a clear conscience before God, even so I at this time have caused that ye should assemble yourselves together, that I might be found blameless, and that your blood should not come upon me, when I shall stand to be judged of God of the things whereof he hath commanded me concerning you.
- **2:31** · *as* · And now, my brethren, I would that ye should do as ye have hitherto done.
- **4:7** · *since* · I say, that this is the man who receiveth salvation, through the atonement which was prepared from the foundation of the world for all mankind, which ever were since the fall of Adam, or who are, or who ever shall be, even unto the end of the world.
- **4:11** · *as* · And again I say unto you as I have said before, that as ye have come to the knowledge of the glory of God,
- **4:11** · *as* · And again I say unto you as I have said before, that as ye have come to the knowledge of the glory of God,
- **4:28** · *as* · And I would that ye should remember, that whosoever among you borroweth of his neighbor should return the thing that he borroweth, according as he doth agree,
- **8:8** · *as* · having discovered a land which was covered with bones of men, and of beasts, and was also covered with ruins of buildings of every kind, having discovered a land which had been peopled with a people who were as numerous as the hosts of Israel.
- **8:13** · *for that* · and no man can look in them except he be commanded, lest he should look for that he ought not
- **10:16** · *as* · because he departed into the wilderness as the Lord had commanded him, and took the records which were engraven on the plates of brass,
- **12:12** · *as* · thou shalt be as the blossoms of a thistle, which, when it is fully ripe,
- **13:33** · *since* · Yea, and even all the prophets who have prophesied ever since the world began--have they not spoken more or less concerning these things?
- **15:13** · *since* · I mean all the holy prophets ever since the world began?
- **15:26** · *since* · yea, even all those that have perished in their sins ever since the world began, that have wilfully rebelled against God, that have known the commandments of God, and would not keep them;
- **17:18** · *as* · and then ye shall suffer, as I suffer, the pains of death by fire.
- **18:8** · *as* · and now, as ye are desirous to come into the fold of God, and to be called his people, and are willing to bear one another's burdens,
- **18:25** · *as* · And there was one day in every week that was set apart that they should gather themselves together to teach the people, and to worship the Lord their God, and also, as often as it was in their power, to assemble themselves together.
- **19:8** · *as* · And now the king was not so much concerned about his people as he was about his own life;
- **20:11** · *as* · yet they were not half so numerous as the Lamanites.
- **21:3** · *as* · but they would smite them on their cheeks, and exercise authority over them; and began to put heavy burdens upon their backs, and drive them as they would a dumb ass --
- **21:18** · *as* · Now the people of Limhi kept together in a body as much as it was possible, and secured their grain and their flocks;
- **21:32** · *since* · And now since the coming of Ammon, king Limhi had also entered into a covenant with God, and also many of his people, to serve him and keep his commandments.
- **23:13** · *as* · And now as ye have been delivered by the power of God out of these bonds;
- **25:2** · *as* · Now there were not so many of the children of Nephi, or so many of those who were descendants of Nephi, as there were of the people of Zarahemla, who was a descendant of Mulek, and those who came with him into the wilderness.
- **25:3** · *as* · And there were not so many of the people of Nephi and of the people of Zarahemla as there were of the Lamanites;
- **25:21** · *as* · Therefore they did assemble themselves together in different bodies, being called churches; every church having their priests and their teachers, and every priest preaching the word according as it was delivered to him by the mouth of Alma.
- **26:5** · *as* · And now in the reign of Mosiah they were not half so numerous as the people of God;
- **26:30** · *as* · Yea, and as often as my people repent will I forgive them their trespasses against me.
- **27:11** · *as* · And as I said unto you, as they were going about rebelling against God, behold, the angel of the Lord appeared unto them;
- **27:11** · *as* · And as I said unto you, as they were going about rebelling against God, behold, the angel of the Lord appeared unto them;
- **28:20** · *as* · And now, as I said unto you, that after king Mosiah had done these things, he took the plates of brass, and all the things which he had kept, and conferred them upon Alma, who was the son of Alma;
- **29:32** · *as* · and every man may enjoy his rights and privileges alike, so long as the Lord sees fit that we may live and inherit the land,
- **29:40** · *for that* · yea, for that lucre which doth corrupt the soul;

## Every changed verse

### 1:2

*before*

> And it came to pass that he had three sons; and he called their names Mosiah, and Helorum, and Helaman.  
> And he caused that they should be taught in all the language of his fathers, that thereby they might become men of understanding; and that they might know concerning the prophecies which had been spoken by the mouths of their fathers, which were delivered them by the hand of the Lord.  

*after*

> And it came to pass that he had three sons; and he called their names Mosiah, and Helorum, and Helaman.  
> And he caused that they should be taught in all the language of his fathers,  « `(shortened)`  
> that thereby they might become men of understanding;  « `a21 purpose (structural split)`  
> and that they might know concerning the prophecies which had been spoken by the mouths of their fathers, which were delivered them by the hand of the Lord.  « `a21 purpose (structural split)`  

### 1:3

*before*

> And he also taught them concerning the records which were engraven on the plates of brass, saying:  
> My sons, I would that ye should remember that were it not for these plates, which contain these records and these commandments,  
> we must have suffered in ignorance, even at this present time, not knowing the mysteries of God.  

*after*

> And he also taught them concerning the records which were engraven on the plates of brass, saying:  
> My sons, I would that ye should remember that were it not for these plates, which contain these records and these commandments,  
> we must have suffered in ignorance,  « `(shortened)`  
> even at this present time,  « `a2 even`  
> not knowing the mysteries of God.  « `a18 main thought resumes`  

### 1:4

*before*

> For it were not possible that our father, Lehi, could have remembered all these things, to have taught them to his children, except it were for the help of these plates; for he having been taught in the language of the Egyptians  
> therefore he could read these engravings, and teach them to his children, that thereby they could teach them to their children, and so fulfilling the commandments of God, even down to this present time.  

*after*

> For it were not possible that our father, Lehi, could have remembered all these things, to have taught them to his children, except it were for the help of these plates; for he having been taught in the language of the Egyptians  
> therefore he could read these engravings, and teach them to his children, that thereby they could teach them to their children, and so fulfilling the commandments of God,  « `(shortened)`  
> even down to this present time.  « `a2 even`  

### 1:5 📌

*before*

> I say unto you,  
> my sons, were it not for these things, which have been kept and preserved by the hand of God, that we might read and understand of his mysteries, and have his commandments always before our eyes, that even our fathers would have dwindled in unbelief,  
> and we should have been like unto our brethren, the Lamanites, who know nothing concerning these things, or even do not believe them when they are taught them, because of the traditions of their fathers, which are not correct.  

*after*

> I say unto you, my sons, were it not for these things, which have been kept and preserved by the hand of God, that we might read and understand of his mysteries, and have his commandments always before our eyes, that even our fathers would have dwindled in unbelief,  « `a17 speaker's own words joined`  
> and we should have been like unto our brethren, the Lamanites, who know nothing concerning these things,  « `(shortened)`  
> or even do not believe them when they are taught them, because of the traditions of their fathers, which are not correct.  « `knock-on (a neighbouring split moved this break)`  

### 1:7

*before*

> And now, my sons, I would that ye should remember to search them diligently, that ye may profit thereby;  
> and I would that ye should keep the commandments of God, that ye may prosper in the land according to the promises which the Lord made unto our fathers.  

*after*

> And now, my sons, I would that ye should remember to search them diligently,  « `(shortened)`  
> that ye may profit thereby;  « `a21 purpose (structural split)`  
> and I would that ye should keep the commandments of God,  « `(shortened)`  
> that ye may prosper in the land according to the promises which the Lord made unto our fathers.  « `a21 purpose (structural split)`  

### 1:11

*before*

> And moreover, I shall give this people a name, that thereby they may be distinguished above all the people which the Lord God hath brought out of the land of Jerusalem; and this I do because they have been a diligent people in keeping the commandments of the Lord.  

*after*

> And moreover, I shall give this people a name, that thereby they may be distinguished above all the people which the Lord God hath brought out of the land of Jerusalem;  « `(shortened)`  
> and this I do because they have been a diligent people in keeping the commandments of the Lord.  « `knock-on (a neighbouring split moved this break)`  

### 1:14 📌

*before*

> For I say unto you,  
> that if he had not extended his arm in the preservation of our fathers they must have fallen into the hands of the Lamanites, and become victims to their hatred.  

*after*

> For I say unto you, that if he had not extended his arm in the preservation of our fathers  « `a17 speaker's own words joined`  
> they must have fallen into the hands of the Lamanites, and become victims to their hatred.  « `knock-on (a neighbouring split moved this break)`  

### 2:1

*before*

> And it came to pass that after Mosiah had done as his father had commanded him, and had made a proclamation throughout all the land, that the people gathered themselves together throughout all the land, that they might go up to the temple to hear the words which king Benjamin should speak unto them.  

*after*

> And it came to pass that after Mosiah had done as his father had commanded him, and had made a proclamation throughout all the land, that the people gathered themselves together throughout all the land,  « `(shortened)`  
> that they might go up to the temple to hear the words which king Benjamin should speak unto them.  « `a21 purpose (structural split)`  

### 2:8

*before*

> And it came to pass that he began to speak to his people from the tower; and they could not all hear his words because of the greatness of the multitude;  
> therefore he caused that the words which he spake should be written and sent forth among those that were not under the sound of his voice, that they might also receive his words.  

*after*

> And it came to pass that he began to speak to his people from the tower; and they could not all hear his words because of the greatness of the multitude;  
> therefore he caused that the words which he spake should be written and sent forth among those that were not under the sound of his voice,  « `(shortened)`  
> that they might also receive his words.  « `a21 purpose (structural split)`  

### 2:12

*before*

> I say unto you that as I have been suffered to spend my days in your service, even up to this time, and have not sought gold nor silver nor any manner of riches of you;  

*after*

> I say unto you that as I have been suffered to spend my days in your service,  « `(shortened)`  
> even up to this time,  « `a2 even`  
> and have not sought gold nor silver nor any manner of riches of you;  « `a18 main thought resumes`  

### 2:16

*before*

> Behold, I say unto you that because I said unto you that I had spent my days in your service, I do not desire to boast,  
> for I have only been in the service of God.  

*after*

> Behold, I say unto you that because I said unto you that I had spent my days in your service, I do not desire to boast, for I have only been in the service of God.  « `a22 for-clause joined`  

### 2:21

*before*

> I say unto you that  
> if ye should serve him who has created you from the beginning, and is preserving you from day to day, by lending you breath, that ye may live and move and do according to your own will,  
> and even supporting you from one moment to another--  
> I say,  
> if ye should serve him with all your whole souls yet ye would be unprofitable servants.  

*after*

> I say unto you that if ye should serve him who has created you from the beginning, and is preserving you from day to day, by lending you breath, that ye may live and move and do according to your own will,  « `a17 speaker's own words joined`  
> and even supporting you from one moment to another--  
> I say, if ye should serve him with all your whole souls yet ye would be unprofitable servants.  « `a17 speaker's own words joined`  

### 2:22

*before*

> And behold, all that he requires of you is to keep his commandments;  
> and he has promised you that if ye would keep his commandments ye should prosper in the land;  
> and he never doth vary from that which he hath said;  
> therefore, if ye do keep his commandments he doth bless you and prosper you.  

*after*

> And behold, all that he requires of you is to keep his commandments;  
> and he has promised you that if ye would keep his commandments ye should prosper in the land;  
> and he never doth vary from that which he hath said;  
> therefore, if ye do keep his commandments  « `(shortened)`  
> he doth bless you and prosper you.  « `a12 main clause after if`  

### 2:24

*before*

> And secondly, he doth require that ye should do as he hath commanded you;  
> for which if ye do, he doth immediately bless you;  
> and therefore he hath paid you.  
> And ye are still indebted unto him,  
> and are, and will be, forever and ever; therefore, of what have ye to boast?  

*after*

> And secondly, he doth require that ye should do as he hath commanded you;  
> for which if ye do,  « `(shortened)`  
> he doth immediately bless you;  « `a12 main clause after if`  
> and therefore he hath paid you.  
> And ye are still indebted unto him,  
> and are, and will be, forever and ever; therefore, of what have ye to boast?  

### 2:26

*before*

> And I, even I, whom ye call your king, am no better than ye yourselves are;  
> for I am also of the dust.  
> And ye behold that I am old, and am about to yield up this mortal frame to its mother earth.  

*after*

> And I,  « `(shortened)`  
> even I, whom ye call your king,  « `a2 even`  
> am no better than ye yourselves are; for I am also of the dust.  « `a18 main thought resumes`  
> And ye behold that I am old, and am about to yield up this mortal frame to its mother earth.  

### 2:33

*before*

> For behold, there is a wo pronounced upon him who listeth to obey that spirit;  
> for if he listeth to obey him, and remaineth and dieth in his sins, the same drinketh damnation to his own soul;  
> for he receiveth for his wages an everlasting punishment, having transgressed the law of God contrary to his own knowledge.  

*after*

> For behold, there is a  « `(shortened)`  
> wo pronounced upon him who listeth to obey that spirit;  « `a4 wo`  
> for if he listeth to obey him, and remaineth and dieth in his sins,  « `(shortened)`  
> the same drinketh damnation to his own soul;  « `a12 main clause after if`  
> for he receiveth for his wages an everlasting punishment, having transgressed the law of God contrary to his own knowledge.  

### 2:34

*before*

> I say unto you, that there are not any among you, except it be your little children that have not been taught concerning these things,  
> but what knoweth that ye are eternally indebted to your heavenly Father, to render to him all that you have and are;  
> and also have been taught concerning the records which contain the prophecies which have been spoken by the holy prophets, even down to the time our father, Lehi, left Jerusalem;  

*after*

> I say unto you, that there are not any among you, except it be your little children that have not been taught concerning these things,  
> but what knoweth that ye are eternally indebted to your heavenly Father, to render to him all that you have and are;  
> and also have been taught concerning the records which contain the prophecies which have been spoken by the holy prophets,  « `(shortened)`  
> even down to the time our father, Lehi, left Jerusalem;  « `a2 even`  

### 2:36 📌

*before*

> And now, I say unto you, my brethren, that after ye have known and have been taught all these things, if ye should transgress and go contrary to that which has been spoken, that ye do withdraw yourselves from the Spirit of the Lord, that it may have no place in you to guide you in wisdom's paths that ye may be blessed, prospered, and preserved--  

*after*

> And now, I say unto you, my brethren, that after ye have known and have been taught all these things, if ye should transgress and go contrary to that which has been spoken, that ye do withdraw yourselves from the Spirit of the Lord,  « `(shortened)`  
> that it may have no place in you to guide you in wisdom's paths that ye may be blessed, prospered, and preserved --  « `a21 purpose (structural split)`  

### 2:37

*before*

> I say unto you, that the man that doeth this, the same cometh out in open rebellion against God;  
> therefore he listeth to obey the evil spirit, and becometh an enemy to all righteousness;  
> therefore, the Lord has no place in him,  
> for he dwelleth not in unholy temples.  

*after*

> I say unto you, that the man that doeth this, the same cometh out in open rebellion against God;  
> therefore he listeth to obey the evil spirit, and becometh an enemy to all righteousness;  
> therefore, the Lord has no place in him, for he dwelleth not in unholy temples.  « `a22 for-clause joined`  

### 2:38

*before*

> Therefore if that man repenteth not, and remaineth and dieth an enemy to God, the demands of divine justice do awaken his immortal soul to a lively sense of his own guilt, which doth cause him to shrink from the presence of the Lord, and doth fill his breast with guilt, and pain, and anguish, which is like an unquenchable fire, whose flame ascendeth up forever and ever.  

*after*

> Therefore if that man repenteth not, and remaineth and dieth an enemy to God,  « `(shortened)`  
> the demands of divine justice do awaken his immortal soul to a lively sense of his own guilt, which doth cause him to shrink from the presence of the Lord, and doth fill his breast with guilt, and pain, and anguish, which is like an unquenchable fire, whose flame ascendeth up forever and ever.  « `a12 main clause after if`  

### 2:39 📌

*before*

> And now I say unto you,  
> that mercy hath no claim on that man;  
> therefore his final doom is to endure a never-ending torment.  

*after*

> And now I say unto you, that mercy hath no claim on that man;  « `a17 speaker's own words joined`  
> therefore his final doom is to endure a never-ending torment.  

### 2:41

*before*

> And moreover, I would desire that ye should consider on the blessed and happy state of those that keep the commandments of God.  
> For behold, they are blessed in all things, both temporal and spiritual;  
> and if they hold out faithful to the end they are received into heaven, that thereby they may dwell with God in a state of never-ending happiness.  
> O remember, remember that these things are true;  
> for the Lord God hath spoken it.  

*after*

> And moreover, I would desire that ye should consider on the blessed and happy state of those that keep the commandments of God.  
> For behold, they are blessed in all things, both temporal and spiritual;  
> and if they hold out faithful to the end  « `(shortened)`  
> they are received into heaven, that thereby they may dwell with God in a state of never-ending happiness.  « `a12 main clause after if`  
> O remember, remember that these things are true;  
> for the Lord God hath spoken it.  

### 3:1

*before*

> And again my brethren, I would call your attention,  
> for I have somewhat more to speak unto you;  
> for behold, I have things to tell you concerning that which is to come.  

*after*

> And again my brethren, I would call your attention, for I have somewhat more to speak unto you;  « `a22 for-clause joined`  
> for behold, I have things to tell you concerning that which is to come.  

### 3:3 📌

*before*

> And he said unto me: Awake, and hear the words which I shall tell thee; for behold, I am come to declare unto you the glad tidings of great joy.  

*after*

> And he said unto me:  « `(shortened)`  
> Awake, and hear the words which I shall tell thee; for behold, I am come to declare unto you the glad tidings of great joy.  « `a17 quotation starts its own line`  

### 3:7

*before*

> And lo, he shall suffer temptations, and pain of body, hunger, thirst, and fatigue, even more than man can suffer, except it be unto death;  
> for behold, blood cometh from every pore, so great shall be his anguish for the wickedness and the abominations of his people.  

*after*

> And lo, he shall suffer temptations, and pain of body, hunger, thirst, and fatigue,  « `(shortened)`  
> even more than man can suffer,  « `a2 even`  
> except it be unto death;  « `a18 main thought resumes`  
> for behold, blood cometh from every pore, so great shall be his anguish for the wickedness and the abominations of his people.  

### 3:9

*before*

> And lo, he cometh unto his own, that salvation might come unto the children of men even through faith on his name;  
> and even after all this they shall consider him a man, and say that he hath a devil, and shall scourge him, and shall crucify him.  

*after*

> And lo, he cometh unto his own, that salvation might come unto the children of men  « `(shortened)`  
> even through faith on his name;  « `a2 even`  
> and even after all this they shall consider him a man, and say that he hath a devil, and shall scourge him, and shall crucify him.  

### 3:12

*before*

> But wo, wo unto him who knoweth that he rebelleth against God! For  
> salvation cometh to none such except it be through repentance and faith on the Lord Jesus Christ.  

*after*

> But wo, wo unto him who knoweth that he rebelleth against God!  « `(shortened)`  
> For salvation cometh to none such except it be through repentance and faith on the Lord Jesus Christ.  « `a18 main thought resumes`  

### 3:13

*before*

> And the Lord God hath sent his holy prophets among all the children of men, to declare these things to every kindred, nation, and tongue, that  
> thereby whosoever should believe that Christ should come,  
> the same might receive remission of their sins, and rejoice with exceedingly great joy, even as though he had already come among them.  

*after*

> And the Lord God hath sent his holy prophets among all the children of men, to declare these things to every kindred, nation, and tongue,  « `(shortened)`  
> that thereby whosoever should believe that Christ should come,  « `G stranded word moved`  
> the same might receive remission of their sins, and rejoice with exceedingly great joy, even as though he had already come among them.  

### 3:14

*before*

> Yet the Lord God saw that his people were a stiffnecked people,  
> and he appointed unto them a law, even the law of Moses.  

*after*

> Yet the Lord God saw that his people were a stiffnecked people,  
> and he appointed unto them a law,  « `(shortened)`  
> even the law of Moses.  « `a2 even`  

### 3:16

*before*

> And even if it were possible that little children could sin they could not be saved;  
> but I say unto you  
> they are blessed;  
> for behold, as in Adam, or by nature, they fall, even so the blood of Christ atoneth for their sins.  

*after*

> And even if it were possible that little children could sin  « `(shortened)`  
> they could not be saved;  « `a18 main thought resumes`  
> but I say unto you they are blessed;  « `a17 speaker's own words joined`  
> for behold, as in Adam, or by nature, they fall, even so the blood of Christ atoneth for their sins.  

### 3:22

*before*

> And even at this time, when thou shalt have taught thy people the things which the Lord thy God hath commanded thee, even then are they found no more blameless in the sight of God, only according to the words which I have spoken unto thee.  

*after*

> And even at this time, when thou shalt have taught thy people the things which the Lord thy God hath commanded thee,  « `(shortened)`  
> even then are they found no more blameless in the sight of God, only according to the words which I have spoken unto thee.  « `a2 even`  

### 3:25

*before*

> And if they be evil they are consigned to an awful view of their own guilt and abominations, which doth cause them to shrink from the presence of the Lord into a state of misery and endless torment, from whence they can no more return;  
> therefore they have drunk damnation to their own souls.  

*after*

> And if they be evil  « `(shortened)`  
> they are consigned to an awful view of their own guilt and abominations, which doth cause them to shrink from the presence of the Lord into a state of misery and endless torment, from whence they can no more return;  « `a12 main clause after if`  
> therefore they have drunk damnation to their own souls.  

### 4:2 📌

*before*

> And they had viewed themselves in their own carnal state, even less than the dust of the earth.  
> And they all cried aloud with one voice, saying: O have mercy, and apply the atoning blood of Christ that we may receive forgiveness of our sins,  
> and our hearts may be purified;  
> for we believe in Jesus Christ, the Son of God, who created heaven and earth, and all things; who shall come down among the children of men.  

*after*

> And they had viewed themselves in their own carnal state,  « `(shortened)`  
> even less than the dust of the earth.  « `a2 even`  
> And they all cried aloud with one voice, saying:  « `(shortened)`  
> O have mercy, and apply the atoning blood of Christ that we may receive forgiveness of our sins,  « `a17 quotation starts its own line`  
> and our hearts may be purified; for we believe in Jesus Christ, the Son of God, who created heaven and earth, and all things; who shall come down among the children of men.  « `a22 for-clause joined`  

### 4:6 📌

*before*

> I say unto you, if ye have come to a knowledge of the goodness of God, and his matchless power, and his wisdom, and his patience, and his long-suffering towards the children of men; and also, the atonement which has been prepared from the foundation of the world, that thereby salvation might come to him  
> that should put his trust in the Lord, and should be diligent in keeping his commandments, and continue in the faith even unto the end of his life,  
> I mean the life of the mortal body --  

*after*

> I say unto you, if ye have come to a knowledge of the goodness of God, and his matchless power, and his wisdom, and his patience, and his long-suffering towards the children of men; and also, the atonement which has been prepared from the foundation of the world, that thereby salvation might come to him  
> that should put his trust in the Lord, and should be diligent in keeping his commandments, and continue in the faith  « `(shortened)`  
> even unto the end of his life,  « `a2 even`  
> I mean the life of the mortal body --  

### 4:11 📌

*before*

> And again I say unto you as I have said before, that as ye have come to the knowledge of the glory of God,  
> or if ye have known of his goodness  
> and have tasted of his love, and have received a remission of your sins, which causeth such exceedingly great joy in your souls,  
> even so I would that ye should remember, and always retain in remembrance, the greatness of God, and your own nothingness, and his goodness and long-suffering towards you, unworthy creatures,  
> and humble yourselves even in the depths of humility, calling on the name of the Lord daily, and standing steadfastly in the faith of that which is to come, which was spoken by the mouth of the angel.  

*after*

> And again I say unto you as I have said before, that as ye have come to the knowledge of the glory of God,  
> or if ye have known of his goodness  
> and have tasted of his love, and have received a remission of your sins, which causeth such exceedingly great joy in your souls,  
> even so I would that ye should remember, and always retain in remembrance, the greatness of God, and your own nothingness, and his goodness and long-suffering towards you, unworthy creatures,  
> and humble yourselves  « `(shortened)`  
> even in the depths of humility,  « `a2 even`  
> calling on the name of the Lord daily, and standing steadfastly in the faith of that which is to come, which was spoken by the mouth of the angel.  « `a18 main thought resumes`  

### 4:17

*before*

> Perhaps thou shalt say:  
> The man has brought upon himself his misery;  
> therefore I will stay my hand, and will not give unto him of my food, nor impart unto him of my substance that he may not suffer,  
> for his punishments are just --  

*after*

> Perhaps thou shalt say:  
> The man has brought upon himself his misery;  
> therefore I will stay my hand, and will not give unto him of my food, nor impart unto him of my substance that he may not suffer, for his punishments are just --  « `a22 for-clause joined`  

### 4:18 📌

*before*

> But I say unto you,  
> O man, whosoever doeth this the same hath great cause to repent;  
> and except he repenteth of that which he hath done  
> he perisheth forever,  
> and hath no interest in the kingdom of God.  

*after*

> But I say unto you, O man, whosoever doeth this the same hath great cause to repent;  « `a17 speaker's own words joined`  
> and except he repenteth of that which he hath done  
> he perisheth forever,  
> and hath no interest in the kingdom of God.  

### 4:19

*before*

> For behold, are we not all beggars?  
> Do we not all depend upon the same Being, even God, for all the substance which we have, for both food and raiment, and for gold, and for silver, and for all the riches which we have of every kind?  

*after*

> For behold, are we not all beggars?  
> Do we not all depend upon the same Being,  « `(shortened)`  
> even God, for all the substance which we have, for both food and raiment, and for gold, and for silver, and for all the riches which we have of every kind?  « `a2 even`  

### 4:22

*before*

> And if ye judge the man who putteth up his petition to you for your substance that he perish not, and condemn him, how much more just will be your condemnation for withholding your substance, which doth not belong to you but to God,  
> to whom also your life belongeth;  
> and yet ye put up no petition, nor repent of the thing which thou hast done.  

*after*

> And if ye judge the man who putteth up his petition to you for your substance that he perish not, and condemn him,  « `(shortened)`  
> how much more just will be your condemnation for withholding your substance, which doth not belong to you but to God,  « `a12 main clause after if`  
> to whom also your life belongeth;  
> and yet ye put up no petition, nor repent of the thing which thou hast done.  

### 4:23

*before*

> I say unto you,  
> wo be unto that man,  
> for his substance shall perish with him;  
> and now, I say these things unto those who are rich as pertaining to the things of this world.  

*after*

> I say unto you, wo be unto that man,  « `a17 speaker's own words joined`  
> for his substance shall perish with him;  
> and now, I say these things unto those who are rich as pertaining to the things of this world.  

### 4:24 📌

*before*

> And again, I say unto the poor, ye who have not and yet have sufficient, that ye remain from day to day; I mean all you who deny the beggar,  
> because ye have not; I would that ye say in your hearts that:  
> I give not because I have not,  
> but if I had I would give.  

*after*

> And again, I say unto the poor, ye who have not and yet have sufficient, that ye remain from day to day; I mean all you who deny the beggar,  
> because ye have not; I would that ye say in your hearts that:  
> I give not because I have not,  
> but if I had  « `(shortened)`  
> I would give.  « `a12 main clause after if`  

### 4:25

*before*

> And now, if ye say this in your hearts ye remain guiltless,  
> otherwise ye are condemned;  
> and your condemnation is just for ye covet that which ye have not received.  

*after*

> And now, if ye say this in your hearts  « `(shortened)`  
> ye remain guiltless,  « `a12 main clause after if`  
> otherwise ye are condemned;  
> and your condemnation is just for ye covet that which ye have not received.  

### 4:27

*before*

> And see that all these things are done in wisdom and order;  
> for it is not requisite  
> that a man should run faster than he has strength.  
> And again, it is expedient  
> that he should be diligent, that thereby he might win the prize;  
> therefore, all things must be done in order.  

*after*

> And see that all these things are done in wisdom and order;  
> for it is not requisite  
> that a man should run faster than he has strength.  
> And again, it is expedient  
> that he should be diligent,  « `(shortened)`  
> that thereby he might win the prize;  « `a21 purpose (structural split)`  
> therefore, all things must be done in order.  

### 4:29

*before*

> And finally, I cannot tell you all the things whereby ye may commit sin;  
> for there are divers ways and means, even so many that I cannot number them.  

*after*

> And finally, I cannot tell you all the things whereby ye may commit sin; for there are divers ways and means,  « `a22 for-clause joined`  
> even so many that I cannot number them.  « `a2 even`  

### 4:30 📌

*before*

> But this much I can tell you, that if ye do not watch yourselves, and your thoughts, and your words, and your deeds, and observe the commandments of God, and continue in the faith of what ye have heard concerning the coming of our Lord, even unto the end of your lives, ye must perish. And now, O man, remember, and perish not.  

*after*

> But this much I can tell you, that if ye do not watch yourselves, and your thoughts, and your words, and your deeds, and observe the commandments of God, and continue in the faith of what ye have heard concerning the coming of our Lord,  « `(shortened)`  
> even unto the end of your lives,  « `a2 even`  
> ye must perish. And now, O man, remember, and perish not.  « `a18 main thought resumes`  

### 5:2

*before*

> And they all cried with one voice, saying: Yea,  
> we believe all the words which thou hast spoken unto us;  
> and also, we know of their surety and truth, because of the Spirit of the Lord Omnipotent, which has wrought a mighty change in us, or in our hearts, that we have no more disposition to do evil, but to do good continually.  

*after*

> And they all cried with one voice, saying:  « `(shortened)`  
> Yea, we believe all the words which thou hast spoken unto us;  « `G stranded word moved`  
> and also, we know of their surety and truth, because of the Spirit of the Lord Omnipotent, which has wrought a mighty change in us, or in our hearts, that we have no more disposition to do evil, but to do good continually.  

### 5:5

*before*

> And we are willing to enter into a covenant with our God to do his will, and to be obedient to his commandments in all things that he shall command us, all the remainder of our days, that we may not bring upon ourselves a never-ending torment, as has been spoken by the angel, that we may not drink out of the cup of the wrath of God.  

*after*

> And we are willing to enter into a covenant with our God to do his will, and to be obedient to his commandments in all things that he shall command us, all the remainder of our days, that we may not bring upon ourselves a never-ending torment, as has been spoken by the angel,  « `(shortened)`  
> that we may not drink out of the cup of the wrath of God.  « `a21 purpose (structural split)`  

### 5:14

*before*

> And again, doth a man take an ass which belongeth to his neighbor, and keep him?  
> I say unto you, Nay;  
> he will not even suffer that he shall feed among his flocks, but will drive him away, and cast him out.  
> I say unto you, that even so shall it be among you if ye know not the name by which ye are called.  

*after*

> And again, doth a man take an ass which belongeth to his neighbor, and keep him?  
> I say unto you, Nay; he will not even suffer that he shall feed among his flocks, but will drive him away, and cast him out.  « `a17 speaker's own words joined`  
> I say unto you, that even so shall it be among you if ye know not the name by which ye are called.  

### 5:15

*before*

> Therefore, I would that ye should be steadfast and immovable, always abounding in good works, that Christ, the Lord God Omnipotent, may seal you his, that you may be brought to heaven, that ye may have everlasting salvation and eternal life, through the wisdom, and power, and justice, and mercy of him who created all things, in heaven and in earth, who is God above all.  
> Amen.  

*after*

> Therefore, I would that ye should be steadfast and immovable, always abounding in good works,  « `(shortened)`  
> that Christ, the Lord God Omnipotent, may seal you his,  « `a21 purpose (structural split)`  
> that you may be brought to heaven,  « `a21 purpose (structural split)`  
> that ye may have everlasting salvation and eternal life, through the wisdom, and power, and justice, and mercy of him who created all things, in heaven and in earth, who is God above all.  « `a21 purpose (structural split)`  
> Amen.  

### 7:8

*before*

> And it came to pass when they had been in prison two days they were again brought before the king,  
> and their bands were loosed;  
> and they stood before the king,  
> and were permitted,  
> or rather commanded, that they should answer the questions which he should ask them.  

*after*

> And it came to pass when they had been in prison two days they were again brought before the king,  
> and their bands were loosed;  
> and they stood before the king,  
> and were permitted,  
> or rather commanded,  « `(shortened)`  
> that they should answer the questions which he should ask them.  « `a18 main thought resumes`  

### 7:12 📌

*before*

> And now, when Ammon saw that he was permitted to speak, he went forth and bowed himself before the king;  
> and rising again he said: O king, I am very thankful before God this day that I am yet alive, and am permitted to speak;  
> and I will endeavor to speak with boldness;  

*after*

> And now, when Ammon saw that he was permitted to speak, he went forth and bowed himself before the king;  
> and rising again he said:  « `(shortened)`  
> O king, I am very thankful before God this day that I am yet alive, and am permitted to speak;  « `a17 quotation starts its own line`  
> and I will endeavor to speak with boldness;  

### 7:15

*before*

> For behold, we are in bondage to the Lamanites, and are taxed with a tax which is grievous to be borne.  
> And now, behold, our brethren will deliver us out of our bondage, or out of the hands of the Lamanites,  
> and we will be their slaves;  
> for it is better that we be slaves to the Nephites than to pay tribute to the king of the Lamanites.  

*after*

> For behold, we are in bondage to the Lamanites, and are taxed with a tax which is grievous to be borne.  
> And now, behold, our brethren will deliver us out of our bondage, or out of the hands of the Lamanites,  
> and we will be their slaves; for it is better that we be slaves to the Nephites than to pay tribute to the king of the Lamanites.  « `a22 for-clause joined`  

### 7:16

*before*

> And now, king Limhi commanded his guards that they should no more bind Ammon nor his brethren, but caused that they should go to the hill which was north of Shilom, and bring their brethren into the city, that thereby they might eat, and drink, and rest themselves from the labors of their journey;  
> for they had suffered many things;  
> they had suffered hunger, thirst, and fatigue.  

*after*

> And now, king Limhi commanded his guards that they should no more bind Ammon nor his brethren, but caused that they should go to the hill which was north of Shilom, and bring their brethren into the city, that thereby they might eat, and drink, and rest themselves from the labors of their journey; for they had suffered many things;  « `a22 for-clause joined`  
> they had suffered hunger, thirst, and fatigue.  

### 7:17

*before*

> And now, it came to pass on the morrow that king Limhi sent a proclamation among all his people, that thereby they might gather themselves together to the temple, to hear the words which he should speak unto them.  

*after*

> And now, it came to pass on the morrow that king Limhi sent a proclamation among all his people,  « `(shortened)`  
> that thereby they might gather themselves together to the temple, to hear the words which he should speak unto them.  « `a21 purpose (structural split)`  

### 7:18 📌

*before*

> And it came to pass that when they had gathered themselves together that he spake unto them in this wise, saying: O ye, my people, lift up your heads and be comforted;  
> for behold, the time is at hand, or is not far distant, when we shall no longer be in subjection to our enemies, notwithstanding our many strugglings, which have been in vain;  
> yet I trust there remaineth an effectual struggle to be made.  

*after*

> And it came to pass that when they had gathered themselves together that he spake unto them in this wise, saying:  « `(shortened)`  
> O ye, my people, lift up your heads and be comforted;  « `a17 quotation starts its own line`  
> for behold, the time is at hand, or is not far distant, when we shall no longer be in subjection to our enemies, notwithstanding our many strugglings, which have been in vain;  
> yet I trust there remaineth an effectual struggle to be made.  

### 7:21

*before*

> And ye all are witnesses this day,  
> that Zeniff, who was made king over this people, he being over-zealous to inherit the land of his fathers, therefore being deceived by the cunning and craftiness of king Laman, who having entered into a treaty with king Zeniff, and having yielded up into his hands the possessions of a part of the land, or even the city of Lehi-Nephi, and the city of Shilom; and the land round about --  

*after*

> And ye all are witnesses this day,  
> that Zeniff, who was made king over this people, he being over-zealous to inherit the land of his fathers, therefore being deceived by the cunning and craftiness of king Laman, who having entered into a treaty with king Zeniff, and having yielded up into his hands the possessions of a part of the land,  « `(shortened)`  
> or even the city of Lehi-Nephi, and the city of Shilom; and the land round about --  « `knock-on (a neighbouring split moved this break)`  

### 7:25

*before*

> For if this people had not fallen into transgression the Lord would not have suffered that this great evil should come upon them.  
> But behold, they would not hearken unto his words;  
> but there arose contentions among them, even so much that they did shed blood among themselves.  

*after*

> For if this people had not fallen into transgression  « `(shortened)`  
> the Lord would not have suffered that this great evil should come upon them.  « `a12 main clause after if`  
> But behold, they would not hearken unto his words;  
> but there arose contentions among them,  « `(shortened)`  
> even so much that they did shed blood among themselves.  « `a2 even`  

### 7:26

*before*

> And a prophet of the Lord have they slain; yea, a chosen man of God, who told them of their wickedness and abominations, and prophesied of many things which are to come, yea, even the coming of Christ.  

*after*

> And a prophet of the Lord have they slain;  « `(shortened)`  
> yea, a chosen man of God, who told them of their wickedness and abominations,  « `a1 yea`  
> and prophesied of many things which are to come,  « `a18 main thought resumes`  
> yea, even the coming of Christ.  « `a1 yea`  

### 7:33

*before*

> But if ye will turn to the Lord with full purpose of heart, and put your trust in him, and serve him with all diligence of mind, if ye do this, he will, according to his own will and pleasure, deliver you out of bondage.  

*after*

> But if ye will turn to the Lord with full purpose of heart, and put your trust in him, and serve him with all diligence of mind,  « `(shortened)`  
> if ye do this,  « `a12 if-clause`  
> he will, according to his own will and pleasure, deliver you out of bondage.  « `a12 main clause after if`  

### 8:5

*before*

> And it came to pass that he caused that the plates which contained the record of his people from the time that they left the land of Zarahemla, should be brought before Ammon, that he might read them.  

*after*

> And it came to pass that he caused that the plates which contained the record of his people from the time that they left the land of Zarahemla, should be brought before Ammon,  « `(shortened)`  
> that he might read them.  « `a21 purpose (structural split)`  

### 8:7 📌

*before*

> And the king said unto him:  
> Being grieved for the afflictions of my people, I caused that forty  
> and three of my people should take a journey into the wilderness, that thereby they might find the land of Zarahemla, that we might appeal unto our brethren to deliver us out of bondage.  

*after*

> And the king said unto him:  
> Being grieved for the afflictions of my people, I caused that forty  
> and three of my people should take a journey into the wilderness, that thereby they might find the land of Zarahemla,  « `(shortened)`  
> that we might appeal unto our brethren to deliver us out of bondage.  « `a21 purpose (structural split)`  

### 8:11 📌

*before*

> And again, they have brought swords,  
> the hilts thereof have perished,  
> and the blades thereof were cankered with rust;  
> and there is no one in the land that is able to interpret the language or the engravings that are on the plates.  
> Therefore I said unto thee: Canst thou translate?  

*after*

> And again, they have brought swords,  
> the hilts thereof have perished,  
> and the blades thereof were cankered with rust;  
> and there is no one in the land that is able to interpret the language or the engravings that are on the plates.  
> Therefore I said unto thee:  « `(shortened)`  
> Canst thou translate?  « `a17 quotation starts its own line`  

### 8:20 📌

*before*

> O how marvelous are the works of the Lord,  
> and how long doth he suffer with his people; yea, and how blind and impenetrable are the understandings of the children of men;  
> for they will not seek wisdom,  
> neither do they desire that she should rule over them!  

*after*

> O how marvelous are the works of the Lord,  
> and how long doth he suffer with his people;  « `(shortened)`  
> yea, and how blind and impenetrable are the understandings of the children of men; for they will not seek wisdom,  « `a1 yea`  
> neither do they desire that she should rule over them!  

### 9:2 📌

*before*

> Therefore, I contended with my brethren in the wilderness, for I would that our ruler should make a treaty with them;  
> but he  
> being an austere and a blood-thirsty man  
> commanded that I should be slain;  
> but I was rescued by the shedding of much blood;  
> for father fought against father, and brother against brother, until the greater number of our army was destroyed in the wilderness;  
> and we returned, those of us that were spared, to the land of Zarahemla, to relate that tale to their wives and their children.  

*after*

> Therefore, I contended with my brethren in the wilderness, for I would that our ruler should make a treaty with them;  
> but he  
> being an austere and a blood-thirsty man  
> commanded that I should be slain;  
> but I was rescued by the shedding of much blood; for father fought against father, and brother against brother, until the greater number of our army was destroyed in the wilderness;  « `a22 for-clause joined`  
> and we returned, those of us that were spared, to the land of Zarahemla, to relate that tale to their wives and their children.  

### 9:3

*before*

> And yet, I being over-zealous to inherit the land of our fathers,  
> collected as many as were desirous to go up to possess the land, and started again on our journey into the wilderness to go up to the land;  
> but we were smitten with famine and sore afflictions;  
> for we were slow to remember the Lord our God.  

*after*

> And yet, I being over-zealous to inherit the land of our fathers,  
> collected as many as were desirous to go up to possess the land, and started again on our journey into the wilderness to go up to the land;  
> but we were smitten with famine and sore afflictions; for we were slow to remember the Lord our God.  « `a22 for-clause joined`  

### 9:8

*before*

> And we began to build buildings, and to repair the walls of the city, yea, even the walls of the city of Lehi-Nephi, and the city of Shilom.  

*after*

> And we began to build buildings, and to repair the walls of the city,  « `(shortened)`  
> yea, even the walls of the city of Lehi-Nephi, and the city of Shilom.  « `a1 yea`  

### 9:9

*before*

> And we began to till the ground, yea, even with all manner of seeds, with seeds of corn, and of wheat, and of barley, and with neas, and with sheum, and with seeds of all manner of fruits;  
> and we did begin to multiply and prosper in the land.  

*after*

> And we began to till the ground,  « `(shortened)`  
> yea, even with all manner of seeds, with seeds of corn, and of wheat, and of barley, and with neas, and with sheum, and with seeds of all manner of fruits;  « `a1 yea`  
> and we did begin to multiply and prosper in the land.  

### 10:1

*before*

> And it came to pass that we again began to establish the kingdom and we again began to possess the land in peace.  
> And I caused that there should be weapons of war made of every kind, that thereby I might have weapons for my people against the time the Lamanites should come up again to war against my people.  

*after*

> And it came to pass that we again began to establish the kingdom and we again began to possess the land in peace.  
> And I caused that there should be weapons of war made of every kind,  « `(shortened)`  
> that thereby I might have weapons for my people against the time the Lamanites should come up again to war against my people.  « `a21 purpose (structural split)`  

### 10:3

*before*

> And it came to pass that we did inherit the land of our fathers for many years, yea, for the space of twenty and two years.  

*after*

> And it came to pass that we did inherit the land of our fathers for many years,  « `(shortened)`  
> yea, for the space of twenty and two years.  « `a1 yea`  

### 10:5 📌

*before*

> And I did cause that the women should spin, and toil, and work, and work all manner of fine linen, yea, and cloth of every kind, that we might clothe our nakedness;  
> and thus we did prosper in the land  
> --thus we did have continual peace in the land for the space of twenty and two years.  

*after*

> And I did cause that the women should spin, and toil, and work, and work all manner of fine linen,  « `(shortened)`  
> yea, and cloth of every kind,  « `a1 yea`  
> that we might clothe our nakedness;  « `a18 main thought resumes`  
> and thus we did prosper in the land  
> --thus we did have continual peace in the land for the space of twenty and two years.  

### 10:13

*before*

> And again, that they were wronged while in the land of their first inheritance, after they had crossed the sea, and all this because that Nephi was more faithful in keeping the commandments of the Lord  
> --therefore he was favored of the Lord,  
> for the Lord heard his prayers and answered them,  
> and he took the lead of their journey in the wilderness.  

*after*

> And again, that they were wronged while in the land of their first inheritance, after they had crossed the sea, and all this  « `(shortened)`  
> because that Nephi was more faithful in keeping the commandments of the Lord  « `a21 reason (structural split)`  
> --therefore he was favored of the Lord,  
> for the Lord heard his prayers and answered them,  
> and he took the lead of their journey in the wilderness.  

### 10:14

*before*

> And his brethren were wroth with him because they understood not the dealings of the Lord;  
> they were also wroth with him upon the waters because they hardened their hearts against the Lord.  

*after*

> And his brethren were wroth with him  « `(shortened)`  
> because they understood not the dealings of the Lord;  « `a21 reason (structural split)`  
> they were also wroth with him upon the waters  « `(shortened)`  
> because they hardened their hearts against the Lord.  « `a21 reason (structural split)`  

### 10:15

*before*

> And again, they were wroth with him when they had arrived in the promised land, because they said that he had taken the ruling of the people out of their hands;  
> and they sought to kill him.  

*after*

> And again, they were wroth with him when they had arrived in the promised land,  « `(shortened)`  
> because they said that he had taken the ruling of the people out of their hands;  « `a21 reason (structural split)`  
> and they sought to kill him.  

### 10:16

*before*

> And again, they were wroth with him because he departed into the wilderness as the Lord had commanded him, and took the records which were engraven on the plates of brass,  
> for they said that he robbed them.  

*after*

> And again, they were wroth with him  « `(shortened)`  
> because he departed into the wilderness as the Lord had commanded him, and took the records which were engraven on the plates of brass,  « `a21 reason (structural split)`  
> for they said that he robbed them.  

### 10:18

*before*

> For this very cause has king Laman, by his cunning, and lying craftiness, and his fair promises, deceived me, that I have brought this my people up into this land, that they may destroy them;  
> yea, and we have suffered these many years in the land.  

*after*

> For this very cause has king Laman, by his cunning, and lying craftiness, and his fair promises, deceived me, that I have brought this my people up into this land,  « `(shortened)`  
> that they may destroy them;  « `a21 purpose (structural split)`  
> yea, and we have suffered these many years in the land.  

### 10:20

*before*

> And it came to pass that we did drive them again out of our land; and we slew them with a great slaughter, even so many that we did not number them.  

*after*

> And it came to pass that we did drive them again out of our land; and we slew them with a great slaughter,  « `(shortened)`  
> even so many that we did not number them.  « `a2 even`  

### 11:7

*before*

> Yea, and they also became idolatrous, because they were deceived by the vain and flattering words of the king and priests;  
> for they did speak flattering things unto them.  

*after*

> Yea, and they also became idolatrous,  « `(shortened)`  
> because they were deceived by the vain and flattering words of the king and priests;  « `a18 main thought resumes`  
> for they did speak flattering things unto them.  

### 11:12 📌

*before*

> And it came to pass that he built a tower near the temple; yea, a very high tower, even so high that he could stand upon the top thereof and overlook the land of Shilom, and also the land of Shemlon, which was possessed by the Lamanites; and he could even look over all the land round about.  

*after*

> And it came to pass that he built a tower near the temple;  « `(shortened)`  
> yea, a very high tower,  « `a1 yea`  
> even so high that he could stand upon the top thereof and overlook the land of Shilom, and also the land of Shemlon, which was possessed by the Lamanites;  « `a2 even`  
> and he could even look over all the land round about.  « `a18 main thought resumes`  

### 11:20

*before*

> And it came to pass that there was a man among them whose name was Abinadi; and he went forth among them, and began to prophesy, saying:  
> Behold, thus saith the Lord,  
> and thus hath he commanded me, saying, Go forth, and say unto this people, thus saith the Lord--Wo be unto this people,  
> for I have seen their abominations, and their wickedness, and their whoredoms;  
> and except they repent I will visit them in mine anger.  

*after*

> And it came to pass that there was a man among them whose name was Abinadi; and he went forth among them, and began to prophesy, saying:  
> Behold, thus saith the Lord,  
> and thus hath he commanded me, saying, Go forth, and say unto this people, thus saith the Lord--  « `(shortened)`  
> Wo be unto this people, for I have seen their abominations, and their wickedness, and their whoredoms;  « `a4 wo`  
> and except they repent I will visit them in mine anger.  

### 11:21 📌

*before*

> And except they repent and turn to the Lord their God, behold, I will deliver them into the hands of their enemies; yea,  
> and they shall be brought into bondage;  
> and they shall be afflicted by the hand of their enemies.  

*after*

> And except they repent and turn to the Lord their God, behold, I will deliver them into the hands of their enemies;  « `(shortened)`  
> yea, and they shall be brought into bondage;  « `G stranded word moved`  
> and they shall be afflicted by the hand of their enemies.  

### 12:2 📌

*before*

> Yea, wo be unto this generation!  
> And the Lord said unto me:  
> Stretch forth thy hand  
> and prophesy, saying:  
> Thus saith  
> the Lord,  
> it shall come to pass that this generation, because of their iniquities, shall be brought into bondage, and shall be smitten on the cheek;  
> yea, and shall be driven by men, and shall be slain;  
> and the vultures of the air, and the dogs, yea, and the wild beasts, shall devour their flesh.  

*after*

> Yea, wo be unto this generation!  
> And the Lord said unto me:  
> Stretch forth thy hand  
> and prophesy, saying:  
> Thus saith  
> the Lord,  
> it shall come to pass that this generation, because of their iniquities, shall be brought into bondage, and shall be smitten on the cheek;  
> yea, and shall be driven by men, and shall be slain;  
> and the vultures of the air, and the dogs,  « `(shortened)`  
> yea, and the wild beasts, shall devour their flesh.  « `a1 yea`  

### 12:4

*before*

> And it shall come to pass that I will smite this my people with sore afflictions, yea, with famine and with pestilence; and I will cause that they shall howl all the day long.  

*after*

> And it shall come to pass that I will smite this my people with sore afflictions,  « `(shortened)`  
> yea, with famine and with pestilence;  « `a1 yea`  
> and I will cause that they shall howl all the day long.  « `a18 main thought resumes`  

### 12:12

*before*

> And again, he saith  
> thou shalt be as the blossoms of a thistle, which, when it is fully ripe, if the wind bloweth, it is driven forth upon the face of the land.  
> And he pretendeth the Lord hath spoken it.  
> And he saith  
> all this shall come upon thee except thou repent, and this because of thine iniquities.  

*after*

> And again, he saith  
> thou shalt be as the blossoms of a thistle, which, when it is fully ripe,  « `(shortened)`  
> if the wind bloweth,  « `a12 if-clause`  
> it is driven forth upon the face of the land.  « `a12 main clause after if`  
> And he pretendeth the Lord hath spoken it.  
> And he saith  
> all this shall come upon thee except thou repent, and this because of thine iniquities.  

### 12:17

*before*

> And it came to pass that king Noah caused that Abinadi should be cast into prison; and he commanded that the priests should gather themselves together that he might hold a council with them what he should do with him.  

*after*

> And it came to pass that king Noah caused that Abinadi should be cast into prison; and he commanded that the priests should gather themselves together  « `(shortened)`  
> that he might hold a council with them what he should do with him.  « `a21 purpose (structural split)`  

### 12:18 📌

*before*

> And it came to pass that they said unto the king: Bring him hither that we may question him; and the king commanded that he should be brought before them.  

*after*

> And it came to pass that they said unto the king:  « `(shortened)`  
> Bring him hither that we may question him; and the king commanded that he should be brought before them.  « `a17 quotation starts its own line`  

### 12:19

*before*

> And they began to question him, that they might cross him, that thereby they might have wherewith to accuse him;  
> but he answered them boldly, and withstood all their questions, yea, to their astonishment;  
> for he did withstand them in all their questions, and did confound them in all their words.  

*after*

> And they began to question him, that they might cross him,  « `(shortened)`  
> that thereby they might have wherewith to accuse him;  « `a21 purpose (structural split)`  
> but he answered them boldly, and withstood all their questions,  « `(shortened)`  
> yea, to their astonishment;  « `a1 yea`  
> for he did withstand them in all their questions, and did confound them in all their words.  

### 12:22

*before*

> Thy watchmen shall lift up the voice;  
> with the voice together shall they sing;  
> for they shall see eye to eye when the Lord shall bring again Zion;  

*after*

> Thy watchmen shall lift up the voice;  
> with the voice together shall they sing; for they shall see eye to eye when the Lord shall bring again Zion;  « `a22 for-clause joined`  

### 12:26

*before*

> I say unto you,  
> wo be unto you for perverting the ways of the Lord!  
> For if ye understand these things ye have not taught them; therefore, ye have perverted the ways of the Lord.  

*after*

> I say unto you, wo be unto you for perverting the ways of the Lord!  « `a17 speaker's own words joined`  
> For if ye understand these things  « `(shortened)`  
> ye have not taught them;  « `a12 main clause after if`  
> therefore, ye have perverted the ways of the Lord.  « `knock-on (a neighbouring split moved this break)`  

### 12:29

*before*

> And again he said unto them:  
> If ye teach the law of Moses why do ye not keep it? Why do ye set your hearts upon riches?  
> Why do ye commit whoredoms and spend your strength with harlots,  
> yea, and cause this people to commit sin, that the Lord has cause to send me to prophesy against this people, yea, even a great evil against this people?  

*after*

> And again he said unto them:  
> If ye teach the law of Moses why do ye not keep it? Why do ye set your hearts upon riches?  
> Why do ye commit whoredoms and spend your strength with harlots,  
> yea, and cause this people to commit sin, that the Lord has cause to send me to prophesy against this people,  « `(shortened)`  
> yea, even a great evil against this people?  « `a1 yea`  

### 12:30

*before*

> Know ye not that I speak the truth? Yea,  
> ye know that I speak the truth;  
> and you ought to tremble before God.  

*after*

> Know ye not that I speak the truth? Yea, ye know that I speak the truth;  « `a17 speaker's own words joined`  
> and you ought to tremble before God.  

### 13:3

*before*

> Touch me not,  
> for God shall smite you if ye lay your hands upon me,  
> for I have not delivered the message which the Lord sent me to deliver;  
> neither have I told you that which ye requested that I should tell;  
> therefore, God will not suffer that I shall be destroyed at this time.  

*after*

> Touch me not, for God shall smite you if ye lay your hands upon me, for I have not delivered the message which the Lord sent me to deliver;  « `a22 for-clause joined`  
> neither have I told you that which ye requested that I should tell;  
> therefore, God will not suffer that I shall be destroyed at this time.  

### 13:7

*before*

> Ye see that ye have not power to slay me,  
> therefore I finish my message.  
> Yea, and I perceive that it cuts you to your hearts because I tell you the truth concerning your iniquities.  

*after*

> Ye see that ye have not power to slay me,  
> therefore I finish my message.  
> Yea, and I perceive that it cuts you to your hearts  « `(shortened)`  
> because I tell you the truth concerning your iniquities.  « `a18 main thought resumes`  

### 13:11

*before*

> And now I read unto you the remainder of the commandments of God,  
> for I perceive that they are not written in your hearts;  
> I perceive that ye have studied and taught iniquity the most part of your lives.  

*after*

> And now I read unto you the remainder of the commandments of God, for I perceive that they are not written in your hearts;  « `a22 for-clause joined`  
> I perceive that ye have studied and taught iniquity the most part of your lives.  

### 13:13

*before*

> And again:  
> Thou shalt not bow down thyself unto them, nor serve them;  
> for I the Lord thy God am a jealous God, visiting the iniquities of the fathers upon the children, unto the third and fourth generations of them that hate me;  

*after*

> And again:  
> Thou shalt not bow down thyself unto them, nor serve them; for I the Lord thy God am a jealous God, visiting the iniquities of the fathers upon the children, unto the third and fourth generations of them that hate me;  « `a22 for-clause joined`  

### 13:15

*before*

> Thou shalt not take the name of the Lord thy God in vain;  
> for the Lord will not hold him guiltless  
> that taketh his name in vain.  

*after*

> Thou shalt not take the name of the Lord thy God in vain; for the Lord will not hold him guiltless  « `a22 for-clause joined`  
> that taketh his name in vain.  

### 13:29

*before*

> And now I say unto you that it was expedient that there should be a law given to the children of Israel, yea, even a very strict law;  
> for they were a stiffnecked people, quick to do iniquity, and slow to remember the Lord their God;  

*after*

> And now I say unto you that it was expedient that there should be a law given to the children of Israel,  « `(shortened)`  
> yea, even a very strict law;  « `a1 yea`  
> for they were a stiffnecked people, quick to do iniquity, and slow to remember the Lord their God;  

### 13:30

*before*

> Therefore there was a law given them, yea, a law of performances and of ordinances, a law which they were to observe strictly from day to day, to keep them in remembrance of God and their duty towards him.  

*after*

> Therefore there was a law given them,  « `(shortened)`  
> yea, a law of performances and of ordinances,  « `a1 yea`  
> a law which they were to observe strictly from day to day, to keep them in remembrance of God and their duty towards him.  « `a18 main thought resumes`  

### 13:32

*before*

> And now, did they understand the law?  
> I say unto you, Nay,  
> they did not all understand the law; and this because of the hardness of their hearts;  
> for they understood not that there could not any man be saved except it were through the redemption of God.  

*after*

> And now, did they understand the law?  
> I say unto you, Nay, they did not all understand the law; and this because of the hardness of their hearts; for they understood not that there could not any man be saved except it were through the redemption of God.  « `a17 speaker's own words joined`  

### 14:11

*before*

> He shall see the travail of his soul, and shall be satisfied;  
> by his knowledge shall my righteous servant justify many;  
> for he shall bear their iniquities.  

*after*

> He shall see the travail of his soul, and shall be satisfied;  
> by his knowledge shall my righteous servant justify many; for he shall bear their iniquities.  « `a22 for-clause joined`  

### 15:1 📌

*before*

> And now Abinadi said unto them: I would that ye should understand that God himself shall come down among the children of men, and shall redeem his people.  

*after*

> And now Abinadi said unto them:  « `(shortened)`  
> I would that ye should understand that God himself shall come down among the children of men, and shall redeem his people.  « `a17 quotation starts its own line`  

### 15:4

*before*

> And they are one God, yea, the very Eternal Father of heaven and of earth.  

*after*

> And they are one God,  « `(shortened)`  
> yea, the very Eternal Father of heaven and of earth.  « `a1 yea`  

### 15:7

*before*

> Yea, even so he shall be led, crucified, and slain,  
> the flesh becoming subject even unto death, the will of the Son being swallowed up in the will of the Father.  

*after*

> Yea, even so he shall be led, crucified, and slain,  
> the flesh becoming subject  « `(shortened)`  
> even unto death,  « `a2 even`  
> the will of the Son being swallowed up in the will of the Father.  « `a18 main thought resumes`  

### 15:10

*before*

> And now I say unto you,  
> who shall declare his generation?  
> Behold, I say unto you, that when his soul has been made an offering for sin he shall see his seed.  
> And now what say ye?  
> And who shall be his seed?  

*after*

> And now I say unto you, who shall declare his generation?  « `a17 speaker's own words joined`  
> Behold, I say unto you, that when his soul has been made an offering for sin he shall see his seed.  
> And now what say ye?  
> And who shall be his seed?  

### 15:11

*before*

> Behold I say unto you, that whosoever has heard the words of the prophets, yea, all the holy prophets who have prophesied concerning the coming of the Lord  
> --I say unto you, that all those who have hearkened unto their words, and believed that the Lord would redeem his people, and have looked forward to that day for a remission of their sins,  
> I say unto you, that these are his seed,  
> or they are the heirs of the kingdom of God.  

*after*

> Behold I say unto you, that whosoever has heard the words of the prophets,  « `(shortened)`  
> yea, all the holy prophets who have prophesied concerning the coming of the Lord  « `a1 yea`  
> --I say unto you, that all those who have hearkened unto their words, and believed that the Lord would redeem his people, and have looked forward to that day for a remission of their sins,  
> I say unto you, that these are his seed,  
> or they are the heirs of the kingdom of God.  

### 15:14 📌

*before*

> And these are they who have published peace, who have brought good tidings of good, who have published salvation; and said unto Zion: Thy God reigneth!  

*after*

> And these are they who have published peace, who have brought good tidings of good, who have published salvation; and said unto Zion:  « `(shortened)`  
> Thy God reigneth!  « `a17 quotation starts its own line`  

### 15:17

*before*

> And again, how beautiful upon the mountains are the feet of those who shall hereafter publish peace, yea, from this time henceforth and forever!  

*after*

> And again, how beautiful upon the mountains are the feet of those who shall hereafter publish peace,  « `(shortened)`  
> yea, from this time henceforth and forever!  « `a1 yea`  

### 15:18

*before*

> And behold, I say unto you, this is not all. For  
> O how beautiful upon the mountains are the feet of him that bringeth good tidings, that is the founder of peace, yea, even the Lord, who has redeemed his people; yea, him who has granted salvation unto his people;  

*after*

> And behold, I say unto you, this is not all.  « `(shortened)`  
> For O how beautiful upon the mountains are the feet of him that bringeth good tidings, that is the founder of peace,  « `G stranded word moved`  
> yea, even the Lord, who has redeemed his people;  « `a1 yea`  
> yea, him who has granted salvation unto his people;  « `a1 yea`  

### 15:19 📌

*before*

> For were it not for the redemption which he hath made for his people, which was prepared from the foundation of the world,  
> I say unto you,  
> were it not for this,  
> all mankind must have perished.  

*after*

> For were it not for the redemption which he hath made for his people, which was prepared from the foundation of the world,  
> I say unto you, were it not for this,  « `a17 speaker's own words joined`  
> all mankind must have perished.  

### 15:21 📌

*before*

> And there cometh a resurrection, even a first resurrection; yea, even a resurrection of those that have been,  
> and who are, and who shall be, even until the resurrection of Christ  
> --for so shall he be called.  

*after*

> And there cometh a resurrection, even a first resurrection;  « `(shortened)`  
> yea, even a resurrection of those that have been,  « `a1 yea`  
> and who are, and who shall be, even until the resurrection of Christ--for so shall he be called.  « `a22 for-clause joined`  

### 15:26 📌

*before*

> But behold, and fear, and tremble before God,  
> for ye ought to tremble;  
> for the Lord redeemeth none such that rebel against him and die in their sins; yea, even all those that have perished in their sins ever since the world began, that have wilfully rebelled against God, that have known the commandments of God,  
> and would not keep them;  
> these are they that have no part in the first resurrection.  

*after*

> But behold, and fear, and tremble before God,  
> for ye ought to tremble;  
> for the Lord redeemeth none such that rebel against him and die in their sins;  « `(shortened)`  
> yea, even all those that have perished in their sins ever since the world began, that have wilfully rebelled against God, that have known the commandments of God, and would not keep them;  « `a1 yea`  
> these are they that have no part in the first resurrection.  

### 15:27

*before*

> Therefore ought ye not to tremble? For  
> salvation cometh to none such; for the Lord hath redeemed none such;  
> yea, neither can the Lord redeem such;  
> for he cannot deny himself;  
> for he cannot deny justice when it has its claim.  

*after*

> Therefore ought ye not to tremble?  « `(shortened)`  
> For salvation cometh to none such; for the Lord hath redeemed none such;  « `G stranded word moved`  
> yea, neither can the Lord redeem such; for he cannot deny himself; for he cannot deny justice when it has its claim.  « `a22 for-clause joined`  

### 15:29

*before*

> Yea, Lord, thy watchmen shall lift up their voice;  
> with the voice together shall they sing;  
> for they shall see eye to eye, when the Lord shall bring again Zion.  

*after*

> Yea, Lord, thy watchmen shall lift up their voice;  
> with the voice together shall they sing; for they shall see eye to eye, when the Lord shall bring again Zion.  « `a22 for-clause joined`  

### 16:3

*before*

> For they are carnal and devilish,  
> and the devil has power over them; yea, even that old serpent that did beguile our first parents, which was the cause of their fall; which was the cause of all mankind becoming carnal, sensual, devilish, knowing evil from good, subjecting themselves to the devil.  

*after*

> For they are carnal and devilish,  
> and the devil has power over them;  « `(shortened)`  
> yea, even that old serpent that did beguile our first parents, which was the cause of their fall; which was the cause of all mankind becoming carnal, sensual, devilish, knowing evil from good, subjecting themselves to the devil.  « `a1 yea`  

### 16:6

*before*

> And now if Christ had not come into the world, speaking of things to come as though they had already come, there could have been no redemption.  

*after*

> And now if Christ had not come into the world, speaking of things to come as though they had already come,  « `(shortened)`  
> there could have been no redemption.  « `a12 main clause after if`  

### 16:7

*before*

> And if Christ had not risen from the dead, or have broken the bands of death  
> that the grave should have no victory,  
> and that death should have no sting, there could have been no resurrection.  

*after*

> And if Christ had not risen from the dead, or have broken the bands of death  
> that the grave should have no victory,  
> and that death should have no sting,  « `(shortened)`  
> there could have been no resurrection.  « `knock-on (a neighbouring split moved this break)`  

### 16:9 📌

*before*

> He is the light and the life of the world;  
> yea, a light that is endless, that can never be darkened; yea, and also a life which is endless, that there can be no more death.  

*after*

> He is the light and the life of the world;  
> yea, a light that is endless, that can never be darkened;  « `(shortened)`  
> yea, and also a life which is endless, that there can be no more death.  « `a1 yea`  

### 16:12

*before*

> Having gone according to their own carnal wills and desires; having never called upon the Lord while the arms of mercy were extended towards them;  
> for the arms of mercy were extended towards them,  
> and they would not;  
> they being warned of their iniquities  
> and yet they would not depart from them;  
> and they were commanded to repent  
> and yet they would not repent.  

*after*

> Having gone according to their own carnal wills and desires; having never called upon the Lord while the arms of mercy were extended towards them; for the arms of mercy were extended towards them,  « `a22 for-clause joined`  
> and they would not;  
> they being warned of their iniquities  
> and yet they would not depart from them;  
> and they were commanded to repent  
> and yet they would not repent.  

### 17:9

*before*

> Now Abinadi said unto him:  
> I say unto you,  
> I will not recall the words which I have spoken unto you concerning this people,  
> for they are true;  
> and that ye may know of their surety I have suffered myself that I have fallen into your hands.  

*after*

> Now Abinadi said unto him:  
> I say unto you, I will not recall the words which I have spoken unto you concerning this people, for they are true;  « `a17 speaker's own words joined`  
> and that ye may know of their surety I have suffered myself that I have fallen into your hands.  

### 17:10

*before*

> Yea, and I will suffer even until death,  
> and I will not recall my words,  
> and they shall stand as a testimony against you.  
> And if ye slay me ye will shed innocent blood,  
> and this shall also stand as a testimony against you at the last day.  

*after*

> Yea, and I will suffer even until death,  
> and I will not recall my words,  
> and they shall stand as a testimony against you.  
> And if ye slay me  « `(shortened)`  
> ye will shed innocent blood,  « `a12 main clause after if`  
> and this shall also stand as a testimony against you at the last day.  

### 17:13

*before*

> And it came to pass that they took him and bound him, and scourged his skin with faggots, yea, even unto death.  

*after*

> And it came to pass that they took him and bound him, and scourged his skin with faggots,  « `(shortened)`  
> yea, even unto death.  « `a1 yea`  

### 18:8 📌

*before*

> And it came to pass that he said unto them: Behold, here are the waters of Mormon  
> (for thus were they called)  
> and now, as ye are desirous to come into the fold of God, and to be called his people, and are willing to bear one another's burdens,  
> that they may be light;  

*after*

> And it came to pass that he said unto them:  « `(shortened)`  
> Behold, here are the waters of Mormon (for thus were they called)  « `a17 quotation starts its own line`  
> and now, as ye are desirous to come into the fold of God, and to be called his people, and are willing to bear one another's burdens,  
> that they may be light;  

### 18:9 📌

*before*

> Yea, and are willing to mourn with those that mourn; yea, and comfort those that stand in need of comfort, and to stand as witnesses of God at all times and in all things, and in all places that ye may be in, even until death,  
> that ye may be redeemed of God, and be numbered with those of the first resurrection,  
> that ye may have eternal life--  

*after*

> Yea, and are willing to mourn with those that mourn;  « `(shortened)`  
> yea, and comfort those that stand in need of comfort, and to stand as witnesses of God at all times and in all things, and in all places that ye may be in, even until death,  « `a1 yea`  
> that ye may be redeemed of God, and be numbered with those of the first resurrection,  
> that ye may have eternal life --  « `(shortened)`  

### 18:10

*before*

> Now I say unto you, if this be the desire of your hearts, what have you against being baptized in the name of the Lord, as a witness before him  
> that ye have entered into a covenant with him,  
> that ye will serve him and keep his commandments, that he may pour out his Spirit more abundantly upon you?  

*after*

> Now I say unto you, if this be the desire of your hearts,  « `a17 speaker's own words joined`  
> what have you against being baptized in the name of the Lord, as a witness before him  « `knock-on (a neighbouring split moved this break)`  
> that ye have entered into a covenant with him,  
> that ye will serve him and keep his commandments,  « `(shortened)`  
> that he may pour out his Spirit more abundantly upon you?  « `a21 purpose (structural split)`  

### 18:18

*before*

> And it came to pass that Alma, having authority from God, ordained priests; even one priest to every fifty of their number did he ordain to preach unto them, and to teach them concerning the things pertaining to the kingdom of God.  

*after*

> And it came to pass that Alma, having authority from God, ordained priests;  « `(shortened)`  
> even one priest to every fifty of their number did he ordain to preach unto them, and to teach them concerning the things pertaining to the kingdom of God.  « `a2 even`  

### 18:26

*before*

> And the priests were not to depend upon the people for their support;  
> but for their labor they were to receive the grace of God, that they might wax strong in the Spirit, having the knowledge of God, that they might teach with power and authority from God.  

*after*

> And the priests were not to depend upon the people for their support;  
> but for their labor they were to receive the grace of God, that they might wax strong in the Spirit, having the knowledge of God,  « `(shortened)`  
> that they might teach with power and authority from God.  « `a21 purpose (structural split)`  

### 18:27

*before*

> And again Alma commanded that the people of the church should impart of their substance, every one according to that which he had;  
> if he have more abundantly he should impart more abundantly; and of him that had but little,  
> but little should be required; and to him that had not should be given.  

*after*

> And again Alma commanded that the people of the church should impart of their substance, every one according to that which he had;  
> if he have more abundantly  « `(shortened)`  
> he should impart more abundantly; and of him that had but little,  « `a12 main clause after if`  
> but little should be required; and to him that had not should be given.  

### 18:28 📌

*before*

> And thus they should impart of their substance of their own free will and good desires towards God, and to those priests that stood in need, yea, and to every needy, naked soul.  

*after*

> And thus they should impart of their substance of their own free will and good desires towards God, and to those priests that stood in need,  « `(shortened)`  
> yea, and to every needy, naked soul.  « `a1 yea`  

### 18:30

*before*

> And now it came to pass that all this was done in Mormon, yea, by the waters of Mormon, in the forest that was near the waters of Mormon; yea, the place of Mormon, the waters of Mormon, the forest of Mormon,  
> how beautiful are they to the eyes of them who there came to the knowledge of their Redeemer;  
> yea, and how blessed  
> are they, for they shall sing to his praise forever.  

*after*

> And now it came to pass that all this was done in Mormon,  « `(shortened)`  
> yea, by the waters of Mormon,  « `a1 yea`  
> in the forest that was near the waters of Mormon;  « `a18 main thought resumes`  
> yea, the place of Mormon, the waters of Mormon, the forest of Mormon,  « `a1 yea`  
> how beautiful are they to the eyes of them who there came to the knowledge of their Redeemer;  
> yea, and how blessed are they, for they shall sing to his praise forever.  « `a22 for-clause joined`  

### 19:7 📌

*before*

> And now the king cried out in the anguish of his soul,  
> saying: Gideon, spare me,  
> for the Lamanites are upon us,  
> and they will destroy us;  
> yea, they will destroy my people.  

*after*

> And now the king cried out in the anguish of his soul,  
> saying: Gideon, spare me, for the Lamanites are upon us,  « `a22 for-clause joined`  
> and they will destroy us;  
> yea, they will destroy my people.  

### 19:15

*before*

> Therefore the Lamanites did spare their lives, and took them captives and carried them back to the land of Nephi, and granted unto them that they might possess the land, under the conditions that they would deliver up king Noah into the hands of the Lamanites, and deliver up their property, even one half of all they possessed, one half of their gold, and their silver, and all their precious things,  
> and thus they should pay tribute to the king of the Lamanites from year to year.  

*after*

> Therefore the Lamanites did spare their lives, and took them captives and carried them back to the land of Nephi, and granted unto them that they might possess the land, under the conditions that they would deliver up king Noah into the hands of the Lamanites, and deliver up their property,  « `(shortened)`  
> even one half of all they possessed, one half of their gold, and their silver, and all their precious things,  « `a2 even`  
> and thus they should pay tribute to the king of the Lamanites from year to year.  

### 19:24

*before*

> And it came to pass that after they had ended the ceremony, that they returned to the land of Nephi, rejoicing, because their wives and their children were not slain; and they told Gideon what they had done to the king.  

*after*

> And it came to pass that after they had ended the ceremony, that they returned to the land of Nephi, rejoicing,  « `(shortened)`  
> because their wives and their children were not slain;  « `a21 reason (structural split)`  
> and they told Gideon what they had done to the king.  « `knock-on (a neighbouring split moved this break)`  

### 19:25

*before*

> And it came to pass that the king of the Lamanites made an oath unto them, that his people should not slay them.  

*after*

> And it came to pass that the king of the Lamanites made an oath unto them,  « `(shortened)`  
> that his people should not slay them.  « `a21 purpose (structural split)`  

### 19:26

*before*

> And also Limhi, being the son of the king, having the kingdom conferred upon him by the people, made oath unto the king of the Lamanites that his people should pay tribute unto him, even one half of all they possessed.  

*after*

> And also Limhi, being the son of the king, having the kingdom conferred upon him by the people, made oath unto the king of the Lamanites that his people should pay tribute unto him,  « `(shortened)`  
> even one half of all they possessed.  « `a2 even`  

### 19:28

*before*

> And the king of the Lamanites set guards round about the land, that he might keep the people of Limhi in the land, that they might not depart into the wilderness;  
> and he did support his guards out of the tribute which he did receive from the Nephites.  

*after*

> And the king of the Lamanites set guards round about the land, that he might keep the people of Limhi in the land,  « `(shortened)`  
> that they might not depart into the wilderness;  « `a21 purpose (structural split)`  
> and he did support his guards out of the tribute which he did receive from the Nephites.  

### 20:3

*before*

> And now the priests of king Noah, being ashamed to return to the city of Nephi, yea, and also fearing that the people would slay them,  
> therefore they durst not return to their wives and their children.  

*after*

> And now the priests of king Noah, being ashamed to return to the city of Nephi,  « `(shortened)`  
> yea, and also fearing that the people would slay them,  « `a1 yea`  
> therefore they durst not return to their wives and their children.  

### 20:5

*before*

> And when there were  
> but few of them gathered together to dance,  
> they came forth out of their secret places and took them and carried them into the wilderness; yea, twenty and four of the daughters of the Lamanites they carried into the wilderness.  

*after*

> And when there were  
> but few of them gathered together to dance,  
> they came forth out of their secret places and took them and carried them into the wilderness;  « `(shortened)`  
> yea, twenty and four of the daughters of the Lamanites they carried into the wilderness.  « `a1 yea`  

### 20:15

*before*

> And now the king said:  
> I have broken the oath because thy people did carry away the daughters of my people;  
> therefore, in my anger I did cause my people to come up to war against thy people.  

*after*

> And now the king said:  
> I have broken the oath  « `(shortened)`  
> because thy people did carry away the daughters of my people;  « `a21 reason (structural split)`  
> therefore, in my anger I did cause my people to come up to war against thy people.  

### 20:19

*before*

> And now, behold, and tell the king of these things, that he may tell his people that they may be pacified towards us;  
> for behold they are already preparing to come against us; and behold  
> also there are but few of us.  

*after*

> And now, behold, and tell the king of these things, that he may tell his people that they may be pacified towards us;  
> for behold they are already preparing to come against us;  « `(shortened)`  
> and behold also there are but few of us.  « `G stranded word moved`  

### 20:21

*before*

> For are not the words of Abinadi fulfilled, which he prophesied against us--and all this because we would not hearken unto the words of the Lord, and turn from our iniquities?  

*after*

> For are not the words of Abinadi fulfilled, which he prophesied against us--and all this  « `(shortened)`  
> because we would not hearken unto the words of the Lord, and turn from our iniquities?  « `a21 reason (structural split)`  

### 20:22

*before*

> And now let us pacify the king,  
> and we fulfil the oath which we have made unto him;  
> for it is better that we should be in bondage than that we should lose our lives;  
> therefore, let us put a stop to the shedding of so much blood.  

*after*

> And now let us pacify the king,  
> and we fulfil the oath which we have made unto him;  
> for it is better that we should be in bondage  « `(shortened)`  
> than that we should lose our lives;  « `knock-on (a neighbouring split moved this break)`  
> therefore, let us put a stop to the shedding of so much blood.  

### 21:10

*before*

> Now there were a great many widows in the land,  
> and they did cry mightily from day to day,  
> for a great fear of the Lamanites had come upon them.  

*after*

> Now there were a great many widows in the land,  
> and they did cry mightily from day to day, for a great fear of the Lamanites had come upon them.  « `a22 for-clause joined`  

### 21:12

*before*

> Yea, they went again even the third time, and suffered in the like manner;  
> and those that were not slain returned again to the city of Nephi.  

*after*

> Yea, they went again  « `(shortened)`  
> even the third time,  « `a2 even`  
> and suffered in the like manner;  « `a18 main thought resumes`  
> and those that were not slain returned again to the city of Nephi.  

### 21:13

*before*

> And they did humble themselves even to the dust, subjecting themselves to the yoke of bondage, submitting themselves to be smitten, and to be driven to and fro, and burdened, according to the desires of their enemies.  

*after*

> And they did humble themselves  « `(shortened)`  
> even to the dust,  « `a2 even`  
> subjecting themselves to the yoke of bondage, submitting themselves to be smitten, and to be driven to and fro, and burdened, according to the desires of their enemies.  « `a18 main thought resumes`  

### 21:14 📌

*before*

> And they did humble themselves even in the depths of humility;  
> and they did cry mightily to God; yea,  
> even all the day long did they cry unto their God that he would deliver them out of their afflictions.  

*after*

> And they did humble themselves  « `(shortened)`  
> even in the depths of humility;  « `a2 even`  
> and they did cry mightily to God;  « `(shortened)`  
> yea, even all the day long did they cry unto their God that he would deliver them out of their afflictions.  « `G stranded word moved`  

### 21:17

*before*

> Now there was a great number of women, more than there was of men;  
> therefore king Limhi commanded that every man should impart to the support of the widows and their children, that they might not perish with hunger; and this they did because of the greatness of their number that had been slain.  

*after*

> Now there was a great number of women, more than there was of men;  
> therefore king Limhi commanded that every man should impart to the support of the widows and their children,  « `(shortened)`  
> that they might not perish with hunger; and this they did because of the greatness of their number that had been slain.  « `a21 purpose (structural split)`  

### 21:26 📌

*before*

> Nevertheless, they did find a land which had been peopled; yea, a land which was covered with dry bones; yea, a land which had been peopled and which had been destroyed;  
> and they, having supposed it to be the land of Zarahemla, returned to the land of Nephi, having arrived in the borders of the land not many days before the coming of Ammon.  

*after*

> Nevertheless, they did find a land which had been peopled;  « `(shortened)`  
> yea, a land which was covered with dry bones;  « `a1 yea`  
> yea, a land which had been peopled and which had been destroyed;  « `a1 yea`  
> and they, having supposed it to be the land of Zarahemla, returned to the land of Nephi, having arrived in the borders of the land not many days before the coming of Ammon.  

### 21:27

*before*

> And they brought a record with them, even a record of the people whose bones they had found;  
> and it was engraven on plates of ore.  

*after*

> And they brought a record with them,  « `(shortened)`  
> even a record of the people whose bones they had found;  « `a2 even`  
> and it was engraven on plates of ore.  

### 21:31

*before*

> Yea, they did mourn for their departure,  
> for they knew not whither  
> they had fled.  
> Now they would have gladly joined with them,  
> for they themselves had entered into a covenant with God to serve him and keep his commandments.  

*after*

> Yea, they did mourn for their departure, for they knew not whither  « `a22 for-clause joined`  
> they had fled.  
> Now they would have gladly joined with them, for they themselves had entered into a covenant with God to serve him and keep his commandments.  « `a22 for-clause joined`  

### 22:3 📌

*before*

> Now it came to pass that Gideon went forth and stood before the king, and said unto him: Now O king, thou hast hitherto hearkened unto my words many times when we have been contending with our brethren, the Lamanites.  

*after*

> Now it came to pass that Gideon went forth and stood before the king, and said unto him:  « `(shortened)`  
> Now O king, thou hast hitherto hearkened unto my words many times when we have been contending with our brethren, the Lamanites.  « `a17 quotation starts its own line`  

### 23:4

*before*

> And they came to a land, yea, even a very beautiful and pleasant land, a land of pure water.  

*after*

> And they came to a land,  « `(shortened)`  
> yea, even a very beautiful and pleasant land, a land of pure water.  « `a1 yea`  

### 23:7

*before*

> But he said unto them:  
> Behold, it is not expedient that we should have a king; for thus saith the Lord:  
> Ye shall not esteem one flesh above another,  
> or one man shall not think himself above another;  
> therefore I say unto you  
> it is not expedient that ye should have a king.  

*after*

> But he said unto them:  
> Behold, it is not expedient that we should have a king; for thus saith the Lord:  
> Ye shall not esteem one flesh above another,  
> or one man shall not think himself above another;  
> therefore I say unto you it is not expedient that ye should have a king.  « `a17 speaker's own words joined`  

### 23:8

*before*

> Nevertheless, if it were possible that ye could always have just men to be your kings it would be well for you to have a king.  

*after*

> Nevertheless, if it were possible that ye could always have just men to be your kings  « `(shortened)`  
> it would be well for you to have a king.  « `a12 main clause after if`  

### 23:11

*before*

> Nevertheless, in this I do not glory,  
> for I am unworthy to glory of myself.  

*after*

> Nevertheless, in this I do not glory, for I am unworthy to glory of myself.  « `a22 for-clause joined`  

### 23:12

*before*

> And now I say unto you,  
> ye have been oppressed by king Noah,  
> and have been in bondage to him and his priests,  
> and have been brought into iniquity by them;  
> therefore ye were bound with the bands of iniquity.  

*after*

> And now I say unto you, ye have been oppressed by king Noah,  « `a17 speaker's own words joined`  
> and have been in bondage to him and his priests,  
> and have been brought into iniquity by them;  
> therefore ye were bound with the bands of iniquity.  

### 23:13

*before*

> And now as ye have been delivered by the power of God out of these bonds; yea, even out of the hands of king Noah and his people, and also from the bonds of iniquity, even so I desire that ye should stand fast in this liberty wherewith ye have been made free, and that ye trust no man to be a king over you.  

*after*

> And now as ye have been delivered by the power of God out of these bonds;  « `(shortened)`  
> yea, even out of the hands of king Noah and his people, and also from the bonds of iniquity,  « `a1 yea`  
> even so I desire that ye should stand fast in this liberty wherewith ye have been made free, and that ye trust no man to be a king over you.  « `a2 even`  

### 23:22

*before*

> Nevertheless--whosoever putteth his trust in him the same shall be lifted up at the last day. Yea, and thus it was with this people.  

*after*

> Nevertheless--whosoever putteth his trust in him the same shall be lifted up at the last day.  « `(shortened)`  
> Yea, and thus it was with this people.  « `a1 yea`  

### 23:23

*before*

> For behold, I will show unto you that they were brought into bondage,  
> and none could deliver them but the Lord their God, yea, even the God of Abraham and Isaac and of Jacob.  

*after*

> For behold, I will show unto you that they were brought into bondage,  
> and none could deliver them but the Lord their God,  « `(shortened)`  
> yea, even the God of Abraham and Isaac and of Jacob.  « `a1 yea`  

### 23:25

*before*

> For behold, it came to pass that while they were in the land of Helam, yea, in the city of Helam, while tilling the land round about, behold an army of the Lamanites was in the borders of the land.  

*after*

> For behold, it came to pass that while they were in the land of Helam,  « `(shortened)`  
> yea, in the city of Helam,  « `a1 yea`  
> while tilling the land round about, behold an army of the Lamanites was in the borders of the land.  « `a18 main thought resumes`  

### 24:1

*before*

> And it came to pass that Amulon did gain favor in the eyes of the king of the Lamanites; therefore, the king of the Lamanites granted unto him and his brethren that they should be appointed teachers over his people, yea, even over the people who were in the land of Shemlon, and in the land of Shilom, and in the land of Amulon.  

*after*

> And it came to pass that Amulon did gain favor in the eyes of the king of the Lamanites; therefore, the king of the Lamanites granted unto him and his brethren that they should be appointed teachers over his people,  « `(shortened)`  
> yea, even over the people who were in the land of Shemlon, and in the land of Shilom, and in the land of Amulon.  « `a1 yea`  

### 24:7

*before*

> And thus the Lamanites began to increase in riches, and began to trade one with another and wax great, and began to be a cunning and a wise people, as to the wisdom of the world, yea, a very cunning people, delighting in all manner of wickedness and plunder, except it were among their own brethren.  

*after*

> And thus the Lamanites began to increase in riches, and began to trade one with another and wax great, and began to be a cunning and a wise people, as to the wisdom of the world,  « `(shortened)`  
> yea, a very cunning people, delighting in all manner of wickedness and plunder, except it were among their own brethren.  « `a1 yea`  

### 24:9 📌

*before*

> For Amulon knew Alma, that he had been one of the king's priests, and that it was he that believed the words of Abinadi and was driven out before the king,  
> and therefore he was wroth with him;  
> for he was subject to king Laman,  
> yet he exercised authority over them, and put tasks upon them, and put task-masters over them.  

*after*

> For Amulon knew Alma, that he had been one of the king's priests, and that it was he that believed the words of Abinadi and was driven out before the king,  
> and therefore he was wroth with him; for he was subject to king Laman,  « `a22 for-clause joined`  
> yet he exercised authority over them, and put tasks upon them, and put task-masters over them.  

### 24:13 📌

*before*

> And it came to pass that the voice of the Lord came to them in their afflictions, saying: Lift up your heads and be of good comfort,  
> for I know of the covenant which ye have made unto me;  
> and I will covenant with my people and deliver them out of bondage.  

*after*

> And it came to pass that the voice of the Lord came to them in their afflictions, saying:  « `(shortened)`  
> Lift up your heads and be of good comfort, for I know of the covenant which ye have made unto me;  « `a17 quotation starts its own line`  
> and I will covenant with my people and deliver them out of bondage.  

### 24:16

*before*

> And it came to pass that so great was their faith and their patience that the voice of the Lord came unto them again, saying:  
> Be of good comfort,  
> for on the morrow I will deliver you out of bondage.  

*after*

> And it came to pass that so great was their faith and their patience that the voice of the Lord came unto them again, saying:  
> Be of good comfort, for on the morrow I will deliver you out of bondage.  « `a22 for-clause joined`  

### 24:17 📌

*before*

> And he said unto Alma: Thou shalt go before this people,  
> and I will go with thee and deliver this people out of bondage.  

*after*

> And he said unto Alma:  « `(shortened)`  
> Thou shalt go before this people,  « `a17 quotation starts its own line`  
> and I will go with thee and deliver this people out of bondage.  

### 24:21

*before*

> Yea, and in the valley of Alma they poured out their thanks to God because he had been merciful unto them, and eased their burdens, and had delivered them out of bondage;  
> for they were in bondage,  
> and none could deliver them except it were the Lord their God.  

*after*

> Yea, and in the valley of Alma they poured out their thanks to God  « `(shortened)`  
> because he had been merciful unto them,  « `a18 main thought resumes`  
> and eased their burdens, and had delivered them out of bondage;  « `knock-on (a neighbouring split moved this break)`  
> for they were in bondage,  
> and none could deliver them except it were the Lord their God.  

### 24:23 📌

*before*

> And now the Lord said unto Alma: Haste thee and get thou and this people out of this land,  
> for the Lamanites have awakened and do pursue thee; therefore get thee out of this land,  
> and I will stop the Lamanites in this valley that they come no further in pursuit of this people.  

*after*

> And now the Lord said unto Alma:  « `(shortened)`  
> Haste thee and get thou and this people out of this land,  « `a17 quotation starts its own line`  
> for the Lamanites have awakened and do pursue thee; therefore get thee out of this land,  
> and I will stop the Lamanites in this valley that they come no further in pursuit of this people.  

### 25:22

*before*

> And thus, notwithstanding there being many churches they were all one church, yea, even the church of God;  
> for there was nothing preached in all the churches except it were repentance and faith in God.  

*after*

> And thus, notwithstanding there being many churches they were all one church,  « `(shortened)`  
> yea, even the church of God;  « `a1 yea`  
> for there was nothing preached in all the churches except it were repentance and faith in God.  

### 26:4

*before*

> And they would not be baptized;  
> neither would they join the church.  
> And they were a separate people as to their faith, and remained so ever after, even in their carnal and sinful state;  
> for they would not call upon the Lord their God.  

*after*

> And they would not be baptized;  
> neither would they join the church.  
> And they were a separate people as to their faith, and remained so ever after,  « `(shortened)`  
> even in their carnal and sinful state;  « `a2 even`  
> for they would not call upon the Lord their God.  

### 26:24

*before*

> For behold, in my name are they called;  
> and if they know me they shall come forth, and shall have a place eternally at my right hand.  

*after*

> For behold, in my name are they called;  
> and if they know me  « `(shortened)`  
> they shall come forth, and shall have a place eternally at my right hand.  « `a12 main clause after if`  

### 26:29

*before*

> Therefore I say unto you, Go;  
> and whosoever transgresseth against me, him shall ye judge according to the sins which he has committed;  
> and if he confess his sins before thee and me, and repenteth in the sincerity of his heart, him shall ye forgive,  
> and I will forgive him also.  

*after*

> Therefore I say unto you, Go; and whosoever transgresseth against me, him shall ye judge according to the sins which he has committed;  « `a17 speaker's own words joined`  
> and if he confess his sins before thee and me, and repenteth in the sincerity of his heart,  « `(shortened)`  
> him shall ye forgive,  « `a12 main clause after if`  
> and I will forgive him also.  

### 26:31 📌

*before*

> And ye shall also forgive one another your trespasses;  
> for verily  
> I say unto you,  
> he that forgiveth not his neighbor's trespasses when he says that he repents, the same hath brought himself under condemnation.  

*after*

> And ye shall also forgive one another your trespasses;  
> for verily  
> I say unto you, he that forgiveth not his neighbor's trespasses when he says that he repents, the same hath brought himself under condemnation.  « `a17 speaker's own words joined`  

### 26:32

*before*

> Now I say unto you, Go;  
> and whosoever will not repent of his sins  
> the same shall not be numbered among my people;  
> and this shall be observed from this time forward.  

*after*

> Now I say unto you, Go; and whosoever will not repent of his sins  « `a17 speaker's own words joined`  
> the same shall not be numbered among my people;  
> and this shall be observed from this time forward.  

### 27:6

*before*

> And there began to be much peace again in the land;  
> and the people began to be very numerous, and began to scatter abroad upon the face of the earth, yea, on the north and on the south, on the east and on the west, building large cities and villages in all quarters of the land.  

*after*

> And there began to be much peace again in the land;  
> and the people began to be very numerous, and began to scatter abroad upon the face of the earth,  « `(shortened)`  
> yea, on the north and on the south, on the east and on the west,  « `a1 yea`  
> building large cities and villages in all quarters of the land.  « `a18 main thought resumes`  

### 27:10

*before*

> And now it came to pass that while he was going about to destroy the church of God, for he did go about secretly with the sons of Mosiah seeking to destroy the church, and to lead astray the people of the Lord, contrary to the commandments of God, or even the king--  

*after*

> And now it came to pass that while he was going about to destroy the church of God, for he did go about secretly with the sons of Mosiah seeking to destroy the church, and to lead astray the people of the Lord, contrary to the commandments of God,  « `(shortened)`  
> or even the king--  « `knock-on (a neighbouring split moved this break)`  

### 27:13 📌

*before*

> Nevertheless he cried again, saying: Alma, arise and stand forth, for why persecutest thou the church of God?  
> For the Lord hath said:  
> This is my church,  
> and I will establish it;  
> and nothing shall overthrow it,  
> save it is the transgression of my people.  

*after*

> Nevertheless he cried again, saying:  « `(shortened)`  
> Alma, arise and stand forth, for why persecutest thou the church of God?  « `a17 quotation starts its own line`  
> For the Lord hath said:  
> This is my church,  
> and I will establish it;  
> and nothing shall overthrow it,  
> save it is the transgression of my people.  

### 27:15

*before*

> And now behold, can ye dispute the power of God? For  
> behold, doth not my voice shake the earth?  
> And can ye not also behold me before you?  
> And I am sent from God.  

*after*

> And now behold, can ye dispute the power of God?  « `(shortened)`  
> For behold, doth not my voice shake the earth?  « `G stranded word moved`  
> And can ye not also behold me before you?  
> And I am sent from God.  

### 27:16 📌

*before*

> Now I say unto thee: Go, and remember the captivity of thy fathers in the land of Helam, and in the land of Nephi; and remember how great things he has done for them;  
> for they were in bondage,  
> and he has delivered them.  
> And now I say unto thee, Alma,  
> go thy way,  
> and seek to destroy the church no more, that their prayers may be answered, and this even if thou wilt of thyself be cast off.  

*after*

> Now I say unto thee: Go, and remember the captivity of thy fathers in the land of Helam, and in the land of Nephi; and remember how great things he has done for them;  
> for they were in bondage,  
> and he has delivered them.  
> And now I say unto thee, Alma, go thy way,  « `a17 speaker's own words joined`  
> and seek to destroy the church no more, that their prayers may be answered, and this even if thou wilt of thyself be cast off.  

### 27:20

*before*

> And they rehearsed unto his father all that had happened unto them;  
> and his father rejoiced,  
> for he knew that it was the power of God.  

*after*

> And they rehearsed unto his father all that had happened unto them;  
> and his father rejoiced, for he knew that it was the power of God.  « `a22 for-clause joined`  

### 27:22

*before*

> And he caused that the priests should assemble themselves together;  
> and they began to fast, and to pray to the Lord their God  
> that he would open the mouth of Alma,  
> that he might speak, and also that his limbs might receive their strength--  
> that the eyes of the people might be opened to see and know of the goodness and glory of God.  

*after*

> And he caused that the priests should assemble themselves together;  
> and they began to fast, and to pray to the Lord their God  
> that he would open the mouth of Alma,  
> that he might speak, and also that his limbs might receive their strength --  « `(shortened)`  
> that the eyes of the people might be opened to see and know of the goodness and glory of God.  

### 27:25 📌

*before*

> And the Lord said unto me: Marvel not that all mankind,  
> yea, men and women, all nations, kindreds, tongues and people, must be born again;  
> yea, born of God, changed from their carnal and fallen state, to a state of righteousness, being redeemed of God, becoming his sons and daughters;  

*after*

> And the Lord said unto me:  « `(shortened)`  
> Marvel not that all mankind,  « `a17 quotation starts its own line`  
> yea, men and women, all nations, kindreds, tongues and people, must be born again;  
> yea, born of God, changed from their carnal and fallen state, to a state of righteousness, being redeemed of God, becoming his sons and daughters;  

### 27:27

*before*

> I say unto you,  
> unless this be the case, they must be cast off;  
> and this I know,  
> because I was like to be cast off.  

*after*

> I say unto you, unless this be the case, they must be cast off;  « `a17 speaker's own words joined`  
> and this I know,  
> because I was like to be cast off.  

### 27:36

*before*

> And thus they were instruments in the hands of God in bringing many to the knowledge of the truth, yea, to the knowledge of their Redeemer.  

*after*

> And thus they were instruments in the hands of God in bringing many to the knowledge of the truth,  « `(shortened)`  
> yea, to the knowledge of their Redeemer.  « `a1 yea`  

### 28:1

*before*

> Now it came to pass that after the sons of Mosiah had done all these things, they took a small number with them and returned to their father, the king, and desired of him that he would grant unto them that they might, with these whom they had selected, go up to the land of Nephi that they might preach the things which they had heard,  
> and that they might impart the word of God to their brethren, the Lamanites --  

*after*

> Now it came to pass that after the sons of Mosiah had done all these things, they took a small number with them and returned to their father, the king, and desired of him that he would grant unto them that they might, with these whom they had selected, go up to the land of Nephi  « `(shortened)`  
> that they might preach the things which they had heard,  « `a21 purpose (structural split)`  
> and that they might impart the word of God to their brethren, the Lamanites --  

### 28:3

*before*

> Now they were desirous that salvation should be declared to every creature,  
> for they could not bear  
> that any human soul should perish; yea, even the very thoughts  
> that any soul should endure endless torment did cause them to quake and tremble.  

*after*

> Now they were desirous that salvation should be declared to every creature,  
> for they could not bear  
> that any human soul should perish;  « `(shortened)`  
> yea, even the very thoughts  « `a1 yea`  
> that any soul should endure endless torment did cause them to quake and tremble.  

### 28:4

*before*

> And thus did the Spirit of the Lord work upon them,  
> for they were the very vilest of sinners.  
> And the Lord saw fit in his infinite mercy to spare them;  
> nevertheless they suffered much anguish of soul because of their iniquities, suffering much and fearing that they should be cast off forever.  

*after*

> And thus did the Spirit of the Lord work upon them, for they were the very vilest of sinners.  « `a22 for-clause joined`  
> And the Lord saw fit in his infinite mercy to spare them;  
> nevertheless they suffered much anguish of soul because of their iniquities, suffering much and fearing that they should be cast off forever.  

### 28:7 📌

*before*

> And the Lord said unto Mosiah: Let them go up,  
> for many shall believe on their words,  
> and they shall have eternal life;  
> and I will deliver thy sons out of the hands of the Lamanites.  

*after*

> And the Lord said unto Mosiah:  « `(shortened)`  
> Let them go up,  « `a17 quotation starts its own line`  
> for many shall believe on their words,  
> and they shall have eternal life;  
> and I will deliver thy sons out of the hands of the Lamanites.  

### 28:12

*before*

> And this he did because of the great anxiety of his people;  
> for they were desirous beyond measure to know concerning those people who had been destroyed.  

*after*

> And this he did because of the great anxiety of his people; for they were desirous beyond measure to know concerning those people who had been destroyed.  « `a22 for-clause joined`  

### 28:17 📌

*before*

> Now after Mosiah had finished translating these records, behold, it gave an account of the people who were destroyed, from the time that they were destroyed back to the building of the great tower, at the time the Lord confounded the language of the people  
> and they were scattered abroad upon the face of all the earth, yea, and even from that time back until the creation of Adam.  

*after*

> Now after Mosiah had finished translating these records, behold, it gave an account of the people who were destroyed, from the time that they were destroyed back to the building of the great tower, at the time the Lord confounded the language of the people  
> and they were scattered abroad upon the face of all the earth,  « `(shortened)`  
> yea, and even from that time back until the creation of Adam.  « `a1 yea`  

### 28:20

*before*

> And now, as I said unto you, that after king Mosiah had done these things, he took the plates of brass, and all the things which he had kept, and conferred them upon Alma, who was the son of Alma; yea, all the records, and also the interpreters, and conferred them upon him, and commanded him that he should keep and preserve them, and also keep a record of the people, handing them down from one generation to another, even as they had been handed down from the time that Lehi left Jerusalem.  

*after*

> And now, as I said unto you, that after king Mosiah had done these things, he took the plates of brass, and all the things which he had kept, and conferred them upon Alma, who was the son of Alma;  « `(shortened)`  
> yea, all the records,  « `a1 yea`  
> and also the interpreters, and conferred them upon him, and commanded him that he should keep and preserve them, and also keep a record of the people, handing them down from one generation to another, even as they had been handed down from the time that Lehi left Jerusalem.  « `a18 main thought resumes`  

### 29:4 📌

*before*

> Therefore king Mosiah sent again among the people; yea, even a written word sent he among the people.  
> And these were the words that were written, saying:  

*after*

> Therefore king Mosiah sent again among the people;  « `(shortened)`  
> yea, even a written word sent he among the people.  « `a1 yea`  
> And these were the words that were written, saying:  

### 29:7 📌

*before*

> And now if there should be another appointed in his stead, behold I fear there would rise contentions among you.  
> And who knoweth  
> but what my son, to whom the kingdom doth belong, should turn to be angry and draw away a part of this people after him, which would cause wars and contentions among you, which would be the cause of shedding much blood and perverting the way of the Lord, yea, and destroy the souls of many people.  

*after*

> And now if there should be another appointed in his stead, behold I fear there would rise contentions among you.  
> And who knoweth  
> but what my son, to whom the kingdom doth belong, should turn to be angry and draw away a part of this people after him, which would cause wars and contentions among you, which would be the cause of shedding much blood and perverting the way of the Lord,  « `(shortened)`  
> yea, and destroy the souls of many people.  « `a1 yea`  

### 29:8

*before*

> Now I say unto you  
> let us be wise and consider these things,  
> for we have no right to destroy my son,  
> neither should we have any right to destroy another if he should be appointed in his stead.  

*after*

> Now I say unto you let us be wise and consider these things,  « `a17 speaker's own words joined`  
> for we have no right to destroy my son,  
> neither should we have any right to destroy another if he should be appointed in his stead.  

### 29:9

*before*

> And if my son should turn again to his pride and vain things he would recall the things which he had said, and claim his right to the kingdom, which would cause him and also this people to commit much sin.  

*after*

> And if my son should turn again to his pride and vain things  « `(shortened)`  
> he would recall the things which he had said, and claim his right to the kingdom, which would cause him and also this people to commit much sin.  « `a12 main clause after if`  

### 29:11 📌

*before*

> Therefore I will be your king the remainder of my days; nevertheless, let us appoint judges, to judge this people according to our law;  
> and we will newly arrange the affairs of this people,  
> for we will appoint wise men to be judges, that will judge this people according to the commandments of God.  

*after*

> Therefore I will be your king the remainder of my days; nevertheless, let us appoint judges, to judge this people according to our law;  
> and we will newly arrange the affairs of this people, for we will appoint wise men to be judges, that will judge this people according to the commandments of God.  « `a22 for-clause joined`  

### 29:13

*before*

> Therefore, if it were possible  
> that you could have just men to be your kings,  
> who would establish the laws of God, and judge this people according to his commandments,  
> yea, if ye could have men for your kings who would do even as my father Benjamin did for this people--I say unto you,  
> if this could always be the case then it would be expedient that ye should always have kings to rule over you.  

*after*

> Therefore, if it were possible  
> that you could have just men to be your kings,  
> who would establish the laws of God, and judge this people according to his commandments,  
> yea, if ye could have men for your kings who would do even as my father Benjamin did for this people--  « `(shortened)`  
> I say unto you, if this could always be the case then it would be expedient that ye should always have kings to rule over you.  « `a17 speaker's own words joined`  

### 29:16

*before*

> Now I say unto you, that  
> because all men are not just it is not expedient that ye should have a king or kings to rule over you.  

*after*

> Now I say unto you, that because all men are not just it is not expedient that ye should have a king or kings to rule over you.  « `a17 speaker's own words joined`  

### 29:17 📌

*before*

> For behold, how much iniquity doth one wicked king cause to be committed, yea, and what great destruction!  

*after*

> For behold, how much iniquity doth one wicked king cause to be committed,  « `(shortened)`  
> yea, and what great destruction!  « `a1 yea`  

### 29:21 📌

*before*

> And behold, now I say unto you,  
> ye cannot dethrone an iniquitous king save  
> it be through much contention, and the shedding of much blood.  

*after*

> And behold, now I say unto you, ye cannot dethrone an iniquitous king save  « `a17 speaker's own words joined`  
> it be through much contention, and the shedding of much blood.  

### 29:23 📌

*before*

> And he enacteth laws, and sendeth them forth among his people, yea, laws after the manner of his own wickedness;  
> and whosoever doth not obey his laws he causeth to be destroyed;  
> and whosoever  
> doth rebel against him  
> he will send his armies against them to war,  
> and if he can he will destroy them;  
> and thus an unrighteous king doth pervert the ways of all righteousness.  

*after*

> And he enacteth laws, and sendeth them forth among his people,  « `(shortened)`  
> yea, laws after the manner of his own wickedness;  « `a1 yea`  
> and whosoever doth not obey his laws he causeth to be destroyed;  
> and whosoever  
> doth rebel against him  
> he will send his armies against them to war,  
> and if he can  « `(shortened)`  
> he will destroy them;  « `a12 main clause after if`  
> and thus an unrighteous king doth pervert the ways of all righteousness.  

### 29:27 📌

*before*

> And if the time comes that the voice of the people doth choose iniquity, then is the time that the judgments of God will come upon you; yea, then is the time he will visit you with great destruction even as he has hitherto visited this land.  

*after*

> And if the time comes that the voice of the people doth choose iniquity, then is the time that the judgments of God will come upon you;  « `(shortened)`  
> yea, then is the time he will visit you with great destruction even as he has hitherto visited this land.  « `a1 yea`  

### 29:29

*before*

> If your higher judges do not judge righteous judgments, ye shall cause that a small number of your lower judges should be gathered together,  
> and they shall judge your higher judges, according to the voice of the people.  

*after*

> If your higher judges do not judge righteous judgments,  « `(shortened)`  
> ye shall cause that a small number of your lower judges should be gathered together,  « `a12 main clause after if`  
> and they shall judge your higher judges, according to the voice of the people.  

### 29:31

*before*

> For behold I say unto you,  
> the sins of many people have been caused by the iniquities of their kings;  
> therefore their iniquities are answered upon the heads of their kings.  

*after*

> For behold I say unto you, the sins of many people have been caused by the iniquities of their kings;  « `a17 speaker's own words joined`  
> therefore their iniquities are answered upon the heads of their kings.  

### 29:32 📌

*before*

> And now I desire that this inequality should be no more in this land, especially among this my people;  
> but I desire that this land be a land of liberty,  
> and every man may enjoy his rights and privileges alike, so long as the Lord sees fit that we may live and inherit the land, yea, even as long as any of our posterity remains upon the face of the land.  

*after*

> And now I desire that this inequality should be no more in this land, especially among this my people;  
> but I desire that this land be a land of liberty,  
> and every man may enjoy his rights and privileges alike, so long as the Lord sees fit that we may live and inherit the land,  « `(shortened)`  
> yea, even as long as any of our posterity remains upon the face of the land.  « `a1 yea`  

### 29:33 📌

*before*

> And many more things did king Mosiah write unto them, unfolding unto them all the trials and troubles of a righteous king, yea, all the travails of soul for their people, and also all the murmurings of the people to their king;  
> and he explained it all unto them.  

*after*

> And many more things did king Mosiah write unto them, unfolding unto them all the trials and troubles of a righteous king,  « `(shortened)`  
> yea, all the travails of soul for their people, and also all the murmurings of the people to their king;  « `a1 yea`  
> and he explained it all unto them.  

### 29:34

*before*

> And he told them that these things ought not to be; but that the burden should come upon all the people, that every man might bear his part.  

*after*

> And he told them that these things ought not to be; but that the burden should come upon all the people,  « `(shortened)`  
> that every man might bear his part.  « `a21 purpose (structural split)`  

### 29:40

*before*

> And they did wax strong in love towards Mosiah;  
> yea, they did esteem him more than any other man;  
> for they did not look upon him as a tyrant who was seeking for gain, yea, for that lucre which doth corrupt the soul;  
> for he had not exacted riches of them,  
> neither had he delighted in the shedding of blood;  
> but he had established peace in the land,  
> and he had granted unto his people that they should be delivered from all manner of bondage;  
> therefore they did esteem him, yea, exceedingly, beyond measure.  

*after*

> And they did wax strong in love towards Mosiah;  
> yea, they did esteem him more than any other man;  
> for they did not look upon him as a tyrant who was seeking for gain,  « `(shortened)`  
> yea, for that lucre which doth corrupt the soul;  « `a1 yea`  
> for he had not exacted riches of them,  
> neither had he delighted in the shedding of blood;  
> but he had established peace in the land,  
> and he had granted unto his people that they should be delivered from all manner of bondage;  
> therefore they did esteem him,  « `(shortened)`  
> yea, exceedingly, beyond measure.  « `a1 yea`  

