# w65 basis audit — group C (engine rules outside the BOFM-R canon, m104, m105, a73, w61, w62)

Read-only research, 2026-12-03. Every file:line below was read or grepped in this session.

**Abbreviations.** S = `readers-bofm/5-machinery/scripts/seam_sim.py`; P = `seam_probe.py` (same folder);
F = `atu-method/1-method/framework.md`; DLa = `readers-bofm/bofm-decision-log.md`; DLm = `atu-method/method-decision-log.md`;
PDm = `atu-method/method-pending-decisions.md`; DLw = `atu-nlp-wiki/wiki-decision-log.md`; RL = `atu-method/Rulings.md`;
TX = `Dropbox/03-Biblical_Studies/atu-decision-sweep-2026-12-01/chunks/repos-readers-bofm__06.md` (the session transcript the decision index cites);
GA = `atu-nlp-wiki/wiki/guard-grounding-audit.md`. "Delegation" = a decision Claude made under Stan's standing delegation. The quote is Stan's words *about the delegation*, not about the rule.

**Page checks.** Done this session with PyMuPDF on the `atu-nlp-wiki/raw/` copies, by searching for the quoted words.
The Quirk PDF runs 18 pages ahead of the printed page (pdf 726 = p.708, pdf 1321 = p.1303); Levelt runs 18 ahead too.
"✓" = the quoted words are on the cited printed page. "on disk" = the file was found, but the page was not opened.

## Table

| # | rule | file:line | basis type | source / ruling ID | Stan's verbatim words (file:line) | literature cited, page checked? | open question for w65 |
|---|---|---|---|---|---|---|---|
| 1 | **a21 join-default at a clause seam** (*because, for, lest, insomuch, that … may/might*), −2 | S l.1951–1968 (`join_openers` l.1966; −2 l.1968); F l.80, l.150, l.218 | **ruling-only** for the reason half. For the purpose half, the **literature** came later, via m119. | a21 (DLa l.32), drawn from Stan's a19 marks; a22 (l.33), a23 (l.34); m119 (DLm l.128) lifts it for *for / because* | a21: "a21 - yes" (TX l.1032); the DLa l.32 entry has none of Stan's words. m119: "for m119, let's follow the literature and split in a more nuanced fashion" (DLm l.128) | Ford-1993 p.90 (53%) ✓ and p.102 ("separate units in their own right") ✓, both *against* joining a reason clause. Givón-2001a p.346 ✓ ("post-posed purpose ADV-clause … is intonationally merged with the main clause"), *for* joining a purpose clause. | m119 is ruled and in force (RL l.256), but `SEAM_M119` defaults to "0" (S l.1749), so the live engine still joins *for / because* against Stan's later ruling. m121 (PDm l.28–33) is open: Mosiah 26:17 and 2:26. Once m119 flips, a21 keeps only purpose and *lest*, and that half has a source (Givón). Is *insomuch* (S l.1966) still in a21's scope? colometry-canon l.2035 (cited at inventory l.81) makes BOFM-R27 a split default (w67 (a)). |
| 1b | **a21 as the long-line keep-reason** (w57 (d)) | S l.2037–2058 (`W57D` "0" = off, l.2050), `w57d_keeps` l.2120, `w57d_decide` l.2129–2160 (purpose ceiling l.2150) | **ruling-only** (w57 (d), w74 (b)); no detector has passed yet | w57 (DLw l.71); w74 (DLw l.86); F l.153 | "w57 - d" (DLw l.71); "w74 - b" (DLw l.86) | none for the keep-reason itself. F l.153 says of the 0.90: "0.90 is ours, not a source's (w65)" | w74 is now **ruled** (pass mark ≥0.90 per opener). The inventory's D1 row (l.37) still calls it "open", which is stale. The purpose call scores 56%, so it "does not count yet" (DLw l.86). The flag is off, so this role is measurement-only. |
| 2 | **`SEAM_R7INF`**: the motion-verb purpose hold (`R7_MOTION`, `r7_site`) | S l.129–131 (list), l.134 (flag ON), l.1664–1692 (`r7_site`), l.1958 (call) | **witness-only** (a corpus count); the list has **none found** | a21 (its "interim detector", S l.134); the list is copied from BOFM-R7's validator `MOTION_VERBS` (`validate_rule_07_inf_merge_ud.py` l.48), which the canon now retires (colometry-canon l.619) | none about the list. a21: "a21 - yes" (TX l.1032) | None. Its only support is an AV-gold count: 80% precision, 24% recall (`2-evidence/w57d-purpose-call-on-gold-2026-12-03.md` l.23). | The canon retires the list ("the motion-verb list (`MOTION_VERBS` …)", colometry-canon l.619; F l.154), yet the engine runs it as a21's interim detector. Basis of the membership (*sit, lift, fall, stay, remain, abide*): none found. Ask Stan: keep it as a witness-backed interim, or switch it off until C5 / w74 passes? |
| 3 | **a36**: a sentence-initial reason *For* joins a one-clause sentence before it | `bofm_decisions.py` l.1134–1175 (`for_job_join`); called at `bofm_generate.py` l.1121 (the generator, not seam_sim) | **ruling-only**, with a witness | a36 (DLa l.45; RL l.91 "in force") | "lets's do a" (TX l.1531), replying to Claude's a36 options at TX l.1512–1528. The DLa l.45 entry carries no words of Stan's. | none cited. F l.218: sentence-opening *for* "stand[s] (a22); no join-default … reaches them"; a36 reads "new sentence" by job (atu-method 1fad339). Skousen: 5 of 5 one-clause cases start a line at *For* (commit 9a673fd). | Skousen is against the join, 5 of 5. m119 lifts a21's join for reason clauses, and a36 *is* a21's join. Does m119 retire a36? The script's docstring calls the count "m119 item 4" (`a36_skousen_count.py` l.1). I found no text for item 4 in DLm or in commit 68d7135. The one-clause test is a stand-in for "explains that clause" [ours]. |
| 4 | **Mosiah 2:26 "And I,"**: a63 against S-g / m105 | a63 exempt from m40: S l.1294–1303; a63 +1 weight: S l.176, l.1865–1867; 2:26 anchor: S l.2405–2406; m105 bar: F l.26 | **ruling-only** on both sides, and the two rulings collide | a20 (DLa l.60), a63 (DLa l.69), a67 / w46 (DLa l.72); m105 (DLm l.117); m117 (DLm l.126); m121 (PDm l.31) | a63: "a63 - a" (DLa l.69). m105: "I recommend (a). … The cost is that long subjects with no aside lose their break. - agreed" (DLm l.117). m117: "i do not think bare names can stand alone; even if it's long, 'after i nephi' by itself just isn't an atu" (DLm l.126). | Quirk §17.68 p.1303 ("separate tone units") ✓; §17.80(c) ("repetition and expansion of the first noun phrase") ✓ on pdf 1330 = p.1312. Parry-2020 is on disk, and the audit found it "makes no claim about units" (F l.255). | **Not recorded as a decision anywhere I found.** F l.26 says "Never after a bare pronoun subject, by this seam or by S-c", but v5 Mosiah l.284 ships "And I," alone. F l.32: "This admits nothing of the a63 candidate". F l.249 lists a63 as "Candidate, not admitted". The engine misses Stan's "/ am no better" (`w37-sim-sheet-2026-12-02.md` l.37). seam.md l.96 names the clash as "m40 against readers-bofm a20" (pre-m105). PDm m121 covers only 2:26's *for*-clause. Needs its own a/m-ID. |
| 5 | **m37 (c)**: a bare verb never splits from the auxiliary it shares | S l.1090–1109 (returns a "[grammar]" tag, l.1109); −3 bare weight S l.172, l.1125–1126; F l.73, l.102 | **ruling-only** per F l.73, but the wiki audit grades it GRAMMAR | m37 (c) (DLm l.50, "All eight as recommended (same words)"); w46 (a′) narrowing (DLw l.60) | "for m36/37 we'll go w/your recs" (DLm l.49) | Quirk §13.53 p.949: the section is on pdf 967 = p.949 ✓ (heading only; the full quote was not re-read). GA l.31: "Shared-auxiliary series stays one line \| GRAMMAR support (was: OURS)". | The sources disagree. F l.73 (2026-12-03, under w65 (a)) says "a bar by Stan's ruling m37 (c), not by grammar". GA l.31 and the S l.1091–1092 comment say Quirk §13.53 grades it GRAMMAR. The code's "[grammar]" tag matches neither label cleanly. Which is the basis? |
| 6 | **m100**: the obligatory prepositional-complement bar and `PREP_VERBS` | S l.191–207 (list), l.233 `required_pp`, l.1213–1214 (bar); F l.40, l.61 | The bar itself: grammar (w46: "a verb with its required complement"). **The list's contents: none found** (tagged [ours]). | m100 (DLm l.112), delegation (m91); w55 (partitives) | none on the rule. DLm l.112 has no words of Stan's; it points to the m91 delegation: "A reminder of my overall objective: better, more granular line splits. … Make the correct decisions on anything open on your side (including m90) …" (DLm l.103) | none for the membership. S l.192–197: "[ours]: motion verbs' goal phrase, placement verbs' place phrase …"; F l.40: "calibrated before use (m23) with a known-bad case". | Which verb takes a required PP is answerable from a source (Quirk's prepositional verbs, ch.16), but none is cited. *say, give, pray, look, eat, drink* sit beside *put, set*. Only 2 Ne 8:23 calibrates it. The list overlaps R7_MOTION. |
| 7 | **m99**: a postmodifier on the last member may be shared (undecided, listed) | S l.1215–1224 | **ruling-only** (Claude under delegation); in practice a "do not split, list" | m99 (DLm l.111); F l.65 (the noun-phrase bar it sits under) | none on the rule; DLm l.111 cites "the delegation quoted at m91" | none | It is the [undecided] → v4 default (m41). Is the default to *hold* (no split) a ruling of Stan's, or Claude's? No basis is stated for holding rather than taking the break. |
| 8 | **w47 defining cues**: the `[ours]` head led by *that / those / such*; the a70 describes/identifies reader; a48 | S l.1251–1291 (that-relative l.1260–1261; `[ours]` head l.1262–1267; IDENTIFIED l.1268–1269); S l.69 (a70) | *that*-relative: **literature**. *those/such* head: **ruling-only, [ours]** (Claude under delegation). a70: a delegation + a procedure. a48: ruling. | w47 (DLw l.61); a70 (DLa l.77); a48 (DLa l.61); m94 (comma cue withdrawn) | w47: only the delegation ("A reminder of my overall objective …", DLw l.61). a70: "Make the correct decisions on your open items (including m40 and describe-vs-identify) in light of that objective, record them in bofm-pending-decisions.md, and proceed." (DLa l.77). a48: "a48 - approved per your rec" (DLa l.61). | Quirk §17.22 p.1258 "Zero cannot occur" ✓ (pdf 1276); §17.28 p.1264 "cannot usually be expressed" ✓; §17.3 heading on p.1239 ✓ (pdf 1257). The *those/such* cue has no source: DLw l.61 says it "is labeled [ours]". | The code's head set is wider than w47's: S l.1263–1265 add *these* and *same*, but w47 names only "a head led by that/those/such". The [ours] cue is a hard bar ("never overridden", F l.66). Under w65 an [ours] cue should be a weight. |
| 9 | **m80**: an aside broken off before is licensed after (class 1 (vii)) | S l.2230–2256 (`aside_end` l.2000); `SEAM_FORCE_CLOSE` off | **ruling-only** | m80 (DLm l.76), m45's (vii) | "order of work approved" (DLm l.76) | none. (vii) comes from the m45 audit's finding "the break after the aside is unregulated (Ether 2:1)" (`4-process/records/audit-m45-2026-12-01.md` l.21). | The inventory says "framework line not found". It is at **F l.227 and l.240**. (vii) bars every S-c aside (F l.227) with no literature. Under w65 it is a bar on a ruled basis. |
| 10 | **Backward containment guard** (m86 / m90 / w46) | S l.148–149 (`SEAM_BC`, `BC_REACH`=1), l.528 `bc_fails`, l.2303, l.2323; calibration l.2721–2733; F l.70, l.203 | **ruling-only** ([ours]); its tendency is graded | m86 (DLm l.95), m90 (DLm l.102), w46 (DLw l.60) | m86: "m86–m88 approved"; "grammar and syntax should absolutely remain on the matrix and can't be broken; my fear is we were claiming breaks were ungrammatical, when in reality we were using a 'only split at obvious clauses' rule" (DLm l.95). w46: "w46: a′" (DLw l.60; DLm l.102) | GA l.37: TENDENCY, Lambrecht p.108 (hedged), Givón-1995 p.329 (on disk; pages not opened). GA l.81–84: the reach "is the framework's own number". | A TENDENCY grade runs as a hard guard: the exception was carved out explicitly (w46; F l.70 "stays a guard"). w65 (a): a guard needs an "established" basis, and this one is graded tendency. Reach 1 is [ours]. |
| 11 | **w50** *save / except* after an absolute head; **w51** distributive absolute | w50: S l.1047–1069 (*but* = bar l.1066–1069; *save/except* = [undecided] l.1054–1064); `repair_save_clause` S l.723. w51: S l.1039–1046, l.2009 | w50 *but*-phrase: **literature**. *save / except* listed: literature (Quirk's indeterminacy). w51: Claude's analysis of literature ("[no seam]", not a bar). | w50 (DLw l.64), w51 (DLw l.65); delegation | the delegation only: "Make the correct decisions on anything open on your side in light of that objective, record them, and proceed" (DLw l.64). | Quirk §9.58 p.708 "of absolute meaning" ✓ (pdf 726); p.707 "exclusively, in postmodifying phrases" ✓ (pdf 725). §15.44 p.1102 ✓ (pdf 1120). §15.60 p.1124 ✓. §15.58 p.1120 and §6.50 p.382 on disk, not opened. | w51 is "Claude's analysis" (DLw l.65), with no ruling of Stan's. `repair_save_clause`: gold-scored "unknown" (inventory l.264). |
| 12 | **w54** `repair_frame_time`; **w60** supplementive participle (`SEAM_SUPPLEMENTIVE`) | w54: S l.749–768, l.359; D3b l.1873–1888; calibration l.2689. w60: S l.96, l.99, `participle_status` l.793–840, l.1140–1147 | w54 scoring: **literature**. The repair (a parse re-attachment): Claude's analysis. w60: **literature** for the criterion; the computable stand-in is [ours]. | w54 (DLw l.68); w60 (DLw l.74); a70-style readers | delegation only (DLw l.68, l.74). w60 also cites Stan's 18:21 reaction: "you're missing how structures and even specific words clue us in to seams" (DLw l.74) | Levinsohn-2000 §2.2 "points of discontinuity" ✓ (txt l.647); Chafe's "domain within which the main predication holds" ✓ (txt l.662). Quirk §15.60 p.1124 "SUPPLEMENTIVE CLAUSES" ✓ (pdf 1142); §15.61 p.1125 "generally cannot be postmodifiers" ✓ (pdf 1143). | The repair runs in the simulation only (S l.753), and the live parse is unchanged (a61). Its gold score is unknown. w60's three tests are [ours] (F l.25), and the two-reader verdicts stand in where test (2) holds. |
| 13 | **S-h adjunct-phrase seam (w52)**; **S-c *even*-phrase (w53)** | S l.50 (rank 0), l.286–340 (`extra_seams`), l.1893–1894 (EP-1 weight); F l.37–40 | S-h: **literature** for the break option; the weight condition and the rank are [ours]. w53: **ruling-only**, "Claude's design [ours], fitted to Stan's 18:9 mark". | w52 (DLw l.66), w53 (DLw l.67), m100 (DLm l.112) | delegation; plus Stan's reactions: "what have you against being baptized in the name of the Lord, / as a witness before him that ye have entered into a covenant with him," (DLw l.66); "...in all places that ye may be in, / even until death," (DLw l.67) | Levelt-1989 p.304 "are good options for a prosodic break" ✓ (pdf 322); p.385 "every major break option" ✓ (pdf 403); Marschall-2024 p.154 ✓; Scheppers-2011 p.198 ✓. | w52: "S-h's lowest rank is a design choice" and the T3(b) transfer is [ours] (DLw l.66). w53 rests on one mark of Stan's, and its relabel is in the log. |
| 14 | **m84**: a rhetorical-period member as line-taker (`SEAM_M84_*`) | S l.62–64 (switches), l.171 (−2), l.1170–1192; F l.100, l.242 | **literature** (a tendency) + a ruling. The three switches: **none found** (undecided). | m84 (DLm l.86; RL l.185 "in force \| pending") | "for m84, i want the ruling that loosens where line breaks can go; it is clear to me that there are too many 'not reflecting atus/atu parts'" (DLm l.86) | Marschall-2024 p.154 "qualified by at least one dependent" ✓ (pdf 173) | MEMBER_TEST, ADJ_COUNTS and PAIR_RULE are undecided (S l.1177 "none is decided here"), and the class is "Not yet admitted" (DLm l.86). The live defaults (line-taker / adjectives count / as-list) have no stated basis. |
| 15 | **m117**: a bare name in apposition to a subject never ends a line | S l.851 (`SEAM_M105_BARE` "0"), l.395–400; P l.109–110; F l.26 | **ruling-only** (held against the literature), with a witness | m117 (DLm l.126; RL l.254 "in force") | "i do not think bare names can stand alone; even if it's long, 'after i nephi' by itself just isn't an atu" (DLm l.126) | Quirk §17.68 is on record *against* it (DLm l.126; the p.1303 tone-unit sentence ✓). Skousen: "158 of 159 'I + Name' lines run on past the name" (DLm l.126). | Ruled, but the flag is off. The flip is gated on 6 held verses plus coverage gaps (DLm l.126); inventory D6. m118 is open. Force: "held with m105 until the gold pilot (w66 (6))". |
| 16 | **The generator's own breaks, kept by seam_sim without checking** | S l.6–7 docstring: "It starts from the published lines and only SPLITS (w37 is about lines too long; joins are not in its scope)" | **none found** | an architecture choice inside w37 (b) / a59; no ruling covers keeping old breaks unchecked | none about this. w37's context: "how long is too long should be a heavier weight" (DLw l.48); "w37 - b" (DLw l.48) | none | `2-evidence/generator-breaks-vs-grammar-bars-2026-12-03.md` l.3: "seam_sim checks only the breaks it makes itself; a break the generator made under older rules ships unchecked." There, 1,613 boundaries get no seam and 1,759 are bar-refused (l.20–21, 1,254 of them the speech-frame bar). Override classes: "taken: no seam (a generator break kept)" 62 breaks, with Skousen siding with the override 44 / 18 (`override-classes-2026-12-03.md` l.9). It is in no Decision-Log, Pending or Open-Work entry I found. Mosiah 2:26 "And I," (row 4) is one case. |

## Receipts

**1. a21 / m119 / w57 / w74**
- DLa l.32: `| **a21** | 2026-11-30 | **Approved:** a trailing reason or purpose clause (...) **joins its main clause by default** ... Derived from Stan's a19 marks and every one of his Mosiah 18 / 2:21 edits.` (none of Stan's words in the row)
- TX l.1031–1032: `**STAN:**` / `a21 - yes` (index.jsonl `bofm-3-220` → `repos-readers-bofm__06.md#2026-11-30T15:20:56.125Z`)
- DLm l.128: `**Ruled (a)** (Stan to atu-nlp-wiki, 2026-12-03: *"for m119, let's follow the literature and split in a more nuanced fashion"*; ...) **Finite trailing reason clauses (*for*, *because*): a21's join is lifted.** ... Rollout: behind a flag`
- S l.1749: `M119 = os.environ.get("SEAM_M119", "0") == "1"   # m119: a finite trailing reason clause is an ordinary clause seam`
- S l.1966: `join_openers = {"lest", "insomuch"} if M119 else {"because", "for", "lest", "insomuch"}`
- S l.2050: `W57D = os.environ.get("SEAM_W57D", "0")          # "0" off | "V1" | "V2"`
- DLw l.71: `**Ruled (d)** (Stan: "w57 - d"). Length is never a reason to split; it is a cost on keeping a line whole.`
- DLw l.86: `**Ruled (b):** a keep-reason (w57 (d)) counts only once its detector reaches precision of at least 0.90 **per opener** ... the purpose-clause call (56%) does not count yet` (Stan: "w74 - b")
- PDm l.28: `### m121 — [2026-12-03] Your earlier joins of a reason clause (Mosiah 26:17, 2:26) against m119's split`
- Page checks (pagecheck.py): `Ford-1993.pdf | 'separate units in their own right' | pdf 120 (printed 102)`; `'53%' | pdf 108 (printed 90)`. Givón pdf 357: `...346 Syntax boundary. The post-posed purpose ADV-clause is chain-medial, is intonationally merged with the main clause, and codes the motives of the subje...`

**2. R7_MOTION**
- S l.129–131: `R7_MOTION = {"go", "come", "depart", "return", "journey", "travel", "ascend", "descend", "march", "run", "walk", "flee", "retreat", "arise", "rise", "hasten", "pass", "wander", "tarry", "stay", "remain", "abide", "sit", "gather", "assemble", "lift", "fall"}`
- S l.134: `R7INF = os.environ.get("SEAM_R7INF", "1") == "1"   # ON. Not BOFM-R7 as a rule (its motion list is retired, framework §2 size l.154): this is a21's INTERIM detector ... (80% precision / 24% recall on AV gold, d643946)`
- S l.124–126: `[ours] scope, measured behind SEAM_R7INF` / `R7's own closed list (5-machinery/validators/colometry/validate_rule_07_inf_merge_ud.py MOTION_VERBS, = validate_rule_29_ud.py R7_MOTION_VERBS)`
- colometry-canon l.619: `*Retired (atu-nlp-wiki w57 (d) and w67 (a), Stan 2026-12-03):* ... the motion-verb list (`MOTION_VERBS` in the validators); and the 26-word cap as a fixed number`
- F l.154: `- **BOFM-R7 folds into one purpose keep-reason:** any main verb, finite or not, capped. Its motion-verb list and its "MUST split" retire.`
- w57d-purpose-call-on-gold l.23: `| AV 1611 | infinitives: R7's site test (motion verbs only) | 150 | 451 | 36 | 9 | 114 | 80% | 24% |`

**3. a36**
- DLa l.45: `| **a36** | 2026-11-30 | **(a) — a reason *for* is judged by its job, never by punctuation.** ... A *For* the parser starts a new sentence with joins the line before when that sentence is one clause ... In doubt it stands. From atu-method's m14 audit` (none of Stan's words)
- TX l.1530–1531: `**STAN:**` / `lets's do a`, after Claude's options at TX l.1512–1528 (`**One ruling needed: a36.** ... | **(a)** | Judge every *for* by what it explains ...`)
- `bofm_decisions.py` l.1134–1135: `def for_job_join(lines, verse_text, sentences, clause_count):` / `"""a36 (a): a reason "For" that the parser starts a new sentence with is judged by its job`
- commit 9a673fd: `after a one-clause sentence (a36 joins) Skousen starts a line in 5 of 5, and in the 1 other case too (calibrated on 2 Ne 9:20, a36's own example ...)`
- F l.218: `γάρ and a *for* that opens a new sentence head an independent sentence and stand (a22); no join-default or read-aloud join reaches them. Which kind a *for* is ... is decided by its job (a22)`

**4. Mosiah 2:26**
- F l.26: `Never after a bare pronoun subject, by this seam or by S-c ("and they, / having supposed …"), and never between a subordinate clause's bare pronoun subject and its verb ("save it / were"). These bars stand.`
- F l.32: `m40, m93, m97 and the bare-pronoun bar (S-g) decide as they stand. This admits nothing of the a63 candidate.`
- F l.249: `- **Candidate, not admitted — a reiterated subject with an apposition** (readers-bofm a63, Stan 2026-12-02: *"a63 - a"*; it keeps readers-bofm a20 and **narrows m40**).`
- v5 `08-mosiah-2020-sb-v5.txt` l.283–285: `2:26` / `And I,` / `even I, whom ye call your king, am no better than ye yourselves are; for I am also of the dust.`
- w37-sim-sheet l.37: `- mosiah 2:26 oral: 0/1 of Stan's breaks, 1 more; missed: am no better`
- seam.md l.96: `A clash between two ruled bars, such as m40 against readers-bofm a20 at Mosiah 2:26 (...), is a clash of rulings for Stan, not a grammar question.`
- S l.1294–1295: `# a63 (a), Stan 2026-12-02: a reiterated subject with an apposition ("And I, / even I, whom ye` / `# call your king, / am") is a named exception to m40 - the bar does not reach it`
- grep of PDm, wiki Pending, both Open-Work files for `a63|bare pronoun|a20`: only PDm l.31 (m121, the *for*-clause).

**5. m37 (c)**
- F l.73: `A bare verb never splits from the auxiliary or modal it shares with the verbs before it (Mosiah 2:21 "may live and move and do"). **This is a bar by Stan's ruling m37 (c), not by grammar.** Moved here from (a) on 2026-12-03 under w65 (a)`
- DLm l.49: `| **m36** | 2026-11-30 | **As recommended** (Stan: *"for m36/37 we'll go w/your recs"*)`; DLm l.50: `| **m37** | 2026-11-30 | **All eight as recommended** (same words).`
- GA l.31: `| Shared-auxiliary series stays one line | GRAMMAR support (was: OURS) | same passage: predication coordination, not two clauses |`
- S l.1091–1092: `# atu-method m91 rev 2: a bare verb sharing the first verb's auxiliary is one predication (Quirk` / `# §13.53 p.949; graded GRAMMAR by the guard audit)`; S l.1109: `return "[grammar] a bare verb is cut from the auxiliary it shares (live / and move)"`
- Quirk pdf 967: `... 13.53 where there is no overt subject, this construction could be equally described as a coordination eitherof clau...`

**6. m100 / PREP_VERBS**
- S l.191–197: `# framework §2 step 1 S-h (m100, 85969a3): the closed BoFM list of verbs that take a prepositional` / `# complement. The same list feeds the obligatory-prepositional-complement bar (§2 step 2 (a)). [ours]:`
- S l.1213–1214: `# framework §2 step 2 (a), m100: a listed verb's prepositional complement (PREP_VERBS)` / `return "[grammar] an obligatory prepositional complement is cut from its verb (put it / into the hand)"`
- DLm l.112: `**Decided by Claude under Stan's delegation** (the delegation quoted at m91)`; DLm l.103 (m91): `(Stan, 2026-12-02: *"A reminder of my overall objective: better, more granular line splits. ... Make the correct decisions on anything open on your side (including m90) in light of that objective, record them in bofm-pending-decisions.md, and proceed."*)`
- proposal-m100 l.92: `| Guard (b)1: verbs with an obligatory place phrase (*put*, 2 Ne 8:23) would open S-h | Adopted: the list includes them; ... a missing verb is a calibration defect and the bar holds |`

**7. m99**
- S l.1216–1224: `# ... Whether a postmodifier on the` / `# last member is shared the words cannot tell ("the feelings of his heart and the Spirit of the` / `# Lord") - unsplit, listed (m41)` ... `return "[undecided] a postmodifier on the last member may be shared by the first (a ruler / and a king over this people; v4)"`
- DLm l.111: `| **m99** | 2026-12-02 | **Decided by Claude under Stan's delegation** (the delegation quoted at m91)`

**8. w47 / a70 / a48**
- S l.1262–1267: `# rev 4: a w47 defining cue is never overridden by a describes call - a head led by` ... `(by[k].form or "").lower() in ("that", "those", "such", "same", "these") and (by[k].deprel or "") == "det"` ... `return "[ours] a head led by that / those / such is defined by its clause (w47)"`
- DLw l.61: `*Defines* (a bar): a *that* or zero relative, *when/where*, a head led by *that/those/such*. ... the *those/such* head cue is labeled [ours]` (Origin: `*Stan's delegation*`)
- DLa l.61: `**Ratified as drafted** (Stan: *"a48 - approved per your rec"*)`
- Quirk pdf 1276 contains `Zero cannot occur` (p.1258); pdf 1282 `cannot usually be expressed` (p.1264).

**9. m80**
- S l.2236–2238: `# atu-method m80 / framework §2.1 as ratified (c80cf37): the break after the aside must be` / `# LICENSED (grammar allows it) whether or not it is taken - step 3's score decides.`
- F l.240: `(vii) the break after it passes too: the aside ends its sentence or ends at a licensed break whose next line passes §2.1, and neither line carries a constituent of the other's phrase (Ether 2:1 fails).`
- DLm l.76: `**As recommended** (Stan: *"order of work approved"*): adopt m45's revised text`
- audit-m45 l.21: `the **break after** the aside is unregulated (Ether 2:1).`

**10. Backward containment**
- S l.148: `BC = os.environ.get("SEAM_BC", "1") == "1"                  # m90 backward containment guard`; S l.529: `"""m90 backward containment (framework §2 step 2 (b), [ours], reach 1)`
- F l.70: `**(b) Backward containment** (`[ours]`) stays a guard (m86, m90). Its reach is a tuned number.`
- DLw l.60: `**Exception:** backward containment stays a guard as ruled in m86, tagged [ours], with its reach tuned in the simulation (atu-method m90).`
- GA l.37: `| Backward containment (37, fn9) | TENDENCY | Lambrecht p.108, hedged ... Givón-1995 p.329 |`; GA l.84: `- A one-line reach is the framework's own number.`

**11. w50 / w51**
- S l.1066–1069: `# the hard bar stays only for "but" + a phrase after an absolute head` ... `return "[grammar] an exception phrase is cut from its absolute head (none … / but the Lord; w50)"`
- S l.1046: `return "[no seam] inside a distributive absolute (every one / according to …; w51)"`
- Quirk pdf 725: `Except and excepting function normally, and [but] exclusively, in postmodifying phrases`; pdf 726: `must contain a determiner or indefinite pronoun of absolute meaning`; pdf 1120: `Clauses of exception 15.44`.

**12. w54 / w60**
- S l.750–753: `"""w54 (atu-nlp-wiki cda1397): in "it came to pass + a fronted time frame + clause" the parse hangs` ... `Re-attach it, in` / `this simulation only (the live parse is a61's matter)."""`
- Levinsohn-2000.txt l.647: `One device that is used at points of discontinuity is the placement of an appropriate constituent at the beginning of the clause`; l.662: `sets a spatial, temporal or individual domain within which the main predication holds.`
- S l.794–795: `"""w60 / framework §2 step 1: a participle clause after its verb. ... "S-a" when all three [ours] supplementive tests hold; else "review".`
- Quirk pdf 1142: `Adverbial participle and verbless clauses without a subordinator are SUPPLEMENTIVE CLAUSES`

**13. S-h / S-c even**
- S l.50: `RANK = {"S-a": 3, "S-g": 2, "S-h": 0}   # S-h lowest (wiki w52)`
- DLw l.66: `S-h's lowest rank is a design choice, since Levelt's options are cumulative factors, not a ranking.`
- DLw l.67: `The classification is relabeled ***Claude's design*** [ours], fitted to Stan's 18:9 mark, not a finding.`
- pagecheck: `Levelt-1989.pdf | 'are good options for a prosodic break' | pdf 322`; `Scheppers-2011.pdf | 'already occupied by another item' | pdf 216 (printed 198)`; `Marschall-2024.pdf | 'qualified by at least one dependent' | pdf 173 (printed 154)`

**14. m84**
- S l.1176–1177: `# / and their covenants"). The questions m84's class-2 redraft has still to settle are switches` / `# (MEMBER_TEST, ADJ_COUNTS, PAIR_RULE), run side by side - none is decided here:`
- DLm l.86: `**Not yet admitted:** the m81 gate still holds`

**15. m117**
- S l.851: `M105_BARE = os.environ.get("SEAM_M105_BARE", "0") == "1"   # a bare-name apposition opens no resumption seam`
- DLm l.126: `Skousen agrees (1 Ne 16:1 one line; 158 of 159 "I + Name" lines run on past the name), against Quirk §17.68 on the record. Force: ruled (w65), held with m105 until the gold pilot (w66 (6)). ... The flag flips only after the engine fixes for the 6 held verses`

**16. Generator breaks**
- S l.6–7: `It starts from the published lines and only SPLITS (w37 is about lines too long; joins are not in its` / `scope).`
- generator-breaks-vs-grammar-bars l.3: `seam_sim checks only the breaks it makes itself; a break the generator made under older rules ships unchecked. Measurement only, no fixes.`; l.20: `- **1,613 boundaries are where the engine opens no seam**: breaks the generator made that the w37 engine would never make.`
- override-classes l.9: `- **taken: no seam, a generator break kept** (62 / 54). ... (class 2, generator breaks unchecked). Skousen sides with the override 44 / 18.`
- grep of DLa, DLm, PDm, DLw, wiki Pending and both Open-Work files for `bar_audit|1,613|1613|generator-breaks`: no hits.

**find_reference.py** (`python find_reference.py quirk ford givon levelt marschall scheppers levinsohn chafe parry gesenius croft nasselqvist`), abridged to the `atu-nlp-wiki/raw` hits:
```
shelves: 21 searched · 4328 files
calibration — must pass before this tool may report
  [PASS] 'blass|bdf' found=True (want True)
  [PASS] 'quirk' found=True (want True)
  [PASS] 'zz-phantom-grammar-zz' found=False (want False)
       2.9 MB  C:\Users\bibleman\work\atu-nlp-wiki\raw\Chafe-1988.pdf
      16.0 MB  C:\Users\bibleman\work\atu-nlp-wiki\raw\Chafe-1994-complete.pdf
       5.3 MB  C:\Users\bibleman\work\atu-nlp-wiki\raw\Ford-1993.pdf
      39.5 MB  C:\Users\bibleman\work\atu-nlp-wiki\raw\Gesenius-1910.pdf
       7.7 MB  C:\Users\bibleman\work\atu-nlp-wiki\raw\Givon-1995.pdf
       1.9 MB  C:\Users\bibleman\work\atu-nlp-wiki\raw\Givon-2001a.pdf
     134.7 MB  C:\Users\bibleman\work\atu-nlp-wiki\raw\Levelt-1989.pdf
       0.9 MB  C:\Users\bibleman\work\atu-nlp-wiki\raw\Levinsohn-2000.txt
      14.5 MB  C:\Users\bibleman\work\atu-nlp-wiki\raw\Marschall-2024.pdf
       0.6 MB  C:\Users\bibleman\work\atu-nlp-wiki\raw\Nasselqvist-2015.pdf
       0.0 MB  C:\Users\bibleman\work\atu-nlp-wiki\raw\Parry-2020.pdf
     196.8 MB  C:\Users\bibleman\work\atu-nlp-wiki\raw\Quirk-1985.pdf
       7.4 MB  C:\Users\bibleman\work\atu-nlp-wiki\raw\Scheppers-2011.pdf
       16.9 MB  C:\Users\bibleman\Downloads\Syntactic categories and grammatical relations _ the -- William Croft ... 1991 ....pdf
```
The search for Lambrecht and Givón-1995 p.329 (row 10) was not re-run for its page. The page-check scripts are in this folder (`pagecheck.py`, `pagecheck2.py`).
