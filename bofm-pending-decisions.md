# Pending Decisions — readers-bofm

Open decisions only, each Stan's to make; ruled ones are in [`bofm-decision-log.md`](bofm-decision-log.md), the convention in [`4-process/decisions-convention.md`](4-process/decisions-convention.md).
Next ID: **a94**.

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

**Recommendation: yes.** Answer "a92 yes" or "a92 no".

### a93 — Ship SEAM_W319: an opening "when …", "after …" or "where …" clause gets its own line, and the main clause starts the next (572 verses on the site)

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
- **Reach (the test publish against the live site):** 572 verses change on the site (602 in the edition before your gold
  lines). The words are identical. Mosiah 18, your test passage, does not change.
- **Two breaks come out.** They are w296 (a) joins later in the build, not this rule: Mosiah 26:29 ("him shall ye judge
  according to the sins which he has committed") and 3 Ne 5:22 ("he hath blessed them and prospered them according to his
  word").
- **Alma 7:16's hold (a90) comes off.** It was waiting on this rule, which gives the break before "the same". Now: "And
  whosoever doeth this, / and keepeth the commandments of God from thenceforth, / the same will remember that I say unto
  him, yea, he will remember that I have said unto him, / …" After: "And whosoever doeth this, and keepeth the commandments
  of God from thenceforth, / the same will remember that I say unto him, / yea, he will remember that I have said unto
  him, / …" It is the one verse whose hold lifts.
- **Not yet reached:** Jacob 5:75 and four other verses where the parser attaches the formula's "that" to the "when"
  clause. They stay joined until a parse fix ships. That fix is built and comes to you as its own question.
- One check entry is rewritten in the same commit (anchor C3, which records line lengths this rule changes).

Evidence: `bom-reader-private/reviews/w319-w173-2026-12-14/reach-w319-ship/`.

**Recommendation: yes.** Answer "a93 yes" or "a93 no".

