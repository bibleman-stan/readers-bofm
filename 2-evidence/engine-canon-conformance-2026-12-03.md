# Engine–canon conformance inventory (2026-12-03)

**Asked by atu-method.** The engine can run a rule the canon has retired, by default, and no gate catches it. Today's case was the motion-verb purpose hold. This file lists every switch in the line engine and every rule the engine applies without one, with the ruling each rests on and that ruling's status today.

**Scope.** Code read this session: `5-machinery/scripts/seam_sim.py` (S), `seam_probe.py` (P) and `bofm_generate.py` (G). `publish_edition.py` runs `seam_sim.py` with the environment passed through (`publish_edition.py` l.2, l.38–39), so S's defaults are the published edition's defaults. Not inventoried: the upstream binding layer that writes `v4-assembled/` (`bofm_decisions.py`, which reads one more flag, `BOFM_A38`, l.769; `bofm_v1_fabric.py`).

**Sources.**
- C = `1-method/colometry-canon.md`
- F = `atu-method/1-method/framework.md`
- DLa = this repo's `Decision-Log.md`; DLm = `atu-method/Decision-Log.md`; DLw = the wiki's Decision-Log ([atu-nlp-wiki](../../../work/atu-nlp-wiki/Decision-Log.md))
- RL = `atu-method/Rulings.md` (the generated master list; "in force" is its status column)

**Status words.** *live bar*, *live weight*, *default*, *retired*, *held*, *pending gold-score*, *measurement-only*, *tooling*, *unknown*. "unknown" means I did not find the status in a source this session.

**DEFECT** is *yes* when either:
- the code runs, by default, a rule whose status is retired or pending gold-score; or
- the code runs a rule as a bar where the canon makes it a weight or a default, or the reverse.

Rows marked **yes (audit)** come from atu-method's a68 atomicity audit. Their lines were checked here.

---

## Defects

### D1. a21's long-line hold: reason and finite-purpose openers
- **What the code does:** a seam opened by *because, for, lest, insomuch*, or *that* + *may/might*, is a join-default site (−2). The join holds unless enough positive signs are present, and it holds at any length up to the outer bound.
- **Code:** S l.1875–1878, l.2121–2125:
  ```
  need = 1 if (JD_LOW and text_words > JD_ONSET) else 2
  if positive < need and p is not None:
      return split_line(v, a, b, band, depth, skip | {o})
  ```
  w57 (d)'s cost band starts at `W57D_STRONG` = 13 (S l.1959). The default engine (`SEAM_W57D=0`) never consults it: `d57 = … if W57D != "0" else "score"` (S l.2105).
- **Ruling:** a21 has two roles.
  - At a clause seam it is a join-default (step 3): **live** (F l.127).
  - On a long line it is a keep-reason: **pending gold-score**. F l.153: *"A keep-reason counts only once its detector is scored on gold (m109; for purpose, PPCEME `IP-INF-PRP`)."* C l.617 says the same for BOFM-R7.
  - w74 is open (atu-nlp-wiki `Pending-Decisions.md` l.57–59). It scores "a21's reason-clause openers (*because*, *lest*, *for*, *that … may*)", and no pass mark is set.
- **Measured** with the default engine (scratch probe, not committed): count the lines past 13 counted words that hold an S-a seam on a join-default.
  - Mosiah 18: 4 lines. 18:12 (19 words) and 18:26 (20 words) are held before *that*. 18:7 and 18:32 are D2's.
  - All of Mosiah: 49 lines and 50 seams. The longest is 24 words.
- **DEFECT: yes.**

### D2. The motion-verb hold (`SEAM_R7INF=1`)
**a21, partially implemented (motion verbs only): an interim detector for a trailing infinitival purpose clause.** It is not BOFM-R7 as a rule.
- **Code:**
  - S l.134: `R7INF = os.environ.get("SEAM_R7INF", "1") == "1"`. Back to 1 in 16cf429.
  - S l.1871–1876: `r7inf = R7INF and … r7_site(...)` → `sc -= 2; why.append("join-default: reason / purpose (-2)" …)`
  - S l.1662–1692 (`r7_site`, `R7_MOTION` l.129–131).
  - S l.133 `R7_CAP = 26`, applied at S l.1740.
- **Ruling:**
  - BOFM-R7's motion list is **retired**. F l.154: *"Its motion-verb list and its 'MUST split' retire."* Also C l.122 and l.619.
  - a21's join-default at a clause seam is **live** (F l.80, l.127).
  - Its long-line role is **pending gold-score** (F l.153). The detector measures 80% precision and 24% recall on AV gold (S l.134 comment, d643946). w74 sets no pass mark.
- **R7_CAP (26) against w57 (d)'s band:**
  - **Past the cost band (13 counted words): the hold counts, so this is a defect.** Measured: Mosiah 18:7 is held before *to hear* at 21 counted words, and 18:32 before *to hear* at 17. In all of Mosiah, 6 of D1's 49 lines are motion-verb holds.
  - **Past the outer bound (25):** F l.157 says *"The outer bound is the ceiling past which no keep-reason holds."* On its face a cap of 26 exceeds that. In the default path no hold is applied past 25 counted words, because the hold needs `p is not None` (S l.2124) and `pressure()` returns None past `OUTER` (S l.183–184). So the cap acts only in `r7_failures` (S l.1740). Its value is nonconformant; its past-25 effect is nil.
- **DEFECT: yes** (holds past 13 counted words).

### D3. a73 enforced as a bar: a line may not end on the frame
- **Code:** S l.2080–2086, the default `SEAM_W57D=0`:
  ```
  if left_w[-4:] == ["it", "came", "to", "pass"]:
      if W57D == "0":
          continue    # a73 [grammar]: the frame is never cut from the clause it frames
  ```
  The weighed form, −`A73_PEN`, exists only when `W57D != "0"` (S l.2087, l.2093–2094).
- **Ruling:** a73 under w66 (1) is a **default**, not a bar.
  - F l.75: *"**This is a strong default, not a grammar bar** (atu-nlp-wiki w66 (1) …)"*.
  - C l.1103: *"a73 is a **strong default, not a grammar bar**."*
  - DLw l.80, w66 (1).
  - DLa l.84 (a73) still says "a grammar bar, not a weight"; w66 (1) superseded that the same day.
- **DEFECT: yes** (a bar where the canon makes a default).

### D4. a73 enforced as a bar: a frame-only line always joins
- **Code:** S l.2013–2024 `aictp_join` (`if out and _FRAME.match(out[-1]) … out[-1] = out[-1] + " " + ln`), called at S l.2195–2196 whenever `SEAM_AICTP=1`. This runs in every `W57D` mode and is never weighed.
- **Ruling:** the same as D3 (F l.75; C l.1103).
- **DEFECT: yes** (a bar where the canon makes a default).

### D5. *insomuch* treated as a join-default
- **Code:** S l.1875: `if ow & {"because", "for", "lest", "insomuch"} …: sc -= 2; why.append("join-default: reason / purpose (-2)")`
- **Ruling:** BOFM-R27 is a **default, toward the split**. C l.2035: *"**Force:** a split default; … (readers-bofm a21 had listed this rule among trailing clauses that join by default; w67 (a) sets it as a split default.)"* See also DLw l.81: "Defaults: BOFM-R27".
- **DEFECT: yes** (the reverse direction: the engine joins by default where the canon splits by default).

### D6. m117: a bare name in apposition to a subject still opens seams
- **Code:**
  - P l.110–114: `bare_subj_appos = (rel == "appos" and os.environ.get("SEAM_M105_BARE", "0") == "1" …)`. Off by default, so `add(lo, "S-c"); add(hi + 1, "S-f")` still fires.
  - S l.398–400: the same flag, for the S-f seam after an aside inside a subject.
- **Ruling:** m117 is a ruled bar, in force (RL row 240).
  - DLm l.126: *"A subject with a bare name (*I, Nephi,*) never ends a line, at any length … there is no break on either side of it."* F l.26 has the same.
  - The default is held on purpose. DLm l.126: *"The flag flips only after the engine fixes for the 6 held verses … and Stan sees the lines."*
  - The shipped edition has 94 such lines (`2-evidence/m105-bare-apposition-diff-2026-12-03.md` l.8).
- **DEFECT: yes.** It is known, and its fix is gated by m117's own conditions.

### D7. Alma 12:14: a verb cut from its required infinitive (from the a68 audit)
- **The cut:** *command the rocks and the mountains / to fall upon us*. It is in the shipped edition (`v5-published/09-alma-2020-sb-v5.txt` l.2230–2231).
  - The engine made the break. Its input is one line (`v4-assembled/09-alma-2020-sb-v5.txt` l.1830).
  - Skousen keeps these words together. That is atu-method's report; I did not check it.
- **Probe, this session:** the seam before *to* is S-a and `score()` returns `(3, 3, ['S-a rank 3'])`, so no bar fires. The parse has *fall* as advcl under *command*, *rocks* as obj, then *and* as cc and *mountains* as conj.
- **Code:** the bar for a complement after the verb's object is S l.1158–1167. Its test that every word between the verb and the seam is an object, determiner or similar (l.1163–1166) does not allow `cc` or `conj`. A coordinated object therefore lets the bar lapse, even though *command* is in `OBJ_CONTROL` (S l.212).
- **Ruling:** the verb–complement bar is a **live bar** (w71 (b)). F l.61: a break may not *"separate a verb from a complement it requires. That covers its object … an open complement …"*. C l.1167 points BOFM-R17 to that bar.
- **DEFECT: yes (audit).** The bar's detector has a gap.

### D8. Alma 46:40: a 60-word line (from the a68 audit)
- **The line:** with a61 round 2's parse overlay, the engine lays Alma 46:40 out as one line of 60 words (`2-evidence/a68-held-verses-on-the-w37-engine-2026-12-03.md` l.1279–1286, and its l.12 on the overlay). `v5-published` still has the two-line form (l.8670, 27 words).
- **Code:** S l.2102–2103: `if best is None: return [(a, b, None)]`. When no licensed seam remains, the line is kept whole at any length. `a61-round2-relcl-tail-2026-12-03.md` l.28 says: *"No licensed seam remains in it."*
- **Ruling:**
  - F l.139: *"Past the outer bound … a line must split at its best licensed, guarded seam."*
  - F l.144: *"a line past the outer bound with no seam"* goes to human review (v3/v4).
- I did not find whether the engine lists this line for review: unknown.
- **DEFECT: yes (audit).**

### Candidates (for atu-method to confirm)
- **C1. The 3-word floor is a hard refusal.**
  - Code: S l.59 `MIN_SIDE = 3`; S l.1760–1761 `return None, 0, ["a side under 3 words"]`. The docstring (S l.23) lists it under "never" and cites Nasselqvist-2015 p.130.
  - Canon: F l.121 lists "too short" as a step-3 **counterforce**, and F l.125 limits what counterforces decide. I found no framework line that makes a 3-word floor a bar.
  - **DEFECT: candidate** (a bar where the canon names a counterforce).
- **C2. Phrase seams are forced past the outer bound.**
  - Code: past 25 counted words `p` is None (S l.183–184). The threshold test is then skipped (S l.2126), and the best seam of any rank is taken as "forced" (S l.2160–2161).
  - Canon: F l.161 (w59 (a)): *"a seam below the clause still needs a motivation, and length alone never reaches it."* The w57 (d) path does follow this (S l.2043–2050). F l.139 still says *"must split … whether or not a motivation is present."* The two framework lines disagree.
  - **DEFECT: candidate.**

---

## Full table

### Switches (51 distinct names)
"Inert" means the switch does nothing while another switch is at its default.

| what (default) | file:line | canon ID | status today | rests on | DEFECT? |
|---|---|---|---|---|---|
| `SEAM_ORAL` (unset → oral pressure 0/2/3) | S 51–58 | m92 | default (calibration) | F l.127 "the finer setting is taken (m92)" | no |
| `SEAM_M84_MEMBER` (line-taker) | S 62, 1191 | m84 | live weight; switch undecided | F l.100 "a rhetorical-period member (m84)"; S l.1177 "none is decided here" | no |
| `SEAM_M84_ADJ` (1) | S 63, 1185 | m84 | live weight; switch undecided | as above | no |
| `SEAM_M84_PAIR` (as-list) | S 64, 1189 | m84 | live weight; switch undecided | as above | no |
| `SEAM_M40` (m93) | S 68, 1317–1319 | m40 / m93 | live bar, weight at m93's sites | F l.74 "It is a weight, not a bar, only at the sites m93 and m96 name" | no |
| `SEAM_V3` (1) | S 73, 139 | a70 | live | F l.66 "a reader … may class an unclassified relative or participle as describing" | no |
| `SEAM_W47_COMMA` (0) | S 79 | w47 (iii) / m94 | declined; off | DLm l.106 "**except w47's third cue**" | no |
| `SEAM_JD_LOW` (1) | S 83, 2123 | w37 / m91 | live | F l.133 "the positive signs need reach only 1 instead of 2" | no (see D1) |
| `SEAM_JD_ONSET` (14) | S 84 | w36 ceiling | live | F l.135 "BoFM: 14 words" | no |
| `SEAM_PAIR_MODAL` (1) | S 85, 1804–1805 | m101 | live weight `[ours]`; whether its calibration passed: unknown | F l.105 "−1 (m101 …)"; F l.116 "reports only after its calibration passes" | no / unknown |
| `SEAM_W48_PHRASE` (1) | S 86, 1825–1831 | w48 | live weight `[ours]` | F l.90 "(w48, `[ours]`)"; `Open-Work.md` l.58 records it as met. The code comment at S l.1828 ("measured not adopted") contradicts the default | no (stale comment) |
| `SEAM_D4_SISTER` (1) | S 92, 1840–1846 | w60 (D4) | live weight | F l.90 "a parallel member (D4), on two grounds (w60)" | no |
| `SEAM_D4_REGISTER` (1) | S 93, 1418–1421 | m102 / m47 | live weight | F l.90 "weighted by register (m47, w37)" | no |
| `SEAM_SUPPLEMENTIVE` (1) | S 96, 1142 | w60 | live | F l.25 "S-a when it is supplementive" | no |
| `SEAM_PART_REVIEW` (1) | S 99, 1146–1147 | w60 / m102 | live (listed for review) | F l.25; DLm l.114 | no |
| `SEAM_PART_NP` (any) | S 101 | w60 test (2) | live as written | DLm l.114 "The wiki ruled (3ca3f5e) against the narrowing" | no |
| `SEAM_R7INF` (1) | S 134 | a21 (interim; not BOFM-R7) | join-default live; long-line role pending gold-score | F l.80, l.153, l.154 | **yes (D2)** |
| `SEAM_A27` (0) | S 142, 1881–1882 | a27 / a72 | a27 lifted | DLa l.86 "a27 is lifted". C l.358, F l.127 and RL row 69 still carry a27 | no (the code follows a72; the canon texts are stale) |
| `SEAM_GROUND_OLD` (0) | S 145 | w47 / w50 before the audit | measurement-only | S l.145 "A/B only" | no |
| `SEAM_OLD_BARS` (0) | S 147, 1086, 1209 | bars before m99 | measurement-only | S l.153 comment | no |
| `SEAM_BC` (1) | S 148, 2208 | m86 / m90 / w46 | live guard `[ours]` | F l.70 "Backward containment (`[ours]`) stays a guard" | no |
| `SEAM_BC_REACH` (1) | S 149 | m90 | live (tuned) | F l.70 "Its reach is a tuned number" | no |
| `SEAM_RETRY_OLD` (0) | S 152, 2130 | before the m101 audit | measurement-only | S l.152 "A/B only" | no |
| `SEAM_BARE_OLD` (0) | S 153, 1103 | before the m101 audit | measurement-only | S l.153 "A/B only" | no |
| `SEAM_BOOKS` (empty) | S 154 | none | tooling | none | no |
| `SEAM_L2_OVERLAY` (unset) | S 664–667 | lever-2 corrections | measurement-only (unset) | unknown | no |
| `SEAM_VCONJ` (0) | S 685, 362 | m109 parse repair | measurement-only | `Open-Work.md` l.88 "kept at 0 as the record" | no |
| `SEAM_M104` (1) | S 849, 964–966 | m104 | live bar (w71 (b)) | F l.61 "a fronted object included (m104)" | no |
| `SEAM_SG` (0) | S 850, 392; P 146 | S-g / m105 | retired | DLm l.117 "S-g is retired as a seam of its own" | no |
| `SEAM_M105_BARE` (0) | P 110; S 851, 398 | m117 | live bar; the flip is gated | DLm l.126 | **yes (D6)** |
| `SEAM_D4_SAMEWORD` (0) | S 1384, 1408 | D4 "same function" | measurement-only | S l.1407 "Measured … until atu-method's over-merge audit" | no |
| `SEAM_PAIR_N` (0) | S 1424, 1574 | m106 / m108 | held (off until audit) | DLm l.123 "Off until V2 passes the two-lens audit" | no |
| `SEAM_PAIR_A67` (1) | S 1425, 1541 | m107 | ruled (a); inert while `PAIR_N=0` | DLm l.119. The code comment "(open for Stan)" is stale | no |
| `SEAM_PAIR_VARIANT` (V0) | S 1430, 1529 | m108 | ruled V2; inert while `PAIR_N=0` | DLm l.123 "Ruled V2". When the rule turns on, the V0 default will not match the ruling | no (note) |
| `SEAM_BARE_AUX` (0) | S 1745–1753 | m37 (c) "bare" | measurement-only | F l.73; S l.1749 "atu-method, 2026-12-03, mode (a)" | no |
| `SEAM_FORCE_CLOSE` (0) | S 1905, 2155 | m80 | live (licensed-only reading) | S l.2141–2143 comment; framework line not found: unknown | no |
| `SEAM_AICTP` (1) | S 1944, 2070–2071, 2080–2086, 2195 | a73 / m103 | the no-count rule is live; the bar is a default | F l.75, l.137 | **yes (D3, D4)** |
| `SEAM_W57D` (0) | S 1958, 2068, 2105 | w57 (d) | ruled, in force (RL row 245); the engine has it off | F l.148–161; S l.1946–1947 "MEASUREMENT … until Stan sees" | no by the definition above. This is why D1 and D2 exist |
| `SEAM_W57D_STRONG` (13) | S 1959 | w57 (d) / w40 | inert at default | F l.143 "about 13 words" | no |
| `SEAM_W57D_CEIL` (25) | S 1960 | w57 (d) | inert at default | F l.152, l.157 | no |
| `SEAM_A73_PEN` (4) | S 1961, 2094 | w66 (1) | inert at default | F l.75 | no (see D3) |
| `SEAM_W59_STRICT` (0) | S 1962, 2039 | w59 (a) reading | measurement-only | S l.1962 comment | no |
| `SEAM_W59_OUTER` (0) | S 1963, 2046 | w59 (a) reading | measurement-only | S l.1963 comment | no |
| `SEAM_W57D_R7FOLD` (0) | S 1967, 1671 | w57 (d) / m112 | held (waits on the detector) | S l.1964–1966; DLm l.127 | no |
| `SEAM_W57D_DIAG_SKIP59` (unset) | S 2509 | none | tooling (diagnostic) | none | no |
| `SEAM_BC_MEASURE` (unset) | S 2570 | none | tooling | none | no |
| `SEAM_W62` (1) | P 35–36 | w62 | live | F l.59 "a lone *behold* (w62)" | no |
| `SEAM_SA_PRED` (1) | P 103 | S-a far edge | live | F l.25 "The far edge of a clause is an S-a seam only when the clause's governor is a predicate" | no |
| `BOFM_V0_CACHE_DIR` (unset) | G 242 | none | tooling | none | no |
| `BOFM_BYPASS_OVERRIDES` (unset) | G 1267 | none (bypasses the v4 pins) | tooling | none | no |
| `BOFM_MATRIX` (unset) | G 1337 | none | tooling | none | no |

### Bars without a switch (`grammar_bar`, S l.927–1322; the probe's veto list, P l.191–194)
| what (reason string) | file:line | canon ID | status today | rests on | DEFECT? |
|---|---|---|---|---|---|
| a line ends on a preposition, determiner, auxiliary or subordinator whose word is on the next line | S 971–972; P 191–194 | BOFM-R9/R11/R13a, R12 (a) | live bar (ruled transfer) | C l.117 "**Bars** (ruled transfers, not 'generic grammar')" | no. The tag says `[grammar]`; the canon calls it a ruled transfer |
| a preposition cut from the object it shares with the next member | S 979–980 | F step 2 (a) | live bar | F l.59 "a preposition … when its word, phrase or clause is still to come" | no |
| an auxiliary cut from its verb (had / before done) | S 984–990 | BOFM-R12 (a) | live bar | C l.855 "profile (a) is a bar" | no |
| an auxiliary or copula cut from its verb, in either order | S 996–1000 | BOFM-R12 (a) | live bar | F l.60 | no |
| `[ruling]` a coordinator cut from its member by an aside | S 1007–1009 | F step 2 (a) | live bar | F l.59 "Nor may a break cut a coordinator from its member with an aside" | no |
| a line ends on the infinitive *to* | S 1010–1011 | F step 2 (a) | live bar | F l.59 "or the infinitive *to*" | no |
| a line ends on a word that requires what follows (`SUBORDINATING_END`, S l.445) | S 1012–1013 | F step 2 (a) | live bar | F l.63 "or end a line on *save*, *except*, *than*, *as*, *if* or *lest*" | no |
| a subordinate clause cut after its subject (save it / were) | S 1016–1018 | m105 | live bar (w66 (6)) | F l.26 "never between a subordinate clause's bare pronoun subject and its verb" | no |
| `[ruling]` a stranded coordinator or focusing word | S 1020–1021 | BOFM-R9 | live bar | C l.117; F l.59 "a coordinator, a focusing word" | no |
| a relative or interrogative word cut from its clause | S 1024–1025 | m91 rev 3 | live bar | F l.59 "a relative or interrogative word on its own" | no |
| a bare pronoun left at the line's end before its verb | S 1028–1032 | m105 | live bar (w66 (6)) | F l.26 "Never after a bare pronoun subject" | no |
| `[ruling]` an interjection stays on its line (*behold*, *yea* line-final) | S 1033–1034 | w62 / F step 2 (c) | live bar | F l.59 (a lone *behold*); F l.76 | no |
| `[ruling]` a stranded negator | S 1035–1036 | F step 2 (c) | live bar | F l.76 "a postposed negator is never stranded" | no |
| a comparison cut from its second term (*than*; *so … as*; *as many / as*) | S 1037–1038, 1071–1072, 1088–1089 | correlatives (m86) | live bar | F l.63 "separate the first term of a correlative from its second" | no |
| `[no seam]` inside a distributive absolute | S 1043–1046 | w51 | live | RL row 220 "in force" | no |
| `[undecided]` save / except after an absolute head (listed) | S 1054–1064 | w50 as narrowed | live (listed) | F l.63 "it is listed for v3/v4" | no |
| *but* + a phrase of exception after an absolute head | S 1066–1069 | w50 | live bar | F l.63 | no |
| `[undecided]` a when / where relative | S 1073–1077, 1283–1286 | w47 | live (listed) | F l.66 "unclassified … lists them for v3/v4" | no |
| a naming verb cut from the name | S 1079–1083, 1168–1169 | BOFM-R17 → guard | live bar (w71 (b)) | F l.61 "an open complement" | no |
| a speech frame cut from what it says; a complement under say / know | S 1084–1087, 1240–1244 | BOFM-R17 → guard | live bar (w71 (b)) | F l.61 "a performative or speech frame and a content clause it takes" | no |
| a bare verb cut from the auxiliary it shares | S 1090–1109 | m37 (c) | live bar (by ruling) | F l.73 "**This is a bar by Stan's ruling m37 (c), not by grammar.**" | no. The tag says `[grammar]`; the force matches |
| a perception verb cut from its participle complement | S 1111–1124 | F step 2 (a) | live bar | F l.61 "(… a perception verb's predicative complement included: 1 Ne 11:24)" | no |
| a verb cut from the verb it governs (a chain) | S 1149–1152 | BOFM-R17 → guard | live bar | F l.61 "a verb chain ('brought to pass')" | no |
| a verb cut from the complement it takes after its object | S 1158–1167 | BOFM-R17 → guard | live bar; its detector has a gap | F l.61 | **yes (D7)** |
| a noun phrase cut inside itself; a member sharing a determiner | S 1193–1195, 1201–1205 | F step 2 (a) | live bar | F l.65 | no |
| a clausal complement cut from what requires it | S 1209–1210 | BOFM-R17 → guard | live bar (w71 (b)) | F l.61 "a clausal object or subject" | no |
| an obligatory prepositional complement (`PREP_VERBS`, S l.199) | S 1212–1213 | m100 | live bar | F l.61 "an obligatory prepositional complement" | no |
| `[undecided]` a postmodifier on the last member may be shared | S 1218–1224 | m99 | live (listed) | F l.65 | no |
| `[undecided]` an infinitive after a noun | S 1229–1231 | F step 2 (a) | live (listed) | F l.66 ("a covenant / to serve him") | no |
| an adjective cut from its complement | S 1236–1239 | BOFM-R26 → R17 → guard | live bar (w71 (b)) | F l.62; C l.1954 | no |
| a *that* relative; a head led by *that / those / such* (`[ours]`); v3 "identifies"; a cleft | S 1258–1267, 1281–1282 | a48 / w47 / a70 | live bar (w66 (6)) | F l.66 "A w47 defining cue is never overridden"; F l.177; F l.64 (cleft) | no |
| `[undecided]` a relative or participle the words cannot classify | S 1268–1273, 1287–1291 | w47 / m41 / a70 | live (listed) | F l.66 | no |
| a side under 3 words | S 59, 1760–1761 | none found | unknown (F l.121 names "too short" as a counterforce) | F l.121 | **candidate (C1)** |

### Weights and join-defaults without a switch (`score()`, S l.1756–1883)
| what (reason string) | file:line | canon ID | status today | rests on | DEFECT? |
|---|---|---|---|---|---|
| `[ours m37 (c)/m39]` a bare coordinated word (−3) | S 172, 1125–1126 | m37 (c) / m39 | live weight `[ours]` | F l.102 | no |
| `[tendency m84]` a list member without its own phrase (−2) | S 171, 1189–1192 | m84 | live weight | F l.100 | no |
| `[ours m40]` inside a subject (−2, at m93's sites) | S 173, 1319 | m40 / m93 | live weight | F l.74, l.104 | no |
| `[tendency a63]` an appositive to a subject (+1) | S 176, 1779–1780 | a63 | live weight | F l.99 | no |
| new participant (D3a, +1) | S 1783–1785 | matrix D3 | live | F l.89 | no |
| fronted time frame (D3b, +1) | S 1794–1797 | w54 | live | F l.89 | no |
| fronted place frame (D3b, +1) | S 1798–1801 | w54 | live | F l.89 "a discontinuity of place scores the same way" | no |
| `[ours BOFM-EP-1]` *according to*: manner binds (−1) | S 1806–1808 | BOFM-EP-1 | ground first | C l.2329 "until then it stays a REVIEW tiebreaker"; F l.166 allows "A low weight" | no (note: the canon text says a tiebreaker, the code runs a weight) |
| `[ours]` a series of three or more (+1) | S 1811–1812 | the N=3+ cliff (w46) | live weight `[ours]` | F l.103; F l.176 "survives only as w46's weight" | no |
| `[ours w48]` a series already broken (+2) | S 155, 1813–1814 | w48 | live weight `[ours]` | F l.90 | no |
| `[ours w48]` all or none (−2) | S 1830–1831 | w48 | live weight `[ours]` | F l.90 | no |
| a member with its own dependent (+1) | S 1834–1836 | none found (the comment cites Hoek-2018, Chafe-1994) | unknown | none | no / unknown |
| a repeated opener; a parallel member; a series (D4, +1/+2) | S 1838–1846 | w60 / m47 / m102 | live weight | F l.90 | no |
| a marker (D5, +1) | S 1848–1849 | §2.2 registry | live | F l.91 | no |
| an interruption (+1) | S 1850–1851 | S-c / S-f | live | F l.92 | no |
| a new referent (+1) | S 1852–1853 | matrix | live | F l.93 | no |
| describes a named noun (0) | S 1854–1855 | a70 | live | F l.85 | no |
| `[tendency a67]` shared subject, own complement (+1) | S 174, 1859–1861 | a67 | live weight | F l.98 | no |
| the same subject continues (D6, −1) | S 1862–1863 | continuity counterforce | live; whether it fits the both-tail-signs rule: unknown | F l.120 "One tail sign never joins (m88)" | no / unknown |
| join-default: reason / purpose (−2), at a clause seam, ≤13 counted words | S 1866–1878, 2121–2125 | a21 (i), step 3 | live | F l.127 "reason and purpose clauses … join by default inside a sentence — readers-bofm a21–a23" | no |
| the same join-default on a line past 13 counted words | S 2121–2125 | a21 (ii), keep-reason | pending gold-score | F l.153 | **yes (D1)** |
| the same join-default when the opener is *insomuch* | S 1875 | BOFM-R27 | default (split) | C l.2035 | **yes (D5)** |
| positive signs at a join-default site (D3a/D3b/D4/D5 only) | S 146, 2121–2123 | step 3 | live | F l.127 "a shift of vantage, parallelism weighted by register (m47), an author marker" | no |

### Seams, size and other rules without a switch
| what | file:line | canon ID | status today | rests on | DEFECT? |
|---|---|---|---|---|---|
| S-a, clause-like | P 80–81 | F step 1 | live | F l.25 | no |
| S-b, member (conj) | P 105–106 | F step 1 | live | F l.24–25 | no |
| S-c / S-f, apposition or vocative and its far edge | P 113–114 | m105 | live (except D6) | F l.26 | see D6 |
| S-c disjuncts (*according to the words of* + a speaker; *verily*; *saith the Lord*) | P 154–183 | BOFM-EP-1 (the source reading) | ground first | C l.2329 | no / unknown (it opens a seam while the canon holds EP-1 as a review tiebreaker) |
| S-d, fronted; a lone *behold* ends the fronted part | P 117–136 | F step 1 / w62 | live | F l.89 (S-d); F l.59 | no |
| S-h, an adjunct phrase; S-c, an *even*-phrase (w53) | S 286–340 | w52 / m100 / w53 | live (BoFM's calibration is the w37 simulation) | F l.37, l.51; F l.28 | no |
| S-f after a nonrestrictive aside inside a subject | S 377–404 | m105 | live | F l.26 | no |
| rank: S-a 3, S-g 2, S-h 0 | S 50 | Levelt rank / w52 | live (S-g's rank is inert) | F l.24 | no |
| pressure bands, threshold 5, outer bound 25 | S 53, 59, 182–188 | w37 / w40 / m92 | default (calibration) | F l.127 "Weights, curve and threshold are per-corpus calibration starting points"; F l.139 | no |
| a forced split past the outer bound at any seam | S 2126–2131, 2160–2161 | w59 (a) vs the outer bound | live; the framework lines conflict | F l.161 vs F l.139 | **candidate (C2)** |
| a line past the outer bound with no licensed seam stays whole | S 2102–2103 | outer bound / review tier | live | F l.139, l.144 | **yes (D8)** |
| an aside broken off before is licensed after (m80) | S 2144–2159 | m80 / m91 rev 4 | live | S l.2141 comment; framework line not found: unknown | no |
| the a61 parse overlay (two blind readers) | S 642–680 | a61 | live (simulation only) | S l.643 docstring; DLa row: unknown | no / unknown |
| `repair_frame_time` (a frame hung on *came to pass*) | S 749–768, 359 | w54 | live; gold-scored: unknown | S l.750 docstring | no / unknown |
| `repair_save_clause` | S 723–747, 360 | w50 as narrowed | live; gold-scored: unknown | S l.724 docstring | no / unknown |
| `repair_lemmas` (irregular pasts) | S 361; `irregular_pasts.py` l.47 | m101 rev 3 | live; gold-scored: unknown | F l.116 "fixed in the parse cache by a lemma map" | no / unknown |

---

## Counts and other findings

- **Switches:** 51 distinct names. That is 46 `SEAM_*` in `seam_sim.py`, 2 more in `seam_probe.py` (`SEAM_W62`, `SEAM_SA_PRED`; it also reads `SEAM_SG` and `SEAM_M105_BARE`), and 3 `BOFM_*` in `bofm_generate.py`.
- **Rows:** 123 in the full table:
  - 51 switches;
  - 33 bars without a switch;
  - 23 weights and join-defaults;
  - 16 seams and size rules.
- **DEFECT rows:** 8 (D1–D8) plus 2 candidates (C1, C2). In the full table, D1 and D5 each have their own row; D2, D3 and D4 sit under `SEAM_R7INF` and `SEAM_AICTP`; D6 sits under `SEAM_M105_BARE`.
- **Stale canon texts (not engine defects):** a72 lifted a27, but these still carry a27 as a join-default:
  - C l.358;
  - F l.127;
  - RL row 69 (generated; a72 does not use one of the generator's link keywords, so it misses the link).
- **Stale code comments:**
  - S l.1828 says `W48_PHRASE` was "measured not adopted", yet it defaults to 1.
  - S l.1425 calls m107 "open for Stan"; DLm l.119 records it ruled (a).
  - S l.2086 tags a73 `[grammar]`.
