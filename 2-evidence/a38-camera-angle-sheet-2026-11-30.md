# a38 "camera angle" — the review sheet (Mosiah 17 and every verse it would change)

**For Stan, before anything ships.** You ruled a38 (a): a shift of scene may *activate* a
break the grammar already permits, never license a new one (m27). This sheet shows what
that does, so you can say which parts go live. **Nothing here is on the site yet.** The
code is in place and switched off (`BOFM_A38` unset).

## How the cue decides

The Event Indexing Model (Zwaan, Langston & Graesser 1995) says readers start a new
"scene" in their heads when the time, place, cause, intention or **main character**
changes. The parse can see one of these reliably: **a new character taking over**. A
clause gets a new protagonist when its subject is a **name or a noun not already in the
sentence** ("the king", "Zeezrom", "a wild flock"). A **pronoun never counts**: *he, they,
it* is the language's own signal that we are still with someone already on stage ("and
sent his servants after him / that *they* might slay him" stays one line).

Time comes in through the frames themselves ("when … had finished", "after three days"):
they are the camera cutting to a new moment, and the break falls where the new character
acts in it.

It only fires at boundaries an earlier ruling already permits:

| site | where | permission it rests on |
|---|---|---|
| **S1** | a trailing *because* / *that … may·might* / *insomuch that* clause | a21 (these may split for a structural reason; a new protagonist becomes one more reason). Never inside a negation or a question; never a *that*-clause that is really content ("an oath, that his people should not slay them") |
| **S2** | a fronted *when / after / as / while / though …* frame, before its main clause | a12 permits it for *if*; your a38 ruling's own example (17:1, a *when*-frame) extends it to the other frames |
| **S3** | a trailing *as / even as* comparison | **no earlier permission** — it is here because 17:17 is one of the lines you flagged. Shown separately so you can turn it down on its own |

## What it measures

| | verses that change | gold yardstick F1 (now 0.776) | gold verses against |
|---|---:|---:|---|
| S1 | 27 | 0.777 | none — the one gold verse it touches, 3 Ne 21:4, it gets *right*: the gold has "…by the power of the Father, / that these things might come forth from them …" and S1 adds exactly that break (corrected 2026-12-01; an earlier version of this sheet said the opposite) |
| S2 | 100 | 0.775 | Alma 32:4 (the gold keeps "as Alma was teaching …, there came a great multitude …" joined) |
| S3 | 17 | 0.776 | none |
| all three | 144 | 0.776 | |

The gold yardstick holds few of these boundaries, so it barely moves either way. Your
reading of the lists below is the real test, as the ruling said.

**Already fixed, not part of this sheet:** three of the Mosiah 17 lines you saw as too
long were rule bugs, not missing cues, and went live in `ed3bd5c`: 17:3 (a series starting
"was more wroth"), 17:5 ("and they bound him" mistaken for the main clause), 17:13 (a
narrative series of three).

## Mosiah 18 — the harder test (added 2026-12-01)

You suggested Mosiah 18 as the better test. It is, and it shows the cue's limit.

**First, three of its long lines were rule bugs**, now fixed and live (`b086f77`):
18:17 had two sentences on one line ("…from that time forward. / And it came to pass that
whosoever…"); 18:34 "…apprised of the coming of the king's army; / therefore they took
their tents…"; 18:21 "…that there should be no contention one with another, / but that
they should look forward…". Across the book those fixes moved 161 verses and the gold
score from 0.752 to 0.776.

**The cue itself changes one verse here** — 18:13 (S2): "And when he had said these
words, / the Spirit of the Lord was upon him". The other long lines are a *different*
camera move. Nobody new takes over; the narrator stops the action and **zooms in on a
place or a person**:

- 18:4 "…did go forth to a place which was called Mormon, / having received its name from
  the king, / being in the borders of the land / having been infested, by times or at
  seasons, by wild beasts."
- 18:5 "and Alma resorted thither, / there being near the water a thicket of small trees,
  / where he did hide himself in the daytime from the searches of the king."
- 18:12 "And now it came to pass that Alma took Helam, / he being one of the first, / and
  went and stood forth in the water, and cried, saying:"

The cue cannot reach these, and should not on its own: each zoom is a participle ("having
received", "being") or a "there being" phrase with no finite verb, and the grammar binds
those today. A cue may only *activate* a break the grammar permits (m27). Making room for
them is a new permission — **a40** in Pending-Decisions.

## What I need from you (a39)

*atu-method asks that a39 wait for your answer to its m43* — in May you demoted "camera
angle" to a caveat ("when it is its own complete thought"); m43 asks whether a38
supersedes that in part. Answer m43 first; a39 then follows from it.

For each site: **ship it**, **hold it**, or **ship it with changes** (name a verse that
reads wrong and I will find the class behind it). My recommendation: **ship S2 and S1**.
S2 is the "when X had done this, / Y did that" hinge of the narrative, the clearest
camera cut there is. S1 is gold-positive. **Hold S3**: it rests on no earlier permission,
and comparisons are the place where a picture and a mere manner phrase are hardest to
tell apart.

## Mosiah 17, verse by verse

Every verse of the chapter. Where a site changes a verse, the new reading follows it.

**17:1**

    And now it came to pass that when Abinadi had finished these sayings, that the king commanded that the priests should take him and cause that he should be put to death.

*with S2:*

    And now it came to pass that when Abinadi had finished these sayings,
    that the king commanded that the priests should take him and cause that he should be put to death.

**17:2**

    But there was one among them whose name was Alma,
    he also being a descendant of Nephi.
    And he was a young man,
    and he believed the words which Abinadi had spoken,
    for he knew concerning the iniquity which Abinadi had testified against them;
    therefore he began to plead with the king that he would not be angry with Abinadi, but suffer that he might depart in peace.

**17:3**

    But the king was more wroth,
    and caused that Alma should be cast out from among them,
    and sent his servants after him that they might slay him.

**17:4**

    But he fled from before them
    and hid himself that they found him not.
    And he being concealed for many days did write all the words which Abinadi had spoken.

**17:5**

    And it came to pass that the king caused that his guards should surround Abinadi and take him;
    and they bound him and cast him into prison.

**17:6**

    And after three days, having counseled with his priests, he caused that he should again be brought before him.

**17:7**

    And he said unto him:
    Abinadi, we have found an accusation against thee,
    and thou art worthy of death.

**17:8**

    For thou hast said that God himself should come down among the children of men;
    and now, for this cause thou shalt be put to death unless thou wilt recall all the words which thou hast spoken evil concerning me and my people.

**17:9**

    Now Abinadi said unto him:
    I say unto you, I will not recall the words which I have spoken unto you concerning this people, for they are true;
    and that ye may know of their surety I have suffered myself that I have fallen into your hands.

**17:10**

    Yea, and I will suffer even until death,
    and I will not recall my words,
    and they shall stand as a testimony against you.
    And if ye slay me
    ye will shed innocent blood,
    and this shall also stand as a testimony against you at the last day.

**17:11**

    And now king Noah was about to release him,
    for he feared his word;
    for he feared that the judgments of God would come upon him.

**17:12**

    But the priests lifted up their voices against him,
    and began to accuse him, saying:
    He has reviled the king.
    Therefore the king was stirred up in anger against him,
    and he delivered him up that he might be slain.

**17:13**

    And it came to pass that they took him
    and bound him,
    and scourged his skin with faggots,
    yea, even unto death.

**17:14**

    And now when the flames began to scorch him, he cried unto them, saying:

**17:15**

    Behold, even as ye have done unto me, so shall it come to pass that thy seed shall cause that many shall suffer the pains that I do suffer,
    even the pains of death by fire;
    and this because they believe in the salvation of the Lord their God.

*with S2:*

    Behold, even as ye have done unto me,
    so shall it come to pass that thy seed shall cause that many shall suffer the pains that I do suffer,
    even the pains of death by fire;
    and this because they believe in the salvation of the Lord their God.

**17:16**

    And it will come to pass that ye shall be afflicted with all manner of diseases because of your iniquities.

**17:17**

    Yea, and ye shall be smitten on every hand, and shall be driven and scattered to and fro, even as a wild flock is driven by wild and ferocious beasts.

*with S3:*

    Yea, and ye shall be smitten on every hand, and shall be driven and scattered to and fro,
    even as a wild flock is driven by wild and ferocious beasts.

**17:18**

    And in that day ye shall be hunted,
    and ye shall be taken by the hand of your enemies,
    and then ye shall suffer, as I suffer, the pains of death by fire.

**17:19**

    Thus God executeth vengeance upon those that destroy his people.
    O God, receive my soul.

**17:20**

    And now, when Abinadi had said these words, he fell, having suffered death by fire;
    yea, having been put to death because he would not deny the commandments of God, having sealed the truth of his words by his death.

## S1 — a trailing reason / purpose / result clause with a new protagonist — 27 verses

Each verse as it reads today, then with the cue. Lines marked **+** are new.

**2nephi 4:6**

    Wherefore, if ye are cursed,
    behold, I leave my blessing upon you, that the cursing may be taken from you and be answered upon the heads of your parents.

    → with the cue:
      Wherefore, if ye are cursed,
    + behold, I leave my blessing upon you,
    + that the cursing may be taken from you and be answered upon the heads of your parents.

**2nephi 4:32**

    May the gates of hell be shut continually before me, because that my heart is broken
    and my spirit is contrite!
    O Lord, wilt thou not shut the gates of thy righteousness before me, that I may walk in the path of the low valley,
    that I may be strict in the plain road!

    → with the cue:
    + May the gates of hell be shut continually before me,
    + because that my heart is broken
      and my spirit is contrite!
      O Lord, wilt thou not shut the gates of thy righteousness before me, that I may walk in the path of the low valley,
      that I may be strict in the plain road!

**2nephi 17:24**

    With arrows and with bows shall men come thither, because all the land shall become briers and thorns.

    → with the cue:
    + With arrows and with bows shall men come thither,
    + because all the land shall become briers and thorns.

**omni 1:14**

    And they discovered a people, who were called the people of Zarahemla.
    Now, there was great rejoicing among the people of Zarahemla;
    and also Zarahemla did rejoice exceedingly, because the Lord had sent the people of Mosiah with the plates of brass which contained the record of the Jews.

    → with the cue:
      And they discovered a people, who were called the people of Zarahemla.
      Now, there was great rejoicing among the people of Zarahemla;
    + and also Zarahemla did rejoice exceedingly,
    + because the Lord had sent the people of Mosiah with the plates of brass which contained the record of the Jews.

**mosiah 2:7**

    For the multitude being so great that king Benjamin could not teach them all within the walls of the temple, therefore he caused a tower to be erected, that thereby his people might hear the words which he should speak unto them.

    → with the cue:
    + For the multitude being so great that king Benjamin could not teach them all within the walls of the temple, therefore he caused a tower to be erected,
    + that thereby his people might hear the words which he should speak unto them.

**mosiah 9:1**

    I, Zeniff, having been taught in all the language of the Nephites, and having had a knowledge of the land of Nephi, or of the land of our fathers' first inheritance,
    and having been sent as a spy among the Lamanites that I might spy out their forces, that our army might come upon them and destroy them
    --but when I saw that which was good among them I was desirous that they should not be destroyed.

    → with the cue:
      I, Zeniff, having been taught in all the language of the Nephites, and having had a knowledge of the land of Nephi, or of the land of our fathers' first inheritance,
    + and having been sent as a spy among the Lamanites that I might spy out their forces,
    + that our army might come upon them and destroy them
      --but when I saw that which was good among them I was desirous that they should not be destroyed.

**mosiah 10:2**

    And I set guards round about the land, that the Lamanites might not come upon us again unawares and destroy us;
    and thus I did guard my people and my flocks, and keep them from falling into the hands of our enemies.

    → with the cue:
    + And I set guards round about the land,
    + that the Lamanites might not come upon us again unawares and destroy us;
      and thus I did guard my people and my flocks, and keep them from falling into the hands of our enemies.

**mosiah 25:20**

    Now this was done because there were so many people that they could not all be governed by one teacher;
    neither could they all hear the word of God in one assembly;

    → with the cue:
    + Now this was done
    + because there were so many people that they could not all be governed by one teacher;
      neither could they all hear the word of God in one assembly;

**alma 2:34**

    And thus he cleared the ground, or rather the bank, which was on the west of the river Sidon, throwing the bodies of the Lamanites who had been slain into the waters of Sidon, that thereby his people might have room to cross and contend with the Lamanites and the Amlicites on the west side of the river Sidon.

    → with the cue:
    + And thus he cleared the ground, or rather the bank, which was on the west of the river Sidon, throwing the bodies of the Lamanites who had been slain into the waters of Sidon,
    + that thereby his people might have room to cross and contend with the Lamanites and the Amlicites on the west side of the river Sidon.

**alma 18:6**

    For he had slain many of them because their brethren had scattered their flocks at the place of water;
    and thus, because they had had their flocks scattered they were slain.

    → with the cue:
    + For he had slain many of them
    + because their brethren had scattered their flocks at the place of water;
      and thus, because they had had their flocks scattered they were slain.

**alma 38:4**

    For I know that thou wast in bonds;
    yea, and I also know that thou wast stoned for the word's sake;
    and thou didst bear all these things with patience because the Lord was with thee;
    and now thou knowest that the Lord did deliver thee.

    → with the cue:
      For I know that thou wast in bonds;
      yea, and I also know that thou wast stoned for the word's sake;
    + and thou didst bear all these things with patience
    + because the Lord was with thee;
      and now thou knowest that the Lord did deliver thee.

**alma 47:1**

    Now we will return in our record to Amalickiah and those who had fled with him into the wilderness;
    for, behold, he had taken those who went with him, and went up in the land of Nephi among the Lamanites,
    and did stir up the Lamanites to anger against the people of Nephi, insomuch that the king of the Lamanites sent a proclamation throughout all his land, among all his people,
    that they should gather themselves together again to go to battle against the Nephites.

    → with the cue:
      Now we will return in our record to Amalickiah and those who had fled with him into the wilderness;
      for, behold, he had taken those who went with him, and went up in the land of Nephi among the Lamanites,
    + and did stir up the Lamanites to anger against the people of Nephi,
    + insomuch that the king of the Lamanites sent a proclamation throughout all his land, among all his people,
      that they should gather themselves together again to go to battle against the Nephites.

**alma 56:52**

    And it came to pass that the Lamanites took courage,
    and began to pursue them;
    and thus were the Lamanites pursuing them with great vigor when Helaman came upon their rear with his two thousand,
    and began to slay them exceedingly, insomuch that the whole army of the Lamanites halted and turned upon Helaman.

    → with the cue:
      And it came to pass that the Lamanites took courage,
      and began to pursue them;
      and thus were the Lamanites pursuing them with great vigor when Helaman came upon their rear with his two thousand,
    + and began to slay them exceedingly,
    + insomuch that the whole army of the Lamanites halted and turned upon Helaman.

**alma 58:22**

    Now this was done because the Lamanites did suffer their whole army, save a few guards only, to be led away into the wilderness.

    → with the cue:
    + Now this was done
    + because the Lamanites did suffer their whole army, save a few guards only, to be led away into the wilderness.

**alma 58:39**

    And those sons of the people of Ammon, of whom I have so highly spoken, are with me in the city of Manti;
    and the Lord has supported them,
    yea, and kept them from falling by the sword, insomuch that even one soul has not been slain.

    → with the cue:
      And those sons of the people of Ammon, of whom I have so highly spoken, are with me in the city of Manti;
      and the Lord has supported them,
    + yea, and kept them from falling by the sword,
    + insomuch that even one soul has not been slain.

**helaman 4:1**

    And it came to pass in the fifty and fourth year there were many dissensions in the church,
    and there was also a contention among the people, insomuch that there was much bloodshed.

    → with the cue:
      And it came to pass in the fifty and fourth year there were many dissensions in the church,
    + and there was also a contention among the people,
    + insomuch that there was much bloodshed.

**helaman 6:32**

    And it came to pass that all these iniquities did come unto them in the space of not many years, insomuch that a more part of it had come unto them in the sixty and seventh year of the reign of the judges over the people of Nephi.

    → with the cue:
    + And it came to pass that all these iniquities did come unto them in the space of not many years,
    + insomuch that a more part of it had come unto them in the sixty and seventh year of the reign of the judges over the people of Nephi.

**helaman 11:14**

    O Lord, thou didst hearken unto my words when I said, Let there be a famine, that the pestilence of the sword might cease;
    and I know that thou wilt, even at this time, hearken unto my words,
    for thou saidst that:
    If this people repent I will spare them.

    → with the cue:
    + O Lord, thou didst hearken unto my words when I said, Let there be a famine,
    + that the pestilence of the sword might cease;
      and I know that thou wilt, even at this time, hearken unto my words,
      for thou saidst that:
      If this people repent I will spare them.

**helaman 14:15**

    For behold, he surely must die that salvation may come;
    yea, it behooveth him and becometh expedient that he dieth, to bring to pass the resurrection of the dead, that thereby men may be brought into the presence of the Lord.

    → with the cue:
    + For behold, he surely must die
    + that salvation may come;
    + yea, it behooveth him and becometh expedient that he dieth, to bring to pass the resurrection of the dead,
    + that thereby men may be brought into the presence of the Lord.

**helaman 15:4**

    But behold my brethren,
    the Lamanites hath he hated because their deeds have been evil continually, and this because of the iniquity of the tradition of their fathers.
    But behold, salvation hath come unto them through the preaching of the Nephites;
    and for this intent hath the Lord prolonged their days.

    → with the cue:
      But behold my brethren,
    + the Lamanites hath he hated
    + because their deeds have been evil continually, and this because of the iniquity of the tradition of their fathers.
      But behold, salvation hath come unto them through the preaching of the Nephites;
      and for this intent hath the Lord prolonged their days.

**3nephi 11:3**

    And it came to pass that while they were thus conversing one with another, they heard a voice as if it came out of heaven;
    and they cast their eyes round about, for they understood not the voice which they heard;
    and it was not a harsh voice,
    neither was it a loud voice;
    nevertheless, and notwithstanding it being a small voice it did pierce them that did hear to the center, insomuch that there was no part of their frame that it did not cause to quake;
    yea, it did pierce them to the very soul,
    and did cause their hearts to burn.

    → with the cue:
      And it came to pass that while they were thus conversing one with another, they heard a voice as if it came out of heaven;
      and they cast their eyes round about, for they understood not the voice which they heard;
      and it was not a harsh voice,
      neither was it a loud voice;
    + nevertheless, and notwithstanding it being a small voice it did pierce them that did hear to the center,
    + insomuch that there was no part of their frame that it did not cause to quake;
      yea, it did pierce them to the very soul,
      and did cause their hearts to burn.

**3nephi 16:3**

    But I have received a commandment of the Father that I shall go unto them, and that they shall hear my voice, and shall be numbered among my sheep, that there may be one fold and one shepherd;
    therefore I go to show myself unto them.

    → with the cue:
    + But I have received a commandment of the Father that I shall go unto them, and that they shall hear my voice, and shall be numbered among my sheep,
    + that there may be one fold and one shepherd;
      therefore I go to show myself unto them.

**3nephi 18:21**

    Pray in your families unto the Father, always in my name, that your wives and your children may be blessed.

    → with the cue:
    + Pray in your families unto the Father, always in my name,
    + that your wives and your children may be blessed.

**3nephi 28:29**

    And it shall come to pass, when the Lord seeth fit in his wisdom that they shall minister unto all the scattered tribes of Israel, and unto all nations, kindreds, tongues and people, and shall bring out of them unto Jesus many souls, that their desire may be fulfilled, and also because of the convincing power of God which is in them.

    → with the cue:
    + And it shall come to pass, when the Lord seeth fit in his wisdom that they shall minister unto all the scattered tribes of Israel, and unto all nations, kindreds, tongues and people, and shall bring out of them unto Jesus many souls,
    + that their desire may be fulfilled, and also because of the convincing power of God which is in them.

**mormon 1:18**

    And these Gadianton robbers, who were among the Lamanites, did infest the land, insomuch that the inhabitants thereof began to hide up their treasures in the earth;
    and they became slippery, because the Lord had cursed the land, that they could not hold them, nor retain them again.

    → with the cue:
      And these Gadianton robbers, who were among the Lamanites, did infest the land, insomuch that the inhabitants thereof began to hide up their treasures in the earth;
    + and they became slippery,
    + because the Lord had cursed the land, that they could not hold them, nor retain them again.

**ether 12:41**

    And now, I would commend you to seek this Jesus of whom the prophets and apostles have written, that the grace of God the Father, and also the Lord Jesus Christ, and the Holy Ghost, which beareth record of them, may be and abide in you forever.
    Amen.

    → with the cue:
    + And now, I would commend you to seek this Jesus of whom the prophets and apostles have written,
    + that the grace of God the Father, and also the Lord Jesus Christ, and the Holy Ghost, which beareth record of them, may be and abide in you forever.
      Amen.

**moroni 8:28**

    Pray for them, my son, that repentance may come unto them.
    But behold, I fear lest the Spirit hath ceased striving with them;
    and in this part of the land they are also seeking to put down all power and authority which cometh from God;
    and they are denying the Holy Ghost.

    → with the cue:
    + Pray for them, my son,
    + that repentance may come unto them.
      But behold, I fear lest the Spirit hath ceased striving with them;
      and in this part of the land they are also seeking to put down all power and authority which cometh from God;
      and they are denying the Holy Ghost.

## S2 — a fronted time / circumstance frame, then a new protagonist — 100 verses

Each verse as it reads today, then with the cue. Lines marked **+** are new.

**1nephi 3:31**

    And after the angel had departed, Laman and Lemuel again began to murmur, saying:
    How is it possible that the Lord will deliver Laban into our hands?
    Behold, he is a mighty man,
    and he can command fifty,
    yea, even he can slay fifty; then why not us?

    → with the cue:
    + And after the angel had departed,
    + Laman and Lemuel again began to murmur, saying:
      How is it possible that the Lord will deliver Laban into our hands?
      Behold, he is a mighty man,
      and he can command fifty,
      yea, even he can slay fifty; then why not us?

**1nephi 4:37**

    And it came to pass that when Zoram had made an oath unto us, our fears did cease concerning him.

    → with the cue:
    + And it came to pass that when Zoram had made an oath unto us,
    + our fears did cease concerning him.

**1nephi 5:10**

    And after they had given thanks unto the God of Israel, my father, Lehi, took the records which were engraven upon the plates of brass,
    and he did search them from the beginning.

    → with the cue:
    + And after they had given thanks unto the God of Israel,
    + my father, Lehi, took the records which were engraven upon the plates of brass,
      and he did search them from the beginning.

**1nephi 7:18**

    And it came to pass that when I had said these words, behold, the bands were loosed from off my hands and feet,
    and I stood before my brethren,
    and I spake unto them again.

    → with the cue:
    + And it came to pass that when I had said these words,
    + behold, the bands were loosed from off my hands and feet,
      and I stood before my brethren,
      and I spake unto them again.

**1nephi 11:19**

    And it came to pass that I beheld that she was carried away in the Spirit;
    and after she had been carried away in the Spirit for the space of a time the angel spake unto me, saying:
    Look!

    → with the cue:
      And it came to pass that I beheld that she was carried away in the Spirit;
    + and after she had been carried away in the Spirit for the space of a time
    + the angel spake unto me, saying:
      Look!

**1nephi 16:18**

    And it came to pass that as I, Nephi, went forth to slay food, behold, I did break my bow, which was made of fine steel;
    and after I did break my bow, behold, my brethren were angry with me because of the loss of my bow,
    for we did obtain no food.

    → with the cue:
      And it came to pass that as I, Nephi, went forth to slay food, behold, I did break my bow, which was made of fine steel;
    + and after I did break my bow,
    + behold, my brethren were angry with me because of the loss of my bow,
      for we did obtain no food.

**1nephi 16:32**

    And it came to pass that I did return to our tents, bearing the beasts which I had slain;
    and now when they beheld that I had obtained food, how great was their joy!
    And it came to pass that they did humble themselves before the Lord,
    and did give thanks unto him.

    → with the cue:
      And it came to pass that I did return to our tents, bearing the beasts which I had slain;
    + and now when they beheld that I had obtained food,
    + how great was their joy!
      And it came to pass that they did humble themselves before the Lord,
      and did give thanks unto him.

**1nephi 17:2**

    And so great were the blessings of the Lord upon us, that while we did live upon raw meat in the wilderness, our women did give plenty of suck for their children, and were strong,
    yea, even like unto the men;
    and they began to bear their journeyings without murmurings.

    → with the cue:
    + And so great were the blessings of the Lord upon us,
    + that while we did live upon raw meat in the wilderness,
    + our women did give plenty of suck for their children, and were strong,
      yea, even like unto the men;
      and they began to bear their journeyings without murmurings.

**1nephi 18:4**

    And it came to pass that after I had finished the ship, according to the word of the Lord, my brethren beheld that it was good,
    and that the workmanship thereof was exceedingly fine;
    wherefore, they did humble themselves again before the Lord.

    → with the cue:
    + And it came to pass that after I had finished the ship, according to the word of the Lord,
    + my brethren beheld that it was good,
      and that the workmanship thereof was exceedingly fine;
      wherefore, they did humble themselves again before the Lord.

**1nephi 18:9**

    And after we had been driven forth before the wind for the space of many days, behold, my brethren and the sons of Ishmael and also their wives began to make themselves merry, insomuch that they began to dance, and to sing, and to speak with much rudeness,
    yea, even that they did forget by what power they had been brought thither;
    yea, they were lifted up unto exceeding rudeness.

    → with the cue:
    + And after we had been driven forth before the wind for the space of many days,
    + behold, my brethren and the sons of Ishmael and also their wives began to make themselves merry, insomuch that they began to dance, and to sing, and to speak with much rudeness,
      yea, even that they did forget by what power they had been brought thither;
      yea, they were lifted up unto exceeding rudeness.

**1nephi 18:12**

    And it came to pass that after they had bound me insomuch that I could not move, the compass, which had been prepared of the Lord, did cease to work.

    → with the cue:
    + And it came to pass that after they had bound me insomuch that I could not move,
    + the compass, which had been prepared of the Lord, did cease to work.

**1nephi 22:1**

    And now it came to pass that after I, Nephi, had read these things which were engraven upon the plates of brass, my brethren came unto me and said unto me:
    What meaneth these things which ye have read?
    Behold, are they to be understood according to things which are spiritual, which shall come to pass according to the spirit and not the flesh?

    → with the cue:
    + And now it came to pass that after I, Nephi, had read these things which were engraven upon the plates of brass,
    + my brethren came unto me and said unto me:
      What meaneth these things which ye have read?
      Behold, are they to be understood according to things which are spiritual, which shall come to pass according to the spirit and not the flesh?

**1nephi 22:5**

    And since they have been led away, these things have been prophesied concerning them,
    and also concerning all those who shall hereafter be scattered and be confounded, because of the Holy One of Israel;
    for against him will they harden their hearts;
    wherefore, they shall be scattered among all nations and shall be hated of all men.

    → with the cue:
    + And since they have been led away,
    + these things have been prophesied concerning them,
      and also concerning all those who shall hereafter be scattered and be confounded, because of the Holy One of Israel;
      for against him will they harden their hearts;
      wherefore, they shall be scattered among all nations and shall be hated of all men.

**1nephi 22:8**

    And after our seed is scattered the Lord God will proceed to do a marvelous work among the Gentiles, which shall be of great worth unto our seed;
    wherefore, it is likened unto their being nourished by the Gentiles and being carried in their arms and upon their shoulders.

    → with the cue:
    + And after our seed is scattered
    + the Lord God will proceed to do a marvelous work among the Gentiles, which shall be of great worth unto our seed;
      wherefore, it is likened unto their being nourished by the Gentiles and being carried in their arms and upon their shoulders.

**2nephi 1:1**

    And now it came to pass that after I, Nephi, had made an end of teaching my brethren, our father, Lehi, also spake many things unto them,
    and rehearsed unto them, how great things the Lord had done for them in bringing them out of the land of Jerusalem.

    → with the cue:
    + And now it came to pass that after I, Nephi, had made an end of teaching my brethren,
    + our father, Lehi, also spake many things unto them,
      and rehearsed unto them, how great things the Lord had done for them in bringing them out of the land of Jerusalem.

**2nephi 4:19**

    And when I desire to rejoice, my heart groaneth because of my sins;
    nevertheless, I know in whom I have trusted.

    → with the cue:
    + And when I desire to rejoice,
    + my heart groaneth because of my sins;
      nevertheless, I know in whom I have trusted.

**2nephi 6:10**

    And after they have hardened their hearts and stiffened their necks against the Holy One of Israel, behold, the judgments of the Holy One of Israel shall come upon them.
    And the day cometh that they shall be smitten and afflicted.

    → with the cue:
    + And after they have hardened their hearts and stiffened their necks against the Holy One of Israel,
    + behold, the judgments of the Holy One of Israel shall come upon them.
      And the day cometh that they shall be smitten and afflicted.

**2nephi 9:6**

    For as death hath passed upon all men, to fulfil the merciful plan of the great Creator, there must needs be a power of resurrection,
    and the resurrection must needs come unto man by reason of the fall;
    and the fall came by reason of transgression; and because man became fallen they were cut off from the presence of the Lord.

    → with the cue:
    + For as death hath passed upon all men, to fulfil the merciful plan of the great Creator,
    + there must needs be a power of resurrection,
      and the resurrection must needs come unto man by reason of the fall;
      and the fall came by reason of transgression; and because man became fallen they were cut off from the presence of the Lord.

**2nephi 22:1**

    And in that day thou shalt say:
    O Lord, I will praise thee;
    though thou wast angry with me thine anger is turned away,
    and thou comfortedst me.

    → with the cue:
      And in that day thou shalt say:
      O Lord, I will praise thee;
    + though thou wast angry with me
    + thine anger is turned away,
      and thou comfortedst me.

**2nephi 25:16**

    And after they have been scattered, and the Lord God hath scourged them by other nations for the space of many generations,
    yea, even down from generation to generation until they shall be persuaded to believe in Christ, the Son of God, and the atonement, which is infinite for all mankind
    --and when that day shall come that they shall believe in Christ, and worship the Father in his name, with pure hearts and clean hands,
    and look not forward any more for another Messiah,
    then, at that time, the day will come that it must needs be expedient that they should believe these things.

    → with the cue:
    + And after they have been scattered,
    + and the Lord God hath scourged them by other nations for the space of many generations,
      yea, even down from generation to generation until they shall be persuaded to believe in Christ, the Son of God, and the atonement, which is infinite for all mankind
      --and when that day shall come that they shall believe in Christ, and worship the Father in his name, with pure hearts and clean hands,
      and look not forward any more for another Messiah,
      then, at that time, the day will come that it must needs be expedient that they should believe these things.

**2nephi 26:10**

    And when these things have passed away a speedy destruction cometh unto my people;
    for, notwithstanding the pains of my soul, I have seen it;
    wherefore, I know that it shall come to pass;
    and they sell themselves for naught;
    for, for the reward of their pride and their foolishness they shall reap destruction;
    for because they yield unto the devil and choose works of darkness rather than light,
    therefore they must go down to hell.

    → with the cue:
    + And when these things have passed away
    + a speedy destruction cometh unto my people; for, notwithstanding the pains of my soul, I have seen it;
      wherefore, I know that it shall come to pass;
      and they sell themselves for naught;
      for, for the reward of their pride and their foolishness they shall reap destruction;
      for because they yield unto the devil and choose works of darkness rather than light,
      therefore they must go down to hell.

**2nephi 31:8**

    Wherefore, after he was baptized with water the Holy Ghost descended upon him in the form of a dove.

    → with the cue:
    + Wherefore, after he was baptized with water
    + the Holy Ghost descended upon him in the form of a dove.

**jacob 7:15**

    And it came to pass that when I, Jacob, had spoken these words, the power of the Lord came upon him, insomuch that he fell to the earth.
    And it came to pass that he was nourished for the space of many days.

    → with the cue:
    + And it came to pass that when I, Jacob, had spoken these words,
    + the power of the Lord came upon him, insomuch that he fell to the earth.
      And it came to pass that he was nourished for the space of many days.

**enos 1:11**

    And after I, Enos, had heard these words, my faith began to be unshaken in the Lord;
    and I prayed unto him with many long strugglings for my brethren, the Lamanites.

    → with the cue:
    + And after I, Enos, had heard these words,
    + my faith began to be unshaken in the Lord;
      and I prayed unto him with many long strugglings for my brethren, the Lamanites.

**enos 1:12**

    And it came to pass that after I had prayed and labored with all diligence, the Lord said unto me:
    I will grant unto thee according to thy desires, because of thy faith.

    → with the cue:
    + And it came to pass that after I had prayed and labored with all diligence,
    + the Lord said unto me:
      I will grant unto thee according to thy desires, because of thy faith.

**mosiah 4:3**

    And it came to pass that after they had spoken these words the Spirit of the Lord came upon them,
    and they were filled with joy, having received a remission of their sins, and having peace of conscience, because of the exceeding faith which they had in Jesus Christ who should come, according to the words which king Benjamin had spoken unto them.

    → with the cue:
    + And it came to pass that after they had spoken these words
    + the Spirit of the Lord came upon them, and they were filled with joy, having received a remission of their sins, and having peace of conscience, because of the exceeding faith which they had in Jesus Christ who should come, according to the words which king Benjamin had spoken unto them.

**mosiah 8:4**

    And it came to pass that after he had done all this, that king Limhi dismissed the multitude,
    and caused that they should return every one unto his own house.

    → with the cue:
    + And it came to pass that after he had done all this,
    + that king Limhi dismissed the multitude,
      and caused that they should return every one unto his own house.

**mosiah 8:19**

    And now, when Ammon had made an end of speaking these words the king rejoiced exceedingly,
    and gave thanks to God, saying:
    Doubtless a great mystery is contained within these plates,
    and these interpreters were doubtless prepared for the purpose of unfolding all such mysteries to the children of men.

    → with the cue:
    + And now, when Ammon had made an end of speaking these words
    + the king rejoiced exceedingly,
      and gave thanks to God, saying:
      Doubtless a great mystery is contained within these plates,
      and these interpreters were doubtless prepared for the purpose of unfolding all such mysteries to the children of men.

**mosiah 17:1**

    And now it came to pass that when Abinadi had finished these sayings, that the king commanded that the priests should take him and cause that he should be put to death.

    → with the cue:
    + And now it came to pass that when Abinadi had finished these sayings,
    + that the king commanded that the priests should take him and cause that he should be put to death.

**mosiah 17:15**

    Behold, even as ye have done unto me, so shall it come to pass that thy seed shall cause that many shall suffer the pains that I do suffer,
    even the pains of death by fire;
    and this because they believe in the salvation of the Lord their God.

    → with the cue:
    + Behold, even as ye have done unto me,
    + so shall it come to pass that thy seed shall cause that many shall suffer the pains that I do suffer,
      even the pains of death by fire;
      and this because they believe in the salvation of the Lord their God.

**mosiah 18:13**

    And when he had said these words, the Spirit of the Lord was upon him,
    and he said:
    Helam, I baptize thee, having authority from the Almighty God, as a testimony that ye have entered into a covenant to serve him until you are dead as to the mortal body;
    and may the Spirit of the Lord be poured out upon you;
    and may he grant unto you eternal life, through the redemption of Christ, whom he has prepared from the foundation of the world.

    → with the cue:
    + And when he had said these words,
    + the Spirit of the Lord was upon him,
      and he said:
      Helam, I baptize thee, having authority from the Almighty God, as a testimony that ye have entered into a covenant to serve him until you are dead as to the mortal body;
      and may the Spirit of the Lord be poured out upon you;
      and may he grant unto you eternal life, through the redemption of Christ, whom he has prepared from the foundation of the world.

**mosiah 20:9**

    And it came to pass that when the Lamanites had come up, that the people of Limhi began to fall upon them from their waiting places,
    and began to slay them.

    → with the cue:
    + And it came to pass that when the Lamanites had come up,
    + that the people of Limhi began to fall upon them from their waiting places,
      and began to slay them.

**mosiah 23:37**

    But after Alma had shown them the way that led to the land of Nephi the Lamanites would not keep their promise;
    but they set guards round about the land of Helam, over Alma and his brethren.

    → with the cue:
    + But after Alma had shown them the way that led to the land of Nephi
    + the Lamanites would not keep their promise;
      but they set guards round about the land of Helam, over Alma and his brethren.

**mosiah 25:7**

    And now, when Mosiah had made an end of reading the records, his people who tarried in the land were struck with wonder and amazement.

    → with the cue:
    + And now, when Mosiah had made an end of reading the records,
    + his people who tarried in the land were struck with wonder and amazement.

**mosiah 26:14**

    And it came to pass that after he had poured out his whole soul to God, the voice of the Lord came to him, saying:

    → with the cue:
    + And it came to pass that after he had poured out his whole soul to God,
    + the voice of the Lord came to him, saying:

**alma 2:35**

    And it came to pass that when they had all crossed the river Sidon that the Lamanites and the Amlicites began to flee before them, notwithstanding they were so numerous that they could not be numbered.

    → with the cue:
    + And it came to pass that when they had all crossed the river Sidon
    + that the Lamanites and the Amlicites began to flee before them, notwithstanding they were so numerous that they could not be numbered.

**alma 10:12**

    And now, when Amulek had spoken these words the people began to be astonished, seeing there was more than one witness who testified of the things whereof they were accused,
    and also of the things which were to come, according to the spirit of prophecy which was in them.

    → with the cue:
    + And now, when Amulek had spoken these words
    + the people began to be astonished, seeing there was more than one witness who testified of the things whereof they were accused,
      and also of the things which were to come, according to the spirit of prophecy which was in them.

**alma 10:28**

    And now it came to pass that when Amulek had spoken these words the people cried out against him, saying:
    Now we know that this man is a child of the devil,
    for he hath lied unto us;
    for he hath spoken against our law.
    And now he says that he has not spoken against it.

    → with the cue:
    + And now it came to pass that when Amulek had spoken these words
    + the people cried out against him, saying:
      Now we know that this man is a child of the devil,
      for he hath lied unto us;
      for he hath spoken against our law.
      And now he says that he has not spoken against it.

**alma 11:46**

    Now, when Amulek had finished these words the people began again to be astonished,
    and also Zeezrom began to tremble.
    And thus ended the words of Amulek, or this is all that I have written.

    → with the cue:
    + Now, when Amulek had finished these words
    + the people began again to be astonished,
      and also Zeezrom began to tremble.
      And thus ended the words of Amulek, or this is all that I have written.

**alma 12:7**

    Now when Alma had spoken these words, Zeezrom began to tremble more exceedingly,
    for he was convinced more and more of the power of God;
    and he was also convinced that Alma and Amulek had a knowledge of him,
    for he was convinced that they knew the thoughts and intents of his heart;
    for power was given unto them that they might know of these things according to the spirit of prophecy.

    → with the cue:
    + Now when Alma had spoken these words,
    + Zeezrom began to tremble more exceedingly,
      for he was convinced more and more of the power of God;
      and he was also convinced that Alma and Amulek had a knowledge of him,
      for he was convinced that they knew the thoughts and intents of his heart;
      for power was given unto them that they might know of these things according to the spirit of prophecy.

**alma 12:19**

    Now it came to pass that when Alma had made an end of speaking these words, the people began to be more astonished;

    → with the cue:
    + Now it came to pass that when Alma had made an end of speaking these words,
    + the people began to be more astonished;

**alma 14:18**

    And when they had been cast into prison three days, there came many lawyers, and judges, and priests, and teachers, who were of the profession of Nehor;
    and they came in unto the prison to see them,
    and they questioned them about many words;
    but they answered them nothing.

    → with the cue:
    + And when they had been cast into prison three days,
    + there came many lawyers, and judges, and priests, and teachers, who were of the profession of Nehor;
      and they came in unto the prison to see them,
      and they questioned them about many words;
      but they answered them nothing.

**alma 14:25**

    And it came to pass that they all went forth and smote them, saying the same words, even until the last;
    and when the last had spoken unto them the power of God was upon Alma and Amulek,
    and they rose and stood upon their feet.

    → with the cue:
      And it came to pass that they all went forth and smote them, saying the same words, even until the last;
    + and when the last had spoken unto them
    + the power of God was upon Alma and Amulek,
      and they rose and stood upon their feet.

**alma 15:4**

    Now, when he heard that Alma and Amulek were in the land of Sidom, his heart began to take courage;
    and he sent a message immediately unto them, desiring them to come unto him.

    → with the cue:
    + Now, when he heard that Alma and Amulek were in the land of Sidom,
    + his heart began to take courage;
      and he sent a message immediately unto them, desiring them to come unto him.

**alma 15:11**

    And when Alma had said these words, Zeezrom leaped upon his feet,
    and began to walk;
    and this was done to the great astonishment of all the people;
    and the knowledge of this went forth throughout all the land of Sidom.

    → with the cue:
    + And when Alma had said these words,
    + Zeezrom leaped upon his feet,
      and began to walk;
      and this was done to the great astonishment of all the people;
      and the knowledge of this went forth throughout all the land of Sidom.

**alma 17:20**

    And as Ammon entered the land of Ishmael, the Lamanites took him
    and bound him,
    as was their custom to bind all the Nephites who fell into their hands, and carry them before the king;
    and thus it was left to the pleasure of the king to slay them, or to retain them in captivity, or to cast them into prison, or to cast them out of his land, according to his will and pleasure.

    → with the cue:
    + And as Ammon entered the land of Ishmael,
    + the Lamanites took him
      and bound him,
      as was their custom to bind all the Nephites who fell into their hands, and carry them before the king;
      and thus it was left to the pleasure of the king to slay them, or to retain them in captivity, or to cast them into prison, or to cast them out of his land, according to his will and pleasure.

**alma 17:27**

    Therefore, as Ammon and the servants of the king were driving forth their flocks to this place of water, behold, a certain number of the Lamanites, who had been with their flocks to water, stood
    and scattered the flocks of Ammon and the servants of the king,
    and they scattered them insomuch that they fled many ways.

    → with the cue:
    + Therefore, as Ammon and the servants of the king were driving forth their flocks to this place of water,
    + behold, a certain number of the Lamanites, who had been with their flocks to water, stood
      and scattered the flocks of Ammon and the servants of the king,
      and they scattered them insomuch that they fled many ways.

**alma 19:13**

    For as sure as thou livest, behold, I have seen my Redeemer;
    and he shall come forth, and be born of a woman,
    and he shall redeem all mankind who believe on his name.
    Now, when he had said these words, his heart was swollen within him,
    and he sunk again with joy;
    and the queen also sunk down, being overpowered by the Spirit.

    → with the cue:
      For as sure as thou livest, behold, I have seen my Redeemer;
      and he shall come forth, and be born of a woman,
      and he shall redeem all mankind who believe on his name.
    + Now, when he had said these words,
    + his heart was swollen within him,
      and he sunk again with joy;
      and the queen also sunk down, being overpowered by the Spirit.

**alma 20:1**

    And it came to pass that when they had established a church in that land, that king Lamoni desired that Ammon should go with him to the land of Nephi,
    that he might show him unto his father.

    → with the cue:
    + And it came to pass that when they had established a church in that land,
    + that king Lamoni desired that Ammon should go with him to the land of Nephi, that he might show him unto his father.

**alma 20:25**

    Now when Ammon had said these words, the king began to rejoice because of his life.

    → with the cue:
    + Now when Ammon had said these words,
    + the king began to rejoice because of his life.

**alma 22:8**

    And now when Aaron heard this, his heart began to rejoice,
    and he said:
    Behold, assuredly as thou livest, O king, there is a God.

    → with the cue:
    + And now when Aaron heard this,
    + his heart began to rejoice,
      and he said:
      Behold, assuredly as thou livest, O king, there is a God.

**alma 22:17**

    And it came to pass that when Aaron had said these words, the king did bow down before the Lord, upon his knees;
    yea, even he did prostrate himself upon the earth, and cried mightily, saying:

    → with the cue:
    + And it came to pass that when Aaron had said these words,
    + the king did bow down before the Lord, upon his knees;
      yea, even he did prostrate himself upon the earth, and cried mightily, saying:

**alma 23:4**

    And now it came to pass that when the king had sent forth this proclamation, that Aaron and his brethren went forth from city to city, and from one house of worship to another, establishing churches, and consecrating priests and teachers throughout the land among the Lamanites, to preach and to teach the word of God among them;
    and thus they began to have great success.

    → with the cue:
    + And now it came to pass that when the king had sent forth this proclamation,
    + that Aaron and his brethren went forth from city to city, and from one house of worship to another, establishing churches, and consecrating priests and teachers throughout the land among the Lamanites, to preach and to teach the word of God among them;
      and thus they began to have great success.

**alma 26:10**

    And it came to pass that when Ammon had said these words, his brother Aaron rebuked him, saying:
    Ammon, I fear that thy joy doth carry thee away unto boasting.

    → with the cue:
    + And it came to pass that when Ammon had said these words,
    + his brother Aaron rebuked him, saying:
      Ammon, I fear that thy joy doth carry thee away unto boasting.

**alma 29:10**

    And behold, when I see many of my brethren truly penitent, and coming to the Lord their God, then is my soul filled with joy;
    then do I remember what the Lord has done for me,
    yea, even that he hath heard my prayer;
    yea, then do I remember his merciful arm which he extended towards me.

    → with the cue:
    + And behold, when I see many of my brethren truly penitent, and coming to the Lord their God,
    + then is my soul filled with joy;
      then do I remember what the Lord has done for me,
      yea, even that he hath heard my prayer;
      yea, then do I remember his merciful arm which he extended towards me.

**alma 29:16**

    Now, when I think of the success of these my brethren my soul is carried away,
    even to the separation of it from the body,
    as it were, so great is my joy.

    → with the cue:
    + Now, when I think of the success of these my brethren
    + my soul is carried away,
      even to the separation of it from the body,
      as it were, so great is my joy.

**alma 30:50**

    Now when Alma had said these words, Korihor was struck dumb, that he could not have utterance, according to the words of Alma.

    → with the cue:
    + Now when Alma had said these words,
    + Korihor was struck dumb, that he could not have utterance, according to the words of Alma.

**alma 32:4**

    Now, as Alma was teaching and speaking unto the people upon the hill Onidah, there came a great multitude unto him, who were those of whom we have been speaking, of whom were poor in heart, because of their poverty as to the things of the world.

    → with the cue:
    + Now, as Alma was teaching and speaking unto the people upon the hill Onidah,
    + there came a great multitude unto him, who were those of whom we have been speaking, of whom were poor in heart, because of their poverty as to the things of the world.

**alma 42:10**

    Therefore, as they had become carnal, sensual, and devilish, by nature, this probationary state became a state for them to prepare;
    it became a preparatory state.

    → with the cue:
    + Therefore, as they had become carnal, sensual, and devilish, by nature,
    + this probationary state became a state for them to prepare;
      it became a preparatory state.

**alma 43:6**

    And now, as the Amalekites were of a more wicked and murderous disposition than the Lamanites were, in and of themselves, therefore, Zerahemnah appointed chief captains over the Lamanites,
    and they were all Amalekites and Zoramites.

    → with the cue:
    + And now, as the Amalekites were of a more wicked and murderous disposition than the Lamanites were, in and of themselves,
    + therefore, Zerahemnah appointed chief captains over the Lamanites,
      and they were all Amalekites and Zoramites.

**alma 44:10**

    And now when Zerahemnah had made an end of speaking these words, Moroni returned the sword and the weapons of war, which he had received, unto Zerahemnah, saying:
    Behold, we will end the conflict.

    → with the cue:
    + And now when Zerahemnah had made an end of speaking these words,
    + Moroni returned the sword and the weapons of war, which he had received, unto Zerahemnah, saying:
      Behold, we will end the conflict.

**alma 44:12**

    And now when Moroni had said these words, Zerahemnah retained his sword,
    and he was angry with Moroni,
    and he rushed forward that he might slay Moroni;
    but as he raised his sword, behold, one of Moroni's soldiers smote it
    even to the earth,
    and it broke by the hilt;
    and he also smote Zerahemnah that he took off his scalp
    and it fell to the earth.
    And Zerahemnah withdrew from before them into the midst of his soldiers.

    → with the cue:
    + And now when Moroni had said these words,
    + Zerahemnah retained his sword,
      and he was angry with Moroni,
      and he rushed forward that he might slay Moroni;
      but as he raised his sword, behold, one of Moroni's soldiers smote it
      even to the earth,
      and it broke by the hilt;
      and he also smote Zerahemnah that he took off his scalp
      and it fell to the earth.
      And Zerahemnah withdrew from before them into the midst of his soldiers.

**alma 46:21**

    And it came to pass that when Moroni had proclaimed these words, behold, the people came running together with their armor girded about their loins, rending their garments in token, or as a covenant, that they would not forsake the Lord their God; or, in other words, if they should transgress the commandments of God, or fall into transgression, and be ashamed to take upon them the name of Christ, the Lord should rend them even as they had rent their garments.

    → with the cue:
    + And it came to pass that when Moroni had proclaimed these words,
    + behold, the people came running together with their armor girded about their loins, rending their garments in token, or as a covenant, that they would not forsake the Lord their God; or, in other words, if they should transgress the commandments of God, or fall into transgression, and be ashamed to take upon them the name of Christ, the Lord should rend them even as they had rent their garments.

**alma 47:19**

    Now, when Lehonti was dead, the Lamanites appointed Amalickiah to be their leader and their chief commander.

    → with the cue:
    + Now, when Lehonti was dead,
    + the Lamanites appointed Amalickiah to be their leader and their chief commander.

**alma 47:22**

    But behold, as the king came out to meet him Amalickiah caused that his servants should go forth to meet the king.
    And they went and bowed themselves before the king, as if to reverence him because of his greatness.

    → with the cue:
    + But behold, as the king came out to meet him
    + Amalickiah caused that his servants should go forth to meet the king.
      And they went and bowed themselves before the king, as if to reverence him because of his greatness.

**alma 51:33**

    And it came to pass that when the night had come, Teancum and his servant stole forth and went out by night, and went into the camp of Amalickiah;
    and behold, sleep had overpowered them because of their much fatigue, which was caused by the labors and heat of the day.

    → with the cue:
    + And it came to pass that when the night had come,
    + Teancum and his servant stole forth and went out by night, and went into the camp of Amalickiah;
      and behold, sleep had overpowered them because of their much fatigue, which was caused by the labors and heat of the day.

**alma 52:38**

    And it came to pass that when the Lamanites had heard these words, their chief captains, all those who were not slain, came forth
    and threw down their weapons of war at the feet of Moroni,
    and also commanded their men that they should do the same.

    → with the cue:
    + And it came to pass that when the Lamanites had heard these words,
    + their chief captains, all those who were not slain, came forth
      and threw down their weapons of war at the feet of Moroni,
      and also commanded their men that they should do the same.

**alma 54:10**

    But, as the Lord liveth, our armies shall come upon you except ye withdraw,
    and ye shall soon be visited with death, for we will retain our cities and our lands;
    yea, and we will maintain our religion and the cause of our God.

    → with the cue:
    + But, But, as the Lord liveth,
    + our armies shall come upon you except ye withdraw,
      and ye shall soon be visited with death, for we will retain our cities and our lands;
      yea, and we will maintain our religion and the cause of our God.

**alma 55:8**

    And when it was evening Laman went to the guards who were over the Nephites,
    and behold, they saw him coming
    and they hailed him;
    but he saith unto them: Fear not;
    behold, I am a Lamanite.
    Behold, we have escaped from the Nephites,
    and they sleep;
    and behold we have taken of their wine and brought with us.

    → with the cue:
    + And when it was evening
    + Laman went to the guards who were over the Nephites,
      and behold, they saw him coming
      and they hailed him;
      but he saith unto them: Fear not;
      behold, I am a Lamanite.
      Behold, we have escaped from the Nephites,
      and they sleep;
      and behold we have taken of their wine and brought with us.

**alma 59:5**

    And it came to pass that while Moroni was thus making preparations to go against the Lamanites to battle, behold, the people of Nephihah, who were gathered together from the city of Moroni and the city of Lehi and the city of Morianton, were attacked by the Lamanites.

    → with the cue:
    + And it came to pass that while Moroni was thus making preparations to go against the Lamanites to battle,
    + behold, the people of Nephihah, who were gathered together from the city of Moroni and the city of Lehi and the city of Morianton, were attacked by the Lamanites.

**alma 62:1**

    And now it came to pass that when Moroni had received this epistle his heart did take courage, and was filled with exceedingly great joy because of the faithfulness of Pahoran, that he was not also a traitor to the freedom and cause of his country.

    → with the cue:
    + And now it came to pass that when Moroni had received this epistle
    + his heart did take courage, and was filled with exceedingly great joy because of the faithfulness of Pahoran, that he was not also a traitor to the freedom and cause of his country.

**helaman 5:24**

    And when they saw that they were encircled about with a pillar of fire,
    and that it burned them not, their hearts did take courage.

    → with the cue:
      And when they saw that they were encircled about with a pillar of fire,
    + and that it burned them not,
    + their hearts did take courage.

**helaman 5:27**

    And behold, when they had said these words, the earth shook exceedingly,
    and the walls of the prison did shake as if they were about to tumble to the earth;
    but behold, they did not fall.
    And behold, they that were in the prison were Lamanites and Nephites who were dissenters.

    → with the cue:
    + And behold, when they had said these words,
    + the earth shook exceedingly,
      and the walls of the prison did shake as if they were about to tumble to the earth;
      but behold, they did not fall.
      And behold, they that were in the prison were Lamanites and Nephites who were dissenters.

**helaman 5:41**

    And Aminadab said unto them:
    You must repent, and cry unto the voice, even until ye shall have faith in Christ, who was taught unto you by Alma, and Amulek, and Zeezrom;
    and when ye shall do this, the cloud of darkness shall be removed from overshadowing you.

    → with the cue:
      And Aminadab said unto them:
      You must repent, and cry unto the voice, even until ye shall have faith in Christ, who was taught unto you by Alma, and Amulek, and Zeezrom;
    + and when ye shall do this,
    + the cloud of darkness shall be removed from overshadowing you.

**helaman 6:1**

    And it came to pass that when the sixty and second year of the reign of the judges had ended, all these things had happened
    and the Lamanites had become, the more part of them, a righteous people, insomuch that their righteousness did exceed that of the Nephites, because of their firmness and their steadiness in the faith.

    → with the cue:
    + And it came to pass that when the sixty and second year of the reign of the judges had ended,
    + all these things had happened
      and the Lamanites had become, the more part of them, a righteous people, insomuch that their righteousness did exceed that of the Nephites, because of their firmness and their steadiness in the faith.

**helaman 7:6**

    Now this great iniquity had come upon the Nephites, in the space of not many years;
    and when Nephi saw it, his heart was swollen with sorrow within his breast;
    and he did exclaim in the agony of his soul:

    → with the cue:
      Now this great iniquity had come upon the Nephites, in the space of not many years;
    + and when Nephi saw it,
    + his heart was swollen with sorrow within his breast;
      and he did exclaim in the agony of his soul:

**helaman 8:1**

    And now it came to pass that when Nephi had said these words, behold, there were men who were judges, who also belonged to the secret band of Gadianton,
    and they were angry,
    and they cried out against him, saying unto the people:
    Why do ye not seize upon this man and bring him forth, that he may be condemned according to the crime which he has done?

    → with the cue:
    + And now it came to pass that when Nephi had said these words,
    + behold, there were men who were judges, who also belonged to the secret band of Gadianton,
      and they were angry,
      and they cried out against him, saying unto the people:
      Why do ye not seize upon this man and bring him forth, that he may be condemned according to the crime which he has done?

**helaman 9:1**

    Behold, now it came to pass that when Nephi had spoken these words, certain men who were among them ran to the judgment-seat;
    yea, even there were five who went,
    and they said among themselves, as they went:

    → with the cue:
    + Behold, now it came to pass that when Nephi had spoken these words,
    + certain men who were among them ran to the judgment-seat;
      yea, even there were five who went,
      and they said among themselves, as they went:

**helaman 14:20**

    But behold, as I said unto you concerning another sign, a sign of his death, behold, in that day that he shall suffer death the sun shall be darkened and refuse to give his light unto you; and also the moon and the stars; and there shall be no light upon the face of this land,
    even from the time that he shall suffer death, for the space of three days, to the time that he shall rise again from the dead.

    → with the cue:
    + But behold, as I said unto you concerning another sign, a sign of his death,
    + behold, in that day that he shall suffer death the sun shall be darkened and refuse to give his light unto you; and also the moon and the stars; and there shall be no light upon the face of this land,
      even from the time that he shall suffer death, for the space of three days, to the time that he shall rise again from the dead.

**3nephi 2:13**

    And it came to pass that before this thirteenth year had passed away the Nephites were threatened with utter destruction because of this war, which had become exceedingly sore.

    → with the cue:
    + And it came to pass that before this thirteenth year had passed away
    + the Nephites were threatened with utter destruction because of this war, which had become exceedingly sore.

**3nephi 11:12**

    And it came to pass that when Jesus had spoken these words the whole multitude fell to the earth;
    for they remembered that it had been prophesied among them that Christ should show himself unto them after his ascension into heaven.

    → with the cue:
    + And it came to pass that when Jesus had spoken these words
    + the whole multitude fell to the earth;
      for they remembered that it had been prophesied among them that Christ should show himself unto them after his ascension into heaven.

**3nephi 17:9**

    And it came to pass that when he had thus spoken, all the multitude, with one accord, did go forth with their sick and their afflicted, and their lame, and with their blind, and with their dumb, and with all them that were afflicted in any manner;
    and he did heal them every one as they were brought forth unto him.

    → with the cue:
    + And it came to pass that when he had thus spoken,
    + all the multitude, with one accord, did go forth with their sick and their afflicted, and their lame, and with their blind, and with their dumb, and with all them that were afflicted in any manner;
      and he did heal them every one as they were brought forth unto him.

**3nephi 17:14**

    And it came to pass that when they had knelt upon the ground, Jesus groaned within himself, and said:
    Father, I am troubled because of the wickedness of the people of the house of Israel.

    → with the cue:
    + And it came to pass that when they had knelt upon the ground,
    + Jesus groaned within himself, and said:
      Father, I am troubled because of the wickedness of the people of the house of Israel.

**3nephi 18:10**

    And when the disciples had done this, Jesus said unto them:
    Blessed are ye for this thing which ye have done,
    for this is fulfilling my commandments,
    and this doth witness unto the Father that ye are willing to do that which I have commanded you.

    → with the cue:
    + And when the disciples had done this,
    + Jesus said unto them:
      Blessed are ye for this thing which ye have done,
      for this is fulfilling my commandments,
      and this doth witness unto the Father that ye are willing to do that which I have commanded you.

**3nephi 18:38**

    And it came to pass that when Jesus had touched them all, there came a cloud
    and overshadowed the multitude that they could not see Jesus.

    → with the cue:
    + And it came to pass that when Jesus had touched them all,
    + there came a cloud and overshadowed the multitude that they could not see Jesus.

**3nephi 19:1**

    And now it came to pass that when Jesus had ascended into heaven, the multitude did disperse,
    and every man did take his wife and his children and did return to his own home.

    → with the cue:
    + And now it came to pass that when Jesus had ascended into heaven,
    + the multitude did disperse,
      and every man did take his wife and his children and did return to his own home.

**3nephi 19:15**

    And it came to pass that while the angels were ministering unto the disciples, behold, Jesus came and stood in the midst and ministered unto them.

    → with the cue:
    + And it came to pass that while the angels were ministering unto the disciples,
    + behold, Jesus came and stood in the midst and ministered unto them.

**3nephi 20:44**

    As many were astonished at thee--his visage was so marred, more than any man, and his form more than the sons of men--

    → with the cue:
    + As many were astonished at thee--
    + his visage was so marred, more than any man, and his form more than the sons of men--

**3nephi 21:8**

    And when that day shall come, it shall come to pass that kings shall shut their mouths;
    for that which had not been told them shall they see;
    and that which they had not heard shall they consider.

    → with the cue:
    + And when that day shall come,
    + it shall come to pass that kings shall shut their mouths;
      for that which had not been told them shall they see;
      and that which they had not heard shall they consider.

**4nephi 1:27**

    And it came to pass that when two hundred and ten years had passed away there were many churches in the land;
    yea, there were many churches which professed to know the Christ,
    and yet they did deny the more parts of his gospel, insomuch that they did receive all manner of wickedness, and did administer that which was sacred unto him
    to whom it had been forbidden because of unworthiness.

    → with the cue:
    + And it came to pass that when two hundred and ten years had passed away
    + there were many churches in the land;
      yea, there were many churches which professed to know the Christ,
      and yet they did deny the more parts of his gospel, insomuch that they did receive all manner of wickedness, and did administer that which was sacred unto him
      to whom it had been forbidden because of unworthiness.

**4nephi 1:45**

    And it came to pass that when three hundred years had passed away, both the people of Nephi and the Lamanites had become exceedingly wicked one like unto another.

    → with the cue:
    + And it came to pass that when three hundred years had passed away,
    + both the people of Nephi and the Lamanites had become exceedingly wicked one like unto another.

**4nephi 1:48**

    And it came to pass that when three hundred and twenty years had passed away, Ammaron, being constrained by the Holy Ghost, did hide up the records which were sacred--
    yea, even all the sacred records which had been handed down from generation to generation, which were sacred--even until the three hundred and twentieth year from the coming of Christ.

    → with the cue:
    + And it came to pass that when three hundred and twenty years had passed away,
    + Ammaron, being constrained by the Holy Ghost, did hide up the records which were sacred--
      yea, even all the sacred records which had been handed down from generation to generation, which were sacred--even until the three hundred and twentieth year from the coming of Christ.

**mormon 4:21**

    And when they had come the second time, the Nephites were driven and slaughtered with an exceedingly great slaughter;
    their women and their children were again sacrificed unto idols.

    → with the cue:
    + And when they had come the second time,
    + the Nephites were driven and slaughtered with an exceedingly great slaughter;
      their women and their children were again sacrificed unto idols.

**ether 2:4**

    And it came to pass that when they had come down into the valley of Nimrod the Lord came down and talked with the brother of Jared;
    and he was in a cloud,
    and the brother of Jared saw him not.

    → with the cue:
    + And it came to pass that when they had come down into the valley of Nimrod
    + the Lord came down and talked with the brother of Jared;
      and he was in a cloud,
      and the brother of Jared saw him not.

**ether 3:6**

    And it came to pass that when the brother of Jared had said these words, behold, the Lord stretched forth his hand
    and touched the stones one by one with his finger.
    And the veil was taken from off the eyes of the brother of Jared,
    and he saw the finger of the Lord;
    and it was as the finger of a man, like unto flesh and blood;
    and the brother of Jared fell down before the Lord, for he was struck with fear.

    → with the cue:
    + And it came to pass that when the brother of Jared had said these words,
    + behold, the Lord stretched forth his hand
      and touched the stones one by one with his finger.
      And the veil was taken from off the eyes of the brother of Jared,
      and he saw the finger of the Lord;
      and it was as the finger of a man, like unto flesh and blood;
      and the brother of Jared fell down before the Lord, for he was struck with fear.

**ether 3:13**

    And when he had said these words, behold, the Lord showed himself unto him, and said:
    Because thou knowest these things ye are redeemed from the fall;
    therefore ye are brought back into my presence;
    therefore I show myself unto you.

    → with the cue:
    + And when he had said these words,
    + behold, the Lord showed himself unto him, and said:
      Because thou knowest these things ye are redeemed from the fall;
      therefore ye are brought back into my presence;
      therefore I show myself unto you.

**ether 4:15**

    Behold, when ye shall rend that veil of unbelief which doth cause you to remain in your awful state of wickedness, and hardness of heart, and blindness of mind, then shall the great and marvelous things which have been hid up from the foundation of the world from you--
    yea, when ye shall call upon the Father in my name, with a broken heart and a contrite spirit, then shall ye know that the Father hath remembered the covenant which he made unto your fathers, O house of Israel.

    → with the cue:
    + Behold, when ye shall rend that veil of unbelief which doth cause you to remain in your awful state of wickedness, and hardness of heart, and blindness of mind,
    + then shall the great and marvelous things which have been hid up from the foundation of the world from you--
      yea, when ye shall call upon the Father in my name, with a broken heart and a contrite spirit, then shall ye know that the Father hath remembered the covenant which he made unto your fathers, O house of Israel.

**ether 6:7**

    And it came to pass that when they were buried in the deep there was no water that could hurt them,
    their vessels being tight like unto a dish,
    and also they were tight like unto the ark of Noah;
    therefore when they were encompassed about by many waters they did cry unto the Lord,
    and he did bring them forth again upon the top of the waters.

    → with the cue:
    + And it came to pass that when they were buried in the deep
    + there was no water that could hurt them,
      their vessels being tight like unto a dish,
      and also they were tight like unto the ark of Noah;
      therefore when they were encompassed about by many waters they did cry unto the Lord,
      and he did bring them forth again upon the top of the waters.

**ether 10:8**

    And when he had reigned for the space of forty and two years the people did rise up in rebellion against him;
    and there began to be war again in the land, insomuch that Riplakish was killed,
    and his descendants were driven out of the land.

    → with the cue:
    + And when he had reigned for the space of forty and two years
    + the people did rise up in rebellion against him;
      and there began to be war again in the land, insomuch that Riplakish was killed,
      and his descendants were driven out of the land.

**ether 12:26**

    And when I had said this, the Lord spake unto me, saying:
    Fools mock,
    but they shall mourn;
    and my grace is sufficient for the meek, that they shall take no advantage of your weakness;

    → with the cue:
    + And when I had said this,
    + the Lord spake unto me, saying:
      Fools mock,
      but they shall mourn;
      and my grace is sufficient for the meek, that they shall take no advantage of your weakness;

## S3 — a trailing comparison that paints a new picture — 17 verses

Each verse as it reads today, then with the cue. Lines marked **+** are new.

**2nephi 17:2**

    And it was told the house of David, saying:
    Syria is confederate with Ephraim.
    And his heart was moved, and the heart of his people, as the trees of the wood are moved with the wind.

    → with the cue:
      And it was told the house of David, saying:
      Syria is confederate with Ephraim.
    + And his heart was moved, and the heart of his people,
    + as the trees of the wood are moved with the wind.

**2nephi 21:9**

    They shall not hurt nor destroy in all my holy mountain,
    for the earth shall be full of the knowledge of the Lord, as the waters cover the sea.

    → with the cue:
      They shall not hurt nor destroy in all my holy mountain,
    + for the earth shall be full of the knowledge of the Lord,
    + as the waters cover the sea.

**2nephi 30:15**

    They shall not hurt nor destroy in all my holy mountain; for the earth shall be full of the knowledge of the Lord as the waters cover the sea.

    → with the cue:
    + They shall not hurt nor destroy in all my holy mountain; for the earth shall be full of the knowledge of the Lord
    + as the waters cover the sea.

**mosiah 17:17**

    Yea, and ye shall be smitten on every hand, and shall be driven and scattered to and fro, even as a wild flock is driven by wild and ferocious beasts.

    → with the cue:
    + Yea, and ye shall be smitten on every hand, and shall be driven and scattered to and fro,
    + even as a wild flock is driven by wild and ferocious beasts.

**alma 11:41**

    Therefore the wicked remain as though there had been no redemption made, except it be the loosing of the bands of death;
    for behold, the day cometh that all shall rise from the dead and stand before God, and be judged according to their works.

    → with the cue:
    + Therefore the wicked remain
    + as though there had been no redemption made,
    + except it be the loosing of the bands of death;
      for behold, the day cometh that all shall rise from the dead and stand before God, and be judged according to their works.

**alma 14:29**

    Now the people having heard a great noise came running together by multitudes to know the cause of it;
    and when they saw Alma and Amulek coming forth out of the prison,
    and the walls thereof had fallen to the earth,
    they were struck with great fear, and fled from the presence of Alma and Amulek even as a goat fleeth with her young from two lions;
    and thus they did flee from the presence of Alma and Amulek.

    → with the cue:
      Now the people having heard a great noise came running together by multitudes to know the cause of it;
      and when they saw Alma and Amulek coming forth out of the prison,
      and the walls thereof had fallen to the earth,
    + they were struck with great fear, and fled from the presence of Alma and Amulek
    + even as a goat fleeth with her young from two lions;
      and thus they did flee from the presence of Alma and Amulek.

**alma 36:22**

    Yea, methought I saw, even as our father Lehi saw,
    God sitting upon his throne, surrounded with numberless concourses of angels, in the attitude of singing and praising their God;
    yea, and my soul did long to be there.

    → with the cue:
    + Yea, methought I saw,
    + even as our father Lehi saw,
      God sitting upon his throne, surrounded with numberless concourses of angels, in the attitude of singing and praising their God;
      yea, and my soul did long to be there.

**alma 43:15**

    And it came to pass as the armies of the Lamanites had gathered together in the land of Antionum, behold, the armies of the Nephites were prepared to meet them in the land of Jershon.

    → with the cue:
    + And it came to pass as the armies of the Lamanites had gathered together in the land of Antionum,
    + behold, the armies of the Nephites were prepared to meet them in the land of Jershon.

**helaman 9:33**

    And then shall he tremble, and shall look pale, even as if death had come upon him.

    → with the cue:
    + And then shall he tremble, and shall look pale,
    + even as if death had come upon him.

**3nephi 4:29**

    May the Lord preserve his people in righteousness and in holiness of heart, that they may cause to be felled to the earth all who shall seek to slay them because of power and secret combinations, even as this man hath been felled to the earth.

    → with the cue:
    + May the Lord preserve his people in righteousness and in holiness of heart, that they may cause to be felled to the earth all who shall seek to slay them because of power and secret combinations,
    + even as this man hath been felled to the earth.

**3nephi 9:20**

    And ye shall offer for a sacrifice unto me a broken heart and a contrite spirit.
    And whoso cometh unto me with a broken heart and a contrite spirit,
    him will I baptize with fire and with the Holy Ghost, even as the Lamanites, because of their faith in me at the time of their conversion, were baptized with fire and with the Holy Ghost,
    and they knew it not.

    → with the cue:
      And ye shall offer for a sacrifice unto me a broken heart and a contrite spirit.
      And whoso cometh unto me with a broken heart and a contrite spirit,
    + him will I baptize with fire and with the Holy Ghost,
    + even as the Lamanites, because of their faith in me at the time of their conversion, were baptized with fire and with the Holy Ghost,
      and they knew it not.

**3nephi 10:4**

    O ye people of these great cities which have fallen, who are descendants of Jacob,
    yea, who are of the house of Israel,
    how oft have I gathered you as a hen gathereth her chickens under her wings, and have nourished you.

    → with the cue:
      O ye people of these great cities which have fallen, who are descendants of Jacob,
      yea, who are of the house of Israel,
    + how oft have I gathered you
    + as a hen gathereth her chickens under her wings,
    + and have nourished you.

**3nephi 10:5**

    And again, how oft would I have gathered you as a hen gathereth her chickens under her wings,
    yea, O ye people of the house of Israel, who have fallen;
    yea, O ye people of the house of Israel, ye that dwell at Jerusalem, as ye that have fallen;
    yea, how oft would I have gathered you as a hen gathereth her chickens,
    and ye would not.

    → with the cue:
    + And again, how oft would I have gathered you
    + as a hen gathereth her chickens under her wings,
      yea, O ye people of the house of Israel, who have fallen;
      yea, O ye people of the house of Israel, ye that dwell at Jerusalem, as ye that have fallen;
      yea, how oft would I have gathered you as a hen gathereth her chickens,
      and ye would not.

**3nephi 10:6**

    O ye house of Israel whom I have spared, how oft will I gather you as a hen gathereth her chickens under her wings, if ye will repent and return unto me with full purpose of heart.

    → with the cue:
    + O ye house of Israel whom I have spared, how oft will I gather you
    + as a hen gathereth her chickens under her wings, if ye will repent and return unto me with full purpose of heart.

**4nephi 1:31**

    Nevertheless, and notwithstanding all these miracles, the people did harden their hearts,
    and did seek to kill them, even as the Jews at Jerusalem sought to kill Jesus, according to his word.

    → with the cue:
      Nevertheless, and notwithstanding all these miracles, the people did harden their hearts,
    + and did seek to kill them,
    + even as the Jews at Jerusalem sought to kill Jesus, according to his word.

**4nephi 1:39**

    And it was because of the wickedness and abomination of their fathers, even as it was in the beginning.
    And they were taught to hate the children of God, even as the Lamanites were taught to hate the children of Nephi from the beginning.

    → with the cue:
      And it was because of the wickedness and abomination of their fathers, even as it was in the beginning.
    + And they were taught to hate the children of God,
    + even as the Lamanites were taught to hate the children of Nephi from the beginning.

**mormon 5:18**

    But now, behold, they are led about by Satan, even as chaff is driven before the wind,
    or as a vessel is tossed about upon the waves, without sail or anchor, or without anything wherewith to steer her;
    and even as she is, so are they.

    → with the cue:
    + But now, behold, they are led about by Satan,
    + even as chaff is driven before the wind,
      or as a vessel is tossed about upon the waves, without sail or anchor, or without anything wherewith to steer her;
      and even as she is, so are they.

