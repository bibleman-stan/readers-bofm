# A shared object holds two verbs together (`SEAM_SHARED_OBJ`, Stan on 1 Ne 1:6, 2026-12-03)

**Stan:** "and he saw / and heard much" feels over-broken. The engine takes the S-b seam, scored 3 ("member with its own dependent" +1 and a67 +1), because the parse hangs "much" on *heard* alone. It is a shared object, by right-node coordination.

**atu-method approved it as grammar** (l.61; l.201's valency note): "and he saw" fails forward closure, since a transitive verb without its obligatory complement is not closed.

**The bar** (behind the flag). No break between two coordinated verbs when all of these hold:
- the first verb ends the line;
- it has no object or content clause of its own;
- the second verb's object follows it;
- the first verb is **transitive in this text**. That is read from the corpus parse: at least half of its uses carry an object or content clause, with 5 or more uses. There is no word list, and xcomp doesn't count ("came to pass" would make *come* transitive).
- Not when the first verb is passive: it has no object slot (Hel 14:25 "graves shall be opened, / and shall yield up").
- Not when a relative clause above it has a non-subject relative word: the relativized noun can be its object.

**Calibration:**
- 1 Ne 1:6 is barred;
- 1 Ne 16:39 "did speak many words unto them, / and did chasten them" is not (each verb has its own object);
- *see* is transitive, *fall* is not.

**Against flag off:**

| band | verses | breaks | Skousen toward / away |
|---|---|---|---|
| oral | 12 | −12 joined, +1 elsewhere | 12 / 1 |
| silent | 4 | −4, +1 | 5 / 0 |

**The joins (oral):**
- 1 Ne 1:6 "and he saw and heard much";
- 2 Ne 20:7 "to destroy and cut off nations";
- Mosiah 5:12 "that ye hear and know the voice";
- Alma 2:33 "until he slew and drove them back";
- Alma 49:7 "or slay and massacre them";
- Alma 59:1 "had received and had read Helaman's epistle";
- Hel 5:49 "who saw and heard these things";
- 3 Ne 17:17, 26:16, 26:18 "saw and heard …";
- 3 Ne 18:39 "the disciples saw and did bear record".
- **The one away: Alma 49:13** "Moroni had fortified, or had built forts of security". *fortified* is used absolutely (no object), which the structure cannot show. It is flagged for the lenses.

Default off. To both lenses.

## Lens verdict and v2 (2026-12-03)

**Both lenses: cleared, with two holds.** Both reproduced the counts (12 oral / 4 silent).

- **Alma 49:13: rejected, and now held** (`SHARED_HELD`). The verse reads "For they knew not that Moroni had fortified, / or had built forts of security". *fortified* is used without an object, and the parse cannot show that.
  - **Correction:** v1's code comment and the `_object_gap_above` docstring claimed a relative-clause guard covered this verse. The verse has a *that* clause, not a relative, so both comments were wrong; they are corrected.
  - Release: when an absolute use of a transitive verb can be detected.
- **3 Ne 18:39: held by a narrowing.** "the disciples saw / and did bear record that he ascended": "saw record" is no shared object.
  - The bar no longer fires when the second verb's object has a content clause of its own (acl or ccomp, not a relative): the light-verb idiom, "bear record that".
  - A first form of this test also counted relatives and dropped two joins both lenses had passed: Mosiah 5:12 "know the voice by which …" and 3 Ne 26:18 "heard unspeakable things, which …". Relatives are excluded.
- **`_object_gap_above` now has its calibration case:** Mosiah 7:22 "even one half of all we have or possess the king of the Lamanites doth exact". *have* sits in a relative whose object is the relativized "all", and the parse makes "the king" the object of *possess*. It is the only verse where the guard stops the bar; each run logs it.
- **The "+1 elsewhere"** is a single moved break, Alma 49:7 "bondage, / or slay and massacre them", toward Skousen. It is not one per join.

**v2 against v1:** only Alma 49:13 and 3 Ne 18:39 change, both back to their v5 lines.

**v2 against flag off:**

| band | verses | change | Skousen toward / away |
|---|---|---|---|
| oral | 10 | 10 joins + the Alma 49:7 move | 11 / 0 |
| silent | 4 | | 5 / 0 |
