# w65 basis column: engine CONSTANTS (group A), 2026-12-03

S = `readers-bofm/5-machinery/scripts/seam_sim.py`; P = `seam_probe.py`; F = `atu-method/1-method/framework.md`;
DLa / DLm / DLw = the readers-bofm / atu-method / atu-nlp-wiki `bofm-decision-log.md`. All line numbers read this session.
Read-only: no repo file was edited.

## Table

| # | constant (value) | file:line | basis type | source / ruling ID | verbatim quote (file:line) | where the number came from |
|---|---|---|---|---|---|---|
| 1 | `MIN_SIDE = 3` (3-word floor) | S 59; used S 1847 (`return None, 0, ["a side under 3 words"]`), S 1912 (w48 all-or-none) | **none found** (the literature citation does not support it) | docstring cites Nasselqvist-2015 p.130; a18 mentions a "3-word floor" for one class | S 23 "a side under 3 words (Nasselqvist-2015 p.130)". Nasselqvist p.130: Lee and Scott "include cola of exceptionally short length, no more than 3-5 syllables". p.129: "Examples of commata comprise 3-9 syllables"; "acceptable length … includes cola of 7-30 syllables". DLa 30 (a18): "(grammar-tested, never by the comma; 3-word floor)" | Introduced in d5681c9 (2026-12-02), the first commit of the simulation. Its only message does not explain it. **Nasselqvist counts Greek syllables, not English words.** His "3" is the low end of a *comma* (3–9 syllables), so it describes what a comma is; it sets no floor for a line. Nothing on p.129–130 gives a word count. a18's row uses the phrase inside one ruling (amplifier resumption) but quotes no Stan words for the number. F 121 lists "too short" as a step-3 counterforce, not a bar. |
| 2 | `OUTER = 25` (outer bound) | S 59; used S 183 (`if n > OUTER: return None # forced`), S 1596 | **literature + conversion (ours)**, adopted by **ruling w37 (b)** | Marschall-2024 p.147 L2 (on disk, see Receipts); w37 | Marschall p.147: "L2: Côla do not extend beyond 35 syllables (= acceptable length)." DLw 48 (w37): "An outer bound, Marschall's L2 (35 syllables, about 25 words), forces a split"; Stan: "w37 - b". Matrix (`atu-nlp-wiki/wiki/boundary-decision-matrix.md` 47): "w37 adopts it as the outer bound (about 25 English words, Claude's estimate)" | The 35 is Marschall's (Greek syllables). The **35 → 25 words conversion is Claude's estimate** (matrix l.47). Caution: 25 is also Marschall's T1 *syllable* upper bound on the same page ("between 7 and 25 syllables"); the code's 25 is words. |
| 3 | `THRESHOLD = 5` | S 59; used S 2135, 2140, 2221, 2225 | **chosen** | the docstring calls it a starting value; F 127 calls it calibration; no sweep recorded | S 33–34: "The weights, the curve and the threshold are starting values [ours], to be fit on Stan's own lines (ANCHORS) - nothing here is a finding." F 127: "Weights, curve and threshold are per-corpus calibration starting points". DLm 104 (m92) only uses it: "scores 3 + 1 = 4, under the bar of 5" | Set in d5681c9 with no stated reason. m92 fitted the **curve** around it (row 4); I found no record that the threshold itself was swept. |
| 4 | pressure bands. **Code: oral 0/2/3** at 6/13/25; silent 0/1/3 at 13/19/25 | S 53 (`BANDS`), S 56–58 (`SEAM_ORAL`), S 182–188 (`pressure`). **The docstring is stale:** S 29 says oral "1 to 13" | **calibration** (oral middle value) + **ruling** w40 (oral band governs) + **literature** for the band ideas (Chafe-1988 pp.407, 411) + **chosen** (19, the silent middle step) | m92 (Claude, delegated); w40 (Stan); Chafe-1988 (on disk) | S 51–52: "oral 0/2/3 (atu-method m92, 2026-12-02): of 0/1/3, 0/2/3 and 0/2/4, the finest that keeps every must-not and a19 join (0/2/4 split Hel 8:26 "and your fornication")". DLw 51 (w40), Stan: "for now, i envision our primary target audience as children/non-native english readers". F 131: "oral (Chafe-1988 p.407, about 4.5–6.6 words per unit) and silent (p.411, about 9.4–10.6)". wiki `seam.md` 145: "***Claude's design:*** pressure begins past the oral band (about 6 words), stays weak through the silent band (to about 13)" | **6**: the top of Chafe's read-aloud range (4.5–6.6). **13**: Claude's design. It may echo Chafe-1988 Table 1's highest punctuation-unit mean, 13.3 (wiki `chafe-1988-punctuation-prosody.md` 75), but no record ties the two. **19**: no record. **25**: row 2. **Pressure 0/1/3**: d5681c9, chosen. **Oral 2** (in place of 1): m92's sweep of three curves, recorded only in the S 51–52 comment and commit 4f9448c; no evidence file. Anchors are Stan's lines (m92). |
| 5 | `JD_ONSET = 14` | S 84; used S 2218 (`need = 1 if (JD_LOW and text_words > JD_ONSET) else 2`) | **calibration** on Skousen's lineation (p95), adopted as a ceiling by **ruling w36 (b)**; F keeps it as the cap | `length_scrutiny.py`; `2-evidence/length-scrutiny-2026-12-01.md`; w36; F 135 | `2-evidence/length-scrutiny-2026-12-01.md` 6: "Ceiling: **14 words** — the 95th percentile of the witness's 28875 sense-lines (Skousen, local; only this number is kept)". `matrix_pass.py` 38: "CEILING = 14 # length_scrutiny.py, 2026-12-01: p95 of the witness's sense-lines". DLw 47 (w36), Stan: "w36 - b, plus the parse repair and let's get the audit?". F 135: "never past the corpus's calibrated ceiling under w36 (BoFM: 14 words)" | **14 = the 95th percentile of Skousen's sense-line lengths.** w36 names "the language's ceiling" but not the number. History: 132b66f adopted 13 (Mosiah 26:17's 13-word line holds), and 05a652c moved it "back to the canon's 14". The S 80–82 comment still says "past 13 words" (stale). |
| 6 | `W57D_STRONG = 13` | S 2051; used S 2145 | **ruling names the concept, not the number**; the 13 is the silent-band edge (row 4, Claude's design) | w57 (d); the comment cites w40 | S 2051: "# w40's strong point, about 13 words". **w40 (DLw 51) contains no 13**: it says "pressure from about 6 words". F 143: "a line past the silent band (about 13 words)". DLw 71 (w57), Stan: "w57 - d" | The comment's attribution is wrong: the "about 13" is the silent band's top (row 4), which is Claude's design. w57 (d) names a "strong point" but no number. It is inert at the default `SEAM_W57D=0`. |
| 7 | `W57D_CEIL = 25` | S 2052; used S 1742, 2151 | **ruling** (the concept) + row 2 (the number) | F 157 (w57 (d)) | S 2052: "# a keep-reason's ceiling; 25 = the outer bound". F 157: "The outer bound is the ceiling past which no keep-reason holds." | It equals OUTER (row 2). Inert at default. |
| 8 | `W57D_PURPOSE_CEIL`. **Code default 25, not 17** | S 2053: `int(os.environ.get("SEAM_W57D_PURPOSE_CEIL", str(W57D_CEIL)))`; used S 2151 | **calibration** (17, on Stan's lines), but **not set as the default** | m119 item 2; `2-evidence/m119-purpose-ceiling-2026-12-03.md` | evidence 17–19: "**The finest setting that holds every anchor is 17.** It is pinned from below by Stan's 18:32 (17 words, joined) and from above by his pilot splits (18 and 20)." DLm 128 (m119), Stan: "for m119, let's follow the literature and split in a more nuanced fashion"; ruling text: "his marks put the ceiling below 18" | The sweep (13–16 refuse, 17 passes) is recorded in the evidence file and in cccc7e9 ("Default off"). **The code falls back to W57D_CEIL = 25**, so 17 applies only when the environment variable is set. The evidence notes a conflict with Stan's w57 remark that 18:12 and 18:26 "feel correctly fused" (l.21). Inert at `SEAM_W57D=0`. |
| 9 | `R7_CAP = 26` | S 133; used S 1742: `if len(jw) - frame_words(jw) > (W57D_CEIL if W57D != "0" else R7_CAP)` | **calibration on one anchor**, and the units do not match | ec20b4b; anchor Mosiah 18:7 | S 133: "(Mosiah 18:7, an anchor, is 26)". ec20b4b: "held lines capped at 26 words". F 157: "The outer bound is the ceiling past which no keep-reason holds." | **26 is 18:7's total word count** (v5 line: "And it came to pass after many days … to hear the words of Alma.", 26 words). The cap, however, is compared against **counted words** (frame removed: 21 for this line). So the cap sits 5 words above the anchor that justifies it, and 1 word above the outer bound (F 157). |
| 10 | `A73_PEN = 4` | S 2054; used S 2189 | **chosen**, with a pass check | w66 (1) (Stan: "for w66, we'll go w/your recs") rules a73 a strong default; no number | `2-evidence/w57d-simulation-2026-12-03.md` 17: "a line ending on the frame scores −4 instead of being barred (`SEAM_A73_PEN`). The four a73 calibration verses still pass." DLw 80 (w66): "(1) **b**: a73 holds as a strong default, not a grammar bar" | Introduced in 2b7a325. No sweep is recorded; only a check that the 4 calibration verses pass at 4. Inert at default (at `W57D=0`, a73 is a hard skip, S 2181). |
| 11 | `BC_REACH = 1` | S 149; used S 2320 (`k0 = j - BC_REACH`); assertion S 2729 | **calibration** (must-find + anchors) under **ruling** w46 (a′) / m92 (4) | m90 → w46; m92 (4); commit 560101a | F 70: "Its reach is a tuned number." DLw 60 (w46), Stan: "w46: a′"; ruling text: "with its reach tuned in the simulation (atu-method m90)". DLm 104 (m92 (4)): "it may not bar a break in Stan's own lines". 560101a: "2 Ne 7:4 is refused only at reach 1, so reach 1 stays (the largest that keeps the must-find). All anchors and a19 joins hold at every reach." | Swept over reaches 1–3 in 560101a. Recorded in the commit message and the S 2729 assertion; I found no evidence file. |
| 12 | `RANK = {"S-a": 3, "S-g": 2, "S-h": 0}`; base `max(rank, 1)` | S 50; S 1861–1862; primary sort key S 2194 | **literature for the order** (Levelt-1989 p.304) + **ruling** w52 for S-h last; **the numbers are chosen** | w52 (Claude, under Stan's delegation); S-g retired by m105 | DLw 66 (w52): "S-h's lowest rank is a design choice, since Levelt's options are cumulative factors, not a ranking." F 37: "Lowest rank, a design choice: Levelt's options are for phonological phrases, and he names none of them "major"". Delegation, Stan: "Make the correct decisions on anything open on your side" | The order is Levelt-derived. The wiki's own audit says Levelt does not rank, so the order is ours too. The values 3/2/1/0 are chosen. S-g's 2 is inert: `SEAM_SG=0` (S 850). |
| 13a | join-default weight −2 | S 1968, S 1974 | **chosen** | d5681c9; no ruling names −2 | S 1968: `sc -= 2; why.append("join-default: reason / purpose (-2)" …` | Used only in the seam-ordering key and in reported strength. The take/hold decision at a join-default site counts positive signs (row 13b), not `sc`. |
| 13b | positive-sign need: 1 past `JD_ONSET`, else 2 | S 2218 | **ruling** w36 (b), restated by w37 (numbers in Claude's option, ruled by Stan) | w36, w37; F 133 | DLw 47 (w36): "a licensed, guarded join-default site splits when D3 + D4·w + D5 ≥ 1 (otherwise 2)"; Stan: "w36 - b, plus the parse repair and let's get the audit?". F 133: "the positive signs need reach only 1 instead of 2". Matrix 147: "The bands and the threshold are Claude's proposals, to be calibrated." | Claude's option text, ruled by Stan as written. |
| 14 | N=3 series cliff: conj siblings `>= 2` (+1, S 1898–1899); `series_member` `len(chain) >= 3` (S 1417). Pair bound `PAIR_N` default **0** (off); 6 is the ruled value | S 1417, 1898–1899; `PAIR_N` S 1426, used S 1546, 1576 | **cliff: ruling w46 tags it [ours]**, but its literature citation holds (Levelt p.386, on disk). **PAIR_N: calibration + ruling** (m108, N=6) | w46; F 90 cites Levelt-1989 p.386; m106/m108 | S 1899: "[ours] series of three or more (D4; the N=3+ cliff, w46) (+1)". DLw 60 (w46) lists "the N=3+ cliff" among OURS rules. wiki `guard-grounding-audit.md` 35: "N = 3+ cliff \| OURS \| searched "three or more" … no ground". **Levelt p.386 (PDF p.404):** "the succession of three or more constituents of the same type (the barbecue, the charcoal, and the icebox), which invites "listing intonation"--i.e., one intonational phrase per constituent." DLm 123 (m108), Stan: "m108 v2"; ruling: "a pair joins only under m106's size bound, N=6". `2-evidence/m104-m106-sim-deltas-2026-12-03.md` 39: "N = 5 fails 18:25 … N = 6, 7, 8 all hold 18:23" | Cliff at 3: Levelt p.386 states the three-or-more listing tendency, **which contradicts the wiki audit's "no ground"**. The +1 weight is chosen. PAIR_N: N=6 is the finest bound holding 18:25 (m92 rule). It is **off (0)** under m106/m108's failed audits; the S 1426 comment reads "6 = the measured bound". |
| 15 | other numeric constants that decide breaks | see the next section | | | | |

### Row 15: other numeric constants
| constant (value) | S line | basis |
|---|---|---|
| `W48 = 2` | 155 | **chosen** ("[ours] w48"); w48 names the direction, not 2 |
| `W["m84"] = -2` | 171 | direction: literature (Marschall T3(b) p.154, "TENDENCY"); value chosen |
| `W["bare"] = -3` | 172 | [ours] m37 (c) / m39; value chosen |
| `W["m40"] = -2` | 173 | [ours]; inert unless `SEAM_M40=weight` |
| `W["a67"] = +1`, `W["a63"] = +1` | 174, 176 | direction: Chafe-1994 p.118 / Quirk §17.68; values chosen |
| D4 weight `d4w`: +2 on a heightened-register pair, else +1 | 1420–1423 | ruling m102 / m47 (the register split); values chosen |
| w48 all-or-none −2 | 1918 | chosen ([ours]) |
| motivations +1 each (D3a, D3b, D5, interruption, new referent, own dependent); D6 −1; m101 −1; BOFM-EP-1 −1 | 1872–1950 | +1 per motivation is the docstring's (S 15) design; values chosen. m101's −1 is written in F 105 ("−1 (m101 …)") |
| `depth > 12` recursion stop | 2168 | **none found**. A line never splits past 12 levels of recursion |
| `p == 0` gives no split (lines ≤ 6 words oral, ≤ 13 silent) | 2168 | follows from row 4. Note: matrix l.92 says clause seams "keep framework step 3's default" below the oral band, but the code returns the line whole whatever the seam |
| `D4_CAL_BAD`, `A19_JOINS`, `ANCHORS_SPLIT`, `MUST_NOT` | 144, 2396–2427 | calibration sets (Stan's lines), not constants |
| P (seam_probe.py): only switches (`SEAM_W62`, `SEAM_SA_PRED`, `SEAM_M105_BARE`, `SEAM_SG`) and no numeric constant | P 35, 103, 110, 146 | none |

## Receipts

**Code (Grep/Read, this session)**
```
seam_sim.py:23   never         the veto list (seam_probe.vetoed); a side under 3 words (Nasselqvist-2015 p.130);
seam_sim.py:29   pressure      by band - oral: 0 to 6 words, 1 to 13, 3 to 25; silent: 0 to 13, 1 to 19, 3 to 25;
seam_sim.py:30                 past 25 words (Marschall L2) the best allowed seam is taken whatever its score
seam_sim.py:33 The weights, the curve and the threshold are starting values [ours], to be fit on Stan's own lines
seam_sim.py:50:RANK = {"S-a": 3, "S-g": 2, "S-h": 0}   # S-h lowest (wiki w52): ...
seam_sim.py:51:# oral 0/2/3 (atu-method m92, 2026-12-02): of 0/1/3, 0/2/3 and 0/2/4, the finest that keeps every
seam_sim.py:53:BANDS = {"oral": [(6, 0), (13, 2), (25, 3)], "silent": [(13, 0), (19, 1), (25, 3)]}
seam_sim.py:59:OUTER, THRESHOLD, MIN_SIDE = 25, 5, 3
seam_sim.py:84:JD_ONSET = int(os.environ.get("SEAM_JD_ONSET", "14"))   # the canon's BoFM ceiling (framework §2 size, w36); 17 was non-canonical (atu-method, 2026-12-02)
seam_sim.py:133:R7_CAP = 26                     # a held line past this many words drops the hold (Mosiah 18:7, an anchor, is 26)
seam_sim.py:149:BC_REACH = int(os.environ.get("SEAM_BC_REACH", "1"))       # lines back the antecedent may sit (m90: a tuned number)
seam_sim.py:155:W48 = 2                  # [ours] w48: a series already broken weights its other members toward a break
seam_sim.py:1417:    return len(chain) >= 3
seam_sim.py:1426:PAIR_N = int(os.environ.get("SEAM_PAIR_N", "0"))        # m106 (a): OFF after both audit lenses failed 35a8d00 (atu-method eae275f); 6 = the measured bound
seam_sim.py:1742:        if len(jw) - frame_words(jw) > (W57D_CEIL if W57D != "0" else R7_CAP):
seam_sim.py:1847:    if len(w1) < MIN_SIDE or len(w2) < MIN_SIDE:
seam_sim.py:1899:            sc += d4w(t, False); why.append("[ours] series of three or more (D4; the N=3+ cliff, w46) (+1)")
seam_sim.py:1968:        sc -= 2; why.append("join-default: reason / purpose (-2)" + ...
seam_sim.py:2051:W57D_STRONG = int(os.environ.get("SEAM_W57D_STRONG", "13"))   # w40's strong point, about 13 words
seam_sim.py:2052:W57D_CEIL = int(os.environ.get("SEAM_W57D_CEIL", "25"))       # a keep-reason's ceiling; 25 = the outer bound
seam_sim.py:2053:W57D_PURPOSE_CEIL = int(os.environ.get("SEAM_W57D_PURPOSE_CEIL", str(W57D_CEIL)))   # m119 item 2: the purpose join's own
seam_sim.py:2054:A73_PEN = int(os.environ.get("SEAM_A73_PEN", "4"))
seam_sim.py:2168:    if p == 0 or depth > 12:
seam_sim.py:2218:        need = 1 if (JD_LOW and text_words > JD_ONSET) else 2
```
`v5-published/08-mosiah-2020-sb-v5.txt` 2546: "And it came to pass after many days there were a goodly number gathered together at the place of Mormon, to hear the words of Alma." (26 words; 21 without "And it came to pass")

**Literature, `python atu-method/5-machinery/scripts/find_reference.py <regex>`** (each run: "shelves: 21 searched · 4328 files"; calibration [PASS] blass|bdf, [PASS] quirk, [PASS] zz-phantom-grammar-zz found=False)
```
"N[aä]sselqvist":  0.6 MB  C:\Users\bibleman\work\atu-nlp-wiki\raw\Nasselqvist-2015.pdf  (+ copies in Dropbox, segment-criticism-wiki, Zotero EVSTHQ3I)
"Marschall":      14.5 MB  C:\Users\bibleman\work\atu-nlp-wiki\raw\Marschall-2024.pdf    (+ copies)
"Chafe":           2.9 MB  C:\Users\bibleman\work\atu-nlp-wiki\raw\Chafe-1988.pdf; 16.0 MB ...\raw\Chafe-1994-complete.pdf (+ copies)
"Levelt":        134.7 MB  C:\Users\bibleman\work\atu-nlp-wiki\raw\Levelt-1989.pdf     (+ copies)
```
**Nasselqvist-2015, read via pdftotext.** PDF page 28 carries the printed header "130 … chapter 4":
```
The identification of common and acceptable intervals of cola length is an important corrective to the present
use of sound maps. Lee and Scott include cola of exceptionally short length, no more than 3-5 syllables.42 When
delimited with such brief spans the clauses become commata, which in turn cannot constitute lines but must be
combined with other commata or with a colon.
```
Printed p.129:
```
The common length of a colon is closer to 9-23 syllables; the acceptable length stretch even further and includes
cola of 7-30 syllables, yet in these cases a remark is made upon the unusual length.41 Examples of commata comprise
3-9 syllables, which results in only a small overlap between commata and cola.
```
**Marschall-2024, read via pdftotext.** PDF page 166 carries the printed header "2. Identifying Côla and Commata 147":
```
T1: Côla usually comprise between 7 and 25 syllables (= standard length).
L2: Côla do not extend beyond 35 syllables (= acceptable length).
```
**Levelt-1989, read via pdftotext.** PDF page 404 carries the printed header "Chapter 10 | 386":
```
An intonational phrase should ideally span some 2 seconds and range between | and 3 seconds.
... Another syntactic factor discussed in chapter 8 is the succession of three or more constituents of the same
type (the barbecue, the charcoal, and the icebox), which invites "listing intonation''--i.e., one intonational
phrase per constituent.
```
Chafe-1988 p.407 / p.411: the PDF was not opened this session. The quotes come from the wiki's footnotes (matrix l.223, l.278, "read from rendered page"): "the per-passage means run from 4.5 to 6.6 words"; "The mean length of the punctuation units created by the younger repunctuators was 9.4 words".

**Rulings and evidence (Grep/sed output lines, this session)**
```
DLa:30  | **a18** | ... (grammar-tested, never by the comma; 3-word floor). ...
DLa:84  | **a73** | ... (Stan, reading the preview: *"the AICTP breaks are wrong; ... not be part of the word count; this IS a grammar thing, in my mind"*)
DLw:47  | **w36** | ... ("w36 - b, plus the parse repair and let's get the audit?" ...). **Ruled (b):** ... splits when D3 + D4·w + D5 ≥ 1 (otherwise 2).
DLw:48  | **w37** | ... An outer bound, Marschall's L2 (35 syllables, about 25 words), forces a split. ... ("w37 - b")
DLw:51  | **w40** | ... "for now, i envision our primary target audience as children/non-native english readers; ..." ... (pressure from about 6 words; Chafe-1988 p.407)
DLw:60  | **w46** | ... **Ruled (a′):** "w46: a′". ... OURS rules ... the N=3+ cliff ... with its reach tuned in the simulation (atu-method m90).
DLw:66  | **w52** | ... S-h's lowest rank is a design choice, since Levelt's options are cumulative factors, not a ranking.
DLw:71  | **w57** | ... **Ruled (d)** (Stan: "w57 - d").
DLw:80  | **w66** | ... (Stan: "for w66, we'll go w/your recs") ... (1) **b**: a73 holds as a strong default, not a grammar bar
DLm:104 | **m92** | ... scores 3 + 1 = 4, under the bar of 5 ... (4) Backward containment's reach (m90, tuned in the simulation) is fitted to the same target
DLm:123 | **m108** | **Ruled V2** (Stan 2026-12-03: *"m108 v2"*). ... (2) Otherwise a pair joins only under m106's size bound, N=6.
DLm:128 | **m119** | **Ruled (a)** (Stan ...: *"for m119, let's follow the literature and split in a more nuanced fashion"*) ... his marks put the ceiling below 18
F:70    **(b) Backward containment** (`[ours]`) stays a guard (m86, m90). Its reach is a tuned number.
F:90    ... (ii) a series of three or more of the same type, coordinated or not (Levelt-1989 p.386).
F:127   Weights, curve and threshold are per-corpus calibration starting points (m86: ...)
F:131   - There are two bands: oral (Chafe-1988 p.407, about 4.5–6.6 words per unit) and silent (p.411, about 9.4–10.6).
F:135   - Each corpus fits it on its own witness, never past the corpus's calibrated ceiling under w36 (BoFM: 14 words).
F:139   - **Past the outer bound** (Marschall L2, 35 syllables, about 25 English words), a line must split ...
F:143   - a line past the silent band (about 13 words) that keeps a licensed, guarded seam unused, ...
F:157   - The outer bound is the ceiling past which no keep-reason holds.
matrix:47  ... w37 adopts it as the outer bound (about 25 English words, Claude's estimate).
seam.md:145 - ***Claude's design:*** pressure begins past the oral band (about 6 words), stays weak through the silent band (to about 13) ...
guard-grounding-audit.md:35 | N = 3+ cliff | OURS | searched "three or more" + coordinate/conjoin/clause, "chain of three", "length of chain": no ground |
length-scrutiny-2026-12-01.md:6 - Ceiling: **14 words** — the 95th percentile of the witness's 28875 sense-lines (Skousen, local; only this number is kept).
matrix_pass.py:38 CEILING = 14            # length_scrutiny.py, 2026-12-01: p95 of the witness's sense-lines
m119-purpose-ceiling-2026-12-03.md:17 **The finest setting that holds every anchor is 17.** It is pinned from below by Stan's 18:32 (17 words, joined) and from above by his pilot splits (18 and 20).
w57d-simulation-2026-12-03.md:17 - **a73 as a strong default:** a line ending on the frame scores −4 instead of being barred (`SEAM_A73_PEN`). The four a73 calibration verses still pass.
m104-m106-sim-deltas-2026-12-03.md:39 **Step 4.** N = 5 fails 18:25 ("to worship the Lord their God" is 6 words); N = 6, 7, 8 all hold 18:23
```
**Commits, from `git log -S` in readers-bofm**
```
d5681c9 2026-12-02  introduces MIN_SIDE, "OUTER, THRESHOLD", BANDS oral (13, 1), the Nasselqvist citation, join-default -2
4f9448c 2026-12-02  "... oral curve 0/2/3 per m92 (0/2/4 split Hel 8:26) ..."; introduces W48 = 2
132b66f 2026-12-02  "join-default threshold of 1 in lines past 13 words ADOPTED after measurement (... Mosiah 26:17's line is 13 words ...)"
05a652c 2026-12-02  "... JD onset back to the canon's 14 ..."
560101a 2026-12-02  "... 2 Ne 7:4 is refused only at reach 1, so reach 1 stays (the largest that keeps the must-find). All anchors and a19 joins hold at every reach."
ec20b4b 2026-12-03  "... held lines capped at 26 words ..."
2b7a325 2026-12-03  introduces A73_PEN = 4 (ship commit; no reason for 4 in message)
cccc7e9 2026-12-03  "... 13-16 refuse (his 18:32, 17 words, must stay joined), 17 passes ... Default off."
```
