# SEAM_LINEEND_LONE reach: a line never ends on a lone relative / interrogative word or a stand-alone yea whose clause follows (2026-12-05)

For atu-method's two-lens gate. **Default off; not shipped.** Canon: FW-BAR-LINEEND ("end a line right after … a relative
or interrogative word on its own (for example *which, whom, whose, what, who, whosoever, whither, wherein*) … when its
word, phrase or clause is still to come") and FW-SEAM-SE ("before a stand-alone *yea* … The word stays on the line of the
clause it opens"). The class: 13 published lines found structurally by `5-machinery/scripts/class_size_asyndetic_conj.py`
part (2) (1 Ne 15:14 how; 2 Ne 7:4 how; 2 Ne 28:21 yea; 2 Ne 30:4 how; Mosiah 21:31 whither; Alma 7:12 how; Alma 39:17
why; Alma 58:34 why; Hel 10:4 how; 3 Ne 6:17 whithersoever; 3 Ne 14:11 how; 3 Ne 16:1 whither; Moroni 1:3 whithersoever).
In all 13 the word's clause is still to come (its head is on the next line); none was dropped.

## Why the shipped bar misses them

- `seam_sim.py` `line_end_reason` (SEAM_LINE_END, shipped) reads "a relative word on its own" from a word list,
  `_L73_REL` (seam_sim.py:5206: which, whom, whose, what, who, whosoever, whither, wherein, whoso, whatsoever, whence). *how*,
  *why* and *whithersoever* are not on it, so 2 Ne 30:4, Alma 39:17, Alma 58:34, Hel 10:4 and Moroni 1:3 pass.
  `grammar_bar`'s own relative check (seam_sim.py:1743) is a shorter list still (which, whom, whose, what, who).
- *yea*: `grammar_bar`'s interjection ruling (seam_sim.py:1815, `last in ("behold", "yea")`) bars only the engine's OWN
  seams. 2 Ne 28:21's "yea, / Zion prospereth" is a generator input break (v4-assembled), which the engine never
  re-examines; `line_end_reason` has no yea class (only "a lone behold").
- The other seven (1 Ne 15:14, 2 Ne 7:4, Mosiah 21:31, Alma 7:12, 3 Ne 6:17, 3 Ne 14:11, 3 Ne 16:1) are already laid out
  whole by the default engine (SEAM_LINE_END catches *whither*; the rest are not input breaks on the folded parse). Their
  published line ends survive only because all seven are on `5-machinery/scripts/ud-fold-held.txt` (3 Ne 6:17 also
  DASH_HELD): they leave the published text when the UD fold's gate releases them, with or without this switch.

## The rule (structural; no word list, no punctuation)

`lone_end_reason` (seam_sim.py, beside `line_end_reason`): the line's last word has no word of its own, its head lies after
the break in the same sentence, and no other word of its head's subtree is on that line except a coordinator. Then
(a) an `advmod` whose head opens a dependent clause (relation ccomp / csubj / advcl / acl / xcomp, or a `mark` of its own)
is a relative or interrogative word cut from its clause - the lines join and the engine lays the line out again (as
SEAM_LINE_END does); (b) an `INTJ` `discourse` word is the S-e word - it moves to the head of the next line. Hooked in
`grammar_bar` (the engine's own seams) and as `lone_end_join` on the input's breaks (`_simulate_inner`, after
`line_end_join`). The grammar_bar hook alone changes none of the 13: every reached site is an input break. In this build it
barred no engine seam anywhere (every changed verse below is an input break; the build's lineend-lone list).

The coordinator allowance brings in one site outside the 13: Hel 2:8 "and how / that it was his object to murder" (part
(2) skipped it because "and" hangs on the clause).

## Calibration (seam_sim.calibrate_new, under the switch; the full run passes every calibration)

- Must-find (14): the detector fires at each published break (the 13 and Hel 2:8), and with the switch on no line of the
  verse ends on the word, in either band; 2 Ne 28:21 lays out "All is well in Zion;" / "yea, Zion prospereth," in both.
- Must-not, real: Mosiah 2:24 "therefore, / of what have ye to boast?" (a conjunctive adverb opening a main clause, not a
  dependent one - Stan's flag there is the parse's, part (1)); 2 Ne 26:25 and Alma 5:25 "I say unto you, Nay; /" (an
  interjection that ends its clause: its head *say* is before) - detector silent, layout on = off in both bands.
- Must-not, planted: a wh-adverb whose head is before the break ("they knew not whither / and they went"); Alma 37:12's
  tree with a break planted at "if I only / say" (the clause has begun on the line). Planted control: "whither / they had
  fled" fires.

## Reach (default build vs SEAM_LINEEND_LONE=1, both bands; `5-machinery/scripts/lineend_lone_reach.py`)

"held" = on ud-fold-held.txt (published lines kept until the fold's gate). Skousen: counts only (his positions are a
third-party arrangement; the marked copy is kept outside git).

- oral: 7 verses changed (3 held); breaks removed 7 (in the published text 7), added 2 (in the published text 0); Skousen breaks at 0 of the removed and 1 of the added (9 breaks with his lines)
- silent: 7 verses changed (3 held); breaks removed 7 (in the published text 7), added 2 (in the published text 1); Skousen breaks at 0 of the removed and 2 of the added (9 breaks with his lines)

### oral: 2nephi 28:21 (held: UD fold)

- published: And others will he pacify, and lull them away into carnal security, that they will say: / All is well in Zion; yea, / Zion prospereth, / all is well / --and thus the devil cheateth their souls, / and leadeth them away carefully down to hell.
- off: And others will he pacify, and lull them away into carnal security, / that they will say: / All is well in Zion; yea, / Zion prospereth, / all is well / --and thus the devil cheateth their souls, / and leadeth them away carefully down to hell.
- on: And others will he pacify, and lull them away into carnal security, / that they will say: / All is well in Zion; / yea, Zion prospereth, / all is well / --and thus the devil cheateth their souls, / and leadeth them away carefully down to hell.
- break removed at 'in Zion; yea, / Zion prospereth, all': in the published text yes
- break added at 'well in Zion; / yea, Zion prospereth,': in the published text no

### oral: 2nephi 30:4

- published: And then shall the remnant of our seed know concerning us, how / that we came out from Jerusalem, / and that they are descendants of the Jews.
- off: And then shall the remnant of our seed know concerning us, how / that we came out from Jerusalem, / and that they are descendants of the Jews.
- on: And then shall the remnant of our seed know concerning us, how that we came out from Jerusalem, / and that they are descendants of the Jews.
- break removed at 'concerning us, how / that we came': in the published text yes

### oral: alma 39:17 (held: UD fold)

- published: And now I will ease your mind somewhat on this subject. / Behold, you marvel why / these things should be known so long beforehand. / Behold, I say unto you, is not a soul at this time as precious unto God as a soul / will be at the time of his coming?
- off: And now I will ease your mind somewhat on this subject. / Behold, you marvel why / these things should be known so long beforehand. / Behold, I say unto you, is not a soul at this time as precious unto God as a soul will be at the time of his coming?
- on: And now I will ease your mind somewhat on this subject. / Behold, you marvel why these things should be known so long beforehand. / Behold, I say unto you, is not a soul at this time as precious unto God as a soul will be at the time of his coming?
- break removed at 'you marvel why / these things should': in the published text yes

### oral: alma 58:34

- published: Now we do not know the cause that the government does not grant us more strength; / neither do those men who came up unto us know why / we have not received greater strength.
- off: Now we do not know the cause that the government does not grant us more strength; / neither do those men who came up unto us know why / we have not received greater strength.
- on: Now we do not know the cause that the government does not grant us more strength; / neither do those men who came up unto us know why we have not received greater strength.
- break removed at 'us know why / we have not': in the published text yes

### oral: helaman 2:8

- published: And when the servant of Helaman had known all the heart of Kishkumen, / and how / that it was his object to murder, / and also that it was the object of all those who belonged to his band to murder, and to rob, / and to gain power, / (and this was their secret plan, and their combination) / the servant of Helaman said unto Kishkumen: / Let us go forth unto the judgment-seat.
- off: And when the servant of Helaman had known all the heart of Kishkumen, / and how / that it was his object to murder, / and also that it was the object of all those who belonged to his band to murder, and to rob, / and to gain power, / (and this was their secret plan, and their combination) / the servant of Helaman said unto Kishkumen: / Let us go forth unto the judgment-seat.
- on: And when the servant of Helaman had known all the heart of Kishkumen, / and how that it was his object to murder, / and also that it was the object of all those who belonged to his band to murder, and to rob, / and to gain power, / (and this was their secret plan, and their combination) / the servant of Helaman said unto Kishkumen: / Let us go forth unto the judgment-seat.
- break removed at 'Kishkumen, and how / that it was': in the published text yes

### oral: helaman 10:4 (held: UD fold)

- published: Blessed art thou, Nephi, for those things which thou hast done; / for I have beheld how / thou hast with unwearyingness / declared the word, which I have given unto thee, unto this people. / And thou hast not feared them, / and hast not sought thine own life, / but hast sought my will, / and to keep my commandments.
- off: Blessed art thou, Nephi, for those things which thou hast done; / for I have beheld how / thou hast with unwearyingness declared the word, which I have given unto thee, unto this people. / And thou hast not feared them, / and hast not sought thine own life, / but hast sought my will, / and to keep my commandments.
- on: Blessed art thou, Nephi, for those things which thou hast done; / for I have beheld how thou hast with unwearyingness declared the word, which I have given unto thee, unto this people. / And thou hast not feared them, / and hast not sought thine own life, / but hast sought my will, / and to keep my commandments.
- break removed at 'have beheld how / thou hast with': in the published text yes

### oral: moroni 1:3

- published: And I, Moroni, will not deny the Christ; / wherefore, I wander whithersoever / I can for the safety of mine own life.
- off: And I, Moroni, will not deny the Christ; / wherefore, I wander whithersoever / I can for the safety of mine own life.
- on: And I, Moroni, will not deny the Christ; / wherefore, I wander whithersoever I can / for the safety of mine own life.
- break removed at 'I wander whithersoever / I can for': in the published text yes
- break added at 'whithersoever I can / for the safety': in the published text no

### silent: 2nephi 28:21 (held: UD fold)

- published: And others will he pacify, and lull them away into carnal security, that they will say: / All is well in Zion; yea, / Zion prospereth, / all is well / --and thus the devil cheateth their souls, / and leadeth them away carefully down to hell.
- off: And others will he pacify, and lull them away into carnal security, / that they will say: / All is well in Zion; yea, / Zion prospereth, / all is well / --and thus the devil cheateth their souls, and leadeth them away carefully down to hell.
- on: And others will he pacify, and lull them away into carnal security, / that they will say: / All is well in Zion; / yea, Zion prospereth, / all is well / --and thus the devil cheateth their souls, and leadeth them away carefully down to hell.
- break removed at 'in Zion; yea, / Zion prospereth, all': in the published text yes
- break added at 'well in Zion; / yea, Zion prospereth,': in the published text no

### silent: 2nephi 30:4

- published: And then shall the remnant of our seed know concerning us, how / that we came out from Jerusalem, / and that they are descendants of the Jews.
- off: And then shall the remnant of our seed know concerning us, how / that we came out from Jerusalem, and that they are descendants of the Jews.
- on: And then shall the remnant of our seed know concerning us, how that we came out from Jerusalem, / and that they are descendants of the Jews.
- break removed at 'concerning us, how / that we came': in the published text yes
- break added at 'out from Jerusalem, / and that they': in the published text yes

### silent: alma 39:17 (held: UD fold)

- published: And now I will ease your mind somewhat on this subject. / Behold, you marvel why / these things should be known so long beforehand. / Behold, I say unto you, is not a soul at this time as precious unto God as a soul / will be at the time of his coming?
- off: And now I will ease your mind somewhat on this subject. / Behold, you marvel why / these things should be known so long beforehand. / Behold, I say unto you, is not a soul at this time as precious unto God as a soul will be at the time of his coming?
- on: And now I will ease your mind somewhat on this subject. / Behold, you marvel why these things should be known so long beforehand. / Behold, I say unto you, is not a soul at this time as precious unto God as a soul will be at the time of his coming?
- break removed at 'you marvel why / these things should': in the published text yes

### silent: alma 58:34

- published: Now we do not know the cause that the government does not grant us more strength; / neither do those men who came up unto us know why / we have not received greater strength.
- off: Now we do not know the cause that the government does not grant us more strength; / neither do those men who came up unto us know why / we have not received greater strength.
- on: Now we do not know the cause that the government does not grant us more strength; / neither do those men who came up unto us know why we have not received greater strength.
- break removed at 'us know why / we have not': in the published text yes

### silent: helaman 2:8

- published: And when the servant of Helaman had known all the heart of Kishkumen, / and how / that it was his object to murder, / and also that it was the object of all those who belonged to his band to murder, and to rob, / and to gain power, / (and this was their secret plan, and their combination) / the servant of Helaman said unto Kishkumen: / Let us go forth unto the judgment-seat.
- off: And when the servant of Helaman had known all the heart of Kishkumen, / and how / that it was his object to murder, / and also that it was the object of all those who belonged to his band to murder, and to rob, / and to gain power, / (and this was their secret plan, and their combination) / the servant of Helaman said unto Kishkumen: / Let us go forth unto the judgment-seat.
- on: And when the servant of Helaman had known all the heart of Kishkumen, / and how that it was his object to murder, / and also that it was the object of all those who belonged to his band to murder, and to rob, / and to gain power, / (and this was their secret plan, and their combination) / the servant of Helaman said unto Kishkumen: / Let us go forth unto the judgment-seat.
- break removed at 'Kishkumen, and how / that it was': in the published text yes

### silent: helaman 10:4 (held: UD fold)

- published: Blessed art thou, Nephi, for those things which thou hast done; / for I have beheld how / thou hast with unwearyingness / declared the word, which I have given unto thee, unto this people. / And thou hast not feared them, / and hast not sought thine own life, / but hast sought my will, / and to keep my commandments.
- off: Blessed art thou, Nephi, for those things which thou hast done; / for I have beheld how / thou hast with unwearyingness declared the word, which I have given unto thee, unto this people. / And thou hast not feared them, and hast not sought thine own life, / but hast sought my will, and to keep my commandments.
- on: Blessed art thou, Nephi, for those things which thou hast done; / for I have beheld how thou hast with unwearyingness declared the word, which I have given unto thee, unto this people. / And thou hast not feared them, and hast not sought thine own life, / but hast sought my will, and to keep my commandments.
- break removed at 'have beheld how / thou hast with': in the published text yes

### silent: moroni 1:3

- published: And I, Moroni, will not deny the Christ; / wherefore, I wander whithersoever / I can for the safety of mine own life.
- off: And I, Moroni, will not deny the Christ; / wherefore, I wander whithersoever / I can for the safety of mine own life.
- on: And I, Moroni, will not deny the Christ; / wherefore, I wander whithersoever I can for the safety of mine own life.
- break removed at 'I wander whithersoever / I can for': in the published text yes
## For the gate's read (flagged, not fixed)

- Hel 10:4 (both bands): the join leaves one 19-word line, "for I have beheld how thou hast with unwearyingness declared
  the word, which I have given unto thee, unto this people." - the engine finds no seam it will take; published had three.
- Moroni 1:3 (oral): the joined line is re-split at "whithersoever I can / for the safety of mine own life" (an oblique of
  *wander*, not of *can*) - a new break in neither the published text nor Skousen's.
- Alma 30:44 "The scriptures are laid before thee, yea, / and all things denote": the parse hangs this yea on *laid* (before
  the break), so the rule does not reach it; if the yea opens "and all things denote" the tree is wrong - a parse-audit
  case, not this switch's.
- Three of the seven changed verses are UD-fold held (2 Ne 28:21, Alma 39:17, Hel 10:4): shipping the switch changes the
  published text only at 2 Ne 30:4, Alma 58:34, Moroni 1:3 and Hel 2:8 until the fold's gate releases the held verses.
- Default build unchanged: everything is behind the switch (built and diffed against 2a4d3ce's engine, both bands).
