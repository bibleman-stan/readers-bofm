# atu-method's parse-audit pilot as a proposed overlay: the line diff, and the engine rules its conventions touch

**Input.** atu-method `2-evidence/parse-audit/runs/pilot-2026-12-05-confirmed.json` (6d658d3): 380 adjudicated corrections in five chapters (2 Ne 24, 2 Ne 33, Ether 13, 3 Ne 5, 3 Ne 19), all passing the tree gate, a61-shaped plus `upos`.

**How it was run.** Read-only: nothing was folded, and `publish_edition` refuses `SEAM_L2_OVERLAY`.
- The corrections were run as `SEAM_L2_OVERLAY`. `apply_a61`'s L2 path now also sets `upos` when an entry carries it (this commit; simulation only).
- The engine ran with the shipped flags, compared with a default run.

## (a) The line diff

| Band | Verses | Breaks added | Breaks removed | Skousen: toward / away |
|---|---|---|---|---|
| oral | 32 | 27 | 18 | 26 / 19 |
| silent | 22 | 17 | 14 | 20 / 11 |

Every changed line, before and after, both bands, is in `parse-audit-pilot-lines-2026-12-05.txt`. Skousen's lines are in Stan's private folder (`reviews/parse-audit-pilot-skousen-*`).

Read in full (oral). Lines to look at first:
- **2 Ne 33:10 loses a reason split:** "ye will believe in these words, for they are the words of Christ" joins. That is the causal-*for* convention (b2 below): m119 (a) splits a finite reason clause.
- **2 Ne 33:13 joins "and all ye ends of the earth, I speak unto you …".** Once the address members are read as address, the last member stays with its clause (FW-ADDRESS / m65). Whether the members may split from each other is w115 (c2), which is not built.
- **2 Ne 33:7 joins "great faith in Christ that I shall meet …"**: the *that*-clause re-read as the content of *faith*.
- **The 2 Ne 24 (Isaiah) lines** now split at the corrected clause seams ("Since thou art laid down / no feller is come up"; "Howl, O gate; / cry, O city"). Skousen toward.

## (b) Engine rules that key on the five conventions

1. **"it came to pass that": the clause hangs on *come*, not *pass*.**
   - `seam_sim.py` l.312-314 (the required-phrase list's "come to pass" chain) and l.2066-2069 (`frame_pass` in `grammar_bar`) accept either hang.
   - l.1237 `repair_frame_time` tests `pass` as `xcomp`.
   - l.2858 (the W104 test) reads *come* with a *pass* below it.
   - **At risk:** `bofm_v1_fabric.py` l.206-218, whose AICTP that-clause finder looks for the that-clause as ccomp of *pass*. If the clause moves to *come*, it finds nothing. `bofm_generate.py` l.1064 tests the verb set ⊆ {come, pass} (either hang).
2. **Causal *For*: mark/SCONJ against cc/CCONJ.**
   - `seam_sim.py` l.617 (M119 R2) accepts SCONJ or CCONJ, and mark or cc.
   - `_m119_site` (l.3666ff) keys on the word form, but excludes a *for* the parse tags ADP (R1).
   - **At risk:** `boundary_matrix.py` l.65 / l.162 count *for* only as a subordinator or clause adverb, never as cc, so a cc reading drops D3 (c).
   - 2 Ne 33:10's lost split above is the live symptom. Trace it before the full run.
3. ***neither* as cc.** `STRANDED_END` (l.764) is form-based and safe.
   - **At risk:** the seam type. When a correction turns a clause's parataxis into conj (2 Ne 33:1 "neither am I mighty": parataxis → conj), `seam_probe` (l.31 CLAUSAL includes parataxis; conj is S-b) moves the seam from S-a to S-b member, so it takes list weights. That is the CLAUSE_SEAM_TYPED_AS_MEMBER class.
   - The m107 / own-subject guards (`_chain` l.2449, `clause_conjunct_subject` in `seam_probe` l.88) catch a conjunct with its own subject, but not one without.
4. ***insomuch that* as a fixed mark.**
   - `seam_sim.py` l.506-515 (the CANDS insomuch part) reads *insomuch* as the word before the marker.
   - l.2878-2889 (complement test) checks *insomuch* as a mark OR as an advmod of the verb.
   - `bofm_generate.py` l.894 is form-based. A mark + fixed reading keeps l.2878 and drops the advmod branch at l.2889. Check that the result clause is still no complement.
5. **conj attached to the FIRST conjunct (UD) rather than chained.**
   - Robust: `_chain` (l.2449) follows conj up to the root, and the pair rule's `len(chain) == 2` (l.2485) reads both shapes.
   - **At risk:** every count over a head's direct conj children:
     - the w48 pool and `is_member` count (`kids[hh]`, l.3890ff);
     - "series of three or more";
     - D4 `parallel_member`'s run (l.2390, `kids[g]` with the same deprel);
     - `_w84_series`.

     First-conjunct attachment raises these counts where Stanza chained, so series weights fire more.
