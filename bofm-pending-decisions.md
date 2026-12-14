# Pending Decisions — readers-bofm

Open decisions only, each Stan's to make; ruled ones are in [`bofm-decision-log.md`](bofm-decision-log.md), the convention in [`4-process/decisions-convention.md`](4-process/decisions-convention.md).
Next ID: **a92**.

---

## Open — Stan's to make

### a82 — Ship four switches that change 8 verses (G1_NP, M122_WHOLE, M119_BECAUSE, W315)

Asked in chat 2026-12-14; logged here 2026-12-14. atu-method's two review lenses: ship all four (round 3, 2893c10).
Test publish: words identical in every book, anchor registry clean, 0 ruled cases failing. Nothing in Mosiah 18 changes.

**Two verses: an address keeps its clause** (SEAM_G1_NP)
- **2 Ne 26:23.** Now: "For behold, my beloved brethren, / I say unto you that the Lord God worketh not in darkness." After: one line.
- **Moroni 7:15.** Now: "For behold, my brethren, / it is given unto you to judge, that ye may know good from evil;" After: "For behold, my brethren, it is given unto you to judge, / that ye may know good from evil;"

**Five verses: a long purpose clause gets its own line** (SEAM_M122_WHOLE: the 17-word limit now counts the whole
"that …" clause)
- **1 Ne 4:36.** Now: "…our flight into the wilderness, lest they should pursue us and destroy us." After: "…our flight into the
  wilderness, / lest they should pursue us and destroy us."
- **2 Ne 17:15.** Now: "Butter and honey shall he eat, that he may know to refuse the evil / and to choose the good." After: "Butter and
  honey shall he eat, / that he may know to refuse the evil / and to choose the good."
- **Mosiah 2:3.** Now: "…the firstlings of their flocks, that they might offer sacrifice / and burnt offerings…" After: "…the firstlings
  of their flocks, / that they might offer sacrifice / and burnt offerings…"
- **Alma 10:16.** Now: "…to question Amulek, that thereby they might make him cross his words, / or contradict…" After: "…to
  question Amulek, / that thereby they might make him cross his words, / or contradict…"
- **3 Ne 12:16.** Now: "…so shine before this people, that they may see your good works / and glorify your Father who is in heaven."
  After: "…so shine before this people, / that they may see your good works / and glorify your Father who is in heaven."

**One verse: a reason clause gets its own line** (SEAM_M119_BECAUSE)
- **1 Ne 2:12.** Now: "And they did murmur because they knew not the dealings of that God who had created them." After: "And they did
  murmur / because they knew not the dealings of that God who had created them."

**SEAM_W315** keeps a name and its title together ("Elijah the prophet", 3 Ne 25:5). That verse is held at its current
lines, so nothing visible changes.

**What else this does:** it adds a hold on Moroni 8:15, so that verse keeps its current lines. That verse's "because" clause
is a judgment call the lenses left to you, not to the switch. Eight other verses these switches reach stay as they are,
because they are already held.

**Recommendation: yes.** Answer "a82 yes" or "a82 no".

### a83 — Ship SEAM_W115C: two addresses split into their members (2 Ne 33:13, Mosiah 2:40)

Asked in chat 2026-12-14; logged here 2026-12-14. atu-method's two review lenses: ship (the address-member class, passed
in round 3; atu-method's own test run passed, recorded in its ship list at 8eba6c3). Built at 4736b46. Test publish
there: words identical in every book, anchor registry clean, 0 ruled cases failing. Nothing in Mosiah 18 changes.

- **2 Ne 33:13.** Now: "And now, my beloved brethren, all those who are of the house of Israel, / and all ye ends of the
  earth, …" After: "And now, my beloved brethren, / all those who are of the house of Israel, / and all ye ends of the
  earth, …"
- **Mosiah 2:40.** Now: "O, all ye old men, and also ye young men, and you little children who can understand my words, /
  for I have spoken plainly…" After: "O, all ye old men, / and also ye young men, / and you little children who can
  understand my words, / for I have spoken plainly…"

**What the fix stopped:** 3 Ne 10:5 ("O ye people of the house of Israel, ye that dwell at Jerusalem") no longer moves.
"ye that dwell at Jerusalem" renames the same people, so it is not a second person being addressed.

**Recommendation: yes.** It can ride with a82 in one publish. Answer "a83 yes" or "a83 no".

### a84 — Turn on SEAM_DENIED_LIST as a review list (moves no lines)

Logged 2026-12-14. Built at 0ce4072. atu-method's check (a3d71bf): with the switch on, no verse changes, its calibration
passed, and it listed 423 places in 212 verses for review.

What it lists: a "because" or "that …" purpose clause at the end of a sentence, sitting inside a "not" or inside reported
speech. An example is "I did **not** do it **because** I was afraid": does the "because" explain the doing or the not-doing?
Joining such a clause to its line can change the meaning, so the switch never joins anything. It only lists these places
for a reader to look at. The list stays private, because it names verses.

**Recommendation: yes.** It changes nothing on the site, and the list feeds the reading queue. Answer "a84 yes" or "a84 no".

### a85 — Ship SEAM_W121: a long reported "that"-clause after a verb of saying gets its own line (61 verses; 7 held)

Logged 2026-12-14. Built at 4756131. atu-method's two review lenses read every changed verse: ship with holds (atu-method
d4496e4, dc34bf6). The rule (w121 (b)): what someone said, commanded or prayed, reported as "that …", normally stays with
its verb; a long one may start its own line at the "that". Short ones stay joined.

Examples:
- **1 Ne 8:8.** Now: "…I began to pray unto the Lord that he would have mercy on me, according to the multitude of his
  tender mercies." After: "…I began to pray unto the Lord / that he would have mercy on me, according to the multitude of
  his tender mercies."
- **1 Ne 1:19.** Now: "and he testified that the things which he saw and heard, and also the things which he read in the
  book, manifested plainly…" After: "and he testified / that the things which he saw and heard, …"
- **Mosiah 18:24** (your test passage). Now: "And he also commanded them that the priests whom he had ordained should
  labor with their own hands for their support." After: "And he also commanded them / that the priests whom he had
  ordained should labor with their own hands for their support."

It reaches 67 verses (68 counted together with W315, which is in a82). **7 are held at their current lines** until four class fixes land (Alma 20:12, Alma 40:19, Ether
8:24, Mormon 3:17, Ether 15:5, Alma 9:23, 3 Ne 16:9). In Ether 8:24, for example, the switch would leave "when ye shall
see these things come among you" on the first line, away from what is commanded. atu-method's ship list counts **61
verses to change** across W121 and W315 together; the exact list is recomputed at the publish.

**Recommendation: yes, with the 7 holds.** Answer "a85 yes" or "a85 no".

### a86 — Ship SEAM_W252_OATH: keep the oath "as the Lord liveth, and as I live" on one line

Logged 2026-12-14. Built at de73495. atu-method's count matches (3 verse-bands in 2 verses; only the break inside the oath
moves). It follows the canon line that this oath "is one unit and stays on one line" (framework l.276).

- **1 Ne 4:32.** Now: "… / as the Lord liveth, / and as I live, / even so that …" After: "… / as the Lord liveth, and as I
  live, / even so that …"
- **1 Ne 3:15.** In the engine's own edition the oath joins its line ("As the Lord liveth, and as we live, we will not go
  down unto our father in the wilderness"). Your frozen gold governs that verse on the site, so readers keep your lines.

1 Ne 4 is still sealed in the gold study, so 4:32 becomes a blind test of this rule when you mark it.

**Recommendation: yes.** Answer "a86 yes" or "a86 no".

### a87 — When an old per-verse line fix disagrees with your newer ruling, which wins? (Alma 5:3)

Logged 2026-12-14. Raised by atu-method's check of SEAM_W320 (your w320 (b): a phrase that interrupts a subject and its verb gets its own line).

The edition keeps an older file of per-verse line fixes, `overrides.json`. Its line for Alma 5:3 keeps the whole opening together:
- **overrides.json:** "I, Alma, having been consecrated by my father, Alma, to be a high priest over the church of God, he having power and authority from God to do these things,"
- **Under w320 (b):** "I, Alma, / having been consecrated by my father, Alma, to be a high priest over the church of God, / he having power …"

The switch reads your own override list (stan-overrides.json), not this older file. atu-method said not to settle the question inside a switch. Under m191, only your gold lines and your numbered rulings bind; per-verse fixes are evidence. Read that way, your ruling wins and the old fix gives way.

When W320 ships, Alma 5:3 is held at its current lines until you answer.

**Recommendation: the ruling wins.** Answer "a87 ruling" to let your newer ruling replace the old fix (Alma 5:3 goes "I, Alma, / having been consecrated …"). Answer "a87 override" to keep the old per-verse fixes ahead of newer rulings.

### a88 — Ship SEAM_W321: after "I know" / "I fear", a long "that"-clause opening with "if" or "because" gets its own line (6 verses)

Logged 2026-12-14. Your ruling w321 (b). Built at 02f55c6. atu-method's measurement: ship.
- **Test publish:** words identical in every book; anchor registry clean; 0 ruled cases failing; nothing in Mosiah 18 changes.
- **The rule:** after a verb of knowing or thinking ("know", "fear", "suppose", "remember" and the rest of the framework's
  list), a "that"-clause that opens with its own "if", "unless", "because" or "inasmuch as" clause starts a new line at
  "that", when the joined line would run past 15 words. A shorter line stays joined.

The six verses that change on the site:
- **Jacob 3:8.** Now: "O my brethren, I fear that unless ye shall repent of your sins that their skins will be whiter than
  yours," After: "O my brethren, I fear / that unless ye shall repent of your sins that their skins will be whiter than
  yours,"
- **Alma 8:12.** Now: "And now we know that because we are not of thy church we know that thou hast no power over us;"
  After: "And now we know / that because we are not of thy church we know that thou hast no power over us;"
- **2 Ne 4:5.** Now: "for behold, I know that if ye are brought up in the way ye should go ye will not depart from it."
  After: "for behold, I know / that if ye are brought up in the way ye should go ye will not depart from it."
- **Alma 36:30.** Now: "for ye ought to know as I do know, that inasmuch as ye shall keep the commandments of God ye shall
  prosper in the land; / and ye ought to know also, that inasmuch as ye will not keep …" After: "for ye ought to know as I
  do know, / that inasmuch as ye shall keep the commandments of God ye shall prosper in the land; / and ye ought to know
  also, / that inasmuch as ye will not keep …"
- **3 Ne 4:16.** Now: "for they did suppose that if they should cut off the people of Nephi from their lands," After:
  "for they did suppose / that if they should cut off the people of Nephi from their lands,"
- **Ether 12:35.** Now: "Wherefore, I know by this thing which thou hast said, that if the Gentiles have not charity, because
  of our weakness, that thou wilt prove them," After: "Wherefore, I know by this thing which thou hast said, / that if the
  Gentiles have not charity, because of our weakness, that thou wilt prove them,"

**What else this does:** the engine reaches 13 verses. The other 7 keep their current lines, because a pin or a hold
already covers them.

**Recommendation: yes.** Answer "a88 yes" or "a88 no".

### a89 — Ship SEAM_W320 and SEAM_W324: words that interrupt a subject and its verb get their own line

Logged 2026-12-14. Your rulings w320 (b), w324 (b) and w325 (a). Built at 9f9e01d and 4d37e92. atu-method's three lenses
(atomicity, over-merge, rule fidelity): W320 ship with holds; W324 ship with one hold.
- **W320:** a phrase between a subject and its verb ("being …", "having …") gets its own line.
- **W324:** so does a describing relative ("who was the chief judge"). Two or more in a row share one line (w325 (a)).
- **Reach:** W320 moves 52 verses, W324 about 18. Most are already pinned or held, so they keep their current lines.
  About 17 W320 verses and 4 W324 verses change on the site; the exact list is recomputed at the publish.

Examples from verses on no list:
- **Alma 3:22.** Now: "Now Alma himself being afflicted with a wound did not go up to battle …" After: "Now Alma himself /
  being afflicted with a wound / did not go up to battle …"
- **1 Ne 18:19.** Now: "And Jacob and Joseph also, being young, having need of much nourishment, were grieved …" After:
  "And Jacob and Joseph also, / being young, having need of much nourishment, / were grieved …"
- **Helaman 1:21.** Now: "And it came to pass that Pacumeni, who was the chief judge, did flee before Coriantumr," After:
  "And it came to pass that Pacumeni, / who was the chief judge, / did flee before Coriantumr,"
- **3 Ne 2:9.** Now: "And Nephi, who was the father of Nephi, who had the charge of the records, did not return …" After:
  "And Nephi, / who was the father of Nephi, who had the charge of the records, / did not return …"

**Held at their current lines** (they keep today's lines until a fix or your ruling):
- Alma 2:30: "cried, saying:" would be a two-word line.
- Mosiah 17:4: "And he" would be a one-word line. The wiki is answering the lone-pronoun question.
- Alma 19:31 and Alma 43:23: the parse is wrong there (lever 2).
- Alma 5:3: waits on a87.
- 2 Ne 6:8: a relative inside another relative. The wiki filed this for you as w326.

**Not yet done:** the test publish runs at ship. Two wiki readings these switches use are still in the wiki's audit: the
bare-subject give-way and the group-name answer. If the audit reverses either, the fix lands before the publish.

**Recommendation: yes, with the holds.** Answer "a89 yes" or "a89 no".

### a90 — Ship SEAM_SPEECHFRAME_TREE: the speech-frame bar stops firing where the next line isn't what the frame says

Logged 2026-12-14. Built at db1aeb0, a fix of the bar's own rule (no new ruling). atu-method's lens: ship with holds.
- **What it fixes:** the bar keeps a verb of saying or knowing ("said", "know") on the same line as what it says. It read
  the line rather than the sentence, so it also fired where the next line is something else, e.g. "when he had said this /
  he fell unto the earth" (Alma 18:42). Now it checks the sentence's structure.
- **Reach:** atu-method counts 15 verses per band; most are pinned or held and keep their lines. Free verses that change:
  2 Ne 29:9 and Alma 18:42 (the silent band). Three more are held, below.

Example from a verse on no list:
- **2 Ne 29:9.** Now: "And because that I have spoken one word ye need not suppose that I cannot speak another; for my
  work is not yet finished;" After: "And because that I have spoken one word ye need not suppose that I cannot speak
  another; / for my work is not yet finished;"

**Held at their current lines** (they keep today's lines until a fix lands):
- Alma 22:35 "And now I, after having said this, / return again": a short after-clause should join (w288 (c)), and no
  line may end on a bare "I" (m117); the engine doesn't yet apply that on ordinary lines. Class fix owed.
- 3 Ne 11:28 "And according as I have commanded you / thus shall ye baptize.": a short "as … thus" opening should join
  (FW-KEEP-JD); the join detector misses "according as". Class fix owed.
- 3 Ne 10:17 "And these things which testify of us, / are they not written …": the wiki reads this break as allowed (a
  topic set out first, then picked up by "they", as in Alma 17:37; w128 (i)). It stays held only until the wiki's own audit
  of that reading reports, then it is released and ships as the switch lays it out.

**Recommendation: yes, with the holds.** Answer "a90 yes" or "a90 no".

### a91 — Ship SEAM_W322: "and also X" gets its own line when it brings something new (answer after you rule w328)

Logged 2026-12-14. Your ruling w322 (b). Built at 5ebbb7b and 6c983d9 (with SEAM_W322B's fixes). atu-method's lenses:
both builds ship once w328 is ruled; it must come first, because two of the canon's examples (1 Ne 4:21, 1 Ne 15:14) are
reconciled by whichever option you pick there.
- **What it does:** in "X, and also Y", Y gets its own line when it carries something of its own (an of-phrase, a
  "which …" clause); a short Y joins the line before. Not touched: "both … and also", a "yea, and also …" line, and an
  "and also" inside an opening phrase or a subject.
- **w328 decides which build ships:**
  - **(b), the "and also" part alone decides:** about 33 verses change (36 in the silent band).
  - **(a), both parts must carry something:** about 18 verses change (19 silent). Some current breaks are joined instead:
    Mosiah 27:21 "for his son, / and also for those that were with him" and Alma 61:3 become one line each.

Examples from verses on no list:
- **1 Ne 12:14 (b only).** Now: "Behold thy seed, and also the seed of thy brethren." After: "Behold thy seed, / and also
  the seed of thy brethren."
- **Alma 2:38 (b only).** Now: "and were devoured by those beasts and also the vultures of the air;" After: "and were
  devoured by those beasts / and also the vultures of the air;"
- **Helaman 4:21 (both builds, silent band).** Now: "Yea, they began to remember the prophecies of Alma, and also the
  words of Mosiah;" After: "Yea, they began to remember the prophecies of Alma, / and also the words of Mosiah;"

**Held at their current lines:** 3 Ne 19:25, Alma 31:32 and Alma 18:35 (the parse may attach a word wrongly; lever 2).
Under (a) they don't move anyway.

**Before the ship I re-read:** two short new lines, Helaman 16:21 "and also servants unto them," and Ether 12:16 "and also
those who were after." (about 8 syllables each; they pass the rules).

**Not yet in:** a fix that lets W322 see a site when a separate clause follows (1 Ne 3:3's shape) is built and in checks;
if it clears, its added verses join this ship and the counts above are updated here.

**Recommendation: yes - after w328, ship the build that matches your ruling, with the holds.** Answer "a91 yes" or
"a91 no".

---


