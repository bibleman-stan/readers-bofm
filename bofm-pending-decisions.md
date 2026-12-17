# Pending Decisions — readers-bofm

Open decisions only, each Stan's to make; ruled ones are in [`bofm-decision-log.md`](bofm-decision-log.md), the convention in [`4-process/decisions-convention.md`](4-process/decisions-convention.md).
Next ID: **a103**.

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

**a95 is ruled (2026-12-15): line only.** "Long" becomes the whole line past about 20 words, a weighed default, not a cut. a85 is being rebuilt on it and comes back to you with its new verse list; nothing to answer until then.

### a100 — Mosiah 18: let 5 of your hand-set verses take the rules' lines, and drop 7 pins that change nothing

Logged 2026-12-16. Your 18 Mosiah 18 hand edits (a41303f, 2026-12-10) were made before w254, so under FW-HANDSET they
yield to ruled changes and stay test cases. Measured at 41e6fc3 with every pin removed (private:
`reviews/m204-holds-2026-12-16/m18-pins/m18-pin-reach.md`); atu-method's two lenses passed these 5 (gates sec. 116, f30ceea).

**Unpin (each joins a line you split):**
- **18:3.** Yours: "And he taught them privately, / that it might not come to the knowledge of the king." Unpinned: one line.
- **18:5.** Yours: "there being near the water a thicket of small trees, / where he did hide himself in the daytime from the searches of the king." Unpinned: one line (canon names it a w59 (a) anchor).
- **18:8.** Yours: "and are willing to bear one another's burdens, / that they may be light;" Unpinned: one line.
- **18:17.** Yours: "And they were called the church of God, / or the church of Christ, / from that time forward." Unpinned: one line.
- **18:27.** Yours: "if he have more abundantly / he should impart more abundantly;" and "and of him that had but little, / but little should be required;" Unpinned: each pair one line.

**Remove 7 pins that change nothing** (the engine already gives your lines): 18:1, 11, 14, 18, 25, 29, 32.

**Kept pinned:** 18:9 (your "may be in, / even until death" break is canon's w53 example; the engine doesn't take it yet),
18:13 and 18:28 (the unpinned lines drop or keep a wrong break; classes filed), and 18:2, 10, 30 (a hold covers them;
the engine's own lines are worse than yours).

### a101 — Ether 7:25: release it at the lines the new "go whithersoever" rule gives

Logged 2026-12-17. SEAM_GO_WHITHER (FW-SEAM-SH's come/go bullet, atu-method 19d1214; wiki 4689d21): after "come" or
"go" with no "forth / out / in", a "whither / whithersoever" clause is where they go, so no line breaks between them.
The rule ships on its own with nothing on the page changing, because both verses it reaches are held. atu-method's two
lenses passed Ether 7:25 at the lines below (gates sec. 118, b490f36); a test publish with its hold released moves
Ether 7:25 alone, to exactly these lines (private: `reviews/m204-holds-2026-12-16/builds/noun-appos-doubt/iii-weigh2/go-only/`).

- **Now:** "And he did execute a law throughout all the land, which gave power unto the prophets that they should go /
  whithersoever they would; / and by this cause the people were brought unto repentance."
- **Released:** "And he did execute a law throughout all the land, which gave power unto the prophets / that they should
  go whithersoever they would; / and by this cause the people were brought unto repentance."

Hel 6:8 (same rule) stays held: releasing it would also ship a break before "to buy and to sell" whose reading is still
open (one of 19 low-confidence sites in atu-method's sec. 103 review list).

### a102 — Run the two independent readers on 6 questions no rule can settle? (about 90k tokens)

Logged 2026-12-17. Under a70, a question the rules and the grammar can't settle goes to two "readers": two separate AI
runs that each answer it on their own, without seeing our lines. Only where both agree does anything change, and even then
it passes the usual checks (the grammar-tree validator, a test publish, atu-method's two lenses) before it reaches the
page. Where they disagree, nothing changes: the line stays as it is, or stays long. Each run needs your OK and its cost.

atu-method checked and trimmed the list (private: `reviews/m204-holds-2026-12-16/a70-reader-ask/draft-2026-12-17.md`,
section "Final"). Two other grammar fixes (Alma 8:10, Alma 58:10) were settled by a ruling instead, so they need no readers.

**Which word a clause belongs to** (a grammar-tree repair, if they agree):
- 2 Ne 28:3: the sentence changes course midway. Whom does "churches" belong to?
- Ether 15:5 and Ether 9:28: does the "that …" clause belong to the verb, or to the noun before it?
- Alma 22:19: only if a builder's check confirms the problem; otherwise it is dropped.

**Purpose or result**: does the "that …" clause say why something was done, or what came of it? It decides whether
the line may break there.
- Alma 24:11 only. The rebuilt purpose/result rule settled the other five (Alma 50:5, Hel 11:25, 3 Ne 3:25, Hel 4:18,
  Mormon 1:18; atu-method gates sec. 125), and no line depends on them, so they came off the list.

**Added 2026-12-17 (atu-method, gates sec. 124):**
- Alma 8:10: in "Alma labored much in the spirit, wrestling with God in mighty prayer", does "wrestling …" describe "the
  spirit", or tell what Alma was doing? The engine joined it to the line before, and both review lenses rejected that.
  The verse is held at its current lines until this is answered.

**Cost:** at most 6 questions × 2 readers = 12 runs, about 90k tokens, well under one of today's builder agents.

**Recommendation: yes.** If no, these stay as they are: Alma 24:11 keeps its long line (when unsure, no break), the 4
grammar questions stay unrepaired, and Alma 8:10 stays held at its current lines.
