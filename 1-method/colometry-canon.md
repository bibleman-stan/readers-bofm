# BofM Colometry — Operating Canon

**Version:** 3.0 (2026-05-11 — four-plane architectural restructuring; framework extracted to atu-method/1-method/framework.md)
**Predecessors:**
- v2.0 (2026-04-19) — superseded; framework material lived in §0/§1/§2/§7 prose. Now pointered to atu-method.
- v1.0 (`archive/colometry-canon-v1-retired-2026-04-19.md`) — retained for reference, no longer authoritative.

---

## How to use this document

This canon is the BoFM-corpus instantiation of the ATU methodology framework. Universal framework material (mission, generative principle, structural justifications, merge-overrides, decision procedure, change protocol) lives in [`atu-method/1-method/framework.md`](../../atu-method/1-method/framework.md); this document holds BoFM-specific rule detail and operational artefacts.

**For humans** reviewing the method or wanting WHY-content: see [`atu-method/1-method/framework.md`](../../atu-method/1-method/framework.md) (universal framework) + [`atu-method/2-evidence/scholarship/bofm/`](../../atu-method/2-evidence/scholarship/bofm/) (per-rule rationale, grammatical grounding, empirical evidence, intellectual lineage, adversarial history).

*Citation repair (2026-12-03, from the atu-nlp-wiki hostile canon audit under w65).* Several companions give this method a lineage in the "per-cola" layout of Codex Vaticanus and Codex Sinaiticus. That claim is false. Aland-1995 describes both as column codices: Sinaiticus "4 cols., 48 ll." (p.107), Vaticanus "3 cols., 42 ll." (p.109). The codex Aland calls "written in sense lines" is D 05 (p.109). Read every Vaticanus/Sinaiticus per-cola claim in a companion as corrected here; the companion files are atu-method's to fix.

**For robots** applying the method to v2-mine sources: read **Part II — Operating Rules** below (§3 Quick-Reference, §3.5 Precedence Hierarchy, §4 Layer 1 Pointers, §5 Rule Detail, §6 Validator Suite). Each rule's force is now set by its basis (atu-nlp-wiki w65 (a), Stan 2026-12-03); see the force summary under §3. ~~The §3.5 Precedence Hierarchy is the single source of cross-rule precedence ordering — per-rule Precedence fields reference it by tier. Validator output is a **work queue**, not a review queue. `STRONG-*-CANDIDATE` tags are application-ready Category A by default; `REVIEW-REQUIRED` items are the only flags requiring per-item editorial judgment.~~ *Retired (readers-bofm a48, Stan 2026-12-01):* the ratified retraction log (readers-bofm a48) retracts validators as producers, and w65 (a) replaces strict tier precedence with weighing below the bars. Validator output is a list of candidates, not application-ready edits; in doubt a case goes to v3/v4 with the published line kept (atu-method m41).

**For updating this document:** see [`atu-method/1-method/framework.md §7 Change Protocol`](../../atu-method/1-method/framework.md) for the universal change protocol (12 mandatory-audit triggers, audit-skippable categories, commit-msg discipline). BoFM-canon-specific extensions to that protocol (audit-trail file convention, scholarship-companion convention) are noted in §7 below.

---

# Part I — Method (pointer-only; framework material in atu-method)

## 0. Purpose and Stance

**Pointer to framework.** Universal mission, method (sense-driven mission + syntax-constrained method), pragmatic stance, and scope statements are codified at [`atu-method/1-method/framework.md §0`](../../atu-method/1-method/framework.md). This canon does not duplicate that prose.

BoFM-specific framing — Royal Skousen's *The Earliest Text* (2009/2022) as the intellectual-lineage trigger; v2-mine source-file conventions for editorial work; BoFM-archaic English register (KJV-derivative) governing the rule-set's lexical choices — is referenced in §5 rule entries where applicable. Skousen's sense-line work was the parent precedent for BoFM; the sibling readers-gnt and readers-tanakh projects extend the methodology analogically.

---

## 1. The Framework — Proposition-First, Syntax-Constrained

**Pointer to framework.** The cross-corpus method is in [`atu-method/1-method/framework.md`](../../atu-method/1-method/framework.md), which this canon does not duplicate. Its main parts:
- the criterion: a line's edges are licensed, guarded and not joined. It is applied in steps (§2): licence, guard, activation (with the boundary matrix), and outside witnesses.
- the guard (§2.1): forward closure and backward containment, with the **named classes** (m46, ruled as m81 on 2026-12-01). Class 1 is m45, descriptive participial asides. Class 0 is this canon's six §F allowances, m40's heavy members and the cataphoric carve-out. Each is kept in its present scope and owes a re-audit under the class gate.
- the explicit-marker licence (§2.2), the pipeline (§3), and change discipline (§7). The N=3+ cliff now lives in §2.1 and [`atu-method/1-method/cross-corpus-principles.md`](../../atu-method/1-method/cross-corpus-principles.md) §1.9.

*(Until 2026-12-01 this pointer described an older framework §1. That §1 held a "generative principle (each proposition splits by default)", J1–J5, M1–M4, a five-step procedure and the camera-angle test. The current framework §1 is "Purpose" and carries none of them. M3 was retired 2026-06-06. Where those names appear below, they are BoFM's own rules or their history, and they are judged under framework §2.)*

*(Since 2026-12-03, atu-nlp-wiki w67 (a), Stan: "w67 - a": J2 (portrait accumulation) is retired; J5 (substantive adjunct) is retired into framework S-h, so a J5 pointer below now means an S-h seam; Parallel-List Uniformity is retired into w48. readers-bofm a48 already retracted J1–J5, M1–M4 and the N=2/N≥3 adjudication; under atu-nlp-wiki w66 (5) the N≥3 cliff survives only as w46's weight.)*

**BoFM-corpus instantiations of the framework:**

- **M1 bonded-pair list (verb pairs, corpus-attested):** `{repent, believe}`, `{weep, gnash}` (verbal-extrapolated from canonical nominal hendiadys), `{fight, quarrel}`, `{bless, sanctify}`, `{fear, tremble}`, `{murmur, complain}`, `{hunger, thirst}`. M1 verb-pair protection fires only on N=2 verb-coordination per the N=2-only caveat in atu-method/1-method/framework.md §1.5. Detector reference: `5-machinery/validators/colometry/validate_polysyndetic_verb_chain_ud.py`.
- **M1 nominal-pair canonical cases:** *grace and mercy*, *heaven and earth*, *dust and ashes*, *flesh and blood*, *soul and body*, *weeping and gnashing of teeth*, *faith and repentance*.
- **J3 named patterns** (operational sub-rules under speech-act announcement):
  - **Verily formula** — *"Verily I say unto you"* / *"Verily, verily, I say unto you"*: 32 instances total, all in 3 Nephi. ~~Formula stands on its own line; content clause leads next line.~~ *Retired (readers-bofm a17, Stan 2026-11-30; reverses a3):* the formula frames the speaker's own words, so it joins what follows. See §5 J3-pattern documentation.
  - ***Saith the Lord* parenthetical** — mid-prophecy oracle-authentication tag. ~54 corpus instances stacked as own line; ~26 corpus splits applied per the 2026-04-26 sweep. See §5 J3-pattern documentation.
- **J5 substantive-adjunct canonical case** (*J5 retired into framework S-h, atu-nlp-wiki w67 (a), Stan 2026-12-03; kept as an S-h example*)**:** Alma 52:18 year-formula temporal PP (15-word filling of AICTP "when" slot). See §5 BOFM-R23 (Date Colophon) for the year-formula operational signature.
- **Authorial Asymmetry corpus precedents** (*a default since atu-nlp-wiki w67 (a), Stan 2026-12-03*)**:** 2 Nephi 9:27-38 wo-series (9:30 expanded; 9:31-37 compact; 9:38 closes with embedded triad); 3 Nephi 12:1-12 Sermon-at-the-Temple expansions vs Matthean parallels.
- ~~**Parallel-List Uniformity canonical case:** Moroni 10:8-17 spiritual-gifts list (9 members; 3 outliers per 2026-04-26 sweep; merge-dominant treatment).~~ *Retired (atu-nlp-wiki w67 (a), Stan 2026-12-03):* Parallel-List Uniformity is retired into w48 (every member of a broken series is weighted to break alike).

---

## 2. Autonomy Boundary — Categories A / B / C

**Pointer to framework.** Categories A (Mechanical, mandatory), B (Editorial, judgment-required), C (Theological / textual-critical), the Mechanical-Rule Authority principle, the default-handling under uncertainty, and the Scope/Precedence/Closed-List Diagnostic are codified at [`atu-method/1-method/framework.md §2`](../../atu-method/1-method/framework.md). This canon does not duplicate that prose.

Per-rule Category assignments are in each §5 entry's `Category:` header field.

**BoFM-specific instances:**
- Category A: clean mechanical-rule hits per §5 detector verdicts (e.g., ~~BOFM-R7 purpose-clauses,~~ BOFM-R17 complement integrity, BOFM-R10 V+DO bond). *Since readers-bofm a48 (Stan 2026-12-01), Category A no longer means "auto-apply" (see §3, Category semantics). [BOFM-R7](<#BOFM-R7: Purpose Clauses Break>) left Category A when it folded into a purpose keep-reason (atu-nlp-wiki w57 (d), Stan 2026-12-03). [BOFM-R10](<#BOFM-R10: Never Split Verb from Direct Object>) and [BOFM-R17](<#BOFM-R17: Complement Integrity>) are now pointers to the framework guard's grammar bars (atu-nlp-wiki w71 (b), Stan 2026-12-03).*
- Category B: rhetorical-shape decisions (e.g., BOFM-R22 INTRODUCING-vs-REFERENCING divine title appositive at first occurrence; BOFM-EP-3 inverted-predicate own-line treatment).
- Category C: doctrinal weight (e.g., Moroni 4:3 / 5:2 sacrament-prayer divine-title vocative under BOFM-R15 precedence; 1 Nephi 22 millennial-prophecy line breaks where break placement affects covenant theology).

---

# Part II — Operating Rules (for robots applying the method)

## 3. Quick-Reference Rule Table

Per-rule operational detail lives in §5. Each rule's full template entry (Status / Category / Decidability / Layer / Rule / UD signature / Scope / Exclusions / Precedence / Examples / Implementation) is at §5; this table is the index.

| # | Name | Status | Category | Layer | §5 Anchor | Detector |
|---|------|--------|----------|-------|----------|----------|
| BOFM-R1 | AICTP formula integrity | Retired as a standalone rule 2026-12-03 (w67 (a)); variants moved to the frame registry under BOFM-R16 | A | 3 | §5 BOFM-R1 | `5-machinery/validators/colometry/validate_rule_01_ud.py` |
| BOFM-R5 | Equivalence "or" as appositive | Active | B | 3 | §5 BOFM-R5 | `5-machinery/validators/colometry/validate_rule_05_ud.py` |
| BOFM-R6 | Causal clauses break | Active | A | 3 | §5 BOFM-R6 | `5-machinery/validators/colometry/validate_rule_06_ud.py` |
| BOFM-R7 | Purpose clauses break | Folded into a purpose keep-reason 2026-12-03 (w57 (d)); counts once gold-scored | — | 3 | §5 BOFM-R7 | `5-machinery/validators/colometry/validate_rule_07_ud.py` |
| BOFM-R9 | Line-final CCONJ forbidden | Active | A | 1 | §5 BOFM-R9 (Layer-1 pointer) | `5-machinery/validators/syntax/validate_line_final_tokens.py` |
| BOFM-R10 | V + DO split forbidden | Active | A | 1 | §5 BOFM-R10 | `5-machinery/validators/colometry/validate_rule_10_ud.py` |
| BOFM-R11 | Line-final DET forbidden | Active | A | 1 | §5 BOFM-R11 (Layer-1 pointer) | `5-machinery/validators/syntax/validate_line_final_tokens.py` |
| BOFM-R12 | Line-final AUX / compound-verb under shared aux | Active | A | 1+3 (mixed) | §5 BOFM-R12 | `5-machinery/validators/syntax/validate_line_final_tokens.py` + `5-machinery/validators/syntax/validate_rule_12_compound_verb.py` |
| BOFM-R13a | Line-final ADP forbidden | Active | A | 1 | §5 BOFM-R13a (Layer-1 pointer) | `5-machinery/validators/syntax/validate_line_final_tokens.py` |
| BOFM-R15 | Vocative indivisible | Active | A | 3 | §5 BOFM-R15 | `5-machinery/validators/colometry/validate_rule_15_vocative.py` |
| BOFM-R16 | AICTP dangling "that" | Active | A | 3 | §5 BOFM-R16 | `5-machinery/validators/colometry/validate_rule_16_ud.py` |
| BOFM-R17 | Complement integrity | Active | A | 3 | §5 BOFM-R17 | `5-machinery/validators/colometry/validate_rule_17_ud.py` |
| BOFM-R18 | Fixed idiom integrity | Active | A | 3 | §5 BOFM-R18 | `5-machinery/validators/colometry/validate_rule_18_ud.py` |
| BOFM-R18a | Patriarch-deity-triad fixed formula | Active | A | 3 | §5 BOFM-R18a | `5-machinery/validators/colometry/validate_rule_18a_patriarch_triad.py` |
| BOFM-R19 | Cataphoric / anaphoric relative | Active for the NOUN branch only (a weight, w67 (a)); PRON/DET split superseded (a48); PROPN merge retired (w67 (a)) | ~~A (PROPN/PRON/DET + obligatory-reference NOUN closed-list) +~~ B (NOUN-REVIEW for non-closed-list) | 3 | §5 BOFM-R19 | `5-machinery/validators/colometry/validate_rule_19_ud.py` |
| BOFM-R20 | No-anchor (structural floor) | Active | B | 3 | §5 BOFM-R20 | `5-machinery/validators/syntax/validate_rule_20_ud.py` |
| BOFM-R21 | Participial absolute integrity | Active | A | 3 | §5 BOFM-R21 | `5-machinery/validators/colometry/validate_rule_21_ud.py` + `5-machinery/validators/colometry/validate_participial_phrases.py` |
| BOFM-R22 | Divine title appositives | Retired as written 2026-12-03 (w67 (a)) | B | 3 | §5 BOFM-R22 | (no dedicated validator yet; Cat B = Stan-eye-check) |
| BOFM-R23 | Date colophon integrity | Active | A | 3 | §5 BOFM-R23 | `5-machinery/validators/colometry/validate_rule_23_ud.py` |
| BOFM-R26 | Adjective (or NOUN-as-predicate) + "that" | Active | A | 3 | §5 BOFM-R26 | `5-machinery/validators/colometry/validate_rule_26_ud.py` |
| BOFM-R27 | "Insomuch that" binding | Active | A | 3 | §5 BOFM-R27 | `5-machinery/validators/colometry/validate_rule_27_ud.py` |
| BOFM-R28 | Speech-act announcement after frame | Active | A | 3 | §5 BOFM-R28 | `5-machinery/validators/colometry/validate_rule_28_ud.py` |
| BOFM-R29 | Bare infinitival orphan integrity | Active | A | 3 | §5 BOFM-R29 | `5-machinery/validators/colometry/validate_rule_29_ud.py` (general rule; subsumes BOFM-R7 SCOPE-merge + BOFM-R17 `to`-INF) |
| BOFM-EP-1 | "According to" manner vs. source | Active | B | 3 | §5 BOFM-EP-1 | `5-machinery/validators/colometry/validate_ep_01_according_to_ud.py` (Cat B REVIEW-surfacer; no auto-applier per canon) |
| BOFM-EP-3 | Inverted predicate | Active | B | 3 | §5 BOFM-EP-3 | (no dedicated validator yet; Cat B = Stan-eye-check) |
| BOFM-EP-4 | Title/role + domain | Active | B | 3 | §5 BOFM-EP-4 | (no dedicated validator yet; Cat B = Stan-eye-check) |
| BOFM-EP-5 | Virtue/vice lists | Active | B | 3 | §5 BOFM-EP-5 | (no dedicated validator yet; Cat B = Stan-eye-check) |
| BOFM-M4-1 | Subject-orphan predicate completion | Superseded 2026-12-01 (a48) | A (closed-list shapes) + B (length-backstop) | 3 | §5 BOFM-M4-1 | `5-machinery/validators/colometry/validate_m4_bofm_1_subject_orphan.py` |

**Status semantics:** Active = settled, fires per detector signatures. Proposed = awaiting corpus-sweep verification per the framework's adoption protocol at [`atu-method/1-method/framework.md §7.8`](../../atu-method/1-method/framework.md). Retired = no longer governs. Since 2026-12-03, when w67 (a) retired several rules, this canon keeps retired rules and retired clauses in place (its own convention, after a55's), struck through and marked "Retired (ruling, date)", so the history stays readable. ~~(none in current canon; retired rules would be archived)~~

**Category semantics:** A = Mechanical, mandatory ~~(rule firing IS the approval; auto-apply by default)~~. B = Editorial, judgment-required (flag and discuss). C = Theological / textual-critical (hand-curation only). *Retired (readers-bofm a48, Stan 2026-12-01): "rule firing IS the approval; auto-apply by default". The ratified retraction log retracts validators as producers. A rule's force is now its level under w65 (a) (bar, weight, default, ground first), given in the force summary below and in each entry's **Force** line.*

**Layer semantics:** 1 = generic English-grammar break-legality (refer to [`legacy-data/syntax-reference/ud-taxonomy.md`](../../legacy-data/syntax-reference/ud-taxonomy.md) §7). 3 = project-specific editorial overlay (BoFM rule detail in §5). Layer-1 pointer rules (BOFM-R9, BOFM-R11, BOFM-R13a) have short §5 entries that cross-reference the ud-taxonomy table. *Relabeled (atu-nlp-wiki w67 (a), Stan 2026-12-03): the Layer-1 bars are ruled transfers of a speech tendency (Levelt-1989 p.304 (v), as the canon audit reads it), not "generic English grammar".*

**Guidelines** (useful tendencies, not strict rules): line length as signal; vocative splitting nuances; fronted adverbials; ~~line reordering (rare)~~ *(line reordering retired, atu-nlp-wiki w67 (a), Stan 2026-12-03)*. (Compound list break signals are now a named sub-rule under structural justification 1 — no longer in this guideline list.)

**Force of each rule** (atu-nlp-wiki w65 (a) and w67 (a), Stan 2026-12-03: *"w65 - a"*, *"w67 - a"*; w66, *"we'll go w/your recs"*). A rule's force may not exceed its basis. Below the bars, strict tier order gives way to weighing.
- **Bars** (ruled transfers, not "generic grammar"): [BOFM-R9](<#BOFM-R9: Never End a Line on a Conjunction>), [BOFM-R11](<#BOFM-R11: Never End a Line on an Article (Determiner)>), [BOFM-R12](<#BOFM-R12: Never Split Auxiliary from Main Verb>) (a), [BOFM-R13a](<#BOFM-R13a: Never End a Line on a Preposition Seeking Its Object>); [BOFM-R18](<#BOFM-R18: Fixed Idiom Integrity>) narrowed to the short idioms; [BOFM-R18a](<#BOFM-R18a: Patriarch-Deity-Triad Fixed Formula>)'s internal span; the punctuation input filter. The restrictive-relative bind (a48, w47) and the subject bar (m105) stay bars for now (w66 (6)).
- **Weights:** [BOFM-R5](<#BOFM-R5: Equivalence "Or" as Appositive>), [BOFM-R6](<#BOFM-R6: Causal Clauses Break>), [BOFM-R12](<#BOFM-R12: Never Split Auxiliary from Main Verb>) (b), [BOFM-R19](<#BOFM-R19: Cataphoric "That"/Relative Clauses Break; Anaphoric Merge>)'s noun branch, [BOFM-R20](<#BOFM-R20: No-Anchor Rule>), [BOFM-R21](<#BOFM-R21: Participial Absolute Integrity>) (split-leaning, w66 (2)), [BOFM-R23](<#BOFM-R23: Date Colophon Integrity>), [BOFM-R28](<#BOFM-R28: Speech-Act Announcement After Frame>) (heavy, toward the split), [BOFM-R29](<#BOFM-R29: Bare Infinitival Orphan Integrity>), [BOFM-EP-4](<#BOFM-EP-4: Title/Role Stays With Its Domain>), the §2.2 marker registry, §F-1.
- **Defaults:** [BOFM-R27](<#BOFM-R27: "Insomuch That" Binding>) (split; its merge conditions become weights), [BOFM-EP-3](<#BOFM-EP-3: Inverted Predicate>), [BOFM-EP-5](<#BOFM-EP-5: Virtue/Vice Lists>), the "that"-cluster order (classifier order only), the verbum-dicendi deixis test, Authorial Asymmetry, a27's forward-frame join, and a73 (a strong default, not a grammar bar, w66 (1)).
- **Ground first:** [BOFM-EP-1](<#BOFM-EP-1: "According To" Manner vs. Source>), BOFM-R-INV, BOFM-R-WLD.
- **Purpose keep-reason:** [BOFM-R7](<#BOFM-R7: Purpose Clauses Break>) (w57 (d)); it counts once its detector is scored on gold.
- **Retired:** [BOFM-R15](<#BOFM-R15: Vocative Units Are Indivisible>)'s own-line MUST; BOFM-R7's motion list, cap and infinitive MUST NOT; BOFM-R19's proper-noun merge; [BOFM-R22](<#BOFM-R22: Divine Title Appositives>) as written; BOFM-R17's ≥8-word speech exception; [BOFM-R1](<#BOFM-R1: AICTP Formula Integrity>) as a standalone rule (its variants move to the frame registry under [BOFM-R16](<#BOFM-R16: Dangling "That" After AICTP>)); BOFM-R12 (b)'s N≥3 clause; J2; J5 (into S-h); Parallel-List Uniformity (into w48); line reordering; the ≥80% adoption threshold; §F-5; the 130-character length backstop.
- **Pointers to the framework guard:** [BOFM-R10](<#BOFM-R10: Never Split Verb from Direct Object>), [BOFM-R17](<#BOFM-R17: Complement Integrity>) and, folded into BOFM-R17 under w67 (a), [BOFM-R26](<#BOFM-R26: Adjective (or NOUN-as-Predicate) + "That" Complement Stays Together>) (atu-nlp-wiki w71 (b), Stan 2026-12-03: *"w71b"*). The verb–object and verb–complement bars stay bars until the gold pilot tests them; they live in one place, the framework guard (m86, framework §2 step 2 (a)). w67's demotion removes only this canon's duplicate MUST; the bar's behavior is unchanged.

---

## 3.5. Precedence Hierarchy

> **Status (readers-bofm a48, Stan 2026-12-01; atu-nlp-wiki w65 (a), Stan 2026-12-03).** a48 ratified the retraction log, whose 2026-05-17 entries retract J1–J5, M1–M4, the N=2/N≥3 adjudication, the Layer 1/Layer 3 stack and validators as producers. w65 (a): below the bars, strict tier order gives way to weighing. The strict-tier reading of this section is retired. The tiers below are kept as an index of which rules touch which sites and as history; each rule's force is its **Force** line (summary under §3).

~~When two or more rules fire on the same v2-mine location, the following precedence resolves them. Higher tiers win over lower tiers; within a tier, more specific rules win over more general ones. Detectors should encode this hierarchy by filtering candidates that match higher-tier rules out of lower-tier buckets.~~

**TIER 0 — Input filters** (operate before split/merge analysis)
- Punctuation is not a break signal (see §1) — *kept as a bar, an input filter (atu-nlp-wiki w67 (a), Stan 2026-12-03)*
- Versification is not a break signal (see §1)
- **Authorial Asymmetry** (a framework principle, not an R-rule; BOFM-R28 is the speech-act rule) — preserves asymmetric series before any uniformity sweep (see §1) — *a default (atu-nlp-wiki w67 (a), Stan 2026-12-03)*
- ~~**Parallel-List Uniformity** — multi-verse list with shared frame settles uniform treatment (see §1; e.g., Moroni 10:8-17 spiritual gifts)~~ *Retired into w48 (atu-nlp-wiki w67 (a), Stan 2026-12-03).*

**TIER 1 — Layer 1 syntax vetoes** ~~(generic English; hard-fatal)~~ *(bars, relabeled as ruled transfers, not generic grammar: atu-nlp-wiki w67 (a), Stan 2026-12-03; BOFM-R10 is a pointer to the framework guard's verb–object bar, atu-nlp-wiki w71 (b))*
- **BOFM-R9** Line-final CCONJ forbidden — REQUIRED-MERGE
- **BOFM-R11** Line-final DET (article) forbidden — REQUIRED-MERGE
- **BOFM-R12** Line-final AUX seeking main verb forbidden (simple case) — REQUIRED-MERGE
- **BOFM-R13a** Line-final ADP seeking object forbidden — REQUIRED-MERGE
- **BOFM-R10** V + DO bond — REQUIRED-MERGE

~~Layer 1 violations are MALFORMED, not editorial. Always wins.~~ *Relabeled (atu-nlp-wiki w67 (a), Stan 2026-12-03):* the line-final function-word bars hold as ruled transfers; they are not "generic English grammar". *Note:* BOFM-R12 simple-case is the within-predication AUX+verb bond; it does NOT apply BETWEEN coordinate members of a polysyndetic chain that share AUX (see Tier 5 / Justification 1 below; Helaman 3:16 precedent).

**TIER 2 — Indivisibility / formula / vocative**
- **BOFM-R1** AICTP formula integrity (most specific — closed token sequence)
- **BOFM-R16** AICTP dangling "that" (couples to BOFM-R1)
- **BOFM-R23** Date colophon integrity
- **BOFM-R18** Fixed idiom integrity
- **BOFM-R15** Vocative indivisibility (wins over BOFM-R22 inside vocative environment; wins over BOFM-R17 when vocative on matrix line)

Lexicalized closed-list units. Triggers leave no room for proposition-level analysis inside the frame.

**TIER 3 — Complement integrity**
- **BOFM-R26** Adjective + that complement (most specific — direct ADJ head)
  - Wins over BOFM-R7 when matrix lemma ∈ BOFM-R26 closed list (see §5 BOFM-R26 `RULE_26_HEAD_LEMMAS`; current state: `{possible, expedient, desirous, necessary, needful, impossible, better, well, requisite}` ADJ + `{wisdom}` NOUN-as-predicate; `meet` dropped 2026-05-10 per zero-corpus-fit)
- **BOFM-R17** Verb + complement (six closed verb classes + topic-PP extension)
  - Yields to BOFM-R26 when ADJ is the direct head; wins over BOFM-R19 when both apply
  - ~~Yields to **J3 (speech-act announcement)** when the ccomp body is ≥8 word tokens under a short speech-tag (see §5 BOFM-R17 speech-indirect long-complement exception)~~ *Retired (atu-nlp-wiki w67 (a), Stan 2026-12-03): the ≥8-word speech exception.*
  - Yields to **J1 (formally-marked parallel that-series)** at N≥3 — coordinate that-clauses under one matrix verb fall under Justification 1 stacking
  - Other named exceptions (§5 BOFM-R17): direct discourse, AICTP-that, purpose-that, divine recitativum

Matrix predication is grammatically incomplete without complement.

**TIER 4 — Default-merge precedence over split-triggers (M-overrides)**
- **M1** Gorgianic Bonded Pair (N=2 synonymy/cognate/hendiadys merge)
  - True synonymy only; sequential narrative bonding is NOT M1 (see §1 M1 SCOPE)
- **M2** = BOFM-R17 (alias)
- ~~**M3** Bare-Governor Indivisibility (extension: bare trailing participials)~~ *Retired 2026-06-06; listing struck under readers-bofm a48.*
- **M4** Fragmented atomic thought-unit *(M1–M4 retracted, readers-bofm a48; M4's case is the framework §2.1 guard)*
  - Does NOT fire on members of justification-1 series at N≥3 or justification-5 substantive adjuncts (§1 M4 SCOPE)

Split-trigger fires but resulting fragment fails atomic-thought.

**TIER 5 — Split-triggers (generative principle + structural justifications)** *(the generative principle and J1–J5 were retracted by readers-bofm a48; [BOFM-R6](<#BOFM-R6: Causal Clauses Break>), [BOFM-R7](<#BOFM-R7: Purpose Clauses Break>) and [BOFM-R27](<#BOFM-R27: "Insomuch That" Binding>) are no longer split-triggers. readers-bofm a21 (Stan 2026-11-30) made all three join their main clause by default; atu-nlp-wiki w67 (a) (Stan 2026-12-03) then set BOFM-R6 as a weight and BOFM-R27 as a split default, and w57 (d) folded BOFM-R7 into a purpose keep-reason)*
- **Generative principle:** each proposition splits by default (see §1)
- **Justification 1:** formally-marked parallel series — at N≥3 wins over Tier 4 merge-overrides (Helaman 3:16 cliff). At N=2, see Tier 6 N=2 adjudication.
  - Compound-list break-signals govern object-lists
  - Polysyndetic verb-chains: each member earns own beat, even with shared AUX (BOFM-R12 protects WITHIN one predication, not BETWEEN coordinate members)
- ~~**Justification 2:** portrait accumulation~~ *Retired (atu-nlp-wiki w67 (a), Stan 2026-12-03).*
- **Justification 3:** speech-act announcement (incl. *saith the Lord* parenthetical)
- **Justification 4:** classical commata
- ~~**Justification 5:** substantive adjunct as own focus~~ *Retired into framework S-h (atu-nlp-wiki w67 (a), Stan 2026-12-03).*
- **BOFM-R6** Causal "because" — yields to "because of NP" PP-construction (advcl head must be VERB or ADJ); fronted-because routes to REVIEW
- **BOFM-R7** Purpose finite "that + MODAL"
  - Yields to **BOFM-R27** when compound mark is *insomuch that*
  - Yields to **BOFM-R26** when matrix is ADJ/NOUN in the BOFM-R26 closed list (see §5 BOFM-R26; pointer-only here to avoid drift)
  - Yields to **result-clause reading** when *so/such* (as advmod or amod) scopes the matrix's modifier AND the *that*-clause is in advcl-result attachment (consecutive consequence). Surface presence of *so/such* alone is not sufficient — *such great X (NP) that ye may Y* is genuine BOFM-R7 purpose.
  - ~~Yields to **Parallel-List Uniformity** within multi-verse lists (e.g., Moroni 10:8-17)~~ *(Parallel-List Uniformity retired into w48, atu-nlp-wiki w67 (a))*
- **BOFM-R19** Cataphoric vs anaphoric "that"/which
  - ~~Cataphoric STRONG-SPLIT requires PRON or DET head (generic forward-pointer)~~ *Superseded (readers-bofm a48): a restrictive relative binds to its head.*
  - ~~PROPN head → STRONG-MERGE (anaphoric, named referent)~~ *Retired (atu-nlp-wiki w67 (a), Stan 2026-12-03).*
  - NOUN head → REVIEW (ambiguous without discourse context) — *a weight (atu-nlp-wiki w67 (a))*
  - Yields to BOFM-R17 when both apply
- **BOFM-R21** Participial absolute (subject-bearing)
- ~~**BOFM-R22** Divine title appositive INTRODUCING (yields to BOFM-R15 in vocative env)~~ *Retired as written (atu-nlp-wiki w67 (a)).*
- **BOFM-R27** *Insomuch that* consecutive (3-condition test for merge: rc≤8 words, subject continuity, no camera shift) — *a split default; the merge conditions are weights (atu-nlp-wiki w67 (a))*
- **BOFM-R28** Speech-act announcement after intervening frame

These GENERATE breaks. Each yields to higher tiers when those fire.

**TIER 6 — N=2 adjudication** (cross-cuts Tier 4 vs Tier 5) *(the N=2/N≥3 adjudication is retracted, readers-bofm a48; under atu-nlp-wiki w66 (5) the N≥3 cliff survives only as w46's weight)*

When a coordinate construction has exactly 2 members, apply the M1 verb-synonymy paraphrase test:
- Synonymous / cognate / intensification → merge (Tier 4 wins)
- Distinct non-synonymous → split (Tier 5 wins)

Applies to: M1 pairs, BOFM-R12 N=2 compound-verb under shared AUX, BOFM-R17 N=2 that-series.
Does NOT apply to: appositives (BOFM-R22, BOFM-R15+appositive).

At **N≥3** the test is moot — Justification 1 wins over merge-rules unconditionally (Helaman 3:16 cliff).

**TIER 7 — Editorial tiebreakers** (post-hoc only; fire after Tiers 1-6 settle)
- **BOFM-EP-1** *according to* manner vs source — *ground first (atu-nlp-wiki w67 (a))*
- **BOFM-EP-3** Inverted predicate — *a default (w67 (a))*
- **BOFM-EP-4** Title + domain — *a weight (w67 (a))*
- **BOFM-EP-5** Virtue/vice lists — *a default (w67 (a))*
- Single-image / camera-angle diagnostic (image-test)

**TIER 8 — Structural fallback**
- **BOFM-R20** No-anchor: every line must carry an anchor; failures resolve via merge or restructure — *a weight (atu-nlp-wiki w67 (a), Stan 2026-12-03)*
  - Exemptions: single-line verses, speech-intro prefixes, sentence-connectives, lines passing any structural justification (J1-J5)

Floor-check after all generative/subtractive rules have fired.

### 3.5.1 Sub-hierarchy: the "that"-cluster

The "that" complementizer is the most-collided token in the canon. Six rules can fire on a "that"-clause; precedence is most-specific-first:

1. **BOFM-R1 / BOFM-R16** AICTP "that" — token sequence "And it came to pass that"
2. **BOFM-R26** ADJ + that complement — head_upos == ADJ, or head copular+ADJ
3. **BOFM-R17** VERB + that — head_upos == VERB, lemma ∈ governor classes
4. **BOFM-R27** Insomuch that — advcl with mark "insomuch that" (multi-token MWE)
5. **BOFM-R7** Purpose advcl + modal — advcl with mark "that" + modal aux
6. **BOFM-R19** Relative "that"/which — acl:relcl

~~Detectors should test in this order; the first match wins.~~ *A default, as classifier order only (atu-nlp-wiki w67 (a), Stan 2026-12-03).* Detectors classify a *that*-clause in this order; the order says which rule a clause belongs to, not which rule outranks another. Each outcome takes its own rule's force.

### 3.5.2 N=2 vs N=3+ cliff

*Retracted (readers-bofm a48, Stan 2026-12-01): the N=2/N≥3 adjudication. Under atu-nlp-wiki w66 (5) the N≥3 cliff survives only as w46's weight. Kept below as history.*

The N=2 Adjudication Principle and the N≥3 Justification-1 cliff (Helaman 3:16 precedent) are load-bearing across M1, BOFM-R12, BOFM-R17, and the polysyndetic-verb-chain detector. Any rule operating on a coordinate construction must distinguish the two cases:

- **N=2:** apply the M1 synonymy test (Tier 6 above)
- ~~**N≥3:** Justification 1 wins; each member earns its own beat regardless of shared AUX~~

---

## 4. Layer 1 Reference Pointers

Data tables that belong to generic English grammar live in the Layer 1 reference, not here. This section holds the cross-references.

### 4.1 The "That"-Taxonomy

Authoritative table: [`legacy-data/syntax-reference/ud-taxonomy.md`](../../legacy-data/syntax-reference/ud-taxonomy.md) **Part 4 — The "That"-Taxonomy in UD Terms**. Maps each grammatical type of *that* to its UD signature, CGEL vocabulary, and the rule that fires.

**Quick orientation:**
- Complementizer (verb/adj/noun complement, extraposed subject) → Rules 17, 26, 19, 1/16/18
- Relative pronoun → Rule 19 (content-dependent)
- Adverbial subordinator (purpose) → Rule 7 (~~BREAK before *that*~~ a purpose keep-reason since atu-nlp-wiki w57 (d), Stan 2026-12-03)
- Adverbial subordinator (result, *insomuch that*) → Rule 27 proposed (conditional)
- Demonstrative → not clause-introducing, no colometric rule applies

### 4.2 Line-Final POS Prohibitions

See [`legacy-data/syntax-reference/ud-taxonomy.md`](../../legacy-data/syntax-reference/ud-taxonomy.md) **§7 Break Legality Reference** — rows for `CCONJ` (Rule 9), `DET` (Rule 11), `AUX` (Rule 12), `ADP` (Rule 13a), all marked `REQUIRED-MERGE` per generic English grammar. Validator: `5-machinery/validators/syntax/validate_line_final_tokens.py`.

---

*BofM-specific data (Rule 17 verb classes, Rule 18 fixed-idiom list, Rule 19 which-clause tree) now lives inline in §5 with the rules themselves. The five structural justifications live in §1 "The Five Structural Justifications (Closed List)" as core methodology, not reference data.*

---

## 5. The Rules (Detail)

*Each rule below follows the operational template specified in [`atu-method/docs/rule-template.md`](../../atu-method/docs/rule-template.md) — MISRA-style with RFC 2119 normative keywords. Rationale, grammatical-grounding citations, audit-trail narratives, and corpus-empirics histories are extracted to the per-rule scholarship companion in [`atu-method/2-evidence/scholarship/bofm/`](../../atu-method/2-evidence/scholarship/bofm/) (cross-referenced from each rule's Implementation block).*

<!-- ===== §2.2 Marker Registry (BoFM) ===== -->
### §2.2 Marker Registry — BoFM instantiation

**Status:** Active
**Category:** ~~A (Mechanical, mandatory — registry membership + the three entry conditions ARE the approval)~~
**Force:** a weight (atu-nlp-wiki w67 (a), Stan 2026-12-03: *"w67 - a"*). The registry is the closed list of a break-favouring motivation, not a Category A licence; "ARE the approval" is retired with Category A auto-apply (readers-bofm a48).
**Layer:** 3
**Framework pointer:** [`atu-method/1-method/framework.md §2.2`](../../atu-method/1-method/framework.md) — "The explicit-marker license (secondary criterion)". This section is the BoFM-corpus instantiation of that license; it is the corpus's FIRST registered §2.2 instance and is recorded here per the framework's "Registry discipline" mandate (each marker + bidirectional-test status + worked example).

The §2.2 marker license is a narrow, closed-list **break-license** — NOT an ATU-from-fragment rule. It does not certify an incomplete fragment as a thought. It permits a break, at an author-placed marker, between cola that are *already* closure-eligible under the bidirectional test (often via §2.1 ellipsis-restoration) but that the KEEP-AS-IS default would otherwise hold merged. The marker signals that this closure-eligible beat is a distinct authorial thought-move (escalation, restatement, enumerated parallel assertion).

#### The registry (closed list)

~~~yaml
MARKER_REGISTRY:
  - "yea"            # single lexeme; asseverative escalation / amplification marker
  - "or rather"      # fixed two-word self-correction connective (lexicalized bigram)
~~~

`yea` is a single discrete lexeme. `or rather` is a fixed two-word self-correction connective, matched as an exact bigram (it is lexically fixed — not a positional, anaphoric, or inferred-parallelism pattern); per framework §2.2(i) it qualifies as a fixed multi-word discourse lexeme. Adding any further marker is a framework §7.3 closed-list-extension audit trigger.

#### Entry conditions (all three required; framework §2.2(i)–(iii))

A token enters the registry — and a registered marker fires a break — ONLY when all three hold:

1. **(i) Single discrete author lexeme.** A single lexeme (or a fixed lexicalized multi-word discourse marker), NOT a repeated/positional pattern and NOT an anaphoric element repurposed as a marker.
2. **(ii) Closure-eligible under the bidirectional test (the "FINITE verb only" gate).** The colon the marker heads is propositionally complete minus the marker EITHER via (a) its **own** finite verb + own subject within the colon, OR (b) its top predication is an `advcl`/`obl` whose **governing verb is a FINITE VERB/AUX** in the prior (`before`) parallel clause — i.e. a *gapped finite verb* restored by §2.1 ellipsis-restoration. A shared **subject, object, or prepositional phrase** does NOT satisfy (ii) (the `mgov.upos ∈ {NOUN, PROPN, PRON, NUM}` argument-NP guard rejects it — e.g. 2 Nephi 23:5 "yea, the Lord, and the weapons…" is NP-amplification, ineligible). Shared *finite verb* ONLY.
3. **(iii) Not already split by another rule.** A segment-LEADING marker (position `j == 0`) is skipped — those are handled by the clause/yea-B / leader passes (clause-level connectives that already pass the bidirectional test). The marker-split fires ONLY mid-segment (`j > 0`), i.e. below the level the (A) asymmetry already splits.

#### Worked example — Alma 32:16 (canonical)

> "And blessed are they who humble themselves without being compelled to be humble; or rather, in other words, blessed is he that believeth in the word of God, and is baptized without stubbornness of heart, yea, without being brought to know the word, or even compelled to know, before they will believe."

Renders as three lines:

1. **"blessed are they who humble themselves without being compelled to be humble;"** — the pronoun-head restrictive relative ("they who humble themselves…") binds onto the matrix copular clause (the pronoun-head relative-bind rule, §5 below); one ATU.
2. **"or rather, in other words, blessed is he that believeth in the word of God, and is baptized without stubbornness of heart,"** — `or rather` marker fires: the colon has its **own** copula "is" + own subject "he" → closure-(a). Distinct restatement beat.
3. **"yea, without being brought to know the word, or even compelled to know, before they will believe."** — `yea` marker fires: the colon's top predication is an `advcl` ("without being brought…") whose **gapped finite verb** is the matrix "is baptized" restored from line 2 → closure-(b). Distinct amplification beat.

All three conditions verified on this verse; bidirectional test holds on each colon. This is the registered worked example.

#### Verbum-dicendi complement-vs-quote rule (§2.1 corollary) + quote-guard

**Force:** a default, decided by the deixis test (atu-nlp-wiki w67 (a), Stan 2026-12-03; framework m33; readers-bofm a17, a42). The MUST and MUST NOT below read at that force. The own-subject quote-guard is how the detector approximates the deixis test.

Distinct from the marker license but governed by the same firewall: the content clause of a **verbum dicendi** (speech verb — "I say unto you", "he said", etc.) is a **complement** that binds to its speech frame (per framework §2.1 performative-assertion-matrix; the parse-substrate corollary treats `parataxis ≡ ccomp` punctuation-invariantly — a finite content clause of a speech verb binds whether the parser tagged it `ccomp` or `parataxis`). Canonical bind: Alma 32:12 "I say unto you, it is well that ye are cast out…" — the proposition binds to the speech frame.

**Quote-guard (the recitative-pierce guard).** The bind fires ONLY when the reported material is a single bound proposition. It MUST NOT fire — the speech line MUST split — when the reported material is a **quote performance**: an independent following clause. The guard (`_is_multiclause_quote`, ccomp-aware + copular-aware) treats the following material as an independent predication, and therefore BLOCKS the bind, when any of:

- a `parataxis`/`advcl`/`conj` sibling is a finite VERB clause **with its own subject** (or is itself another speech verb);
- a `conj` coordinate is an independent verbal clause OR a **copular predicate-nominal** (PRON/NOUN/PROPN/ADJ carrying a `cop` child) **with its own subject** — e.g. Alma 52:11 "but behold, the Lamanites are upon us…" (copular, head is the PRON "us" + `cop` "are"); the older VERB/AUX-only test missed this and pierced;
- a `ccomp` carries its **own subject** — e.g. Alma 9:19 "Nay; he would rather suffer **that the Lamanites might destroy**…" (the ccomp "destroy" has its own subject "Lamanites"); a subjectless/sharing-subject ccomp is a single complement (Helaman 10:6 "I declare … that ye shall have power …" stays bound) and does NOT trip the guard.

A short single-predication complement that shares the matrix subject (Helaman 10:6 class) REMAINS bound; an independent-clause pierce (Alma 9:19, Mosiah 5:14, 2 Nephi 25:29, Alma 52:11, 3 Nephi 13:1) SPLITS. This is the §2.1 complement-vs-quote discriminator made parse-robust.

#### Precedence — yea-B merge vs §2.2 marker-split

The existing **yea-B merge** consolidates a `yea`-led segment that lacks its own root/conj/parataxis predication back onto the prior line (a pure merge with no break-license). The **§2.2 marker-split runs LAST** and may re-break a closure-eligible `yea`-colon via the closure-(b) gapped-finite-verb path. These are NOT contradictory:

- yea-B's merge consolidates a segment with no independent predication of its own.
- §2.2 marker-split's closure-(b) branch is precisely the ellipsis-restoration break-license that SHOULD re-break a closure-eligible amplification beat (one whose gapped finite verb is restorable from the prior parallel clause).
- A segment-LEADING `yea` (`j == 0`) is handled by yea-B / the leader pass, never by marker-split (entry condition iii). Marker-split fires only mid-segment.

**Net precedence:** yea-B governs `yea`-segments lacking own/restorable finite predication (merge); §2.2 marker-split governs mid-segment closure-eligible `yea`/`or rather` cola (break). The split-license is the more specific instrument and applies last; it never overrides a Layer-1 veto or a complement-integrity bond.

**Implementation.**

- Generate-layer split: `5-machinery/scripts/bofm_generate.py` — `_MARKER_REGISTRY`, `_marker_split` / `_split_one` (skips `j == 0`), `_colon_closure_eligible`, `_is_finite`.
- Verbum-dicendi bind + quote-guard: `5-machinery/scripts/bofm_v1_fabric.py` — fabric parataxis branch (`_opens_new_beat`, `_is_multiclause_quote` with `_has_own_subject` / `_is_copular_independent_predication` / `_is_finite_independent_predication`) + `_speech_answer_peel` (short-answer peel) in generate.
- Pronoun-head restrictive-relative bind: `5-machinery/scripts/bofm_v1_fabric.py` — `_LIGHT_PRON`, `_relcl_antecedent_is_light_pron`, intercept in `is_clause_head`.
- Audit verdict (2026-05-26): linguistic + consistency lenses both COHERENT/SOUND on the marker registry (A) and the verbum-dicendi bind after the quote-guard fix (108 ccomp/copular pierces resolved, 0 single-complement regressions, token-exact integrity). Records this §7.3 closed-list-extension audit per Registry discipline.

### Forward-frame bind (§2.1 forward-incompleteness — subordinator-led frames)

**Status:** Active · **Category:** ~~A (Mechanical, mandatory)~~ · **Decidability:** Surface-lexeme + parse-deprel (punctuation-invariant)

**Force:** a default (atu-nlp-wiki w67 (a), Stan 2026-12-03: "a27's forward-frame join"). readers-bofm a12 changed the bind from mandatory to default, and a27 set its *if* case: an *if*-clause before its main clause joins it by default and splits when the main clause carries clauses of its own.

A segment whose content is **only a forward-governing subordinate clause** — a subordinator leader plus a dependent clause, with **no independent main predication of its own** — fails forward closure on the idea-unit (bidirectional) bar: it cannot stand as a thought because it points forward to a matrix/apodosis it does not contain. Such a frame **binds FORWARD** into the following segment (its apodosis). This is the BoFM instantiation of framework §2.1 forward-incompleteness (the GNT-R9 forward-frame analog), distinct from BOFM-R29 which covers forward-incomplete **infinitival** orphans (`to`-INF); this rule covers **finite subordinator-led** frames.

This is a new mechanism + a new closed list (`_FORWARD_FRAME_LEADERS`), recorded here per the framework §7.3 closed-list / new-mechanism audit trigger. Prior canon documented only BOFM-R29 forward-incomplete infinitivals and the §2.2 marker registry; finite subordinator-led forward frames (that / because / if / when …) were undocumented.

#### The closed list (`_FORWARD_FRAME_LEADERS`)

```
that, because, if, unless, when, whensoever, while, whilst, until, though,
although, since, whereas, before, after, as, lest, save, insomuch, forasmuch
```

These are the subordinating leaders that open a DEPENDENT (forward-governing) clause: the complementizer/result `that`, plus the causal / conditional / temporal / concessive subordinators. Keyed on the **surface lexeme** (punctuation-invariant; parse-robust — does not depend on the `advcl` head-attachment, which stanza garbles when it mis-roots the apodosis). Adding any further leader is a framework §7.3 closed-list-extension audit trigger.

#### Entry conditions and the four exclusions

The bind (`_forward_frame_bind` → `_is_forward_frame`) fires on a segment when: (i) the first content token is a leader from the closed list tagged as a genuine subordinator (`mark` / SCONJ / `advmod`); (ii) the segment contains a subordinate verb; and (iii) `_seg_independent_predication` is False (no `root`/`conj`/`parataxis` verbal OR copular main clause of its own). It does NOT fire — the frame is left as its own line — under any of these **four exclusions**:

1. **Relative** — a verb whose deprel carries `relcl` ("that oppress thee", "which I make", "who humble themselves") binds BACKWARD to its antecedent (framework §2.1 relative corollary; handled in the v1 fabric), never forward. (`_is_forward_frame` rejects any `relcl` verb; belt-and-braces with the `mark`/SCONJ leader discriminator that excludes the relativizer `that`.)
2. **Verbum-dicendi** — a frame whose verb lemma is a speech verb (`_VERBA_DICENDI_GEN`: say/speak/cry/answer/command/…) defers to the speech rules; its content clause is direct speech released onto its own line by the verba-dicendi / M2 direct-speech layer. Binding the conditional/complementizer forward would swallow the released quote (would have re-merged 2 Nephi 2:13 "And if ye shall say / there is no law"; Alma 26:23). Stays as the speech layer renders it.
3. **Coordinated-apodosis** — the candidate apodosis segment OPENS with a coordinator (`and`/`but`/`or`/`nor`, deprel `cc`): it is a clause CONJOINED to something prior, not the frame's own completion. The frame must not reach forward across a coordinator into a coordinate clause whose matrix lies elsewhere (Alma 27:23 "lest they should commit sin" → "; AND this their great fear …"; the Isaiah-53 parallel cola, Mosiah 14:12). (`_apodosis_is_coordinated`.)
4. **Lone-leader** — the candidate apodosis segment is JUST a discourse/coordinating leader ("behold", "yea", "now", "and") with no clause of its own. Binding into it would strand the leader on the frame line; instead the leader-fold pass chains the leader onto the REAL apodosis that follows (Alma 57:20 / Helaman 5:12 / Ether 8:22). (`_next_is_lone_leader`.)

The bind iterates without advancing so a stacked frame (a lone-leader `that` seg + a `because …` seg) folds onto the apodosis; it stops once the consolidated segment gains independent predication, and never binds the LAST segment.

#### Composition — marker-split runs AFTER

`_forward_frame_bind` runs in the generate layer BEFORE the §2.2 `_marker_split`. The ordering is deliberate: the forward-frame bind first **merges** the frame onto its apodosis (e.g. Helaman 5:12 folds the "that when …" frame into its matrix), and the §2.2 marker-split then **re-splits** the consolidated unit at an internal `yea`/`or rather` amplifier and repairs any dangling marker — a genuine improvement. Running marker-split after means the split-license operates on the closure-correct consolidated unit, never on a stranded fragment.

#### Worked example — Alma 32:14

```
And now, as I said unto you,
that because ye were compelled to be humble ye were blessed,
do ye not suppose that they are more blessed who truly humble
  themselves because of the word?
```

The middle line is the framework's own worked example: "that because ye were compelled to be humble ye were blessed" — a `that`-frame stacked over a `because`-frame, with the apodosis "ye were blessed" closing the unit. The forward-frame mechanism binds the subordinate leaders forward into their apodosis as one forward-incomplete-then-closed thought, rather than stranding "that" or "because …" as bare fragments. (Spot-checked against the deployed edition alongside Alma 38:5, 2 Nephi 25:20, Helaman 5:12, Mosiah 2:21/20:17, Alma 12:32, 2 Nephi 26:15 — all genuine forward-frame→apodosis binds.)

#### Parse-repair layer slot (BOFM-R-INV, BOFM-R-WLD)

**Force:** ground first (atu-nlp-wiki w67 (a), Stan 2026-12-03). Both repairs are to be scored on gold (atu-method m109); one render regression test (Alma 32:22) is not that grounding.

Upstream of all binding rules, `5-machinery/scripts/parse_repair.py` (`repair()`, applied at parse load-time, idempotent — the same architectural slot as `archaic_normalize`, but repairing ATTACHMENT not morphology) corrects two named, structurally-detectable stanza mis-parse classes of Early-Modern English before the rules run:

- **BOFM-R-INV** (inverted speech-attribution) — re-attaches a postposed speech-subject ("thus saith THE LORD, …"; "said HE, …") that stanza grabbed as a non-subject of the quoted verb, restoring it as `nsubj` of the verbum dicendi so the M2 direct-speech release renders the frame line correctly. (Pre-existing.)
- **BOFM-R-WLD** (EME desiderative "would") — re-tags a stranded clause-level desiderative "would" ("I would THAT ye should remember …" = "I wish/desire that …") to a main VERB governing its following `that`-clause as `ccomp`, so the fabric complement-bind reunites the two segments. Guarded against the 546 modal-AUX cases (`deprel == aux`, "would believe") and reparandum sub-trees. **LOAD-BEARING:** verified by an Alma 32:22 render regression test (2026-05-26) — disabling BOFM-R-WLD strands "and I would" as its own line. (The consistency audit's "output-inert" finding was incorrect for this verse; BOFM-R-WLD is retained, not dormant.)

#### Implementation

`5-machinery/scripts/bofm_generate.py` — `_FORWARD_FRAME_LEADERS`, `_forward_frame_bind`, `_is_forward_frame`, `_seg_independent_predication`, `_apodosis_is_coordinated`, `_next_is_lone_leader`, `_merge_forward`; parse-repair layer in `5-machinery/scripts/parse_repair.py` (`repair`, `_repair_inverted_speech` = BOFM-R-INV, `_repair_desiderative_would` = BOFM-R-WLD).

- Audit verdict (2026-05-26): linguistic lens = SOUND (one judgment-call flagged — frame→frame binds at Alma 17:16 / 2 Nephi 25:20, defensible under §2.2 forward-incompleteness, not a regression); consistency lens = COHERENT-WITH-NITS (no punctuation leak; no harmful rule interaction). Corpus sweep: 11 forward-frame verses, all net binds (10 fewer-line + 1 same-count drift at Helaman 5:12), 0 splits, 0 over-merge cascade. Bidirectional gate fail count improved 496 → 493. NIT corrected: BOFM-R-WLD confirmed LOAD-BEARING (Alma 32:22), not inert. Records this §7.3 new-mechanism + closed-list audit.

<!-- ===== BOFM-R1 ===== -->
### BOFM-R1: AICTP Formula Integrity

**Status:** Retired as a standalone rule 2026-12-03 (atu-nlp-wiki w67 (a), Stan: *"w67 - a"*). Every internal break it forbade is already barred by another rule ([BOFM-R9](<#BOFM-R9: Never End a Line on a Conjunction>) after *And*, the subject bar m105 after *it*, the verb-chain and function-word bars inside *came to pass*). Its variant list moves to the frame registry under [BOFM-R16](<#BOFM-R16: Dangling "That" After AICTP>) (the m103 no-count list). The entry below is kept as history.
**Category:** ~~A (Mechanical, mandatory)~~
**Decidability:** Surface-pattern
**Layer:** 3

**Rule.** ~~The fixed extraposition formula *And it came to pass* (and its closed-list variants, §AICTP-Variants) MUST be kept whole on a single v2-mine line. No line break MAY occur internal to the formula's token sequence. The formula's trailing subordinator *that* — when present — couples to BOFM-R16 (dangling-*that*), which governs the break placement at the formula's right edge. BOFM-R1 governs only the formula-internal span.~~ ~~(Since a55 the formula stands on its own line; see BOFM-R16.)~~ *(a55's own-line frame was reversed by readers-bofm a73, Stan 2026-12-03.)*

**UD signature.**
~~~yaml
trigger:
  surface_pattern: AICTP_VARIANTS
  ud_anchor: { relation: expl, head: { lemma: come }, dependent: { lemma: it } }
action: KEEP_WHOLE
~~~

**Closed lists** (machine-readable).
~~~yaml
AICTP_VARIANTS:
  - "And it came to pass"
  - "And now it came to pass"
  - "And it shall come to pass"
~~~

**Scope.** The formula's token-sequence span, beginning at *And* (or *And now*) and ending at *pass*. Trailing-*that* boundary handling is delegated to BOFM-R16. Layer 3 editorial rule; supersedes Layer 1 mid-phrase prohibitions only at the formula-internal level (no Layer 1 break could occur inside the formula because the formula contains no eligible split-point — but BOFM-R1 codifies the indivisibility for editorial sweep purposes).

**Exclusions (closed list — each cites dominating rule).**
1. Trailing *that* placement (whether *that* line-leads vs. line-trails) → BOFM-R16 (couples to BOFM-R1; ~~BOFM-R16 forces break before *that*~~ *the break before* that *was reversed by readers-bofm a73*).
2. AICTP followed by a substantive temporal/locative/causal slot-filler PP earning its own line → J5 (substantive adjunct as own focus; AICTP integrity is preserved, and the slot-filler simply follows on its own line).

**Precedence.** §3.5 Tier 1 (most specific — closed token sequence). Wins over all subtractive vetoes and merge-overrides at the formula-internal level. Couples to BOFM-R16 at the formula's right edge.

**Examples.**

- *Compliant:* "And it came to pass that in the seventh year of the reign of the judges, / there were about three thousand five hundred souls..." (formula whole on one line; trailing *that* leads its content per BOFM-R16)
- *Compliant (variant):* "And now it came to pass that..." (variant form preserved whole)
- *Compliant (J5 slot-filler):* "And it came to pass that Moroni did arrive with his army at the land of Bountiful, / in the latter end of the twenty and seventh year of the reign of the judges over the people of Nephi." (Alma 52:18; AICTP-that whole on line 1, substantive temporal PP own-lines per J5)
- *Non-compliant:* "And it came to / pass that..." (formula severed)
- *Non-compliant:* "And it came / to pass that..." (formula severed)
- *Excluded by BOFM-R16:* "And it came to pass / that in the seventh year..." (break before *that* is BOFM-R16's domain, not an BOFM-R1 violation; BOFM-R1 governs only the formula-internal span up through *pass*)

**Implementation.**

- Validator: [`5-machinery/validators/colometry/validate_rule_01_ud.py`](../../../../readers-bofm/5-machinery/validators/colometry/validate_rule_01_ud.py)
- Applier: (none — surface-pattern keep-whole; corpus is hand-authored at this granularity, validator reports violations)
- Closed-list definitions: §AICTP-Variants (in BoFM canon, supplementary section)
- Audit trail: `readers-bofm/private/audit-trail/R1.md` (to be populated during BoFM canon migration)
- Scholarship: [`atu-method/2-evidence/scholarship/bofm/R1.md`](atu-method/2-evidence/scholarship/bofm/R1.md)

<!-- ===== BOFM-R5 ===== -->
### BOFM-R5: Equivalence "Or" as Appositive

**Status:** Active
**Category:** B (Editorial, judgment-required) — the substitution test is the discriminator and is not mechanically decidable for the general case; the validator routes corpus-attested patterns to STRONG-MERGE-CANDIDATE vs REVIEW-REQUIRED on a UD-detectable heuristic.
**Decidability:** UD-pattern for the STRONG branch (same-UPOS + short-conjunct heuristic); Discourse-context-needed for the REVIEW branch.
**Layer:** 3
**Force:** a join weight, not a merge mandate (atu-nlp-wiki w67 (a), Stan 2026-12-03: *"w67 - a"*). The MUSTs below read at that force. Its Tier 4 "merge-override" placement went with M1–M4 (readers-bofm a48).

**Rule.** A coordinating *or* connecting two semantically equivalent reformulations (the second restating the first in other words) is appositive — NOT a disjunction — and the two conjuncts together with the linking *or* MUST occupy a single v2-mine line. When the substitution test (replace *or* with *that is to say* or *in other words*; meaning preserved) succeeds, the construction is equivalence-*or* and MUST merge. When the substitution test fails, the *or* marks a genuine disjunction (two distinct alternatives) and the existing line treatment MUST be preserved (the rule does not fire). Cases where the substitution test is not mechanically decidable from UD signature alone MUST be routed to REVIEW-REQUIRED; the applier MUST NOT auto-merge REVIEW-bucket findings.

**UD signature.**
```yaml
trigger_equivalence_or:
  relation: cc
  form: or                     # surface form (case-insensitive); cc token's form
  attaches_to: second_conjunct_head
  second_conjunct_head:
    deprel: conj
    head: first_conjunct
  conjuncts_on_different_lines: true   # rule only fires when split
action: REVIEW                          # bucketed below by heuristic

heuristic_strong_merge:
  same_upos: true              # first_conjunct.upos == second_conjunct.upos
  any_of:
    - both_conjuncts_short_le_4_content_tokens
    - second_conjunct_short_le_4_content_tokens   # asymmetric-short second = canonical BoFM signal
  action: MERGE_COORDINATE_MEMBERS    # STRONG-MERGE-CANDIDATE bucket; auto-apply NOT authorized — see Category B

heuristic_review_required:
  conditions: cross-UPOS OR both_conjuncts_long
  action: REVIEW                # REVIEW-REQUIRED bucket; needs substitution-test editorial judgment
```

**Closed lists** (machine-readable).
```yaml
SHORT_CONJUNCT_THRESHOLD: 4    # non-PUNCT tokens in the conjunct's UD subtree

# The rule has no closed-list lemma inventory; the conj-or surface form is the trigger.
# Bucketing into STRONG vs REVIEW is driven entirely by the structural heuristic.
```

The substitution probes used by human reviewers applying the substitution test (Category B per-instance editorial-judgment step) are *"that is to say"* and *"in other words"* — these are prose-only; the validator does not encode them as Python constants since the substitution test is not mechanically applied.

**Scope.** Applies to a coordinating *or* tagged with UD `cc` whose head is a `conj` token, when the two conjuncts (the first being the head of the second's `conj` relation, the second being the head of the `cc` attachment) currently sit on different v2-mine lines. The rule governs MERGE candidacy only — when conjuncts already share a line the rule does not fire. The rule operates over the second-conjunct head's UD subtree (not its surface span) for the conjunct-size measurement; the SHORT_CONJUNCT_THRESHOLD counts non-PUNCT tokens.

**Exclusions (closed list — each cites dominating rule).**

1. Genuine disjunction (*or* marks two distinct alternatives, not a restatement; substitution test fails) → out of scope; existing line treatment preserved. Distinguished from equivalence-*or* by the substitution-test diagnostic in the rule statement.
2. Cross-UPOS conjuncts (e.g., NOUN-or-VERB, ADJ-or-PROPN) → REVIEW-REQUIRED bucket; cross-category coordination is rarely equivalence and almost always requires editorial judgment.
3. Both conjuncts long (each > `SHORT_CONJUNCT_THRESHOLD` content tokens) → REVIEW-REQUIRED bucket; long equivalence pairs are rare in BoFM and the substitution test cannot be confirmed from UD signature alone.
4. *Or*-coordinations functioning as compound objects under a shared verb or preposition (J1 compound-list members) → §1.4 J1 governs the head-and-object analysis; if the compound list reads as J1 series, BOFM-R5 yields. The N=3+ cliff (§1.9) does not engage BOFM-R5 because BOFM-R5 fires only on N=2 *or*-pairs.
5. *Or*-coordinations inside a fixed idiom or formula → BOFM-R18 governs.
6. *Or*-coordinations whose first conjunct ends at a Layer-1-prohibited line-final position (CCONJ, DET, AUX, ADP) → BOFM-R9 / BOFM-R11 / BOFM-R12 / BOFM-R13a Layer-1 vetoes win; the merge happens for the higher-tier reason and BOFM-R5 is moot.

**Precedence.** §3.5 Tier 4 (default-merge precedence over split-triggers, M-override family). Yields to all Tier 1 (Layer 1) syntactic vetoes that would merge for an independent reason. Yields to Tier 2 (BOFM-R18 fixed idiom, BOFM-R15 vocative) inside their respective frames. Within Tier 4, BOFM-R5 is parallel to M1 but operates on a different coordinator (*or* rather than *and*) and a different semantic relation (appositive equivalence rather than gorgianic bonded pair); the two rules do not collide on the same N=2 pair.

*Note:* §3.5 currently lists Tier 4 by M-override IDs (M1–M4) and does not enumerate BOFM-R5; the precedence-consistency check during the BoFM canon migration will reconcile BOFM-R5's tier placement. BOFM-R5's operational behavior is structurally a Tier 4 merge-override (an apparent split-trigger — coordination on *or* — is overridden when the conjuncts are equivalence-related and the second restates the first).

**Examples.**

- *Compliant (STRONG-MERGE-CANDIDATE — same-UPOS, asymmetric-short second conjunct):* "and they have a part in the first resurrection, or have eternal life, being redeemed by the Lord" (Mosiah 15:24) — *or have eternal life* restates *have a part in the first resurrection*; substitution test passes (*that is to say, have eternal life*).
- *Compliant (STRONG-MERGE-CANDIDATE — same-UPOS, both short):* "the rod of iron, or the word of God" — *or the word of God* names the rod's referent; substitution test passes.
- *Non-compliant (BOFM-R5 violation — equivalence-or split):* "and they have a part in the first resurrection, / or have eternal life" (the equivalence reformulation severed from its first conjunct).
- *Excluded — genuine disjunction:* "that he may live or die" — *or* marks two alternatives; substitution (*that is to say, die*) fails; BOFM-R5 does not fire; existing line treatment preserved.
- *Excluded — cross-UPOS, routed to REVIEW:* a NOUN-or-VERB coordination requires editorial judgment of whether one names the other; UD signature alone cannot resolve.
- *Excluded — J1 compound-object reading:* an *or*-coordination functioning as a compound object under a shared verb falls under J1 compound-list-break-signals; BOFM-R5 yields.

**Implementation.**

- Validator: [`5-machinery/validators/colometry/validate_rule_05_ud.py`](../../../../readers-bofm/5-machinery/validators/colometry/validate_rule_05_ud.py)
- Applier: not yet implemented (Category B status — STRONG-MERGE-CANDIDATE bucket awaits per-instance editorial confirmation via the substitution test before merge is applied)
- Closed-list / threshold definitions: `SHORT_CONJUNCT_THRESHOLD = 4` in validator source
- Bucketing logic: STRONG = same-UPOS ∧ (both-short ∨ second-short); REVIEW = otherwise
- Audit trail: `readers-bofm/private/audit-trail/R5.md` (to be populated during BoFM canon migration)
- Scholarship: [`atu-method/2-evidence/scholarship/bofm/R5.md`](atu-method/2-evidence/scholarship/bofm/R5.md). *Citation repair (2026-12-03, atu-nlp-wiki canon audit):* the companion's Smyth §2890 is about καὶ δὴ καί ("and especially, and in particular", Smyth p.653), not equivalence *or*; it is no support for this rule.

<!-- ===== BOFM-R6 ===== -->
### BOFM-R6: Causal Clauses Break

**Status:** Active
**Category:** ~~A (Mechanical, mandatory)~~
**Decidability:** UD-pattern
**Layer:** 3
**Force:** a weight (atu-nlp-wiki w67 (a), Stan 2026-12-03). It is no longer a Tier 5 split-trigger: a trailing reason clause joins its main clause by default and starts its own line only on a21's conditions (readers-bofm a21, Stan 2026-11-30; a41: weights decide). The "MUST be split" below is struck as a rule and kept as history.

**Rule.** *Retired as a mandate (readers-bofm a21; atu-nlp-wiki w67 (a)); the former text, kept as history:* A finite causal clause MUST be split from its matrix when the clause is in `advcl` attachment to a matrix VERB or ADJ head, is marked by the subordinator *because*, and the *because*-clause is NOT inside a clausal complement (`ccomp`) under a Rule-17 governor. The break MUST be inserted before the *because* mark. Non-clausal *because of* + NP prepositional constructions are NOT in scope and MUST NOT be split by this rule. Fronted-*because* (causal clause preceding the matrix) MUST be routed to REVIEW rather than mechanically split.

**UD signature.**
```yaml
trigger:
  relation: advcl
  head: { upos_in: [VERB, ADJ] }
  mark: { lemma: because }
  position: trailing   # because-clause follows the matrix
action: SPLIT_BEFORE_MARK
```

**Closed lists** (machine-readable).
```yaml
# The causal-mark trigger is a single lemma — *because* — hardcoded inline
# in the validator's predicate (no Python constant).
#
# The R17 precedence guard imports `GOVERNING_LEMMAS` from validate_rule_17_ud
# (cross-rule reference); when a because-advcl sits inside a ccomp under any
# verb in that unified set, R6 yields to R17's complement-integrity mandate.
# The validator does NOT split GOVERNING_LEMMAS into a class taxonomy at
# runtime — R17's six conceptual classes (causative, aspectual, speech,
# cognition, volition, FEF-extraposition) are documented at canon
# §Verb-Classes-R17 and are subsets of the unified GOVERNING_LEMMAS set;
# R6's structural check uses the unified set as imported.
```

**Scope.** Finite *because*-clauses in trailing `advcl` attachment to a VERB or ADJ matrix head. The `advcl` head MUST be a VERB or ADJ; constructions where *because* heads a PP-equivalent (*"because of NP"*) fall outside this signature and are out of scope.

**Exclusions (closed list — each cites dominating rule).**

1. *Because of NP* PP-construction — *because* heads a prepositional construction (*"because of their wickedness"*); the `advcl` head is not a finite VERB/ADJ and no embedded subject + finite verb is present → out of scope (no BOFM-R6 split)
2. Fronted-*because*: causal clause precedes the matrix predication (*"Because they had hardened their hearts, the Lord did smite them"*) → REVIEW-REQUIRED (break direction differs from trailing-because; not auto-applied)
3. *Because*-clause inside `ccomp` under an BOFM-R17 governor (e.g., *"Do not suppose, because it has been spoken concerning restoration, that ye shall be restored..."* — Alma 41:10): the matrix + ccomp complement-integrity bond wins; splitting on the embedded causal would sever the BOFM-R17 matrix from its *that*-complement → BOFM-R17 (yields per §3.5 Tier 3 precedence over Tier 5)
4. Short-line context where the combined line passes the atomic-thought test → MAY merge under M4 (fragmented atomic thought-unit)
5. **Elided-predicate `(and|or) (all) this` matrix** (codified 2026-05-15): when the matrix the *because*-clause attaches to is the PRON `this` (lemma=`this`, upos=PRON, deprel=`conj`), and that `this` is `conj` of a VERB/AUX on the PRIOR v2-mine line, and the matrix line begins with a CCONJ (the `(and|or|nor|but)` fragment-marker), BOFM-R6's split-mandate YIELDS to §1.5 M4 (fragmented-atomic-thought-unit). The matrix line is itself a fragment (`and this` / `and all this` — a coordinate-PRON with the predicate elided from the prior coordinate); splitting the *because*-clause off would leave that 2-word matrix line stranded as a non-ATU. The merge IS the §1.5 M4 fragmented-ATU completion. 5 corpus instances (Mosiah 12:5, 13:10, 17:15; Alma 31:11; Helaman 6:22 — the last uses *that* not *because* and is governed by BOFM-R7 Exclusion 7). Closed lexical signature: PRON `this` only; NOUN/PROPN-headed coordinate matrices are out of scope (audit 2026-05-15 verified those are legitimate J1 / Isaiah-parallel / R17-nominal-complement splits, not fragments).

*Note on Exclusion 3 — Rule 17 precedence guard.* The check is structural: when the causal `advcl` attaches inside an enclosing `ccomp` whose `ccomp` head lemma is in BOFM-R17's unified `GOVERNING_LEMMAS` (imported from `validate_rule_17_ud.py`), BOFM-R17's complement-integrity bond between the BOFM-R17 governor and its *that*-complement takes priority. Applying BOFM-R6 inside such a configuration produces a Rule-17 violation (matrix governor severed from its *that*-complement across the embedded because-clause). The detector MUST traverse the parent chain of the *because*-advcl to verify no enclosing R17-governed ccomp before firing.

**Precedence.** §3.5 Tier 5. Yields to BOFM-R17 (when the *because*-clause is inside a `ccomp` under an R17-class governor), ~~to §1.12 Parallel-List Uniformity (within multi-verse parallel lists)~~ *(retired into w48, atu-nlp-wiki w67 (a))*, and to M4 (short-line atomic-thought merge).

**Examples.**

- *Compliant (SPLIT):* "they did murmur against their father / because he had brought them out of the land"
- *Compliant (out of scope — because-of-NP PP, no split):* "because of their iniquities the Lord did chasten them" (PP-construction; no finite embedded clause)
- *Non-compliant (BOFM-R6 violation — trailing finite because-clause not split):* "they did murmur against their father because he had brought them out of the land" (one line — matrix and causal frame not separated)
- *Excluded by BOFM-R17 (no BOFM-R6 split):* "Do not suppose, / because it has been spoken concerning restoration, / that ye shall be restored..." would violate BOFM-R17 by severing *suppose* from its *that*-complement; correct treatment merges per BOFM-R17 → "Do not suppose, because it has been spoken concerning restoration, that ye shall be restored..." (Alma 41:10; BOFM-R6 yields)
- *Excluded by REVIEW (fronted-because):* "Because they had hardened their hearts, ..." — break direction differs; routed to REVIEW

**Implementation.**

- Validator: [`5-machinery/validators/colometry/validate_rule_06_ud.py`](../../../../readers-bofm/5-machinery/validators/colometry/validate_rule_06_ud.py)
- Applier: [`5-machinery/validators/apply_rule_06_ud.py`](../../../../readers-bofm/5-machinery/validators/apply_rule_06_ud.py)
- Closed-list definitions: `because`-lemma hardcoded inline in validator; BOFM-R17 precedence guard imports `GOVERNING_LEMMAS` from `validate_rule_17_ud.py`
- Audit trail: `readers-bofm/private/audit-trail/R6.md` (to be populated during BoFM canon migration)
- Scholarship: [`atu-method/2-evidence/scholarship/bofm/R6.md`](atu-method/2-evidence/scholarship/bofm/R6.md)

<!-- ===== BOFM-R7 ===== -->
### BOFM-R7: Purpose Clauses Break

**Status:** Active as a purpose keep-reason (atu-nlp-wiki w57 (d), Stan 2026-12-03: *"w57 - d"*). Not yet counted: see the last sentence of **Rule**.
**Category:** ~~A (Mechanical, mandatory)~~
**Decidability:** UD-pattern
**Layer:** 3

**Rule** (since atu-nlp-wiki w57 (d) and w67 (a), Stan 2026-12-03). A trailing purpose clause tied to its own main clause is one **keep-reason**: a named reason that lets a long line stay whole (framework §2, "Length is a cost on keeping a line whole, never a reason to split"). It applies with any matrix verb, and to a finite purpose clause (*that … may / might*) and a purpose infinitive (*to* + verb) alike. It is capped by a word ceiling. Past its ceiling the reason no longer pays the cost of length, and the line splits at its best licensed, guarded seam. The ceiling is set from Stan's approved joins (atu-method m92), Skousen's sense lines and the gold pilot; this canon fixes no number for it. This is readers-bofm a21's join-default for a trailing purpose clause, stated as a keep-reason. **It counts only once its detector is scored on gold** (purpose: PPCEME `IP-INF-PRP`, atu-method m109).

*Retired (atu-nlp-wiki w57 (d) and w67 (a), Stan 2026-12-03):* the "MUST be split" of a finite *that* + modal purpose clause; the infinitive's "MUST NOT be split from their matrix motion verb"; the motion-verb list (`MOTION_VERBS` in the validators); and the 26-word cap as a fixed number (`R7_CAP` in the simulation). The former rule text, kept as history:

> ~~A finite purpose clause MUST be split from its matrix when the clause is in `advcl` attachment to a matrix VERB, is marked by the simple subordinator *that*, and contains a modal auxiliary (`may`, `might`, `shall`, `should`, `will`, `would`, `can`, `could`, `must`). The break MUST be inserted before the *that* mark. Non-finite infinitival purpose adjuncts (*to + VERB + complement*, without subject or modal) are NOT in scope and MUST NOT be split from their matrix motion verb by this rule.~~

*The UD signature, Scope, Exclusions, Precedence and Examples below describe the retired split detector and are kept as history. Its `SPLIT_BEFORE_MARK` action, the "Compliant (SPLIT)" and "Non-compliant (one line)" labels, the Tier 5 placement and Exclusion 5 (Parallel-List Uniformity, retired into w48) no longer govern. The classification parts (what counts as purpose rather than result, *insomuch that*, or a BOFM-R26 predicate) still say which clauses the keep-reason covers.*

**UD signature.**
```yaml
trigger:
  relation: advcl
  head: { upos: VERB }
  mark: { lemma: that }
  aux: { lemma_in: MODAL_AUX_LEMMAS }
action: SPLIT_BEFORE_MARK
```

**Closed lists** (machine-readable).
```yaml
MODAL_AUX_LEMMAS:
  - may
  - might
  - shall
  - should
  - will
  - would
  - can
  - could
  - must

RULE_26_HEAD_LEMMAS:
  - expedient
  - needful
  - necessary
  - wisdom        # NOUN-as-predicate
  - possible
  - desirous
  - impossible
  - better
  - well
  - requisite

RESULT_DEGREE_MARKERS:
  - so
  - such
```

**Scope.** Finite *that* + MODAL purpose clauses with VERB matrix head. ~~Non-finite infinitival purpose adjuncts (bare *to + VERB*) are out of scope and merge with their matrix motion verb.~~ *(Retired, w57 (d): the keep-reason covers purpose infinitives after any verb.)* Matrix ADJ or NOUN-as-predicate heads are out of scope (route to BOFM-R26).

**Exclusions (closed list — each cites dominating rule).**

1. Compound subordinator *insomuch that* — the mark is the compound, not simple *that*; consecutive-result semantics → BOFM-R27
2. Matrix head lemma in `RULE_26_HEAD_LEMMAS` (ADJ predicate or NOUN-as-predicate *wisdom*) — the LLM annotation is likely mistagged; structural truth is ccomp/acl complement-integrity → BOFM-R26
3. Consecutive-result construction: matrix's modifier (ADJ or ADV) carries `advmod` or `amod` dependent in `RESULT_DEGREE_MARKERS`, AND the *that*-clause is in `advcl` attachment as the consequence (*"so numerous that they could not be numbered"*, *"such great force that the city was destroyed"*) — result-clause reading governs; no BOFM-R7 split
4. Idiomatic *even so that* result connector — pre-mark token sequence *even ... so* in the preceding 3 tokens → result-clause reading
5. ~~Multi-verse list with parallel-list uniformity scope (e.g., Moroni 10:8-17) → §1.12 Parallel-List Uniformity wins~~ *(retired into w48, atu-nlp-wiki w67 (a))*
6. Short-line context where the combined line passes the atomic-thought test → MAY merge under M4 (fragmented atomic thought-unit)
7. **Elided-predicate `(and|or) (all) this` matrix** (codified 2026-05-15): analogous to BOFM-R6 Exclusion 5. When the *that*-marked advcl's head is the PRON `this` (lemma=`this`, upos=PRON, deprel=`conj`) that is itself `conj` of a VERB/AUX on the PRIOR v2-mine line, and the head's line begins with a CCONJ fragment-marker, BOFM-R7's split-mandate YIELDS to §1.5 M4. Closed lexical signature: PRON `this` only. Helper `is_elided_this_matrix` shared with BOFM-R6 validator. 1 corpus instance under BOFM-R7 (Helaman 6:22 `and this / that they might distinguish a brother...`); 4 sibling cases governed by BOFM-R6 Exclusion 5.

*Note on Exclusion 3 discriminator:* Surface presence of *so/such* alone is not sufficient. The discriminator is the UD attachment. *Such great X (NP) that ye may Y* — where *such* attaches as `det` to the head noun, not as `advmod`/`amod` scoping a modifier — is genuine BOFM-R7 purpose territory, not consecutive-result.

**Precedence.** ~~§3.5 Tier 5.~~ Yields to BOFM-R27 (insomuch-that compound mark), BOFM-R26 (matrix ADJ/NOUN-as-predicate complement), result-clause reading (so/such as advmod/amod scoping matrix modifier)~~, and §1.12 Parallel-List Uniformity (multi-verse parallel lists)~~. *(As a keep-reason it is weighed, not tiered: atu-nlp-wiki w57 (d), w65 (a).)*

**Examples.**

- *Compliant (SPLIT):* "he went forth among the people / that he might preach the word of God unto them"
- *Compliant (non-finite infinitive merges, NOT BOFM-R7):* "he has gone to the land of Ishmael, to teach the people of Lamoni" (Alma 22:4)
- *Non-compliant (BOFM-R7 violation — finite purpose clause not split):* "he went forth among the people that he might preach the word of God unto them" (one line — matrix and purpose-frame not separated)
- *Excluded by BOFM-R27:* "And he did minister unto them, / insomuch that his whole household were converted unto the Lord" (Alma 22:23) — compound subordinator *insomuch that*; BOFM-R27's 3-condition test governs
- *Excluded by BOFM-R26:* "if it were possible that our first parents..." — matrix is ADJ `possible` in RULE_26_HEAD_LEMMAS; structural truth is ccomp complement-integrity → MERGE
- *Excluded by result-clause reading:* "so numerous that they could not be numbered" — *so* scopes *numerous* as `advmod`; consecutive consequence, not purpose

**Implementation.**

- Validator: [`5-machinery/validators/colometry/validate_rule_07_ud.py`](../../../../readers-bofm/5-machinery/validators/colometry/validate_rule_07_ud.py)
- Applier: [`5-machinery/validators/apply_rule_07_ud.py`](../../../../readers-bofm/5-machinery/validators/apply_rule_07_ud.py)
- Closed-list definitions: in validator source (`MODAL_AUX_LEMMAS`, `RULE_26_HEAD_LEMMAS`, `RESULT_DEGREE_MARKERS`)
- Audit trail: `readers-bofm/private/audit-trail/R7.md` (to be populated during BoFM canon migration)
- Scholarship: [`atu-method/2-evidence/scholarship/bofm/R7.md`](atu-method/2-evidence/scholarship/bofm/R7.md)

<!-- ===== BOFM-R9 ===== -->
### BOFM-R9: Never End a Line on a Conjunction

**Status:** Active
**Category:** A (Mechanical, mandatory)
**Decidability:** Surface-pattern (UD-confirmable)
**Layer:** 1 ~~(generic English grammar)~~
**Force:** a bar, kept as a ruled transfer, not "generic English grammar" (atu-nlp-wiki w67 (a), Stan 2026-12-03). Its source states a speech tendency: function words that are not phrase-final are "seldom followed by a break" (Levelt-1989 p.304 (v), as the canon audit quotes it). Carrying that to the reading line is the project's ruling. The Scope's "generic English-grammatical fact" reads at this label.

**Rule.** A v2-mine line MUST NOT end on a coordinating conjunction (`CCONJ`). When the line-final token is tagged `CCONJ`, that token MUST be moved to lead the next line.

**UD signature.**
```yaml
trigger:
  line_final_token: { upos: CCONJ }
action: MERGE_FORWARD
```

**Scope.** Generic English-grammatical fact, not a BoFM-specific editorial decision. Applies to every line where the final token's UPOS is `CCONJ`. Coordinating conjunctions (`and`, `or`, `nor`, `but`, `for`, `yet`, `so`) stranded at line end create the expectation of a following member and therefore violate the atomic-thought test.

**Exclusions.**
1. CCONJ within fixed multi-word units → BOFM-R18 keeps the unit whole; BOFM-R9 does not fire on conjunctions inside the protected span.
2. CCONJ that is the LAST token of the entire verse with no following line → handled by terminal-position discipline (not BOFM-R9 territory).

**Precedence.** §3.5 Tier 1 (Layer 1 syntax veto; MALFORMED-class). Wins over all Tier 2+ generative rules at the same location.

**Examples.**
- Compliant: `"the heavens and the earth / and all things therein"` (the `and` leads the new line)
- Non-compliant: `"the heavens and the earth and /\n all things therein"` (line-final `and`; MALFORMED)
- Excluded: `"He died in old age, / having fulfilled all his days,"` (no line-final CCONJ; BOFM-R9 does not fire)

**Implementation.**
- Layer 1 reference: [`legacy-data/syntax-reference/ud-taxonomy.md §7`](../../../../readers-bofm/legacy-data/syntax-reference/ud-taxonomy.md) row: *line-final `CCONJ`* → `REQUIRED-MERGE`
- Validator: `5-machinery/validators/syntax/validate_line_final_tokens.py`
- Applier: (none — surface-pattern Layer-1; corpus is hand-authored at this granularity, validator reports MALFORMED on violations)
- Audit trail: `private/audit-trail/R9.md`
- Scholarship: `atu-method/2-evidence/scholarship/bofm/R9.md`

<!-- ===== BOFM-R10 ===== -->
### BOFM-R10: Never Split Verb from Direct Object

**Status:** Active, as a pointer to the framework guard (atu-nlp-wiki w71 (b), Stan 2026-12-03: *"w71b"*).
**Category:** A (Mechanical, mandatory)
**Decidability:** UD-pattern
**Layer:** 1

**Force: a pointer.** The verb–object bar is a grammar bar of the framework guard: a break may not "separate a verb from a complement it requires", which covers its object ([framework §2 step 2 (a)](../../atu-method/1-method/framework.md); atu-method m86). It stays a bar until the gold pilot tests it (atu-nlp-wiki w71 (b), as w66 (6) holds the restrictive-relative and subject bars). w67 (a) removes only this canon's duplicate MUST; the bar lives in the guard, and its behavior is unchanged. The text below is this corpus's detector for that bar, kept for its signature, exclusions and examples; where it and the guard differ, the guard governs.

**Rule.** *(Duplicate MUST, removed as a rule by atu-nlp-wiki w67 (a) and w71 (b); kept as the detector's description:)* A transitive verb and its direct object MUST appear on the same v2-mine line. When a line ends on a `VERB` whose `obj` relation points to a bare noun-phrase head on the immediately following line, the two lines MUST be merged. Intervening adverbials or prepositional phrases attached to the verb MUST remain with the verb, not the object.

**UD signature.**
```yaml
trigger:
  line_final_token: { upos: VERB }
  next_line_head:
    relation: obj
    head_ref: line_final_token   # the obj dependent of the verb on the prior line
    upos: [NOUN, PROPN, PRON]
    shape: bare_NP               # determiner + noun + optional PP/relative; not a new clause
  excludes:
    - { next_line_shape: complete_clause_with_finite_verb }   # Subject-NP continuation → R20
    - { next_line_shape: relative_clause_on_complete_NP }      # "Which"-clause decision tree / Class P
    - { coordinate_object_series: { n: ">=2", shared_verb: true } }   # J1 compound-list signals govern
action: MERGE_FORWARD
```

**Closed lists** (machine-readable).
```yaml
# No closed-list constant. The bare-NP shape is implicit in the UD signature:
# any obj-dependent of a line-final VERB (UPOS in {NOUN, PROPN, PRON}) whose
# line is the immediately-next v2-mine line. Conceptual shapes covered by this
# signature include:
#   - determiner + noun
#   - determiner + noun + PP
#   - determiner + noun + relative_clause
#   - bare_noun
#   - bare_PROPN
#   - bare_PRON
# The validator does not enumerate these as a Python constant; the deprel +
# UPOS + line-gap predicate is the operational test.
```

**Scope.** Line-final transitive `VERB` whose `obj` dependent heads the next v2-mine line as a bare noun-phrase continuation of the same predication. The rule fires on the verb-object syntactic bond only; it does not govern verb-complement (clausal) bonds (BOFM-R17 territory) or verb-PP-complement bonds (BOFM-R17 topic-PP extension territory).

**Exclusions (closed list — each cites dominating rule).**

1. Already-complete clauses followed by a relative clause (next line begins a relative on a complete antecedent NP) → BOFM-R19 / Class P "Which"-clause decision tree governs
2. Subject-NP continuations with their own predication (next line is a new finite clause whose subject NP appears to be an object of the prior verb but actually heads a new predication) → BOFM-R20 territory (no-anchor / restructure)
3. Parallel coordinate object series at N≥2 under a shared verb — bare *"and [noun]"* compound objects do NOT individually trigger BOFM-R10 against the shared verb. The §1.4 J1 compound-list-break-signals sub-rule governs: bare coordinate items MERGE with the shared verb unless one of the four break signals fires (elided-auxiliary + stacked participles; possessive restart; demonstrative; attached relative clause). Per framework §1.9, the N=3+ cliff is scoped to coordinate **predications**, NOT coordinate **objects** under a single shared verb
4. The third (or final) item in a compound object list carrying a trailing PP modifier — when the modifier attaches semantically to the joint object-set, M1 asymmetric-modifier sub-clause (framework §1.5 M1) keeps the modified item bonded with its co-objects; BOFM-R10 still merges the entire object-set with the shared verb
5. Verb-complement clausal bonds (matrix verb + `ccomp` / `xcomp`) → BOFM-R17 governs (complement integrity)
6. Verb-PP obligatory-complement bonds (speech-class verbs + topic-PP; experience verbs + *of*-PP) → BOFM-R17 topic-PP / experience-of-PP extensions govern

**Precedence.** §3.5 Tier 1 (Layer 1 syntax veto). Wins over all Tier 3+ generative rules (BOFM-R10 violations are MALFORMED, not editorial). Coordinates with BOFM-R9, BOFM-R11, BOFM-R12, BOFM-R13a as the closed-list Layer 1 mid-phrase prohibitions.

**Examples.**

- *Compliant:* "have you sufficiently retained in remembrance the captivity of your fathers?" (Alma 5:6 — V *retained* + bare DO *the captivity of your fathers* on one line)
- *Compliant (compound object — J1 sub-rule, BOFM-R10 still binds):* "preach unto them repentance, and redemption, and faith on the Lord" (Mosiah 18:7 — shared verb *preach unto them* binds the three bare *"and [noun]"* objects; no break-signals fire; the third item's trailing PP *on the Lord* attaches to the joint object-set per M1 asymmetric-modifier; one line)
- *Non-compliant (violates BOFM-R10):* "have you sufficiently retained in remembrance / the captivity of your fathers?" (V severed from bare-NP DO)
- *Excluded by BOFM-R19 / Class P:* "the brass plates / which Lehi obtained" (next line is a relative clause on a complete antecedent NP, not a bare DO continuation)
- *Excluded by BOFM-R20:* "[matrix predication ending in V] / [new finite clause whose NP would otherwise look like an object]" (next line carries its own finite predication — BOFM-R20 territory, not BOFM-R10)
- *Excluded by BOFM-R17:* "He caused / that his servants should stand forth" (the next line begins a *that*-clause `ccomp` of the matrix VERB *caused* — complement integrity governs, not V+DO)

**Implementation.**

- Validator: [`5-machinery/validators/colometry/validate_rule_10_ud.py`](../../../../readers-bofm/5-machinery/validators/colometry/validate_rule_10_ud.py) (UD-pattern); [`5-machinery/validators/colometry/validate_rule_10_verb_do_split.py`](../../../../readers-bofm/5-machinery/validators/colometry/validate_rule_10_verb_do_split.py) (surface heuristic)
- Applier: [`5-machinery/validators/apply_rule_10_ud.py`](../../../../readers-bofm/5-machinery/validators/apply_rule_10_ud.py)
- Closed-list definitions: no named bare-NP-shape constant; the deprel + UPOS + line-gap predicate in `scan_book()` is the operational signature (see Closed lists block above)
- Audit trail: `readers-bofm/private/audit-trail/R10.md` (to be populated during BoFM canon migration)
- Scholarship: [`atu-method/2-evidence/scholarship/bofm/R10.md`](atu-method/2-evidence/scholarship/bofm/R10.md)

<!-- ===== BOFM-R11 ===== -->
### BOFM-R11: Never End a Line on an Article (Determiner)

**Status:** Active
**Category:** A (Mechanical, mandatory)
**Decidability:** Surface-pattern (UD-confirmable)
**Layer:** 1 ~~(generic English grammar)~~
**Force:** a bar, kept as a ruled transfer, not "generic English grammar" (atu-nlp-wiki w67 (a), Stan 2026-12-03), on the same basis as [BOFM-R9](<#BOFM-R9: Never End a Line on a Conjunction>).

**Rule.** A v2-mine line MUST NOT end on a determiner (`DET`). When the line-final token is tagged `DET`, that token MUST be moved to lead the next line (with its head noun phrase).

**UD signature.**
```yaml
trigger:
  line_final_token: { upos: DET }
action: MERGE_FORWARD
```

**Scope.** Generic English-grammatical fact. A determiner alone at line end strands its head noun on the next line, creating an incomplete NP and failing the atomic-thought test at the line boundary.

**Exclusions.**
1. DET within a fixed multi-word unit → BOFM-R18 keeps the unit whole.
2. Determiner-pronoun uses where the DET stands alone as a referent (rare in BoFM-English) → context-dependent, route to REVIEW.

**Precedence.** §3.5 Tier 1 (Layer 1 syntax veto; MALFORMED-class). Wins over all Tier 2+ generative rules at the same location.

**Examples.**
- Compliant: `"He gathered together / the people of his land"` (DET `the` leads the new line)
- Non-compliant: `"He gathered together the /\n people of his land"` (line-final `the`; MALFORMED)
- Excluded: `"He saw the sun rise"` (no line-final DET; BOFM-R11 does not fire)

**Implementation.**
- Layer 1 reference: [`legacy-data/syntax-reference/ud-taxonomy.md §7`](../../../../readers-bofm/legacy-data/syntax-reference/ud-taxonomy.md) row: *line-final `DET`* → `REQUIRED-MERGE`
- Validator: `5-machinery/validators/syntax/validate_line_final_tokens.py`
- Applier: (none — surface-pattern Layer-1)
- Audit trail: `private/audit-trail/R11.md`
- Scholarship: `atu-method/2-evidence/scholarship/bofm/R11.md`

<!-- ===== BOFM-R12 ===== -->
### BOFM-R12: Never Split Auxiliary from Main Verb

**Status:** Active
**Category:** A (Mechanical, mandatory)
**Decidability:** UD-pattern
**Layer:** 1 (simple AUX+V profile) / 3 (compound-verb-under-shared-auxiliary extension)
**Force** (atu-nlp-wiki w67 (a), Stan 2026-12-03): profile (a) is a bar, kept as a ruled transfer on the same basis as [BOFM-R9](<#BOFM-R9: Never End a Line on a Conjunction>), not "generic English grammar". Profile (b) is a join weight; its "MUST be merged" reads at that force. Its N≥3 clause ("split into N lines, one per participle") is retired.

**Rule.** BOFM-R12 has two operational profiles, both of which MUST be honored.

(a) **Simple AUX+V profile (Layer 1).** A line MUST NOT end on a token whose UPOS is `AUX` when that token has an `aux` relation to a `VERB` head on the following line. The two lines MUST be merged. Equivalently: a finite auxiliary MUST NOT be stranded from its main verb across a line boundary. This profile is generic English grammar and is enforced by the Layer 1 break-legality table.

(b) **Compound-verb-under-shared-auxiliary extension (Layer 3).** When a modal+auxiliary cluster (e.g., *could have*, *would have*, *shall have*, *had*, *hath*, *have been*) scopes via ellipsis over two or more coordinated participles distributed across line boundaries, the line carrying the dangling coordinated participle MUST be merged with the line carrying its shared auxiliary, subject to the N=2 adjudication below. The coordinated participles form one compound predicate under one shared auxiliary; stranding a coordinated participle from its shared auxiliary is forbidden.

**UD signature.**
```yaml
trigger_simple_aux_v:
  relation: aux
  head: { upos: VERB }                       # main verb on line N+1
  dependent: { upos: AUX, line_position: line_final }   # AUX line-final on line N
action: MERGE_FORWARD

trigger_compound_verb_shared_aux:
  line_N:
    contains: { upos: AUX, lemma_in: MODAL_AUX_PATTERN }
    line_final: { upos: VERB, verbform_in: [Part, Ger] }   # past or -ing participle
  line_N_plus_1:
    starts_with: { upos: CCONJ, lemma: and }
    next: { upos: VERB, verbform_in: [Part, Ger] }
    contains_no: { dep_in: [nsubj, nsubj:pass] }
    contains_no_finite_verb: true
action: MERGE_FORWARD
```

**Closed lists** (machine-readable).
```yaml
MODAL_AUX_PATTERN:
  modals:
    - may
    - might
    - shall
    - should
    - will
    - would
    - can
    - could
    - must
  perfect_have:
    - have
    - has
    - hath
    - hast
    - had
    - having
  be_aux:
    - is
    - are
    - was
    - were
    - art
    - am
    - be
    - been
    - being
  do_aux:
    - do
    - does
    - doth
    - did
  # Modal+aux clusters that scope as a unit over coordinated participles:
  # e.g. "could have", "would have", "shall have", "might have been"
  scope_clusters:
    - "<modal> have"
    - "<modal> have been"
    - "had"
    - "hath"
    - "have"
```

**Scope.** Profile (a) applies to every line-final `AUX` with an outgoing `aux` relation to a main `VERB` on the following line — independent of corpus register; it is generic English grammar. Profile (b) applies to BoFM-archaic compound-verb constructions where a single modal+auxiliary cluster on line N scopes elliptically across an *and*-coordinated participle on line N+1 that has neither its own subject nor its own finite verb. The dangling-participle line is structurally a coordinated participle, not a coordinate clause.

**Exclusions (closed list — each cites dominating rule).**

1. Line N+1 introduces an overt subject NP (`nsubj` or `nsubj:pass`) ahead of its verb → coordinate clause, not shared-auxiliary ellipsis; profile (b) does NOT fire (governed by J1).
2. Line N+1 contains its own finite verb (modal aux, perfect aux, or finite main verb) → coordinate finite clause; profile (b) does NOT fire (governed by J1).
3. Line N is a verse-header line (`\d+:\d+`) or other non-text line → out of scope.
4. Phrasal-verb particles tagged `compound:prt` are not auxiliaries — line-final particles are governed by Layer 1's compound:prt row, not this rule.
5. Archaic verb forms (*goeth*, *giveth*, *hath* as main lexical verb) misparsed as `AUX` when functioning as full lexical `VERB` — confirm via dependency direction before merging; out of scope when the token is the predication's main verb.

**Precedence.** §3.5 Tier 1 (Layer 1 syntactic veto) for profile (a). §3.5 Tier 4 (merge-overrides) for profile (b), governed by §3.5 Tier 6 N=2 adjudication when exactly two participles share the auxiliary. Wins over J1 at N=2 when the participles satisfy the M1 verb-synonymy test; ~~yields to J1 at N≥3 unconditionally (§3.5.2 cliff). The N≥3 cliff is the same precedent across M1, BOFM-R12, and BOFM-R17.~~ *Retired (atu-nlp-wiki w67 (a), Stan 2026-12-03): the N≥3 clause. The N≥3 cliff survives only as w46's weight (w66 (5)).*

**N=2 sub-rule (coordinated participles under shared auxiliary).** When profile (b) fires on exactly two coordinated participles under one shared modal+auxiliary, apply the §1.9 N=2 Adjudication Principle / M1 verb-synonymy test:

- Synonymous / cognate / intensification variants (*"rose and went"*, *"tried and failed"*, *"came and saw"*) → MERGE.
- Distinct non-synonymous actions, each with its own object or independent predicative force → SPLIT per J1 (each participle is its own atomic beat under the shared auxiliary).

~~At N≥3 coordinated participles under one shared auxiliary, J1 wins unconditionally (Helaman 3:16 six-verb-cascade precedent).~~ *Retired (atu-nlp-wiki w67 (a), Stan 2026-12-03).*

**Examples.**

- *Compliant — profile (a) MERGE:* "the people which shall / be brought to pass" → "the people which shall be brought to pass" (line-final `shall` with `aux` to following `brought`; merged).
- *Compliant — profile (b) MERGE (N=2, synonymous/cognate, Alma 12:26):* "could have gone forth and partaken of the tree of life" (one line; *could have* scopes over both participles; line 2 of the pre-merge state had no subject and no finite verb).
- *Compliant — profile (b) SPLIT (N=2, distinct non-synonymous, Alma 24:10):* "hath forgiven us of those our many sins and murders which we have committed, / and taken away the guilt from our hearts" (shared *hath* scopes over *forgiven* and *taken away*; the two actions are distinct non-synonymous with distinct objects; each earns its own atomic beat per J1).
- ~~*Compliant — profile (b) SPLIT at N≥3 (Helaman 3:16 cliff):* coordinated participles at N≥3 under one shared auxiliary split into N lines, one per participle.~~ *Retired (atu-nlp-wiki w67 (a), Stan 2026-12-03).*
- *Non-compliant — profile (a) violation:* "could have / gone forth and partaken" (line-final *have* stranded from its participle; merge required).
- *Non-compliant — profile (b) violation:* "could have gone forth / and partaken of the tree of life" (dangling coordinated participle stranded from shared *could have*; subject and finite verb absent from line 2; merge required at N=2 cognate).
- *Excluded by Exclusion 1 (J1 governs):* "could have gone forth / and they partaken of the tree of life" (line N+1 introduces overt subject *they*; coordinate clause, not shared-auxiliary ellipsis).

**Implementation.**

- Validator (profile a): [`5-machinery/validators/syntax/validate_line_final_tokens.py`](../../../../readers-bofm/5-machinery/validators/syntax/validate_line_final_tokens.py) — checks line-final `AUX` with pending `aux` relation per Layer 1 break-legality table.
- Validator (profile b): [`5-machinery/validators/syntax/validate_rule_12_compound_verb.py`](../../../../readers-bofm/5-machinery/validators/syntax/validate_rule_12_compound_verb.py) — detects line-N modal+aux + line-final participle followed by line-N+1 *and* + bare participle without subject or finite verb.
- Layer 1 break-legality table: [`legacy-data/syntax-reference/ud-taxonomy.md` §7](../../../../readers-bofm/legacy-data/syntax-reference/ud-taxonomy.md) — rows *line-final `AUX` with pending `aux` relation* and *line-final participle followed by coordinated participle under shared modal+aux*, both marked `REQUIRED-MERGE`.
- Closed-list definitions: in validator source (`MODAL_AUX_PATTERN`, `PAST_PARTICIPLES`).
- Audit trail: `readers-bofm/private/audit-trail/R12.md` (to be populated during BoFM canon migration).
- Scholarship: [`atu-method/2-evidence/scholarship/bofm/R12.md`](atu-method/2-evidence/scholarship/bofm/R12.md).

<!-- ===== BOFM-R13a ===== -->
### BOFM-R13a: Never End a Line on a Preposition Seeking Its Object

**Status:** Active
**Category:** A (Mechanical, mandatory)
**Decidability:** Surface-pattern (UD-confirmable)
**Layer:** 1 ~~(generic English grammar)~~
**Force:** a bar, kept as a ruled transfer, not "generic English grammar" (atu-nlp-wiki w67 (a), Stan 2026-12-03), on the same basis as [BOFM-R9](<#BOFM-R9: Never End a Line on a Conjunction>).

**Rule.** A v2-mine line MUST NOT end on an adposition (`ADP`) that has a pending `case` relation to an object on the following line. When the line-final token is tagged `ADP` and its object-NP is on the next line, the `ADP` MUST be moved to lead the next line (joined with its object).

**UD signature.**
```yaml
trigger:
  line_final_token: { upos: ADP, pending_case: true }
action: MERGE_FORWARD
```

**Scope.** Generic English-grammatical fact. A preposition alone at line end strands its object on the next line, fragmenting the PP and failing the atomic-thought test.

**Exclusions.**
1. **Phrasal-verb particles tagged `compound:prt`** — these are part of the verb's lexical structure, not prepositions seeking an object. BOFM-R13a does not fire.
2. **Stranded prepositions in relative clauses** — *"the man whom he spake of"* — the `of` is grammatically licensed as stranded; BOFM-R13a does not fire when UD parse marks the ADP as stranded.
3. ADP within a fixed multi-word unit → BOFM-R18 keeps the unit whole.

**Precedence.** §3.5 Tier 1 (Layer 1 syntax veto; MALFORMED-class). Wins over all Tier 2+ generative rules at the same location.

**Examples.**
- Compliant: `"He sat down / on the throne"` (ADP `on` leads the new line with its NP)
- Non-compliant: `"He sat down on /\n the throne"` (line-final `on`; MALFORMED)
- Excluded (phrasal-particle): `"He gave up / and departed"` (`up` here is `compound:prt`, part of the verb)
- Excluded (stranded relative): `"the man whom he spake of, / who came from afar"` (stranded `of` in relative clause)

**Implementation.**
- Layer 1 reference: [`legacy-data/syntax-reference/ud-taxonomy.md §7`](../../../../readers-bofm/legacy-data/syntax-reference/ud-taxonomy.md) row: *line-final `ADP` with pending `case` relation* → `REQUIRED-MERGE`
- Validator: `5-machinery/validators/syntax/validate_line_final_tokens.py`
- Applier: (none — surface-pattern Layer-1)
- Audit trail: `private/audit-trail/R13a.md`
- Scholarship: `atu-method/2-evidence/scholarship/bofm/R13a.md`

<!-- ===== BOFM-R15 ===== -->
### BOFM-R15: Vocative Units Are Indivisible

**Status:** Active
**Category:** A (Mechanical, mandatory)
**Decidability:** UD-pattern
**Layer:** 3

**Force** (readers-bofm a35, Stan 2026-11-30; atu-nlp-wiki w67 (a), Stan 2026-12-03): the own-line MUST and the never-merge MUST are retired. A vocative sits where the grammar puts it; it never by itself breaks a complement or a joining reason, and heads a line only when it opens an address (a35). The no-internal-break half is not re-ruled and stands. Wherever the text below gives the vocative its own line or lets it win over [BOFM-R17](<#BOFM-R17: Complement Integrity>) or [BOFM-R22](<#BOFM-R22: Divine Title Appositives>), read it as history.

**Rule.** A true vocative — a multi-word direct-address unit identifiable by the UD `vocative` relation — ~~MUST occupy its own v2-mine line and~~ MUST NOT contain an internal line break. ~~The vocative MUST NOT be merged with the matrix clause that follows or precedes it.~~ *Retired (a35; w67 (a)): the own-line and never-merge MUSTs.* NP-object uses of phrases that are lexically vocative-shaped (e.g., *my brethren*, *my son*) but function as the syntactic object of a verb or preposition fall outside BOFM-R15's scope and are not governed by this rule.

**UD signature.**
```yaml
trigger_internal_split:
  relation: vocative
  span: { contains_line_break: true }
action: KEEP_WHOLE

trigger_matrix_merge:
  relation: vocative
  span: { shares_line_with: matrix_clause }
  true_vocative_confirmed: true
action: SPLIT_BEFORE_SUBJECT
```

**Closed lists** (machine-readable).
```yaml
# The validator (validate_rule_15_vocative.py) does NOT encode these as named
# Python constants. The vocative-shape inventory and confirmer inventory live
# as inline regex patterns:
#
#   VOCATIVE_PHRASES (list of regex strings) — vocative lexical shapes, e.g.
#     "my brethren", "my beloved brethren", "my son", "my sons", "my friends",
#     "my people", "my children", "my daughters", "my brother", "my sister",
#     "O ye Nephites", "O ye Lamanites", "O ye gentiles", "O ye men",
#     "O ye people", "O house of Israel", "O Lord", "O Lord God",
#     "O Lord our God", "O Lord God Almighty", "O God", "O Father",
#     "O ye my people"
#
#   SECOND_PERSON_RE (regex) — second-person-pronoun confirmer inventory:
#     ye, thee, thou, thy, thine, your, yourself, yourselves
#
#   IMPERATIVE_OPENERS_RE (regex) — imperative-verb confirmer inventory:
#     remember, hearken, give ear, consider, marvel(led), behold, repent, cry,
#     return, come unto, hear ye, listen, wo unto, blessed are
#
#   TRANSITIONAL_FRAME_RE (regex) — common preceding-frame patterns:
#     And now, Yea, Behold, Wherefore, And again, Therefore, And ye, And thou,
#     But, For, Now
#
# The conceptual KIN_OR_AUDIENCE_NOUNS set (son, sons, daughter, brother,
# brethren, sister, sisters, people, beloved, friend, friends) is embedded
# inside the "my <noun>" vocative-shape regex patterns, not stored as a
# standalone list.
```

**True-vocative test.** A vocative-shaped phrase is a true vocative WHEN the same predication contains a second-person pronoun (matched by `SECOND_PERSON_RE`) OR an imperative verb opening (matched by `IMPERATIVE_OPENERS_RE`) OR is preceded by a transitional frame (matched by `TRANSITIONAL_FRAME_RE`) combined with I-volitional patterns. Bare proper-name address (*"Moroni, ..."*) requires the same confirmer. Absent any confirmer, the phrase is treated as NP-object (via `NP_OBJECT_LEFT_CONTEXT_RE` disqualifier) and falls outside BOFM-R15.

**Scope.** Applies to multi-word direct-address constituents tagged with the UD `vocative` relation in v2-mine lines, including bare proper-name addresses confirmed by the true-vocative test. The rule governs (a) prohibition of internal line breaks within the vocative span, and (b) prohibition of same-line merger with the surrounding matrix clause. Single-word interjections without a following nominal addressee (e.g., *behold*) fall outside BOFM-R15.

**Exclusions (closed list — each cites dominating rule).**
1. NP-object uses of vocative-shaped phrases (the phrase is the syntactic object of a matrix verb or preposition; no second-person or imperative confirmer in the predication) → out of scope; BOFM-R10 (V+DO bond) governs the head-object relation.
2. Vocative + close divine-title appositive within a vocative environment (e.g., *"O God, the Eternal Father"*) → BOFM-R15 still wins; the appositive joins the vocative as one indivisible address unit. (BOFM-R22's INTRODUCING stack-split does not fire inside a vocative environment.)
3. Speech-tag introductions terminating in a colon (*"saying:"* followed by directly-quoted address) → J3 (speech-act announcement) governs the speech-tag break; BOFM-R15 still governs the vocative occurring within the quoted material.

**Precedence.** §3.5 Tier 2. Wins over BOFM-R22 in vocative environment. ~~Wins over BOFM-R17 when a true vocative sits on the matrix line (the matrix-complement merge yields to BOFM-R15's own-line mandate for the vocative).~~ *Retired (a35): a vocative never by itself breaks a complement.*

**Examples.**

- *Compliant:* "O Lord God, / how long wilt thou suffer..." (vocative own line; main clause on next line)
- *Compliant:* "My son, / I would that ye should make a proclamation..." (vocative own line; matrix follows)
- *Compliant (vocative + appositive bonded — BOFM-R22 yields):* "O God, the Eternal Father," (Moroni 4:3, 5:2 sacrament prayer; appositive merged into vocative unit)
- ~~*Non-compliant (matrix merge):* "My sons, I would that ye should remember..." (vocative merged with main clause on one line)~~ *Retired (a35): no longer a violation.*
- *Non-compliant (internal split):* "O Lord / God" (vocative split internally — always forbidden)
- *Excluded — NP-object:* "I spake unto my brethren, saying:" (*my brethren* is prepositional object of *unto*; no second-person or imperative confirmer in the predication; BOFM-R15 does not apply)
- *Excluded — NP-object:* "I went unto my brethren," (*my brethren* is prepositional object; no confirmer; BOFM-R15 does not apply)
- *Excluded by J3 (speech-tag colon governs the tag break; BOFM-R15 still governs the vocative inside the quoted material):* "And he said unto them: / O ye people of Nephi, hearken unto my words." (the colon-terminated tag yields to J3; the vocative *"O ye people of Nephi,"* still earns its own line per BOFM-R15)

**Implementation.**

- Validator: [`5-machinery/validators/colometry/validate_rule_15_vocative.py`](../../../../readers-bofm/5-machinery/validators/colometry/validate_rule_15_vocative.py)
- Applier: [`5-machinery/validators/apply_rule_15_vocative_splits.py`](../../../../readers-bofm/5-machinery/validators/apply_rule_15_vocative_splits.py)
- Closed-list definitions: §Vocative-Confirmers-R15 (in BoFM canon, supplementary section)
- Audit trail: `readers-bofm/private/audit-trail/R15.md` (to be populated during BoFM canon migration)
- Scholarship: [`atu-method/2-evidence/scholarship/bofm/R15.md`](atu-method/2-evidence/scholarship/bofm/R15.md)

<!-- ===== BOFM-R16 ===== -->
### BOFM-R16: Dangling "That" After AICTP

**Status:** Active
**Category:** A (Mechanical, mandatory)
**Decidability:** Surface-pattern
**Layer:** 3

**Rule.** When the fixed extraposition formula *And it came to pass* (BOFM-R1, §AICTP-Variants) is immediately followed by the subordinator *that* introducing the extraposed content clause, *that* MUST NOT be line-final. ~~A line break SHALL be inserted before *that* whenever the formula and its content cannot share a single line without violating the atomic-thought test; *that* MUST then lead the content clause on the next line.~~ *Retired (readers-bofm a73, Stan 2026-12-03).* The formula's internal span (through *pass*) remains whole per BOFM-R1.

**Force** (atu-nlp-wiki w66 (1), Stan 2026-12-03: *"we'll go w/your recs"*): a73 is a **strong default, not a grammar bar**. Skousen-2009-full ends 248 of 1,436 formula lines on *that*, and 1,168 continue on the line. Its no-count rule is unchanged.

**Since a73 (Stan 2026-12-03, reverses a55; atu-method 2866d38 framework §2 step 1 S-e; atu-nlp-wiki 7c921e8).** *"the AICTP breaks are wrong; they're breaking something that is intrinsically a temporal framer; they should get special consideration and not be part of the word count; this IS a grammar thing, in my mind"* The formula is a temporal frame-marker that belongs to the clause it frames. The break before *that* is **no longer taken**: the formula, its *that*, and the clause it frames start one line. The formula, with or without its *that*, is never a line of its own and never a line's last words (~~a grammar bar~~ a strong default since w66 (1)). Its words are not counted in the line's length (atu-method m103: the size rule exempts a corpus's ratified frame-marker). This rule's first sentence (*that* never line-final) stands. The second sentence (insert a break before *that*) is reversed. a51's other half stands: a frame that opens a new sentence inside a line starts a line. Implemented in the simulation (`seam_sim.py`: `aictp_join`, `frame_words`, `SEAM_AICTP`). The published edition keeps the a55 shape until the simulation ships, then `BOFM_A51` goes off.

**Frame registry: frame formulas not counted in a line's length** (atu-method m103; readers-bofm a73; extended by atu-nlp-wiki w57 (d), Stan 2026-12-03: *"w57 - d"*). The no-count rule extends to a closed, named list of frame formulas:
- the AICTP formula and its variants (moved here from [BOFM-R1](<#BOFM-R1: AICTP Formula Integrity>) under atu-nlp-wiki w67 (a)): *And it came to pass*, *And now it came to pass*, *And it shall come to pass*;
- a lone *behold* (atu-nlp-wiki w62);
- speech frames and performative frames.

The members of the speech-frame and performative-frame classes are not yet listed in this canon. Adding a member to this list is a closed-list extension (framework §7.3).

~~**Since a55 (Stan 2026-12-01, *"switch a51 on"*; atu-nlp-wiki w4).**~~ *(Superseded by a73.)* The formula is a bleached discourse frame-marker, not a thought, so the break before *that* — or, with no *that*, before whatever follows *pass* — is **always taken** when a finite clause follows on the formula's line; the frame **yields** (stays with what follows) only when the rest of its line has no finite clause (a bare time phrase whose clause is on the next line). A frame that opens a new sentence inside a line starts its own line. Implemented by `aictp_frame` (`bofm_decisions.py`, `BOFM_A51`); it applies to pinned verses too.

**UD signature.**
~~~yaml
trigger:
  surface_pattern: AICTP_VARIANTS  # see R1 §AICTP-Variants
  ud_anchor: { relation: expl, head: { lemma: come }, dependent: { lemma: it } }
  mark: { lemma: that, position: immediately_following_pass }
  condition: that_would_be_line_final
action: SPLIT_BEFORE_MARK   # RETIRED (readers-bofm a73, 2026-12-03): the break before "that" is no longer taken; the formula, "that" and its clause start one line
~~~

**Closed lists** (machine-readable).
~~~yaml
AICTP_VARIANTS:  # inherited from R1
  - "And it came to pass"
  - "And now it came to pass"
  - "And it shall come to pass"
~~~

**Scope.** The right-edge boundary of an AICTP token-sequence (BOFM-R1) when the formula is followed by subordinator *that*. BOFM-R16 governs ONLY the placement of the break relative to *that*: ~~*that* leads its content clause, never trails the formula.~~ *(retired by readers-bofm a73: the formula, its* that *and the clause it frames start one line).* BOFM-R1 governs the formula-internal span; BOFM-R16 governs the formula-to-content seam. When AICTP content is short enough to keep AICTP-*that*-content all on one line under the atomic-thought test, no BOFM-R16 break is required.

**Exclusions (closed list — each cites dominating rule).**
1. AICTP not followed by *that* (formula stands as scene-marker without an extraposed clause) → no BOFM-R16 trigger; BOFM-R1 keep-whole alone applies.
2. *That* in an AICTP-adjacent position but governed by a different rule (e.g., the *that* belongs to a higher-level BOFM-R17 complement of an embedded matrix verb rather than to AICTP itself) → BOFM-R17 governs that *that*; BOFM-R16's trigger requires direct linear adjacency *pass that*.
3. AICTP followed by a substantive temporal/locative/causal PP that earns its own line BEFORE the *that*-clause → J5 (substantive adjunct as own focus); BOFM-R16 still places the *that*-break, but the J5 slot-filler is on its own line per J5's mandate.

**Precedence.** §3.5 Tier 2 (couples to BOFM-R1). Inherits BOFM-R1's Tier-2 indivisibility status; together BOFM-R1+BOFM-R16 form the canonical AICTP line shape. Wins over BOFM-R17 and BOFM-R19 when both could apply to the *that* immediately following AICTP — the AICTP-coupling is most specific (§3.5.1 sub-hierarchy: "BOFM-R1 / BOFM-R16 AICTP *that*" is the first match in the *that*-cluster).

**Examples.**

- *Compliant (short content; one line):* "And it came to pass that I, Nephi, returned to my tent." (formula + *that* + short content all on one line; BOFM-R16's break trigger does not fire because *that* is not line-final)
- ~~*Compliant (long content; BOFM-R16 break before *that*):* "And it shall come to pass / that whosoever shall believe on the Son of God, the same shall have everlasting life" (BOFM-R16 break before *that* so *that* leads its content clause)~~ *Retired (readers-bofm a73, Stan 2026-12-03): the break before* that *is no longer taken.*
- *Non-compliant (BOFM-R16 violation — *that* line-trails the formula):* "And it came to pass that / whosoever shall believe on the Son of God..." (the formula's *that* is stranded line-final; reader's attention dangles forward expecting "that what?")
- *Non-compliant (BOFM-R1 violation — formula severed):* "And it came / to pass that whosoever..." (this is an BOFM-R1 violation of the formula-internal span; BOFM-R16 does not separately fire because BOFM-R1 takes precedence at the formula-internal level)
- *Excluded by BOFM-R17:* "And it came to pass that he said unto them that they should depart" (the second *that* is governed by BOFM-R17 speech-class complement-integrity, not BOFM-R16; BOFM-R16 governs only the *that* immediately following *pass*)

**Implementation.**

- Validator: [`5-machinery/validators/colometry/validate_rule_16_aictp_dangling_that.py`](../../../../readers-bofm/5-machinery/validators/colometry/validate_rule_16_aictp_dangling_that.py) (also at `validate_rule_16_ud.py`)
- Applier: (none — surface-pattern split-before; corpus is hand-authored at this granularity, validator reports violations)
- Closed-list definitions: §AICTP-Variants (inherited from BOFM-R1)
- Audit trail: `readers-bofm/private/audit-trail/R16.md` (to be populated during BoFM canon migration)
- Scholarship: [`atu-method/2-evidence/scholarship/bofm/R16.md`](atu-method/2-evidence/scholarship/bofm/R16.md)

<!-- ===== BOFM-R17 ===== -->
### BOFM-R17: Complement Integrity

**Status:** Active, as a pointer to the framework guard (atu-nlp-wiki w71 (b), Stan 2026-12-03: *"w71b"*).
**Category:** A (Mechanical, mandatory)
**Decidability:** UD-pattern
**Layer:** 3

**Force: a pointer.** The verb–complement bar is a grammar bar of the framework guard: a break may not "separate a verb from a complement it requires", including a clausal object and "a performative or speech frame and a content clause it takes as complement" ([framework §2 step 2 (a)](../../atu-method/1-method/framework.md); atu-method m86). It stays a bar until the gold pilot tests it (atu-nlp-wiki w71 (b)). w67 (a) removes only this canon's duplicate MUST; the bar lives in the guard, and its behavior is unchanged. [BOFM-R26](<#BOFM-R26: Adjective (or NOUN-as-Predicate) + "That" Complement Stays Together>) folds into this entry (w67 (a)) and points to the guard the same way. The text below is this corpus's detector for that bar, kept for its verb classes, exclusions and examples; where it and the guard differ, the guard governs.

**Rule.** *(Duplicate MUST, removed as a rule by atu-nlp-wiki w67 (a) and w71 (b); kept as the detector's description:)* A matrix verb's clausal complement MUST be on the same v2-mine line as the matrix verb when the verb's lemma belongs to one of the six closed verb classes (§Verb-Classes-R17) and the complement is marked by *that* (ccomp), an infinitival *to* (xcomp), or — by canon-prose intent — *whether*, *if*, or a WH-word. The validator currently implements the *that*-ccomp and *to*-xcomp branches.

Speech-class verbs (canon-prose intent) require their obligatory topic-PP complement (*of*/*concerning*/*unto*/*against*) on the same line. Experience verbs (`repent`, `partake`, `forgive`) require their obligatory *of*-PP complement on the same line. The validator does NOT currently fire on these obl branches — topic-PP and experience-of-PP merges remain Category B editorial enforcement, awaiting future codification.

**UD signature.**
```yaml
# Implemented branches (validate_rule_17_ud.py):
trigger_clausal_ccomp:
  relation: ccomp
  head: { upos: VERB, lemma_in: GOVERNING_LEMMAS }
  mark: { lemma: that }
action: MERGE_MATRIX_AND_COMPLEMENT

trigger_clausal_xcomp:
  relation: xcomp
  head: { upos: VERB, lemma_in: GOVERNING_LEMMAS }
  mark: { lemma: to }
action: MERGE_MATRIX_AND_COMPLEMENT

# Canon-prose intent (NOT yet implemented in validator — Category B):
trigger_topic_pp_intent:
  relation: obl
  head: { upos: VERB, lemma_in: SPEECH }
  case: { lemma_in: [of, concerning, unto, against] }
action: MERGE_VERB_AND_TOPIC_PP        # canon-prose only; no validator branch

trigger_experience_of_pp_intent:
  relation: obl
  head: { upos: VERB, lemma_in: [repent, partake, forgive] }
  case: { lemma: of }
action: MERGE_VERB_AND_OF_PP           # canon-prose only; no validator branch
```

**Closed lists** (defined at §Verb-Classes-R17; constants live in `validate_rule_17_ud.py`):

- `GOVERNING_LEMMAS` — unified set, built as `CAUSATIVE | ASPECTUAL | SPEECH | COGNITION | VOLITION | {beseech, ask, plead}`:
  - **`CAUSATIVE`:** `cause`, `suffer`, `permit`, `command`, `grant`
  - **`ASPECTUAL`:** `begin`, `cease`, `continue`
  - **`SPEECH`** (speech-indirect class, 12 lemmas): `say`, `speak`, `declare`, `testify`, `swear`, `proclaim`, `tell`, `confess`, `rehearse`, `preach`, `answer`, `cry`. Plus `beseech`, `ask`, `plead` (added 2026-05-10 to GOVERNING_LEMMAS directly; not in `SPEECH` per se but speech-class in function).
  - **`COGNITION`:** `know`, `believe`, `perceive`, `remember`, `understand`, `hear`, `see`, `suppose`, `imagine`, `forget`, `think`
  - **`VOLITION`:** `wish`, `desire`, `hope`, `long`, `trust`, `pray`, `seek`, `observe`, `endeavor`, `attempt` (last three codified 2026-05-13: EME effort/heed verbs taking obligatory INF complement; canon-grounded in §1.2 complement integrity + bidirectional ATU forward-failure on the bare matrix line; same principle as the original 7 — mental-state/effort verb + obligatory complement)
  - **FEF-extraposition (conceptual subclass — not a named constant):** `it was their lot to`, `it is expedient to`, copular extraposition patterns; handled implicitly by GOVERNING_LEMMAS membership of the matrix verb
- `PETITION_FRAME_VERBS` — speech- and volition-class verbs whose modal-aux *that*-complement reads ambiguously between content and purpose: `cry`, `pray`, `beseech`, `ask`, `seek`, `plead`
- `MODAL_AUX_LEMMAS` — modal aux lemmas (`will`, `shall`, `may`, `can`, `must`, `might`, `should`, `would`, `could`) flagged inside ccomp bodies under petition-frame matrices for REVIEW-bucket routing

Note: the validator does not maintain a separate topic-PP-taking subset constant. Canon-prose lists 11 lemmas (*speak*, *declare*, *preach*, *testify*, *prophesy*, *bear record*, *bear testimony*, *bear witness*, *say*, *cry*, *write*) for the topic-PP feature; the validator's `SPEECH` (12 lemmas) is the closest existing constant. The conceptual gap (topic-PP / experience-of-PP enforcement) is editorial, not mechanical.

**Scope.** Matrix VERB head only. ADJ head → BOFM-R26 territory. NOUN head → out of scope (no R17-equivalent for NOUN-headed ccomp).

**Exclusions (closed list — each cites dominating rule).**

1. Direct discourse (colon-terminated speech-tag) → J3 (speech-act announcement)
2. AICTP-that → BOFM-R16
3. Purpose-that with modal under non-cognitive motion verb → BOFM-R7
4. Parallel that-series at N≥3 → J1 (per N=3+ cliff)
5. Meta-announcement (BE-verb + predicate-noun + appositive-that) — *that*-clause is appositive to the noun, not complement of the verb
6. Direct divine speech with recitativum-*that* (*saith the Lord, that [first-person content]*) → J3
7. ~~Speech-indirect long-complement: matrix lemma in `{say, speak, tell, declare}` AND ccomp body ≥8 word tokens → J3 (long-complement exception)~~ *Retired (atu-nlp-wiki w67 (a), Stan 2026-12-03): the ≥8-word speech exception. Length alone does not split a bar.*
8. Petition-frame ambiguity: matrix lemma in `PETITION_FRAME_VERBS` AND ccomp body has modal aux (`may`, `might`, `will`, `would`, `shall`, `should`, `can`, `could`, `must`) → REVIEW-REQUIRED (not auto-applied)
9. ~~Vocative on matrix line → BOFM-R15 (vocative-aware filter — vocative wins; matrix's complement merge yields to BOFM-R15's own-line mandate for the vocative)~~ *Retired (readers-bofm a35): a vocative never by itself breaks a complement; BOFM-R15's own-line MUST is retired.*

**Precedence.** §3.5 Tier 3. Yields to BOFM-R26 (when ADJ is direct head). Wins over BOFM-R19 (when both apply on a *that*-clause).

**N=2 sub-rule (coordinate that-series).** When BOFM-R17 governor takes exactly 2 coordinate *that*-complements (e.g., *"declared unto them that they were a people who were under him, and that they were a free people"*), apply the M1 synonymy test (§1.9 N=2 Adjudication Principle):

- Synonymous / cognate / restatement → MERGE both *that*-clauses with the matrix.
- Distinct non-synonymous (each member with its own finite verb) → MERGE first *that*-clause with the matrix; SPLIT second per J1.

The sub-rule fires only when the matrix governor is in `GOVERNING_LEMMAS`. Out-of-list matrix verbs (e.g., `wondereth`, `marveleth`) fall outside BOFM-R17 territory entirely.

**Examples.**

- Compliant: *"He caused that his servants should stand forth"* (causative + that-clause merged)
- Compliant: *"I say unto you that the time shall come"* (speech-indirect + that-clause merged)
- Compliant (topic-PP): *"Nephi spake of the things which he had seen"* (speech + obligatory of-PP merged)
- Compliant (experience of-PP): *"he hath forgiven us of those our many sins"* (experience verb + of-PP merged; Alma 24:10)
- Non-compliant (violates BOFM-R17): *"He caused / that his servants should stand forth"* (matrix severed from complement)
- Excluded by J3: *"And he said unto them: / Take what ye need..."* (colon-marked direct discourse)
- ~~Excluded by long-complement exception (split is correct): *"said unto them / that they were a hard-hearted and a stiffnecked people"* (Alma 9:31; ccomp body ≥8 words)~~ *Retired with Exclusion 7 (atu-nlp-wiki w67 (a)).*

**Implementation.**

- Validator: [`5-machinery/validators/colometry/validate_rule_17_ud.py`](../5-machinery/validators/colometry/validate_rule_17_ud.py)
- Applier: [`5-machinery/validators/apply_rule_17_ud.py`](../5-machinery/validators/apply_rule_17_ud.py)
- Verb-class definitions: §Verb-Classes-R17 (in BoFM canon, supplementary section)
- Audit trail: `readers-bofm/private/audit-trail/R17.md` (to be populated during BoFM canon migration)
- Scholarship: [`atu-method/2-evidence/scholarship/bofm/R17.md`](atu-method/2-evidence/scholarship/bofm/R17.md). *Citation repair (2026-12-03, atu-nlp-wiki canon audit):* a quotation the companion attributes to "1 Ne 16:25" is from 1 Ne 17:49.

---


<!-- ===== BOFM-R18 ===== -->
### BOFM-R18: Fixed Idiom Integrity

**Status:** Active
**Category:** A (Mechanical, mandatory)
**Decidability:** Surface-pattern
**Layer:** 3

**Force:** a bar, narrowed to the short idioms, kept as a ruled transfer (atu-nlp-wiki w67 (a), Stan 2026-12-03). The ruling does not name which list members are "short idioms". The canon audit's evidence questions two: *it is expedient that* (an adjective-predicate frame, also governed by [BOFM-R26](<#BOFM-R26: Adjective (or NOUN-as-Predicate) + "That" Complement Stays Together>)) and *put an end to* (Skousen splits before its *to*-phrase). Until a ruling names the members, the list below is unchanged.

**Rule.** A token sequence matching any member of the closed list §Fixed-Idioms-R18 MUST be kept whole on a single v2-mine line. No line break MAY occur internal to a matched idiom's token sequence, regardless of resulting line length.

**UD signature.**
~~~yaml
trigger:
  surface_pattern: FIXED_IDIOMS_R18
  match: contiguous_token_sequence
action: KEEP_WHOLE
~~~

**Closed lists** (machine-readable).
~~~yaml
FIXED_IDIOMS_R18:
  - "put to death"
  - "from time to time"
  - "prevailed upon"
  - "put an end to"
  - "one with another"
  - "it is expedient that"
  - "insomuch as"
~~~

Date-colophon formulas are governed by BOFM-R23 (sister rule, same KEEP_WHOLE logic; separate closed list of year-formula patterns).

**Scope.** Multi-word lexicalized expressions in the BoFM register that function as single lexical items. The closed list is the operational inventory; surface-token match against the v2-mine line stream is the detection mechanism. Idiom-internal token order is fixed; no inflectional or word-order variants are recognized as members.

**Exclusions (closed list — each cites dominating rule).**
1. *And it came to pass [that]* and its variants → BOFM-R1 (sister formula-integrity rule with its own closed list and right-edge BOFM-R16 coupling).
2. Date-colophon formulas (*"in the Nth year of the reign of the judges"*) → BOFM-R23 (sister formula-integrity rule with its own closed list).
3. *insomuch that* (distinct subordinator from *insomuch as*) → BOFM-R27 (consecutive-result subordinator with its own 3-condition merge test, not a fixed idiom).
4. *it is expedient that* matched as ADJ predicate complement frame governing a clausal complement → BOFM-R26 governs the predicate+complement merge at the matrix-clausal level; BOFM-R18's KEEP_WHOLE applies to the formula's internal token sequence, BOFM-R26 governs the matrix+ccomp boundary.

**Precedence.** §3.5 Tier 2. Indivisibility tier; wins over all subtractive vetoes and merge-overrides at the formula-internal level. Coexists with BOFM-R1, BOFM-R15, BOFM-R16, BOFM-R23 in Tier 2 (each governs a distinct closed-list span).

**Examples.**

- *Compliant:* "they should be put to death" (idiom whole on one line)
- *Compliant:* "they did meet together from time to time" (idiom whole on one line)
- *Compliant:* "and they spake one with another" (idiom whole on one line)
- *Compliant:* "it is expedient that ye should keep the commandments" (formula whole on one line; matrix+ccomp merge governed by BOFM-R26)
- *Non-compliant:* "they should be put / to death" (idiom severed)
- *Non-compliant:* "from time / to time" (idiom severed)
- *Non-compliant:* "it is expedient / that ye should keep the commandments" (formula severed)
- *Excluded by BOFM-R1:* "And it came to pass that..." (governed by BOFM-R1's AICTP_VARIANTS closed list, not BOFM-R18).
- *Excluded by BOFM-R23:* "in the seventh year of the reign of the judges" (date-colophon — governed by BOFM-R23).
- *Excluded by BOFM-R27:* "he did labor insomuch that his strength returned" (compound subordinator *insomuch that* is BOFM-R27 territory; BOFM-R18 covers only *insomuch as*).

**Implementation.**

- Validator (surface-pattern): [`5-machinery/validators/colometry/validate_rule_18_fixed_idioms.py`](../../../../readers-bofm/5-machinery/validators/colometry/validate_rule_18_fixed_idioms.py)
- Validator (UD-query): [`5-machinery/validators/colometry/validate_rule_18_ud.py`](../../../../readers-bofm/5-machinery/validators/colometry/validate_rule_18_ud.py)
- Applier: (none — surface-pattern keep-whole; corpus is hand-authored at this granularity, validators report violations)
- Closed-list definitions: §Fixed-Idioms-R18 (in BoFM canon, supplementary section)
- Audit trail: `readers-bofm/private/audit-trail/R18.md` (to be populated during BoFM canon migration)
- Scholarship: [`atu-method/2-evidence/scholarship/bofm/R18.md`](atu-method/2-evidence/scholarship/bofm/R18.md)

<!-- ===== BOFM-R18a ===== -->
### BOFM-R18a: Patriarch-Deity-Triad Fixed Formula

**Status:** Active
**Category:** A (Mechanical, mandatory)
**Decidability:** Surface-pattern
**Layer:** 3

**Rule.** A v2-mine line containing the patriarch-deity-triad surface pattern — the substring `God of Abraham` followed (within the same line, in order, with arbitrary intervening conjunctions/prepositions/punctuation) by `Isaac` followed by `Jacob` — MUST keep the entire spanning sequence (from `God of Abraham` through the final `Jacob` token) whole on a single line. No internal line break MAY occur within the matched span, regardless of resulting line length. The triad functions as a single fixed referring expression to YHWH; severing it across lines fractures a unitary deity-reference into the apparent enumeration of three deities.

**Force:** a bar for the internal span only, kept as a ruled transfer (atu-nlp-wiki w67 (a), Stan 2026-12-03).

**Note:** ~~the subject-orphan-predicate fragmenting pattern (when the triad functions as grammatical subject of a finite-verb predicate orphaned on the following line) is governed by the corpus-wide rule **BOFM-M4-1** (§5 BOFM-M4-1, codified 2026-05-11 after a broader hostile audit revealed the pattern recurs across many non-triad subject shapes). The triad-as-subject case is one instance of that broader rule;~~ *[BOFM-M4-1](<#BOFM-M4-1: Subject-Orphan Predicate Completion>) is superseded (readers-bofm a48, Stan 2026-12-01). Whether the triad as subject joins its predicate is decided by the framework §2.1 guard, not by this rule.* BOFM-R18a's KEEP_WHOLE mandate covers only the triad-internal token sequence.

**UD signature.**
~~~yaml
trigger:
  surface_pattern: PATRIARCH_DEITY_TRIAD
  match: spanning_sequence_within_single_line
  required_tokens_in_order:
    - "God of Abraham"
    - "Isaac"
    - "Jacob"
action: KEEP_WHOLE
~~~

**Closed lists** (machine-readable). Variant surface forms attested in the BoFM corpus, listed for documentation; the operational matcher uses the spanning-sequence rule above rather than exact-string lookup.
~~~yaml
PATRIARCH_DEITY_TRIAD_VARIANTS:
  # Fully-distributed (each patriarch gets its own "the God of")
  - "the God of Abraham, the God of Isaac, and the God of Jacob"
  - "the God of Abraham, and the God of Isaac, and the God of Jacob"
  - "even the God of Abraham, and the God of Isaac, and the God of Jacob"
  # Partially-distributed (shared "the God of"; subsequent patriarchs share via "of" or bare)
  - "the God of Abraham, and of Isaac, and the God of Jacob"
  - "the God of Abraham and Isaac and of Jacob"
  - "the God of Abraham, and Isaac, and Jacob"
  # Permissive matcher: any surface form containing the spanning sequence
  # "God of Abraham" ... "Isaac" ... "Jacob" within a single line
~~~

**Scope.** Triadic deity-formula references to YHWH where the formula is anchored by `God of` governing the first patriarch (Abraham). The formula is functionally a fixed-lexical-item proper-noun-equivalent: a single long referring expression that names the LORD by the covenantal-patriarch genealogy. The BoFM register treats this formula as a single referring unit (as the KJV register does), parallel to how `Lord of Hosts` functions as a fixed appellation rather than a head-modifier construction subject to compositional break analysis. BOFM-R18a is a sister rule to BOFM-R18 (multi-word lexicalized idioms), BOFM-R1 (AICTP), and BOFM-R23 (date-colophon formulas) — each governs a closed-list span of formula-protected token sequences.

**Exclusions (closed list).**
1. **Patriarch personal-name list without `God of` prefix.** `Abraham, Isaac, and Jacob` appearing as a coordinate-NP list referring to the three persons (not the deity) — e.g., *"covenanted with Abraham, Isaac, and Jacob"* (1 Ne 17:40), *"to sit down with Abraham, Isaac, and Jacob"* (Alma 7:25) — falls outside BOFM-R18a. These are coordinate personal-name references governed by default coordinate-NP-object merge per §1.9 scope (coordinate predications only earn N≥3 stacking; coordinate objects merge). Discrimination: presence of `God of` immediately preceding `Abraham` is the diagnostic anchor.
2. **Non-canonical triad orderings.** BOFM-R18a recognizes only the canonical order `Abraham → Isaac → Jacob`. The BoFM corpus exhibits no reversed orderings; any future hypothetical reversal would NOT match the spanning-sequence rule and would NOT be governed by BOFM-R18a.
3. **Embedded narrative tokens within the span.** When the matcher finds `God of Abraham` and `Isaac` and `Jacob` in order within the same line, intervening tokens are part of the protected span (e.g., `the Lord God, the God of Abraham, the God of Isaac, and the God of Jacob` — the `the Lord God,` clause-internal anchor and the `, the` connective tokens are all inside the protected span when present on the same line).

**Precedence.** §3.5 Tier 2. Indivisibility tier; wins over all subtractive vetoes and merge-overrides at the formula-internal level. Coexists with BOFM-R1, BOFM-R15, BOFM-R16, BOFM-R18, BOFM-R23 in Tier 2 (each governs a distinct closed-list formula span). Where the protected span overlaps a vocative (BOFM-R15) or AICTP (BOFM-R1) on the same line, the longer-anchored Tier 2 formula prevails at the overlap boundary; in practice the triad and AICTP do not co-occur on a single line in the BoFM corpus.

**Examples.**

- *Compliant (fully-distributed merged):* `except it was the God of Abraham, and the God of Isaac, and the God of Jacob;` (Alma 36:2 — span whole on one line)
- ~~*Compliant (with subject-predicate merged per BOFM-M4-1):* `yea, the Lord God, the God of Abraham, the God of Isaac, and the God of Jacob, did deliver them out of bondage.` (Alma 29:11 after merge — triad-as-subject + finite predicate; the triad-internal span obeys BOFM-R18a KEEP_WHOLE; the subject+predicate merge is governed by BOFM-M4-1)~~ *Struck (readers-bofm a48): BOFM-M4-1 is superseded; the subject-predicate join is the guard's to decide. The triad-internal span is whole either way.*
- *Compliant (partially-distributed):* `yea, the God of Abraham, and of Isaac, and the God of Jacob,` (1 Ne 19:10 — span whole on one line)
- *Compliant (compressed):* `in that God who was the God of Abraham, and Isaac, and Jacob;` (Mosiah 7:19 — span whole on one line)
- *Excluded (Exclusion #1 — personal-name list):* `yea, even Abraham, Isaac, and Jacob;` (1 Ne 17:40 — no `God of` anchor; coordinate personal-name list, BOFM-R18a does not fire)
- *Excluded (Exclusion #1 — personal-name list):* `that ye may at last be brought to sit down with Abraham, Isaac, and Jacob,` (Alma 7:25 — no `God of` anchor; BOFM-R18a does not fire)
- *Excluded (triad-as-PP-object):* `For the fulness of mine intent is that I may persuade men to come unto the God of Abraham, and the God of Isaac, and the God of Jacob,` / `and be saved.` (1 Ne 6:4 — triad is object of `come unto`; `and be saved.` is a coordinate verb of the matrix `may persuade`. BOFM-R18a KEEP_WHOLE is satisfied as-is. ~~Both BOFM-R18a KEEP_WHOLE and BOFM-M4-1 are satisfied as-is.~~ *(BOFM-M4-1 superseded, readers-bofm a48.)*)

**Implementation.**

- Validator (surface-pattern): [`5-machinery/validators/colometry/validate_rule_18a_patriarch_triad.py`](../../../../readers-bofm/5-machinery/validators/colometry/validate_rule_18a_patriarch_triad.py)
- Applier: (none — surface-pattern keep-whole; validator reports violations for hand-correction or merge-applier dispatch)
- Closed-list definitions: §Patriarch-Deity-Triad-R18a (this section)
- Audit trail: `readers-bofm/private/audit-trail/R18a.md` (to be populated)
- Scholarship: `atu-method/2-evidence/scholarship/bofm/R18a.md` (to be authored)

<!-- ===== BOFM-R19 ===== -->
### BOFM-R19: Cataphoric "That"/Relative Clauses Break; Anaphoric Merge

**Status:** Active for the NOUN branch (a weight, atu-nlp-wiki w67 (a)); the **proper-noun (PROPN) merge is retired** (w67 (a), Stan 2026-12-03) and the **PRON/DET split is superseded** 2026-12-01 (readers-bofm a48) — see the note under **Rule**.
**Category:** ~~A (Mechanical, mandatory) for the PROPN and PRON/DET branches;~~ B (Editorial, judgment-required) for the NOUN branch routed to REVIEW
**Decidability:** Discourse-context-needed for the NOUN-head branch (routed to REVIEW-REQUIRED). ~~UD-pattern for PROPN-head and PRON/DET-head branches~~ (retired, as above)
**Layer:** 3
**Force** (atu-nlp-wiki w67 (a), Stan 2026-12-03): the PROPN merge branch is retired; the NOUN-head branch is a weight. The PRON/DET split was already superseded (readers-bofm a48). The restrictive-relative bind (a48, w47) is not this rule's and stays a bar (atu-nlp-wiki w66 (6)). The PRON/DET signature, closed list and examples below are kept only as history.

**Rule.** A relative clause (UD `acl:relcl`, or the bare `relcl` the parse also writes for it — readers-bofm a47) or non-complement *that*-clause (UD `acl`) attached to a head noun-phrase MUST be classified by the head token's UPOS:
- ~~**PROPN** head → anaphoric; the relative MUST be merged onto the head's line.~~ *Retired (atu-nlp-wiki w67 (a), Stan 2026-12-03): the proper-noun merge.*
- ~~**PRON** or **DET** head → cataphoric; a line break MUST be inserted before the relative pronoun (*which*, *that*, *who*, *whoso*, *whatsoever*)~~ **Superseded 2026-12-01 (a48).** A restrictive relative binds to its head whatever the head's part of speech — framework §2.1, restrictive relative clause binding (*"restrictive relatives bind to their head noun regardless of internal completeness … in doubt → v3/v4, not a default bind"*). The fabric binds them; parse repair BOFM-R-REL keeps a relative with its light pronoun ("them that oppress thee"). The validator no longer flags PRON/DET-head relatives.
- **NOUN** head → MUST be routed to REVIEW-REQUIRED. Mechanical resolution by lemma is NOT authorized. *(A weight since atu-nlp-wiki w67 (a).)*

**REVIEW-REQUIRED output subtypes** (codified 2026-05-16 per directive `2026-05-16-2100-r19-output-restructure.md`). The validator surfaces two structurally-different editorial questions under the REVIEW-REQUIRED bucket; each NOUN-head case is tagged `review_subtype`:
- **`same-line`** — head and relative-clause root are already on the SAME v2-mine line. The editorial question is *"verify this existing merge is correct"* (the resolver audits a structure that is already merged).
- **`cross-line`** — head and relative-clause root are on DIFFERENT v2-mine lines. The editorial question is *"should we close this split?"* (the resolver decides whether to merge).

The two subtypes have different risk profiles and (eventually) different auto-apply gating considerations: `same-line` cases are existing-merge audits where the v2-mine source has already exercised editorial judgment, while `cross-line` cases are unresolved splits where the resolver must affirmatively justify a merge. Full-corpus distribution at first measurement (2026-05-16, against the v2-mine state at that date): **2586 REVIEW-REQUIRED cases total — 1823 `same-line` (70%) + 763 `cross-line` (30%)**.

V2 routing simplification (codified 2026-05-16 per validator retrospective): the previous lemma-driven NOUN-head sub-routing — three closed-lists (obligatory-reference noun heads, predicative-identifier copulas, referential-completing adjective modifiers) — caused ~1,400 false STRONG-SPLITs corpus-wide on common NOUN heads (*things*, *words*, *men*). Audit confirmed most cases were anaphoric. The lemma-driven sub-routing was retired; NOUN heads now route unconditionally to REVIEW-REQUIRED. Per-instance resolution for NOUN-headed relatives requires discourse-context judgment beyond the UD parse.

Expletive *it* in cleft constructions and result/purpose clauses with new predication are NOT anaphoric regardless of surface anaphor-like material; these route per Exclusions below. When a *that*-clause is the complement of a Rule 17 governing verb, BOFM-R17 wins and BOFM-R19 MUST NOT fire.

**Parser-error override layer (codified 2026-05-16 per directive 2400, post-2203-audit consensus).** The 2102 Isaiah parser-error scan surfaced a small set (8) of cases in Isaiah-quoting chapters where the UD parser mis-classified Hebrew-style parallelism as `acl:relcl`. Rather than encode a closed-list pattern-suspect rule (rejected by the 2203 audit as fundamentally miscalibrated), BOFM-R19 consults a per-case override layer (planned location: a JSON file under `data/` once Stan-confirmation of action values lands) BEFORE applying the rule's normal classification. Override entries are keyed `<book>_<chapter>_<verse>_<token_id>` and carry an `override_action` of `skip-r19` (case is excluded from BOFM-R19 routing), `treat-as-NOUN-head` (route to REVIEW), or `treat-as-PROPN-head` (route to STRONG-MERGE) plus a one-sentence reason. This is a per-case data layer, not a rule-scope change. New overrides land as parser-error inventory accumulates; if the inventory grows beyond ~30-50 cases corpus-wide, the override mechanism's scaling profile triggers a re-evaluation per the 2203 audit precedent. Draft inventory at 8 entries from the 2102 Isaiah scan; action values surfaced in the 2400 reply for Stan-confirmation before the file is built and the validator wired.

**Resolver Isaiah skeptical-mode (codified 2026-05-16 per directive 2400, post-2203-audit consensus).** The Sonnet-based resolver (`5-machinery/scripts/resolve_review_required.py`) prepends a skeptical-mode preamble to its per-case prompt when the case falls inside an Isaiah-quoting chapter range (1 Ne 20-22, 2 Ne 7-8, 2 Ne 12-24, 2 Ne 27, Mosiah 14, 3 Ne 22-24). The preamble instructs the resolver to verify the relative-clause structure is genuine before applying BOFM-R19 routing; if the construction looks like Hebrew-parallel-limb mis-classification (no clear restrictive function, circular attachment, pronoun-resumptive exclamatory device), the resolver returns GENUINE-REVIEW-REQUIRED with rationale "probable Hebrew-parallelism parser mis-classification." This is a prompt-engineering refinement on the existing resolver, not a rule scope change.

**UD signature.**
```yaml
trigger_anaphoric_propn:   # RETIRED (atu-nlp-wiki w67 (a), 2026-12-03): the proper-noun merge; history only
  relation: [acl:relcl, relcl, acl]   # relcl: the same relation without its acl: prefix, as the llm-direct parse writes it (a47)
  head: { upos: PROPN }
  excludes: { relation_at_head: ccomp }   # R17 wins
action: MERGE_HEAD_AND_DEPENDENT

trigger_cataphoric_pron_det:   # SUPERSEDED (readers-bofm a48, 2026-12-01): a restrictive relative binds to its head; history only
  relation: [acl:relcl, relcl, acl]   # relcl: the same relation without its acl: prefix, as the llm-direct parse writes it (a47)
  head: { upos: [PRON, DET] }
  excludes: { relation_at_head: ccomp }   # R17 wins
action: SPLIT_BEFORE_RELATIVE

trigger_noun_head_review:
  relation: [acl:relcl, relcl, acl]   # relcl: the same relation without its acl: prefix, as the llm-direct parse writes it (a47)
  head: { upos: NOUN }
  excludes: { relation_at_head: ccomp }   # R17 wins
action: REVIEW
```

**Closed lists** (machine-readable).
```yaml
ANAPHORIC_UPOS:
  - PROPN

CATAPHORIC_UPOS:   # SUPERSEDED with the PRON/DET split (readers-bofm a48); history only
  - PRON
  - DET
```

V2 dispatch is UPOS-only; no lemma list. Typical BoFM `CATAPHORIC_UPOS` heads parsed as PRON/DET include *those*, *whoso*, *whatsoever*, *all*, *any*, *every*, *this*, *that*, *these*. Membership is determined by the UD parser's UPOS tag, not by a lexical list.

**Scope.** Non-complement *that*-clauses and relative clauses (`acl:relcl` or `acl`) attached to a noun-phrase head. All three branches fire on head UPOS only — lemma membership is NOT consulted. NOUN-head cases are unconditionally REVIEW pending discourse-context resolution.

**Exclusions (closed list — each cites dominating rule).**

1. Complement of a Rule 17 governing verb (matrix VERB lemma in `GOVERNING_LEMMAS`; `ccomp` relation at the head) → BOFM-R17 wins; *that*-clause merges with matrix per complement integrity
2. Complement of a Rule 26 predicate (ADJ or NOUN-as-predicate head in `RULE_26_HEAD_LEMMAS`) → BOFM-R26 wins; *that*-clause merges with predicate
3. AICTP *that* (token sequence "And it came to pass that") → BOFM-R1 / BOFM-R16 win
4. Purpose finite *that* + MODAL (advcl + modal aux) → BOFM-R7
5. Compound subordinator *insomuch that* → BOFM-R27
6. Fixed-idiom contexts (*it is expedient that*, etc., per Rule 18 fixed-idiom list) → BOFM-R18 wins
7. Expletive *it* in cleft constructions (*"that it is by his grace"*) — structural placeholder, NOT anaphoric; routes per other applicable rules
8. Result/purpose clauses with new predication (*"that it is good"*) — cataphoric semantics override anaphor-like surface form; the relative-pronoun head test does not apply
9. Cross-line attachments where the relative is NOT within 2 v2 lines of its head (gap > 2) → REVIEW-REQUIRED (parser ambiguity guard; relaxed from gap > 1 per audit β 2026-05-12 — the gap=2 cases catch parenthetical-intervening lines that are still rule-derivative)
10. Merged-line length > 130 characters → REVIEW-REQUIRED (length backstop, per applier convention)
11. Cross-line attachment where `child_subtree_min_line ≤ head_line` (backward attachment) → REVIEW-REQUIRED (UD-parser subtree fan-out artifact, per Alma 24:26 line-map-FP precedent codified 2026-05-12). **PUNCT-exclusion qualifier:** when computing `child_subtree_min_line`, PUNCT tokens MUST be excluded — UD parsers attach the comma at head-line-end to the relative's verb as `punct`, which would falsely flag legitimate cross-line restrictives as "backward attachment." Use `min(line for tok in subtree(child) if tok.upos != "PUNCT")`. Codified post-Alma 31:22 false-suppression discovery 2026-05-12 (24 corpus cases recovered by the qualifier).
12. Comparative-correlative `so/such X as Y` patterns where the parser mis-tags the comparative `advcl` as `acl:relcl` → REVIEW-REQUIRED (mark lemma `as` with the head clause containing `so` or `such` indicates comparative, not relative)
13. BOFM-R19 NOUN-head obligatory-reference closed-list merge yields to: J1 coordinate-parallel relatives sharing one head at N≥2 — when the head has N≥2 acl:relcl children and the merge target is the 2nd-or-later coordinate relative, route per J1 §3.5 Tier 5 (the 2nd+ relative does NOT auto-merge; instead each coordinate relative member stands on its own line at N≥3, or N=2 adjudication applies)

**Precedence.** §3.5 Tier 5. Yields to BOFM-R1/BOFM-R16 (AICTP), BOFM-R17 (complement integrity), BOFM-R26 (predicate complement), BOFM-R7 (purpose + modal), BOFM-R18 (fixed idiom), BOFM-R27 (insomuch-that). Per §3.5.1 "that"-cluster sub-hierarchy, BOFM-R19 is the residual-relative branch — the most-specific-first detection order routes BOFM-R1/BOFM-R16, BOFM-R26, BOFM-R17, BOFM-R27, and BOFM-R7 ahead of BOFM-R19. BOFM-R19 fires only on `acl:relcl` (and non-complement `acl`) attachments after all complement / formulaic / purposive readings have been excluded.

**Precedence against m45 (participial asides; atu-method m80, 2026-12-01).** The `acl` in this rule's signature means a non-complement *that*-clause. A participial `acl`, with no relative word and no *that*, is not a relative clause, and the PROPN merge does not reach it. Example: Mosiah 24:3 "Laman, being called after the name of his father", where *called* is parsed `acl` on *Laman*. Such a participial is decided by the guard (framework §2.1) and, once m45 is in the framework and its detector is built, by m45. The merge does not override m45, and m45 does not override the merge: the two cover different constructions. Mosiah 24:3 stays whole under m45 too, by its condition (ii): *Laman* is a predicate nominal ("the name … was Laman"). The validator already reads only `acl:relcl`/`relcl` (a47), so nothing it reports changes.

**Examples.**

*The struck examples below are superseded (PRON/DET split, readers-bofm a48) or retired (PROPN merge, atu-nlp-wiki w67 (a)) and kept as history.*

- ~~*Compliant (cataphoric SPLIT, PRON head):* "I say unto you / that the good shepherd doth call you" — *that*-clause advances new image and new action under a generic forward-pointing head~~
- ~~*Compliant (cataphoric SPLIT, DET head):* "those / which shall keep my commandments" — *those* is a generic forward-pointer; relative introduces qualifying predication~~
- ~~*Compliant (anaphoric MERGE, PROPN head):* "the brass plates which Lehi obtained" — *Lehi* is a named referent; relative is backward-pointing characterization~~
- *Compliant (anaphoric MERGE, established discourse):* "The Spirit hath not said unto me that this should be the case" — *this* and *the case* both point back; merge
- *Compliant (predicative-identifier MERGE, NOUN head sub-rule):* "commandment which is the word of God" — *which is + classifier-NP* names/classifies the head without advancing new action
- ~~*Non-compliant (BOFM-R19 violation — cataphoric not split):* "I say unto you that the good shepherd doth call you" (one line — generic frame not separated from new image)~~
- ~~*Non-compliant (BOFM-R19 violation — anaphoric improperly split):* "Adam / which was the first man" (PROPN head; anaphoric relative wrongly broken from named referent)~~
- *Excluded by BOFM-R17 (complement integrity wins):* "He caused that his servants should stand forth" — *that*-clause is the `ccomp` of the causative VERB *cause*; BOFM-R17 governs the merge, BOFM-R19 does not fire
- *Excluded by BOFM-R26:* "if it were possible that our first parents..." — matrix is ADJ *possible* in BOFM-R26's `RULE_26_HEAD_LEMMAS`; BOFM-R26 governs the merge
- *Routed to REVIEW (NOUN head, ambiguous):* "records which were engraven upon the plates of brass" — anaphoricity depends on whether *plates of brass* was established earlier in the passage; mechanical resolution not authorized
- *Routed to REVIEW (NOUN head, formerly obligatory-reference MERGE in pre-v2):* "the things which he had seen" → NOUN head; under pre-v2 lemma-driven sub-routing this merged via the (now-retired) obligatory-reference-noun-heads closed-list; under v2 it routes to REVIEW pending discourse-context judgment
- *Excluded by Exclusion #9 (comparative):* "so great and marvelous things / as we both saw and heard Jesus speak" — UD-mistagged as acl:relcl; the *so X as Y* surface signature flags this as comparative `advcl` → REVIEW

**Implementation.**

- Validator: [`5-machinery/validators/colometry/validate_rule_19_ud.py`](../../../../readers-bofm/5-machinery/validators/colometry/validate_rule_19_ud.py)
- Applier (anaphoric MERGE branch): [`5-machinery/validators/apply_rule_19_ud_merge.py`](../../../../readers-bofm/5-machinery/validators/apply_rule_19_ud_merge.py)
- Closed-list definitions: `ANAPHORIC_UPOS`, `CATAPHORIC_UPOS` in validator source
- Applier filters: adjacency gap = 1, merged-line length ≤ 130 characters (Jarom-1:8-style catastrophe guard)
- Audit trail: `readers-bofm/private/audit-trail/R19.md` (to be populated during BoFM canon migration)
- Scholarship: [`atu-method/2-evidence/scholarship/bofm/R19.md`](atu-method/2-evidence/scholarship/bofm/R19.md)

<!-- ===== BOFM-R20 ===== -->
### BOFM-R20: No-Anchor Rule

**Status:** Active
**Category:** B (Editorial, judgment-required) — violation diagnosis is mechanical; remediation (MERGE_FORWARD vs. restructure) requires per-case judgment
**Decidability:** UD-pattern
**Layer:** 3

**Force:** a weight (atu-nlp-wiki w67 (a), Stan 2026-12-03): an anchorless line is penalized, not barred. The MUSTs below read at that force.

**Rule.** Every v2-mine line MUST carry at least one thought-marking anchor. An anchor is one of: a finite `VERB`, an infinitival `VERB`, a `VERB` participle functioning predicatively on the line, or a substantive head independently predicated on the line via an attached `cop` or own predicate. A line containing zero anchors MUST be remediated by merging forward with the next line, unless the line satisfies one of the four exemptions in §Exemptions below. Bare noun-phrases that continue a prior line's predicate as object continuations or appositional extensions do NOT count as anchors regardless of their nominal content.

**UD signature.**
```yaml
trigger:
  line: { anchor_count: 0 }
  excludes:
    - { exemption: single_line_verse }
    - { exemption: speech_intro_prefix }
    - { exemption: standalone_sentence_connective }
    - { exemption: passes_structural_justification }  # any of J1-J5
action: MERGE_FORWARD  # default remediation
# When MERGE_FORWARD would violate another rule, or when the line's role
# requires restructure rather than merge, action is REVIEW.
```

**Closed lists** (machine-readable).
```yaml
# The validator (validate_rule_20_ud.py) encodes anchor-kind and exemption
# logic as inline UPOS / deprel checks; the ANCHOR_KINDS and NON_ANCHOR_NOMINALS
# conceptual taxonomies are documented only (not Python constants).
#
# Operational anchor predicates implemented in the validator:
#   - VERB or AUX present on the line (the conservative anchor check)
#   - NOUN/ADJ/PROPN/PRON with a `cop` dependent on the line (independently
#     predicated substantive)
#
# Operational non-anchor patterns are caught by ABSENCE of those signals plus
# the leading-UPOS structural-justification filter below.
#
# Implemented exemption constants:

CONNECTIVE_LEMMAS:
  # Standalone discourse connectives that legitimately occupy their own line
  # in BoFM register. Exempted when the connective is the SOLE non-PUNCT
  # token on the line (single-lemma line check).
  - wherefore
  - therefore
  - nevertheless
  - notwithstanding
  - now
  - yea
  - behold
  - verily
  - thus
  - hence
  - howbeit
  - whereupon
  - wherewith

STRUCTURALLY_JUSTIFIED_LEADING_UPOS:
  # If the line's first non-PUNCT token has one of these UPOS values, the
  # line passes a structural-justification exemption (J1 series member,
  # J4 connective fragment, J3 vocative "O", J5 PP adjunct, etc.).
  - CCONJ      # J1 parallel-series member
  - ADV        # J4 connective / "yea" / "even" / fronted adverbial fragment
  - INTJ       # J4 exclamation / vocative "O" / "Wo"
  - SCONJ      # clause fragment (because/that/if as series member)
  - ADP        # J5 PP adjunct
  - DET        # appositive NP or J1 list object ("all the people of X")
  - PART       # negative particle "not" in series

PREDICATIVE_PART_DEPRELS:
  # UD deprels that signal a participle is in predicate position
  - csubj
  - advcl
  - xcomp
  - acl
  - ccomp
  - root
  - parataxis
```

The `CONNECTIVE_LEMMAS` list captures discourse connectives that legitimately occupy their own line in BoFM register as scene-setters when alone on the line. Membership is constrained to corpus-attested cases.

**Scope.** Every v2-mine line is in scope. The rule operates after all generative split-triggers (Tier 5) and merge-overrides (Tier 4) have settled — it is a floor-check that catches lines produced by the upstream pipeline (or by hand-editing) that lack predicative content. The rule does NOT govern line content beyond anchor presence; lines with one or more anchors are not further constrained by BOFM-R20.

**Exclusions (closed list — each cites dominating rule or framework justification).**

1. **Single-line verses** — verses whose v2-mine representation is exactly one line are atomic by definition and pass BOFM-R20 regardless of internal anchor count. → out of scope
2. **Speech-intro prefixes** — short colon-terminated or paratactically-introducing speech tags (e.g., bare *saying:*, *and he said:*) — the speech-act announcement IS the predication, even when the surface anchor is elided → J3
3. **Standalone sentence connectives** — discourse connectives from `CONNECTIVE_LEMMAS` legitimately occupy their own line as scene-setting beats → J3 / J5
4. **Lines passing any structural justification** — lines without a verbal anchor that nevertheless pass one of the five structural justifications via formal-structural recoverability (parallel-series member with elided shared predicate, portrait-accumulation stack-member, classical comma, substantive adjunct as own focus) → J1 / J2 / J3 / J4 / J5

**Precedence.** §3.5 Tier 8. Floor-check that fires after all Tier 1-7 rules have settled. Yields to every upstream tier when an upstream rule's output places a no-anchor line on the page — BOFM-R20 then either remediates by MERGE_FORWARD or routes to REVIEW when remediation would violate an upstream rule.

**Examples.**

- *Compliant (finite VERB anchor):* "And he did minister unto them" — anchor: finite `VERB` *minister* with `nsubj` *he*
- *Compliant (predicative participle anchor):* "I, Nephi, having been born of goodly parents" — anchor: predicative participle *born* (the participial-absolute predication; BOFM-R21 territory)
- *Compliant (substantive-with-cop anchor):* "the records were of great worth" — anchor: NP *the records* + attached `cop` *were*
- *Compliant (exemption — single-line verse):* a verse rendered as exactly one v2-mine line, even if it contains no surface VERB → out of scope per Exemption 1
- *Compliant (exemption — standalone connective):* "Wherefore" on its own line introducing a new discourse beat → Exemption 3 (J3 / J5)
- *Compliant (exemption — J1 series member):* "and the brass plates," as a member of a parallel object series under an elided shared predicate → Exemption 4 (J1 compound-list)
- *Non-compliant (zero anchors, no exemption applies):* "and also her mistress, the queen, and the king," as a standalone line — three bare NPs in object-continuation of a prior line's verb; no anchor; no exemption fires → MERGE_FORWARD with the next line OR restructure per editorial review
- *Non-compliant (zero anchors, mid-stream):* a bare prepositional phrase line like "in the wilderness" not functioning as a J5 substantive adjunct on its own focus → MERGE_FORWARD with its matrix line

**Implementation.**

- Validator: [`5-machinery/validators/syntax/validate_rule_20_ud.py`](../../../../readers-bofm/5-machinery/validators/syntax/validate_rule_20_ud.py)
- Applier: not implemented (remediation is per-case editorial — BOFM-R20 violations route to MERGE_FORWARD candidate or REVIEW; no auto-applier)
- Closed-list definitions: `CONNECTIVE_LEMMAS`, `STRUCTURALLY_JUSTIFIED_LEADING_UPOS`, `PREDICATIVE_PART_DEPRELS` in validator source. Anchor-kind taxonomy is documented in the validator docstring but not encoded as a runtime constant; operational anchor check is inline VERB/AUX/cop predicate.
- Audit trail: `readers-bofm/private/audit-trail/R20.md` (to be populated during BoFM canon migration)
- Scholarship: [`atu-method/2-evidence/scholarship/bofm/R20.md`](atu-method/2-evidence/scholarship/bofm/R20.md)

<!-- ===== BOFM-R21 ===== -->
### BOFM-R21: Participial Absolute Integrity

**Status:** Active
**Category:** A (Mechanical, mandatory)
**Decidability:** UD-pattern
**Layer:** 3

**Force** (atu-nlp-wiki w66 (2), Stan 2026-12-03: *"we'll go w/your recs"*; w67 (a)): the participial absolute is one cross-corpus rule, a **clause seam (S-a) with a split-leaning weight** (Scheppers-2011; Marschall-2024 p.162; Nässelqvist). The own-line MUST (readers-bofm a40) gives way to it, and the rule as a whole is a weight (w67 (a)), so its "MUST NOT be split internally" reads as a join weight. Inside the absolute the framework guard still governs: a break may not strand its subject (m105) or cut the participle from a complement it requires (framework §2 step 2 (a); w66 (6), w71 (b)); where this entry and the guard differ, the guard governs. The MUSTs below are kept as history.

**Rule.** A participial absolute — a subject-bearing participial clause of the form *"X having Y-ed"* or *"X being Y"* — ~~MUST occupy its own v2-mine line, distinct from its matrix predication~~ *(retired as a MUST, w66 (2))*. The participial absolute is identified by the UD pattern of an `nsubj`-bearing non-finite VERB (participial form, no finite `aux`) attached as an adjunct (`advcl`, `acl`, or `parataxis`) to a matrix clause. The matrix's own subject and finite predication MUST appear on the following line. The participial absolute MUST NOT be split internally; subject, participle, and any complement of the participial remain on the one shared line.

**UD signature.**
```yaml
trigger:
  relation: [advcl, acl, parataxis]
  head:
    upos: VERB
    feats: { VerbForm: [Part, Ger] }     # participial / gerundive form
    has_finite_aux: false                 # no finite auxiliary in the participial clause
  required_dependent:
    relation: nsubj
    upos: [PROPN, PRON, NOUN]            # subject of the participial — what makes it absolute
  matrix:
    has_distinct_nsubj: true              # matrix carries its own subject (or co-referent restart)
action: STAND_OWN_LINE
```

*Note on action code.* The standard `§Action-Codes` table in [`atu-method/docs/rule-template.md`](atu-method/docs/rule-template.md) does not include a code for "the matched span MUST occupy its own line, with breaks both before and after the span." `STAND_OWN_LINE` is the proposed extension for this operational effect; it covers BOFM-R21 and parallels the conceptually similar effect of `STACK_LIST_MEMBERS` (each member earns its own line) but for a single-span case rather than a series. Per §Action-Codes, new codes require a meta-template change — flagged for migration-batch ratification. Pending ratification, implementers may treat the action as the conjunction of `SPLIT_BEFORE_SUBJECT` (before the participial's own subject) and `SPLIT_BEFORE_SUBJECT` (before the matrix's resumptive subject) — but the unified `STAND_OWN_LINE` code is preferred for operational clarity.

**Diagnostic — paraphrase test.** The participial clause MUST pass the finite-paraphrase test: rewriting *"X having Y-ed"* → *"X had Y-ed"* (or *"X being Y"* → *"X was Y"*) MUST yield a complete sentence that can stand alone. A failed paraphrase indicates the construction is not an absolute and routes elsewhere (see Exclusions).

**Scope.** Subject-bearing participial clauses functioning as absolute adjuncts to a matrix predication. The participial's subject is morphologically present in the text (named NP, PROPN, or non-elided PRON). The matrix clause has its own subject (or a restart of the participial's subject) and its own finite verb.

**Exclusions (closed list — each cites dominating rule).**

1. Bare participial without its own subject (subject-inheriting from matrix) — out of scope; routes to M3 (bare-governor indivisibility, framework §1.5 M3) including M3's bare-trailing-participial extension. *(M3 was retired 2026-06-06; until a successor is ratified, such a participial is decided by the guard, framework §2.1, and — for a descriptive aside on a noun — by atu-method m45, under audit.)*
2. Bare participial-heading frames awaiting clausal complement (*"telling them / that there could be no atonement..."*) — out of scope; routes to M3 (bare-governor indivisibility) until the complement is resolved. *(M3 was retired 2026-06-06; until a successor is ratified, such a participial is decided by the guard, framework §2.1, and — for a descriptive aside on a noun — by atu-method m45, under audit.)*
3. Vocative attached to or interleaved with the participial absolute (*"O Lord, thou having..."* shape) — BOFM-R15 wins on the vocative's own-line mandate; the participial absolute remains own-line per BOFM-R21, with BOFM-R15 governing the vocative's boundary.
4. Participial absolute whose subject is the divine title in a stack-split INTRODUCING context — BOFM-R22 governs the stack treatment of the divine-title head; BOFM-R21 still places the participial absolute on its own line, but BOFM-R22's STACK SPLIT for the appositive operates on the head NP before BOFM-R21's own-line treatment of the whole absolute.
5. Date-colophon participials embedded in a date-colophon formula (*"in the Nth year of the reign of the judges, the X having Y-ed..."*) — BOFM-R23 (date colophon integrity) wins on the formula's KEEP_WHOLE mandate; BOFM-R21's own-line treatment yields within the colophon's protected span.

**Precedence.** §3.5 Tier 5. Yields to BOFM-R15 (vocative environment), BOFM-R23 (date-colophon integrity). Wins over M3 (M3 covers BARE participials only; subject-bearing participials are BOFM-R21's territory by SCOPE distinction, not by tier ordering — the two rules partition the participial space rather than collide). Coexists with BOFM-R17 / BOFM-R26 / BOFM-R19 / BOFM-R7 / BOFM-R27 on the matrix clause's separate operational treatment (BOFM-R21 governs the absolute; the matrix's own complement / purpose / relative / consecutive analysis proceeds independently on the matrix line).

**Examples.**

- *Compliant (own line, participial absolute):* "I, Nephi, having been born of goodly parents, / therefore I was taught somewhat in all the learning of my father" (1 Ne 1:1) — "I, Nephi, had been born of goodly parents" passes the finite-paraphrase test.
- *Compliant (own line, participial absolute with matrix-restart):* "And yet, I being over-zealous to inherit the land of our fathers, / collected as many as were desirous to go up to possess the land" (Mos 9:3) — "I was over-zealous to inherit the land of our fathers" passes the finite-paraphrase test; matrix verb *collected* takes the participial's subject as restart.
- *Non-compliant (BOFM-R21 violation — participial absolute merged with matrix):* "I, Nephi, having been born of goodly parents was taught somewhat in all the learning of my father" (one line) — the participial absolute is grammatically independent and MUST be set off.
- *Non-compliant (BOFM-R21 violation — participial absolute split internally):* "I, Nephi, / having been born of goodly parents, / therefore I was taught..." — the subject and its participle MUST stay on the one absolute line.
- *Excluded by M3 (bare participial — no own subject):* "telling them / that there could be no atonement..." — *telling* has no morphological subject in its clause; M3 governs.
- *Excluded by BOFM-R15 (vocative environment):* "O Lord, thou having delivered me..." — vocative *"O Lord"* takes its own line per BOFM-R15; BOFM-R21 places the *"thou having delivered me"* absolute on its own following line.

**Implementation.**

- Validator: (not yet implemented — Category A but applier deferred; filename follows the validate_rule_{id}_ud.py / apply_rule_{id}_ud.py convention)
- Applier: (not yet implemented — Category A but applier deferred; filename follows the validate_rule_{id}_ud.py / apply_rule_{id}_ud.py convention)
- Closed-list definitions: none — BOFM-R21 fires on UD-feature pattern, not on a lexical closed list
- Audit trail: `readers-bofm/private/audit-trail/R21.md` (to be populated during BoFM canon migration)
- Scholarship: [`atu-method/2-evidence/scholarship/bofm/R21.md`](atu-method/2-evidence/scholarship/bofm/R21.md)

<!-- ===== BOFM-R22 ===== -->
### BOFM-R22: Divine Title Appositives

**Status:** Retired as written 2026-12-03 (atu-nlp-wiki w67 (a), Stan: *"w67 - a"*). It has no held source, its signature requires an anchor and no anchor at once, and its "first instance governs" exclusions swallow the anchor test (canon audit). The entry below is kept as history; no rule replaces it until one is ruled.
**Category:** B (Editorial, judgment-required) — for INTRODUCING detection. Once a case is classified INTRODUCING via a formal anchor (closed-list), the stack-split action is mechanical.
**Decidability:** UD-pattern + Discourse-context-needed
**Layer:** 3

**Rule.** A divine-title appositive — an appositional NP whose head lemma is in `DIVINE_TITLE_HEADS` and which appears as `appos` to a divine-name referent — MUST be split onto its own line (STACK SPLIT) when the construction is INTRODUCING, and MUST remain merged with its referent on one line (REFERENCING default) otherwise. A construction is INTRODUCING when AT LEAST ONE of the three closed-list formal anchors (§Formal-Anchors-R22) is present. When BOFM-R22 and BOFM-R15 (Vocative Indivisibility) both fire on the same span — i.e., the divine-title appositive sits inside a vocative environment — BOFM-R15 wins and the appositive MUST merge into the vocative as one indivisible address unit. Within a single unified rhetorical passage, repeated invocations of the same divine-title appositive MUST receive uniform treatment; oscillation between STACK and MERGE within one passage is forbidden.

**UD signature.**
```yaml
trigger_introducing:
  relation: appos
  head: { upos: PROPN, lemma_in: DIVINE_NAME_REFERENTS }
  dependent: { upos: [NOUN, PROPN], lemma_in: DIVINE_TITLE_HEADS }
  formal_anchor: { any_of: FORMAL_ANCHORS_R22 }
  vocative_environment: false
action: STACK_LIST_MEMBERS

trigger_referencing:
  relation: appos
  head: { upos: PROPN, lemma_in: DIVINE_NAME_REFERENTS }
  dependent: { upos: [NOUN, PROPN], lemma_in: DIVINE_TITLE_HEADS }
  formal_anchor: { any_of: FORMAL_ANCHORS_R22 }
  vocative_environment: false
  match_condition: no_anchor_present
action: MERGE_HEAD_AND_DEPENDENT
```

**Closed lists** (machine-readable).
```yaml
DIVINE_NAME_REFERENTS:
  # Proper-name heads that may carry a divine-title appositive
  - Jesus
  - Christ
  - "Jesus Christ"
  - God
  - Lord
  - Father
  - Messiah
  - Redeemer
  - Savior

DIVINE_TITLE_HEADS:
  # Head lemmas of the appositional NP recognized as divine titles
  - Son          # "Son of God", "Son of the living God", "Son of Righteousness"
  - Father       # "Eternal Father", "Heavenly Father"
  - Lamb         # "Lamb of God"
  - Holy         # "Holy One of Israel"
  - Almighty
  - Redeemer
  - Savior
  - Messiah
  - King         # "King of kings", "King of heaven"
  - Lord         # "Lord of hosts", "Lord God Omnipotent"
  - Christ
  - Creator
  - Maker

FORMAL_ANCHORS_R22:
  # The three closed-list formal anchors that trigger INTRODUCING classification.
  # AT LEAST ONE must be present in the surrounding context for STACK SPLIT to fire.

  formal_naming_formula:
    # Surface patterns introducing a name + title pairing as an act of naming
    patterns:
      - "his name shall be called <X>, <title>"
      - "they shall call his name <X>, <title>"
      - "his name shall be <X>, <title>"
      - "thou shalt call his name <X>, <title>"
      - "and he shall be called <X>, <title>"

  first_occurrence_context:
    # The named-plus-titled identity is being revealed for the first time in the
    # current pericope/discourse window. Discourse-context-needed; validator emits
    # REVIEW unless a first-occurrence anchor token is co-present (e.g., a verb
    # of revelation/showing/manifesting in the matrix).
    revelation_verbs:
      - show
      - reveal
      - manifest
      - make known
      - declare unto
      - prophesy of

  prophetic_proclamation_frame:
    # Surrounding frame establishes prophetic / revelatory authority
    speech_tags:
      - "Thus saith the Lord"
      - "Behold, I say unto you"
      - "the word of the Lord came"
      - "I beheld"             # vision-frame
      - "the angel said unto"  # angelic-announcement frame
      - "an angel of the Lord"
```

**Formal-anchor test.** A divine-title appositive is INTRODUCING (STACK SPLIT) WHEN at least one anchor from `FORMAL_ANCHORS_R22` is present in the same predication or in the immediately governing speech-tag/frame. Absent any anchor, the construction is REFERENCING and MERGE is the default. The formal_naming_formula anchor and the prophetic_proclamation_frame anchor are surface-detectable; the first_occurrence_context anchor requires discourse tracking and the validator emits REVIEW-REQUIRED when no surface anchor is present but the case may be first-occurrence.

**Vocative-environment filter.** Before applying the INTRODUCING vs REFERENCING test, check whether the divine-title appositive sits in a vocative environment (the head of the appositional construction is itself the head of a UD `vocative`-tagged span, OR the surrounding predication satisfies BOFM-R15's true-vocative test). If yes, BOFM-R22 MUST NOT fire — BOFM-R15 wins and the appositive remains within the vocative as one indivisible address unit.

**Scope.** Applies to appositional NPs (UD `appos` relation) whose head is a divine-name referent in `DIVINE_NAME_REFERENTS` and whose appositional dependent has a head lemma in `DIVINE_TITLE_HEADS`. Both narrative third-person uses (*"his name shall be Jesus Christ, the Son of God"*) and possessive-framed uses (*"Christ, the Holy One of Israel"*) are in scope. Single-token name-with-title compounds without an `appos` relation (e.g., *"Lord God Omnipotent"* as one unitary title) fall outside BOFM-R22 — they are governed by BOFM-R18 (fixed-idiom integrity) when the compound is lexicalized.

**Exclusions (closed list — each cites dominating rule).**

1. Divine-title appositive within a vocative environment (head of `appos` is also head of a `vocative`-tagged span, OR matrix predication satisfies BOFM-R15's true-vocative test) → BOFM-R15 (vocative indivisibility wins; appositive merges into vocative as one unit).
2. Single-token compound title without `appos` relation (e.g., *"Lord God Omnipotent"*, *"Lord of Sabaoth"* parsed as one lexicalized NP) → BOFM-R18 (fixed-idiom integrity).
3. AICTP-frame-internal appositive (the appositional span occurs inside the AICTP token sequence) → BOFM-R1 (AICTP integrity — the token sequence stays whole).
4. Date-colophon-frame-internal appositive (rare; the appositive occurs inside a date-colophon span) → BOFM-R23 (date colophon integrity).
5. Same-passage repeated invocation already settled as MERGE earlier in the passage → boundary-case discipline (uniform treatment within one rhetorical beat; the first instance's classification governs subsequent instances in the same passage).
6. Same-passage repeated invocation already settled as STACK earlier in the passage → boundary-case discipline (uniform treatment; first instance governs).

**Precedence.** §3.5 Tier 5. Yields to BOFM-R15 in vocative environment. Yields to BOFM-R1/BOFM-R18/BOFM-R23 when the appositive falls inside a Tier-2 lexicalized closed-list span. Does NOT engage the §1.9 N=2 Adjudication Principle — appositional constructions are explicitly excluded from §1.9 (the synonymy test would mechanically fire "merge" on every appositive, which is the inverse of the rule's INTRODUCING/REFERENCING discrimination).

**Examples.**

- *Compliant (STACK — formal naming formula anchor):* "his name shall be Jesus Christ, / the Son of God" (2 Ne 25:19)
- *Compliant (STACK — prophetic proclamation frame anchor):* (a first-occurrence revelatory frame where the title appositive earns its own line)
- *Compliant (MERGE — REFERENCING default, no anchor):* "I am a disciple of Jesus Christ, the Son of God" (3 Ne 5:13)
- *Non-compliant (STACK split fired without any formal anchor):* "I am a disciple of Jesus Christ, / the Son of God" (REFERENCING context; the stack split is wrong because no anchor licenses it)
- *Non-compliant (MERGE retained despite formal naming formula anchor):* "his name shall be Jesus Christ, the Son of God" (the formal naming formula licenses STACK; merging is the violation)
- *Excluded by BOFM-R15 (vocative environment):* "O God, the Eternal Father," (Moroni 4:3, 5:2 sacrament prayers; appositive merges into vocative as one indivisible address unit)
- *Excluded by BOFM-R18 (fixed idiom):* "Lord God Omnipotent" (single lexicalized compound, no `appos` relation)
- *Excluded by uniform-treatment discipline:* a second invocation of *"Jesus Christ, the Son of God"* within the same rhetorical passage that opened with the MERGE-treatment must MERGE; the boundary case forbids oscillation within one passage.

**Implementation.**

- Validator: (not yet implemented — Category B; filename follows the validate_rule_{id}_ud.py convention)
- Applier: (not yet implemented — Category B; filename follows the validate_rule_{id}_ud.py convention)
- Closed-list definitions: §Divine-Title-Closed-Lists-R22 (in BoFM canon, supplementary section — to be created during validator implementation)
- Audit trail: `readers-bofm/private/audit-trail/R22.md` (to be populated during BoFM canon migration)
- Scholarship: [`atu-method/2-evidence/scholarship/bofm/R22.md`](atu-method/2-evidence/scholarship/bofm/R22.md)

<!-- ===== BOFM-R23 ===== -->
### BOFM-R23: Date Colophon Integrity

**Status:** Active
**Category:** A (Mechanical, mandatory)
**Decidability:** Surface-pattern
**Layer:** 3

**Force:** a weight (atu-nlp-wiki w67 (a), Stan 2026-12-03): a pull to keep the date formula together, not a bar. The MUSTs and "regardless of resulting line length" below read at that force.

**Rule.** A token sequence matching any member of the closed list §Date-Colophons-R23 MUST be kept whole on a single v2-mine line. No line break MAY occur internal to a matched date-colophon span, regardless of resulting line length. When the matched span occupies its own line as a fronted or trailing temporal adjunct of an adjacent matrix predication, that own-line treatment is licensed by J5 (substantive adjunct as own focus) and does not affect BOFM-R23's internal-indivisibility mandate.

**UD signature.**
~~~yaml
trigger:
  surface_pattern: DATE_COLOPHONS_R23
  match: contiguous_token_sequence
  anchor: { form_lower: "in", followed_by: { form_lower: "the", within: 1 } }
  spine: { ordinal_or_number_word_within: 4, then: { form_lower: "year" } }
action: KEEP_WHOLE
~~~

**Closed lists** (machine-readable).
~~~yaml
DATE_COLOPHONS_R23:
  - "in the <ordinal> year of the reign of the judges"
  - "in the <ordinal> year of the reign of king <name>"
  - "in the <ordinal> year since Lehi left Jerusalem"
ORDINAL_FORMS_R23:
  - first
  - second
  - third
  - fourth
  - fifth
  - sixth
  - seventh
  - eighth
  - ninth
  - tenth
  - eleventh
  - twelfth
  - thirteenth
  - fourteenth
  - fifteenth
  - sixteenth
  - seventeenth
  - eighteenth
  - nineteenth
  - twentieth
  - twenty
  - thirtieth
  - thirty
  - fortieth
  - forty
  - fiftieth
  - fifty
  - sixtieth
  - sixty
  - seventieth
  - seventy
  - eightieth
  - eighty
  - ninetieth
  - ninety
  - hundredth
  - hundred
NUMBER_WORDS_R23:
  - one
  - two
  - three
  - four
  - five
  - six
  - seven
  - eight
  - nine
  - ten
  - eleven
  - twelve
  - thirteen
  - fourteen
  - fifteen
  - sixteen
  - seventeen
  - eighteen
  - nineteen
  - twenty
  - thirty
  - forty
  - fifty
  - sixty
  - seventy
  - eighty
  - ninety
  - hundred
COMPOUND_ORDINAL_PATTERN:
  - "<number-word> and <ordinal>"   # e.g., "forty and second"
~~~

The closed list admits compound-ordinal variants of the form *"<number-word> and <ordinal>"* (e.g., *"forty and second year"*, *"twenty and seventh year"*). The detector spine — *in the [number-word and] <ordinal> year* — anchors all variants.

**Scope.** Multi-word date-colophon formulas in the BoFM register that timestamp narrative events. Operational boundary: the matched span begins at the anchor token *in* and ends at the formula's final token (*judges*, *king <name>*, or the token following *since*). Span-internal token order is fixed; no inflectional, ellipsis, or word-order variants are recognized as members. BOFM-R23 governs the formula's internal indivisibility only; the formula's external boundary (whether it earns its own line as a fronted/trailing temporal PP) is governed by J5.

**Exclusions (closed list — each cites dominating rule).**

1. Non-date temporal PPs (*"in those days"*, *"in the days of"*, *"at that time"*) — not date-colophon formulas; governed by general PP break legality (Layer 1) and J5 at the line-boundary level.
2. Bare *"the Nth year"* anaphoric references without the *in the* anchor and without the *of the reign* / *since* continuation — surface-pattern does not match; outside BOFM-R23's closed list.
3. AICTP formula's leftward token span (*And it came to pass*) when adjacent to a date-colophon → BOFM-R1 (governs the AICTP span; BOFM-R23 governs the date-colophon span; the two formulas coexist on the same line under their respective KEEP_WHOLE mandates, separated by the trailing-*that* per BOFM-R16).
4. *it is expedient that* and other fixed idioms when adjacent to a date-colophon → BOFM-R18 (governs the idiom span; BOFM-R23 governs the date-colophon span; coexist on the same line).
5. Own-line placement of the date-colophon as a fronted temporal adjunct (e.g., *"in the forty and second year of the reign of the judges, / they came down..."*) → J5 (substantive adjunct as own focus; BOFM-R23's internal-indivisibility mandate is preserved, the J5 own-line treatment applies at the formula's external boundary).

**Precedence.** §3.5 Tier 2. Indivisibility tier; wins over all subtractive vetoes and merge-overrides at the formula-internal level. Coexists with BOFM-R1, BOFM-R15, BOFM-R16, BOFM-R18 in Tier 2 (each governs a distinct closed-list span).

**Examples.**

- *Compliant:* "in the forty and second year of the reign of the judges" (formula whole on one line)
- *Compliant:* "in the seventh year of the reign of king Mosiah" (formula whole on one line)
- *Compliant:* "in the eighth year since Lehi left Jerusalem" (variant formula whole on one line)
- *Compliant (J5 own-line):* "And it came to pass / in the forty and ninth year of the reign of the judges, / there was continual peace established in the land" (BOFM-R1 governs AICTP span; BOFM-R23 keeps date-colophon whole; J5 earns it its own line)
- *Non-compliant:* "in the forty and second year / of the reign of the judges" (formula severed)
- *Non-compliant:* "in the seventh year of the reign / of king Mosiah" (formula severed)
- *Non-compliant:* "in the eighth year / since Lehi left Jerusalem" (variant formula severed)
- *Excluded by BOFM-R1:* "And it came to pass / in the forty and second year of the reign of the judges..." (left-boundary break is between BOFM-R1's span and BOFM-R23's span, not internal to either)
- *Excluded by J5:* the date-colophon as its own line (the own-line is a J5 license, not an BOFM-R23 violation; BOFM-R23 cares only about internal indivisibility)

**Implementation.**

- Validator (surface-pattern): [`5-machinery/validators/colometry/validate_rule_23_date_colophon.py`](../../../../readers-bofm/5-machinery/validators/colometry/validate_rule_23_date_colophon.py)
- Validator (UD-query): [`5-machinery/validators/colometry/validate_rule_23_ud.py`](../../../../readers-bofm/5-machinery/validators/colometry/validate_rule_23_ud.py)
- Applier: (none — surface-pattern keep-whole; corpus is hand-authored at this granularity, validators report violations)
- Closed-list definitions: §Date-Colophons-R23 (in BoFM canon, supplementary section)
- Audit trail: `readers-bofm/private/audit-trail/R23.md` (to be populated during BoFM canon migration)
- Scholarship: [`atu-method/2-evidence/scholarship/bofm/R23.md`](atu-method/2-evidence/scholarship/bofm/R23.md)

<!-- ===== BOFM-R26 ===== -->
### BOFM-R26: Adjective (or NOUN-as-Predicate) + "That" Complement Stays Together

**Status:** Active
**Category:** A (Mechanical, mandatory)
**Decidability:** UD-pattern
**Layer:** 3

**Force: a pointer.** This rule folds into [BOFM-R17](<#BOFM-R17: Complement Integrity>) (atu-nlp-wiki w67 (a), Stan 2026-12-03) and, like it, points to the framework guard: a break may not "separate an adjective from its complement" ([framework §2 step 2 (a)](../../atu-method/1-method/framework.md); atu-method m86). The bar stays a bar until the gold pilot tests it (atu-nlp-wiki w71 (b), Stan 2026-12-03). w67 removes only this canon's duplicate MUST; the bar's behavior is unchanged. The text below is the detector's description.

**Rule.** A predicate complement-taker's clausal *that*-complement MUST be on the same v2-mine line as its predicate head when the head lemma is in `RULE_26_HEAD_LEMMAS` (the unified ADJ + NOUN-as-predicate closed list). The ADJ-predicate sub-class fires when the head UPOS is `ADJ` and the lemma is in the unified set. The NOUN-as-predicate sub-class fires when the head UPOS is `NOUN`, the lemma is in the unified set (currently the single lemma *wisdom*), and the head bears a copular dependent (`cop`) plus an `acl` *that*-clause. When the LLM annotator tags the *that*-clause as `advcl` but the matrix head lemma is in `RULE_26_HEAD_LEMMAS`, the annotation MUST be overridden and treated as `ccomp` (ADJ branch) or `acl` (NOUN branch) for purposes of this rule.

BOFM-R26 routing is currently dispatched from inside `validate_rule_07_ud.py` via the `is_rule_26_class()` filter; matches are routed away from BOFM-R7 and resolve to MERGE. A dedicated BOFM-R26 detector entry-point is not yet split out.

**UD signature.**
```yaml
trigger_adj_predicate:
  relation: ccomp
  head: { upos: ADJ, lemma_in: RULE_26_HEAD_LEMMAS }
  mark: { lemma: that }
action: MERGE_HEAD_AND_DEPENDENT

trigger_noun_as_predicate:
  relation: acl
  head: { upos: NOUN, lemma_in: RULE_26_HEAD_LEMMAS }   # the wisdom-lemma case
  cop: { lemma_in: [be] }
  mark: { lemma: that }
action: MERGE_HEAD_AND_DEPENDENT
```

**Closed lists** (machine-readable).
```yaml
RULE_26_HEAD_LEMMAS:
  # Unified ADJ + NOUN-as-predicate set (validate_rule_07_ud.py — used by
  # is_rule_26_class filter). 10 lemmas total; the head's UPOS determines
  # which sub-class fires (ADJ → ccomp branch; NOUN with cop → acl branch).
  - expedient
  - needful
  - necessary
  - wisdom        # NOUN-as-predicate sub-class (audit Wave 6: factual ADJ-error correction)
  - possible
  - desirous
  - impossible
  - better
  - well
  - requisite
  # `meet` dropped 2026-05-10 Wave 6 audit: 0 BoFM matrix-predicate hits
  # (takes for-infinitive or appears as noun-modifier acl).
```

**Scope.** Predicate complement-taker frames of the form *it is X that Y* (and minor inversions, e.g., *X it is that Y*) where X is the head lemma. The rule governs the outer boundary between the predicate head and its *that*-clause. Internal structure of the *that*-clause is evaluated separately. Matrix VERB heads are out of scope (route to BOFM-R17). Matrix NOUN heads not in `RULE_26_HEAD_LEMMAS` are out of scope.

**Exclusions (closed list — each cites dominating rule).**

1. AICTP *that* — token sequence "And it came to pass that" → BOFM-R1 / BOFM-R16
2. Vocative on matrix line — vocative wins its own-line mandate → BOFM-R15
3. Compound subordinator *insomuch that* — mark is the compound, not simple *that* → BOFM-R27
4. Direct discourse (colon-terminated speech-tag introducing the *that*-clause as quotation onset) → J3
5. *for*-infinitive frame instead of finite *that*-complement (e.g., *it is meet for X to Y*) — not a BOFM-R26 trigger; out of scope
6. Head lemma `wisdom` (the NOUN-as-predicate case in `RULE_26_HEAD_LEMMAS`) used as noun-modifier rather than predicate (no `cop` dependent on the head) — out of scope; BOFM-R26 does not fire

**Precedence.** §3.5 Tier 3. Wins over BOFM-R7 (purpose) and BOFM-R17 (verb-complement) when the matrix head lemma is in `RULE_26_HEAD_LEMMAS` (ADJ branch or NOUN-with-`cop` branch). Yields to Tier 1 (Layer 1 mid-phrase prohibitions), Tier 2 (BOFM-R1 / BOFM-R16 AICTP, BOFM-R15 vocative, BOFM-R18 fixed idiom, BOFM-R23 date colophon), and J3 direct-discourse onset.

**Examples.**

- *Compliant (ADJ predicate, MERGE):* "if it were possible that our first parents..."
- *Compliant (ADJ predicate, MERGE):* "it is expedient that ye should know the things..."
- *Compliant (NOUN-as-predicate, MERGE):* "it is wisdom in God that these things should be shown unto you..."
- *Non-compliant (BOFM-R26 violation):* "if it were possible / that our first parents..." (matrix predicate severed from *that*-complement)
- *Excluded by BOFM-R7 (matrix VERB, out of BOFM-R26 scope):* "he went forth among the people / that he might preach the word of God" — matrix is VERB; BOFM-R7 governs
- *Excluded by BOFM-R17 (matrix VERB, out of BOFM-R26 scope):* "I say unto you that the time shall come" — matrix is VERB in BOFM-R17 governing class
- *Excluded by BOFM-R15 (vocative wins):* a vocative on the matrix line keeps the vocative on its own atomic-thought unit per BOFM-R15
- *Excluded (out of scope — for-infinitive frame):* *it is meet for X to Y* — non-finite *for*-infinitive, not a finite *that*-complement; BOFM-R26 does not fire

**Implementation.**

- Validator: [`5-machinery/validators/colometry/validate_rule_07_ud.py`](../../../../readers-bofm/5-machinery/validators/colometry/validate_rule_07_ud.py) (BOFM-R26 routing applied via `RULE_26_HEAD_LEMMAS` set + `is_rule_26_class` filter — Rule 7 detector routes R26-class matches away from BOFM-R7)
- Applier: shares BOFM-R7 applier pipeline; R26-class matches resolve to MERGE rather than SPLIT
- Closed-list definitions: in validator source (`RULE_26_HEAD_LEMMAS`)
- Audit trail: `readers-bofm/private/audit-trail/R26.md` (to be populated during BoFM canon migration)
- Scholarship: [`atu-method/2-evidence/scholarship/bofm/R26.md`](atu-method/2-evidence/scholarship/bofm/R26.md)

<!-- ===== BOFM-R27 ===== -->
### BOFM-R27: "Insomuch That" Binding

**Status:** Active (promoted from Proposed 2026-05-12; corpus-fit verified 96.5% clean categorization~~, well over §7.8 adoption threshold of 80%~~) *(the ≥80% adoption threshold is retired, atu-nlp-wiki w67 (a), Stan 2026-12-03)*
**Category:** ~~A (Mechanical, mandatory)~~
**Decidability:** UD-pattern
**Layer:** 3
**Force:** a split default; its three merge conditions (≤ 8 words, subject continuity, no camera shift) become weights, not an all-three gate (atu-nlp-wiki w67 (a), Stan 2026-12-03). The MUSTs below read at that force. *(readers-bofm a21 had listed this rule among trailing clauses that join by default; w67 (a) sets it as a split default. See §3.5 Tier 5.)*

**Rule.** A consecutive-result clause introduced by the compound subordinator *insomuch that* attaching as `advcl` to its matrix MUST be split from the matrix by default. The merge MAY be applied only when **all three** conditions hold: (1) the result clause is ≤ 8 non-PUNCT word tokens; (2) the result clause's subject is co-referential with the matrix subject (`nsubj` of advcl equals `nsubj` of matrix, or the result-clause subject is elided and co-referential); and (3) no camera-angle shift occurs across the boundary (single-image diagnostic passes). When any condition fails, the break MUST be inserted before the *insomuch that* mark.

**UD signature.**
```yaml
trigger:
  relation: advcl
  mark: <insomuch-that compound subordinator>     # detected by _is_insomuch_that() predicate; see Closed lists block
default_action: SPLIT_BEFORE_MARK
merge_action: MERGE_HEAD_AND_DEPENDENT  # gated by all three conditions
merge_conditions:
  - word_count: { subtree: result_clause, exclude_punct: true, max: 8 }
  - subject_continuity: { nsubj_advcl: { equals_or_elided_coref: nsubj_matrix } }
  - camera_angle_shift: false
```

**Closed lists** (machine-readable).
```yaml
# The compound subordinator detection has no named Python constant — it's
# encoded as the predicate `_is_insomuch_that(sent, advcl_tok)` which checks
# three tokenization patterns inline:
#   Pattern A: single mark token with "insomuch" in lemma/form (MWE)
#   Pattern B: two mark tokens — one lemma=`insomuch`, one lemma=`that`
#   Pattern C: mark=`that` + fixed/advmod sibling lemma=`insomuch`

CO_REF_PRONOUNS:
  - he
  - she
  - they
  - it
  - i
  - we
  - his
  - her
  - their
  - its
  - my
  - our
  - him
  - them
  - us
  - me
  # archaic BofM second-person
  - ye
  - thee
  - thou
  - thy
  - thine

ELIDED_SUBJECT_VERBS:
  - did
  - was
  - were
  - had
  - could
  - might
  - would
  - shall
  - will
  - hath
  - doth
  - art
  - am
  - are
  - began
  - fell
  - came
  - went
  - cried
  - spake
  - led
  - brought
  - felt
  - smote
  - became

EXPLETIVE_THERE_VERBS:
  - was
  - were
  - is
  - are
  - arose
  - came
  - stood
  - dwelt
  - shall
  - never
  - had
  - hath
  - began
```

**Scope.** Compound subordinator *insomuch that* in `advcl` attachment to its matrix. Simple `mark=that` cases are outside BOFM-R27 territory (route to BOFM-R7, BOFM-R17, BOFM-R19, or BOFM-R26 per the §3.5.1 *that*-cluster precedence). The rule governs the OUTER boundary between the result clause and its matrix only; once that boundary is resolved, internal structure of the result clause is evaluated separately against J1–J5 (framework §1.4) — notably J5 (fronted substantive temporals/locatives/causals) and J1 (parallel series within the result) can license breaks INSIDE the merged unit.

**Exclusions (closed list — each cites dominating rule).**

1. Expletive-*there* + new-entity semantic subject (*there were many slain*, *there were thousands converted*) — condition 2 evaluated against the semantic subject (NP following *there were*); new-entity semantic subjects fail condition 2 → default SPLIT (per this rule's own expletive-*there* sub-clause)
2. Chained *insomuch that* clauses without coordinating conjunction — each subordinator introduces a fresh finite predication with its own degree-specification; default SPLIT each, applying the 3-condition merge test pairwise against the immediate antecedent (per this rule's own chained-*insomuch* sub-clause; canonical case Alma 24:2)
3. Result-clause internal structure firing J5 substantive adjunct or J1 parallel series — those breaks fire INSIDE the merged unit and are NOT excluded from BOFM-R27; BOFM-R27's outer-boundary verdict (merge) stands → framework `§1.4`
4. Layer 1 mid-phrase prohibition firing on the merge target (line-final CCONJ / DET / AUX / ADP after merge) → BOFM-R9 / BOFM-R10 / BOFM-R11 / BOFM-R12 / BOFM-R13a (Tier 1 always wins)
5. AICTP closed token sequence overlap → BOFM-R1 (Tier 2)

**Sub-clauses (operational).**

- **Expletive-*there* sub-clause.** When the result clause begins with expletive *there* + BE-verb (*there was*, *there were*, *there is*, *there are*, *there came*), condition 2 is evaluated against the **semantic subject** (the NP following the BE-verb), not the expletive. New-entity semantic subjects fail condition 2 → default SPLIT. Rare continuing-entity semantic subjects (*there was the same man as before*) MAY pass condition 2; in those cases condition 1 (word count) is typically decisive.

- **Chained *insomuch that* sub-clause.** When two or more *insomuch that* clauses chain asyndetically (no coordinating conjunction between them), default SPLIT each. The 3-condition merge test still applies pairwise — each *insomuch that* against its immediate antecedent, not against the top-level matrix. Camera angle typically shifts with each degree-intensification, so chained instances rarely pass all three conditions pairwise.

**Precedence.** §3.5 Tier 5. Wins over BOFM-R7 when the subordinator is the compound *insomuch that* (BOFM-R7's UD signature requires simple `mark=that`; the compound subordinator is its own mark, and the modal in *insomuch that + MODAL* belongs to consecutive-result semantics rather than purposive telic semantics). Yields to Tier 1 Layer 1 syntax vetoes (BOFM-R9, BOFM-R10, BOFM-R11, BOFM-R12, BOFM-R13a), Tier 2 indivisibility/formula (BOFM-R1, BOFM-R15, BOFM-R16, BOFM-R18, BOFM-R23), and Tier 0 input filters.

**Examples.**

- *Compliant (SPLIT — default):* "And he did minister unto them, / insomuch that his whole household were converted unto the Lord." (Alma 22:23) — result clause 9 words, new subject, camera shift
- *Compliant (SPLIT — chained insomuch):* "And their hatred became exceedingly sore against them, / even insomuch that they began to rebel against their king, / insomuch that they would not that he should be their king" (Alma 24:2) — three lines, each atomic
- *Compliant (MERGE — all three conditions hold):* "...insomuch that they were sore amazed" — result clause ≤8 words, subject elided and co-referential, no camera shift
- *Non-compliant (BOFM-R27 violation — default SPLIT not applied where conditions fail):* "And he did minister unto them insomuch that his whole household were converted unto the Lord" — matrix and consecutive-result frame collapsed despite condition 1 failure (9 words) and condition 2 failure (new subject)
- *Excluded by expletive-*there* sub-clause (default SPLIT):* "...insomuch that there were many slain" — condition 2 evaluated against semantic subject *many slain* (new entity) → fails
- *Excluded by BOFM-R7 yields-to:* none — when the compound mark is *insomuch that*, BOFM-R27 governs (BOFM-R7 yields, per §3.5 Tier 5)

**Implementation.**

- Validator (UD): [`5-machinery/validators/colometry/validate_rule_27_ud.py`](../../../../readers-bofm/5-machinery/validators/colometry/validate_rule_27_ud.py)
- Validator (regex precursor): [`5-machinery/validators/colometry/validate_rule_27_insomuch_that.py`](../../../../readers-bofm/5-machinery/validators/colometry/validate_rule_27_insomuch_that.py)
- Applier: [`5-machinery/validators/apply_rule_27_ud.py`](../../../../readers-bofm/5-machinery/validators/apply_rule_27_ud.py)
- Closed-list definitions: in validator source (`CO_REF_PRONOUNS`, `ELIDED_SUBJECT_VERBS`, `NEW_NP_STARTERS`, `EXPLETIVE_THERE_VERBS`)
- Audit trail: `readers-bofm/private/audit-trail/R27.md` (to be populated during BoFM canon migration)
- Scholarship: [`atu-method/2-evidence/scholarship/bofm/R27.md`](atu-method/2-evidence/scholarship/bofm/R27.md)

<!-- ===== BOFM-R28 ===== -->
### BOFM-R28: Speech-Act Announcement After Frame

**Status:** Active
**Category:** A (Mechanical, mandatory)
**Decidability:** UD-pattern
**Layer:** 3

**Force:** a heavy weight toward the split, not a bar (atu-nlp-wiki w67 (a), Stan 2026-12-03). The MUSTs below read at that force.

**Rule.** A speech verb's matrix predication (subject + finite speech verb + colon-introduced quote) MUST be split from a preceding scene-setting adverbial frame when (a) the speech verb's lemma is in `SPEECH_LEMMAS`, (b) the verb carries an `nsubj` dependent, and (c) the verb has an `advcl` sibling (or direct `advcl` dependent) whose mark lemma is in `FRAME_MARK_LEMMAS`. The break MUST be inserted before the leftmost non-PUNCT token of the speech-clause subtree that follows the rightmost advcl-subtree token on the line; any trailing frame-closing comma stays on the frame line. Participial speech-continuation advcl (`saying`-headed) and result/comparative advcl MUST NOT trigger this rule.

**UD signature.**
```yaml
trigger:
  relation: advcl                # advcl as sibling-of or dependent-of the speech verb
  head: { upos: VERB, lemma_in: SPEECH_LEMMAS }
  head_deps: { nsubj: required }
  mark: { lemma_in: FRAME_MARK_LEMMAS }
action: SPLIT_BEFORE_SUBJECT
```

**Closed lists** (machine-readable).
```yaml
SPEECH_LEMMAS:
  - say
  - speak
  - declare
  - cry
  - answer

FRAME_MARK_LEMMAS:
  - after
  - when
  - while
  - before
  - since
  - until
  - because
  - though
  - although
  - lest
  - except

ADVCL_EXCLUDED_LEMMAS:        # participial speech-continuation, not a frame
  - say                       # surface form "saying"

RESULT_MARK_LEMMAS:           # consequence-not-frame when speech precedes advcl
  - that
  - insomuch
  - until
```

**Scope.** Same-line co-occurrence of a matrix speech-VERB (with `nsubj`) and a genuine scene-setting frame-advcl on a single v2-mine line. The detector compares the v2-mine line of the speech VERB to the line of the advcl root; only same-line co-occurrence (verb_line == advcl_line) is in scope. Speech verbs as parataxis dependents of the AICTP "pass" verb are in scope — Rule 28 applies regardless of whether the speech verb is the sentence root or a parataxis dependent.

**Exclusions (closed list — each cites dominating rule).**

1. Participial speech-continuation `, saying:` — advcl lemma in `ADVCL_EXCLUDED_LEMMAS`; not a scene-setting frame → out of scope.
2. Comparative `as if` advcl (both *as* and *if* present as marks) — comparative clause, not a scene frame → out of scope.
3. Result-direction inversion: speech verb token id < advcl token id AND mark lemma in `RESULT_MARK_LEMMAS` — the advcl is a consequence of the speech act, not a frame preceding it → out of scope.
4. Bare `aux:pass` participial advcl without temporal/locative mark AND without true-absolute construction (own `nsubj` differing from the matrix `nsubj`) — manner-circumstantial, not a frame → out of scope.
5. No-clean-split-col case: speech-tag structurally inside (or before) the advcl on the line, with no non-PUNCT speech-only token following `advcl_end_id` → REVIEW-REQUIRED (not auto-applied).
6. Direct discourse already on its own line (verb_line ≠ advcl_line) — already conformant; no split needed.

**Precedence.** §3.5 Tier 5. Co-instantiates J3 (speech-act announcement) at the matrix-predication level. No yields-to relationships against higher-tier rules are known to fire on the same trigger.

**Examples.**

- *Compliant (SPLIT):* "And it came to pass that after Aaron had expounded these things unto him, / the king said:" (Alma 22:15) — frame *after Aaron had expounded these things unto him,* ends with comma on the frame line; matrix *the king said:* begins the next line.
- *Compliant (saith-the-Lord parenthetical authentication-stamp):* "for I have a great work to do, / saith the Lord" — speech tag on its own line after intervening matrix.
- *Non-compliant (BOFM-R28 violation — frame and speech-tag merged):* "And it came to pass that after Aaron had expounded these things unto him, the king said:" (single line — frame and announcement on the same v2-mine line).
- *Excluded by Exclusion 1 (saying-continuation, MERGE):* "he spake unto them, saying:" — *saying* is a participial speech-continuation marker, not a scene-setting frame.
- *Excluded by Exclusion 3 (result-direction inversion):* "I did speak many words unto them, / that they were pacified" — speech verb precedes advcl and mark is *that* (result); the advcl is the consequence of the speech act, not its frame.
- *Excluded by Exclusion 4 (manner-circumstantial passive):* "being filled with the Spirit, he spake" — bare `aux:pass` participial advcl without temporal/locative mark and without distinct own-subject; manner-circumstantial, not a frame → out of BOFM-R28 scope.
- *Excluded by Exclusion 5 (REVIEW-REQUIRED):* "Ye cannot say, when ye are brought to that awful crisis," (Alma 34:34) — speech-tag is structurally inside the advcl; no clean split column.

**Implementation.**

- Validator: [`5-machinery/validators/colometry/validate_rule_28_ud.py`](../../../../readers-bofm/5-machinery/validators/colometry/validate_rule_28_ud.py)
- Applier: [`5-machinery/validators/apply_rule_28_ud.py`](../../../../readers-bofm/5-machinery/validators/apply_rule_28_ud.py)
- Closed-list definitions: in validator source (`SPEECH_LEMMAS`, `FRAME_MARK_LEMMAS`, `ADVCL_EXCLUDED_LEMMAS`, `RESULT_MARK_LEMMAS`)
- Char-offset emission: detector emits `split_col` via `build_line_map_full`; applier inserts the break before `split_col` (T1.1 char-offset pattern).
- Audit trail: `readers-bofm/private/audit-trail/R28.md` (to be populated during BoFM canon migration)
- Scholarship: [`atu-method/2-evidence/scholarship/bofm/R28.md`](atu-method/2-evidence/scholarship/bofm/R28.md)

<!-- ===== BOFM-R29 ===== -->
### BOFM-R29: Bare Infinitival Orphan Integrity

**Status:** Active
**Category:** A (Mechanical, mandatory)
**Decidability:** UD-pattern
**Layer:** 3

**Force:** a weight (atu-nlp-wiki w67 (a), Stan 2026-12-03): a line-initial bare *to*-infinitive pulls toward its governor. The MUST below reads at that force. Its references to BOFM-R7's `MOTION_VERBS` point to a list retired by w57 (d) and w67 (a).

**Rule.** A v2-mine line that BEGINS with an infinitival `to` + VERB (the `to` is the line-initial token; UD `mark` with `lemma=to`, parent VERB attached via `xcomp` / `advcl` / `acl`) MUST merge with the line carrying the infinitival's governor when the governor sits on the immediately-preceding line (gap = 1). A bare infinitival clause has an unexpressed subject controlled by its matrix; severed from the governor it is subject-gapped and forward-incomplete — it cannot stand as an atomic thought unit. The governor's part-of-speech is immaterial (VERB, NOUN, or ADJ governors all qualify): the determination is the forward-incompleteness of the *orphan line*, not the completeness of the governor line.

**Generalization note.** BOFM-R29 is the GENERAL rule of which BOFM-R7 SCOPE-merge (motion-verb + purpose-INF) and BOFM-R17's `to`-INF complement clause are NARROWER SLICES. BOFM-R7 and BOFM-R17 remain as the verb-class-specific statements; BOFM-R29 is the governing principle and extends mechanical coverage to all non-R7/non-R17 governors (the residual ~168 verb-governors, plus NOUN and ADJ governors). Where BOFM-R7 or BOFM-R17 already fires, that firing satisfies BOFM-R29; BOFM-R29's validator covers the residual.

**WHY.** Grounded in the §1.1 bidirectional atomic-thought test (forward direction): a line beginning `to V…` fails forward grammatical closure — the infinitival's controlled subject is recoverable only from the matrix. This is NOT a precedence override (the bidirectional test is informational, not a mechanical override per the gnt-reader sibling lesson); it is the *rationale*. The mechanical *trigger* is the UD signature below — decidable purely from parse + line-map, no bidirectional-test invocation.

**HOW WE KNOW.** Corpus survey 2026-05-14: 287 line-initial infinitival orphans corpus-wide; 261 at gap=1. After removing BOFM-R7/BOFM-R17-covered slices, 204 N=1 residual candidates (168 VERB-governed, 22 NOUN-governed, 11 ADJ-governed, 3 other). Same-line conformance for the broader infinitival-governor pattern runs ~85%+ — the corpus editorial state already overwhelmingly honors infinitival-governor adjacency; the orphans are the residual drift. §7.3 audit dispatched 2026-05-14 (2 parallel adversarial agents): hostile-scrutiny audit returned PASS-WITH-NARROWER-SCOPE; UD-verification audit returned 202/243 clean. Audit-surfaced scope refinements incorporated into the Exclusions below; audit α's ADJ/NOUN-exclusion carve-outs were canon-checked per `feedback_audit_outputs_need_canon_check` and rejected (BOFM-R26 governs ADJ+*that* not ADJ+*to*-INF; J5 substantive-adjunct standing is PP-designed and does not transfer to subject-gapped infinitivals; framework §1.4 matrix-cumulation supports the N=1 merge).

**UD signature.**
```yaml
trigger:
  mark: { lemma: to, line_initial: true }      # the 'to' is char-col 0 of its v2-mine line
  infinitival: { upos: VERB, deprel_in: [xcomp, advcl, acl] }
  governor: { upos_in: [VERB, NOUN, ADJ] }
  gap: 1                                        # governor on immediately-preceding line
action: MERGE_ORPHAN_WITH_GOVERNOR
```

**Scope.** Line-initial infinitival `to`+VERB orphans at gap = 1 from a VERB / NOUN / ADJ governor. STRONG-MERGE-CANDIDATE only when n_parallel = 1 (the infinitival is not one of a coordinate series). gap > 1 and n_parallel ≥ 2 route to REVIEW-REQUIRED.

**Exclusions (closed list — each cites dominating rule or audit finding).**

1. **N ≥ 2 parallel infinitival series** — when 2+ coordinate infinitives share a governor, the series is J1 territory (formally-marked parallel series) / §1.9 N=2 adjudication. The FIRST member's merge into the governor is correct in principle, but members 2+ are coordinate beats, not subordinate orphans; mechanically separating "first member" is unreliable, so the whole n_parallel ≥ 2 set routes to REVIEW-REQUIRED. → J1 / §1.9.
2. **N ≥ 3 J1 stack** — formally-parallel infinitival series of 3+ members (e.g. *"called / to preach / to declare / to unfold"*) stays split entirely per the §1.9 N≥3 cliff. → J1.
3. **Governor line is itself a bare infinitival** — when the gap=1 "governor" line begins with `to` / `and to` / `or to`, it is itself an infinitival orphan, not the lexical governor (stacked-infinitive parse artifact). Skip; the real governor is further upstream. → parse-artifact guard.
4. **PRON / PROPN / AUX governor** — the infinitival's parent is a pronoun, proper noun, or bare auxiliary: UD mis-attachment. Skip. → parse-artifact guard.
5. **gap > 1** — an intervening line sits between governor and orphan; the intervening line may carry its own ATU. → REVIEW-REQUIRED (same posture as BOFM-R17's multi-line-gap filter).
6. **Governor in BOFM-R7 MOTION_VERBS or BOFM-R17 GOVERNING_LEMMAS** — already covered by the narrower slice; BOFM-R7/BOFM-R17 firing satisfies BOFM-R29. (Not an exclusion from the principle — a routing note to avoid double-detection.)

**Precedence.** §3.5 Tier 3 (alongside BOFM-R7, BOFM-R17 — complement/adjunct integrity). BOFM-R29 yields to Layer 1 vetoes, formula integrity (BOFM-R1, BOFM-R18, BOFM-R23), and vocative integrity (BOFM-R15) at higher tiers. Within Tier 3, BOFM-R29 is the general statement; BOFM-R7 and BOFM-R17 are its named slices and do not conflict.

**Examples.**

- *Compliant (MERGE — VERB governor):* "And thus did Alma and his brethren teach the people the word of God, having authority to do so." — governor *teach* + N=1 infinitival on same line.
- *Non-compliant (BOFM-R29 violation — VERB governor, MERGE mandated):* Alma 31:1 — "and that Zoram, who was their leader, was leading the hearts of the people / to bow down to dumb idols," — governor *leading* (lemma=lead) on prior line; orphan *to bow down* forward-incomplete; merge.
- *Non-compliant (BOFM-R29 violation — NOUN governor):* "Now it was the custom among all the Nephites / to appoint…" — governor *custom* (NOUN) on prior line; the orphan line begins `to`, forward-incomplete; merge (the completeness of *"it was the custom"* is irrelevant — the test is the orphan line).
- *Non-compliant (BOFM-R29 violation — ADJ governor):* 1 Nephi 8 — "the whiteness thereof did exceed the whiteness of the driven snow… white / to exceed all the whiteness that I had ever seen" — ADJ governor *white*; orphan *to exceed…* forward-incomplete; merge.
- *Excluded by Exclusion 1 (N=2 → REVIEW):* "give thee my servant for a covenant / to establish the earth, / to cause to inherit the desolate heritages" — coordinate N=2 infinitival pair; §1.9 adjudication, not auto-merge.
- *Excluded by Exclusion 2 (N≥3 J1 stack — stays split):* Alma 12:1 — "he opened his mouth… and began to speak unto him / and to establish… / and to explain… / or to unfold…" — four-member J1 infinitival stack.
- *Excluded by Exclusion 3 (stacked-infinitive parse artifact):* 1 Nephi 21:8 — "to establish the earth," whose gap=1 "governor" line is itself "to cause to inherit…" (a bare infinitival); skip — real governor is upstream.

**Implementation.**

- Validator: [`5-machinery/validators/colometry/validate_rule_29_ud.py`](../../../../readers-bofm/5-machinery/validators/colometry/validate_rule_29_ud.py)
- Applier: [`5-machinery/validators/apply_rule_29_ud.py`](../../../../readers-bofm/5-machinery/validators/apply_rule_29_ud.py)
- Closed-list definitions: BOFM-R7 `MOTION_VERBS` + BOFM-R17 `GOVERNING_LEMMAS` referenced for the Exclusion-6 routing note; no new closed list — BOFM-R29's trigger is structural (line-initial `to` + governor-POS), not lexical.
- Audit trail: §7.3 audit 2026-05-14 (2 parallel adversarial agents) — verdicts in commit message.
- Scholarship: [`atu-method/2-evidence/scholarship/bofm/R29.md`](atu-method/2-evidence/scholarship/bofm/R29.md) (to be populated).

**Co-orphaned-prefix sub-variant — Category B (surface only, NEVER auto-apply).**

BOFM-R29 proper requires the infinitival `to` to be **line-initial** (char-col 0). A related variant exists where the infinitival orphan is preceded *on its own line* by other co-orphaned material — e.g. Alma 31:2: `For it was the cause of great sorrow` / `to Alma to know of iniquity among his people;` — the orphan line opens with a dangling dative PP (`to Alma`) and the infinitival (`to know`) is mid-line; the whole line is dependent material hanging off the prior line's `was`.

A §7.3 audit (2026-05-14, 2 parallel adversarial agents) determined this sub-variant is **NOT mechanically decidable to Category-A confidence** — it is Category B. The audit's verdict and the canon grounds:

- **Bidirectional-precedence violation.** A Cat-A mechanical trigger for this variant would have to rest on "the orphan line has no finite verb / is forward-incomplete." That is the forward-closure half of the §1.1 bidirectional atomic-thought test — which per the gnt-reader sibling lesson is an **informational diagnostic, not a mechanical precedence override**. BOFM-R29 proper escapes this because its trigger is the *structural* line-initial `to`+VERB signature; the sub-variant has no such structural anchor and would smuggle the bidirectional test in as a Cat-A trigger.
- **BOFM-EP-1 precedent.** A leading PP's merge-vs-stand disposition is exactly what BOFM-EP-1 ("according to" manner-vs-source) is classified Category B for — "the parse identifies *candidate* locations only." The co-orphaned-prefix question is the same shape.
- **J5 collision.** A fronted PP can legitimately *earn* its own line as a substantive adjunct (§1.4 J5). Proving the leading PP does NOT qualify for J5 is a substantive-content judgment.
- **`for`-NP-`to`-V ambiguity.** Lines like `for the Lord to send…` / `for them to come…` open with a `for`+NP that is the infinitival's **subject**, not a co-orphan dative — structurally indistinguishable from Alma 31:2's `to Alma` by an ADP-prefix test, but a different construction.

**Disposition.** The BOFM-R29 validator surfaces co-orphaned-prefix candidates as `REVIEW-REQUIRED` (review_reason `co-orphaned-prefix-CatB`) — candidate filter: mid-line `to`-mark + gap=1 governor (VERB/NOUN/ADJ) + orphan line has no finite verb (xpos ∉ {MD,VBZ,VBD,VBP}) + no correlative lemma ({as,than,rather,whether,so,such,if,both,either,neither}) on the line. These are a clean *candidate detector* (~7 corpus instances) but MUST NOT be auto-applied. Each is an editorial per-instance call distinguishing: (a) true co-orphan dative/PP → merge (Alma 31:2); (b) `for`-NP-`to`-V infinitival-subject → restructure decision; (c) J5 substantive-adjunct prefix → may stand; (d) BOFM-EP-1 `according to` source-PP → BOFM-EP-1 applies; (e) N≥2 `conj`-chained series → J1, stays split. No auto-applier exists for this sub-variant.

<!-- ===== BOFM-EP-1 ===== -->
### BOFM-EP-1: "According To" Manner vs. Source

**Status:** Active
**Category:** B (Editorial, judgment-required)
**Decidability:** Discourse-context-needed
**Layer:** 3

**Force:** ground first (atu-nlp-wiki w67 (a), Stan 2026-12-03). It needs a source that separates the standard reading of *according to* from the warrant reading; until then it stays a REVIEW tiebreaker.

**Rule.** When a PP headed by *according to* attaches to a matrix predication as `obl` or `advmod` and Tiers 1-6 leave the break decision open, the PP's semantic function SHOULD determine the break:

- *Manner* reading (the PP answers HOW the action was done — describing the mechanism, style, measure, or conformity of the act) → MERGE the PP with its matrix predication.
- *Source / authority* reading (the PP answers BY WHAT POWER or FROM WHAT SOURCE the action occurs — naming an independent locus of authorization, divine commission, or external warrant) → SPLIT the PP onto its own line.

When the reading is genuinely ambiguous between manner and source/authority and no discourse cue resolves it, the case SHOULD route to REVIEW and MUST NOT be auto-applied. BOFM-EP-1 is a Category B editorial tiebreaker; it does not authorize mechanical application without per-case judgment.

**UD signature.**
~~~yaml
trigger:
  relation: [obl, advmod]
  case: { lemma: "according to" }  # multi-word preposition
  head: { upos: [VERB, AUX] }
action: REVIEW
~~~

*Note:* The UD signature identifies *candidate* locations only. The manner-vs-source disambiguation is not mechanically decidable from the parse — it requires reading the PP's complement against the matrix predication's discourse frame. The validator surfaces candidates; an editor applies the diagnostic.

**Diagnostic (per-case judgment).**

1. **Substitute test.** Paraphrase the PP with "in the manner of X" (manner reading) vs. "by the authority of X" / "as authorized by X" (source reading). The paraphrase that preserves meaning identifies the function.
2. **Complement-noun class.** Source/authority readings cluster on complement nouns naming an agent, faculty, or warrant (*the Spirit*, *the workings of the Spirit*, *the power of God*, *the spirit which is in me*, *the feelings of his heart*). Manner readings cluster on complement nouns naming a standard, measure, or instruction (*his word*, *their faith*, *his memory*, *my plainness*, *their time*).
3. **Independence test.** Can the *according to* PP stand as an independent theological/factual assertion the matrix presupposes? If yes → source. If the PP only specifies HOW the matrix predication unfolds → manner.

If diagnostic 1-3 do not converge, route to REVIEW.

**Closed lists** (machine-readable; non-exhaustive — heuristic, not gating).
~~~yaml
SOURCE_AUTHORITY_INDICATORS:
  # Complement-NP heads that typically signal source/authority reading
  - spirit
  - power
  - will
  - workings
  - faith        # context-sensitive: "manifest according to their faith" is manner-mechanism, "given according to their faith" is source
  - commandments
  - covenant

MANNER_INDICATORS:
  # Complement-NP heads that typically signal manner reading
  - word
  - time
  - memory
  - plainness
  - manner
  - custom
~~~

*Closed lists are heuristic indicators that focus editorial attention; they are NOT decision-gating. A SOURCE_AUTHORITY_INDICATORS hit MAY still be a manner reading in context, and vice versa. The diagnostic above is the authoritative test.*

**Scope.** PPs surface-headed by the multi-word preposition *according to* (or its closed orthographic variants — *according unto* in archaic register), attaching to a matrix predication via `obl` or `advmod`. BOFM-EP-1 fires only when Tiers 1-6 (Layer 1 vetoes, formula/vocative integrity, complement integrity, merge-overrides, split-triggers, N=2 adjudication) have not already settled the break. BOFM-EP-1 is a Tier 7 post-hoc editorial tiebreaker, not a generator or veto.

**Exclusions (closed list — each cites dominating rule).**

1. *According to* PP inside a vocative environment → BOFM-R15 (vocative indivisibility wins).
2. *According to* PP inside an AICTP formula span → BOFM-R1 (formula integrity wins; PP follows formula on its own line if substantive, per J5).
3. *According to* PP that itself constitutes a J5 substantive adjunct slot-filler (its own when/where/why frame, fronted or trailing) → J5 (Tier 5 split-trigger wins before BOFM-EP-1 is consulted).
4. *According to* PP coordinated as one member of a J1 formally-marked parallel series → J1 (Tier 5).
5. *According to* PP whose complement is a bare proper noun naming a textual reference (*according to the record of Alma*) and the PP attaches as parenthetical attribution → out of scope; treated under J3 / Rule 22-class textual-attribution patterns rather than BOFM-EP-1.

**Precedence.** §3.5 Tier 7. Fires only after Tiers 1-6 settle. Yields to all higher tiers without exception (Tier 7 is post-hoc by construction — see §3.5 and §1.8 Step 4). No BOFM-EP-1 cross-rule precedence is asserted within Tier 7; BOFM-EP-1 and the other EP-rules / image-test are co-equal tiebreakers within the tier.

**Examples.**

- *Compliant (manner — MERGE):* "spoke unto them, according to his word." (PP specifies HOW the speaking conformed — manner adverbial, manner-mechanism reading, merge with matrix.)
- *Compliant (manner — MERGE):* "proceed with mine own prophecy, according to my plainness." (PP specifies the style of delivery — manner.)
- *Compliant (manner — MERGE):* "the king answered him not for the space of an hour, according to their time." (PP specifies the measure standard — manner-conformity reading.)
- *Compliant (source — SPLIT):* "it whispereth me, / according to the workings of the Spirit of the Lord." (PP names the source of the whispering — independent theological assertion, own line.)
- *Compliant (source — SPLIT):* "I give unto you a prophecy, / according to the spirit which is in me." (PP names the prophetic authorization — source.)
- *Compliant (source — SPLIT):* "had spoken unto all his household, / according to the feelings of his heart and the Spirit of the Lord." (PP names the dual source — own line.)
- *Ambiguous → REVIEW:* "manifest unto the children of men, according to their faith." (Reading 1: manner-mechanism — faith is the mechanism by which manifestation occurs. Reading 2: source — faith is the warrant. Diagnostic 1-3 do not cleanly converge; route to REVIEW.)
- *Excluded by J5:* "according to the workings of the Spirit of the Lord, / it whispereth me..." (Fronted-PP substantive temporal/causal slot-filler; J5 wins at Tier 5 before BOFM-EP-1 is consulted.)
- *Excluded by BOFM-R15:* "O Lord God, according to thy will, / hear my prayer." (PP inside vocative environment; BOFM-R15 vocative integrity wins.)
- *Non-compliant (manner mis-split):* "spoke unto them, / according to his word." (Manner reading split as if source — punctuation-artifact break; mechanism-not-warrant test should have merged.)

**Implementation.**

- Validator: `5-machinery/validators/colometry/validate_ep_01_according_to_ud.py` (added 2026-05-13). Surfaces *according to* PP cross-line candidates; emits REVIEW-REQUIRED for editorial disposition. Heuristic classification (SOURCE/MANNER/ambiguous) hints per canon indicator lists but is NOT decision-gating.
- Applier: none (Category B; auto-applier MUST NOT exist for BOFM-EP-1; editorial-judgment required per-case).
- Closed-list definitions: §EP-1-Indicators (in BoFM canon, supplementary section — heuristic indicators only).
- Audit trail: `readers-bofm/private/audit-trail/EP-1.md` (to be populated during BoFM canon migration).
- Scholarship: [`atu-method/2-evidence/scholarship/bofm/EP-1.md`](atu-method/2-evidence/scholarship/bofm/EP-1.md).

---


<!-- ===== BOFM-EP-3 ===== -->
### BOFM-EP-3: Inverted Predicate

**Status:** Active
**Category:** B (Editorial, judgment-required)
**Decidability:** Discourse-context-needed
**Layer:** 3

**Force:** a default (atu-nlp-wiki w67 (a), Stan 2026-12-03), its present tiebreaker force.

**Rule.** When a copular construction surfaces with its predicate complement (ADJ, NOUN, or participial) fronted before its subject — producing the marked word-order *Pred + Cop + Subj* rather than the default *Subj + Cop + Pred* — and Tiers 1-6 leave the break decision open, the inverted predicate construction SHOULD earn its own line (SPLIT before the inverted predicate, or render the whole inverted construction as a single own-line ATU when the construction is short and bonded). Cases where the inversion is the rhetorical device SHOULD be revealed by the line break; cases where the inversion is grammatically forced (e.g., interrogative inversion, presentational *there is*) MUST NOT be treated as BOFM-EP-3 candidates. When the inversion's rhetorical force is genuinely indeterminate, the case SHOULD route to REVIEW and MUST NOT be auto-applied. BOFM-EP-3 is a Category B editorial tiebreaker; it does not authorize mechanical application without per-case judgment.

**UD signature.**
~~~yaml
trigger:
  relation: [cop]
  head: { upos: [ADJ, NOUN, VERB] }   # the predicate complement, fronted
  subject:
    relation: nsubj
    linear_order: after_head           # subject follows the predicate-head in surface order
action: REVIEW
~~~

*Note:* The UD signature identifies *candidate* locations only. The rhetorical-device-vs-grammatical-inversion disambiguation is not mechanically decidable from the parse — it requires reading the inversion against the matrix's discourse frame and against the inventory of grammatically-forced inversions in the corpus's register. The validator surfaces candidates; an editor applies the diagnostic.

**Diagnostic (per-case judgment).**

1. **Normal-order paraphrase test.** Re-order the construction to default *Subj + Cop + Pred* (e.g., *"Great is my joy"* → *"My joy is great"*; *"Blessed are they who repent"* → *"They who repent are blessed"*). If the paraphrase loses rhetorical emphasis, marked focus, or formulaic resonance, the inversion is the device — BOFM-EP-3 fires. If the paraphrase reads as natural or equivalent, the inversion is grammatically incidental and BOFM-EP-3 does NOT fire.
2. **Formulaic-frame check.** The inverted predicate often instantiates a recognized formula type (beatitude *"Blessed are…"*, woe *"Wo unto…"* in copular variants, exclamatory *"Great is…"* / *"Marvelous are…"*, prophetic *"Cursed is…"*). When the construction matches a formula type, BOFM-EP-3 fires by default.
3. **Grammatical-forcing exclusion.** Confirm the inversion is NOT one of: interrogative inversion (*"Is it not…"*), presentational *there is/are* construction, conditional-protasis inversion (*"Were it not for…"*), or a relative-clause-internal inversion driven by extraction. These are syntactically obligatory rather than rhetorically marked; BOFM-EP-3 does NOT fire.

If diagnostic 1-3 do not converge, route to REVIEW.

**Closed lists** (machine-readable; non-exhaustive — heuristic, not gating).
~~~yaml
EP_3_FORMULAIC_PREDICATES:
  # Predicate heads that, when fronted in a copular construction, typically signal an EP-3 inversion
  - blessed
  - cursed
  - great
  - greater
  - holy
  - marvelous
  - wonderful
  - mighty
  - awful
  - long              # "long was the time…"
  - better
  - good

EP_3_GRAMMATICAL_FORCING_EXCLUSIONS:
  # Surface patterns whose inversion is grammatically forced — NOT EP-3 territory
  - interrogative_inversion       # "Is it not…", "Are ye not…"
  - presentational_there          # "There is a God", "There are many"
  - conditional_protasis          # "Were it not for…", "Had I not…"
  - relative_internal_inversion   # extraction-driven within a relative clause
~~~

*Closed lists are heuristic indicators that focus editorial attention; they are NOT decision-gating. A fronted predicate not in `EP_3_FORMULAIC_PREDICATES` MAY still be an BOFM-EP-3 inversion. The diagnostic above is the authoritative test.*

**Scope.** Copular constructions in v2-mine where the predicate complement (ADJ, NOUN, or participial) surfaces in linear position before its subject NP, and where the inversion is not one of the closed-list grammatically-forced patterns. BOFM-EP-3 fires only when Tiers 1-6 (Layer 1 vetoes, formula/vocative integrity, complement integrity, merge-overrides, split-triggers, N=2 adjudication) have not already settled the break. BOFM-EP-3 is a Tier 7 post-hoc editorial tiebreaker, not a generator or veto.

**Exclusions (closed list — each cites dominating rule).**

1. Inverted predicate inside a vocative environment → BOFM-R15 (vocative indivisibility wins).
2. Inverted predicate inside an AICTP formula span → BOFM-R1 (formula integrity wins).
3. Inverted predicate inside a fixed idiom → BOFM-R18 (idiom integrity wins).
4. Inverted predicate as one member of a J1 formally-marked parallel series at N≥3 → J1 (Tier 5 wins; e.g., a stacked beatitude chain receives J1 list-uniformity treatment, not per-member BOFM-EP-3).
5. Inverted predicate inside a J3 speech-act announcement span when the announcement formula already mandates its own-line treatment → J3.
6. Grammatically-forced inversions (`EP_3_GRAMMATICAL_FORCING_EXCLUSIONS` — interrogative, presentational *there is*, conditional protasis, relative-internal extraction-driven inversion) → out of scope; BOFM-EP-3 does not fire.

**Precedence.** §3.5 Tier 7. Fires only after Tiers 1-6 settle. Yields to all higher tiers without exception (Tier 7 is post-hoc by construction — see §3.5 and §1.8 Step 4). No BOFM-EP-3 cross-rule precedence is asserted within Tier 7; BOFM-EP-3 and the other EP-rules / image-test are co-equal tiebreakers within the tier.

**Examples.**

- *Compliant (formulaic inversion — own-line ATU):* "Blessed are ye if ye shall give heed unto the words of these twelve." (Fronted predicate adjective *blessed* + copula + subject; beatitude formula; the inversion is the rhetorical device; the whole inverted construction stands as a single own-line ATU.)
- *Compliant (formulaic inversion — own-line ATU):* "Cursed is he that putteth his trust in man." (Fronted *cursed* + copula + subject + restrictive relative; prophetic-curse formula; own line.)
- *Compliant (exclamatory inversion — own-line ATU):* "Great are the reasons which we have to mourn." (Fronted *great* + copula + subject + relative; the marked order carries the exclamatory emphasis; normal-order paraphrase *"the reasons which we have to mourn are great"* loses the emphatic force.)
- *Compliant (introducing SPLIT):* "Great is my joy, / for I have seen the Lord." (Inverted predicate construction earns its own line; the trailing *for*-clause splits per its own grounds — proposition boundary.)
- *Excluded by BOFM-R15:* "O Lord God, blessed is thy name." (Inverted predicate inside vocative environment; BOFM-R15 vocative integrity wins — vocative and copular-predicate render together as one vocative-anchored line per BOFM-R15's treatment.)
- *Excluded by BOFM-R1:* "And it came to pass that great were the trials of the people." (Inverted predicate inside AICTP formula span; BOFM-R1 formula integrity wins — AICTP stays whole.)
- *Excluded by J1 (N≥3 stack):* A 9-member beatitude chain (e.g., 3 Nephi 12:3-11 Sermon-at-Bountiful beatitudes) → each *"Blessed are…"* member earns its own line per J1 (Tier 5 stack-uniformity), not per per-member BOFM-EP-3 invocation. The list-uniformity treatment is the operative rule; BOFM-EP-3 would have produced the same outcome but J1's precedence is what governs the stack.
- *Excluded by grammatical forcing:* "Is it not so?" (Interrogative inversion; not rhetorical predicate-fronting; BOFM-EP-3 does not fire.)
- *Excluded by grammatical forcing:* "There is a God in heaven." (Presentational *there is* construction; BOFM-EP-3 does not fire.)
- *Non-compliant (inversion mis-merged into trailing matter):* "great is my joy for I have seen the Lord." (Inverted predicate run together with a distinct trailing proposition; the inversion should anchor its own line.)
- *Ambiguous → REVIEW:* "long was the way which they had taken" (mid-narrative; ambiguous whether *long* is marked-focus rhetorical inversion or a grammatically unremarkable descriptive copula; diagnostic 1-3 do not cleanly converge — route to REVIEW.)

**Implementation.**

- Validator: (not yet implemented) [to be implemented — surfaces predicate-fronted copular candidates; filters `EP_3_GRAMMATICAL_FORCING_EXCLUSIONS`; emits REVIEW-REQUIRED for editorial disposition].
- Applier: none (Category B; auto-applier MUST NOT exist for BOFM-EP-3; editorial-judgment required per-case).
- Closed-list definitions: §EP-3-Indicators (in BoFM canon, supplementary section — heuristic indicators only).
- Audit trail: `readers-bofm/private/audit-trail/EP-3.md` (to be populated during BoFM canon migration).
- Scholarship: [`atu-method/2-evidence/scholarship/bofm/EP-3.md`](atu-method/2-evidence/scholarship/bofm/EP-3.md).

---


<!-- ===== BOFM-EP-4 ===== -->
### BOFM-EP-4: Title/Role Stays With Its Domain

**Status:** Active
**Category:** B (Editorial, judgment-required)
**Decidability:** UD-pattern
**Layer:** 3

**Force:** a weight toward keeping title and domain together (atu-nlp-wiki w67 (a), Stan 2026-12-03). Its SHOULD and MUST NOT below read at that force; they do not bar a break.

**Rule.** When a title or role NOUN (e.g., *king*, *high priest*, *chief judge*, *ruler*, *teacher*, *governor*) heads a noun phrase modified by a PP naming the jurisdictional, institutional, or geographic domain over which the title applies, and Tiers 1-6 leave the break decision open, the title-NP and its domain PP SHOULD remain on the same v2-mine line. A break between title and domain MUST NOT be introduced on the basis of punctuation alone, line-length pressure, or local PP-trailing convention; the title's reference is incomplete without the domain. When the PP is itself a J5 substantive adjunct (its own when/where/why frame) or when discourse context shifts the PP from defining the title to predicating an independent claim about the role-holder, the case SHOULD route to REVIEW.

**UD signature.**
~~~yaml
trigger:
  relation: nmod
  head: { upos: NOUN, lemma_in: TITLE_ROLE_LEMMAS_EP4 }
  case: { lemma_in: [over, of, in, unto] }
action: REVIEW
~~~

*Note:* The UD signature identifies *candidate* locations only. The disambiguation between domain-defining nmod (MERGE) and substantive-adjunct PP (yields to J5 / SPLIT) requires reading the PP against the matrix's discourse frame; the validator surfaces candidates and emits REVIEW for editorial disposition.

**Diagnostic (per-case judgment).**

1. **Reference-completion test.** Strip the PP. Does the bare title-NP refer unambiguously to a known entity in the discourse? If NO — the bare title would dangle (e.g., *"high priest"* without specifying *"over the church"* leaves the reference open) — the PP is domain-defining → MERGE.
2. **Domain-headword class.** Domain-defining PPs cluster on complement nouns naming a jurisdiction (*the land*, *the people*, *the church*, *the Nephites*, *Zarahemla*), a body governed (*the people of the church*, *that people*), or a relational scope (*us*, *them*, *thy brethren*). When the headword names a domain-of-authority entity, the PP is domain-defining → MERGE.
3. **Independence test.** Can the PP stand as its own substantive when/where/why frame answering a question the matrix predication leaves open? If yes → J5 wins at Tier 5 (yields to J5 before BOFM-EP-4 is consulted). If the PP only completes the title's reference → MERGE.

If diagnostic 1-3 do not converge, route to REVIEW.

**Closed lists** (machine-readable).
~~~yaml
TITLE_ROLE_LEMMAS_EP4:
  # Title / role nouns whose reference is canonically completed by a domain PP
  - king
  - queen
  - priest          # incl. compound "high priest"
  - judge           # incl. compound "chief judge"
  - ruler
  - teacher
  - governor
  - captain
  - prophet         # context-sensitive: "prophet of the Lord" is domain-defining; "prophet in Israel" may be J5
  - high_priest     # multi-word compound
  - chief_judge     # multi-word compound
  - chief_captain   # multi-word compound

DOMAIN_HEADWORD_INDICATORS:
  # Complement-NP heads that typically signal a domain-defining PP (heuristic)
  - land
  - people
  - church
  - city
  - kingdom
  - tribe
  - host
  - army
~~~

*Closed lists are operational focus-points. `TITLE_ROLE_LEMMAS_EP4` is the gating list for whether BOFM-EP-4 even applies to a candidate; `DOMAIN_HEADWORD_INDICATORS` is heuristic — a hit raises confidence the PP is domain-defining, but the diagnostic above remains authoritative.*

**Scope.** Title- or role-headed noun phrases (head lemma ∈ TITLE_ROLE_LEMMAS_EP4) with an attached `nmod` PP whose head case-marker is *over*, *of*, *in*, or *unto*. BOFM-EP-4 fires only when Tiers 1-6 (Layer 1 vetoes, formula/vocative integrity, complement integrity, merge-overrides, split-triggers, N=2 adjudication) have not already settled the break. BOFM-EP-4 is a Tier 7 post-hoc editorial tiebreaker, not a generator or veto.

**Exclusions (closed list — each cites dominating rule).**

1. Title-NP inside a vocative environment (*"O thou king over the land, hear me"*) → BOFM-R15 (vocative indivisibility wins).
2. Title-NP inside an AICTP formula span → BOFM-R1 (formula integrity wins).
3. Domain PP that is itself a J5 substantive adjunct (its own when/where/why frame, fronted or trailing) → J5 (Tier 5 split-trigger wins before BOFM-EP-4 is consulted).
4. Title-NP coordinated as one member of a J1 formally-marked parallel series of titles (*"a king and a ruler over us"*) → J1 governs the series; BOFM-EP-4 governs each title's bond with the shared domain PP.
5. Title-NP appositive to a named referent introducing the title (Rule 22 INTRODUCING shape, formal anchor present) → BOFM-R22 STACK SPLIT applies to the appositive; BOFM-EP-4 still governs the title's bond with its own domain PP within that line.
6. PP that does not name a domain but predicates an action / relation independent of the title (*"the king who reigned over the Lamanites"* — the *over* PP modifies *reigned*, not *king*) → out of scope; the PP attaches to the matrix verb, not to the title noun.

**Precedence.** §3.5 Tier 7. Fires only after Tiers 1-6 settle. Yields to all higher tiers without exception (Tier 7 is post-hoc by construction — see §3.5 and §1.8 Step 4). No BOFM-EP-4 cross-rule precedence is asserted within Tier 7; BOFM-EP-4 and the other EP-rules / image-test are co-equal tiebreakers within the tier.

**Examples.**

- *Compliant (domain-defining — MERGE):* "Now Alma did not grant unto him the office of being high priest over the church," (PP completes the title's reference — without *"over the church"*, the bare *"high priest"* dangles. Domain-defining; merge.)
- *Compliant (domain-defining — MERGE):* "who was made king over the land of Zarahemla;" (PP names the jurisdictional domain; domain-defining; merge.)
- *Compliant (domain-defining — MERGE):* "and Orihah was anointed to be king over the people." (PP names the body governed; merge.)
- *Compliant (domain-defining — MERGE):* "that the chief judge over the land of Ammonihah and many of their teachers and their lawyers went in unto the prison" (chief judge + domain PP merged; subject of matrix verb.)
- *Compliant (domain-defining — MERGE):* "I am Alma, and am the high priest over the church of God throughout the land." (Title + domain PP merged; nested *throughout the land* is part of the domain specification.)
- *Compliant (J1 series, each title bonded to shared domain — MERGE within member):* "he has thought to make himself a king and a ruler over us," (Two coordinate titles share one domain PP; J1 governs the coordinate-title series but BOFM-EP-4 keeps the shared *over us* bonded to the title cluster.)
- *Excluded by BOFM-R15:* "O thou king over the land, / hear my prayer." (Title-NP inside vocative environment; BOFM-R15 indivisibility wins.)
- *Excluded by J5:* "In the eighth year of the reign of the judges over the people of Nephi, / Alma went forth..." (Fronted year-formula + role-PP cluster is a J5 substantive adjunct slot-filler; J5 wins at Tier 5 before BOFM-EP-4 is consulted.)
- *Excluded (out of scope — PP attaches to matrix verb):* "the king reigned over the Lamanites for many years." (PP *over the Lamanites* attaches to *reigned* — matrix verb's `obl` — not to *king* as `nmod`; BOFM-EP-4 does not apply.)
- *Non-compliant (domain split as punctuation-artifact):* "Alma was the high priest / over the church of God." (Bare *"high priest"* dangles; the domain PP completes the title's reference. The break is a punctuation-artifact or line-length-pressure split, not warranted by grammar.)

**Implementation.**

- Validator: (not yet implemented) [to be implemented — surfaces title-NP + domain-PP candidates; emits REVIEW-REQUIRED for editorial disposition].
- Applier: none (Category B; auto-applier MUST NOT exist for BOFM-EP-4; editorial-judgment required per-case).
- Closed-list definitions: §EP-4-Title-Role-Lemmas (in BoFM canon, supplementary section).
- Audit trail: `readers-bofm/private/audit-trail/EP-4.md` (to be populated during BoFM canon migration).
- Scholarship: [`atu-method/2-evidence/scholarship/bofm/EP-4.md`](atu-method/2-evidence/scholarship/bofm/EP-4.md).

---


<!-- ===== BOFM-EP-5 ===== -->
### BOFM-EP-5: Virtue/Vice Lists

**Status:** Active
**Category:** B (Editorial, judgment-required)
**Decidability:** Discourse-context-needed
**Layer:** 3

**Force:** a default (atu-nlp-wiki w67 (a), Stan 2026-12-03). Its N≥3 "unconditional" stacking (Exclusion 3) rests on the N≥3 cliff, which readers-bofm a48 retracted and which survives only as w46's weight (atu-nlp-wiki w66 (5)).

**Rule.** When a line contains a stack of coordinated moral-quality NPs or ADJs (virtue list or vice list) and Tiers 1-6 leave the break decision open, the editor SHOULD first examine the stack for a formally-marked rhetorical parallel pattern (dual / triadic / crescendo / antithetic pairing). When a parallel pattern is detected and the stack qualifies under J1's formally-marked parallel series, the members SHOULD each receive their own line per J1 (Tier 5 stacking). When no parallel pattern is detected, the stack SHOULD MERGE as a single compound-list complement of its governing predicate. Genuinely ambiguous cases (pattern weakly attested, member count or marker irregular) SHOULD route to REVIEW and MUST NOT be auto-applied. BOFM-EP-5 is a Category B editorial tiebreaker; it does not authorize mechanical application without per-case judgment.

**UD signature.**
~~~yaml
trigger:
  relation: conj
  head: { upos: [NOUN, ADJ], lemma_in: MORAL_QUALITY_LEMMAS_EP5 }
  members:
    upos_in: [NOUN, ADJ]
    lemma_in: MORAL_QUALITY_LEMMAS_EP5
    count: ">=2"
action: REVIEW
~~~

*Note:* The UD signature identifies *candidate* stacks only. The parallel-pattern detection is not mechanically decidable from the parse — it requires reading the stack for rhythmic / structural shape (dual, triadic, crescendo, antithetic). The validator surfaces candidates; an editor applies the diagnostic. When the diagnostic resolves "parallel pattern detected" cleanly, the resulting action is `STACK_LIST_MEMBERS` per J1; when it resolves "no pattern" cleanly, the resulting action is `MERGE_COORDINATE_MEMBERS`; otherwise the action remains `REVIEW`.

**Diagnostic (per-case judgment).**

1. **Pattern-detection scan.** Read the stack aloud. Does a formally-marked rhythmic shape emerge — e.g., a dual pair (*faith and hope*), a fixed triad (*faith, hope, and charity*), a crescendo (*patience, mercy, and long-suffering*), an antithetic pairing (*meek and lowly*, *chastity and virtue*)? Formal markers include: repeated possessive (*his X, his Y, his Z*), repeated demonstrative, repeated preposition introducing each member, or canonical liturgical / formulaic ordering (e.g., the *faith / hope / charity* triad is corpus-attested and pre-coded).
2. **Member-count check.** At N=2, apply the §1.9 N=2 Adjudication Principle before reaching BOFM-EP-5: synonymous / cognate pairs merge (M1); distinct non-synonymous pairs may split (J1) but typically merge as compound-object lists under BOFM-EP-5's default-merge unless a parallel pattern is independently marked. At N≥3 with a marked pattern, J1 wins per the N=3+ cliff (§1.9) — BOFM-EP-5 only confirms the J1 stacking, it does not override.
3. **Frame-uniformity check.** Are all members governed by a shared predicate or shared frame (single verb, single preposition, single possessor)? If so, the stack is a compound-list complement and the default is MERGE unless a marked parallel pattern fires J1.

If diagnostics 1-3 do not converge — pattern is weakly attested, members are mixed-class, frame is irregular — route to REVIEW.

**Closed lists** (machine-readable; non-exhaustive — heuristic, not gating).
~~~yaml
MORAL_QUALITY_LEMMAS_EP5:
  # Virtue-class lemmas (heuristic indicators of a virtue-list candidate)
  - faith
  - hope
  - charity
  - love
  - patience
  - long-suffering
  - meekness
  - lowliness
  - humility
  - diligence
  - mercy
  - virtue
  - chastity
  - temperance
  - knowledge
  - godliness
  - kindness
  # Vice-class lemmas (heuristic indicators of a vice-list candidate)
  - pride
  - envy
  - hatred
  - malice
  - lying
  - deceit
  - wickedness
  - iniquity
  - whoredom
  - murder

FORMULAIC_VIRTUE_TRIADS:
  # Corpus-attested fixed triads whose members each earn own line under J1
  - [faith, hope, charity]
~~~

*Closed lists are heuristic indicators that focus editorial attention; they are NOT decision-gating. A `MORAL_QUALITY_LEMMAS_EP5` hit MAY still resolve to MERGE under the no-pattern default, and a stack of non-listed lemmas MAY still qualify for J1 stacking if a parallel pattern is independently attested. The diagnostic above is the authoritative test.*

**Scope.** Coordinate stacks of NPs or ADJs naming moral qualities (virtues or vices), attaching under a shared governing predicate (verb, preposition, or possessor), where the stack functions as the compound complement of that governor. BOFM-EP-5 fires only when Tiers 1-6 (Layer 1 vetoes, formula/vocative integrity, complement integrity, merge-overrides, split-triggers, N=2 adjudication) have not already settled the break. BOFM-EP-5 is a Tier 7 post-hoc editorial tiebreaker, not a generator or veto.

**Exclusions (closed list — each cites dominating rule).**

1. Virtue/vice stack inside a vocative environment → BOFM-R15 (vocative indivisibility wins).
2. Virtue/vice stack inside an AICTP formula span → BOFM-R1 (formula integrity wins).
3. Virtue/vice stack at N≥3 with formally-marked parallel structure (repeated possessive, repeated demonstrative, repeated preposition, polysyndetic *and*) → J1 (Tier 5 wins before BOFM-EP-5 is consulted; BOFM-EP-5 only confirms J1's stacking direction). ~~The N=3+ cliff (§1.9) makes this unconditional.~~ *(Retracted, readers-bofm a48; the cliff is now w46's weight, atu-nlp-wiki w66 (5).)*
4. Virtue/vice N=2 pair governed by §1.9 N=2 Adjudication — synonymy/cognate test resolves before BOFM-EP-5 fires (synonymous → M1 merge; distinct → J1 split / BOFM-EP-5 confirms).
5. Virtue/vice stack that is itself a member of a higher-level J1 series (e.g., a triad inside a larger catalogue) → the higher-level J1 governs the outer split; BOFM-EP-5 governs only the internal disposition of the stack treated as a single member.
6. ~~Virtue/vice stack appearing in a multi-verse parallel list with a shared explicit frame (Parallel-List Uniformity Principle, §1.12) → list-uniformity governs; BOFM-EP-5 yields.~~ *(Parallel-List Uniformity retired into w48, atu-nlp-wiki w67 (a).)*

**Precedence.** §3.5 Tier 7. Fires only after Tiers 1-6 settle. Yields to all higher tiers without exception (Tier 7 is post-hoc by construction — see §3.5 and §1.8 Step 4). When a parallel pattern is detected at N≥3, J1 (Tier 5) has already settled the outcome via the N=3+ cliff (§1.9); BOFM-EP-5 confirms rather than generates. No BOFM-EP-5 cross-rule precedence is asserted within Tier 7; BOFM-EP-5 and the other EP-rules / image-test are co-equal tiebreakers within the tier.

**Examples.**

- *Compliant (formulaic triad — STACK per J1, BOFM-EP-5 confirms):*
  ~~~
  And see that ye have
  faith,
  hope,
  and charity,
  ~~~
  (Alma 7:24 context; the *faith / hope / charity* fixed triad is corpus-attested with formal triadic shape — J1 stacks at the N=3+ cliff; BOFM-EP-5 confirms the parallel-pattern reading.)
- *Compliant (no pattern — MERGE):* "for he hath neither faith, hope, nor charity;" (Moroni 10:21 — same triad lemmas appear in a single-line listing inside a negative-existential frame; the stack functions as a compound complement of *hath neither*, no separate rhythmic shape, default merge.)
- *Compliant (no pattern — MERGE):* "full of patience, mercy, and long-suffering," (Alma 9:26 — virtue-stack triad attached as compound complement of *full of*; no member earns independent predicative weight; merge.)
- *Compliant (crescendo pattern — STACK per J1, BOFM-EP-5 confirms):*
  ~~~
  yea, nourish the tree as it beginneth to grow,
  by your faith
  with great diligence,
  and with patience,
  ~~~
  (Alma 32:41 context — each member introduced by repeated preposition *with* / *by* forms a formally-marked parallel series; J1 stacks; BOFM-EP-5 confirms.)
- *Ambiguous → REVIEW:* "and his matchless power, and his wisdom, and his patience," (Mosiah 4:6 — repeated possessive *his* is a J1 marker, but the stack mixes attribute classes (power / wisdom / patience) under a single divine-attribute frame; whether the formal possessive-repetition triggers J1 stacking or the unified frame triggers BOFM-EP-5 merge requires editorial judgment.)
- *Excluded by BOFM-R15:* "O Lord God, give me faith, hope, and charity, / hear my prayer." (Stack inside vocative environment; BOFM-R15 vocative integrity wins; BOFM-EP-5 not consulted.)
- *Excluded by BOFM-R1:* "And it came to pass that he was full of faith and hope and charity that..." (Stack inside AICTP formula span; BOFM-R1 wins; BOFM-EP-5 not consulted.)
- *Excluded by §1.9 N=2:* "having faith and hope" (N=2 cognate pair; §1.9 routes to M1 synonymy test before BOFM-EP-5 fires; M1 merges as bonded pair.)

**Implementation.**

- Validator: (not yet implemented) [to be implemented — surfaces virtue/vice coordinate-stack candidates; emits REVIEW-REQUIRED for editorial disposition with optional pattern-classification hint].
- Applier: none (Category B; auto-applier MUST NOT exist for BOFM-EP-5; editorial-judgment required per-case).
- Closed-list definitions: §EP-5-Indicators (in BoFM canon, supplementary section — heuristic indicators only).
- Audit trail: `readers-bofm/private/audit-trail/EP-5.md` (to be populated during BoFM canon migration).
- Scholarship: [`atu-method/2-evidence/scholarship/bofm/EP-5.md`](atu-method/2-evidence/scholarship/bofm/EP-5.md).

---

<!-- ===== BOFM-M4-1 ===== -->
### BOFM-M4-1: Subject-Orphan Predicate Completion

**Status:** Superseded 2026-12-01 (readers-bofm a48, Stan: *"approved per your rec"*). The retraction log's 2026-05-17 entry supersedes the M1–M4 merge-overrides this rule instantiates. Its case — a subject cut from its own predicate — is now decided by the guard (framework §2.1, forward closure; `subject_reunion` in `bofm_decisions.py`). Kept for the record; its validator has left the commit gate (`run_all.py` RETIRED).
**Category:** ~~A (Mechanical, mandatory) for closed-list-eligible subject shapes; B (Editorial) for length-backstop or multi-line restructuring cases~~ *None: the rule is superseded (readers-bofm a48). Its "MUST be merged" body, signature and examples below are history and govern nothing; its 130-character length backstop is retired (atu-nlp-wiki w67 (a), Stan 2026-12-03).*
**Decidability:** Surface-pattern + UD-aware (Stage 2 filter recommended; surface-only viable with explicit SCOPE-exclusions)
**Layer:** 3
**Framework anchor:** Corpus-specific operational instantiation of framework M4 (fragmented atomic thought-unit; see [`atu-method/1-method/framework.md §1.5`](../../atu-method/1-method/framework.md)).

**Rule.** *Superseded (readers-bofm a48, Stan 2026-12-01); former text, kept as history:* When a v2-mine line whose content is a **subject NP** (any of the closed-list-eligible shapes below) terminates in `,` or `;`, AND the immediately-next v2-mine line is a **bare finite predicate** (starts with auxiliary or finite main verb; has no leading connective; has no independent subject NP on the same line), the predicate-line MUST be merged onto the subject-line as a single ATU. The atomic-thought principle governs: a subject NP standing alone is not an atomic thought (no predication), a bare predicate standing alone is not an atomic thought (no anchor on the line), and the merged subject+predicate IS one atomic thought (one proposition / one image).

**UD signature.**
~~~yaml
trigger:
  line_A:
    role: subject_NP_of_eligible_shape  # see SUBJECT_SHAPES_M4_BOFM1 closed list
    terminal_punct: comma_or_semicolon
    contains_nsubj_to_matrix_verb_on_line_B: true   # UD-confirmable
  line_B:
    has_finite_root: true
    no_independent_nsubj: true
    no_leading_connective: true
    not_participial_lead: true   # not "being|having|saying"
    not_J3_speech_tag: true      # not "saith X"
    not_J5_save_clause: true     # not "save ..."
action: MERGE_FORWARD
length_backstop: merged > 130 chars -> REVIEW   # RETIRED (atu-nlp-wiki w67 (a), 2026-12-03): the 130-character backstop
~~~

**Closed lists** (machine-readable).
~~~yaml
# The validator (validate_m4_bofm_1_subject_orphan.py) encodes these as
# compiled regex patterns, NOT named lemma constants. The conceptual
# taxonomies below describe what each regex captures; the runtime artifacts
# are regex objects, not Python lists.
#
# PREDICATE_LEAD_RE — bare auxiliary or finite main-verb lead on line B.
#   Auxiliaries matched: did, doth, do, shall, will, would, wilt, hath, have,
#     hast, may, might, must, can, could, cannot, art, is, was, were, be, been
#
# MAIN_VERB_LEAD_RE — finite main-verb lead (no auxiliary) on line B. Inflected
#   forms covered: came, cometh, went, spake, said, gave, took, brought, made,
#   sent, deliver(ed|eth), protect(ed|s), yield(ed|eth|s), sav(e|ed|eth|es),
#   bless(ed|eth|es), come(th|s), go(eth|es), repent(ed|eth|s),
#   perish(ed|eth|es), prosper(ed|eth|s), fall(eth|en|s), ris(e|en|eth|es),
#   stand(eth|s|ing), sit(teth|s|ting), dwell(eth|ed|s), caus(e|ed|eth|es),
#   appointed, assembled, departed, drew, fled, gathered, labored,
#   murmur(ed|eth), reign(ed|eth), return(ed|s), suffered. Augmented as new
#   instances are observed.
#
# LEADING_CONNECTIVE_RE — block-fire connective inventory on line B:
#   and, or, but, for, because, that, which, who, whoso, whosoever, when,
#   while, if, though, unless, until, to, in, on, at, of, with, by, from,
#   upon, nor, yet, so, then, therefore, wherefore, notwithstanding
#
# PARTICIPIAL_LEAD_RE — R21 participial-absolute lead inventory (line B):
#   being, having, saying, seeing, knowing, believing, hearing, finding,
#   coming, going, speaking, teaching, preaching
#
# SAVE_CLAUSE_LEAD_RE — J5 save-clause lead: `save` (line B)
#
# VOCATIVE_ONLY_RE — R15 bare-vocative line A: `O <noun>,` pattern
#
# J3_SPEECH_TAG_RE — J3 speech-act parenthetical tail on line A:
#   `saith the (Lord|God|Father|prophet|Spirit|Lord of Hosts)` (line-end)
#
# LENGTH_BACKSTOP = 130 chars — merged length > 130 routes to LONG-REVIEW
#   rather than auto-merge. RETIRED (atu-nlp-wiki w67 (a), Stan 2026-12-03).
#
# The conceptual SUBJECT_SHAPES_M4_BOFM1 taxonomy (A1 triad / A2 AICTP-head /
# B1 NP-with-relcl / B2 NP-with-appositive / B3 NP-with-participial /
# B5 self-id-pronoun) describes the WHY of which line-A shapes the surface
# regexes are designed to catch; it is not encoded as a runtime list. The
# Stage 2 UD filter's 5 checks (C1-C5) provide the structural confirmation
# that the surface match represents a genuine subject-orphan-predicate split.
~~~

**Scope.** A v2-mine line whose content is a subject NP of one of the closed-list-eligible shapes, with the matrix predicate orphaned on the immediately-next v2-mine line. The rule applies after Tier 1 vetoes, Tier 2 formula integrity, and Tier 3 complement integrity have settled. BOFM-M4-1 is the BoFM-specific Tier 4 merge-override operationalization of framework M4 (fragmented atomic thought-unit; canon §1.5).

**Exclusions (closed list — each cites the dominating rule).**
1. **Vocative on line A** (BOFM-R15 territory). When line A is a bare BOFM-R15 vocative (`O Lord,`), the vocative is not the predicate's subject — the subject sits on line B (typically `wilt thou X` or `thou art Y`). BOFM-R15 governs the vocative's own-line status; BOFM-M4-1 does NOT fire.
2. **J1 stacked-coordinate-subject tail.** When line A is the final element of a parallel-series stack of coordinate subjects (per framework J1), the parallel-series convention wins. BOFM-M4-1 yields per the §1.5 M4 scope discipline (M4 is prospective, not retroactive against J1 series).
3. **J3 speech-act parentheticals** (`saith the Lord`, `saith the prophet`, `saith the Lord of Hosts`). These are J3-territory substantive adjuncts; not predicate-completions of any prior subject NP.
4. **J5 substantive-adjunct line B** (`save it were ...`, `save they shall ...`). Line A already has its own finite predicate; line B is a J5 exception clause, not a predicate-completion.
5. **BOFM-R21 participial-absolute line B** (`being X`, `having Y`). Participial absolutes are own-line per BOFM-R21; not bare finite predicates.
6. **Line A is PP-object, not subject** (e.g., 1 Ne 6:4: triad sits inside `come unto` PP). The PP-object NP is not the grammatical subject of any following predicate. The line-B verb's subject is the matrix subject of the prior clause, not the orphan NP.
7. **Line A is already a finite clause** (its own subject + predicate). When line A is a complete clause and line B is a separate coordinate clause, BOFM-M4-1 does NOT fire.

**Precedence.** §3.5 Tier 4 (merge-overrides). Within Tier 4, BOFM-M4-1 fires when no Tier 1-3 rule has resolved the line boundary. BOFM-M4-1 yields to Tier 1-3 rules (Layer 1 vetoes, formula integrity, complement integrity, vocative integrity). BOFM-M4-1 yields to J1 (parallel-series) per framework §1.5 M4 scope discipline (M4 is prospective; J1-stack tails stay split). Where BOFM-R18a's triad-keep-whole and BOFM-M4-1 fire on the same locus (triad as subject + orphan predicate), both apply consistently: BOFM-R18a holds the triad-internal span whole; BOFM-M4-1 merges the predicate onto the triad-line.

**Examples.**

- *Compliant (B1 NP-with-relative-clause subject):* `and that same God who delivered them out of the hands of the Egyptians did deliver them out of bondage.` (Alma 29:12 after BOFM-M4-1 merge — extended NP with RC + finite predicate as one ATU)
- *Compliant (A1 triad subject, also under BOFM-R18a):* `yea, the Lord God, the God of Abraham, the God of Isaac, and the God of Jacob, did deliver them out of bondage.` (Alma 29:11 after merge — BOFM-R18a holds the triad whole; BOFM-M4-1 merges the predicate)
- *Compliant (B2 NP-with-appositive subject):* `the Lord God, the Holy One of Israel, should manifest himself unto them in the flesh;` (2 Ne 6:9 after merge)
- *Compliant (B3 NP-with-participial subject):* `Laman and Lemuel, being the eldest, did murmur against their father.` (1 Ne 2:12 after merge)
- *Compliant (B5 self-identifying pronoun):* `I, Pahoran, who am the chief governor of this land, do send these words unto Moroni, the chief captain over the army.` (Alma 61:2 after merge)
- *Excluded (BOFM-R15 vocative):* `O Lord,` / `wilt thou hear my prayer?` — vocative is R15-own-line; BOFM-M4-1 does NOT fire
- *Excluded (J3 speech-tag):* `behold the Lord shall come, saith the Lord,` / `and shall destroy the wicked.` — line A's `saith the Lord` is J3 parenthetical; BOFM-M4-1 does NOT fire on this configuration
- *Excluded (BOFM-R21 participial):* `the king, having discovered a movement,` / `being aware of the conspiracy, summoned his servants.` — line B starts with `being`, BOFM-R21 territory; BOFM-M4-1 does NOT fire (separate decision tree)
- *Non-compliant (subject-predicate fragmenting):* `[long NP subject ending in comma],` / `[bare finite predicate].` — subject NP standing alone is not an ATU; predicate standing alone is not an ATU; merge required.

**Implementation.**

- Validator: `5-machinery/validators/colometry/validate_m4_bofm_1_subject_orphan.py` (surface-pattern with named exclusions; UD-aware Stage 2 filter recommended for future precision improvement)
- Applier: surface-pattern MERGE_FORWARD; one-shot Python script over v2-mine corpus after Stage 1 + 2 verdicts settle
- Closed-list definitions: §SUBJECT_SHAPES_M4_BOFM1 (inline above)
- Audit trail: `readers-bofm/private/audit-trail/M4-BoFM-1.md` (audit task id: aec7492d96ab06a3c, codification commit forthcoming)
- Scholarship: `atu-method/2-evidence/scholarship/bofm/M4-BoFM-1.md` (to be authored; cross-corpus relevance — GNT and Tanakh likely exhibit analogous patterns)

**Defensibility (WHY this rule exists).** The canon's pre-existing rules were predominantly **prohibitive** (don't break here) and **protective** (keep these tokens together). Subject→predicate integrity — the dual of BOFM-R17's predicate→complement integrity — was not operationally codified prior to 2026-05-11. The atomic-thought test in §1 served as foundational principle but was enforced editorially (Stan's eye), not mechanically. The Alma 29:11 case Stan flagged on 2026-05-11 surfaced the gap; the broader audit then found ~27 corpus instances of the same fragmenting failure mode across non-triad subject shapes (NP-with-RC, NP-with-appositive, NP-with-participial). BOFM-M4-1 codifies the missing dual rule operationally.

**Cross-corpus implications.** The principle (subject NP + its predicate form one ATU when their combination is one image) is universal; the per-corpus closed-list of eligible subject shapes is BoFM-specific. Sibling readers (readers-gnt, readers-tanakh) should run parallel corpus sweeps for analogous M4-GNT-1, M4-TNK-1 operationalizations. Framework-level M4 in [`atu-method/1-method/framework.md §1.5`](../../atu-method/1-method/framework.md) is the universal anchor.

---


---

## 6. Validator Suite

Validators live in two subfolders reflecting the Layer 1 / Layer 3 split (restructured 2026-04-19):

**Layer 1 — Syntax validators** at `5-machinery/validators/syntax/` (generic English grammar checks; violations tagged `[MALFORMED]` — hard grammatical failures):

| Validator | Covers |
|-----------|--------|
| `validate_line_final_tokens.py` | Rules 9, 11, 12, 13a (line-final POS prohibitions — migrated to Layer 1; simple-aux Rule 12 cases) |
| `validate_rule_12_compound_verb.py` | Rule 12 compound-participle-shared-auxiliary case (extension to simple-aux check) |

**Layer 3 — Colometry validators** at `5-machinery/validators/colometry/` (BofM-specific editorial-rule checks; violations tagged `[DEVIATION]` — editorial-policy deviations):

| Validator | Covers |
|-----------|--------|
| `validate_rule_10_verb_do_split.py` | Rule 10 |
| `validate_rule_15_vocative.py` | Rule 15 (vocative own-line, true-vocative-vs-NP-object discriminator) |
| `validate_rule_16_aictp_dangling_that.py` | Rule 16 |
| `validate_rule_17_complement_integrity.py` | Rule 17 |
| `validate_rule_18_fixed_idioms.py` | Rule 18 |
| `validate_rule_19_ud.py` | Rule 19 (UD-only; regex retired 2026-05-10 per parity-test READY-TO-RETIRE-REGEX) |
| `validate_rule_23_date_colophon.py` | Rule 23 |
| `validate_rule_27_insomuch_that.py` | Rule 27 |
| `validate_rule_28_speech_act_after_frame.py` | Rule 28 |
| `validate_canon_retirement_residue.py` | Carry-forward-inertia residue (active references to retired/withdrawn/rescinded canon items) |

**Audit dashboard.** `5-machinery/validators/run_all.py` runs all validators above and reports per-rule conformance counts. Modes: default (report-only), `--baseline-check` (compare to `5-machinery/validators/.baseline.json`; exit 1 on regression), `--update-baseline` (capture current state).

**Pre-commit + commit-msg hooks.** `5-machinery/validators/hooks/pre-commit` runs the dashboard's baseline-check on canon/corpus/validator commits. `5-machinery/validators/hooks/commit-msg` runs `5-machinery/validators/check_canon_extensions.py` to detect §7.3 trigger #1 patterns and require audit-evidence in the message. Install both via `bash 5-machinery/validators/hooks/install.sh`.

See `5-machinery/validators/README.md` for the error-class convention and philosophy.

### Gold-Standard Regression Fixtures

After any pipeline-changing pass (new rule, reformatter update, build script change, mechanical sweep), verify output against these five chapters before committing. Each fixture is chosen for diagnostic specificity: if a chapter breaks, it identifies which rule class regressed.

| Fixture | Register | Primary rules tested |
|---|---|---|
| **1 Nephi 1** (20 vv, 98 lines) | Narrative | Rule 1 AICTP integrity + dangling-*that* variant (8 AICTP instances) |
| **2 Nephi 8** (25 vv, 116 lines) | Poetic / Isaiah | Parallelism cola preservation, Rule 15 vocative, short-line integrity |
| **Alma 7** (27 vv, 159 lines) | Sermonic | Rule 17 complement integrity (highest *that*-lead density in candidate set) |
| **Alma 42** (31 vv, 136 lines) | Doctrinal argumentative | Periodic sentences, parentheticals, merge-override triggers |
| **Moroni 7** (48 vv, 215 lines) | Extended rhetorical | Rule 17 at scale, anaphoric address headers, rhetorical questions |

**Verification procedure:** diff the rebuilt `books/*.html` for each fixture chapter against the committed baseline after any pipeline change. Any line-count delta or content delta requires inspection before the commit lands.

**Next candidate on the bench:** Alma 22 (dialogue register, 35 vv) — add as sixth fixture if a dialogue-specific rule is formalized.

### Validator design constraint — length is a cost on keeping a line whole

**Since atu-nlp-wiki w57 (d) and w59 (a)** (Stan 2026-12-03: *"w57 - d"*; *"on w59 - 18:5, 18:28 both look correct in their longer form"*). The 2026-04-17 directive below is amended:
- **Length is a cost on keeping a line whole, never a reason to split.** As a line grows, keeping it whole costs more. A long line stays whole only on a named, weighted keep-reason, each with a word ceiling set from Stan's approved joins (atu-method m92), Skousen's sense lines and the gold pilot. A grammar bar always holds, at any length. A keep-reason counts only once its detector is scored on gold (atu-method m109).
- **It acts at clause seams (S-a) only** (w59 (a)). A seam below the clause still needs a motivation; length alone never reaches it (w37 (5) stands). Mosiah 18:5 (23 words) and 18:28 (18 words) stay whole as calibration anchors.
- **What survives of the directive:** no character cap rejects a merge on its own. The ceilings are word ceilings, and the frame formulas on the no-count list are not counted ([BOFM-R16](<#BOFM-R16: Dangling "That" After AICTP>), frame registry).

*The 2026-04-17 directive, as history (amended by w57 (d), not deleted):* "Merge validators and sweep scripts must not reject a candidate merge because the resulting line would exceed N characters. The atomic-thought test is the gate, not line length. A long correctly-merged line is evidence that the original text contains a long single thought. Length is diagnostic (may trigger Category B/C review for unusually long results) but is never a mechanical gate. This overrides any intuition to add "safety" character caps." (Stan 2026-04-17 directive, recovered from handoffs 2026-04-22.)

~~**Validator output is a work queue, not a review queue.** When a colometry validator categorizes instances as `STRONG-MERGE-CANDIDATE`, `STRONG-SPLIT-CANDIDATE`, or similar unambiguous labels, those items are **application-ready** — Category A by default per §2 "Mechanical-rule authority." Apply them mechanically. The only items that require per-item editorial judgment are those the validator itself flags as `REVIEW-REQUIRED` (heuristic-ambiguous — e.g., Rule 27's expletive-*there* cases prior to the 2026-04-19 PM refinement). Do not invert this discipline by treating the entire output as "candidates for review" — that replicates the failure mode §2 warns against.~~ *Retired (readers-bofm a48, Stan 2026-12-01): the ratified retraction log retracts validators as producers. A validator's label is its own confidence, not measured accuracy; its output is a list of candidates.*

---

# Part III — Process and Meta (for canon maintenance)

## 7. Change Protocol

**Pointer to framework.** The universal change protocol — proposal requirements (state the syntactic fact, provide corpus evidence, survive adversarial audit, apply uniformly, defensibility capture, re-evaluate deferred items, update the canon); the 12 mandatory-audit triggers; audit-skippable categories; audit-evidence-in-commit-message conventions; self-test before commit; self-consistency audit trigger; and the proposed-rule adoption protocol (~~≥80% clean categorization threshold,~~ sweep-then-decide workflow) — is codified at [`atu-method/1-method/framework.md §7`](../../atu-method/1-method/framework.md). This canon does not duplicate that prose. *Retired for this canon (atu-nlp-wiki w67 (a), Stan 2026-12-03): the ≥80% adoption threshold. "Clean" meant unambiguous by the detector's own labels, not correct; a rule's force now follows its basis and gold-scored detector (w65 (a)).*

**BoFM-canon-specific change-protocol artefacts:**

- **Audit-trail per rule:** `private/audit-trail/<rule-id>.md` — populated as rules are migrated; captures sweep results, retirement events, dated decisions that would otherwise bloat the canon's operational entries.
- **Scholarship companion per rule:** [`atu-method/2-evidence/scholarship/bofm/<rule-id>.md`](../../atu-method/2-evidence/scholarship/bofm/) — captures rationale, grammatical-grounding citations, empirical-validation evidence, intellectual lineage, and adversarial history. Per the framework's two-audience principle (operational entry for the robot; scholarship companion for the scholar), substantive WHY content lives there, not here.
- **Commit-msg gate:** `5-machinery/validators/check_canon_extensions.py` — detects §7.3 mandatory-audit-trigger patterns in staged canon diffs; requires audit-evidence keywords in commit body.
- **Baseline-check pre-commit:** `5-machinery/validators/hooks/install.sh` wires `5-machinery/validators/run_all.py --baseline-check` as pre-commit; blocks regressions vs `5-machinery/validators/.baseline.json`.


---

## 8. Update history

For per-change audit trail, see `git log -- 1-method/colometry-canon.md` (commit messages contain rationale, audit-dispatch evidence, and retraction precedents). For verbatim discussion logs, see the JSONL session transcripts at `~/.claude/projects/.../*.jsonl`. The canon prose above is the current method; this canon does not maintain a chronological narrative log inside itself.

---

*End of canon.*

---

## §F Framework §2.1 allowances worked on BoFM English

*Moved here verbatim from `atu-method/1-method/framework.md` §2.1 on 2026-11-30 (atu-method decision m31 — relocation only). They remain **framework allowances that hold in every corpus**; this file holds them because every worked example is Book of Mormon English. Changes to them go through framework §7.3. The only edit: in-page links now carry the framework's path so they still resolve.*

*Force since 2026-12-03 (atu-nlp-wiki w67 (a), Stan: "w67 - a"): §F-1 (serial circumstantial participial chains) is a weight, an S-a calibration; §F-5 (discourse-particle amplification) is retired. The other allowances keep their present force.*

**Serial circumstantial participial chains (EME English narrative; cross-corpus parallel to Hebrew waw-prefixed chains).** *(§F-1; a weight, w67 (a): "each participial constitutes its own ATU" below reads as a weight toward the split.)* When a finite main clause is followed by **two or more coordinated `-ing` (or `-ed`) participial phrases, each carrying its own complement, each describing a distinct concurrent activity** rather than serving as a manner-modifier of the main verb, each participial constitutes its own ATU. Forward closure is satisfied under the participial-predication allowance (same as `Alma having seen these things,` absolute construction); backward containment is satisfied through chain-continuity carry of the main clause's subject + finite tense. **The discriminator is "distinct activity vs manner-modifier":**

- **SPLIT** when each participial is a distinct concurrent activity (Mosiah 27:35: "they traveled... / zealously striving to repair injuries, / confessing sins, / publishing things seen, / explaining the prophecies" — four distinct missionary activities under the framing journey).
- **KEEP-AS-IS** when the participial is a tightly-bound manner modifier of the main verb ("He walked into the room **laughing**" — manner of walking, not a distinct activity).

The minimum criterion is **≥2 coordinated participials each carrying its own object/complement** (bare manner adverbs like "laughing" fail the complement filter and stay merged). The cognitive case (an English reader processes each as a separate co-ordinated event under elided subject+finite-verb carry-over) maps cleanly to chain-continuity backward-containment. Implementation lever-3 (override layer with adversarial atomicity + over-fragmentation audit) where mechanical UD discrimination cannot reliably distinguish manner from concurrent-activity.

**Discrete cognitive-state circumstance chain (EME English narrative).** When a finite main event clause is preceded by **two or more coordinated or stacked circumstance clauses** (temporal subordinator clauses, participial-predication clauses, prepositional-cognitive clauses), **each describing a distinct prior cognitive state or activity of the same subject**, each circumstance clause constitutes its own ATU. Forward closure for the circumstance clauses is satisfied under a combination of (a) participial-predication allowance for `-ing`/`-ed` circumstances and (b) temporal-conditional-protasis allowance extending the existing legal-casuistic protasis carve-out to EME narrative `after`/`when`/`while` setup clauses. Backward containment is satisfied through chain-continuity carry of the subject from prior discourse. **The discriminator is "distinct cognitive state vs nested elaboration":**

- **SPLIT** when each circumstance describes a distinct cognitive state (1 Ne 11:1: "after I had desired to know..." / "and believing that the Lord was able to make them known unto me," / "as I sat pondering... I was caught away" — three distinct prior states-of-Nephi leading to the event).
- **KEEP-AS-IS** when the circumstance is a nested elaboration of a prior circumstance (no distinct cognitive state).

Minimum criterion: ≥2 coordinated/stacked circumstance clauses each carrying its own complement, each conceptualizing a distinct state-of-subject (per Langacker §methodology-position cognitive grounding). The cognitive case (an EME reader processes each prior state as its own conceptual unit before the main event lands) maps cleanly to the framework's Langacker-grounded "conventional packagings of meaning." Implementation lever-3 with adversarial atomicity + over-fragmentation audit.

**Relative-clause-embedded speech-frame (refinement of frame|quote BREAK).** The existing frame|quote BREAK rule fires when a root-level or near-root speech verb (`say/saith/spake/declare/cry/etc.`) governs reported-speech content. **The rule also fires when the speech verb is embedded in a relative clause modifying the matrix subject** — e.g. "Yea, there are many who do say: If thou wilt show unto us a sign from heaven..." (Alma 32:17). Here "say" is `acl:relcl` of "many" (the matrix `nsubj`), not root-level. The reported speech still gets its own ATU; the break falls AFTER the colon, BEFORE the quote content. Same deixis test applies: the embedded speech verb has the relative-clause-subject's deictic center; the quote has the speaker's. Implementation: extend `_is_multiclause_quote` (or equivalent) to also recurse through `acl:relcl`-embedded speech-act verbs on the matrix subject.

**Discourse-particle attribution within reported speech (refinement of frame|quote BREAK).** When a speech-frame introduces reported speech and the speech content opens with a discourse particle (yea / behold / verily / lo / amen / yes), the discourse particle **belongs with the content, not with the frame**. The break falls AFTER the speech-frame's terminal punctuation (colon, or final addressee), BEFORE the discourse particle. The content ATU begins with the discourse particle.

**Rationale.** The discourse particle is the speaker's word, not the narrator's framing — the same deixis test the framework already uses for frame|quote vs cognition/speech bind. Reported "Yea" inside someone's speech has the speaker's deictic center; the framing verb has the narrator's. The particle's attribution follows deixis.

**Discriminator (prevents over-fragmentation):**
- Apply ONLY when a speech-frame terminator (colon, or final addressee + comma) is followed by a discourse particle + content
- Particle must be from the closed list: yea, behold, verily, lo, amen, yes
- The content following the particle must be a finite clause

*§F-5, retired (atu-nlp-wiki w67 (a), Stan 2026-12-03). It contradicted §2.2's entry condition (ii) (a prepositional phrase is not eligible) and is looser than readers-bofm a1, which governs a verbless* yea *amplifier. Kept as history:*

~~**Discourse-particle amplification (yea / verily / lo + non-finite content).**~~ The existing [§2.1](<../../atu-method/1-method/framework.md#§2.1 The bidirectional test (the guard)>) discourse-particle-headed-unit allowance applies primarily to discourse-marker + finite VP (BOFM-R1 class: "nevertheless he did..."). The **amplification variant** extends to **discourse-particle + non-finite content (PP, NP, relative clause) that amplifies the immediately prior line under chain-continuity**. The amplification ATU borrows the prior line's subject + finite verb through chain-continuity carry-over (the same mechanism the framework uses for ellipsis-restoration). **The discriminator is "amplification vs new content":**

- **SPLIT** when "yea, X" amplifies/resumes prior-line content with no new subject or finite predicate of its own (1 Ne 11:1: "yea, into an exceedingly high mountain..." amplifies the locative of L3's "I was caught away in the Spirit of the Lord").
- **KEEP-AS-IS** when "yea, X" introduces new finite predication (in which case the standard discourse-particle-headed allowance applies, not this variant).

Minimum criterion: prior line has a finite VP, the "yea, X" content carries the same subject reference via chain-continuity, and the amplification adds an elaborative dimension (locative, manner, descriptive) rather than a new event. Implementation lever-3 with adversarial over-fragmentation audit (this allowance has the highest false-positive risk; the "merely punctuated yea" case fails it).

**Cognition-frame participial allowance (Alma 33:1 class, non-finite cousin of frame|quote BREAK).** An unmarked participial advcl with a cognition/volitional/inquiry lemma (`desiring`/`seeking`/`wishing`/`hoping`/`wanting`/`intending`/`wondering`/`marveling`/`praying`/`asking`/`inquiring`) governing an `xcomp` cognition-perception verb (`know`/`learn`/`find`/`hear`/`see`/`understand`/`perceive`/`discover`) which in turn governs ≥1 propositional `ccomp` (typically a `whether`/`how`/`what-manner` indirect question, a `that`-complement, or a coordinated list of such alternatives) **heads its own ATU**. The participial cognition-frame performs identical discourse work to a finite speech-frame (`saying:` + quote) — introducing propositional content the subject is processing/inquiring about — and the same parallel-cola uniformity principle applies when the content is a multi-alternative list: items 2..N each get their own ATU under the existing fabric, so item 1 must too, which requires the frame to separate.

**Rationale.** Three converging anchors: (1) the existing frame|quote BREAK rule licenses splitting a finite speech-frame from its content; the non-finite participial cognition-frame is structurally parallel. (2) The 1 Ne 11:1 *discrete cognitive-state circumstance* allowance already establishes that a participial cognitive state can head its own ATU when chained from the prior-subject's main action; this extends the principle to cognitive states that *open a propositional frame*. (3) Parallel-cola uniformity: when the xcomp's ccomp/conj-chain is a multi-alternative list, fusing the first alternative with the frame breaks uniform treatment of the parallel cola.

**Discriminator (prevents over-fragmentation):**
- Apply ONLY when the participle has an xcomp cognition-verb child WITH ≥1 ccomp (or a wh-mark like `whether`/`how`/`what`) — i.e., a propositional content slot, not a direct-object slot. *"desiring eternal life"* is not a content-frame; *"desiring to know whether..."* is.
- DON'T fire on participle + direct-object infinitive (`desiring to obtain X` where X is a noun phrase, not a propositional clause).
- The main-action line must achieve forward closure with EME elided-object idiom permissible (`they sent forth unto him` reads as `they sent [a deputation/messengers] forth unto him` and passes).

**Exemplar.** Alma 33:1 — `they sent forth unto him, / desiring to know whether they should believe in one God, that they might obtain this fruit of which he had spoken, / or how they should plant the seed, / or the word of which he had spoken, which he said must be planted in their hearts; / or in what manner they should begin to exercise their faith.` The four `or`-headed alternatives are parallel cola of the inquiry; splitting the frame surfaces the first alternative on parity with its three siblings.

**Cross-corpus expectation.** Rare in BoFM (1 documented instance — Alma 33:1). Likely more frequent in Greek (genitive absolute + γνῶναι + ὅτι/τίς/πῶς), Hebrew (cognition participle + indirect question), and Latin (ablative absolute with cognition participle + `utrum`/`num`/`quomodo`). Implementation lever-1 fabric rule.
