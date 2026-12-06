# w115 (a) reach: a first-person performative frame (SEAM_W115A, default off)

**Ruling.** atu-nlp-wiki w115 (a), Stan 2026-12-05 (*"w115 - a+b+c1"*). FW-PERFORMATIVE as amended (atu-method 6f63093), with the precedence clause (98d03f5) and Stan's narrowing (817b24c).

Stan's narrowing, verbatim: *"i ask (you all a question): did x happen? is different than 'he asked that they come' or 'he asked whether they believed'"*.

**The rule as built.** It applies under a first-person non-past frame ("I say unto you", "I ask", "I can tell you").
1. **A change of mood in the content's own clause** makes the break before it a clause seam, taken by default:
   - a direct question: subject-operator inversion (an auxiliary, copula or the verb itself before the clause's subject), standing first or right after a fronted wh-word, with no mark or subordinator on the clause;
   - an imperative or jussive: a bare-verb clause with no subject, auxiliary or subordinator;
   - a vocative opening.

   The ground is w115 (a)'s principle (content that predicates something can be a complete part), not quote status: at Alma 5:9 the asker is the frame speaker. The rule never keys on the verb *ask* or on a question mark.
2. **Where no change of mood shows**, the frame's join is a ratified join-default (`join-default: a first-person performative frame joins its content (w115 (a)) (-2)`), weighed by FW-CALIB's mechanism (positive signs, length).
3. **Indirect speech stays bound** by the grounded bar: a complementizer (*that / whether / if*), backshift, or a filled slot.

**Guards found while building:**
- A quote never opens on a preposition under a performative frame. Alma 7:15 "Yea, I say / unto you come": the parse hangs "unto you" on "come".
- **An inverted conditional is no question.** Quirk §15.36: "were it not for these things, Ammon … could not have convinced", Alma 37:9. An earlier run took Mosiah 15:19 and Alma 37:9 as questions. The test: a finite clause with its own subject follows with no coordinator, subordinator or relative word opening it (the apodosis).
- An inverted parse: "for I say unto you, there are many" (Alma 60:12) hangs the frame on its own content. The content root is then the frame's head, and the frame is taken out of the content's span.

**Calibration** (in-script, switch on):
- **Must-finds:**
  - Alma 5:9 "And again I ask, / were the bands of death broken": a clause seam by mood, no join-default.
  - 3 Ne 12:44 "But behold I say unto you, / love your enemies" (imperative).
- **Must-nots:**
  - "And I say unto you / that they are saved" (Alma 5:9), barred;
  - Alma 7:15 "/ unto you", barred;
  - 2 Ne 31:19 "I would ask / if all is done", an if-question, bound;
  - Mosiah 4:10 "ask in sincerity of heart / that he would forgive you", a that-request, bound;
  - Alma 37:9 "/ were it not for these things", a conditional: join-default, not mood.
- SPEECH_ADJ's calibration now reads the ruled state at Alma 60:12 and 3 Ne 19:36 ("I say unto you, / there are"): weighed under the join-default, not barred.

**Default run:** a full publish leaves v5 identical to HEAD (0 files).

## Reach (switch off vs on)

| Band | Verses | Added | Removed | Skousen: toward / away |
|---|---|---|---|---|
| oral | 23 | 24 | 2 | 22 / 4 |
| silent | 16 | 16 | 4 | 15 / 5 |

**Sixth pass (atu-method 2026-12-05), included above:**
- **A wish** (Quirk §3.60, the formulaic subjunctive): the content root, or its copula, is a bare-form verb with a subject before it, no auxiliary and no mark.
  - The live parse reads "wo" as reparandum, so the subject may be that.
  - A lexical verb needs a third-person singular subject.
  - Must-finds: Mosiah 4:23 and 12:26 "/ wo be unto". Must-not: the mandative "that ye be cut off" (2 Ne 1:17).
  - The test also catches **Alma 7:15's neighbour Alma 7:7, "For behold I say unto you, / there be many things to come"**. That is an archaic indicative *there be* (expletive subject), not a wish. It is listed and not excluded, as asked. The plural-subject log (the build's w115a-wish-plural list) is empty, so *there be* is the only such catch.
- **A multi-word address:** the content opens inside a vocative's subtree, the vocative being a child of the content root. Must-find Mosiah 1:5 "/ my sons, were it not …" (now mood). Must-not Alma 5:6, where "my brethren" hangs on the frame's "you" and stays on the frame line.

All lines, both bands, and the deciding rule per added break are in `w115a-performative-reach-lines-2026-12-05.txt`. Skousen's lines are in Stan's private folder (`reviews/w115a-final-skousen-*`).

**The deciding rule, oral (21 added breaks):**
- **Mood: 16.**
  - Questions: Alma 5:6, 5:9, 5:11, 5:19 (×2), 5:20, 5:30, 26:33, 32:10, 37:45.
  - Imperatives: Mosiah 29:8 "let us be wise", Hel 9:26 "Go to the house of Seantum", 3 Ne 12:34, 12:44, 13:25.
  - Alma 40:19 "I do not say; / let it suffice", where the frame's slot is the fronted whether-clause: **for the lenses**.
- **Join-default, released by its signs or length: 5.**
  - Mosiah 1:5 "I say unto you, / my sons, were it not for …" (an S-c address seam; **for the lenses**).
  - Mosiah 5:12 "I say unto you, / I would that …" (D4 repeated opener).
  - Alma 32:29 "I say unto you, / Yea; nevertheless …" (D5 *yea*).
  - 3 Ne 10:15 "Behold, I say unto you, / Yea, many have testified …" (D5).
  - 3 Ne 21:1 "And verily I say unto you, / I give unto you a sign …" (a long sentence, forced).
- **"I say unto you, / Nay"** (Mosiah 12:37, Alma 11:24, 24:13, 26:33's second, 32:36) and **"/ wo be unto"** (Mosiah 4:23, 12:26) no longer break. *Nay* and *wo* are no change of mood, so the join-default holds at those lengths.
