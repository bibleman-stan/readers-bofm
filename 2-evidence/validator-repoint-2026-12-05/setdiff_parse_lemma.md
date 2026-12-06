# Per-violation comparison — deployed text vs candidate

Candidate: `C:\Users\bibleman\repos\readers-bofm\.claude\worktrees\validator-repoint\data\text-files\v5-published`. Parse, deployed side: `data/parses/llm-direct`; candidate side: `data/parses/v0-cache-conllu`. Produced by `5-machinery/scripts/violation_diff.py` (decision a7). *count* = the validator's own total; *records* = individual violations captured; *new* / *cleared* = violations present only in the candidate / only in the deployed text (line numbers ignored).

| validator | how pointed | count deployed | count candidate | records dep | records cand | new | cleared |
|---|---|---:|---:|---:|---:|---:|---:|
| validate_line_final_tokens.py | v2dir | 3 | 3 | 3 | 3 | 0 | 0 |
| validate_line_final_ud.py | env | 1 | 6 | 1 | 6 | 5 | 0 |
| validate_rule_12_compound_verb.py | v2dir |  |  | 18 | 18 | 0 | 0 |
| validate_rule_20_ud.py | env | 59 | 37 | 59 | 37 | 10 | 32 |
| validate_canon_retirement_residue.py | docs | 0 |  | 0 | 0 | 0 | 0 |
| validate_compound_coord.py | v2dir | 52 | 52 | 52 | 52 | 0 | 0 |
| validate_compound_coord_ud.py | env | 7 | 7 | 42 | 64 | 32 | 10 |
| validate_doc_pointers.py | docs | 68 |  | 0 | 0 | 0 | 0 |
| validate_ep_01_according_to_ud.py | env | 77 | 88 | 77 | 88 | 43 | 32 |
| validate_frame_predication_merges.py | v2dir | 176 | 176 | 176 | 176 | 0 | 0 |
| validate_frame_predication_merges_ud.py | env | 12 | 7 | 47 | 88 | 69 | 28 |
| validate_participial_phrases.py | corpusdir |  |  | 328 | 328 | 0 | 0 |
| validate_polysyndetic_verb_chain_ud.py | env | 131 | 151 | 192 | 213 | 52 | 31 |
| validate_rule_01_ud.py | env | 0 | 0 | 3 | 0 | 0 | 3 |
| validate_rule_05_ud.py | env | 187 | 213 | 187 | 213 | 112 | 86 |
| validate_rule_06_ud.py | env | 38 | 34 | 38 | 34 | 20 | 24 |
| validate_rule_07_inf_merge_ud.py | env | 64 | 59 | 46 | 51 | 12 | 7 |
| validate_rule_07_ud.py | env | 131 | 115 | 131 | 115 | 34 | 50 |
| validate_rule_10_ud.py | env | 36 | 39 | 36 | 39 | 11 | 8 |
| validate_rule_10_verb_do_split.py | v2dir | 3 | 3 | 3 | 3 | 0 | 0 |
| validate_rule_15_vocative.py | corpusdir | 14 | 14 | 14 | 14 | 0 | 0 |
| validate_rule_16_aictp_dangling_that.py | v2dir | 0 | 0 | 0 | 0 | 0 | 0 |
| validate_rule_16_ud.py | env | 1 | 0 | 2 | 0 | 0 | 2 |
| validate_rule_17_complement_integrity.py | v2dir | 12 | 12 | 12 | 12 | 0 | 0 |
| validate_rule_17_ud.py | env | 56 | 56 | 56 | 56 | 21 | 21 |
| validate_rule_18_fixed_idioms.py | v2dir | 0 | 0 | 0 | 0 | 0 | 0 |
| validate_rule_18_ud.py | env | 1 | 0 | 1 | 0 | 0 | 1 |
| validate_rule_18a_patriarch_triad.py | v2dir | 4 | 4 | 4 | 4 | 0 | 0 |
| validate_rule_19_ud.py | env | 74 | 78 | 3000 | 3151 | 378 | 227 |
| validate_rule_21_ud.py | env | 11 | 8 | 11 | 8 | 5 | 8 |
| validate_rule_23_date_colophon.py | v2dir | 0 | 0 | 0 | 0 | 0 | 0 |
| validate_rule_23_ud.py | env | 7 | 0 | 7 | 0 | 0 | 7 |
| validate_rule_26_ud.py | env | 0 | 1 | 0 | 1 | 1 | 0 |
| validate_rule_27_insomuch_that.py | v2dir | 81 | 81 | 178 | 178 | 0 | 0 |
| validate_rule_27_ud.py | env | 54 | 79 | 119 | 177 | 65 | 7 |
| validate_rule_28_speech_act_after_frame.py | v2dir | 0 | 0 | 10 | 10 | 0 | 0 |
| validate_rule_28_ud.py | env | 9 | 6 | 90 | 40 | 12 | 62 |
| validate_rule_29_ud.py | env | 183 | 185 | 132 | 129 | 23 | 26 |
| validate_severed_complement.py | v2dir | 83 | 83 | 83 | 83 | 0 | 0 |
| validate_severed_complement_ud.py | env | 3 | 4 | 72 | 81 | 37 | 28 |
| validate_text_integrity.py | docs | 0 |  | 0 | 0 | 0 | 0 |

**Scanned** (the validator's own `Books/Files scanned` line; `[skip]` = books it skipped):

| validator | scanned deployed | scanned candidate | skips deployed | skips candidate |
|---|---:|---:|---:|---:|
| validate_line_final_tokens.py | 15 | 15 | 0 | 0 |
| validate_line_final_ud.py | 15 | 15 | 0 | 0 |
| validate_rule_12_compound_verb.py | 15 | 15 | 0 | 0 |
| validate_rule_20_ud.py | 15 | 15 | 0 | 0 |
| validate_compound_coord.py | 15 | 15 | 0 | 0 |
| validate_compound_coord_ud.py | 15 | 15 | 0 | 0 |
| validate_ep_01_according_to_ud.py | 15 | 15 | 0 | 0 |
| validate_frame_predication_merges.py | 15 | 15 | 0 | 0 |
| validate_frame_predication_merges_ud.py | 15 | 15 | 0 | 0 |
| validate_participial_phrases.py |  |  | 0 | 0 |
| validate_polysyndetic_verb_chain_ud.py | 15 | 15 | 0 | 0 |
| validate_rule_01_ud.py | 15 | 15 | 0 | 0 |
| validate_rule_05_ud.py | 15 | 15 | 0 | 0 |
| validate_rule_06_ud.py | 15 | 15 | 0 | 0 |
| validate_rule_07_inf_merge_ud.py | 15 | 15 | 0 | 0 |
| validate_rule_07_ud.py | 15 | 15 | 0 | 0 |
| validate_rule_10_ud.py | 15 | 15 | 0 | 0 |
| validate_rule_10_verb_do_split.py | 15 | 15 | 0 | 0 |
| validate_rule_15_vocative.py | 15 | 15 | 0 | 0 |
| validate_rule_16_aictp_dangling_that.py | 15 | 15 | 0 | 0 |
| validate_rule_16_ud.py | 15 | 15 | 0 | 0 |
| validate_rule_17_complement_integrity.py | 15 | 15 | 0 | 0 |
| validate_rule_17_ud.py | 15 | 15 | 0 | 0 |
| validate_rule_18_fixed_idioms.py | 15 | 15 | 0 | 0 |
| validate_rule_18_ud.py | 15 | 15 | 0 | 0 |
| validate_rule_18a_patriarch_triad.py | 15 | 15 | 0 | 0 |
| validate_rule_19_ud.py | 15 | 15 | 0 | 0 |
| validate_rule_21_ud.py | 15 | 15 | 0 | 0 |
| validate_rule_23_date_colophon.py | 15 | 15 | 0 | 0 |
| validate_rule_23_ud.py | 15 | 15 | 0 | 0 |
| validate_rule_26_ud.py | 15 | 15 | 0 | 0 |
| validate_rule_27_insomuch_that.py |  |  | 0 | 0 |
| validate_rule_27_ud.py | 15 | 15 | 0 | 0 |
| validate_rule_28_speech_act_after_frame.py | 15 | 15 | 0 | 0 |
| validate_rule_28_ud.py | 15 | 15 | 0 | 0 |
| validate_rule_29_ud.py | 15 | 15 | 0 | 0 |
| validate_severed_complement.py | 15 | 15 | 0 | 0 |
| validate_severed_complement_ud.py | 15 | 15 | 0 | 0 |

### validate_line_final_ud.py — 5 new

- [2nephi] : line-final AUX 'do' (head VERB
- [alma] : line-final ADP 'with' (head 'redemption'
- [alma] : line-final AUX 'do' (head VERB
- [ether] : line-final AUX 'did' (head VERB
- [mosiah] : line-final AUX 'had' (head VERB

### validate_rule_20_ud.py — 10 new

- [1nephi] toks= 5 upos=[PROPN CCONJ PROPN CCONJ PROPN]
- [2nephi] toks= 4 upos=[NOUN ADP DET NOUN]
- [2nephi] toks= 6 upos=[NOUN ADP DET ADJ ADP NOUN]
- [2nephi] toks= 7 upos=[PRON DET ADJ PROPN ADP DET PROPN]
- [3nephi] toks= 5 upos=[PRON ADJ NOUN ADP PROPN]
- [alma] toks= 4 upos=[NOUN ADP DET PROPN]
- [alma] toks= 8 upos=[NUM ADP DET ADP NOUN CCONJ ADP NOUN]
- [alma] toks=16 upos=[PROPN ADP DET NOUN ADP DET NOUN ADV]
- [ether] toks= 6 upos=[ADJ CCONJ ADJ ADP DET NOUN]
- [jacob] toks= 4 upos=[PRON ADJ PROPN PROPN]

### validate_rule_20_ud.py — 32 cleared

- [1nephi] toks= 5 upos=[NOUN CCONJ ADP DET ADJ]
- [1nephi] toks= 6 upos=[PROPN PROPN CCONJ PROPN CCONJ PROPN]
- [1nephi] toks=19 upos=[PRON ADP PRON NOUN ADP ADP PRON NOUN]
- [2nephi] toks= 4 upos=[COP PRON DET PRON]
- [2nephi] toks= 6 upos=[PRON SCONJ INTJ PRON ADJ NOUN]
- [3nephi] toks= 4 upos=[PRON ADP PRON NOUN]
- [alma] toks= 5 upos=[PROPN ADP ADP PRON NOUN]
- [alma] toks= 9 upos=[PRON ADP PRON ADP NOUN CCONJ ADP NOUN]
- [alma] toks=16 upos=[PROPN ADP DET NOUN ADP DET NOUN ADP]
- [ether] toks= 5 upos=[PRON DET ADP ADP DET]
- [ether] toks= 6 upos=[NOUN CCONJ NOUN ADP DET NOUN]
- [ether] toks= 8 upos=[NOUN ADP ADP DET NOUN ADP DET NOUN]
- [jacob] toks= 4 upos=[PRON ADJ ADJ PROPN]
- [jacob] toks=13 upos=[PRON ADP NUM CCONJ PRON ADP DET ADP]
- [mormon] toks= 4 upos=[NOUN ADP DET ADP]
- [mormon] toks= 4 upos=[PRON PRON PART CCONJ]
- [mormon] toks= 4 upos=[PROPN PRON ADP DET]
- [mormon] toks= 6 upos=[NOUN PRON PRON ADP DET NOUN]
- [mormon] toks= 6 upos=[NUM CCONJ NUM CCONJ ADJ NOUN]
- [mormon] toks= 6 upos=[PRON CCONJ DET NOUN ADP NOUN]
- [mormon] toks= 6 upos=[PRON PRON PRON PRON ADP CCONJ]
- [mormon] toks= 8 upos=[NOUN ADP ADV SCONJ PRON ADP DET PRON]
- [mormon] toks= 8 upos=[NOUN NOUN CCONJ ADP DET NOUN ADP NOUN]
- [mormon] toks= 8 upos=[PRON ADP DET NOUN ADJ ADP PRON NOUN]
- [mormon] toks= 8 upos=[PROPN PROPN PRON PRON DET PROPN CCONJ PRON]
- [mormon] toks= 8 upos=[PROPN PROPN PROPN CCONJ INTJ ADV INTJ PRON]
- [mormon] toks= 9 upos=[PRON ADP DET NOUN ADP DET NOUN ADP]
- [mormon] toks= 9 upos=[PROPN PROPN DET ADV DET PROPN CCONJ DET]
- [mormon] toks=12 upos=[NOUN ADP NOUN NOUN CCONJ ADP DET NOUN]
- [mormon] toks=13 upos=[NOUN ADP NOUN ADP ADP NOUN ADP NOUN]
- [mosiah] toks=10 upos=[NOUN ADV DET DET NOUN ADP NOUN ADP]
- [mosiah] toks=11 upos=[NOUN CCONJ ADP DET NOUN ADP PRON NOUN]

### validate_compound_coord_ud.py — 32 new

- [1nephi] @1nephi 15:28 head='tree' conj='saints' (over-length-cap (130>85))
- [1nephi] @1nephi 15:4 head='hardness' conj='things' (over-length-cap (120>85))
- [1nephi] @1nephi 22:3 head='face' conj='nations' (over-length-cap (135>85))
- [1nephi] @1nephi 22:5 head='them' conj='those' (over-length-cap (167>85))
- [1nephi] @1nephi 4:21 head='garments' conj='sword' gov='beheld'(see) -> 1nephi 4:21
- [1nephi] @1nephi 9:1 head='things' conj='things' (over-length-cap (161>85); non-adjacent-spread (gap=2))
- [2nephi] @2nephi 30:5 head='knowledge' conj='knowledge' (over-length-cap (148>85))
- [2nephi] @2nephi 5:12 head='records' conj='ball' (over-length-cap (213>85))
- [2nephi] @2nephi 9:39 head='awfulness' conj='awfulness' (over-length-cap (159>85))
- [3nephi] @3nephi 28:34 head='words' conj='them' (over-length-cap (123>85))
- [alma] @alma 14:14 head='bodies' conj='records' (over-length-cap (147>85))
- [alma] @alma 20:27 head='words' conj='words' (over-length-cap (132>85))
- [alma] @alma 22:13 head='fall' conj='plan' (over-length-cap (181>85); non-adjacent-spread (gap=2))
- [alma] @alma 22:28 head='land' conj='west' (over-length-cap (162>85))
- [alma] @alma 23:14 head='hearts' conj='hearts' (over-length-cap (95>85))
- [alma] @alma 37:10 head='thousands' conj='thousands' (over-length-cap (213>85))
- [alma] @alma 37:40 head='miracle' conj='miracles' (over-length-cap (90>85))
- [alma] @alma 44:5 head='name' conj='maintenance' (over-length-cap (234>85); non-adjacent-spread (gap=5))
- [alma] @alma 4:2 head='loss' conj='loss' (over-length-cap (132>85); non-adjacent-spread (gap=2))
- [alma] @alma 50:11 head='wilderness' conj='west' (over-length-cap (107>85))
- [alma] @alma 50:24 head='year' conj='year' (over-length-cap (140>85))
- [alma] @alma 60:1 head='Pahoran' conj='those' (over-length-cap (194>85); non-adjacent-spread (gap=2))
- [ether] @ether 6:6 head='waves' conj='tempests' (over-length-cap (221>85))
- [helaman] @helaman 13:23 head='land' conj='riches' (over-length-cap (91>85))
- [helaman] @helaman 5:13 head='things' conj='things' (over-length-cap (97>85))
- [helaman] @helaman 8:13 head='words' conj='words' (over-length-cap (167>85))
- [mormon] @mormon 2:8 head='part' conj='part' (over-length-cap (153>85))
- [mosiah] @mosiah 11:12 head='land' conj='land' (over-length-cap (100>85))
- [mosiah] @mosiah 21:30 head='death' conj='departure' (over-length-cap (119>85))
- [mosiah] @mosiah 21:32 head='king' conj='many' (over-length-cap (117>85))
- [mosiah] @mosiah 22:14 head='records' conj='records' (over-length-cap (101>85))
- [mosiah] @mosiah 7:19 head='God' conj='God' (over-length-cap (141>85))

### validate_compound_coord_ud.py — 10 cleared

- [1nephi] @1nephi 14:1 head='word' conj='power' (over-length-cap (177>85))
- [2nephi] @2nephi 30:5 head='knowledge' conj='the' (over-length-cap (148>85))
- [4nephi] @4nephi 1:41 head='years' conj='years' (over-length-cap (89>85))
- [alma] @alma 16:15 head='Alma' conj='more' (over-length-cap (91>85))
- [alma] @alma 43:19 head='breastplates' conj='shields' (over-length-cap (128>85); non-adjacent-spread (gap=2))
- [alma] @alma 44:5 head='faith' conj='maintenance' (over-length-cap (154>85); non-adjacent-spread (gap=4))
- [alma] @alma 53:3 head='dead' conj='the' (over-length-cap (111>85))
- [mosiah] @mosiah 11:3 head='tax' conj='part' (over-length-cap (100>85); non-adjacent-spread (gap=5))
- [mosiah] @mosiah 25:4 head='people' conj='people' (over-length-cap (94>85))
- [mosiah] @mosiah 8:17 head='things' conj='things' gov='know'(know) -> mosiah 8:17

### validate_ep_01_according_to_ud.py — 43 new

- [1nephi] @1nephi 13:29 matrix='plain' (lemma=plain) / NP='plainness' (lemma=plainness) [MANNER-indicator: merge-likely-correct]
- [1nephi] @1nephi 14:26 matrix='sealed' (lemma=seal) / NP='truth' (lemma=truth) [ambiguous: discourse-context-needed]
- [1nephi] @1nephi 14:7 matrix='work' (lemma=work) / NP='captivity' (lemma=captivity) [ambiguous: discourse-context-needed]
- [1nephi] @1nephi 16:28 matrix='work' (lemma=work) / NP='faith' (lemma=faith) [SOURCE-indicator: split-likely-correct]
- [1nephi] @1nephi 17:54 matrix='shake' (lemma=shake) / NP='word' (lemma=word) [MANNER-indicator: merge-likely-correct]
- [1nephi] @1nephi 18:4 matrix='finished' (lemma=finish) / NP='word' (lemma=word) [MANNER-indicator: merge-likely-correct]
- [1nephi] @1nephi 19:10 matrix='buried' (lemma=bury) / NP='words' (lemma=word) [MANNER-indicator: merge-likely-correct]
- [1nephi] @1nephi 19:10 matrix='yieldeth' (lemma=yield) / NP='words' (lemma=word) [MANNER-indicator: merge-likely-correct]
- [2nephi] @2nephi 25:19 matrix='Jesus' (lemma=Jesus) / NP='words' (lemma=word) [MANNER-indicator: merge-likely-correct]
- [2nephi] @2nephi 25:6 matrix='pass' (lemma=pass) / NP='that' (lemma=that) [ambiguous: discourse-context-needed]
- [2nephi] @2nephi 26:13 matrix='working' (lemma=work) / NP='faith' (lemma=faith) [SOURCE-indicator: split-likely-correct]
- [2nephi] @2nephi 29:11 matrix='judge' (lemma=judge) / NP='that' (lemma=that) [ambiguous: discourse-context-needed]
- [2nephi] @2nephi 5:19 matrix='ruler' (lemma=ruler) / NP='commandments' (lemma=commandment) [SOURCE-indicator: split-likely-correct]
- [3nephi] @3nephi 1:20 matrix='pass' (lemma=pass) / NP='words' (lemma=word) [MANNER-indicator: merge-likely-correct]
- [3nephi] @3nephi 1:26 matrix='come' (lemma=come) / NP='words' (lemma=word) [MANNER-indicator: merge-likely-correct]
- [3nephi] @3nephi 26:5 matrix='parallel' (lemma=parallel) / NP='mercy' (lemma=mercy) [ambiguous: discourse-context-needed]
- [3nephi] @3nephi 28:7 matrix='fulfilled' (lemma=fulfil) / NP='will' (lemma=will) [SOURCE-indicator: split-likely-correct]
- [3nephi] @3nephi 5:14 matrix='make' (lemma=make) / NP='will' (lemma=will) [SOURCE-indicator: split-likely-correct]
- [3nephi] @3nephi 7:14 matrix='divided' (lemma=divide) / NP='family' (lemma=family) [ambiguous: discourse-context-needed]
- [alma] @alma 12:36 matrix='sendeth' (lemma=send) / NP='word' (lemma=word) [MANNER-indicator: merge-likely-correct]
- [alma] @alma 13:26 matrix='fulfilled' (lemma=fulfil) / NP='that' (lemma=that) [ambiguous: discourse-context-needed]
- [alma] @alma 13:3 matrix='called' (lemma=call) / NP='foreknowledge' (lemma=foreknowledge) [ambiguous: discourse-context-needed]
- [alma] @alma 21:22 matrix='worshiping' (lemma=worship) / NP='desires' (lemma=desire) [ambiguous: discourse-context-needed]
- [alma] @alma 23:3 matrix='go' (lemma=go) / NP='desires' (lemma=desire) [ambiguous: discourse-context-needed]
- [alma] @alma 37:28 matrix='come' (lemma=come) / NP='power' (lemma=power) [SOURCE-indicator: split-likely-correct]
- [alma] @alma 40:15 matrix='termed' (lemma=term) / NP='words' (lemma=word) [MANNER-indicator: merge-likely-correct]
- [alma] @alma 50:11 matrix='possessing' (lemma=possess) / NP='pleasure' (lemma=pleasure) [ambiguous: discourse-context-needed]
- [alma] @alma 57:25 matrix='was' (lemma=be) / NP='goodness' (lemma=goodness) [ambiguous: discourse-context-needed]
- [alma] @alma 5:2 matrix='spake' (lemma=speak) / NP='record' (lemma=record) [ambiguous: discourse-context-needed]
- [alma] @alma 60:16 matrix='done' (lemma=do) / NP='fulfilling' (lemma=fulfil) [ambiguous: discourse-context-needed]
- [alma] @alma 7:27 matrix='rest' (lemma=rest) / NP='faith' (lemma=faith) [SOURCE-indicator: split-likely-correct]
- [alma] @alma 9:28 matrix='reap' (lemma=reap) / NP='that' (lemma=that) [ambiguous: discourse-context-needed]
- [helaman] @helaman 8:20 matrix='destroyed' (lemma=destroy) / NP='words' (lemma=word) [MANNER-indicator: merge-likely-correct]
- [jacob] @jacob 2:2 matrix='come' (lemma=come) / NP='responsibility' (lemma=responsibility) [ambiguous: discourse-context-needed]
- [jacob] @jacob 5:14 matrix='hid' (lemma=hide) / NP='will' (lemma=will) [SOURCE-indicator: split-likely-correct]
- [mormon] @mormon 3:16 matrix='manifest' (lemma=manifest) / NP='manifestations' (lemma=manifestation) [ambiguous: discourse-context-needed]
- [mormon] @mormon 4:12 matrix='been' (lemma=be) / NP='words' (lemma=word) [MANNER-indicator: merge-likely-correct]
- [moroni] @moroni 1:4 matrix='worth' (lemma=worth) / NP='will' (lemma=will) [SOURCE-indicator: split-likely-correct]
- [mosiah] @mosiah 10:9 matrix='place' (lemma=place) / NP='age' (lemma=age) [ambiguous: discourse-context-needed]
- [mosiah] @mosiah 18:27 matrix='impart' (lemma=impart) / NP='that' (lemma=that) [ambiguous: discourse-context-needed]
- … 3 more (see the JSON)

### validate_ep_01_according_to_ud.py — 32 cleared

- [1nephi] @1nephi 13:29 matrix='were' (lemma=be) / NP='plainness' (lemma=plainness) [MANNER-indicator: merge-likely-correct]
- [1nephi] @1nephi 14:26 matrix='come' (lemma=come) / NP='truth' (lemma=truth) [ambiguous: discourse-context-needed]
- [1nephi] @1nephi 14:7 matrix='brought' (lemma=bring) / NP='captivity' (lemma=captivity) [ambiguous: discourse-context-needed]
- [2nephi] @2nephi 14:5 matrix='prepared' (lemma=prepare) / NP='that' (lemma=that) [ambiguous: discourse-context-needed]
- [2nephi] @2nephi 25:19 matrix='be' (lemma=be) / NP='words' (lemma=word) [MANNER-indicator: merge-likely-correct]
- [2nephi] @2nephi 5:19 matrix='been' (lemma=be) / NP='commandments' (lemma=commandment) [SOURCE-indicator: split-likely-correct]
- [3nephi] @3nephi 1:20 matrix='come' (lemma=come) / NP='words' (lemma=word) [MANNER-indicator: merge-likely-correct]
- [3nephi] @3nephi 1:26 matrix='pass' (lemma=pass) / NP='words' (lemma=word) [MANNER-indicator: merge-likely-correct]
- [3nephi] @3nephi 26:5 matrix='being' (lemma=be) / NP='mercy' (lemma=mercy) [ambiguous: discourse-context-needed]
- [3nephi] @3nephi 28:7 matrix='fulfilled' (lemma=fulfill) / NP='will' (lemma=will) [SOURCE-indicator: split-likely-correct]
- [3nephi] @3nephi 5:14 matrix='make' (lemma=make) / NP='to' (lemma=to) [ambiguous: discourse-context-needed]
- [3nephi] @3nephi 7:11 matrix='establish' (lemma=establish) / NP='one' (lemma=one) [ambiguous: discourse-context-needed]
- [3nephi] @3nephi 7:14 matrix='divided' (lemma=divide) / NP='man' (lemma=man) [ambiguous: discourse-context-needed]
- [3nephi] @3nephi 7:2 matrix='separate' (lemma=separate) / NP='man' (lemma=man) [ambiguous: discourse-context-needed]
- [3nephi] @3nephi 8:1 matrix='was' (lemma=be) / NP='record' (lemma=record) [ambiguous: discourse-context-needed]
- [4nephi] @4nephi 1:31 matrix='harden' (lemma=harden) / NP='word' (lemma=word) [MANNER-indicator: merge-likely-correct]
- [alma] @alma 11:4 matrix='are' (lemma=be) / NP='value' (lemma=value) [ambiguous: discourse-context-needed]
- [alma] @alma 13:26 matrix='fulfilled' (lemma=fulfill) / NP='that' (lemma=that) [ambiguous: discourse-context-needed]
- [alma] @alma 14:11 matrix='do' (lemma=do) / NP='hardness' (lemma=hardness) [ambiguous: discourse-context-needed]
- [alma] @alma 17:20 matrix='left' (lemma=leave) / NP='will' (lemma=will) [SOURCE-indicator: split-likely-correct]
- [alma] @alma 23:6 matrix='brought' (lemma=bring) / NP='spirit' (lemma=spirit) [SOURCE-indicator: split-likely-correct]
- [alma] @alma 2:5 matrix='assembled' (lemma=assemble) / NP='mind' (lemma=mind) [ambiguous: discourse-context-needed]
- [alma] @alma 4:20 matrix='confined' (lemma=confine) / NP='spirit' (lemma=spirit) [SOURCE-indicator: split-likely-correct]
- [alma] @alma 6:8 matrix='declare' (lemma=declare) / NP='spirit' (lemma=spirit) [SOURCE-indicator: split-likely-correct]
- [alma] @alma 6:8 matrix='declare' (lemma=declare) / NP='testimony' (lemma=testimony) [ambiguous: discourse-context-needed]
- [alma] @alma 7:27 matrix='rest' (lemma=rest) / NP='your' (lemma=you) [ambiguous: discourse-context-needed]
- [alma] @alma 8:32 matrix='went' (lemma=go) / NP='spirit' (lemma=spirit) [SOURCE-indicator: split-likely-correct]
- [jacob] @jacob 2:1 matrix='come' (lemma=come) / NP='responsibility' (lemma=responsibility) [ambiguous: discourse-context-needed]
- [jacob] @jacob 5:31 matrix='taste' (lemma=taste) / NP='sort' (lemma=sort) [ambiguous: discourse-context-needed]
- [mosiah] @mosiah 21:13 matrix='humble' (lemma=humble) / NP='desires' (lemma=desire) [ambiguous: discourse-context-needed]
- [mosiah] @mosiah 4:26 matrix='impart' (lemma=impart) / NP='wants' (lemma=want) [ambiguous: discourse-context-needed]
- [mosiah] @mosiah 4:3 matrix='filled' (lemma=fill) / NP='words' (lemma=word) [MANNER-indicator: merge-likely-correct]

### validate_frame_predication_merges_ud.py — 69 new

- [1nephi] @1nephi 21:20 pat=A-advcl mark='after' frame- matrix- matrix='say'
- [2nephi] @2nephi 32:4 pat=A-advcl mark='if' frame- matrix- matrix='ask'
- [R] [1nephi] @1nephi 10:11 pat=A-advcl mark='after' frame- matrix- matrix='rise'
- [R] [1nephi] @1nephi 10:3 pat=A-advcl mark='after' frame- matrix- matrix='return'
- [R] [1nephi] @1nephi 16:3 pat=A-advcl mark='if' frame- matrix- matrix='murmur'
- [R] [1nephi] @1nephi 17:51 pat=A-advcl mark='if' frame- matrix- matrix='instruct'
- [R] [1nephi] @1nephi 22:31 pat=A-advcl mark='if' frame- matrix- matrix='saved'
- [R] [1nephi] @1nephi 3:15 pat=A-advcl mark='as' frame- matrix- matrix='go'
- [R] [1nephi] @1nephi 3:18 pat=A-advcl mark='if' frame- matrix- matrix='perish'
- [R] [1nephi] @1nephi 8:38 pat=A-advcl mark='after' frame- matrix- matrix='bade'
- [R] [2nephi] @2nephi 15:24 pat=A-advcl mark='as' frame- matrix- matrix='rottenness'
- [R] [2nephi] @2nephi 17:16 pat=A-advcl mark='before' frame- matrix- matrix='forsaken'
- [R] [2nephi] @2nephi 27:1 pat=B-obl-pp mark='in' frame- matrix- matrix='drunken'
- [R] [2nephi] @2nephi 2:18 pat=A-advcl mark='because' frame- matrix- matrix='sought'
- [R] [2nephi] @2nephi 6:10 pat=A-advcl mark='after' frame- matrix- matrix='come'
- [R] [2nephi] @2nephi 9:24 pat=A-advcl mark='if' frame- matrix- matrix='damned'
- [R] [3nephi] @3nephi 16:15 pat=A-advcl mark='if' frame- matrix- matrix='suffer'
- [R] [3nephi] @3nephi 28:36 pat=A-advcl mark='as' frame- matrix- matrix='knew'
- [R] [3nephi] @3nephi 3:15 pat=A-advcl mark='as' frame- matrix- matrix='delivered'
- [R] [3nephi] @3nephi 9:11 pat=A-advcl mark='because' frame- matrix- matrix='send'
- [R] [alma] @alma 10:7 pat=A-advcl mark='as' frame- matrix- matrix='appeared'
- [R] [alma] @alma 11:2 pat=A-advcl mark='if' frame- matrix- matrix='complained'
- [R] [alma] @alma 12:13 pat=A-advcl mark='if' frame- matrix- matrix='awful'
- [R] [alma] @alma 12:26 pat=A-advcl mark='if' frame- matrix- matrix='miserable'
- [R] [alma] @alma 16:21 pat=A-advcl mark='after' frame- matrix- matrix='ended'
- [R] [alma] @alma 24:12 pat=A-advcl mark='since' frame- matrix- matrix='let'
- [R] [alma] @alma 25:6 pat=A-advcl mark='after' frame- matrix- matrix='began'
- [R] [alma] @alma 28:12 pat=A-advcl mark='while' frame- matrix- matrix='rejoice'
- [R] [alma] @alma 32:14 pat=A-advcl mark='as' frame- matrix- matrix='suppose'
- [R] [alma] @alma 32:40 pat=A-advcl mark='if' frame- matrix- matrix='pluck'
- [R] [alma] @alma 32:41 pat=A-advcl mark='if' frame- matrix- matrix='take'
- [R] [alma] @alma 33:21 pat=A-advcl mark='if' frame- matrix- matrix='behold'
- [R] [alma] @alma 37:16 pat=A-advcl mark='if' frame- matrix- matrix='take'
- [R] [alma] @alma 39:6 pat=A-advcl mark='if' frame- matrix- matrix='sin'
- [R] [alma] @alma 41:6 pat=A-advcl mark='if' frame- matrix- matrix='rewarded'
- [R] [alma] @alma 42:28 pat=A-advcl mark='if' frame- matrix- matrix='done'
- [R] [alma] @alma 42:5 pat=A-advcl mark='if' frame- matrix- matrix='lived'
- [R] [alma] @alma 44:14 pat=A-advcl mark='as' frame- matrix- matrix='fall'
- [R] [alma] @alma 52:24 pat=A-advcl mark='while' frame- matrix- matrix='commanded'
- [R] [alma] @alma 54:8 pat=A-advcl mark='as' frame- matrix- matrix='expect'
- … 29 more (see the JSON)

### validate_frame_predication_merges_ud.py — 28 cleared

- [2nephi] @2nephi 9:28 pat=A-advcl mark='when' frame- matrix- matrix='think'
- [R] [2nephi] @2nephi 1:10 pat=A-advcl mark='when' frame- matrix- matrix='rest'
- [R] [2nephi] @2nephi 30:3 pat=A-advcl mark='after' frame- matrix- matrix='be'
- [R] [2nephi] @2nephi 31:20 pat=A-advcl mark='if' frame- matrix- matrix='have'
- [R] [2nephi] @2nephi 32:4 pat=A-advcl mark='if' frame- matrix- matrix='be'
- [R] [2nephi] @2nephi 4:26 pat=A-advcl mark='if' frame- matrix- matrix='weep'
- [R] [3nephi] @3nephi 13:30 pat=A-advcl mark='if' frame- matrix- matrix='clothe'
- [R] [3nephi] @3nephi 19:8 pat=A-advcl mark='when' frame- matrix- matrix='knelt'
- [R] [3nephi] @3nephi 26:9 pat=A-advcl mark='if' frame- matrix- matrix='manifest'
- [R] [3nephi] @3nephi 4:28 pat=A-advcl mark='when' frame- matrix- matrix='fell'
- [R] [alma] @alma 12:26 pat=A-advcl mark='if' frame- matrix- matrix='been'
- [R] [alma] @alma 20:26 pat=A-advcl mark='when' frame- matrix- matrix='was'
- [R] [alma] @alma 27:4 pat=A-advcl mark='when' frame- matrix- matrix='moved'
- [R] [alma] @alma 46:12 pat=B-obl-pp mark='in' frame- matrix- matrix='fastened'
- [R] [alma] @alma 52:23 pat=A-advcl mark='as' frame- matrix- matrix='began'
- [R] [alma] @alma 55:15 pat=A-advcl mark='when' frame- matrix- matrix='returned'
- [R] [ether] @ether 13:14 pat=A-advcl mark='as' frame- matrix- matrix='he'
- [R] [helaman] @helaman 2:8 pat=A-advcl mark='when' frame- matrix- matrix='said'
- [R] [helaman] @helaman 5:2 pat=A-advcl mark='as' frame- matrix- matrix='ripening'
- [R] [mosiah] @mosiah 20:5 pat=A-advcl mark='when' frame- matrix- matrix='came'
- [alma] @alma 12:23 pat=A-advcl mark='if' frame- matrix- matrix='die'
- [alma] @alma 20:23 pat=A-advcl mark='if' frame- matrix- matrix='grant'
- [alma] @alma 22:6 pat=A-advcl mark='if' frame- matrix- matrix='saved'
- [helaman] @helaman 11:14 pat=A-advcl mark='if' frame- matrix- matrix='spare'
- [helaman] @helaman 14:10 pat=A-advcl mark='because' frame- matrix- matrix='angry'
- [moroni] @moroni 10:23 pat=A-advcl mark='if' frame- matrix- matrix='do'
- [moroni] @moroni 7:33 pat=A-advcl mark='if' frame- matrix- matrix='have'
- [mosiah] @mosiah 12:29 pat=A-advcl mark='if' frame- matrix- matrix='keep'

### validate_polysyndetic_verb_chain_ud.py — 52 new

- [1nephi] @1nephi 5:21 head='obtained' + chain [searched + found] — shared ; split before 'searched'
- [2nephi] @2nephi 15:29 head='roar' + chain [lay + carry] — shared ; split before 'lay'
- [2nephi] @2nephi 1:14 head='Awake' + chain [arise + hear] — shared ; split before 'arise'
- [2nephi] @2nephi 24:21 head='rise' + chain [possess + fill] — shared ; split before 'possess'
- [2nephi] @2nephi 30:3 head='come' + chain [written + sealed] — heterogeneous-aux-chain
- [2nephi] @2nephi 6:12 head='repent' + chain [fight + unite] — heterogeneous-aux-chain
- [2nephi] @2nephi 6:2 head='called' + chain [ordained + consecrated] — shared ; split before 'ordained'
- [3nephi] @3nephi 10:14 head='search' + chain [see + behold] — shared ; split before 'behold'
- [3nephi] @3nephi 11:15 head='went' + chain [thrust + feel] — heterogeneous-aux-chain
- [3nephi] @3nephi 14:6 head='trample' + chain [turn + rend] — shared ; split before 'rend'
- [3nephi] @3nephi 16:10 head='sin' + chain [reject + lifted + filled] — heterogeneous-aux-chain
- [3nephi] @3nephi 16:9 head='smitten' + chain [afflicted + slain + cast + become + become] — shared ; split before 'slain'
- [3nephi] @3nephi 17:3 head='go' + chain [ponder + ask + prepare] — shared ; split before 'prepare'
- [3nephi] @3nephi 18:9 head='did' + chain [drink + filled] — heterogeneous-aux-chain
- [3nephi] @3nephi 28:13 head='caught' + chain [saw + heard] — shared ; split before 'heard'
- [3nephi] @3nephi 30:2 head='Turn' + chain [repent + come + baptized] — heterogeneous-aux-chain
- [alma] @alma 12:1 head='speak' + chain [establish + explain + unfold] — shared ; split before 'establish'
- [alma] @alma 13:28 head='humble' + chain [call + watch + pray + led] — heterogeneous-aux-chain
- [alma] @alma 17:20 head='took' + chain [bound + left] — heterogeneous-aux-chain
- [alma] @alma 18:36 head='began' + chain [told + rehearsed] — shared ; split before 'rehearsed'
- [alma] @alma 32:19 head='believeth' + chain [hath + falleth] — shared ; split before 'hath'
- [alma] @alma 35:15 head='grieved' + chain [declare + seeing] — heterogeneous-aux-chain
- [alma] @alma 36:26 head='born' + chain [tasted + seen] — shared ; split before 'tasted'
- [alma] @alma 46:23 head='cast' + chain [sold + slain] — shared ; split before 'sold'
- [alma] @alma 47:1 head='taken' + chain [went + stir] — heterogeneous-aux-chain
- [alma] @alma 60:25 head='grant' + chain [come + show + strive + grant] — shared ; split before 'come'
- [alma] @alma 62:7 head='went' + chain [went + meet] — heterogeneous-aux-chain
- [alma] @alma 7:10 head='overshadowed' + chain [conceive + bring] — shared ; split before 'conceive'
- [ether] @ether 10:9 head='gathered' + chain [went + gave] — shared ; split before 'went'
- [ether] @ether 6:18 head='spread' + chain [multiply + till] — shared ; split before 'multiply'
- [ether] @ether 7:4 head='rebelled' + chain [went + dwelt] — shared ; split before 'went'
- [ether] @ether 8:16 head='help' + chain [murder + plunder + lie + commit] — shared ; split before 'plunder'
- [ether] @ether 8:2 head='rebelled' + chain [came + dwelt] — shared ; split before 'came'
- [helaman] @helaman 12:17 head='raised' + chain [come + fall] — shared ; split before 'come'
- [helaman] @helaman 6:17 head='commit' + chain [rob + plunder] — shared ; split before 'rob'
- [helaman] @helaman 7:5 head='commit' + chain [steal + kill + do] — shared ; split before 'steal'
- [jacob] @jacob 5:49 head='go' + chain [hew + cast] — shared ; split before 'hew'
- [mormon] @mormon 1:15 head='visited' + chain [tasted + knew] — shared ; split before 'tasted'
- [mormon] @mormon 2:17 head='gone' + chain [taken + make] — heterogeneous-aux-chain
- [mormon] @mormon 3:2 head='Repent' + chain [come + build] — shared ; split before 'come'
- … 12 more (see the JSON)

### validate_polysyndetic_verb_chain_ud.py — 31 cleared

- [2nephi] @2nephi 13:26 head='lament' + chain [mourn + sit] — shared ; split before 'mourn'
- [2nephi] @2nephi 1:21 head='arise' + chain [be + be] — shared ; split before 'be'
- [2nephi] @2nephi 6:1 head='called' + chain [ordained + consecrated] — shared ; split before 'ordained'
- [2nephi] @2nephi 6:14 head='repent' + chain [fight + unite] — heterogeneous-aux-chain
- [3nephi] @3nephi 11:15 head='went' + chain [thrust + feel + see] — heterogeneous-aux-chain
- [3nephi] @3nephi 15:24 head='heard' + chain [seen + numbered] — heterogeneous-aux-chain
- [3nephi] @3nephi 17:5 head='cast' + chain [beheld + look] — heterogeneous-aux-chain
- [3nephi] @3nephi 20:43 head='exalted' + chain [extolled + be] — shared ; split before 'extolled'
- [alma] @alma 13:28 head='humble' + chain [call + watch] — shared ; split before 'watch'
- [alma] @alma 24:23 head='lie' + chain [perish + praised] — shared ; split before 'perish'
- [alma] @alma 26:29 head='entered' + chain [taught + cast + stoned + delivered] — heterogeneous-aux-chain
- [alma] @alma 37:47 head='Go' + chain [declare + be] — shared ; split before 'declare'
- [alma] @alma 46:23 head='cast' + chain [be + be] — shared ; split before 'be'
- [alma] @alma 52:12 head='departed' + chain [known + gathered + marched] — heterogeneous-aux-chain
- [enos] @enos 1:23 head='preaching' + chain [prophesying + reminding] — shared ; split before 'prophesying'
- [ether] @ether 3:1 head='went' + chain [molten + cried] — heterogeneous-aux-chain
- [ether] @ether 8:16 head='murder' + chain [plunder + lie + commit] — shared ; split before 'plunder'
- [helaman] @helaman 12:2 head='sparing' + chain [delivering + doing] — shared ; split before 'delivering'
- [helaman] @helaman 7:4 head='commit' + chain [steal + kill + do] — shared ; split before 'steal'
- [helaman] @helaman 7:4 head='usurped' + chain [laying + held] — heterogeneous-aux-chain
- [mormon] @mormon 2:12 head='led' + chain [came + beat] — heterogeneous-aux-chain
- [mormon] @mormon 6:11 head='gone' + chain [hewn + behold] — heterogeneous-aux-chain
- [moroni] @moroni 7:45 head='suffereth' + chain [is + envieth + rejoiceth] — shared ; split before 'is'
- [mosiah] @mosiah 13:2 head='stood' + chain [attempted + said] — shared ; split before 'attempted'
- [mosiah] @mosiah 15:5 head='mocked' + chain [scourged + disowned] — shared ; split before 'scourged'
- [mosiah] @mosiah 20:17 head='pray' + chain [search + lay] — heterogeneous-aux-chain
- [mosiah] @mosiah 23:5 head='pitched' + chain [began + began + labor] — heterogeneous-aux-chain
- [mosiah] @mosiah 23:9 head='hear' + chain [answer + made] — heterogeneous-aux-chain
- [mosiah] @mosiah 2:21 head='created' + chain [preserving + supporting] — heterogeneous-aux-chain
- [mosiah] @mosiah 4:11 head='known' + chain [tasted + received] — shared ; split before 'tasted'
- [mosiah] @mosiah 6:3 head='hear' + chain [know + stir] — shared ; split before 'know'

### validate_rule_01_ud.py — 3 cleared

- [SKIP line_map artifact] sent=213 span range=252: And it came to pass that we began to prosper exceedingly, an
- [SKIP line_map artifact] sent=238 span range=29: Wherefore, I, Nephi, to be obedient to the commandments of t
- [SKIP line_map artifact] sent=87 span range=157: And I would that I could persuade all ye ends of the earth t

### validate_rule_05_ud.py — 112 new

- [1nephi] @1nephi 11:25 'fountain' (NOUN, sz=22) OR 'tree' (NOUN, sz=6) -> 1nephi 11:25
- [1nephi] @1nephi 14:7 'convincing' (NOUN, sz=44) OR 'deliverance' (NOUN, sz=33) -> 1nephi 14:7
- [1nephi] @1nephi 14:7 'hand' (NOUN, sz=9) OR 'other' (ADJ, sz=4) -> 1nephi 14:7
- [1nephi] @1nephi 15:20 'Jews' (PROPN, sz=9) OR 'house' (NOUN, sz=6) -> 1nephi 15:20
- [1nephi] @1nephi 15:35 'dwell' (VERB, sz=31) OR 'cast' (VERB, sz=14) -> 1nephi 15:35
- [1nephi] @1nephi 17:41 'simpleness' (NOUN, sz=12) OR 'easiness' (NOUN, sz=5) -> 1nephi 17:41
- [1nephi] @1nephi 20:1 'waters' (NOUN, sz=13) OR 'waters' (NOUN, sz=7) -> 1nephi 20:1
- [1nephi] @1nephi 4:1 'Laban' (PROPN, sz=12) OR 'tens' (NOUN, sz=7) -> 1nephi 4:1
- [2nephi] @2nephi 27:27 'say' (VERB, sz=29) OR 'say' (VERB, sz=15) -> 2nephi 27:27
- [2nephi] @2nephi 27:3 'man' (NOUN, sz=45) OR 'man' (NOUN, sz=25) -> 2nephi 27:3
- [2nephi] @2nephi 28:19 'stirred' (VERB, sz=32) OR 'grasp' (VERB, sz=19) -> 2nephi 28:19
- [2nephi] @2nephi 28:31 'putteth' (VERB, sz=32) OR 'hearken' (VERB, sz=21) -> 2nephi 28:31
- [2nephi] @2nephi 28:31 'putteth' (VERB, sz=32) OR 'maketh' (VERB, sz=5) -> 2nephi 28:31
- [2nephi] @2nephi 2:27 'choose' (VERB, sz=40) OR 'choose' (VERB, sz=27) -> 2nephi 2:27
- [2nephi] @2nephi 7:1 'put' (VERB, sz=12) OR 'cast' (VERB, sz=7) -> 2nephi 7:1
- [2nephi] @2nephi 7:2 'shortened' (VERB, sz=22) OR 'have' (VERB, sz=7) -> 2nephi 7:2
- [3nephi] @3nephi 13:25 'what' (PRON, sz=9) OR 'what' (PRON, sz=5) -> 3nephi 13:25
- [3nephi] @3nephi 16:4 'brought' (VERB, sz=48) OR 'brought' (VERB, sz=11) -> 3nephi 16:4
- [3nephi] @3nephi 26:4 'good' (ADJ, sz=9) OR 'evil' (ADJ, sz=5) -> 3nephi 26:4
- [3nephi] @3nephi 27:14 'good' (ADJ, sz=9) OR 'evil' (ADJ, sz=5) -> 3nephi 27:14
- [3nephi] @3nephi 27:8 'church' (NOUN, sz=59) OR 'church' (NOUN, sz=19) -> 3nephi 27:8
- [3nephi] @3nephi 28:37 'be' (VERB, sz=22) OR 'needs' (VERB, sz=11) -> 3nephi 28:37
- [3nephi] @3nephi 3:2 'liberty' (NOUN, sz=16) OR 'that' (PRON, sz=7) -> 3nephi 3:2
- [3nephi] @3nephi 6:20 'redemption' (NOUN, sz=19) OR 'resurrection' (NOUN, sz=8) -> 3nephi 6:20
- [alma] @alma 10:14 'times' (NOUN, sz=18) OR 'trials' (NOUN, sz=13) -> alma 10:14
- [alma] @alma 11:2 'pay' (VERB, sz=23) OR 'cast' (VERB, sz=14) -> alma 11:2
- [alma] @alma 11:44 'good' (ADJ, sz=9) OR 'evil' (ADJ, sz=5) -> alma 11:44
- [alma] @alma 11:46 'ended' (VERB, sz=15) OR 'all' (DET, sz=8) -> alma 11:46
- [alma] @alma 12:1 'speak' (VERB, sz=27) OR 'unfold' (VERB, sz=11) -> alma 12:1
- [alma] @alma 12:31 'placing' (VERB, sz=29) OR 'placed' (VERB, sz=22) -> alma 12:31
- [alma] @alma 13:16 'type' (NOUN, sz=37) OR 'order' (NOUN, sz=5) -> alma 13:16
- [alma] @alma 13:7 'order' (NOUN, sz=46) OR 'beginning' (NOUN, sz=13) -> alma 13:7
- [alma] @alma 17:18 'chief' (NOUN, sz=53) OR 'administer' (VERB, sz=7) -> alma 17:18
- [alma] @alma 17:20 'slay' (VERB, sz=29) OR 'cast' (VERB, sz=14) -> alma 17:20
- [alma] @alma 17:20 'slay' (VERB, sz=29) OR 'cast' (VERB, sz=6) -> alma 17:20
- [alma] @alma 17:20 'slay' (VERB, sz=29) OR 'retain' (VERB, sz=6) -> alma 17:20
- [alma] @alma 19:24 'cause' (NOUN, sz=16) OR 'mean' (VERB, sz=7) -> alma 19:24
- [alma] @alma 19:24 'him' (PRON, sz=8) OR 'any' (DET, sz=7) -> alma 19:24
- [alma] @alma 23:6 'many' (ADJ, sz=42) OR 'many' (ADJ, sz=38) -> alma 23:6
- [alma] @alma 24:29 'Amalekites' (PROPN, sz=13) OR 'order' (NOUN, sz=8) -> alma 24:29
- … 72 more (see the JSON)

### validate_rule_05_ud.py — 86 cleared

- [1nephi] @1nephi 14:7 'convincing' (NOUN, sz=65) OR 'deliverance' (NOUN, sz=45) -> 1nephi 14:7
- [1nephi] @1nephi 14:7 'hand' (NOUN, sz=8) OR 'other' (ADJ, sz=4) -> 1nephi 14:7
- [1nephi] @1nephi 15:20 'Jews' (PROPN, sz=8) OR 'house' (NOUN, sz=6) -> 1nephi 15:20
- [1nephi] @1nephi 15:35 'dwell' (VERB, sz=16) OR 'out' (ADP, sz=14) -> 1nephi 15:35
- [1nephi] @1nephi 17:41 'simpleness' (NOUN, sz=11) OR 'easiness' (NOUN, sz=5) -> 1nephi 17:41
- [1nephi] @1nephi 20:1 'waters' (NOUN, sz=11) OR 'out' (ADP, sz=7) -> 1nephi 20:1
- [2nephi] @2nephi 28:19 'shake' (VERB, sz=40) OR 'grasp' (VERB, sz=19) -> 2nephi 28:19
- [2nephi] @2nephi 28:31 'putteth' (VERB, sz=19) OR 'hearken' (VERB, sz=8) -> 2nephi 28:31
- [2nephi] @2nephi 28:31 'putteth' (VERB, sz=19) OR 'maketh' (VERB, sz=5) -> 2nephi 28:31
- [2nephi] @2nephi 2:27 'choose' (VERB, sz=28) OR 'choose' (VERB, sz=15) -> 2nephi 2:27
- [2nephi] @2nephi 7:1 'put' (VERB, sz=18) OR 'cast' (VERB, sz=7) -> 2nephi 7:1
- [3nephi] @3nephi 12:48 'perfect' (ADJ, sz=17) OR 'perfect' (ADJ, sz=9) -> 3nephi 12:48
- [3nephi] @3nephi 13:25 'eat' (VERB, sz=9) OR 'drink' (VERB, sz=5) -> 3nephi 13:25
- [3nephi] @3nephi 16:4 'brought' (VERB, sz=42) OR 'brought' (VERB, sz=11) -> 3nephi 16:4
- [3nephi] @3nephi 26:4 'be' (VERB, sz=9) OR 'be' (VERB, sz=5) -> 3nephi 26:4
- [3nephi] @3nephi 27:14 'be' (VERB, sz=9) OR 'be' (VERB, sz=5) -> 3nephi 27:14
- [3nephi] @3nephi 27:8 'be' (VERB, sz=59) OR 'be' (VERB, sz=19) -> 3nephi 27:8
- [3nephi] @3nephi 28:37 'be' (VERB, sz=22) OR 'be' (VERB, sz=11) -> 3nephi 28:37
- [3nephi] @3nephi 3:1 'country' (NOUN, sz=10) OR 'call' (VERB, sz=7) -> 3nephi 3:2
- [3nephi] @3nephi 6:20 'redemption' (NOUN, sz=19) OR 'words' (NOUN, sz=8) -> 3nephi 6:20
- [alma] @alma 11:2 'pay' (VERB, sz=19) OR 'cast' (VERB, sz=14) -> alma 11:2
- [alma] @alma 11:46 'ended' (VERB, sz=15) OR 'is' (VERB, sz=8) -> alma 11:46
- [alma] @alma 12:1 'explain' (VERB, sz=16) OR 'unfold' (VERB, sz=11) -> alma 12:1
- [alma] @alma 12:31 'placing' (VERB, sz=29) OR 'being' (VERB, sz=22) -> alma 12:31
- [alma] @alma 13:16 'being' (VERB, sz=37) OR 'being' (VERB, sz=5) -> alma 13:16
- [alma] @alma 13:7 'order' (NOUN, sz=46) OR 'being' (VERB, sz=27) -> alma 13:7
- [alma] @alma 17:20 'slay' (VERB, sz=23) OR 'cast' (VERB, sz=6) -> alma 17:20
- [alma] @alma 17:20 'slay' (VERB, sz=23) OR 'cast' (VERB, sz=8) -> alma 17:20
- [alma] @alma 17:20 'slay' (VERB, sz=23) OR 'retain' (VERB, sz=6) -> alma 17:20
- [alma] @alma 19:24 'be' (VERB, sz=16) OR 'mean' (VERB, sz=7) -> alma 19:24
- [alma] @alma 19:24 'him' (PRON, sz=8) OR 'any' (PRON, sz=7) -> alma 19:24
- [alma] @alma 24:29 'were' (VERB, sz=13) OR 'were' (VERB, sz=8) -> alma 24:29
- [alma] @alma 32:16 'brought' (VERB, sz=17) OR 'compelled' (VERB, sz=5) -> alma 32:16
- [alma] @alma 32:28 'seed' (NOUN, sz=7) OR 'seed' (NOUN, sz=4) -> alma 32:28
- [alma] @alma 33:21 'behold' (VERB, sz=48) OR 'harden' (VERB, sz=24) -> alma 33:21
- [alma] @alma 34:5 'be' (VERB, sz=16) OR 'be' (VERB, sz=7) -> alma 34:5
- [alma] @alma 34:9 'an' (DET, sz=23) OR 'perish' (VERB, sz=7) -> alma 34:9
- [alma] @alma 37:21 'works' (NOUN, sz=15) OR 'works' (NOUN, sz=11) -> alma 37:21
- [alma] @alma 37:38 'call' (VERB, sz=20) OR 'called' (VERB, sz=12) -> alma 37:38
- [alma] @alma 39:5 'shedding' (NOUN, sz=10) OR 'denying' (VERB, sz=5) -> alma 39:5
- … 46 more (see the JSON)

### validate_rule_06_ud.py — 20 new

- [2nephi] @2nephi 1:26 matrix='murmured' (lemma=complain) — 'because' on same line (combined~18 words)
- [2nephi] @2nephi 29:9 matrix='suppose' (lemma=suppose) — combined~48 words [r17-ccomp-precedence]
- [2nephi] @2nephi 7:2 matrix='stink' (lemma=stink) — 'because' on same line (combined~14 words)
- [3nephi] @3nephi 28:3 matrix='Blessed' (lemma=bless) — 'because' on same line (combined~42 words)
- [3nephi] @3nephi 9:13 matrix='spared' (lemma=spare) — 'because' on same line (combined~17 words)
- [alma] @alma 20:29 matrix='worn' (lemma=wear) — 'because' on same line (combined~20 words)
- [alma] @alma 32:24 matrix='know' (lemma=know) — 'because' on same line (combined~22 words)
- [alma] @alma 32:38 matrix='withers' (lemma=wither) — combined~24 words [fronted-because-needs-break-after]
- [alma] @alma 33:17 matrix='stoned' (lemma=ston) — combined~22 words [r17-ccomp-precedence]
- [alma] @alma 9:32 matrix='angry' (lemma=angry) — combined~51 words [fronted-because-needs-break-after]
- [ether] @ether 3:13 matrix='redeemed' (lemma=redeem) — combined~30 words [fronted-because-needs-break-after]
- [helaman] @helaman 3:35 matrix='cometh' (lemma=come) — 'because' on same line (combined~19 words)
- [helaman] @helaman 9:24 matrix='angry' (lemma=angry) — combined~26 words [fronted-because-needs-break-after]
- [jacob] @jacob 5:37 matrix='beholdest' (lemma=behold) — combined~28 words [fronted-because-needs-break-after]
- [mormon] @mormon 5:12 matrix='written' (lemma=write) — 'because' on same line (combined~37 words)
- [moroni] @moroni 8:15 matrix='perish' (lemma=perish) — combined~15 words [r17-ccomp-precedence]
- [mosiah] @mosiah 13:4 matrix='angry' (lemma=angry) — combined~20 words [fronted-because-needs-break-after]
- [mosiah] @mosiah 15:3 matrix='Father' (lemma=Father) — 'because' on same line (combined~33 words)
- [mosiah] @mosiah 16:2 matrix='gnash' (lemma=gnash) — 'because' on same line (combined~30 words)
- [mosiah] @mosiah 26:17 matrix='blessed' (lemma=bless) — 'because' on same line (combined~33 words)

### validate_rule_06_ud.py — 24 cleared

- [2nephi] @2nephi 1:26 matrix='murmured' (lemma=murmur) — 'because' on same line (combined~18 words)
- [2nephi] @2nephi 29:9 matrix='need' (lemma=need) — combined~48 words [fronted-because-needs-break-after]
- [2nephi] @2nephi 32:4 matrix='be' (lemma=be) — 'because' on same line (combined~47 words)
- [2nephi] @2nephi 7:2 matrix='make' (lemma=make) — 'because' on same line (combined~29 words)
- [3nephi] @3nephi 28:3 matrix='ye' (lemma=ye) — combined~17 words [r17-ccomp-precedence]
- [alma] @alma 18:16 matrix='Is' (lemma=be) — 'because' on same line (combined~92 words)
- [alma] @alma 31:38 matrix='this' (lemma=this) — 'because' on same line (combined~12 words)
- [alma] @alma 32:12 matrix='is' (lemma=be) — combined~65 words [r17-ccomp-precedence]
- [alma] @alma 32:13 matrix='blessed' (lemma=blessed) — combined~55 words [fronted-because-needs-break-after]
- [alma] @alma 32:24 matrix='do' (lemma=do) — combined~18 words [r17-ccomp-precedence]
- [alma] @alma 32:34 matrix='this' (lemma=this) — 'because' on same line (combined~76 words)
- [alma] @alma 32:35 matrix='say' (lemma=say) — 'because' on same line (combined~44 words)
- [alma] @alma 33:17 matrix='stoned' (lemma=stone) — combined~22 words [fronted-because-needs-break-after]
- [alma] @alma 34:40 matrix='cast' (lemma=cast) — 'because' on same line (combined~15 words)
- [alma] @alma 46:25 matrix='hath' (lemma=hath) — 'because' on same line (combined~34 words)
- [alma] @alma 7:17 matrix='strong' (lemma=strong) — combined~34 words [fronted-because-needs-break-after]
- [alma] @alma 9:32 matrix='were' (lemma=be) — combined~51 words [fronted-because-needs-break-after]
- [helaman] @helaman 9:23 matrix='is' (lemma=be) — combined~49 words [r17-ccomp-precedence]
- [helaman] @helaman 9:24 matrix='are' (lemma=be) — combined~26 words [fronted-because-needs-break-after]
- [mormon] @mormon 4:13 matrix='this' (lemma=this) — 'because' on same line (combined~22 words)
- [mormon] @mormon 4:4 matrix='was' (lemma=be) — 'because' on same line (combined~46 words)
- [mormon] @mormon 5:12 matrix='written' (lemma=write) — 'because' on same line (combined~57 words)
- [mosiah] @mosiah 26:17 matrix='blessed' (lemma=blessed) — 'because' on same line (combined~33 words)
- [mosiah] @mosiah 3:26 matrix='fall' (lemma=fall) — 'because' on same line (combined~20 words)

### validate_rule_07_inf_merge_ud.py — 12 new

- [2nephi] @2nephi 5:31 'went' (lemma=go, advcl) ->
- [3nephi] @3nephi 27:14 'lifted' (lemma=lift, advcl) ->
- [alma] @alma 17:8 'go' (lemma=go, advcl) ->
- [alma] @alma 25:13 'came' (lemma=come, advcl) ->
- [alma] @alma 52:19 'come' (lemma=come, advcl) ->
- [ether] @ether 15:17 'go' (lemma=go, advcl) ->
- [helaman] @helaman 3:3 'went' (lemma=go, advcl) ->
- [jacob] @jacob 2:2 'come' (lemma=come, advcl) ->
- [mormon] @mormon 1:11 'gathered' (lemma=gather, advcl) ->
- [mormon] @mormon 3:4 'come' (lemma=come, advcl) ->
- [mormon] @mormon 3:7 'come' (lemma=come, advcl) ->
- [moroni] @moroni 7:27 'sat' (lemma=sit, advcl) ->

### validate_rule_07_inf_merge_ud.py — 7 cleared

- [3nephi] @3nephi 17:4 'go' (lemma=go, advcl) ->
- [alma] @alma 25:13 'came' (lemma=come, xcomp) ->
- [alma] @alma 45:18 'departed' (lemma=depart, advcl) ->
- [alma] @alma 46:31 'marched' (lemma=march, advcl) ->
- [alma] @alma 57:4 'fled' (lemma=flee, advcl) ->
- [mormon] @mormon 2:9 'came' (lemma=come, xcomp) ->
- [mosiah] @mosiah 29:39 'assembled' (lemma=assemble, advcl) ->

### validate_rule_07_ud.py — 34 new

- [1nephi] @1nephi 17:55 matrix='honor' (lemma=honor) + that may long
- [1nephi] @1nephi 21:6 matrix='give' (lemma=give) + that mayest salvation
- [2nephi] @2nephi 20:19 matrix='few' (lemma=few) + that may write
- [2nephi] @2nephi 28:3 matrix='built' (lemma=build) + that shall say
- [2nephi] @2nephi 9:1 matrix='read' (lemma=read) + that might know
- [2nephi] @2nephi 9:22 matrix='suffereth' (lemma=suffer) + that might stand
- [3nephi] @3nephi 19:3 matrix='did' (lemma=do) + that might morrow
- [3nephi] @3nephi 21:2 matrix='made' (lemma=make) + that may know
- [3nephi] @3nephi 21:7 matrix='sign' (lemma=sign) + that may know
- [3nephi] @3nephi 6:24 matrix='contrary' (lemma=contrary) + that should put
- [alma] @alma 13:28 matrix='watch' (lemma=watch) + that may tempted
- [alma] @alma 29:7 matrix='angel' (lemma=angel) + that could speak
- [alma] @alma 2:30 matrix='spare' (lemma=spare) + that may instrument
- [alma] @alma 33:22 matrix='bring' (lemma=bring) + that shall stand
- [alma] @alma 36:24 matrix='labored' (lemma=labore) + that might bring
- [alma] @alma 38:9 matrix='told' (lemma=tell) + that may learn
- [alma] @alma 44:2 matrix='come' (lemma=come) + that might shed
- [alma] @alma 50:5 matrix='prepared' (lemma=prepare) + that could cast
- [alma] @alma 59:4 matrix='lay' (lemma=lay) + that might obtain
- [alma] @alma 5:57 matrix='blotted' (lemma=blote) + that shall numbered
- [ether] @ether 1:38 matrix='let' (lemma=let) + that may receive
- [ether] @ether 3:2 matrix='given' (lemma=give) + that may receive
- [ether] @ether 4:7 matrix='manifest' (lemma=manifest) + that may become
- [ether] @ether 9:33 matrix='hedge' (lemma=hedge) + that could pass
- [helaman] @helaman 13:7 matrix='declare' (lemma=declare) + that might have
- [helaman] @helaman 15:6 matrix='striving' (lemma=striving) + that may bring
- [helaman] @helaman 5:12 matrix='build' (lemma=build) + that shall have
- [jacob] @jacob 7:14 matrix='What' (lemma=what) + that should tempt
- [mormon] @mormon 3:20 matrix='write' (lemma=write) + that may know
- [mormon] @mormon 5:14 matrix='go' (lemma=go) + that may persuaded
- [moroni] @moroni 7:15 matrix='plain' (lemma=plain) + that may know
- [mosiah] @mosiah 18:25 matrix='set' (lemma=set) + that should gather
- [mosiah] @mosiah 29:30 matrix='have' (lemma=have) + that shall answered
- [mosiah] @mosiah 3:4 matrix='declare' (lemma=declare) + that mayest rejoice

### validate_rule_07_ud.py — 50 cleared

- [1nephi] @1nephi 11:7 matrix='given' (lemma=give) + that shalt behold
- [1nephi] @1nephi 16:5 matrix='had' (lemma=have) + that would walk
- [1nephi] @1nephi 17:55 matrix='honor' (lemma=honor) + that may be
- [1nephi] @1nephi 18:5 matrix='came' (lemma=come) + that should arise
- [1nephi] @1nephi 21:6 matrix='give' (lemma=give) + that mayest be
- [1nephi] @1nephi 3:21 matrix='persuade' (lemma=persuade) + that might faithful
- [2nephi] @2nephi 15:8 matrix='be' (lemma=be) + that may placed
- [2nephi] @2nephi 17:18 matrix='pass' (lemma=pass) + that shall hiss
- [2nephi] @2nephi 20:19 matrix='be' (lemma=be) + that may write
- [3nephi] @3nephi 19:29 matrix='pray' (lemma=pray) + that may purified
- [3nephi] @3nephi 19:3 matrix='labor' (lemma=labor) + that might be
- [3nephi] @3nephi 21:2 matrix='known' (lemma=know) + that may know
- [3nephi] @3nephi 21:7 matrix='be' (lemma=be) + that may know
- [3nephi] @3nephi 27:7 matrix='call' (lemma=call) + that will bless
- [alma] @alma 10:19 matrix='come' (lemma=come) + that should choose
- [alma] @alma 10:19 matrix='come' (lemma=come) + that should fall
- [alma] @alma 12:8 matrix='mean' (lemma=mean) + that shall rise
- [alma] @alma 29:7 matrix='were' (lemma=be) + that could speak
- [alma] @alma 30:49 matrix='give' (lemma=give) + that shalt struck
- [alma] @alma 32:12 matrix='cast' (lemma=cast) + that may be
- [alma] @alma 33:22 matrix='pass' (lemma=pass) + that shall stand
- [alma] @alma 36:24 matrix='labored' (lemma=labor) + that might bring
- [alma] @alma 40:21 matrix='appointed' (lemma=appoint) + that shall come
- [alma] @alma 40:5 matrix='appointed' (lemma=appoint) + that shall rise
- [alma] @alma 40:5 matrix='be' (lemma=be) + that shall come
- [alma] @alma 44:2 matrix='battle' (lemma=battle) + that might shed
- [alma] @alma 5:57 matrix='out' (lemma=out) + that shall numbered
- [enos] @enos 1:26 matrix='wrought' (lemma=work) + that must preach
- [ether] @ether 12:23 matrix='made' (lemma=make) + that could speak
- [ether] @ether 12:24 matrix='made' (lemma=make) + that could write
- [ether] @ether 13:20 matrix='came' (lemma=come) + that should go
- [ether] @ether 15:5 matrix='give' (lemma=give) + that might slay
- [ether] @ether 3:2 matrix='call' (lemma=call) + that may receive
- [ether] @ether 3:26 matrix='believe' (lemma=believe) + that could show
- [ether] @ether 5:2 matrix='privileged' (lemma=privilege) + that may show
- [helaman] @helaman 10:6 matrix='declare' (lemma=declare) + that shall have
- [helaman] @helaman 11:8 matrix='plead' (lemma=plead) + that would say
- [helaman] @helaman 13:7 matrix='sent' (lemma=send) + that might have
- [helaman] @helaman 15:6 matrix='striving' (lemma=strive) + that may bring
- [helaman] @helaman 3:9 matrix='spring' (lemma=spring) + that should grow
- … 10 more (see the JSON)

### validate_rule_10_ud.py — 11 new

- [2nephi] @2nephi 5:21 VERB 'come' -> obj 'cursing'
- [alma] @alma 20:23 VERB 'grant' -> obj 'whatsoever'
- [ether] @ether 1:43 VERB 'raise' -> obj 'nation'
- [ether] @ether 3:4 VERB 'do' -> obj 'whatsoever'
- [ether] @ether 9:24 VERB 'took' -> obj 'maid'
- [helaman] @helaman 13:27 VERB 'do' -> obj 'whatsoever'
- [helaman] @helaman 13:3 VERB 'prophesy' -> obj 'things'
- [jacob] @jacob 1:2 VERB 'gave' -> obj 'commandment'
- [moroni] @moroni 5:2 VERB 'bless' -> obj 'wine'
- [mosiah] @mosiah 12:29 VERB 'prophesy' -> obj 'evil'
- [mosiah] @mosiah 21:25 VERB 'sent' -> obj 'number'

### validate_rule_10_ud.py — 8 cleared

- [1nephi] @1nephi 16:26 VERB 'Look' -> obj 'things'
- [3nephi] @3nephi 5:1 VERB 'doubt' -> obj 'words'
- [alma] @alma 18:20 VERB 'slew' -> obj 'arms'
- [alma] @alma 49:19 VERB 'destroy' -> obj 'such'
- [mormon] @mormon 7:8 VERB 'hold' -> obj 'gospel'
- [moroni] @moroni 5:1 VERB 'bless' -> obj 'wine'
- [mosiah] @mosiah 3:5 VERB 'causing' -> obj 'blind'
- [mosiah] @mosiah 3:5 VERB 'causing' -> obj 'deaf'

### validate_rule_16_ud.py — 2 cleared

- [VIOLATION] @sent?213 pass+that : And it came to pass that we began to prosper exceedingly, and to multi
- sent=213

### validate_rule_17_ud.py — 21 new

- [1nephi] @1nephi 15:14 'know' (lemma=know) -> mark
- [3nephi] @3nephi 16:14 'suffer' (lemma=suffer) -> mark
- [3nephi] @3nephi 16:15 'suffer' (lemma=suffer) -> mark
- [3nephi] @3nephi 16:16 'commanded' (lemma=command) -> mark
- [R] [1nephi] @1nephi 13:38 'beheld' (lemma=see) -> mark
- [R] [1nephi] @1nephi 15:10 'said' (lemma=say) -> mark
- [R] [1nephi] @1nephi 19:4 'commanded' (lemma=command) -> mark
- [R] [3nephi] @3nephi 16:4 'ask' (lemma=ask) -> mark
- [R] [alma] @alma 45:12 'say' (lemma=say) -> mark
- [R] [helaman] @helaman 13:18 'saith' (lemma=say) -> mark
- [R] [moroni] @moroni 4:3 'ask' (lemma=ask) -> mark
- [R] [moroni] @moroni 8:3 'praying' (lemma=pray) -> mark
- [R] [mosiah] @mosiah 15:11 'say' (lemma=say) -> mark
- [alma] @alma 21:3 'cause' (lemma=cause) -> mark
- [alma] @alma 50:1 'caused' (lemma=cause) -> mark
- [alma] @alma 7:8 'know' (lemma=know) -> mark
- [ether] @ether 1:3 'suppose' (lemma=suppose) -> mark
- [helaman] @helaman 13:1 'observe' (lemma=observe) -> mark
- [helaman] @helaman 15:7 'know' (lemma=know) -> mark
- [mormon] @mormon 3:14 'sworn' (lemma=swear) -> mark
- [mosiah] @mosiah 26:26 'know' (lemma=know) -> mark

### validate_rule_17_ud.py — 21 cleared

- [2nephi] @2nephi 5:21 'cause' (lemma=cause) -> mark
- [3nephi] @3nephi 14:11 'know' (lemma=know) -> mark
- [3nephi] @3nephi 14:5 'see' (lemma=see) -> mark
- [3nephi] @3nephi 19:16 'commanded' (lemma=command) -> mark
- [3nephi] @3nephi 19:24 'continue' (lemma=continue) -> mark
- [R] [1nephi] @1nephi 13:34 'saying' (lemma=say) -> mark
- [R] [3nephi] @3nephi 12:21 'said' (lemma=say) -> mark
- [R] [3nephi] @3nephi 4:16 'suppose' (lemma=suppose) -> mark
- [R] [alma] @alma 13:26 'known' (lemma=know) -> mark
- [R] [alma] @alma 39:11 'suffer' (lemma=suffer) -> mark
- [R] [alma] @alma 43:10 'knew' (lemma=know) -> mark
- [R] [ether] @ether 8:14 'sware' (lemma=swear) -> mark
- [R] [helaman] @helaman 13:32 'say' (lemma=say) -> mark
- [R] [moroni] @moroni 4:2 'ask' (lemma=ask) -> mark
- [R] [mosiah] @mosiah 2:36 'say' (lemma=say) -> mark
- [alma] @alma 29:8 'grant' (lemma=grant) -> mark
- [alma] @alma 7:12 'know' (lemma=know) -> mark
- [helaman] @helaman 4:24 'saw' (lemma=see) -> mark
- [mormon] @mormon 2:9 'begin' (lemma=begin) -> mark
- [mosiah] @mosiah 3:5 'causing' (lemma=cause) -> mark
- [mosiah] @mosiah 3:5 'causing' (lemma=cause) -> mark

### validate_rule_18_ud.py — 1 cleared

- [R] [alma] @alma 61:18 (gap=45) surface: 'put an end to'

### validate_rule_19_ud.py — 378 new

- [1nephi] @1nephi 10:11
- [1nephi] @1nephi 10:17
- [1nephi] @1nephi 10:4
- [1nephi] @1nephi 11:25
- [1nephi] @1nephi 11:25
- [1nephi] @1nephi 12:4
- [1nephi] @1nephi 14:17
- [1nephi] @1nephi 14:7
- [1nephi] @1nephi 15:14
- [1nephi] @1nephi 15:18
- [1nephi] @1nephi 15:32
- [1nephi] @1nephi 16:11
- [1nephi] @1nephi 16:37
- [1nephi] @1nephi 16:8
- [1nephi] @1nephi 17:29
- [1nephi] @1nephi 17:41
- [1nephi] @1nephi 19:10
- [1nephi] @1nephi 19:15
- [1nephi] @1nephi 19:8
- [1nephi] @1nephi 20:7
- [2nephi] @2nephi 10:24
- [2nephi] @2nephi 12:12
- [2nephi] @2nephi 14:3
- [2nephi] @2nephi 16:1
- [2nephi] @2nephi 17:1
- [2nephi] @2nephi 17:17
- [2nephi] @2nephi 17:22
- [2nephi] @2nephi 17:23
- [2nephi] @2nephi 18:6
- [2nephi] @2nephi 20:10
- [2nephi] @2nephi 20:20
- [2nephi] @2nephi 21:16
- [2nephi] @2nephi 23:15
- [2nephi] @2nephi 23:15
- [2nephi] @2nephi 25:16
- [2nephi] @2nephi 25:23
- [2nephi] @2nephi 25:7
- [2nephi] @2nephi 28:16
- [2nephi] @2nephi 28:16
- [2nephi] @2nephi 28:22
- … 338 more (see the JSON)

### validate_rule_19_ud.py — 227 cleared

- [1nephi] @1nephi 13:23
- [1nephi] @1nephi 13:32
- [1nephi] @1nephi 18:1
- [1nephi] @1nephi 18:9
- [1nephi] @1nephi 6:3
- [1nephi] @1nephi 8:34
- [2nephi] @2nephi 10:15
- [2nephi] @2nephi 12:8
- [2nephi] @2nephi 14:5
- [2nephi] @2nephi 15:4
- [2nephi] @2nephi 1:27
- [2nephi] @2nephi 1:27
- [2nephi] @2nephi 24:19
- [2nephi] @2nephi 24:2
- [2nephi] @2nephi 24:3
- [2nephi] @2nephi 24:4
- [2nephi] @2nephi 25:20
- [2nephi] @2nephi 26:14
- [2nephi] @2nephi 27:14
- [2nephi] @2nephi 27:27
- [2nephi] @2nephi 27:27
- [2nephi] @2nephi 27:27
- [2nephi] @2nephi 29:8
- [2nephi] @2nephi 6:1
- [2nephi] @2nephi 6:7
- [2nephi] @2nephi 8:10
- [2nephi] @2nephi 9:41
- [2nephi] @2nephi 9:46
- [2nephi] @2nephi 9:7
- [3nephi] @3nephi 10:12
- [3nephi] @3nephi 10:3
- [3nephi] @3nephi 10:3
- [3nephi] @3nephi 10:5
- [3nephi] @3nephi 11:6
- [3nephi] @3nephi 11:9
- [3nephi] @3nephi 12:30
- [3nephi] @3nephi 13:25
- [3nephi] @3nephi 13:28
- [3nephi] @3nephi 14:13
- [3nephi] @3nephi 14:13
- … 187 more (see the JSON)

### validate_rule_21_ud.py — 5 new

- [1nephi] @1nephi 16:21 nsubj='?' + part='afflicted' (deprel=advcl)
- [alma] @alma 16:1 nsubj='peace' + part='been' (deprel=advcl)
- [alma] @alma 1:1 nsubj='king' + part='gone' (deprel=advcl)
- [alma] @alma 7:1 nsubj='?' + part='confined' (deprel=advcl)
- [jacob] @jacob 7:26 nsubj='?' + part='kept' (deprel=advcl)

### validate_rule_21_ud.py — 8 cleared

- [alma] @alma 15:16 nsubj='Amulek' + part='forsaken' (deprel=advcl)
- [alma] @alma 1:1 nsubj='Mosiah' + part='gone' (deprel=advcl)
- [alma] @alma 1:33 nsubj='man' + part='suffering' (deprel=advcl)
- [alma] @alma 3:22 nsubj='?' + part='afflicted' (deprel=advcl)
- [alma] @alma 63:5 nsubj='he' + part='being' (deprel=parataxis)
- [alma] @alma 7:1 nsubj='I' + part='confined' (deprel=advcl)
- [ether] @ether 10:9 nsubj='he' + part='being' (deprel=parataxis)
- [jacob] @jacob 7:26 nsubj='record' + part='kept' (deprel=advcl)

### validate_rule_23_ud.py — 7 cleared

- [R] [helaman] @helaman 3:3 (gap=78) surface: 'in the forty and sixth year'
- [R] [mormon] @mormon 1:14 (gap=931) surface: 'in the forty and sixth year of the reign of the judges'
- [R] [mormon] @mormon 2:18 (gap=177) surface: 'in the three hundred and sixty and third year'
- [R] [mormon] @mormon 2:21 (gap=251) surface: 'in the three hundred and sixty and fifth year'
- [R] [mormon] @mormon 2:29 (gap=37) surface: 'in the three hundred and sixty and eighth year'
- [R] [mormon] @mormon 2:4 (gap=64) surface: 'in the three hundred and forty and fifth year'
- [R] [mormon] @mormon 2:9 (gap=101) surface: 'in the three hundred and fifty and eighth year'

### validate_rule_26_ud.py — 1 new

- [alma] @alma 57:26

### validate_rule_27_ud.py — 65 new

- [1nephi] @1nephi 13:34 state=SPLIT
- [1nephi] @1nephi 16:21 state=SPLIT
- [1nephi] @1nephi 16:25 state=SPLIT
- [1nephi] @1nephi 16:31 state=SPLIT
- [1nephi] @1nephi 16:39 state=SPLIT
- [1nephi] @1nephi 16:5 state=SPLIT
- [1nephi] @1nephi 3:25 state=SPLIT
- [1nephi] @1nephi 5:21 state=MERGED
- [2nephi] @2nephi 9:15 state=SPLIT
- [3nephi] @3nephi 10:18 state=SPLIT
- [3nephi] @3nephi 11:3 state=SPLIT
- [3nephi] @3nephi 17:10 state=SPLIT
- [3nephi] @3nephi 28:20 state=SPLIT
- [3nephi] @3nephi 28:39 state=SPLIT
- [3nephi] @3nephi 2:1 state=SPLIT
- [3nephi] @3nephi 2:17 state=SPLIT
- [3nephi] @3nephi 2:19 state=SPLIT
- [3nephi] @3nephi 2:2 state=SPLIT
- [3nephi] @3nephi 3:25 state=MERGED
- [3nephi] @3nephi 4:11 state=MERGED
- [3nephi] @3nephi 4:12 state=SPLIT
- [3nephi] @3nephi 4:6 state=SPLIT
- [3nephi] @3nephi 6:14 state=SPLIT
- [3nephi] @3nephi 8:18 state=SPLIT
- [3nephi] @3nephi 8:20 state=MERGED
- [3nephi] @3nephi 8:6 state=SPLIT
- [alma] @alma 17:37 state=SPLIT
- [alma] @alma 43:51 state=SPLIT
- [alma] @alma 46:2 state=SPLIT
- [alma] @alma 47:1 state=SPLIT
- [alma] @alma 48:2 state=SPLIT
- [alma] @alma 48:20 state=MERGED
- [alma] @alma 48:3 state=SPLIT
- [alma] @alma 49:11 state=SPLIT
- [alma] @alma 55:16 state=SPLIT
- [alma] @alma 56:37 state=SPLIT
- [alma] @alma 56:8 state=SPLIT
- [alma] @alma 58:11 state=SPLIT
- [alma] @alma 62:7 state=SPLIT
- [ether] @ether 10:8 state=SPLIT
- … 25 more (see the JSON)

### validate_rule_27_ud.py — 7 cleared

- [1nephi] @1nephi 5:21 state=SPLIT
- [3nephi] @3nephi 5:22 state=SPLIT
- [3nephi] @3nephi 5:4 state=SPLIT
- [ether] @ether 13:23 state=SPLIT
- [helaman] @helaman 11:9 state=SPLIT
- [mormon] @mormon 2:12 state=SPLIT
- [mormon] @mormon 3:1 state=SPLIT

### validate_rule_28_ud.py — 12 new

- [1nephi] @1nephi 13:34
- [1nephi] @1nephi 13:34
- [1nephi] @1nephi 16:1
- [2nephi] @2nephi 1:1
- [2nephi] @2nephi 29:9
- [2nephi] @2nephi 4:11
- [3nephi] @3nephi 21:14
- [alma] @alma 11:35
- [alma] @alma 11:36
- [alma] @alma 34:28
- [alma] @alma 8:23
- [mosiah] @mosiah 15:6

### validate_rule_28_ud.py — 62 cleared

- [1nephi] @1nephi 10:11
- [1nephi] @1nephi 10:2
- [1nephi] @1nephi 11:6
- [1nephi] @1nephi 11:9
- [1nephi] @1nephi 14:8
- [1nephi] @1nephi 19:15
- [1nephi] @1nephi 21:5
- [1nephi] @1nephi 2:9
- [1nephi] @1nephi 8:36
- [2nephi] @2nephi 18:20
- [2nephi] @2nephi 1:10
- [2nephi] @2nephi 32:4
- [2nephi] @2nephi 4:10
- [3nephi] @3nephi 11:16
- [3nephi] @3nephi 15:11
- [3nephi] @3nephi 18:10
- [3nephi] @3nephi 18:5
- [3nephi] @3nephi 20:10
- [3nephi] @3nephi 20:28
- [3nephi] @3nephi 20:9
- [3nephi] @3nephi 22:6
- [3nephi] @3nephi 27:33
- [alma] @alma 10:19
- [alma] @alma 10:19
- [alma] @alma 10:28
- [alma] @alma 14:10
- [alma] @alma 17:29
- [alma] @alma 18:4
- [alma] @alma 19:10
- [alma] @alma 20:24
- [alma] @alma 20:3
- [alma] @alma 22:8
- [alma] @alma 27:4
- [alma] @alma 30:23
- [alma] @alma 30:44
- [alma] @alma 34:34
- [alma] @alma 44:19
- [alma] @alma 45:12
- [alma] @alma 45:12
- [alma] @alma 55:8
- … 22 more (see the JSON)

### validate_rule_29_ud.py — 23 new

- [1nephi] @1nephi 21:5 gov='formed' (lemma=form, VERB) / to-bring
- [2nephi] @2nephi 2:10 gov='opposition' (lemma=opposition, NOUN) / to-answer
- [2nephi] @2nephi 2:29 gov='giveth' (lemma=give, VERB) / to-bring
- [3nephi] @3nephi 6:15 gov='stirring' (lemma=stir, NOUN) / to-do
- [3nephi] @3nephi 6:26 gov='taken' (lemma=take, VERB) / to-judged
- [alma] @alma 26:3 gov='made' (lemma=make, VERB) / to-bring
- [alma] @alma 27:12 gov='stir' (lemma=stir, VERB) / to-slay
- [alma] @alma 32:5 gov='labored' (lemma=labore, VERB) / to-build
- [alma] @alma 42:15 gov='atoneth' (lemma=atone, VERB) / to-bring
- [alma] @alma 50:33 gov='head' (lemma=head, VERB) / to-stop
- [alma] @alma 52:7 gov='sent' (lemma=send, VERB) / to-strengthen
- [alma] @alma 57:4 gov='fled' (lemma=flead, VERB) / to-fortify
- [alma] @alma 5:3 gov='power' (lemma=power, NOUN) / to-do
- [alma] @alma 63:2 gov='do' (lemma=do, VERB) / to-keep
- [ether] @ether 11:21 gov='send' (lemma=send, VERB) / to-possess
- [ether] @ether 14:22 gov='strewed' (lemma=strew, VERB) / to-become
- [ether] @ether 8:16 gov='kept' (lemma=keep, VERB) / to-administer
- [helaman] @helaman 16:20 gov='handed' (lemma=hand, VERB) / to-cause
- [jacob] @jacob 2:9 gov='constrained' (lemma=compel, VERB) / to-admonish
- [moroni] @moroni 6:6 gov='meet' (lemma=fit, VERB) / to-partake
- [mosiah] @mosiah 29:16 gov='king' (lemma=king, NOUN) / to-rule
- [mosiah] @mosiah 29:39 gov='judges' (lemma=judge, NOUN) / to-judge
- [mosiah] @mosiah 6:1 gov='covenant' (lemma=covenant, NOUN) / to-keep

### validate_rule_29_ud.py — 26 cleared

- [1nephi] @1nephi 15:33 gov='stand' (lemma=stand, VERB) / to-judged
- [1nephi] @1nephi 21:5 gov='be' (lemma=be, VERB) / to-bring
- [2nephi] @2nephi 10:23 gov='act' (lemma=act, VERB) / to-choose
- [2nephi] @2nephi 2:10 gov='is' (lemma=be, VERB) / to-answer
- [2nephi] @2nephi 5:3 gov='belongs' (lemma=belong, VERB) / to-rule
- [3nephi] @3nephi 6:15 gov='stirring' (lemma=stirring, NOUN) / to-do
- [3nephi] @3nephi 6:26 gov='brought' (lemma=bring, VERB) / to-judged
- [3nephi] @3nephi 6:3 gov='have' (lemma=have, VERB) / to-subsist
- [alma] @alma 26:3 gov='instruments' (lemma=instrument, NOUN) / to-bring
- [alma] @alma 27:11 gov='stir' (lemma=stir, VERB) / to-slay
- [alma] @alma 32:5 gov='labored' (lemma=labor, VERB) / to-build
- [alma] @alma 52:7 gov='number' (lemma=number, NOUN) / to-strengthen
- [alma] @alma 5:2 gov='consecrated' (lemma=consecrate, VERB) / to-be
- [alma] @alma 5:2 gov='power' (lemma=power, NOUN) / to-do
- [ether] @ether 11:21 gov='people' (lemma=people, NOUN) / to-possess
- [ether] @ether 14:22 gov='leaving' (lemma=leave, VERB) / to-become
- [helaman] @helaman 16:20 gov='tradition' (lemma=tradition, NOUN) / to-cause
- [helaman] @helaman 1:13 gov='appointed' (lemma=appoint, VERB) / to-be
- [jacob] @jacob 1:8 gov='rebel' (lemma=rebel, VERB) / to-provoke
- [jacob] @jacob 5:46 gov='preserve' (lemma=preserve, VERB) / to-laid
- [mormon] @mormon 7:7 gov='dwell' (lemma=dwell, VERB) / to-sing
- [moroni] @moroni 6:6 gov='meet' (lemma=meet, VERB) / to-partake
- [mosiah] @mosiah 16:10 gov='stand' (lemma=stand, VERB) / to-judged
- [mosiah] @mosiah 29:16 gov='kings' (lemma=king, NOUN) / to-rule
- [mosiah] @mosiah 2:4 gov='man' (lemma=man, NOUN) / to-be
- [mosiah] @mosiah 6:1 gov='entered' (lemma=enter, VERB) / to-keep

### validate_severed_complement_ud.py — 37 new

- [1nephi] @1nephi 21:5 gov='saith'(say) mark='though' frame- ccomp-
- [1nephi] @1nephi 4:32 gov='spake'(speak) mark='if' frame- ccomp-
- [R] [1nephi] @1nephi 12:23 gov='beheld'(see) mark='after' frame- ccomp-
- [R] [1nephi] @1nephi 14:5 gov='beheld'(see) mark='if' frame- ccomp-
- [R] [1nephi] @1nephi 21:18 gov='saith'(say) mark='as' frame- ccomp-
- [R] [1nephi] @1nephi 4:32 gov='spake'(speak) mark='as' frame- ccomp-
- [R] [1nephi] @1nephi 4:32 gov='spake'(speak) mark='if' frame- ccomp-
- [R] [2nephi] @2nephi 24:8 gov='saying'(say) mark='since' frame- ccomp-
- [R] [2nephi] @2nephi 25:20 gov='say'(say) mark='as' frame- ccomp-
- [R] [2nephi] @2nephi 31:13 gov='know'(know) mark='if' frame- ccomp-
- [R] [2nephi] @2nephi 31:14 gov='saying'(say) mark='after' frame- ccomp-
- [R] [2nephi] @2nephi 32:5 gov='say'(say) mark='if' frame- ccomp-
- [R] [3nephi] @3nephi 3:8 gov='swear'(swear) mark='if' frame- ccomp-
- [R] [3nephi] @3nephi 4:16 gov='suppose'(suppose) mark='if' frame- ccomp-
- [R] [3nephi] @3nephi 9:14 gov='say'(say) mark='if' frame- ccomp-
- [R] [alma] @alma 10:19 gov='say'(say) mark='if' frame- ccomp-
- [R] [alma] @alma 12:23 gov='said'(say) mark='if' frame- ccomp-
- [R] [alma] @alma 12:33 gov='saying'(say) mark='if' frame- ccomp-
- [R] [alma] @alma 20:23 gov='said'(say) mark='if' frame- ccomp-
- [R] [alma] @alma 20:24 gov='said'(say) mark='if' frame- ccomp-
- [R] [alma] @alma 20:26 gov='said'(say) mark='because' frame- ccomp-
- [R] [alma] @alma 22:16 gov='said'(say) mark='if' frame- ccomp-
- [R] [alma] @alma 22:6 gov='said'(say) mark='if' frame- ccomp-
- [R] [alma] @alma 36:9 gov='said'(say) mark='if' frame- ccomp-
- [R] [alma] @alma 43:10 gov='knew'(know) mark='if' frame- ccomp-
- [R] [alma] @alma 46:24 gov='said'(say) mark='as' frame- ccomp-
- [R] [alma] @alma 52:37 gov='said'(say) mark='if' frame- ccomp-
- [R] [alma] @alma 7:14 gov='saith'(say) mark='if' frame- ccomp-
- [R] [ether] @ether 3:26 gov='said'(say) mark='if' frame- ccomp-
- [R] [helaman] @helaman 11:14 gov='saidst'(say) mark='if' frame- ccomp-
- [R] [helaman] @helaman 15:17 gov='saith'(say) mark='if' frame- ccomp-
- [R] [moroni] @moroni 10:23 gov='said'(say) mark='if' frame- ccomp-
- [R] [moroni] @moroni 7:33 gov='said'(say) mark='if' frame- ccomp-
- [R] [mosiah] @mosiah 12:29 gov='said'(say) mark='if' frame- ccomp-
- [R] [mosiah] @mosiah 12:33 gov='know'(know) mark='if' frame- ccomp-
- [R] [mosiah] @mosiah 2:21 gov='say'(say) mark='if' frame- ccomp-
- [R] [mosiah] @mosiah 2:36 gov='say'(say) mark='after' frame- ccomp-

### validate_severed_complement_ud.py — 28 cleared

- [1nephi] @1nephi 7:15 gov='speak'(speak) mark='if' frame- ccomp-
- [R] [1nephi] @1nephi 4:14 gov='saying'(say) mark='as' frame- ccomp-
- [R] [3nephi] @3nephi 28:3 gov='said'(say) mark='after' frame- ccomp-
- [R] [3nephi] @3nephi 29:1 gov='say'(say) mark='when' frame- ccomp-
- [R] [alma] @alma 11:22 gov='said'(say) mark='if' frame- ccomp-
- [R] [alma] @alma 24:19 gov='see'(see) mark='when' frame- ccomp-
- [R] [alma] @alma 30:18 gov='telling'(tell) mark='when' frame- ccomp-
- [R] [alma] @alma 30:43 gov='said'(say) mark='if' frame- ccomp-
- [R] [alma] @alma 36:1 gov='swear'(swear) mark='as' frame- ccomp-
- [R] [alma] @alma 36:30 gov='know'(know) mark='as' frame- ccomp-
- [R] [alma] @alma 36:30 gov='know'(know) mark='as' frame- ccomp-
- [R] [alma] @alma 38:5 gov='remember'(remember) mark='as' frame- ccomp-
- [R] [alma] @alma 40:11 gov='known'(know) mark='as' frame- ccomp-
- [R] [alma] @alma 42:11 gov='remember'(remember) mark='as' frame- ccomp-
- [R] [alma] @alma 44:13 gov='saying'(say) mark='as' frame- ccomp-
- [R] [alma] @alma 5:26 gov='say'(say) mark='if' frame- ccomp-
- [R] [alma] @alma 9:13 gov='said'(say) mark='as' frame- ccomp-
- [R] [alma] @alma 9:13 gov='saying'(say) mark='as' frame- ccomp-
- [R] [alma] @alma 9:14 gov='remember'(remember) mark='as' frame- ccomp-
- [R] [enos] @enos 1:14 gov='swore'(swear) mark='if' frame- ccomp-
- [R] [ether] @ether 4:16 gov='Remember'(remember) mark='when' frame- ccomp-
- [R] [helaman] @helaman 5:12 gov='remember'(remember) mark='when' frame- ccomp-
- [R] [jarom] @jarom 1:9 gov='saying'(say) mark='as' frame- ccomp-
- [R] [mosiah] @mosiah 15:10 gov='say'(say) mark='when' frame- ccomp-
- [R] [mosiah] @mosiah 17:14 gov='saying'(say) mark='as' frame- ccomp-
- [R] [mosiah] @mosiah 18:8 gov='said'(say) mark='as' frame- ccomp-
- [R] [mosiah] @mosiah 19:19 gov='sworn'(swear) mark='if' frame- ccomp-
- [R] [mosiah] @mosiah 2:36 gov='say'(say) mark='if' frame- ccomp-
