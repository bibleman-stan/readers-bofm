# m108 design space: three paired-verb variants against Stan's anchors (2026-12-03)

Asked by atu-method (13c6e53, m108) after the wiki's literature sweep (atu-nlp-wiki f7534ab, [the seam page](../../../work/atu-nlp-wiki/wiki/seam.md)
"What the paired-verb literature gives (w63)"). Preview evidence only: nothing published, no default
changed, no audit yet. Engine: the shipping candidate (w37 + a72), read-aloud band.

**Variants** (`seam_sim.py`, `SEAM_PAIR_N=6` with `SEAM_PAIR_VARIANT`):
- **V0** - the audited m106 pair rule with m107's guard as worded (no join when both verbs carry a
  complement) and its motion exemption.
- **V1** - literature only: a BARE first verb of the wiki's closed class (go, come, stand, sit, try; the
  Hebrew grammars' return, add, hasten, rise) - nothing of its own but a particle or adverb, nothing between
  "and" and the second verb - joins at any size; otherwise a pair joins only under the 6-word bound. No
  forced split, no command / purpose carve-out.
- **V2** - V1 plus m107's forced split for both-complement pairs (without the old motion exemption,
  which V1's closed class replaces).
All keep the audited structure (a real pair; the joined line is the pair; no hidden third member).

**A bug found while measuring, fixed.** The pair rule failed to recognise a pair when the parse hangs the
comma before "and" on the second verb (", and destroyeth", 1 Ne 17:37). The fix adds joins to the rule
atu-method audited (V0: 52 -> 70 verses). The default output, with the pair rule off, is unchanged (0
verses). V0's calibration assert for Alma 14:20 was verse-wide; it now names the hidden series it protects
("departed / and went their ways, / but came again") - the verse's later real pair "many came forth also,
and smote them" may join.

**Totals** (read-aloud lines; every change is a pure break removal, 0 added, 0 moved, words identical):

| | lines | verses joined vs the rule off |
|---|---|---|
| rule off (N=0, as shipping) | 25,545 | - |
| V0 | 25,475 | 70 |
| V1 | 25,406 | 135 |
| V2 | 25,475 | 68 |

**The key question: does V1 reproduce Stan's 18:16 split by size alone?** Yes. "yea, and they were
baptized in the waters of Mormon, / and were filled with the grace of God" stays split in all three
variants: the first member is 7 words, past the 6-word bound. The parse also shows two of the wiki's
two-event signs on that pair (the second verb repeats its auxiliary "were"; a word stands between "and"
and "filled"), which would license the break if the rule read signs.

**Data-fidelity cases (the parse, not a rule):** Mosiah 18:25 is read as "gather + worship" (the a61 round
2 parse repair: "teach / worship" is the pair), so no variant reaches Stan's layout; 1 Ne 8:5's parse
pairs "came" with "dressed" and with itself across clauses; 1 Ne 15:20 pairs "rehearse" with "confounded"
across sentences.

## Anchors, per variant, with the two-event signs the parse shows

Signs: *subject* the second verb has its own subject or auxiliary; *negated*; *tense* the two differ;
*between* a word between "and" and the second verb; *one-only* an argument or adjunct of one verb only.
They license a break; they do not force one.
*Corrected after atu-method's check (on f58563b):* "one-only" first compared relation labels, so two verbs
each with its own object showed nothing (1 Ne 17:37); it now compares the dependents themselves, with
asserts (17:37 must flag one-only; 1 Ne 8:5 "came and stood" must flag neither between nor subject). Read
that way, one-only marks almost every pair - it does not tell the anchors apart; the subject, tense and
between signs do.

### mosiah 18:16

- **N=0**:
  > And after this manner he did baptize every one that went forth to the place of Mormon;
  > and they were in number about two hundred and four souls;
  > yea, and they were baptized in the waters of Mormon,
  > and were filled with the grace of God.
- **V0**: as N=0
- **V1**: as N=0
- **V2**: as N=0
- verb pairs and two-event signs: baptize + baptized: subject, tense, between, one-only; baptized + filled: subject, between, one-only

### mosiah 18:23

- **N=0**:
  > And he commanded them that they should observe the sabbath day,
  > and keep it holy,
  > and also every day they should give thanks to the Lord their God.
- **V0**: as N=0
- **V1**: as N=0
- **V2**: as N=0
- verb pairs and two-event signs: observe + keep: one-only; commanded + give: subject, tense, between, one-only

### mosiah 18:25

- **N=0**:
  > And there was one day in every week that was set apart that they should gather themselves together
  > to teach the people,
  > and to worship the Lord their God,
  > and also, as often as it was in their power, to assemble themselves together.
- **V0**: as N=0
- **V1**: as N=0
- **V2**: as N=0
- verb pairs and two-event signs: gather + worship: between, one-only

### 1nephi 17:37

- **N=0**:
  > And he raiseth up a righteous nation,
  > and destroyeth the nations of the wicked.
- **V0**: as N=0
- **V1**:
  > And he raiseth up a righteous nation, and destroyeth the nations of the wicked.
- **V2**: as N=0
- verb pairs and two-event signs: raiseth + destroyeth: one-only

### 1nephi 8:5

- **N=0**:
  > And it came to pass that I saw a man,
  > and he was dressed in a white robe;
  > and he came
  > and stood before me.
- **V0**:
  > And it came to pass that I saw a man,
  > and he was dressed in a white robe;
  > and he came and stood before me.
- **V1**: as V0
- **V2**: as V0
- verb pairs and two-event signs: came + dressed: subject, between, one-only; came + came: subject, between, one-only; came + stood: one-only

### 1nephi 8:16

- **N=0**:
  > And it came to pass that they did come unto me
  > and partake of the fruit also.
- **V0**:
  > And it came to pass that they did come unto me and partake of the fruit also.
- **V1**: as V0
- **V2**: as N=0
- verb pairs and two-event signs: come + partake: one-only

### 1nephi 11:8

- **N=0**:
  > And it came to pass that the Spirit said unto me: Look!
  > And I looked
  > and beheld a tree;
  > and it was like unto the tree which my father had seen;
  > and the beauty thereof was
  > far
  > beyond, yea, exceeding of all beauty;
  > and the whiteness thereof did exceed the whiteness of the driven snow.
- **V0**:
  > And it came to pass that the Spirit said unto me: Look!
  > And I looked and beheld a tree;
  > and it was like unto the tree which my father had seen;
  > and the beauty thereof was
  > far
  > beyond, yea, exceeding of all beauty;
  > and the whiteness thereof did exceed the whiteness of the driven snow.
- **V1**: as V0
- **V2**: as V0
- verb pairs and two-event signs: looked + beheld: tense, one-only; looked + exceed: subject, between, one-only

### 1nephi 15:20

- **N=0**:
  > And I did rehearse unto them the words of Isaiah, who spake concerning the restoration of the Jews,
  > or of the house of Israel;
  > and after they were restored
  > they should no more be confounded,
  > neither should they be scattered again.
  > And it came to pass that I did speak many words unto my brethren, that they were pacified
  > and did humble themselves before the Lord.
- **V0**: as N=0
- **V1**: as N=0
- **V2**: as N=0
- verb pairs and two-event signs: rehearse + confounded: subject, tense, between, one-only; pacified + humble: subject, tense, between, one-only

### 2nephi 18:3

- **N=0**:
  > And I went unto the prophetess;
  > and she conceived
  > and bare a son.
  > Then said the Lord to me:
  > Call his name, Maher-shalal-hash-baz.
- **V0**:
  > And I went unto the prophetess;
  > and she conceived and bare a son.
  > Then said the Lord to me:
  > Call his name, Maher-shalal-hash-baz.
- **V1**: as V0
- **V2**: as V0
- verb pairs and two-event signs: went + conceived: subject, between, one-only; conceived + bare: one-only

### alma 1:11

- **N=0**:
  > And it came to pass that he stood before Alma
  > and pled for himself with much boldness.
- **V0**:
  > And it came to pass that he stood before Alma and pled for himself with much boldness.
- **V1**: as V0
- **V2**: as N=0
- verb pairs and two-event signs: stood + pled: one-only

### helaman 9:9

- **N=0**:
  > And it came to pass that they laid hold on them,
  > and bound them
  > and cast them into prison.
  > And there was a proclamation sent abroad that the judge was slain,
  > and that the murderers had been taken
  > and were cast into prison.
- **V0**:
  > And it came to pass that they laid hold on them,
  > and bound them
  > and cast them into prison.
  > And there was a proclamation sent abroad that the judge was slain,
  > and that the murderers had been taken and were cast into prison.
- **V1**: as V0
- **V2**: as V0
- verb pairs and two-event signs: laid + bound: one-only; bound + cast: one-only; slain + taken: subject, between; taken + cast: subject, between, one-only

### moroni 6:8

- **N=0**:
  > But as oft as they repented
  > and sought forgiveness,
  > with real intent, they were forgiven.
- **V0**:
  > But as oft as they repented and sought forgiveness,
  > with real intent, they were forgiven.
- **V1**: as V0
- **V2**: as V0
- verb pairs and two-event signs: repented + sought: tense, one-only

