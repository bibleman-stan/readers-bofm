# Pending Decisions — readers-bofm

Open decisions only, each Stan's to make; ruled ones are in [`bofm-decision-log.md`](bofm-decision-log.md), the convention in [`4-process/decisions-convention.md`](4-process/decisions-convention.md).
Next ID: **a97**.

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

**Your question (2026-12-15), "define long":** see a95. Today "long" means the clause after "that" is more than 14
words, and that can split a line of 20 words or fewer. a95 would add the 20-word line test.

**Recommendation: rule a95 first, then a85 comes back rebuilt.** Answer "a85 yes" or "a85 no".

### a92 — Ship the narrowed SEAM_W321: after "I know" with words of its own, a long "that"-clause opening with "if" or "because" gets its own line (2 verses)

Logged 2026-12-14. Your a88 ("a88 narrow") and w331 (a) ("keep the break (weak)"), built at 9871e73 (switch off).
- **The rule now:** the break before "that" is taken only when the knowing verb has words of its own before "that" (a
  comparison, a means phrase, an object), or stands under "I would that …" (w331 (a)). A bare "I know", "I fear" or "they
  did suppose" stays with what is known, at any length.
- **Test publish (the reach of record):** 2 verses change on the site:
  - **Alma 36:30.** After: "for ye ought to know as I do know, / that inasmuch as ye shall keep the commandments of God ye
    shall prosper in the land;" The verse's second half, "and ye ought to know also, that inasmuch as ye will not keep …",
    stays one line: "also" is an adverb, which your ruling says doesn't count. It's the one place the narrowing splits a
    parallel pair.
  - **Ether 12:35.** After: "Wherefore, I know by this thing which thou hast said, / that if the Gentiles have not charity,
    …"
- Jacob 3:8, Alma 8:12, 2 Ne 4:5 and 3 Ne 4:16 stay as they are now. The other verses the rule reaches (2 Ne 31:16, 1 Ne
  7:1, Alma 9:14) are pinned or held and keep their lines.

atu-method read the reach (2026-12-14): exactly these two verses, as expected, no review hold lifted, words identical.

**Your question (2026-12-15): how long do lines really get "at any length"?** These are the longest real lines where a
bare "I know / I fear / they did suppose" keeps a that-clause opening with "if", "because" or "inasmuch" on its own line:
- Alma 36:30, second half: 25 words, "and ye ought to know also, that inasmuch as ye will not keep the commandments of God
  ye shall be cut off from his presence."
- 2 Ne 4:5: 22 words.
- Jacob 3:8 and Alma 8:12: 21 words each.

Every other line in the class is 18 words or fewer. Two things limit length in practice. First, a line past the canon's
outer bound goes to review. The bound is 35 syllables (25 words is only a rough guide), so even a 24-word line can be
past it. Second, other breaks inside the clause still apply: 3 Ne 4:16 keeps
"they did suppose that if …" (17 words) together, and the clause then breaks at its later if-clauses.
Capping this at 20 would put those four lines back to a bare-verb opening line such as "O my brethren, I fear". Your a88
ruled against those openings.

**Recommendation: yes.** Answer "a92 yes" or "a92 no".

### a93 — Ship SEAM_W319: an opening "when …", "after …" or "where …" clause gets its own line, and the main clause starts the next (571 verses on the site)

Logged 2026-12-14. Built at 64c6edd (switch off); ship test publish on main 94907ef. It carries three rulings together:
w319 (b), w329, and your w332 (a) ("a fronted clause after 'And it came to pass that' takes its own line; fronted where
too"). atu-method's two lenses read the whole reach, and then the change the w332 fold made: **ship, no holds**.

Examples:
- **Alma 8:8.** Now: "And it came to pass that when Alma had come to the city of Ammonihah he began to preach the word of
  God unto them." After: "And it came to pass that when Alma had come to the city of Ammonihah / he began to preach the
  word of God unto them."
- **3 Ne 13:21.** Now: "For where your treasure is, there will your heart be also." After: "For where your treasure is, /
  there will your heart be also."
- **Mosiah 19:24.** After: "And it came to pass that after they had ended the ceremony, / that they returned to the land
  of Nephi, rejoicing, / …"

What else is in the ship:
- **Reach (the test publish against the live site):** 571 verses change on the site. The words are identical. Mosiah 18,
  your test passage, does not change.
- **Two breaks come out.** They are w296 (a) joins later in the build, not this rule: Mosiah 26:29 ("him shall ye judge
  according to the sins which he has committed") and 3 Ne 5:22 ("he hath blessed them and prospered them according to his
  word").
- **Alma 7:16 stays held at its current lines** (amended 2026-12-14, atu-method). Lifting its hold would also join "And
  whosoever doeth this, / and keepeth the commandments…" into one line, against the rule's own example verse. Its right
  layout, the current lines plus a break before "the same", comes to you as its own small follow-up.
- **Not yet reached:** Jacob 5:75 and four other verses where the parser attaches the formula's "that" to the "when"
  clause. They stay joined until a parse fix ships. That fix is built and comes to you as its own question.
- One check entry is rewritten in the same commit (anchor C3, which records line lengths this rule changes).

Evidence: `bom-reader-private/reviews/w319-w173-2026-12-14/reach-w319-ship/`.

**Timing (added 2026-12-15).** The wiki has filed w335 for you: should an opening "when / if / because" clause join
its main clause when the joined line is short? The choices are (a) join up to about 15 words, (b) up to about 18, or
(c) keep a93's rule, which always breaks. Your frozen lines join 13 of the 15 such places that would make a line of 14 words or fewer,
and a93 as built breaks all of them. If you rule a length for w335, a93's rule gets a length test. So the choice is:
- **ship a93 now**, and adjust it after w335 (the short ones would then move back to joined), or
- **hold a93** until you rule w335, and ship it once, with the length test in.

**Recommendation: hold a93 until w335**, so the same verses don't move twice. If you'd rather not wait, "a93 yes" ships
it now. Answer "a93 hold", "a93 yes" or "a93 no".

### a94 — Ship the formula-"that" parse fix (BOFM-R-FTHAT): after a93, 1 verse moves on the site (Mosiah 1:9)

Logged 2026-12-15. Built at 83aa58a (switched off). atu-method read the reach: cleared for your OK, after a93.

- **What it fixes.** In "And it came to pass that when …, he did …", the parser sometimes tied the "that" to the "when"
  clause instead of the main clause, so the rule in a93 could not see the opening clause. This repairs the parse in 5
  verses: Jacob 5:75, Alma 24:17, Mosiah 1:9, Mosiah 1:15, Alma 18:40. It also gives the text-structure data the right
  sentence shape there.
- **What moves on the site: one verse, Mosiah 1:9.** Now: "And it came to pass that after king Benjamin had made an end of
  teaching his sons, that he waxed old, / …" After: "And it came to pass that after king Benjamin had made an end of
  teaching his sons, / that he waxed old, / …" No line break is removed anywhere.
- **Why the other four don't move.**
  - Mosiah 1:15 and Jacob 5:75 already have this break in their current lines; Jacob 5:75 is held.
  - Alma 18:40 is pinned.
  - Alma 24:17 is held at its current lines until you rule w334 (in the wiki queue): whether "and all the people were
    assembled together" keeps its own line after "when the king had made an end of these sayings".
- **Not reached.** Two verses have a different parse error, queued for one-verse parse corrections: Alma 46:28 and Mosiah
  13:25. Five others turned out not to be this error.
- How it ships: the fix becomes always-on in the parse repair code (no switch), with Alma 24:17's hold.

Evidence: `bom-reader-private/reviews/w319-w173-2026-12-14/reach-fthat/`.

**Recommendation: yes, after a93.** Answer "a94 yes" or "a94 no".

### a95 — a85's "long": measure the whole line, so a said-"that" clause stays with its verb while the line is 20 words or fewer

Logged 2026-12-15, from your a85 question ("define long … 17-20 wds … about the tolerable upper limit").
- **What "long" means in a85 today:** the reported clause, from "that" to its end, is more than 14 words. The words
  before "that" are not counted. So a line of 20 words or fewer can still be split.
- **Your 17-20 checked against your own frozen lines** (1 Ne 1-7 and Ether 1, 600 lines): half are 10 words or fewer,
  95% are 18 or fewer, only 6 are over 20, and the longest is 23. The engine's lines for the same verses: 37 are over 20,
  and the longest is 32. You're right: 20 is your ceiling. (The canon's "about 15" is where your lines start to thin out,
  not where they stop.) This was used only to check your number; nothing is tuned on your frozen lines.
- **What a85 would cut that fits within 20:** 6 lines. Examples: 1 Ne 8:15 "and I also did say unto them with a loud voice
  / that they should come unto me," (17 words); 3 Ne 16:1 "And verily, verily, I say unto you / that I have other
  sheep," (12); Alma 17:9 "and prayed much / that the Lord would grant unto them a portion of his Spirit …" (19). The
  other three: 1 Ne 15:28, Mosiah 3:17, Alma 52:13.
- **The change:** 20 words becomes the point where the "keep it with its verb" default gives way. The clause must still
  be long (over 14 words), and the whole joined line must also run past 20 words. At 20 or fewer the join holds. Past 20
  the break is still weighed, not forced. It's a calibration point, not a hard cut-off, the way the canon treats length
  figures. Then a85 is rebuilt and re-read by atu-method, and comes back to you with its new verse list.
- **Your own lines go by the line's length, not the clause's.** In Mosiah 2:30 you broke "…that I should declare unto you
  this day, / that my son Mosiah is a king and a ruler over you." The clause is only 11 words, but the joined line would
  be 24. The "over 14 words" clause test would miss this. If you want the line alone to decide, answer "a95 line only".
  Your joins after an opening "when / if / because" clause show the same thing: past 20 words you broke 19 times and
  joined once.
- **What it leaves alone.** Verbs of saying only. The "about 15" for knowing verbs (your w321 number, which a92 uses) and
  the "about 15" in w329 stay as they are. a95 doesn't replace either of them.
- **Where it gets filed.** It changes a wiki-filed ruling (w121 (b)), so the wiki is framing it as a w-entry, and
  atu-method will carry your answer into the canon. Answering here is enough; your answer goes to both.

Evidence: `bom-reader-private/reviews/a85-long-2026-12-15/`.

**Recommendation: "a95 line only"** (your own lines decide on the line). Answer "a95 line only", "a95 yes" (clause and line) or "a95 no".


### a96 — May I add one more check (rule 4p) to the gold wall, the guard that keeps your gold out of the engine?

Logged 2026-12-15. The gold wall runs on every commit. I don't change it without your OK.
- **What 4p adds.** From the next full publish (a93), each publish saves a record of which step made each line break.
  4p checks that record when it's committed:
  - it was built from the files it names;
  - its final lines match the edition we commit;
  - every break has a known owner;
  - it isn't a test run's record.
  It also prints, for each of your gold verses, the step where the engine's lines first matched yours. That's a
  report only and never stops a commit.
- **What it doesn't change.** No line on the site moves. The wall's existing rules stay as they are; this adds one.
- **Without it,** the record still gets checked while the publish runs, but nothing checks the committed copy afterwards.

Design: `4-process/design-step-provenance-v5-2026-12-14.md` (A4) and v5.1 (C2). atu-method agreed the order.

**Recommendation: yes.** Answer "a96 yes" or "a96 no".
