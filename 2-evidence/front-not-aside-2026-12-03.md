# A fronted adverbial is not an aside (`SEAM_FRONT_NOT_ASIDE`, Stan on 1 Ne 1:1, 2026-12-03)

**Stan:** in "and having seen many afflictions in the course of my days, nevertheless, having been highly favored of the Lord in all my days;", should *nevertheless* open a line? 173 published lines begin with *nevertheless*; 5 have it mid-line.

**The cause.** The engine scores the seam before *nevertheless*, but the bar "[ruling] a coordinator is cut from its member by an aside" refuses it. The parse makes *and* the coordinator of "having been highly favored" and reads the fronted concessive between them as an inserted aside. atu-method approved the fix (bidirectional walkthrough; l.209, l.185): the bar counts only S-c parentheticals as asides, never S-d fronted material. Nothing is keyed on the word *nevertheless*, and no registry is added (a §7.3 trigger, l.279).

**The rule** (behind the flag). The bar does not fire when all three hold:
- everything between the coordinator and the break is one fronted advcl / obl dependent of the member;
- the next line opens on the member's own adverb or discourse connective;
- the member carries no finite auxiliary (a finite verb the parse left without a subject is a misparse).

**Calibration:**
- 1 Ne 1:1's break before "nevertheless" is not the bar's;
- Mosiah 18:25 "and also, as often as it was in their power, / to assemble" stays barred.

**Narrowed while measuring:**
- A coordinator opening the next line is no connective of the member. Mormon 7:10 "believe in Christ, / and are baptized" dropped out.
- The finite-auxiliary guard. Moroni 7:26, an overridden verse, "after that he came men / also were saved", dropped out.

**Against flag off:**

| band | verses | breaks | Skousen toward / away |
|---|---|---|---|
| oral | 5 | +5 / −0 | 3 / 2 |
| silent | 3 | +3 | 3 / 0 |

The released breaks (oral). *nevertheless* opens the line only in 1 Ne 1:1; the others resume on *then* / *even so* after a fronted clause:
- 1 Ne 1:1 "…in the course of my days, / nevertheless, having been highly favored" (Skousen toward);
- 2 Ne 26:11 "…ceaseth to strive with man / then cometh speedy destruction" (away);
- Mosiah 29:27 "…doth choose iniquity, / then is the time" (toward);
- Alma 33:23 "…as it beginneth to swell / even so nourish it" (away);
- 3 Ne 20:27 "And after that ye were blessed / then fulfilleth the Father the covenant" (toward).

Default off. To both lenses.

## Lens verdict (2026-12-03)

**Both lenses: cleared.**
- 1 Ne 1:1, 2 Ne 26:11, Mosiah 29:27 and 3 Ne 20:27 pass.
- **Alma 33:23 was held, and is now released.** atu-wiki ruled (787e641; Quirk §14.13 pp.999–1000, §15.51 p.1111) that the proportional *as … (even) so* is not a bound correlative. The *as*-clause is an S-d frame, and *so* is a conjunct opening the main clause. So "as it beginneth to swell / even so nourish it" is licensed, and the weights decide (Skousen away). The framework says so at the correlative bar (atu-method ac3d65a).

**Correction: the third condition above is not "the member carries no finite auxiliary".** The guard refuses only a member that has an auxiliary. A finite simple verb (cometh, fulfilleth, nourish) has none and passes. It is a patch for one misparse, Moroni 7:26, where the parse hangs the subject "men" on "came". The code comment now says so.

**Parse class for a61.** 2 Ne 26:11, Mosiah 29:27 and 3 Ne 20:27 are released only because the parse misses an inverted subject: "then cometh speedy destruction", with *destruction* parsed as an object. On a correct parse, the existing subject exemption would release them without this flag.
