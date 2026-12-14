# Pending Decisions — readers-bofm

Open decisions only, each Stan's to make; ruled ones are in [`bofm-decision-log.md`](bofm-decision-log.md), the convention in [`4-process/decisions-convention.md`](4-process/decisions-convention.md).
Next ID: **a92**.

---

## Open — Stan's to make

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

**Your reaction (2026-12-14):** "the 'bond' between verbs of knowing feels stronger than saying; some of those verses feel
ok, but others feel overbroken."

**My reaction: you are right, and the line is sharp.** Two of the six keep a real line before "that": Alma 36:30 ("ye ought
to know as I do know,") and Ether 12:35 ("I know by this thing which thou hast said,"). The other four leave the verb
alone with its subject: "O my brethren, I fear" (Jacob 3:8), "And now we know" (Alma 8:12), "for behold, I know"
(2 Ne 4:5), "for they did suppose" (3 Ne 4:16). A saying verb names an event: someone spoke to someone, and the words
are a second voice. "I know" names no event; what is known is the whole content of the knowing. Cut it off and the
first line says nothing. That is your standing rule that a long line that completes the thought beats a fragment.

**Recommendation changed: not as built.** Narrow it first: take the break at "that" only where the knowing verb has words
of its own before "that" (a comparison like "as I do know", a means phrase like "by this thing"). An address, "behold",
"now" or a connective doesn't count. Then Alma 36:30 and Ether 12:35 change and the other four stay whole. This changes
your w321 (b), so it goes to atu-method to write first. Answer "a88 narrow" (build that and bring it back), "a88 no", or
"a88 yes" (ship as built).

**atu-method's wording for "a88 narrow" (2026-12-14), the exact text you would be ruling:** "w321 (b) applies only where
the knowing verb carries a dependent of its own before *that*: an object, an oblique, an adverbial clause or a complement
(Alma 36:30 *ye ought to know as I do know, / that inasmuch*; Ether 12:35 *I know by this thing which thou hast said, /
that if*). A bare knowing verb, with nothing of its own before *that* but an address, a discourse *behold*, *now* or a
connective, stays with its content clause at any length: a long line that completes the thought beats a bare-verb
fragment (Stan, a88, 2026-12-14: "the bond between verbs of knowing feels stronger than saying")."

atu-nlp-wiki (2026-12-14) finds the grounds sound (moderate). It adds two build details, neither of which changes which
verses move:
- A subject, a helping verb, "now", "behold", "for" and "and" never count as the verb's own words.
- A "this" that the that-clause then spells out ("I know this, that …") doesn't count either. It is a different shape and
  gets its own reading.

### a89 — Ship SEAM_W320 and SEAM_W324: words that interrupt a subject and its verb get their own line

Logged 2026-12-14; updated the same day for 1eca592. Your rulings w320 (b), w324 (b), w325 (a), and since then w326 (b)
and w327 (b), all built at 1eca592. atu-method's lenses on 1eca592: ship with three holds (below).
- **W320:** a phrase between a subject and its verb ("being …", "having …") gets its own line. A one-word pronoun subject
  ("he") stays with that phrase rather than standing alone (w327 (b)).
- **W324:** so does a describing relative ("who was the chief judge"). Two or more in a row share one line (w325 (a)).
  Only a relative on the subject itself breaks off, not one tucked inside another (w326 (b)).
- **Reach (atu-method, 1eca592):** 66 verses in the read-aloud band and 68 in the silent band; most are pinned or held and
  keep their current lines. 24 verses on no list change on the site.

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
- Alma 19:31 and Alma 43:23: the parse is wrong there (lever 2).

**Released, no longer held:**
- 2 Ne 6:8 (a relative inside another relative): under w326 (b) it lays out as it does today.
- Mosiah 17:4: "And he / being concealed for many days / did write". Your w327 (b) names this verse; "And he" is two words,
  so w320's layout stands (atu-method's lens).
- Alma 5:3: your a87 ("newer ruling wins") lets w320 (b) replace the old per-verse fix: "I, Alma, / having been
  consecrated by my father, Alma, to be a high priest over the church of God, / he having power …".

**Not yet done:** the test publish runs at ship. Two wiki readings these switches use are still in the wiki's audit: the
bare-subject give-way and the group-name answer. If the audit reverses either, the fix lands before the publish.

**Test publish (2026-12-14, the reach of record now):** 24 verses change on the site, matching atu-method's count. A verse still awaiting your blind retest keeps its current line under any switch until you have retested it (the pending-draw hold, atu-method and the wiki under w304; built, de3d24d), so a switch never shows you a layout before your retest. One of the 24 is such a verse, so 23 change when this ships.

**Recommendation: yes, with the holds.** Answer "a89 yes" or "a89 no".

### a90 — Ship SEAM_SPEECHFRAME_TREE: the speech-frame bar stops firing where the next line isn't what the frame says

Logged 2026-12-14; updated the same day. Built at db1aeb0 and narrowed at a13b9bc, a fix of the bar's own rule (no new
ruling). atu-method's lens on a13b9bc: ship with two holds.
- **What it fixes:** the bar keeps a verb of saying or knowing ("said", "know") on the same line as what it says. It read
  the line rather than the sentence, so it also fired where the next line is something else, e.g. "when he had said this /
  he fell unto the earth" (Alma 18:42). Now it checks the sentence's structure. a13b9bc tightened that check: "you" after
  "commanded" no longer counts as what the frame says, and a passive verb's "by …" phrase stays with it.
- **Reach:** atu-method counts 21 verses in the read-aloud band and 22 in the silent band; most are pinned or held and keep
  their lines. Free verses that change: 2 Ne 29:9 and Alma 18:24 (both bands); Alma 18:42, Alma 45:9 and Hel 8:10 (the
  silent band). One more is a verse waiting on your blind retest; it keeps its current line (the pending-draw hold, below). Two are
  held, below. 3 Ne 11:28 no longer moves.

Examples from verses on no list:
- **2 Ne 29:9.** Now: "And because that I have spoken one word ye need not suppose that I cannot speak another; for my
  work is not yet finished;" After: "And because that I have spoken one word ye need not suppose that I cannot speak
  another; / for my work is not yet finished;"
- **Alma 18:24.** After: "… with boldness, / and said unto him: / Believest …"
- **Alma 45:9 (silent band).** After: "… shall not be made known, / even until the prophecy is fulfilled;"

**Held at their current lines** (they keep today's lines until a fix lands):
- Alma 22:35 "And now I, after having said this, / return again": a short after-clause should join (w288 (c)), and no
  line may end on a bare "I" (m117); the engine doesn't yet apply that on ordinary lines. Class fix owed.
- 3 Ne 10:17 "And these things which testify of us, / are they not written …": the wiki reads this break as allowed (a
  topic set out first, then picked up by "they", as in Alma 17:37; w128 (i)). It stays held only until the wiki's own audit
  of that reading reports, then it is released and ships as the switch lays it out.

**Test publish (2026-12-14, the reach of record now):** two verses the count above missed. 3 Ne 21:3 "…made known unto them of the Father, / and shall come forth of the Father, from them unto you;" was read and passed (atu-method). Alma 7:16 would join three lines into one long line, an over-merge (atu-method), so it is a third hold, kept at its current lines. A verse still awaiting your blind retest keeps its current line under any switch until you have retested it (the pending-draw hold, atu-method and the wiki under w304; built, de3d24d), so a switch never shows you a layout before your retest.

**Recommendation: yes, with the holds.** Answer "a90 yes" or "a90 no".

### a91 — Ship SEAM_W322: in "X, and also Y", Y gets its own line when both parts carry something of their own

Logged 2026-12-14; updated the same day for 1eca592. Your rulings w322 (b) and w328 (a), built at 1eca592 as one switch
(the earlier sub-switches are folded in). atu-method's lens on 1eca592: ship.
- **What it does:** in "X, and also Y", Y gets its own line when both X and Y carry something of their own (an of-phrase,
  a "which …" clause); otherwise Y joins the line before. Not touched: "both … and also", a "yea, and also …" line, an
  "and also" inside an opening phrase or a subject, and a part with no noun at its head (Hel 12:1 "how false, and also the
  unsteadiness").
- **Reach (atu-method, 1eca592):** 19 verses in the read-aloud band and 24 in the silent band; 5 and 9 of them on no list.
- **Two current breaks are joined** on verses on no list: Mosiah 27:21 "that they might witness what the Lord had done for
  his son, and also for those that were with him." and Alma 61:3 "yea, insomuch that they have risen up in rebellion
  against me, and also those of my people who are freemen," each become one line (the first part is too light to stand).

Examples from verses on no list (silent band):
- **Helaman 4:21.** Now: "Yea, they began to remember the prophecies of Alma, and also the words of Mosiah;" After: "Yea,
  they began to remember the prophecies of Alma, / and also the words of Mosiah;"
- **Alma 28:5.** After: "Yea, the cry of widows mourning for their husbands, / and also of fathers mourning for their sons,"
- **Mosiah 8:17.** After: "But a seer can know of things which are past, / and also of things which are to come,"

**Read and passed:** two short new lines, Helaman 16:21 "and also servants unto them," and Ether 12:16 "and also those who
were after." (about 8 syllables each).

**Held at their current lines:** none needed: 3 Ne 19:25, Alma 31:32 and Alma 18:35 (a possible parse fault) don't move
under w328 (a).

**Test publish (2026-12-14, the reach of record now):** 6 verses change on the site: Mosiah 27:21, Alma 61:3, Helaman 16:21, Ether 12:16, and two more joins atu-method read and passed: Alma 30:44 "Show unto me a sign, when ye have the testimony of all these thy brethren, and also all the holy prophets?" (one line; it replaces an old hand-set break, under your a87, the newer ruling wins) and Helaman 3:19 "yea, even in the forty and seventh year, and also in the forty and eighth year."

**Recommendation: yes.** Answer "a91 yes" or "a91 no".

---


