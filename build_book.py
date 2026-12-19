#!/usr/bin/env python3
"""
Book of Mormon Reading Edition — Modular Book Builder
Processes ATU-format source files (one ATU per line) into individual
book HTML fragments for the modular site structure (books/*.html).

Usage:
  Single book:  python3 build_book.py BOOK_ID source.txt [--out books/]
  All books:    python3 build_book.py --all [--out books/]

The --all mode reads from a booklist.txt file (one "bookid filename" pair per line).

Output: books/BOOKID.html — a standalone fragment containing just the
<div id="book-BOOKID" class="book-content"> ... </div> block.
These drop directly into the modular shell's books/ folder.
"""

import re, sys, os, json
from collections import defaultdict
from pathlib import Path

# ============================================================================
# QUIET SWAPS — High-frequency archaic words that don't need dotted underlines.
# These still get swapped in Aid mode but won't have visual decoration,
# because they appear so often that underlining them creates visual noise.
# Uses lowercase canonical forms; matching is case-insensitive.
QUIET_ARCHAICS = {
    'unto', 'wherefore', 'ye', 'thee', 'thou', 'thy', 'thine', 'mine',
    'yea', 'nay', 'hath', 'doth', 'hast', 'shalt', 'dost', 'wilt',
    'canst', 'didst', 'shouldst', 'wouldst', 'wast', 'hadst', 'saidst',
    'nevertheless', 'exceedingly', 'exceeding', 'insomuch',
    'spake', 'beheld', 'smitten', 'smote',
    'hither', 'thither', 'whither', 'whence',
    'brethren', 'whereby', 'wherewith', 'amongst',  # thereof removed (Class F: preserved, not swapped)
    'it came to pass', 'it shall come to pass',
}

# ============================================================================
# SWAP LEXICON — Single source of truth for all archaic word modernization
# ============================================================================

# AICTP (wayyehi) swaps — "it came to pass" → contextual modern equivalents
# These are handled specially in apply_swaps via regex (not word-boundary).
# No trailing spaces here — matching is done with regex that handles both
# mid-line (followed by space) and end-of-line (followed by newline/EOL) cases.
AICTP_SWAPS = [
    # "that" variants (longest first)
    ("And now behold it came to pass that", "And now behold"),
    ("And now behold it came to pass", "And now behold"),
    ("And now it came to pass that", "And now"),
    ("Now, it came to pass that", "Now,"),
    ("Now it came to pass that", "Now"),
    ("Behold, it came to pass that", "Then behold,"),
    ("Wherefore, it came to pass that", "And so"),
    ("Wherefore it came to pass that", "And so"),
    ("Therefore it came to pass that", "Therefore"),
    ("But it came to pass that", "But then"),
    ("For it came to pass that", "For"),
    ("And it came to pass that", "And then"),
    ("and it came to pass that", "and then"),
    ("for it came to pass that", "for"),
    ("for it came to pass", "for"),
    ("for it shall come to pass that", "for"),
    ("for it shall come to pass", "for"),
    ("thus it came to pass that", "thus"),
    ("before it came to pass that", "before"),
    ("behold it came to pass that", "then behold"),
    # Bare / comma variants (no "that")
    ("And now it came to pass,", "And now,"),
    ("And now it came to pass", "And now"),
    ("But it came to pass,", "But then,"),
    ("But it came to pass", "But then"),
    ("Now it came to pass", "Now"),
    ("For it came to pass", "For"),
    ("thus it came to pass,", "thus,"),
    ("Behold, it came to pass", "Then behold,"),
    ("behold it came to pass", "then behold"),
    ("Therefore it came to pass", "Therefore"),
    ("before it came to pass", "before"),
    ("And it came to pass,", "And then,"),
    ("And it came to pass", "And then"),
    ("and it came to pass", "and then"),
    # Bare mid-sentence (no prefix)
    ("it came to pass that", "then"),
    ("it came to pass,", "then,"),
    ("it came to pass", "then"),

    # ── Future tense: "it shall come to pass" ──
    # "that" variants (longest first)
    ("And now it shall come to pass that", "And now"),
    ("Wherefore it shall come to pass that", "And so"),
    ("Therefore it shall come to pass that", "Therefore"),
    ("But behold, it shall come to pass that", "But behold,"),
    ("But it shall come to pass that", "But then"),
    ("For it shall come to pass that", "For"),
    ("And it shall come to pass that", "And then"),
    ("and it shall come to pass that", "and then"),
    ("And behold it shall come to pass that", "And behold,"),
    ("And again it shall come to pass that", "And again"),
    ("Yea, and it shall come to pass that", "Yea, and"),
    # "in that day" variants
    ("And it shall come to pass in that day,", "And in that day,"),
    ("And it shall come to pass in that day", "And in that day"),
    ("and it shall come to pass in that day", "and in that day"),
    # Bare / comma variants (no "that")
    ("And it shall come to pass,", "And then,"),
    ("And it shall come to pass", "And then"),
    ("and it shall come to pass", "and then"),
    ("For it shall come to pass", "For"),
    ("But behold, it shall come to pass", "But behold,"),
    ("Wherefore it shall come to pass", "And so"),
    ("Therefore it shall come to pass", "Therefore"),
    # Bare mid-sentence
    ("it shall come to pass that", "then"),
    ("it shall come to pass,", "then,"),
    ("it shall come to pass", "then"),
]
# the same formulas written "…to pass, that": the 'that' goes with the formula, or the modern view reads "And then, that if"
AICTP_SWAPS += [(a[:-5] + ", that", b) for a, b in AICTP_SWAPS if a.endswith(" that")]

COMPOUND_SWAPS = [
    ("go to", "go"),  # archaic interjection (only when followed by , or ;)
    ("none other object save it be", "no other purpose except"),
    ("exceeding of all", "beyond all"), ("Exceeding of all", "Beyond all"),
    ("inasmuch as", "to the degree that"), ("Inasmuch as", "To the degree that"),
    # Stan 2026-11-30: "all manner of infirmities" -> "all kinds of weaknesses" (Mosiah 3:5,
    # Alma 7:11 …). Only "all manner of" - "after the manner of" means "in the way of".
    ("all manner of", "all kinds of"), ("All manner of", "All kinds of"),
    # Mosiah 2:16-17 — archaic "only" = "really/truly" (theological redirection,
    # not modern "merely"). Benjamin: service to you WAS really service to God;
    # when ye serve fellows, ye are really serving God. Phrase-specific to
    # avoid collision with modern-sense "only" elsewhere in the corpus.
    ("only been in the service", "really been in the service"),
    ("only in the service", "really in the service"),
    # ── Structural speed bump phrase swaps ──
    ("for the space of", "for"), ("For the space of", "For"),
    # Added 2026-04-12: see Class J audit — impersonal KJV idioms. Must fire
    # before the -eth → -s rule in KNOWN_ETH or we get "it supposes me".
    ("it supposeth me", "it seems to me"), ("It supposeth me", "It seems to me"),
    ("it whispereth me", "it whispers to me"), ("It whispereth me", "It whispers to me"),
    ("seemeth me", "seems to me"), ("Seemeth me", "Seems to me"),
    ("methinks", "I think"), ("Methinks", "I think"),
    # Round 2 cleanup: Moroni 8:11 cascading "unto" sequence — fix the idiom.
    ("baptism is unto repentance", "baptism is for repentance"),
    ("must needs be", "must be"), ("must needs", "must"),
    # Added 2026-04-12: see Class J audit — 3 Ne 3:8 "on the morrow month" is
    # an archaic "within a month" idiom. Must fire BEFORE "on the morrow".
    ("on the morrow month", "within a month"), ("On the morrow month", "Within a month"),
    ("on the morrow", "the next day"), ("On the morrow", "The next day"),
    # Stan 2026-12-04 ("without the walls - this feels like it needs an archaic swap as well to 'outside'"): spatial
    # "without" = outside. Only the place phrases - every other "without" in the corpus means "lacking" ("without
    # faith", "without ceasing") and stays. 1 Ne 4:4, 4:5, 4:24, 4:27 and Mosiah 21:19 (walls); Mosiah 21:23 (gates);
    # Mosiah 7:10 (gate); Ether 12:21 (veil); and the one adverb, Alma 55:22 "surrounded by the Nephites without"
    ("without the walls", "outside the walls"), ("Without the walls", "Outside the walls"),
    ("without the gates", "outside the gates"), ("without the gate", "outside the gate"),
    ("without the veil", "outside the veil"),
    ("by the Nephites without", "by the Nephites outside"),

    ("from this time henceforth", "from now on"), ("From this time henceforth", "From now on"),
    ("from that time henceforth", "from then on"), ("From that time henceforth", "From then on"),
    ("from thenceforth", "from then on"), ("From thenceforth", "From then on"),
    ("is thenceforth", "is then"), ("shall be thenceforth", "shall then be"),
    # Removed 2026-04-12: see Class J audit — produced "from from now on"
    # (2 Ne 19:7) and "from then on and forever" (2 Ne 29:9). Preserve "henceforth."
    # ("it henceforth", "it from now on"),
    # ("henceforth", "from now on"), ("Henceforth", "From now on"),
    ("in the which", "in which"), ("In the which", "In which"),
    ("in nowise", "in no way"), ("In nowise", "In no way"),
    ("on this wise", "in this way"), ("On this wise", "In this way"),
    ("things of naught", "worthless things"), ("thing of naught", "worthless thing"),
    ("set him at naught", "treated him with contempt"), ("set them at naught", "treated them with contempt"),
    ("set it at naught", "treated it with contempt"),
    ("set at naught", "treated with contempt"), ("setteth at naught", "treats with contempt"),
    # ── "hence" temporal vs spatial ──
    ("days hence", "days from now"), ("years hence", "years from now"),
    ("gone hence", "passed on"), ("Gone hence", "Passed on"),
    # ── "hiss" scorn vs summon (Isaiah "whistle" stays as fallback) ──
    ("a hiss and", "an object of scorn and"), ("a hiss,", "an object of scorn,"),
    ("hiss, nor spurn", "mock, nor spurn"),
    # ── "exceedingly" collision fixes ──
    ("more exceedingly", "even more"), ("More exceedingly", "Even more"),
    ("exceedingly rejoiced", "greatly rejoiced"),
    ("affrighted exceedingly", "terrified"), ("Affrighted exceedingly", "Terrified"),
    ("wax exceedingly", "grow very"), ("Wax exceedingly", "Grow very"),
    ("waxed exceedingly", "grew very"), ("Waxed exceedingly", "Grew very"),
    ("worn exceedingly", "badly worn"),
    ("seen exceedingly", "seen very"),
    ("destroyed exceedingly", "destroyed very"),
    ("fall exceedingly", "fall very"), ("fell exceedingly", "fell very"),
    ("exercising exceedingly great", "exercising tremendous"),
    # ── "fear lest" collision: avoid "fear for fear that" stutter ──
    # Use "fear that" not "afraid that" — "fear" is often a noun governed
    # by "with"/"in" (e.g. "with fear lest..."), where "afraid" doesn't compose.
    ("fear lest", "fear that"), ("Fear lest", "Fear that"),
    ("for fear lest", "for fear that"),
    # (Sentence-initial "Notwithstanding [pronoun]" + "notwithstanding+being"
    #  phrases handled in special-case logic below — see _notw_phrases)
    # ── Imperative + emphatic ye/thou → drop pronoun ──
    # Multi-word patterns (must fire before simple ye→you swap)
    ("Depart ye, depart ye, go ye out", "Depart, depart, go out"),
    ("Repent ye, repent ye,", "Repent, repent,"),
    ("Repent ye, repent ye!", "Repent, repent!"),
    ("O repent ye, repent ye!", "O repent, repent!"),
    ("repent ye, repent ye,", "repent, repent,"),
    ("Turn ye, turn ye", "Turn, turn"),
    ("Repent ye, repent,", "Repent, repent,"),
    ("Rejoice not thou,", "Rejoice not,"),
    ("Follow thou me", "Follow me"),
    ("Hearken unto us, and hear ye our precept", "Hearken unto us, and hear our precept"),
    # Single verb+ye/thou patterns (alphabetical)
    ("Be thou", "Be"), ("be thou", "be"),
    ("Behold ye,", "Behold,"),
    ("Bring ye", "Bring"),
    ("cast ye", "cast"),
    ("Cease ye", "Cease"),
    ("Choose ye", "Choose"),
    ("Come ye,", "Come,"), ("Come ye ", "Come "),
    ("come ye", "come"),
    ("declare ye", "declare"),
    ("Depart ye,", "Depart,"),
    # ("do ye", "do") — REMOVED 2026-04-12: in BoM "do ye" is exclusively
    # interrogative ("Why do ye suppose...?"), so ye must swap to "you", not
    # be dropped. The standalone ye→you swap in SIMPLE_SWAPS handles it.
    ("Enter ye", "Enter"),
    ("fear ye", "fear"),
    ("flee ye", "flee"),
    ("get thou", "get"),
    ("Go ye", "Go"), ("go ye", "go"),
    ("Hear ye", "Hear"), ("hear ye", "hear"),
    ("hearken ye", "hearken"),
    ("Howl ye", "Howl"),
    ("judge ye", "judge"),
    ("Know ye not", "Do you not know"), ("Know ye not,", "Do you not know,"),
    ("Know ye that", "Know that"), ("Know ye,", "Know,"),
    ("know ye that", "know that"),
    ("Lift ye", "Lift"),
    ("look ye", "look"),
    ("pray ye", "pray"),
    ("Prepare ye", "Prepare"), ("prepare ye", "prepare"),
    ("Remember ye", "Remember"),
    ("Repent ye,", "Repent,"), ("Repent ye ", "Repent "),
    ("repent ye,", "repent,"), ("repent ye ", "repent "),
    ("say ye", "say"), ("Say ye", "Say"),
    ("see ye", "see"),
    ("seek ye", "seek"),
    ("Take thou", "Take"),
    ("turn thou", "turn"), ("turn ye", "turn"),
    # ── Participle fixes: have/has/had + archaic past → correct past participle ──
    ("hast beheld", "have seen"), ("hath beheld", "has seen"),
    ("had beheld", "had seen"), ("have beheld", "have seen"),
    ("has beheld", "has seen"),  # post-hath swap
    ("never have beheld", "never have seen"), ("never had beheld", "never had seen"),
    ("hast spake", "have spoken"), ("hath spake", "has spoken"),
    ("had spake", "had spoken"), ("have spake", "have spoken"),
    ("hast spoken", "have spoken"),  # hast→have participle fix
    # ── yea, even → yes, even (simplified: "yea" always → "yes") ──
    ("yea, even", "yes, even"), ("Yea, even", "Yes, even"),
    ("yea even", "yes even"), ("Yea even", "Yes even"),
    # ── "lest that" preserved (Class E audit fix) ──
    # Dropped 2026-04-12: produced "feared ... for fear that" stutter (Hel 2:11,
    # Alma 22:22). "Lest" in all forms is now preserved.
    # ("lest that", "for fear that"),
    # ── abomination(s): "horrible sin(s)" (Stan 2026-12-16, typed in atu-method's session: "is "evil practice(s)" too weak?
    # maybe "horrible sins?"", then "horrible sins, smooth those spots"). The general swap is below; these smooth the spots
    # where it reads badly (private reviews/gloss-abominations-2026-12-16/measure-horrible.txt). The old "wickedness /
    # iniquity and abominations" -> "evil deeds" rules are gone: they only avoided a doubled "wicked", which "horrible
    # sins" does not make.
    # after an adjective the adjective carries the weight: plain "sin(s)"
    ("secret abominations", "secret sins"), ("great abomination", "great sin"), ("such abominations", "such sins"),
    ("much abomination", "much sin"), ("wicked abominations", "wicked sins"), ("wicked abomination", "wicked sin"),
    # beside "sins" in the same verse: another noun, the strength kept (Alma 39:5, "above all sins" on the next line;
    # Moroni 9:15 "hide their sins, and wickedness, and abominations"; 3 Ne 5:3 "forsake all their sins, / and their
    # abominations")
    ("are an abomination in the sight of the Lord", "are a horrible thing in the sight of the Lord"),
    ("sins, and wickedness, and abominations", "sins, and wickedness, and horrible deeds"),
    ("and their abominations, and their whoredoms", "and their horrible deeds, and their whoredoms"),
    # "mother of abominations" → biblical title (Rev 17), keep as-is
    ("mother of abominations", "mother of abominations"),
    ("hither and thither", "this way and that"),
    # Changed 2026-04-12: see Class J audit — "in other words" implies
    # restatement; wrong for Jarom 1:8 list-end and Omni 1:3 narrative use.
    # Also adds "like unto → like" (was producing stilted "like to" via cascade).
    ("like unto", "like"), ("Like unto", "Like"),
    # Round 2 cleanup: "in fine" can be discourse marker (in summary) or part of
    # "in [adjective] X" (Jarom 1:8 "in fine workmanship"). Only fire on the
    # discourse marker (followed by comma). The bare "in fine" → "in short"
    # was misfiring on adjectival use.
    ("in fine,", "in short,"), ("In fine,", "In short,"),
    ("an account", "a record"), ("lust after", "desire"),
    ("save two churches only", "only two churches"), ("save a few only", "only a few"),
    # Class J cleanup 2026-04-12: targeted "have save it be one wife" → "have only one wife"
    # (Jacob 2:27, 3:5) MUST fire before the bare "save it be → except" rule.
    ("have save it be one wife", "have only one wife"),
    ("have save it were one wife", "have only one wife"),
    ("should have save it be one wife", "should have only one wife"),
    ("should have save it were one wife", "should have only one wife"),
    # `save it were/be X` → modernize ONLY the vocabulary item `save` → `except`;
    # preserve the subject+verb (`it were` / `it be`). Earlier collapse to
    # `except` dropped the subject-verb pair, which broke 6 cases where the
    # continuation was a participial or VP that needs the subject (Alma 31:38
    # "save it were swallowed up in the joy of Christ" → "except swallowed up"
    # was the Stan-flagged failure mode). Preserving "it were/be" works for
    # all 123 corpus instances and aligns rendering with the 22 `except it
    # were/be` raw cases in v2-mine that carry no swap (full consistency in
    # modern mode). Codified 2026-05-17.
    ("save it were", "except it were"), ("save it be", "except it be"), ("save that", "except that"),
    ("Thou mightest", "You might"), ("thou mightest", "you might"),
    ("Thou knowest", "You know"), ("thou knowest", "you know"),
    ("Thou shalt", "You shall"), ("thou shalt", "you shall"),
    ("Thou hast", "You have"), ("thou hast", "you have"),
    ("Thou wilt", "You will"), ("thou wilt", "you will"),
    ("Thou dost", "You do"), ("thou dost", "you do"),
    ("Thou art", "You are"), ("thou art", "you are"),
    ("wilt thou", "will you"), ("Wilt thou", "Will you"),
    ("art thou", "are you"), ("Art thou", "Are you"),
    # ── Inverted -est thou questions → "Do you [verb]" ──
    ("Believest thou", "Do you believe"), ("believest thou", "do you believe"),
    ("Knowest thou", "Do you know"), ("knowest thou", "do you know"),
    ("Deniest thou", "Do you deny"), ("deniest thou", "do you deny"),
    ("Seest thou", "Do you see"), ("seest thou", "do you see"),
    ("Sawest thou", "Did you see"), ("sawest thou", "did you see"),
    ("Rememberest thou", "Do you remember"), ("rememberest thou", "do you remember"),
    ("beholdest thou", "do you behold"), ("beheldest thou", "did you behold"),
    ("desirest thou", "do you desire"),
    ("sayest thou", "do you say"),
    ("prayest thou", "do you pray"),
    ("persecutest thou", "do you persecute"),
    ("commandest thou", "do you command"),
    ("comest thou", "do you come"),
    # ── Inverted ye/you questions → "Do you [verb]" ──
    ("What say ye", "What do you say"), ("what say ye", "what do you say"),
    ("What mean ye", "What do you mean"), ("what mean ye", "what do you mean"),
    ("what know ye", "what do you know"), ("What know ye", "What do you know"),
    ("Suppose ye", "Do you suppose"), ("suppose ye", "do you suppose"),
    # ── Imperative ye → drop ye for natural English ──
    ("Know ye that", "Know that"), ("know ye that", "know that"),
    ("Remember ye the", "Remember the"),
    # ── Non-inverted thou + -est (common patterns not yet caught) ──
    ("thou seest", "you see"), ("Thou seest", "You see"),
    ("thou mayest", "you may"), ("Thou mayest", "You may"),
    ("thou beholdest", "you behold"), ("Thou beholdest", "You behold"),
    ("thou desirest", "you desire"), ("Thou desirest", "You desire"),
    ("thou believest", "you believe"), ("Thou believest", "You believe"),
    ("thou sayest", "you say"), ("Thou sayest", "You say"),
    ("thou prayest", "you pray"), ("thou goest", "you go"),
    ("thou livest", "you live"), ("thou workest", "you work"),
    ("thou heardest", "you heard"), ("thou speakest", "you speak"),
    ("thou beheldest", "you beheld"),
    ("thou comfortedst", "you comforted"), ("thou receivedst", "you received"),
    # ── Collision guards ──
    ("from thence", "from there"),
    ("from whence", "from where"),
    # ── "succoring" before "succor" simple swap ──
    ("succoring", "helping"), ("Succoring", "Helping"),
    ("succored", "helped"), ("Succored", "Helped"),
    ("did murmur", "complained"), ("did exhort", "urged"),
    # confound — "silenced" for debate sense; base form gets "confuse" for language sense
    ("did confound", "silenced"),
    ("confound the language", "confuse the language"),
    ("not confound us", "not confuse us"),
    ("did engraven", "engraved"),
    ("should engraven", "should engrave"), ("might engraven", "might engrave"),
    ("could engraven", "could engrave"), ("would engraven", "would engrave"),
    ("shall engraven", "shall engrave"), ("shalt engraven", "shall engrave"),
    ("will engraven", "will engrave"), ("wilt engraven", "will engrave"),
    ("may engraven", "may engrave"), ("can engraven", "can engrave"),
    ("mayest engraven", "may engrave"), ("canst engraven", "can engrave"),
    ("to engraven", "to engrave"),
    ("did slay", "killed"), ("did smite", "struck"),
    # Did + compound verb (shared auxiliary: "did X and Y exceedingly")
    ("did quake and tremble exceedingly", "quaked and trembled greatly"),
    ("did fear and tremble exceedingly", "feared and trembled greatly"),
    ("did multiply and wax exceedingly", "multiplied and grew very"),
    ("did multiply and prosper exceedingly", "multiplied and prospered greatly"),
    # Doth + adverb + verb (pre-collapse to avoid "does greatly rejoice")
    ("doth exceedingly rejoice", "rejoices greatly"),
    ("doth immediately bless", "immediately blesses"),
    ("doth speedily drag", "speedily drags"),
    ("doth rightly belong", "rightly belongs"),
    # Bowels — figurative (seat of emotion / mercy).
    # Affective uses (bowels are/may be filled with X) → "innermost being",
    # not "heart" — the EME "bowels" denotes the VISCERAL seat of compassion
    # (Hebrew rachamim, Greek splanchna; maternal-yearning + active "moved by"
    # connotations) which "heart" (chest + courage + love) doesn't carry.
    # "Innermost being" preserves location-of-self semantics without naming
    # a body part, avoids the "feelings filled with compassion" container-
    # contents tautology, and works in all 3 affective contexts including
    # Alma 7:12's "according to the flesh" incarnation parallel.
    # Codified 2026-05-17 (Stan-confirmed analysis).
    #
    # Genitive uses ("bowels of mercy") → "depths of mercy" — idiomatic
    # register-shift; "innermost being of mercy" doesn't fit.
    # Lineage ("offspring of thy bowels") and literal-figurative ("bowels of
    # my mother" = womb) keep their existing targeted swaps.
    ("bowels of mercy", "depths of mercy"),
    ("bowels are filled with compassion", "innermost being is filled with compassion"),
    ("bowels are filled with mercy", "innermost being is filled with mercy"),
    ("bowels may be filled with mercy", "innermost being may be filled with mercy"),
    ("offspring of thy bowels", "offspring of your body"),
    ("bowels of my mother", "womb of my mother"),
    # Loins — figurative (lineage) vs literal (waist)
    ("fruit of my loins", "fruit of my lineage"),
    ("fruit of thy loins", "fruit of your lineage"),
    ("fruit of his loins", "fruit of his lineage"),
    ("fruit of the loins", "fruit of the lineage"),
    ("seed of thy loins", "seed of your lineage"),
    ("spokesman of thy loins", "spokesman of your lineage"),
    # Removed 2026-04-12: see Class J audit — Mosiah 29:32 "this contrast
    # should be no more in this land" erases a key political concept.
    # Preserve "inequality" — it is modern English.
    # ("inequality among the people", "contrast between the people"),
    # ("all their inequality", "all the contrast between them"),
    # ("no inequality among them", "no contrast between them"),
    # ("inequality of man", "contrast between men"),
    # ("this inequality", "this contrast"),
    # ("a great inequality", "a great contrast"),
    # ── "check" as restraint/halt ──
    ("a great check", "a great halt"),
    ("were checked as to", "were halted in"),
    ("to check them", "to stop them"),
    # ── Pronoun collision: thee/thou adjacency → "you, you" (insert comma) ──
    ("unto thee ye", "to you, you"),
    ("from thee thou", "from you, you"),
    ("thee thou", "you, you"),  # catch-all for other adjacencies
    # ── Isaiah archaic phrases ──
    ("forasmuch as", "because"), ("Forasmuch as", "Because"),
    ("hardly bestead", "hard-pressed"),
    ("teil tree", "terebinth"),
    ("mean man", "common man"),
    ("narrowly look upon", "look closely at"),
    ("doleful creatures", "mournful creatures"),
    ("cockatrice's", "viper's"), ("Cockatrice's", "Viper's"),  # before simple cockatrice swap
    # ── Isaiah false friends & opaque phrases (batch 2) ──
    ("ragged rocks", "jagged rocks"),
    ("smite with a scab", "smite with sores"),
    ("a rent", "a torn rag"),
    ("stout heart", "proud heart"),
    ("stout against", "harsh against"),
    ("cunning artificer", "skilled craftsman"),
    ("round tires like the moon", "crescent ornaments"),
    ("pleasant pictures", "beautiful craft"),
    ("wanton eyes", "flirtatious eyes"),
    ("walking and mincing as they go", "walking and taking dainty steps"),
    ("peep and mutter", "chirp and mutter"),
    ("crisping-pins", "purses"), ("Crisping-pins", "Purses"),
    ("dry shod", "dry-footed"),
    ("girdle of his reins", "belt around his waist"),  # reins = loins/inner being
    ("girdle of their loins", "belt of their loins"),
    ("girdle of his loins", "belt of his loins"),
    ("about my loins", "about my waist"),
    ("about his loins", "about his waist"),
    ("about their loins", "about their waist"),
    ("about her loins", "about her waist"),
    ("of his loins", "of his waist"),
    ("of their loins", "of their waist"),
    # ── gird/girded: context-dependent verb ──
    ("gird yourselves", "prepare yourselves"), ("Gird yourselves", "Prepare yourselves"),
    ("girding of", "wrapping of"),
    ("gird on", "strap on"),
]

SIMPLE_SWAPS = [
    ("unto", "to"), ("Unto", "To"),
    ("infirmities", "weaknesses"), ("Infirmities", "Weaknesses"),   # Stan 2026-11-30
    ("infirmity", "weakness"), ("Infirmity", "Weakness"),
    ("wherefore", "so"), ("Wherefore", "So"),
    ("brethren", "brothers"), ("Brethren", "Brothers"),
    # thereof: PRESERVED (Class F audit fix). Antecedent-blind rewriting
    # produced nonsense on plural antecedents ("the hilts of it" for "swords")
    # and on personal antecedents ("in the stead of it" for Lib). "Thereof"
    # is archaic but universally understood.
    # ("thereof", "of it"), ("Thereof", "Of it"),
    ("whereby", "by which"), ("Whereby", "By which"),
    # Removed 2026-04-12: see Class J audit — Mosiah 8:13 "has with which that
    # he can look", 13:4 "commandments with which God has commanded me" are
    # awkward. Preserve "wherewith."
    # ("wherewith", "with which"), ("Wherewith", "With which"),
    ("whither", "where"), ("Whither", "Where"),
    ("whence", "where"), ("Whence", "Where"),
    ("hither", "here"), ("Hither", "Here"),
    ("thither", "there"), ("Thither", "There"),
    ("thine", "your"), ("Thine", "Your"),
    ("thee", "you"), ("Thee", "You"),
    ("thou", "you"), ("Thou", "You"),
    ("thy", "your"), ("Thy", "Your"),
    ("ye", "you"), ("Ye", "You"),
    ("mine", "my"), ("Mine", "My"),
    ("beheld", "saw"), ("spake", "spoke"),
    ("hath", "has"), ("Hath", "Has"),
    ("saith", "says"), ("Saith", "Says"),    # w276
    # strait = narrow (Stan 2026-12-06: '"narrow" everywhere', the doublet kept). The identity swap protects the fixed
    # doublet 'strait and narrow' (the longest match wins); straiten / straitened (= hem in, afflict) are another sense and
    # the word boundary leaves them alone
    ("strait and narrow", "strait and narrow"),
    ("straitness", "narrowness"),
    ("strait", "narrow"), ("Strait", "Narrow"),
    # NOTE: bare ("exceedingly", "very") fallback removed (Class H audit fix).
    # "Very" cannot modify a verb ("very fear"), cannot precede a comparative
    # ("very more numerous"), cannot dangle sentence-finally ("kill them very"),
    # and "very afraid" is the wrong intensifier. The collision-handling rules
    # above still rewrite the awkward verb-adjacent cases.
    # ("exceedingly", "very"), ("Exceedingly", "Very"),
    ("rejoice exceedingly", "rejoice greatly"), ("rejoiced exceedingly", "rejoiced greatly"),
    ("prosper exceedingly", "prosper greatly"), ("prospered exceedingly", "prospered greatly"),
    ("astonished exceedingly", "astonished greatly"),
    ("labor exceedingly", "labor greatly"), ("labored exceedingly", "labored greatly"),
    ("fear exceedingly", "fear greatly"), ("feared exceedingly", "feared greatly"),
    ("grow exceedingly", "grow greatly"),
    ("tremble exceedingly", "tremble greatly"), ("trembled exceedingly", "trembled greatly"),
    ("mourn exceedingly", "mourn greatly"),
    ("wax exceedingly", "wax greatly"),
    ("shook exceedingly", "shook greatly"),
    ("multiply exceedingly", "multiply greatly"), ("multiplied exceedingly", "multiplied greatly"),
    ("weep exceedingly", "weep greatly"),
    ("thrive exceedingly", "thrive greatly"),
    ("shine exceedingly", "shine greatly"),
    ("stumble exceedingly", "stumble greatly"),
    ("flourish exceedingly", "flourish greatly"),
    ("fight exceedingly", "fight greatly"),
    ("murmur exceedingly", "murmur greatly"),
    ("suffered exceedingly", "suffered greatly"),
    ("destroyed exceedingly", "destroyed greatly"),
    ("frightened exceedingly", "frightened greatly"),
    ("affrighted exceedingly", "affrighted greatly"),
    ("exercising exceedingly", "exercising greatly"),
    ("worn exceedingly", "worn greatly"),
    ("swollen exceedingly", "swollen greatly"),
    ("seen exceedingly", "seen greatly"),
    ("humble themselves exceedingly", "humble themselves greatly"),
    ("fall exceedingly", "fall greatly"),
    ("rend the air exceedingly", "rend the air greatly"),
    ("pleased exceedingly", "pleased greatly"), ("please exceedingly", "please greatly"),
    ("Nephi exceedingly", "Nephi greatly"), ("Moroni exceedingly", "Moroni greatly"),
    ("Lehi exceedingly", "Lehi greatly"), ("Kishkumen exceedingly", "Kishkumen greatly"),
    ("Lamanites exceedingly", "Lamanites greatly"), ("Lord exceedingly", "Lord greatly"),
    ("exceeding", "great"), ("Exceeding", "Great"),
    ("insomuch", "so much"), ("Insomuch", "So much"),
    ("hearken", "listen"), ("Hearken", "Listen"),
    ("hearkened", "listened"), ("Hearkened", "Listened"),
    ("engraven", "engraved"), ("Engraven", "Engraved"),
    ("murmurings", "complaints"), ("Murmurings", "Complaints"),
    ("murmured", "complained"), ("Murmured", "Complained"),
    # Changed 2026-04-12: see Class J audit — Alma 60:4 produced "complain nor
    # complain" stutter. Use "grumble" (distinct word) instead.
    ("murmur", "grumble"), ("Murmur", "Grumble"),
    # "slain" preserved (Class G audit fix) — bare-string swap fired wrongly
    # on substantives ("the slain of his people") and perfect/passive forms
    # ("would have slain"). Finite "slay → kill" remains active below.
    # ("slain", "killed"), ("Slain", "Killed"),
    ("afflictions", "hardships"), ("Afflictions", "Hardships"),
    ("hast", "have"), ("Hast", "Have"),
    ("fulness", "fullness"), ("Fulness", "Fullness"),
    ("slay", "kill"), ("Slay", "Kill"),
    ("shalt", "shall"), ("Shalt", "Shall"),
    ("canst", "can"), ("Canst", "Can"),
    ("didst", "did"), ("Didst", "Did"),
    ("shouldst", "should"), ("Shouldst", "Should"),
    ("wouldst", "would"), ("Wouldst", "Would"),
    ("wast", "were"), ("Wast", "Were"),
    ("wert", "were"), ("Wert", "Were"),
    ("hadst", "had"), ("Hadst", "Had"),
    ("saidst", "said"), ("Saidst", "Said"),
    # Class D: standalone archaic 2p-sg pronouns/verbs (previously only caught
    # when glued to literal "thou")
    ("thyself", "yourself"), ("Thyself", "Yourself"),
    ("thyselves", "yourselves"), ("Thyselves", "Yourselves"),
    # "horrible sin(s)" (Stan 2026-12-16; it replaced "evil practice(s)", 616a890, and before that "wicked practice(s)");
    # the smoothing rules are with the collision rules above
    ("abominations", "horrible sins"), ("Abominations", "Horrible sins"),
    ("abomination", "horrible sin"), ("Abomination", "Horrible sin"),
    ("abridgment", "summary"), ("Abridgment", "Summary"),
    ("abridged", "summarized"), ("Abridged", "Summarized"),
    ("stiffneckedness", "stubbornness"), ("Stiffneckedness", "Stubbornness"),
    ("commencement", "beginning"), ("Commencement", "Beginning"),
    ("confounded", "confused"), ("Confounded", "Confused"),
    ("constrained", "compelled"), ("Constrained", "Compelled"),
    # Removed 2026-04-12: see Class J audit — "nevertheless" is modern English;
    # swap fired in mid-sentence non-discourse positions ("however being large
    # in stature", 1 Ne 2:16). Preserve "nevertheless."
    # ("nevertheless", "however"), ("Nevertheless", "However"),
    ("concourses", "crowds"), ("Concourses", "Crowds"),
    ("account", "record"), ("Account", "Record"),
    ("naught", "nothing"), ("Naught", "Nothing"),
    ("surety", "certainty"), ("Surety", "Certainty"),
    ("firmament", "sky"), ("Firmament", "Sky"),
    # Removed 2026-04-12: see Class J audit — Mosiah 27:18 produced "as though
    # it would part apart" (stutter with canonical "part"). Preserve "asunder."
    # ("asunder", "apart"), ("Asunder", "Apart"),
    ("apparel", "clothing"), ("Apparel", "Clothing"),
    ("goodly", "good"), ("Goodly", "Good"),
    ("luster", "brightness"), ("Luster", "Brightness"),
    ("methought", "I thought"), ("Methought", "I thought"),
    ("midst", "middle"), ("Midst", "Middle"),
    ("shrunk", "shrank"), ("Shrunk", "Shrank"),
    ("smote", "struck"), ("Smote", "Struck"),
    ("smitten", "struck"), ("Smitten", "Struck"),
    ("smite", "strike"), ("Smite", "Strike"),
    ("tarried", "stayed"), ("Tarried", "Stayed"),
    ("tarry", "stay"), ("Tarry", "Stay"),
    ("wroth", "angry"), ("Wroth", "Angry"),
    # "durst" is past-tense in archaic English (= "dared"). The corpus uses it
    # primarily in past-narrative ("they durst not contend", "had supposed
    # the Lamanites durst not come"), so the default static swap is past-tense.
    # However, four passages use "durst" inside present-tense direct speech
    # (Korihor's accusation in Alma 30:27-28, Lamoni's soliloquy at Alma 18:11,
    # Nephi's closing colophon at 1 Ne 22:29). These get phrase-level overrides
    # to "dare" — phrase swaps are length-sorted to fire before the static word
    # swap (build_swap_list line 913).
    ("they durst not make use of that which is their own", "they dare not make use of that which is their own"),  # Alma 30:28 (Korihor)
    ("they durst not look up with boldness", "they dare not look up with boldness"),  # Alma 30:27 (Korihor)
    ("they durst not enjoy their rights", "they dare not enjoy their rights"),  # Alma 30:27 (Korihor)
    ("I durst not speak further", "I dare not speak further"),  # 1 Ne 22:29 (Nephi colophon)
    ("but I durst not", "but I dare not"),  # Alma 18:11 (Lamoni)
    ("durst", "dared"), ("Durst", "Dared"),
    ("affrighted", "frightened"), ("Affrighted", "Frightened"),
    # Removed 2026-04-12: see Class J audit — 3 Ne 17:19 produced "told them
    # arise" (missing "to"). Bade-X-infinitive doesn't map to told-X-bare-inf.
    # Preserve "bade."
    # ("bade", "told"), ("Bade", "Told"),
    ("doth", "does"), ("Doth", "Does"),
    ("whit", "bit"), ("Whit", "Bit"),
    ("wo", "woe"), ("Wo", "Woe"),
    # "lest" preserved (Class E audit fix) — dropping this kills ~17 stutter
    # cases (e.g. "feared for fear that"). "Lest" is formal but understood.
    # ("lest", "for fear that"), ("Lest", "For fear that"),
    ("yea", "yes"), ("Yea", "Yes"),
    ("meet", "fitting"), ("Meet", "Fitting"),
    ("aught", "anything"), ("Aught", "Anything"),
    ("nay", "no"), ("Nay", "No"),
    ("privily", "secretly"), ("Privily", "Secretly"),
    ("wist", "knew"), ("Wist", "Knew"),
    ("notwithstanding", "despite"), ("Notwithstanding", "Despite"),  # overridden context-sensitively in apply_swaps()
    ("sufficeth", "is enough for"), ("constraineth", "compels"),
    ("commandeth", "commands"), ("speaketh", "speaks"),
    ("prepareth", "prepares"), ("standeth", "stands"),
    ("knoweth", "knows"), ("leadeth", "leads"),
    ("ceaseth", "ceases"), ("seeketh", "seeks"),
    ("slayeth", "kills"), ("liveth", "lives"),
    ("giveth", "gives"), ("goeth", "goes"), ("mattereth", "matters"),
    # ── Class D fix: bare -est verbs (standalone, w/o "thou" prefix) ──
    ("knowest", "know"), ("Knowest", "Know"),
    ("seest", "see"), ("Seest", "See"),
    ("hearest", "hear"), ("Hearest", "Hear"),
    ("sayest", "say"), ("Sayest", "Say"),
    ("speakest", "speak"), ("Speakest", "Speak"),
    ("doest", "do"), ("Doest", "Do"),
    ("goest", "go"), ("Goest", "Go"),
    ("comest", "come"), ("Comest", "Come"),
    ("makest", "make"), ("givest", "give"),
    ("takest", "take"), ("findest", "find"),
    ("lovest", "love"), ("hatest", "hate"),
    ("believest", "believe"), ("desirest", "desire"),
    ("rememberest", "remember"), ("forgettest", "forget"),
    ("prayest", "pray"), ("worshippest", "worship"),
    ("abhorrest", "abhor"), ("livest", "live"),
    ("diest", "die"), ("liest", "lie"),
    ("risest", "rise"), ("standest", "stand"),
    ("sittest", "sit"), ("walkest", "walk"),
    ("workest", "work"), ("keepest", "keep"),
    ("holdest", "hold"), ("seekest", "seek"),
    ("askest", "ask"), ("callest", "call"),
    ("judgest", "judge"), ("condemnest", "condemn"),
    ("forgivest", "forgive"), ("savest", "save"),
    ("healest", "heal"), ("sendest", "send"),
    ("teachest", "teach"), ("showest", "show"),
    ("revealest", "reveal"), ("rulest", "rule"),
    ("reignest", "reign"), ("dwellest", "dwell"),
    ("abidest", "abide"), ("remainest", "remain"),
    ("persecutest", "persecute"), ("temptest", "tempt"),
    ("deceivest", "deceive"), ("repentest", "repent"),
    ("trustest", "trust"), ("fearest", "fear"),
    ("buildest", "build"), ("destroyest", "destroy"),
    ("smitest", "smite"), ("castest", "cast"),
    ("breakest", "break"), ("openest", "open"),
    ("coverest", "cover"), ("hidest", "hide"),
    ("anointest", "anoint"), ("blessest", "bless"),
    ("glorifiest", "glorify"), ("exaltest", "exalt"),
    ("humblest", "humble"), ("rejoicest", "rejoice"),
    ("weepest", "weep"), ("mournest", "mourn"),
    ("writest", "write"), ("readest", "read"),
    ("eatest", "eat"), ("drinkest", "drink"),
    ("sleepest", "sleep"), ("wakest", "wake"),
    ("tarriest", "tarry"), ("hearkenest", "listen"),
    ("abhorrest", "abhor"),
    # Gap-closure 2026-06-03: 7 lowercase forms attested in BoFM v2
    # corpus (mayest=8, mightest=6, beholdest=11, beheldest=2, knewest=1,
    # deniest=1, commandest=1). Of the Title-cased variants only
    # `Deniest` is attested (jacob:886) — the other 6 Title-cased forms
    # have zero occurrences and are not added. COMPOUND_SWAPS L286-327
    # already cover adjacent-thou variants for all 7 lowercase forms.
    ("mayest", "may"),
    ("mightest", "might"),
    ("beholdest", "behold"),
    ("deniest", "deny"), ("Deniest", "Deny"),
    ("commandest", "command"),
    # Class D: past-tense -st forms seen in BoM Isaiah chapters
    ("sawest", "saw"), ("Sawest", "Saw"),
    ("beheldest", "beheld"),
    ("knewest", "knew"),
    ("heardest", "heard"), ("spakest", "spoke"),
    ("camest", "came"), ("wentest", "went"),
    ("gavest", "gave"), ("tookest", "took"),
    ("madest", "made"), ("broughtest", "brought"),
    # ── Isaiah archaic vocabulary ──
    ("twain", "two"), ("Twain", "Two"),
    ("amongst", "among"), ("Amongst", "Among"),
    ("betwixt", "between"), ("Betwixt", "Between"),
    ("howbeit", "however"), ("Howbeit", "However"),
    ("cockatrice", "viper"), ("Cockatrice", "Viper"),
    ("satyrs", "wild goats"), ("Satyrs", "Wild goats"),
    ("besom", "broom"), ("Besom", "Broom"),
    ("disannul", "undo"), ("Disannul", "Undo"),
    ("viols", "lyres"), ("Viols", "Lyres"),
    ("bittern", "hedgehog"), ("Bittern", "Hedgehog"),
    ("ensign", "banner"), ("Ensign", "Banner"),
    ("feller", "woodcutter"), ("Feller", "Woodcutter"),
    ("gin", "trap"), ("Gin", "Trap"),
    ("hiss", "whistle"), ("Hiss", "Whistle"),
    ("vex", "trouble"), ("Vex", "Trouble"),
    ("vexed", "troubled"), ("Vexed", "Troubled"),
    ("vexation", "distress"), ("Vexation", "Distress"),
    # ── Isaiah false friends & dead words (batch 2) ──
    # Removed 2026-04-12: see Class J audit — Moroni 9:10 produced "they do it
    # for a token of finery" (cannibalism-as-fashion). Preserve "bravery."
    # ("bravery", "finery"), ("Bravery", "Finery"),
    ("carriages", "baggage"), ("Carriages", "Baggage"),  # NOT vehicles
    ("girdle", "belt"), ("Girdle", "Belt"),
    ("stoutness", "arrogance"), ("Stoutness", "Arrogance"),
    ("replenished", "filled"), ("Replenished", "Filled"),
    ("cauls", "hairnets"), ("Cauls", "Hairnets"),
    ("mufflers", "veils"), ("Mufflers", "Veils"),
    ("wimples", "shawls"), ("Wimples", "Shawls"),
    ("stomacher", "fine robe"), ("Stomacher", "Fine robe"),
    ("tabret", "tambourine"), ("Tabret", "Tambourine"),
    ("latchet", "strap"), ("Latchet", "Strap"),
    ("mattock", "hoe"), ("Mattock", "Hoe"),
    ("silverlings", "silver coins"), ("Silverlings", "Silver coins"),
    ("threescore", "sixty"), ("Threescore", "Sixty"),
    ("digged", "dug"), ("Digged", "Dug"),
    ("soothsayers", "fortune-tellers"), ("Soothsayers", "Fortune-tellers"),
    ("fatlings", "fattened calves"), ("Fatlings", "Fattened calves"),
    ("fatling", "fattened calf"), ("Fatling", "Fattened calf"),
    ("arrogancy", "arrogance"), ("Arrogancy", "Arrogance"),
    ("comely", "lovely"), ("Comely", "Lovely"),
    ("covert", "shelter"), ("Covert", "Shelter"),
    ("therein", "in it"), ("Therein", "In it"),
    ("viol", "lyre"), ("Viol", "Lyre"),  # singular (viols already handled)
    ("peeped", "chirped"), ("Peeped", "Chirped"),
    ("Lo", "See"), ("lo", "see"),
    # ── Full BofM archaic vocabulary ──
    ("abasing", "humbling"), ("Abasing", "Humbling"),
    ("abased", "humbled"), ("Abased", "Humbled"),
    ("abase", "humble"), ("Abase", "Humble"),
    ("nigh", "near"), ("Nigh", "Near"),
    ("thence", "from there"), ("Thence", "From there"),
    ("hence", "from here"), ("Hence", "From here"),
    ("waxed", "grew"), ("Waxed", "Grew"),
    ("waxen", "grown"), ("Waxen", "Grown"),
    ("succor", "help"), ("Succor", "Help"),
    ("raiment", "clothing"), ("Raiment", "Clothing"),
    ("straightway", "immediately"), ("Straightway", "Immediately"),
    ("hereafter", "after this"), ("Hereafter", "After this"),
    ("travail", "toil"), ("Travail", "Toil"),
    ("sojourn", "stay"), ("Sojourn", "Stay"),
    ("sojourned", "stayed"), ("Sojourned", "Stayed"),
    ("dearth", "famine"), ("Dearth", "Famine"),
    ("fain", "gladly"), ("Fain", "Gladly"),
    ("begat", "fathered"), ("Begat", "Fathered"),
    ("beguile", "deceive"), ("Beguile", "Deceive"),
    ("beguiled", "deceived"), ("Beguiled", "Deceived"),
    ("thereon", "on it"), ("Thereon", "On it"),
    ("therewith", "with it"), ("Therewith", "With it"),
    ("thereto", "to it"), ("Thereto", "To it"),
    # Removed 2026-04-12: see Class J audit — Ether 8:9 "By which has my father
    # so much sorrow?", 3 Ne 24:7/24:8 "In which have we robbed you?" break
    # interrogative syntax. Preserve "wherein."
    # ("wherein", "in which"), ("Wherein", "In which"),
    ("whereon", "on which"), ("Whereon", "On which"),
    ("whereat", "at which"), ("Whereat", "At which"),
    ("girded", "fastened"), ("Girded", "Fastened"),
    ("commenced", "began"), ("Commenced", "Began"),
    # remembrance: NOT swapped globally — only "retain(ed) in remembrance" is handled
    # as a phrase-level swap in the special-case section of apply_swaps()
    ("pestilence", "plague"), ("Pestilence", "Plague"),
    ("sundry", "various"), ("Sundry", "Various"),
    ("manifold", "many"), ("Manifold", "Many"),
    ("withal", "as well"), ("Withal", "As well"),
    ("anon", "soon"), ("Anon", "Soon"),
    ("ere", "before"), ("Ere", "Before"),
]

KNOWN_ETH = {
    'persecuteth': 'persecutes', 'separateth': 'separates', 'kindleth': 'kindles',
    'behoveth': 'behooves', 'answereth': 'answers', 'needeth': 'needs', 'oweth': 'owes',
    'sayeth': 'says', 'sheweth': 'shows', 'traveleth': 'travels', 'withereth': 'withers',
    'cometh': 'comes', 'maketh': 'makes', 'taketh': 'takes',
    'giveth': 'gives', 'hideth': 'hides', 'loveth': 'loves',
    'moveth': 'moves', 'saveth': 'saves', 'waketh': 'wakes',
    'awaketh': 'awakes', 'ariseth': 'arises', 'consumeth': 'consumes',
    'desireth': 'desires', 'deviseth': 'devises', 'despiseth': 'despises',
    'endureth': 'endures', 'executeth': 'executes',
    'grieveth': 'grieves', 'hateth': 'hates', 'hopeth': 'hopes',
    'humbleth': 'humbles', 'inviteth': 'invites', 'judgeth': 'judges',
    'persuadeth': 'persuades', 'pleaseth': 'pleases', 'praiseth': 'praises',
    'prepareth': 'prepares', 'preserveth': 'preserves', 'proveth': 'proves',
    'provideth': 'provides', 'provoketh': 'provokes', 'raiseth': 'raises',
    'receiveth': 'receives', 'refuseth': 'refuses', 'rejoiceth': 'rejoices',
    'removeth': 'removes', 'reproveth': 'reproves', 'requireth': 'requires',
    'restoreth': 'restores', 'ruleth': 'rules', 'serveth': 'serves',
    'shaketh': 'shakes', 'smiteth': 'smites', 'striketh': 'strikes',
    'supposeth': 'supposes', 'trembleth': 'trembles', 'troubleth': 'troubles',
    'wasteth': 'wastes', 'writeth': 'writes', 'behooveth': 'behooves',
    'curseth': 'curses', 'doeth': 'does', 'seeth': 'sees', 'lieth': 'lies',
    'dyeth': 'dies', 'fleeth': 'flees',
    'crieth': 'cries', 'denieth': 'denies', 'carrieth': 'carries',
    'satisfieth': 'satisfies', 'justifieth': 'justifies',
    'magnifieth': 'magnifies', 'testifieth': 'testifies',
    'glorifieth': 'glorifies', 'multiplieth': 'multiplies',
    'prophesieth': 'prophesies', 'signifieth': 'signifies',
    'applieth': 'applies', 'emptieth': 'empties', 'envieth': 'envies',
    'speaketh': 'speaks', 'knoweth': 'knows', 'leadeth': 'leads',
    'commandeth': 'commands', 'standeth': 'stands', 'ceaseth': 'ceases',
    'seeketh': 'seeks', 'slayeth': 'kills', 'goeth': 'goes',
    'sufficeth': 'is enough for', 'constraineth': 'compels', 'mattereth': 'matters',
    'teacheth': 'teaches', 'delighteth': 'delights', 'passeth': 'passes',
    'showeth': 'shows', 'pondereth': 'ponders', 'layeth': 'lays',
    'fighteth': 'fights', 'dreameth': 'dreams', 'stirreth': 'stirs',
    'putteth': 'puts', 'suffereth': 'suffers', 'remembereth': 'remembers',
    'abhorreth': 'abhors', 'ascendeth': 'ascends', 'asketh': 'asks',
    'bindeth': 'binds', 'boweth': 'bows', 'bringeth': 'brings',
    'burneth': 'burns', 'cheateth': 'cheats', 'comforteth': 'comforts',
    'contendeth': 'contends', 'covenanteth': 'covenants',
    'delivereth': 'delivers', 'devoureth': 'devours',
    'drinketh': 'drinks', 'dwelleth': 'dwells', 'eateth': 'eats',
    'employeth': 'employs', 'exclaimeth': 'exclaims',
    'feareth': 'fears', 'fainteth': 'faints', 'flattereth': 'flatters',
    'gathereth': 'gathers', 'groaneth': 'groans', 'hasteneth': 'hastens',
    'hearkeneth': 'hearkens', 'heweth': 'hews', 'hindereth': 'hinders',
    'killeth': 'kills', 'knocketh': 'knocks', 'manifesteth': 'manifests',
    'meaneth': 'means', 'mixeth': 'mixes', 'mustereth': 'musters',
    'obeyeth': 'obeys', 'offereth': 'offers', 'perisheth': 'perishes',
    'pleadeth': 'pleads', 'profiteth': 'profits', 'prospereth': 'prospers',
    'sendeth': 'sends', 'seemeth': 'seems', 'sorroweth': 'sorrows',
    'stoppeth': 'stops', 'telleth': 'tells', 'thirsteth': 'thirsts',
    'transformeth': 'transforms', 'transgresseth': 'transgresses',
    'turneth': 'turns', 'walketh': 'walks', 'whispereth': 'whispers',
    'witnesseth': 'witnesses', 'worketh': 'works', 'rejecteth': 'rejects',
    'abideth': 'abides', 'believeth': 'believes', 'blesseth': 'blesses',
    'buildeth': 'builds', 'calleth': 'calls', 'casteth': 'casts',
    'causeth': 'causes', 'chooseth': 'chooses', 'covereth': 'covers',
    'declareth': 'declares', 'departeth': 'departs', 'descendeth': 'descends',
    'destroyeth': 'destroys', 'directeth': 'directs', 'draweth': 'draws',
    'driveth': 'drives', 'entereth': 'enters', 'existeth': 'exists',
    'falleth': 'falls', 'feedeth': 'feeds', 'filleth': 'fills',
    'findeth': 'finds', 'followeth': 'follows', 'forgiveth': 'forgives',
    'fulfilleth': 'fulfills', 'groweth': 'grows', 'guideth': 'guides',
    'hangeth': 'hangs', 'hardeneth': 'hardens', 'healeth': 'heals',
    'heareth': 'hears', 'holdeth': 'holds', 'keepeth': 'keeps',
    'lifteth': 'lifts', 'looketh': 'looks', 'loseth': 'loses',
    'melteth': 'melts', 'numbereth': 'numbers', 'openeth': 'opens',
    'overcometh': 'overcomes', 'planteth': 'plants', 'poureth': 'pours',
    'prayeth': 'prays', 'proceedeth': 'proceeds', 'promiseth': 'promises',
    'punisheth': 'punishes', 'readeth': 'reads', 'reigneth': 'reigns',
    'remaineth': 'remains', 'repenteth': 'repents', 'returneth': 'returns',
    'revealeth': 'reveals', 'runneth': 'runs', 'saith': 'says',
    'scattereth': 'scatters', 'searcheth': 'searches', 'sealeth': 'seals',
    'setteth': 'sets', 'shineth': 'shines', 'sitteth': 'sits',
    'sleepeth': 'sleeps', 'soweth': 'sows', 'spreadeth': 'spreads',
    'sweareth': 'swears', 'thinketh': 'thinks', 'toucheth': 'touches',
    'trusteth': 'trusts', 'understandeth': 'understands', 'uttereth': 'utters',
    'waiteth': 'waits', 'watcheth': 'watches', 'yieldeth': 'yields',
    'nourisheth': 'nourishes', 'worshippeth': 'worships',
    'appeareth': 'appears', 'burdeneth': 'burdens', 'condemneth': 'condemns',
    'becometh': 'becomes', 'counseleth': 'counsels', 'beginneth': 'begins',
    'cleaveth': 'cleaves', 'liveth': 'lives',
    'belongeth': 'belongs', 'listeth': 'lists', 'dieth': 'dies',
    'atoneth': 'atones', 'rebelleth': 'rebels', 'availeth': 'avails',
    'borroweth': 'borrows', 'wondereth': 'wonders', 'bloweth': 'blows',
    'pretendeth': 'pretends', 'publisheth': 'publishes', 'breaketh': 'breaks',
    'redeemeth': 'redeems', 'trieth': 'tries', 'granteth': 'grants',
    'teareth': 'tears', 'trampleth': 'tramples', 'enacteth': 'enacts',
    'mingleth': 'mingles', 'endeth': 'ends', 'heapeth': 'heaps',
    'stinketh': 'stinks', 'exerciseth': 'exercises',
    'comprehendeth': 'comprehends', 'allotteth': 'allots',
    'decreeth': 'decrees', 'perverteth': 'perverts', 'imparteth': 'imparts',
    'swelleth': 'swells', 'sprouteth': 'sprouts', 'scorcheth': 'scorches',
    'murdereth': 'murders', 'overpowereth': 'overpowers',
    'rewardeth': 'rewards', 'claimeth': 'claims', 'inflicteth': 'inflicts',
    'fadeth': 'fades', 'getteth': 'gets', 'awaiteth': 'awaits',
    'laugheth': 'laughs', 'beareth': 'bears', 'committeth': 'commits',
    'treadeth': 'treads', 'spareth': 'spares', 'spurneth': 'spurns',
    'avengeth': 'avenges', 'changeth': 'changes',
    'divideth': 'divides', 'sweepeth': 'sweeps',
    'enticeth': 'entices', 'advocateth': 'advocates',
    'faileth': 'fails', 'acknowledgeth': 'acknowledges',
    'sheddeth': 'sheds', 'blindeth': 'blinds',
    'tortureth': 'tortures', 'yoketh': 'yokes',
    'containeth': 'contains', 'cutteth': 'cuts',
    'esteemeth': 'esteems',
}

NOT_ETH_VERBS = {'teeth', 'thirtieth', 'twentieth', 'fortieth', 'fiftieth',
    'sixtieth', 'seventieth', 'eightieth', 'ninetieth', 'hundredth',
    'seth', 'beth', 'heth', 'nazareth', 'shibboleth', 'japheth', 'kenneth',
    'beneath', 'breadth', 'hundredeth',
    # Class D fix: real English nouns ending in -eth that the fallback would
    # otherwise mangle into "dea," "brea," "wrea," "shea," etc.
    'death', 'breath', 'wreath', 'sheath', 'heath', 'wealth', 'health',
    'stealth', 'dearth', 'earth', 'hearth', 'mirth', 'birth', 'worth',
    'fourth', 'fifth', 'sixth', 'tenth', 'twelfth', 'moth', 'cloth',
    'path', 'bath', 'wrath', 'length', 'strength', 'depth', 'width',
    'both', 'youth', 'south', 'north', 'mouth', 'truth', 'faith',
    'oath', 'behemoth', 'mammoth',
    'elizabeth', 'goliath', 'methuselah'}

IRREGULAR_PAST = {
    'speak': 'spoke', 'give': 'gave', 'go': 'went', 'take': 'took',
    'make': 'made', 'come': 'came', 'know': 'knew', 'see': 'saw',
    'find': 'found', 'write': 'wrote', 'read': 'read', 'tell': 'told',
    'think': 'thought', 'bring': 'brought', 'build': 'built',
    'burn': 'burned', 'cast': 'cast', 'drive': 'drove', 'eat': 'ate',
    'fall': 'fell', 'fight': 'fought', 'flee': 'fled', 'fly': 'flew',
    'gather': 'gathered', 'grow': 'grew', 'hear': 'heard',
    'keep': 'kept', 'lead': 'led', 'leave': 'left', 'lay': 'laid',
    'lose': 'lost', 'meet': 'met', 'pay': 'paid', 'put': 'put',
    'raise': 'raised', 'rise': 'rose', 'run': 'ran', 'say': 'said',
    'seek': 'sought', 'send': 'sent', 'set': 'set', 'shake': 'shook',
    'show': 'showed', 'sit': 'sat', 'stand': 'stood', 'strike': 'struck',
    'swear': 'swore', 'teach': 'taught', 'throw': 'threw',
    'understand': 'understood', 'wax': 'waxed', 'begin': 'began',
    'bind': 'bound', 'break': 'broke', 'draw': 'drew', 'drink': 'drank',
    'dwell': 'dwelt', 'feed': 'fed', 'forsake': 'forsook',
    'hold': 'held', 'hide': 'hid', 'hurt': 'hurt', 'kneel': 'knelt',
    'liken': 'likened', 'look': 'looked', 'cry': 'cried',
    'mourn': 'mourned', 'nourish': 'nourished', 'prosper': 'prospered',
    'rejoice': 'rejoiced', 'suffer': 'suffered', 'walk': 'walked',
    'work': 'worked', 'worship': 'worshipped', 'preach': 'preached',
    'travel': 'traveled', 'labor': 'labored', 'number': 'numbered',
    'pour': 'poured', 'press': 'pressed', 'separate': 'separated',
    'spread': 'spread', 'stir': 'stirred', 'stretch': 'stretched',
    'turn': 'turned', 'visit': 'visited', 'cause': 'caused',
    'cease': 'ceased', 'deliver': 'delivered', 'desire': 'desired',
    'depart': 'departed', 'discover': 'discovered', 'exercise': 'exercised',
    'harden': 'hardened', 'harrow': 'harrowed', 'judge': 'judged',
    'minister': 'ministered', 'obtain': 'obtained', 'ordain': 'ordained',
    'pitch': 'pitched', 'prepare': 'prepared', 'preserve': 'preserved',
    'prevail': 'prevailed', 'receive': 'received', 'reign': 'reigned',
    'repent': 'repented', 'return': 'returned', 'scatter': 'scattered',
    'strive': 'strove', 'suppose': 'supposed', 'translate': 'translated',
    'tremble': 'trembled', 'humble': 'humbled', 'contend': 'contended',
    'fortify': 'fortified', 'march': 'marched', 'overpower': 'overpowered',
    'pursue': 'pursued', 'repair': 'repaired', 'retire': 'retired',
    'establish': 'established', 'appoint': 'appointed', 'commence': 'commenced',
    'inhabit': 'inhabited', 'possess': 'possessed', 'multiply': 'multiplied',
    'have': 'had', 'beat': 'beat', 'cut': 'cut', 'overthrow': 'overthrew',
    'withhold': 'withheld', 'uphold': 'upheld', 'behold': 'beheld',
    'withstand': 'withstood', 'overcome': 'overcame', 'overtake': 'overtook',
    'fulfil': 'fulfilled', 'traffic': 'trafficked', 'fellowship': 'fellowshipped',
    'arise': 'arose', 'bear': 'bore', 'become': 'became', 'deal': 'dealt',
    'dig': 'dug', 'feel': 'felt', 'forbear': 'forbore', 'forget': 'forgot',
    'get': 'got', 'lie': 'lay', 'rend': 'rent', 'shed': 'shed',
    'shine': 'shone', 'sing': 'sang', 'sink': 'sank', 'slay': 'slew',
    'sleep': 'slept', 'sling': 'slung', 'speed': 'sped', 'steal': 'stole',
    'thrust': 'thrust', 'tread': 'trod', 'hang': 'hung', 'let': 'let',
    'smite': 'smote', 'swell': 'swelled', 'light': 'lit',
    # Multi-syllable CVC doublers (stress on final syllable)
    'commit': 'committed', 'compel': 'compelled', 'confer': 'conferred',
    'submit': 'submitted', 'occur': 'occurred', 'refer': 'referred',
    # Multi-syllable NON-doublers (stress NOT on final syllable)
    'enter': 'entered', 'offer': 'offered', 'cover': 'covered',
    'open': 'opened', 'utter': 'uttered', 'murder': 'murdered',
    'cleave': 'cleft', 'sow': 'sowed', 'bestow': 'bestowed',
    'overshadow': 'overshadowed', 'sorrow': 'sorrowed',
    'buy': 'bought', 'joy': 'rejoiced',
    # Common regular verbs that appear in coordinated chains with archaic
    # 'did/will/shall + V1 and V2' — without these in the table, V2 doesn't
    # propagate the past-tense swap from V1 (Alma 33:19 'did look and live'
    # rendered as 'looked and live' instead of 'looked and lived').
    'live': 'lived', 'die': 'died', 'serve': 'served', 'love': 'loved',
    # Every remaining second verb of a 'did V1 and V2' chain in the corpus (Stan 2026-12-06: 1 Ne 8:11 'did go forth and
    # partake' rendered 'went forth and partake'). Found by 5-machinery/scripts/did_chain_census.py from the live parse: a
    # bare VERB that is a conj of a verb carrying 'did', with no auxiliary or subject of its own. Rerun it after a text or
    # parse change; it lists any lemma still missing. ('slew' is already past; 3 Ne 19:33 'do bear' is an auxiliary.)
    'partake': 'partook', 'pray': 'prayed', 'bless': 'blessed', 'complain': 'complained', 'progress': 'progressed',
    'afflict': 'afflicted', 'doom': 'doomed', 'strengthen': 'strengthened', 'defend': 'defended', 'defeat': 'defeated',
    'protect': 'protected', 'maintain': 'maintained', 'observe': 'observed', 'spin': 'spun', 'support': 'supported',
    'glorify': 'glorified', 'unite': 'united', 'destroy': 'destroyed', 'appear': 'appeared', 'wish': 'wished',
    'join': 'joined', 'catch': 'caught', 'praise': 'praised', 'glory': 'gloried', 'sell': 'sold',
    # Irregular verbs the parse-read did-chain pass (did_chain_check.py; 'he did do', 'I did frankly forgive', 'so did
    # also his priests spend') conjugates. 'do' stays in DID_SKIP, so the text pass still never conjugates it.
    'do': 'did', 'forgive': 'forgave', 'spend': 'spent',
}

# ============================================================================
# PROCESSING — identical to assemble_all.py
# ============================================================================

def parse_verses(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        text = f.read()
    verses = []
    for block in text.strip().split('\n\n'):
        lines = block.strip().split('\n')
        if not lines: continue
        ref = lines[0].strip()
        if not re.match(r'^\d+:\d+$', ref): continue
        parts = ref.split(':')
        verses.append({'ref': ref, 'chapter': int(parts[0]), 'verse': int(parts[1]),
                       'lines': [l for l in lines[1:] if l.strip()]})
    return verses

def build_swap_list():
    s = list(AICTP_SWAPS) + list(COMPOUND_SWAPS) + list(SIMPLE_SWAPS)
    s.sort(key=lambda x: len(x[0]), reverse=True)
    return s

# ============================================================================
# SINGLE-PASS SWAP ENGINE — replaces the old O(text × swaps) loop
# ============================================================================
# Pre-compile a single regex alternation from all "general" swaps (those with
# no special matching logic).  Special-case words (meet, mine, save, account,
# go to, notwithstanding, AICTP) are still handled individually.
#
# The compiled regex is built once at module load and reused for every verse.
# ============================================================================

SPECIAL_CASE_ARCHAICS = {
    'meet', 'Meet', 'mine', 'Mine', 'account', 'Account',
    'notwithstanding', 'Notwithstanding',
    # Class F fix: thine needs attributive/predicative context-sensitivity.
    'thine', 'Thine',
    # Class D fix: art is both archaic 2p verb and modern noun. Only fire after
    # thou/you/who/that.
    'art', 'Art',
}

def _build_general_swap_engine(swap_list):
    """Build a compiled regex + lookup dict for all non-special swaps.
    Returns (compiled_regex, lookup_dict) where lookup_dict maps
    archaic string → modern string."""
    lookup = {}
    patterns = []
    seen = set()
    for archaic, modern in swap_list:
        if 'it came to pass' in archaic or 'it shall come to pass' in archaic:
            continue  # AICTP handled separately
        if archaic in SPECIAL_CASE_ARCHAICS:
            continue  # handled individually
        if archaic == "go to" and modern == "go":
            continue  # special punctuation lookahead
        if archaic == "save" and modern == "unless":
            continue  # special negative lookbehind
        if archaic in seen:
            continue  # deduplicate (longest-first already in swap_list)
        seen.add(archaic)
        lookup[archaic] = modern
        patterns.append(re.escape(archaic))
    # Sort patterns longest-first so the alternation prefers longer matches
    patterns.sort(key=len, reverse=True)
    # Build one big regex: \b(?:pattern1|pattern2|...)\b
    big_pattern = r'\b(?:' + '|'.join(patterns) + r')\b'
    compiled = re.compile(big_pattern)
    return compiled, lookup

# Module-level cache (built lazily on first call)
_SWAP_ENGINE = None

def _get_swap_engine(swap_list):
    global _SWAP_ENGINE
    if _SWAP_ENGINE is None:
        _SWAP_ENGINE = _build_general_swap_engine(swap_list)
    return _SWAP_ENGINE

HIDE_THAT_MARK = ''   # set by _fix_double_that on a line whose opening 'that' the modern view drops
SUFFER_MARK = '\u2062'   # set by gen_verse before a suffer-form the parse reads as permission (apply_swaps swaps it)
_SUFFER_PERM = None


def _suffer_perm():
    global _SUFFER_PERM
    if _SUFFER_PERM is None:
        f = Path(__file__).resolve().parent / 'legacy-data' / 'parses' / 'suffer-permission.json'
        _SUFFER_PERM = json.loads(f.read_text(encoding='utf-8')) if f.exists() else {}
    return _SUFFER_PERM


def mark_suffer(texts, key):
    """Mark the permission suffer-forms of one verse (ordinals over the verse's suffer-forms, in order) across its lines."""
    ords = set(_suffer_perm().get(key, []))
    if not ords:
        return list(texts)
    n, out = 0, []
    for s in texts:
        def _m(m):
            nonlocal n
            hit = n in ords
            n += 1
            return (SUFFER_MARK if hit else '') + m.group(0)
        out.append(re.sub(r'\b(?:(?:doth|did)\s+)?(?:suffer|suffered|suffereth)\b', _m, s, flags=re.IGNORECASE))
    return out


# Words the text pass's "did X" swap never conjugates (apply_swaps; also read by did_chain_check.py).
DID_SKIP = {'my', 'his', 'her', 'their', 'our', 'your', 'its', 'the', 'a', 'an',
            'not', 'also', 'all', 'both', 'even', 'never', 'once', 'then', 'thus',
            'i', 'it', 'they', 'she', 'he', 'we', 'so', 'as', 'again', 'frankly',
            'still', 'do', 'molten', 'this', 'that', 'these', 'those',
            'now', 'throughout', 'there', 'here', 'much', 'more',
            # non-verbs caught by "did X" pattern
            'according', 'because', 'boldly', 'for', 'himself', 'in',
            'let', 'many', 'no', 'of', 'truly', 'two', 'upon',
            'utterly', 'was', 'while', 'wilfully', 'before', 'which', 'who',
            'thy', 'ye', 'fell', 'engraven',
            # title nouns (subject between aux and verb: "did king Benjamin teach")
            'king', 'captain', 'chief', 'judge', 'prophet', 'queen',
            # proper nouns (inverted subject: "did Alma teach")
            'abinadi', 'alma', 'ammon', 'antipus', 'gideon', 'helaman',
            'laman', 'lamoni', 'lehi', 'limhi', 'moroni', 'mosiah',
            'nephi', 'noah', 'satan', 'sherem', 'zeniff'}


def past_tense(verb):
    """Past tense of a bare verb: IRREGULAR_PAST, else the regular rule."""
    if verb in IRREGULAR_PAST: return IRREGULAR_PAST[verb]
    if verb.endswith('e'): return verb + 'd'
    if verb.endswith('y') and len(verb) > 1 and verb[-2] not in 'aeiou':
        return verb[:-1] + 'ied'
    if (len(verb) >= 3 and len(verb) <= 5
            and verb[-1] not in 'aeiouwxy'
            and verb[-2] in 'aeiou' and verb[-3] not in 'aeiou'):
        return verb + verb[-1] + 'ed'
    return verb + 'ed'


LIKE_MARK = '\u2064'   # set by gen_verse before a 'like unto' that completes compare/liken (mark_compare_like)
_COMPARE_LIKE = re.compile(r"\b(?:compar\w*|liken\w*)\b((?:\s+[A-Za-z,']+){0,6}?)\s+(like unto)\b", re.I)


def mark_compare_like(texts):
    """Stan 2026-12-06 (1 Ne 10:12 'compared like unto an olive tree'): after compare / liken, 'like unto' is the verb's own
    'to' - the modern view reads 'compared to', not the general swap's 'compared like'. Marks such a 'like unto' across the
    verse's lines (the comparison verb may end the line before); a sentence end between them stops it. Two sites in the
    corpus (5-machinery/scripts/compare_like_census.py): 1 Ne 10:12, Jacob 5:3."""
    joined = "\n".join(texts)
    out, last = [], 0
    for m in _COMPARE_LIKE.finditer(joined):
        if re.search(r"[.;:!?]", m.group(1)):
            continue
        s = m.start(2)
        out.append(joined[last:s] + LIKE_MARK)
        last = s
    out.append(joined[last:])
    return "".join(out).split("\n")


DID_CHAIN_MARK = '\u2063'   # set by gen_verse before a did-chain verb the parse finds (mark_did_chain; apply_swaps swaps it)
_DID_CHAIN = None


def _did_chain():
    global _DID_CHAIN
    if _DID_CHAIN is None:
        f = Path(__file__).resolve().parent / 'legacy-data' / 'parses' / 'did-chain.json'
        _DID_CHAIN = json.loads(f.read_text(encoding='utf-8')) if f.exists() else {}
    return _DID_CHAIN


def mark_did_chain(texts, key):
    """Mark one verse's did-chain words (data/parses/did-chain.json: per form, the ordinal among that form's occurrences in
    the verse, and its past form; '' for a 'did' the modern view drops) across its lines, as MARK past MARK word."""
    want = {(e['form'], e['n']): e['past'] for e in _did_chain().get(key, [])}
    if not want:
        return list(texts)
    forms = sorted({f for f, _ in want}, key=len, reverse=True)
    pat = re.compile(r'\b(' + '|'.join(re.escape(f) for f in forms) + r')\b', re.IGNORECASE)
    seen, out = defaultdict(int), []
    for s in texts:
        def _m(m):
            f = m.group(1).lower()
            n = seen[f]; seen[f] += 1
            past = want.get((f, n))
            return m.group(0) if past is None else f"{DID_CHAIN_MARK}{past}{DID_CHAIN_MARK}{m.group(0)}"
        out.append(pat.sub(_m, s))
    return out


ETH_PL_MARK = '⁡'   # set by gen_verse before an -eth verb whose subject is plural (mark_eth_plural; apply_swaps swaps it)
_ETH_PL = None


def _eth_plural():
    global _ETH_PL
    if _ETH_PL is None:
        f = Path(__file__).resolve().parent / 'legacy-data' / 'text-files' / 'v4-editorial' / 'eth-plural.json'
        _ETH_PL = json.loads(f.read_text(encoding='utf-8'))['verses'] if f.exists() else {}
    return _ETH_PL


def mark_eth_plural(texts, key, table=None):
    """ETH_PLURAL_SWAP (Stan 2026-12-06, 1 Ne 12:17 'the temptations of the devil, which blindeth the eyes'; atu-method's
    design gate): EModE uses -eth with a plural subject too, and the general swap makes every -eth singular (-s). The
    editorial table data/text-files/v4-editorial/eth-plural.json lists, per verse, [form, ordinal of that form in the verse
    (from 0, as did-chain.json), modern plural]; each is marked across the verse's lines as MARK modern MARK word. The
    table is per-verse reading (the antecedent is judged in context), never derived from the parse. Word guard: a listed
    occurrence that is missing, or a form not ending in -eth, stops the build."""
    entry = (table if table is not None else _eth_plural()).get(key)
    if not entry:
        return list(texts)
    want = {}
    for row in entry['verbs']:
        form, n, modern = row[0], row[1], row[2]
        # w185 (Stan 2026-12-06) widens the class to hath / doth. A 4th element names the whole phrase the general swap
        # renders as one unit ("hath beheld" -> "has seen", "doth bind" -> "binds"), swapped here as one unit too
        phrase = row[3] if len(row) > 3 else form
        if not (form.lower().endswith('eth') or form.lower() in ('hath', 'doth')):
            raise ValueError(f"eth-plural.json {key}: '{form}' is not an -eth, hath or doth form - refused")
        if not phrase.lower().split()[0] == form.lower():
            raise ValueError(f"eth-plural.json {key}: phrase '{phrase}' does not start with '{form}' - refused")
        want[(form.lower(), n)] = (modern, phrase)
    pat = re.compile(r'\b(' + '|'.join(sorted({re.escape(f) for f, _ in want}, key=len, reverse=True)) + r')\b', re.IGNORECASE)
    seen, done, out = defaultdict(int), set(), []
    for s in texts:
        res, last = [], 0
        for m in pat.finditer(s):
            if m.start() < last:
                continue
            f = m.group(1).lower()
            n = seen[f]; seen[f] += 1
            hit = want.get((f, n))
            if hit is None:
                continue
            modern, phrase = hit
            orig = s[m.start():m.start() + len(phrase)]
            if orig.lower() != phrase.lower() or (m.start() + len(phrase) < len(s) and s[m.start() + len(phrase)].isalnum()):
                raise ValueError(f"eth-plural.json {key}: occurrence {n} of '{f}' is not '{phrase}' ('{orig}') - refused")
            res.append(s[last:m.start()] + f"{ETH_PL_MARK}{modern}{ETH_PL_MARK}{orig}{ETH_PL_MARK}")
            last = m.start() + len(phrase)
            done.add((f, n))
        res.append(s[last:])
        out.append("".join(res))
    missing = set(want) - done
    if missing:
        raise ValueError(f"eth-plural.json {key}: occurrence(s) {sorted(missing)} not in the verse - refused")
    return out


def _echo_patterns(joined):
    """MODERN_ECHO (Stan 2026-12-06, 1 Ne 12:19 'I beheld / and saw' -> 'I saw / and saw': 'you need to do this archaic word
    swap clean ups'): a swap must not make two different words of the verse into the same modern word. Each pattern is a
    pair the original keeps distinct; the marked member takes an alternate modern form (5-machinery/scripts/
    modern_echo_census.py finds the echoes in the built pages). Yields (start, end, modern) spans of `joined` to mark;
    a marked span never crosses a line break."""
    out = []
    # beheld coordinated with saw: 'I beheld, and saw' -> 'I looked, and saw'; 'they saw and beheld' -> 'saw and perceived'
    for m in re.finditer(r"\b(beheld)(?=,?\s+and\s+saw\b)", joined, re.I):
        out.append((m.start(1), m.end(1), "looked"))
    for m in re.finditer(r"\bsaw\s+and\s+(beheld)\b", joined, re.I):
        out.append((m.start(1), m.end(1), "perceived"))
    # NOT strait beside narrow: Stan chose '"narrow" everywhere' (2026-12-07T02:09Z), worded 'Every "strait" -> "narrow"
    # except the doublet stays "strait and narrow"' - the wording covers 'strait is the gate'; his ruling outranks this
    # echo rule (m92). (The option he chose had no preview; the 'for narrow is the gate' preview was the Mix option's.)
    # commencement beside beginning: 'from the beginning, even down to the commencement of the reign' -> 'start'
    if re.search(r"\bbeginning\b", joined, re.I):
        for m in re.finditer(r"\b(commencement)\b", joined, re.I):
            out.append((m.start(1), m.end(1), "start"))
    # exceeding beside beyond: 'far beyond, yea, exceeding of all beauty' -> 'surpassing all'
    if re.search(r"\bbeyond\b", joined, re.I):
        for m in re.finditer(r"\b(exceeding( of all)?)\b(?!ly)", joined, re.I):
            out.append((m.start(1), m.end(1), "surpassing all" if m.group(2) else "surpassing"))
    return sorted(out)


def mark_echo(texts):
    """Mark the MODERN_ECHO spans of one verse across its lines, in the per-occurrence swap mark's shape
    (ETH_PL_MARK modern ETH_PL_MARK original ETH_PL_MARK; apply_swaps' pre-pass swaps it as one unit)."""
    joined = "\n".join(texts)
    spans = [s for s in _echo_patterns(joined) if "\n" not in joined[s[0]:s[1]] and ETH_PL_MARK not in joined[s[0]:s[1]]]
    if not spans:
        return list(texts)
    res, last = [], 0
    for a, b, modern in spans:
        if a < last:
            continue
        res.append(joined[last:a] + f"{ETH_PL_MARK}{modern}{ETH_PL_MARK}{joined[a:b]}{ETH_PL_MARK}")
        last = b
    res.append(joined[last:])
    return "".join(res).split("\n")


def _calibrate_echo():
    """m23 for MODERN_ECHO: each pattern's must-find, and its must-not (the 'strait and narrow' doublet stays one span;
    a lone beheld stays 'saw'; commencement without beginning stays 'beginning')."""
    sw = build_swap_list()
    run = lambda lines: "".join(apply_swaps(t, sw) for t in mark_echo(lines))
    h = run(["And while the angel spake these words, I beheld", "and saw that the seed of my brethren did contend"])
    assert 'data-orig="beheld" data-mod="looked"' in h and ETH_PL_MARK not in h, h
    assert 'data-orig="beheld" data-mod="perceived"' in run(["For they saw and beheld with great sorrow"])
    h = run(["Because strait is the gate,", "and narrow is the way, which leadeth unto life,"])
    assert 'data-orig="strait" data-mod="narrow"' in h, h   # Stan's '"narrow" everywhere' ruling, not the echo rule
    assert 'data-orig="strait and narrow" data-mod="strait and narrow"' in run(["And I also beheld a strait and narrow path,"])
    assert 'data-orig="commencement" data-mod="start"' in run(["from the beginning,", "even down to the commencement of the reign"])
    assert 'data-mod="surpassing all"' in run(["and the beauty thereof was far beyond, yea, exceeding of all beauty;"])
    assert 'data-orig="beheld" data-mod="saw"' in run(["And I beheld a tree"]), "calibration: a lone beheld changed"
    assert 'data-mod="beginning"' in run(["the commencement of the reign"]), "calibration: commencement changed without beginning"


def _calibrate_eth_plural(source_texts):
    """m23 for ETH_PLURAL_SWAP: must swap the marked -eth to its plural; must leave an unlisted -eth (1 Ne 12:18 'divideth')
    singular; must refuse a missing occurrence and a non -eth form; the mark occurs nowhere in the source and never
    survives into the output."""
    assert not any(ETH_PL_MARK in t for t in source_texts), "calibration: ETH_PL_MARK occurs in the source text"
    tbl = {"k": {"why": "calibration", "verbs": [["blindeth", 0, "blind"], ["leadeth", 1, "lead"]]}}
    sw = build_swap_list()
    marked = mark_eth_plural(["the devil, which blindeth the eyes,", "and leadeth them, and leadeth them away"], "k", tbl)
    html_out = "".join(apply_swaps(t, sw) for t in marked)
    assert ETH_PL_MARK not in html_out, "calibration: ETH_PL_MARK survived into the output"
    assert 'data-orig="blindeth" data-mod="blind"' in html_out, html_out
    assert html_out.count('data-orig="leadeth" data-mod="leads"') == 1 and 'data-orig="leadeth" data-mod="lead"' in html_out, html_out
    assert 'data-mod="divides"' in apply_swaps("a great and a terrible gulf divideth them", sw), "calibration: unlisted -eth changed"
    # w185: hath / doth, a phrase swapped as one unit (2 Ne 25:5 "mine eyes hath beheld"; 3 Ne 13:19 "moth and rust doth
    # corrupt"), and the second hath of a verse left singular (2 Ne 25:6 "... which hath come to pass ... Isaiah hath")
    tbl2 = {"k": {"verbs": [["hath", 0, "have seen", "hath beheld"], ["doth", 0, "corrupt", "doth corrupt"],
                            ["hath", 1, "have"]]}}
    h2 = "".join(apply_swaps(t, sw) for t in mark_eth_plural(
        ["mine eyes hath beheld, where moth and rust doth corrupt;", "the judgments which hath come; and Isaiah hath said"], "k", tbl2))
    assert ETH_PL_MARK not in h2, "calibration: ETH_PL_MARK survived into the output"
    assert 'data-orig="hath beheld" data-mod="have seen"' in h2 and 'data-orig="doth corrupt" data-mod="corrupt"' in h2, h2
    assert h2.count('data-orig="hath" data-mod="have"') == 1 and h2.count('data-orig="hath" data-mod="has"') == 1, h2
    for bad in ({"k": {"verbs": [["blindeth", 1, "blind"]]}}, {"k": {"verbs": [["blinded", 0, "blind"]]}},
                {"k": {"verbs": [["blindeth", 0, "blind", "blindeth the ears"]]}}):
        try:
            mark_eth_plural(["which blindeth the eyes"], "k", bad)
        except ValueError:
            continue
        raise AssertionError(f"calibration: eth-plural guard accepted {bad}")


def apply_swaps(text, swap_list):
    placeholders = []
    result = text

    # ---- PRE-PASS: suffer = allow where the parse shows permission (Stan 2026-12-06) ----
    # gen_verse puts SUFFER_MARK before each suffer-form the live parse gives a permission frame: a to-clause or xcomp
    # complement, a passive auxiliary, or a that-clause of content (not purpose) - 5-machinery/scripts/suffer_swap_check.py
    # --write derives data/parses/suffer-permission.json from the parse and calibrates it. Swapped here, first, so no later
    # suffer rule sees the word again.
    def _suffer_mark(m):
        verb, aux = m.group(0)[len(SUFFER_MARK):], (m.group(1) or "").strip().lower()
        mod = {"doth": "allows", "did": "allowed"}.get(aux) or {"suffer": "allow", "suffered": "allowed", "suffereth": "allows"}[m.group(2).lower()]
        if verb[0].isupper():
            mod = mod.capitalize()
        sent = f"\x00S{len(placeholders)}\x00"
        placeholders.append((sent, verb, mod))
        return sent
    if SUFFER_MARK in result:
        result = re.sub(SUFFER_MARK + r'((?:doth|did)\s+)?(suffer|suffered|suffereth)\b', _suffer_mark, result, flags=re.IGNORECASE)
        result = result.replace(SUFFER_MARK, '')
    # compare / liken ... 'like unto' -> 'to' (mark_compare_like); swapped before the general 'like unto' -> 'like'
    if LIKE_MARK in result:
        def _like_mark(m):
            sent = f"\x00S{len(placeholders)}\x00"
            placeholders.append((sent, m.group(1), 'To' if m.group(1)[0].isupper() else 'to'))
            return sent
        result = re.sub(LIKE_MARK + r'(like unto)\b', _like_mark, result, flags=re.IGNORECASE)
        result = result.replace(LIKE_MARK, '')

    # ---- PRE-PASS: -eth with a plural subject (ETH_PLURAL_SWAP; mark_eth_plural) ----
    # The table's modern plural replaces the general -eth -> -s swap for the marked word; \x01-delimited like the did-chain
    # sentinel below, so the neighbouring words still take their own swaps.
    if ETH_PL_MARK in result:
        def _eth_pl_mark(m):
            modern, word = m.group(1), m.group(2)
            if word[0].isupper():
                modern = modern[0].upper() + modern[1:]
            sent = f"\x01E{len(placeholders)}\x01"
            placeholders.append((sent, word, modern))
            return sent
        # MARK modern MARK original MARK - the original is one word or the whole phrase mark_eth_plural named
        result = re.sub(ETH_PL_MARK + r'([^' + ETH_PL_MARK + r']*)' + ETH_PL_MARK + r'([^' + ETH_PL_MARK + r']+)' + ETH_PL_MARK,
                        _eth_pl_mark, result)
        result = result.replace(ETH_PL_MARK, '')

    # ---- PRE-PASS: did-chains read from the parse (Stan 2026-12-06) ----
    # gen_verse puts MARK past MARK before each verb of a 'did V1 and V2' chain that the text pass below can't reach -
    # V1 when it does not follow 'did' directly ("did, notwithstanding ..., keep", "did also lay", "did my brethren
    # murmur"), and every bare V2 sharing the 'did' - and before that chain's 'did', whose past is '' (hidden in the
    # modern view, with the space before it, as the orphan 'that' is). 5-machinery/scripts/did_chain_check.py --write
    # derives data/parses/did-chain.json from the live parse (negated and interrogative chains excluded) and calibrates
    # it. Swapped here, first, so neither did_verb_replace nor the chain walker sees these words again. The sentinel is
    # delimited by \x01, not \x00: the later passes skip a word with a \x00 just before or after it (their "already
    # swapped" guard), and the words next to a chain verb ("spoke unto", "thy mother bore thee") must still be swapped.
    if DID_CHAIN_MARK in result:
        def _did_chain_mark(m):
            pre, past, word = m.group(1), m.group(2), m.group(3)
            if past and word[0].isupper():
                past = past[0].upper() + past[1:]
            sent = f"\x01C{len(placeholders)}\x01"
            if not past:
                if pre:                       # " did" -> "": the space goes with it
                    placeholders.append((sent, pre + word, ''))
                    return sent
                placeholders.append((sent, word, ''))   # line-initial 'did': the next space collapses in HTML
                return sent
            placeholders.append((sent, word, past))
            return pre + sent
        result = re.sub(r'(\s?)' + DID_CHAIN_MARK + r'([A-Za-z]*)' + DID_CHAIN_MARK + r'([A-Za-z]+)', _did_chain_mark, result)
        result = result.replace(DID_CHAIN_MARK, '')
        # A general phrase swap that starts with the chain verb ("labor exceedingly" -> "labor greatly", "wax
        # exceedingly" -> "grow very") would no longer match once the verb is a sentinel; take the phrase into the
        # verb's span and put its modern verb in the past ("labored greatly", "grew very").
        _lookup = _get_swap_engine(swap_list)[1]
        for i, (sent, orig, mod) in enumerate(placeholders):
            if not (sent.startswith('\x01C') and mod) or sent not in result:
                continue
            pos = result.index(sent) + len(sent)
            for key in sorted((k for k in _lookup if k.lower().startswith(orig.lower() + ' ')), key=len, reverse=True):
                rest, pmod = key[len(orig) + 1:], _lookup[key].split(' ', 1)
                if (key.split(' ', 1)[0] != orig or not result.startswith(' ' + rest, pos)
                        or re.match(r'\w', result[pos + 1 + len(rest):pos + 2 + len(rest)])
                        or len(pmod) < 2 or not re.fullmatch(r'[A-Za-z]+', pmod[0])):
                    continue
                verb = past_tense(pmod[0].lower())
                if orig[0].isupper():
                    verb = verb[0].upper() + verb[1:]
                placeholders[i] = (sent, f"{orig} {rest}", f"{verb} {pmod[1]}")
                result = result[:pos] + result[pos + 1 + len(rest):]
                break

    # ---- PRE-PASS: the orphan AICTP 'that' (_fix_double_that) ----
    # Hidden in the modern view only: a swap span with an empty modern form, so the original view keeps the word.
    # "That x" capitalizes x in the modern view, so the span takes the next word with it when it is a plain word.
    while HIDE_THAT_MARK in result[1:]:
        i = result.index(HIDE_THAT_MARK, 1)
        m = re.match(r'[Tt]hat\s+', result[i + len(HIDE_THAT_MARK):])
        word = m.group(0) if m else ''
        sentinel = f"\x00T{len(placeholders)}\x00"
        if word:
            placeholders.append((sentinel, word, ''))
        result = result[:i] + (sentinel if word else '') + result[i + len(HIDE_THAT_MARK) + len(word):]
    if result.startswith(HIDE_THAT_MARK):
        result = result[len(HIDE_THAT_MARK):]
        m = re.match(r'(That|that)(\s+)([a-z]+)\b', result)
        sentinel = f"\x00T{len(placeholders)}\x00"
        if m and m.group(1) == 'That':
            placeholders.append((sentinel, m.group(0), m.group(3).capitalize()))
            result = sentinel + result[m.end():]
        elif result.startswith('that'):
            placeholders.append((sentinel, 'that', ''))
            result = sentinel + result[4:]

    # ---- PRE-PASS: AICTP-gated redundant "that" hider ----
    # When a line contains "And it came to pass that" AND a later ", that"
    # complementizer follows a speech/cognition/perception verb, the second
    # "that" feels gratuitous when AICTP gets modernized to "And then".
    # Hide the second "that" in the modernized layer (canonical/audio preserve it).
    #
    # Conditions for hiding:
    #   1. Line begins with "And it came to pass that" (the AICTP frame)
    #   2. Line contains ", that " somewhere later
    #   3. The content after ", that " starts with a pronoun/article + indicative
    #      finite verb (NOT a modal — modal "should/might/may" makes "that"
    #      load-bearing as a directive/purpose marker)
    #
    # The wrapped span has data-orig=", that " and data-mod=", " — when the
    # user toggles modern, the "that" disappears.
    if re.match(r'^And it came to pass that\b', result, re.IGNORECASE):
        # Look for ", that <pronoun/article> <indicative verb>" — capture the ", that " span
        _hide_that_re = re.compile(
            r',\s+that(\s+(?:I|he|she|it|they|we|you|the|this|those|these|his|her|their|our|my|your)\b'
            r'(?:\s*,\s*\w+\s*,)?'  # optional appositive after pronoun
            r'\s+(?:'
            r'did|was|were|are|is|am|has|have|had|being|hath|doth'  # indicative auxiliaries
            r'|came|went|gave|made|took|saw|knew|spake|spoke|stood|fell|cried|wept|brought|wrought'  # irregular pasts
            r'|wrote|told|sent|kept|met|fled|read|cut|set|hit|put|fed|let'
            r'|\w+ed|\w+en'  # regular past / past participle
            r'))',
            re.IGNORECASE
        )
        m = _hide_that_re.search(result)
        # The stated design (comment above) is a "that" complementizer right after a speech verb. The
        # pattern alone also fired on result clauses ("did guide the ship, that we sailed") and on a
        # perception verb's own complement ("I, Nephi, beheld the pointers ..., that they did work",
        # 1 Ne 16:28; Stan 2026-12-12): there "that" belongs to the verb, not to the AICTP frame, and
        # dropping it leaves a comma splice. So hide only when the word just before ", that" is a
        # speech/record verb itself.
        if m:
            _prev = re.findall(r"[A-Za-z]+", result[:m.start()])
            if not _prev or _prev[-1].lower() not in {
                    'said', 'say', 'saying', 'saith', 'record', 'testify', 'testified', 'testifieth',
                    'declare', 'declared', 'declareth'}:
                m = None
        if m:
            full_match = m.group(0)  # ", that <pronoun> <verb>"
            comma_part = ', '         # what to keep visible in modern mode
            rest = m.group(1)         # " <pronoun> <verb>" — the part after "that"
            # We want the swap to wrap ", that" and reveal ", " in modern.
            # The rest (pronoun+verb) stays as plain text.
            target = ', that'
            target_idx = result.find(target, m.start())
            if target_idx != -1 and target_idx == m.start():
                idx = len(placeholders)
                sentinel = f"\x00H{idx}\x00"
                placeholders.append((sentinel, ', that', ','))
                result = result[:target_idx] + sentinel + result[target_idx + len(target):]

    # ---- PRE-PASS: DO/DOES/DOTH + VERB → present tense collapse ----
    # "doth tremble" → "trembles", "does carry" → "carries"
    # "do know" → "know", "do rejoice" → "rejoice"
    # Non-verbs: leave the aux alone (e.g. "doth not" stays for later doth→does swap)
    DO_SKIP = {
        # pronouns / determiners
        'not', 'ye', 'you', 'all', 'this', 'that', 'these', 'those',
        'the', 'it', 'they', 'we', 'he', 'she', 'i', 'me', 'him',
        'them', 'us', 'her', 'his', 'my', 'our', 'your', 'their', 'its',
        'a', 'an', 'some', 'any', 'such', 'nothing', 'something',
        'none', 'no', 'every', 'one', 'mine', 'whatsoever', 'anything',
        # prepositions / conjunctions
        'so', 'as', 'in', 'to', 'unto', 'with', 'for', 'after',
        'among', 'concerning', 'if', 'now', 'then',
        # adverbs (appear between aux and real verb: "doth exceedingly rejoice")
        'well', 'much', 'more', 'many', 'also', 'even', 'thus',
        'likewise', 'always', 'greatly', 'exceedingly', 'immediately',
        'speedily', 'rightly', 'justly', 'still', 'already',
        # nouns / adjectives that follow "do" but aren't verbs
        'good', 'evil', 'iniquity', 'wickedly', 'great',
        'according', 'because', 'here', 'there', 'like',
        'men', 'wrong', 'alms', 'miracles', 'justice', 'mercy',
        'salvation', 'battle', 'business', 'service',
        # title nouns (appear between aux and real verb: "did king Benjamin teach")
        'king', 'captain', 'chief', 'judge', 'prophet', 'queen',
        # proper nouns (appear as subject after inverted aux: "did Alma teach")
        'abinadi', 'alma', 'ammon', 'antipus', 'gideon', 'helaman',
        'laman', 'lamoni', 'lehi', 'limhi', 'moroni', 'mosiah',
        'nephi', 'noah', 'satan', 'sherem', 'zeniff',
        # other words that follow "did/do" but aren't verbs
        'again',
    }

    def _third_person_s(verb):
        """Base verb → 3rd-person singular: tremble→trembles, carry→carries"""
        if verb.endswith(('s', 'sh', 'x', 'z', 'ch')):
            return verb + 'es'
        if verb.endswith('y') and len(verb) > 1 and verb[-2] not in 'aeiou':
            return verb[:-1] + 'ies'
        return verb + 's'

    def _do_verb_replace(m):
        full = m.group(0)
        aux = m.group(1)     # do / does / doth / Do / Does / Doth
        verb = m.group(2)    # the base verb
        if verb.lower() in DO_SKIP:
            return full       # not a verb — leave untouched for later swap passes
        # doth/does + verb → 3rd person singular
        if aux.lower() in ('doth', 'does'):
            modern = _third_person_s(verb)
        else:
            # do + verb → just drop "do", keep verb as-is (1st/2nd/plural)
            modern = verb
        # Capitalize if aux was capitalized at start of sentence
        if aux[0].isupper() and not modern[0].isupper():
            modern = modern[0].upper() + modern[1:]
        idx = len(placeholders); sent = f"\x00O{idx}\x00"
        placeholders.append((sent, full, modern)); return sent

    result = re.sub(r'\b(do|does|doth|Do|Does|Doth) (\w+)\b', _do_verb_replace, result)

    # ---- AICTP swaps: literal string match (no word boundary) ----
    for archaic, modern in swap_list:
        if 'it came to pass' not in archaic and 'it shall come to pass' not in archaic:
            continue
        if archaic in result:
            sentinel = f"\x00A{len(placeholders)}\x00"
            result = result.replace(archaic, sentinel)
            placeholders.append((sentinel, archaic, modern))

    # ---- Imperative + emphatic pronoun pre-pass (literal match, before ye→you) ----
    # These contain punctuation so \b-based regex won't match them.
    for archaic, modern in swap_list:
        # Match compound swaps that contain ye/thou + punctuation
        if ('ye,' in archaic or 'ye ' in archaic or 'ye!' in archaic
            or 'ye;' in archaic or 'ye--' in archaic
            or 'thou ' in archaic or 'thou,' in archaic):
            # Skip non-imperative compound swaps (AICTP, notwithstanding, etc.)
            if 'it came to pass' in archaic or 'notwithstanding' in archaic.lower():
                continue
            if archaic in result:
                sentinel = f"\x00I{len(placeholders)}\x00"
                result = result.replace(archaic, sentinel, 1)
                placeholders.append((sentinel, archaic, modern))

    # ---- Special-case swaps (custom regex logic) ----
    # Build a quick lookup from swap_list for special words
    _special_lookup = {}
    for archaic, modern in swap_list:
        if archaic in SPECIAL_CASE_ARCHAICS or (archaic == "go to" and modern == "go") or (archaic == "save" and modern == "unless"):
            _special_lookup[archaic] = modern

    for archaic, modern in _special_lookup.items():
        sentinel = f"\x00S{len(placeholders)}\x00"
        if archaic.lower() == "meet":
            # predicative 'meet' (= fitting) after a form of 'be', negated or not - Stan 2026-12-05 on 1 Ne 7:1 "it was
            # not meet for him": "this needs an archaic word swap"; 'which are meet' too. The verb 'meet' never follows
            # a copula, so it stays
            for prefix in [r'(?<=\bis )', r'(?<=\bwas )', r'(?<=\bbe )', r'(?<=\bare )', r'(?<=\bwere )',
                           r'(?<=\bis not )', r'(?<=\bwas not )', r'(?<=\bbe not )', r'(?<=\bare not )', r'(?<=\bwere not )']:
                result = re.sub(prefix + re.escape(archaic) + r'\b', sentinel, result)
            placeholders.append((sentinel, archaic, modern)); continue
        if archaic in ("mine", "Mine"):
            # Class F fix: context-sensitive. Fire ONLY in attributive position
            # (followed by a content word OR a sentinel-wrapped content word).
            # In predicative position — end-of-line, punctuation, or coordinator
            # — preserve `mine`.
            #   "mine eyes have seen"        → "my eyes have seen"  (attributive)
            #   "mine account" (where account → \x00 sentinel) → "my [...]"
            #   "vengeance is mine"          → "vengeance is mine"  (preserved)
            #   "they are mine"              → "they are mine"      (preserved)
            #   "sayings of mine and does"   → preserved
            _mine_attr_re = re.compile(
                r'(?<!\ba )(?<!\bthe )\b' + re.escape(archaic) +
                r'\b(?=\s+[A-Za-z\x00])'
                r'(?!\s+(?:and|or|but|nor|also)\b)'
            )
            result = _mine_attr_re.sub(sentinel, result)
            placeholders.append((sentinel, archaic, modern)); continue
        if archaic in ("art", "Art"):
            # Class D fix: only fire when clearly the archaic 2nd-person-singular
            # "to be" — preceded by thou/you/who/that. Skip noun senses ("the art").
            def _art_replace(m, _arch=archaic):
                idx = len(placeholders); sent_inner = f"\x00V{idx}\x00"
                placeholders.append((sent_inner, _arch, "are"))
                return sent_inner
            pat = r'(?:(?<=\bthou )|(?<=\byou )|(?<=\bwho )|(?<=\bthat ))\b' + re.escape(archaic) + r'\b'
            result = re.sub(pat, _art_replace, result)
            continue
        if archaic in ("thine", "Thine"):
            # Class F fix: mirror of mine. Attributive → "your"; predicative
            # survivors caught by a second pass that rewrites them to "yours".
            # Allow sentinel \x00 in lookahead so swapped neighbors (e.g.
            # "thine account" where account is already sentinelized) still match.
            _thine_attr_re = re.compile(
                r'\b' + re.escape(archaic) +
                r'\b(?=\s+[A-Za-z\x00])'
                r'(?!\s+(?:and|or|but|nor|also)\b)'
            )
            result = _thine_attr_re.sub(sentinel, result)
            placeholders.append((sentinel, archaic, modern))
            # Second pass: any surviving `thine` (predicative) → "yours" / "Yours"
            yours_modern = "yours" if archaic == "thine" else "Yours"
            sentinel2 = f"\x00S{len(placeholders)}\x00"
            _thine_pred_re = re.compile(r'\b' + re.escape(archaic) + r'\b')
            if _thine_pred_re.search(result):
                result = _thine_pred_re.sub(sentinel2, result)
                placeholders.append((sentinel2, archaic, yours_modern))
            continue
        if archaic == "save" and modern == "unless":
            result = re.sub(r'(?<!\bto )(?<!\bdid )(?<!\bwill )(?<!\bshall )(?<!\bcould )(?<!\bwould )(?<!\bmight )(?<!\bmay )(?<!\bcan )\bsave\b(?! us| them| him| her| his| the | those| all| my| your| our| a | it$)', sentinel, result)
            placeholders.append((sentinel, archaic, modern)); continue
        if archaic in ("account", "Account"):
            result = re.sub(r'\b' + re.escape(archaic) + r'\b(?! of\b| for\b)', sentinel, result)
            placeholders.append((sentinel, archaic, modern)); continue
        if archaic == "go to" and modern == "go":
            result = re.sub(r'\bgo to(?=[,;])', sentinel, result)
            placeholders.append((sentinel, archaic, modern)); continue
        # notwithstanding: context-sensitive
        if archaic.lower() == 'notwithstanding':
            # First: handle "notwithstanding X being" absolute participials as phrase swaps
            _notw_phrases = [
                # Absolute participial constructions (avoid "even though X being" awkwardness)
                (r'notwithstanding he being holy', 'even though he was holy'),
                (r'notwithstanding they being led', 'even though they were led'),
                (r'notwithstanding there being many churches', 'even though there were many churches'),
                (r'notwithstanding it being a small voice', 'even though it was a small voice'),
                (r'notwithstanding I being young, was large in stature', 'even though I was young, I was large in stature'),
                (r'notwithstanding their number being so much greater', 'even though their number was so much greater'),
                (r'notwithstanding the Lamanites being cut off', 'even though the Lamanites were cut off'),
            ]
            for phrase, repl in _notw_phrases:
                pat = re.compile(re.escape(phrase), re.IGNORECASE)
                for pm in pat.finditer(result):
                    orig_text = pm.group(0)
                    # Match capitalization of replacement to original
                    r_text = repl
                    if orig_text[0].isupper():
                        r_text = repl[0].upper() + repl[1:]
                    idx = len(placeholders); sent = f"\x00N{idx}\x00"
                    placeholders.append((sent, orig_text, r_text))
                    result = result[:pm.start()] + sent + result[pm.end():]
                    break  # only one per line
            # Then: single-word context-sensitive swap for remaining instances
            cap = archaic[0].isupper()
            def _notw_replace(m, _cap=cap, _archaic=archaic):
                after = result[m.end():m.end()+20].lstrip()
                first_word = re.match(r'[a-zA-Z]+', after)
                fw = first_word.group(0).lower() if first_word else ''
                if fw in ('the','their','all','our','my','his','her','its',
                          'these','this','that','those','such','every','much','many'):
                    mod = 'Despite' if _cap else 'despite'
                elif fw in ('they','we','he','she','i','it','so','there','being','a','an'):
                    mod = 'Even though' if _cap else 'even though'
                else:
                    mod = 'Nevertheless' if _cap else 'nevertheless'
                idx = len(placeholders); sent = f"\x00N{idx}\x00"
                placeholders.append((sent, _archaic, mod)); return sent
            result = re.sub(r'\b' + re.escape(archaic) + r'\b', _notw_replace, result)
            continue

    # ---- "suffer" preserved (Class A audit fix 2026-04-12) ----
    # Previously this block ran four context-sensitive regex passes that rewrote
    # "suffer" → "allow" whenever a modal, "that"-complement, pronoun+to, or
    # passive context was detected. The patterns misfired on endurance-sense
    # verses across the corpus (e.g. Mosiah 17:10 "I will suffer even until
    # death", Alma 60:28 "we have suffered so much loss", Mosiah 3:7 "more than
    # man can suffer"). Per the 14-agent audit and CLAUDE.md guidance, modern
    # readers understand "suffer" in the endurance sense, so we leave every
    # occurrence untouched here. The "suffereth" → "suffers" inflection still
    # runs via the -eth fallback elsewhere.
    # EXCEPT the two PERMISSION frames (Stan 2026-12-03: "Allow for suffer is
    # approved"): "suffer(ed) that …" and "suffer them to …" mean "allow" in every
    # one of their 45 occurrences (34 "suffer that", 8 "suffered that", 3 "suffer
    # them to"; each read in context - "the Lord would not suffer that they should
    # stop"). Only the verb is swapped, as a visible swap; no modal, passive or
    # endurance context is touched (the 2026-04-12 misfires).
    def _suffer_allow(m):
        verb = m.group(1)
        mod = {"suffer": "allow", "suffered": "allowed"}[verb.lower()]
        if verb[0].isupper():
            mod = mod.capitalize()
        idx = len(placeholders); sent = f"\x00W{idx}\x00"
        placeholders.append((sent, verb, mod))
        return sent + m.group(2)
    result = re.sub(r'\b(suffer|suffered)(\s+(?:that|them\s+to)\b)', _suffer_allow, result, flags=re.IGNORECASE)
    # the same permission frame with the person (or "not") between the verb and "that" (Stan 2026-12-03, 1 Ne 1:14
    # "suffer those who come unto thee that they shall perish"): 18 occurrences, each read as permission. A definite
    # noun there is the THING endured with its relative ("suffer the pains that I do suffer", endurance) - left alone.
    # The words after the verb must open with a person or "not" (a pronoun, a possessive / demonstrative, "not"): "the
    # Son of God suffereth according to the flesh that he might take upon him" (Alma 7:13) is endurance. A demonstrative ("suffereth this, that the resurrection might pass", 2 Ne 9:22) is the thing endured, so it is
    # not in the list; a demonstrative permission object ("suffer these things to be") comes from the parse (mark_suffer)
    def _suffer_allow_obj(m):
        verb = m.group(1)
        mod = {"suffer": "allow", "suffered": "allowed", "suffereth": "allows"}[verb.lower()]
        if verb[0].isupper():
            mod = mod.capitalize()
        idx = len(placeholders); sent = f"\x00W{idx}\x00"
        placeholders.append((sent, verb, mod))
        return sent + m.group(2)
    result = re.sub(r'\b(suffer|suffered|suffereth)(\s+(?:not|them|you|ye|me|it|him|her|us|thee|myself|themselves|himself|ourselves|yourselves|thyself|your|their|his|my|our|thy)\b(?:\s+[A-Za-z]+){0,5}\s+that\b)', _suffer_allow_obj,
                    result, flags=re.IGNORECASE)
    # the other PERMISSION frames - a to-infinitive complement ("could not suffer to lay down their lives", Alma 48:24;
    # "suffer the law to be altered"), the passive ("were suffered to depart") and a content that-clause after an
    # interrupter (Jacob 2:32) - are taken from the parse, in the SUFFER_MARK pre-pass at the top of this function.
    # an earlier quiet swap has already taken "doth suffer" -> "suffers" (Alma 14:11 "he doth suffer that they may do
    # this thing"): in the permission frame that reads "allows"
    for n, (sent, orig, mod) in enumerate(placeholders):
        nxt = result[result.find(sent) + len(sent):] if sent in result else ""
        if orig.lower() in ("doth suffer", "suffereth") and (re.match(r'\s+(?:that|them\s+to)\b', nxt) or re.match(
                r'\s+(?:not|them|you|ye|me|it|him|her|us|thee|myself|themselves|himself|ourselves|yourselves|thyself|your|their|his|my|our|thy)\b(?:\s+[A-Za-z]+){0,5}\s+that\b', nxt, flags=re.IGNORECASE)):
            placeholders[n] = (sent, orig, "allows")

    # ---- PHRASE-LEVEL swaps (multi-word idioms before single-word pass) ----

    # "were/was/is/are desirous" → "wanted/wants/want"
    def _desirous_replace(m):
        copula = m.group(1).lower()
        idx = len(placeholders); sent = f"\x00P{idx}\x00"
        if copula in ('were', 'was'):
            placeholders.append((sent, m.group(0), 'wanted'))
        elif copula in ('is', 'art'):
            placeholders.append((sent, m.group(0), 'wants'))
        else:  # are, am, be
            placeholders.append((sent, m.group(0), 'want'))
        return sent
    result = re.sub(r'\b(were|was|is|are|am|be|art) desirous\b', _desirous_replace, result)

    # "I would that ye/you should [verb]" → "I want you to [verb]"
    def _would_that_replace(m):
        idx = len(placeholders); sent = f"\x00P{idx}\x00"
        verb = m.group(1)
        placeholders.append((sent, m.group(0), f'I want you to {verb}'))
        return sent
    result = re.sub(r'\bI would that (?:ye|you) should (\w+)', _would_that_replace, result)

    # "retained in remembrance" → "remembered", "retain in remembrance" → "remember"
    def _remembrance_replace(m):
        verb = m.group(1).lower()  # retain or retained
        idx = len(placeholders); sent = f"\x00P{idx}\x00"
        if verb == 'retained':
            placeholders.append((sent, m.group(0), 'remembered'))
        else:
            placeholders.append((sent, m.group(0), 'remember'))
        return sent
    result = re.sub(r'\b(retain|retained|Retain|Retained) in remembrance\b', _remembrance_replace, result)

    # ---- SINGLE-PASS general swaps (the big performance win) ----
    compiled_re, lookup = _get_swap_engine(swap_list)

    def _general_replace(m):
        matched = m.group(0)
        # Skip if inside a sentinel (already replaced by earlier pass)
        if '\x00' in result[max(0, m.start()-1):m.start()]:    # touching one; a word after a space is not
            return matched
        modern = lookup.get(matched)
        if modern is None:
            return matched  # shouldn't happen, but safety
        idx = len(placeholders); sent = f"\x00G{idx}\x00"
        placeholders.append((sent, matched, modern))
        return sent

    result = compiled_re.sub(_general_replace, result)

    # ---- -eth verb fallback (catch any remaining -eth words) ----
    # Class D fix: case-insensitive (catches sentence-initial Saith/Hath/Doth)
    # and preserves capitalization through the lookup.
    def eth_replace(m):
        word = m.group(0)
        if word.lower() in NOT_ETH_VERBS:
            return word
        lower = word.lower()
        was_upper = word[0].isupper()
        if lower in KNOWN_ETH:
            mf = KNOWN_ETH[lower]
        elif word in KNOWN_ETH:
            mf = KNOWN_ETH[word]
        else:
            stem = lower[:-3]
            if stem.endswith('i'): mf = stem[:-1] + 'ies'
            elif stem.endswith(('s','sh','x','z','ch')): mf = stem + 'es'
            elif stem.endswith(('rr','tt','pp','dd','gg','nn')): mf = stem[:-1] + 's'
            elif stem.endswith('ll'): mf = stem + 's'
            elif len(stem) <= 2: mf = stem + 'es'
            else: mf = stem + 's'
            print(f"  WARNING: Unknown -eth '{word}' → '{mf}'", file=sys.stderr)
        if was_upper:
            mf = mf[0].upper() + mf[1:]
        idx = len(placeholders); sent = f"\x00E{idx}\x00"
        placeholders.append((sent, word, mf)); return sent
    result = re.sub(r'\b[A-Za-z]+eth\b', lambda m: eth_replace(m) if '\x00' not in m.group(0) else m.group(0), result)

    # ---- "did" + verb → past tense ----
    def _conjugate_bare_verb(verb):
        """Return past tense for a bare verb, or None if it isn't a recognizable verb.
        Used for both direct 'did X' and coordinated-series 'did X and Y' cases."""
        if verb.lower() in DID_SKIP:
            return None
        return past_tense(verb)

    def did_verb_replace(m):
        full, verb = m.group(0), m.group(1)
        past = _conjugate_bare_verb(verb)
        if past is None:
            return full  # not a verb, leave as-is
        idx = len(placeholders); sent = f"\x00D{idx}\x00"
        placeholders.append((sent, full, past)); return sent
    result = re.sub(r'\bdid (\w+)\b', lambda m: did_verb_replace(m) if '\x00' not in m.group(0) else m.group(0), result)

    # ---- Coordinated bare infinitives sharing an upstream "did" auxiliary ----
    # "did rejoice and cry" → sentinel(rejoice→rejoiced) and [cry→cried]
    # After did_verb_replace, each "did X" is a \x00D…\x00 sentinel. Walk forward
    # from each sentinel through (,? and|or <verb>) continuations and conjugate.
    #
    # CRITICAL: only fires on words in IRREGULAR_PAST (known base-form verbs).
    # Earlier version used the default +ed fallback which produced "withed",
    # "tooked", "droved", "toed" etc. by mis-conjugating prepositions, already-
    # past forms, and nouns. Restricting to IRREGULAR_PAST keys means we miss
    # some regular verbs in coordinated series, but we don't break canonical
    # text — the safety tradeoff is correct.
    CLAUSE_BOUNDARY = set('.;:!?')
    NEW_SUBJECT_MARKERS = {'did', 'they', 'he', 'she', 'it', 'we', 'i', 'ye', 'you',
                           'the', 'but', 'for', 'nephi', 'alma', 'moroni', 'mormon',
                           'lamanites', 'nephites', 'lord', 'jesus', 'god'}
    coord_re = re.compile(r',?\s+(?:and|or)\s+(\x01C\d+\x01|\w+\b)', re.IGNORECASE)

    def _chain_strict_conjugate(verb):
        """Strict variant of _conjugate_bare_verb for the chain post-pass.
        Only fires on known base-form verbs (IRREGULAR_PAST keys). No default
        +ed fallback — returns None for any unknown word."""
        if verb.lower() in DID_SKIP:
            return None
        if verb in IRREGULAR_PAST:
            return IRREGULAR_PAST[verb]
        return None  # NO default fallback — be conservative

    # Non-verbal words that can follow "to" (articles, pronouns, determiners)
    # without creating an infinitive context. If "to X" appears between the
    # sentinel and the coordinated verb, and X is NOT in this set, we're
    # inside an infinitive clause and should stop the chain.
    TO_NONVERB = {'the','a','an','this','that','those','these','his','her','their',
                  'our','my','your','its','him','them','me','us','it','you','whom',
                  'whatsoever','all','one','some','any','each','every','no','not',
                  'such','much','many','most','more','few','other','another'}

    def _chain_coordinated_verbs(text_so_far):
        out = []
        sentinel_re = re.compile(r'\x00D\d+\x00')
        to_check = re.compile(r'\bto\s+(\w+)\b', re.IGNORECASE)
        pos = 0
        while True:
            sm = sentinel_re.search(text_so_far, pos)
            if not sm:
                out.append(text_so_far[pos:])
                break
            out.append(text_so_far[pos:sm.end()])
            scan_start = sm.end()
            boundary_idx = len(text_so_far)
            for k in range(scan_start, len(text_so_far)):
                if text_so_far[k] in CLAUSE_BOUNDARY:
                    boundary_idx = k
                    break
            next_sm = sentinel_re.search(text_so_far, scan_start)
            if next_sm and next_sm.start() < boundary_idx:
                window_end = next_sm.start()
            else:
                window_end = boundary_idx
            window = text_so_far[scan_start:window_end]
            cursor = 0
            rewritten = []
            while True:
                cm = coord_re.search(window, cursor)
                if not cm:
                    rewritten.append(window[cursor:])
                    break
                cand = cm.group(1)
                interim = window[cursor:cm.start()].lower()
                if any(re.search(r'\b' + re.escape(tok) + r'\b', interim)
                       for tok in NEW_SUBJECT_MARKERS):
                    rewritten.append(window[cursor:])
                    break
                # Check for infinitive-clause context: "to <verb>" in interim
                # means the "and X" is likely a second bare infinitive coord
                # ("caused them to quake and tremble"), not a past-tense coord.
                infinitive_block = False
                for to_m in to_check.finditer(interim):
                    next_word = to_m.group(1).lower()
                    if next_word not in TO_NONVERB:
                        infinitive_block = True
                        break
                if infinitive_block:
                    rewritten.append(window[cursor:])
                    break
                if cand.startswith('\x01C'):
                    # a chain verb the parse pre-pass already swapped: the chain goes on past it, as past a conjugated one
                    rewritten.append(window[cursor:cm.end(1)])
                    cursor = cm.end(1)
                    continue
                past = _chain_strict_conjugate(cand)
                if past is None:
                    rewritten.append(window[cursor:])
                    break
                idx2 = len(placeholders)
                sent2 = f"\x00D{idx2}\x00"
                placeholders.append((sent2, cand, past))
                rewritten.append(window[cursor:cm.start(1)])
                rewritten.append(sent2)
                cursor = cm.end(1)
            out.append(''.join(rewritten))
            pos = window_end
        return ''.join(out)

    result = _chain_coordinated_verbs(result)

    # ---- (Class D fix 2026-04-12) ----
    # The old "thou + -est" fallback at this position was DEAD CODE: by the
    # time it ran, "thou" had already been replaced with a sentinel by the
    # general pass, so the regex `\b[Tt]hou (\w+est)\b` could never match.
    # Replaced with a comprehensive standalone-verb list in the main swap
    # table (~70 entries above) plus a final sweep below for any surviving
    # thou/thee/thy/thyself/ye stranded by the sentinel-proximity guard.

    # ---- FINAL SWEEP: any surviving thou/thee/thy/thyself/ye ----
    # These survive when earlier passes hit the sentinel-proximity guard.
    # Context-blind sweep — by this point every legitimate compound rule has
    # already fired. NOTE: thine/Thine intentionally NOT in this list — Class F
    # handles them with attributive/predicative context-sensitivity.
    _FINAL_SWEEP = [
        (r'\bthyself\b',  'yourself'),
        (r'\bThyself\b',  'Yourself'),
        (r'\bthou\b',     'you'),
        (r'\bThou\b',     'You'),
        (r'\bthee\b',     'you'),
        (r'\bThee\b',     'You'),
        (r'\bthy\b',      'your'),
        (r'\bThy\b',      'Your'),
        (r'\bye\b',       'you'),
        (r'\bYe\b',       'You'),
    ]
    def _final_sweep_replace(modern_word):
        def _rep(m):
            start = m.start()
            window = result[max(0, start-2):m.end()+2]
            if '\x00' in window:
                return m.group(0)
            idx = len(placeholders); sent_inner = f"\x00Z{idx}\x00"
            placeholders.append((sent_inner, m.group(0), modern_word))
            return sent_inner
        return _rep
    for pat, mod in _FINAL_SWEEP:
        result = re.sub(pat, _final_sweep_replace(mod), result)

    # ---- Final expansion: sentinels → HTML <span> markup ----
    for sentinel, archaic, modern in placeholders:
        arc_low = archaic.lower()
        is_quiet = (arc_low in QUIET_ARCHAICS
                    or any(q in arc_low for q in QUIET_ARCHAICS if len(q) > 3))
        quiet = ' swap-quiet' if is_quiet else ''
        result = result.replace(sentinel, f'<span class="swap{quiet}" data-orig="{archaic}" data-mod="{modern}">{archaic}</span>')
    return result

def fix_participles(text):
    """Fix past tense → past participle after have/has/had/be auxiliaries,
    and past tense → base form after modals and 'to' infinitive.

    Uses a single-pass approach: find all data-mod attributes, check the
    preceding context for auxiliaries/modals, and correct as needed."""
    PARTICIPLE_MAP = {
        'saw': 'seen', 'spoke': 'spoken', 'broke': 'broken',
        'gave': 'given', 'took': 'taken', 'wrote': 'written',
        'drove': 'driven', 'chose': 'chosen', 'rose': 'risen',
        'fell': 'fallen', 'grew': 'grown', 'knew': 'known',
        'threw': 'thrown', 'drew': 'drawn', 'swore': 'sworn',
        'tore': 'torn', 'wore': 'worn', 'froze': 'frozen',
        'stole': 'stolen', 'shrank': 'shrunk', 'drank': 'drunk',
        'began': 'begun', 'sang': 'sung', 'ran': 'run',
        'went': 'gone',
    }
    MODAL_BASE_MAP = {
        'engraved': 'engrave',
        'saw': 'see', 'spoke': 'speak', 'broke': 'break',
        'gave': 'give', 'took': 'take', 'wrote': 'write',
        'drove': 'drive', 'chose': 'choose', 'rose': 'rise',
        'fell': 'fall', 'grew': 'grow', 'knew': 'know',
        'threw': 'throw', 'drew': 'draw', 'swore': 'swear',
        'tore': 'tear', 'wore': 'wear', 'froze': 'freeze',
        'stole': 'steal', 'shrank': 'shrink', 'drank': 'drink',
        'began': 'begin', 'sang': 'sing', 'ran': 'run',
        'went': 'go', 'struck': 'strike', 'killed': 'kill',
        'fastened': 'fasten', 'listened': 'listen',
        'complained': 'complain', 'stayed': 'stay',
        'confused': 'confuse', 'compelled': 'compel',
        'deceived': 'deceive', 'filled': 'fill',
    }
    AUX_SET = {'had', 'have', 'has', 'was', 'were', 'be', 'been', 'being', 'is', 'are'}
    MODAL_SET = {'should', 'would', 'could', 'may', 'might', 'shall', 'shalt', 'will', 'wilt', 'can', 'must'}
    # All words that might need correction in data-mod
    ALL_TARGETS = set(PARTICIPLE_MAP.keys()) | set(MODAL_BASE_MAP.keys())

    def _fix_mod(m):
        mod_val = m.group(1)
        if mod_val not in ALL_TARGETS:
            return m.group(0)
        # Look back ~120 chars for context (covers preceding spans + text)
        start = max(0, m.start() - 120)
        context = text[start:m.start()]

        # "did V" is a plain past, never a participle, and a participle needs its auxiliary just before it in the same
        # clause: "which was plain to be read, which did give" is "gave", "he hath written ... and spake" is "spoke"
        # (ClWiki 2026-12-19).
        span_at = text.rfind('<span ', 0, m.start())
        orig = re.search(r'data-orig="([^"]*)"', text[span_at:m.start()])
        if orig and (orig.group(1).lower() == 'did' or orig.group(1).lower().startswith('did ')):
            return m.group(0)
        before = re.sub(r'<span [^>]*data-mod="([^"]*)"[^>]*>[^<]*</span>', r'\1', text[max(0, span_at - 600):span_at])
        before = re.sub(r'<[^>]*>?', ' ', before)
        near = re.split(r'[,;:.?!]', before)[-1].lower().split()[-3:]
        aux_at = max((i for i, w in enumerate(near) if w in AUX_SET), default=None)
        # "some being which they beheld": a relative word after the auxiliary starts another clause
        aux_near = aux_at is not None and not {'which', 'that', 'who', 'whom'} & set(near[aux_at + 1:])

        # Strip HTML tags to get plain text context for clause-boundary detection
        plain_context = re.sub(r'<[^>]+>', ' ', context)

        # For modal detection, only look within the current clause.
        # Split on clause boundaries (comma, semicolon, colon, period, question mark)
        # and use only the last clause fragment.
        clause_context = re.split(r'[,;:.?!]', plain_context)[-1]

        # Check for auxiliary (have/has/had/was/were/be...) immediately preceding the verb
        # Only match if the aux is within a few words of the swap (not a distant copula)
        # Use the last ~40 chars of plain context stripped of HTML
        near_context = re.sub(r'<[^>]*>?', '', context[-60:]).strip()
        near_words = near_context.split()
        # Check last 3 words before the swap for an auxiliary
        has_aux = bool(set(w.lower() for w in near_words[-3:]) & AUX_SET)
        # Check for modal only in same clause (prevents cross-clause false positives)
        has_modal = bool(re.search(r'\b(' + '|'.join(MODAL_SET) + r')\b', clause_context))
        # Also check for modal/aux inside preceding data-mod attributes (same clause)
        for dm in re.finditer(r'data-mod="([^"]*)"', context):
            dm_text = dm.group(1)
            if re.search(r'\b(' + '|'.join(AUX_SET) + r')$', dm_text):
                has_aux = True
        # Only count data-mod modals if they're in the same clause fragment
        clause_context_raw = context[context.rfind('>') if '>' in context else 0:]
        for dm in re.finditer(r'data-mod="([^"]*)"', clause_context_raw):
            dm_text = dm.group(1)
            if re.search(r'\b(' + '|'.join(MODAL_SET) + r')$', dm_text):
                has_modal = True
        # Check for "to" infinitive
        has_to = bool(re.search(r'\bto\s*$', plain_context))
        # When both modal AND be-auxiliary are present (e.g. "should be engraved"),
        # it's passive voice — keep past participle, don't reduce to base form.
        # IMPORTANT: both modal and be must be NEAR the verb (within 5 words),
        # not just anywhere in the clause. "shall read are they which Isaiah spake"
        # has 'shall' and 'are' in the same clause but neither modifies 'spake'.
        BE_WORDS = {'be', 'been', 'being', 'is', 'are', 'was', 'were'}
        near_words_lower = [w.lower() for w in near_words[-5:]]
        has_near_modal = bool(set(near_words_lower) & MODAL_SET)
        has_near_be = bool(set(near_words_lower) & BE_WORDS)
        has_be = bool(re.search(r'\b(' + '|'.join(BE_WORDS) + r')\b', clause_context))
        if has_near_modal and has_near_be and mod_val in PARTICIPLE_MAP:
            # Passive: "should be engraved" — keep participle
            return 'data-mod="' + PARTICIPLE_MAP[mod_val] + '"'
        if has_near_modal and has_near_be:
            # Passive but no irregular participle — keep as-is (regular -ed is fine)
            return m.group(0)
        if has_near_modal and mod_val in MODAL_BASE_MAP:
            return 'data-mod="' + MODAL_BASE_MAP[mod_val] + '"'
        if has_to and mod_val in MODAL_BASE_MAP:
            return 'data-mod="' + MODAL_BASE_MAP[mod_val] + '"'
        if aux_near and mod_val in PARTICIPLE_MAP:
            return 'data-mod="' + PARTICIPLE_MAP[mod_val] + '"'
        return m.group(0)

    text = re.sub(r'data-mod="([^"]*)"', _fix_mod, text)
    return text

def fix_articles(text):
    """A swap that needs a different article than the original ('an abridgment' -> 'a summary') carries the article
    INSIDE its span, so each view keeps its own: data-orig="an abridgment" data-mod="a summary". The earlier version
    rewrote the article outside the span to fit the modern word, so the original-wording view read "a abridgment"
    (1 Ne 1:17; atu-method 2026-12-04: a text-integrity defect on the live site)."""
    def need(word):
        return 'an' if word[:1].lower() in 'aeiou' else 'a'
    pat = re.compile(r'\b(an|a|An|A)(\s+)<span class="(swap[^"]*)" data-orig="([^"]*)" data-mod="([^"]*)">([^<]*)</span>')

    def _merge(m):
        art, sp_, cls, orig, mod, shown = m.groups()
        want = need(mod)
        if art.lower() == want:
            return m.group(0)                       # the article fits both words: it stays outside
        mod_art = want.capitalize() if art[0].isupper() else want
        return (f'<span class="{cls}" data-orig="{art} {orig}" data-mod="{mod_art} {mod}">'
                f'{art}{sp_}{shown}</span>')
    return pat.sub(_merge, text)

def wrap_punctuation(text):
    text = text.replace('--', '\u2014')
    parts = re.split(r'(<[^>]+>)', text)
    result = []
    for part in parts:
        if part.startswith('<'): result.append(part)
        else:
            # Em-dashes get a separate class so they can insert space when hidden
            part = part.replace('\u2014', '<span class="punct punct-dash">\u2014</span>')
            for ch in [',',';',':','.','!','?','(',')','\'','\u2018','\u2019']:
                part = part.replace(ch, f'<span class="punct">{ch}</span>')
            part = re.sub(r'(?<=\s)-(?=\s)', '<span class="punct">-</span>', part)
            result.append(part)
    return ''.join(result)

# Cross-verse continuity markers (per atu-method framework.md §v1.6). When an
# ATU spans a verse boundary, the merged sense-line lives in the EARLIER verse's
# block with an inline unicode superscript at the seam preserving the next
# verse's number. Render those superscripts as clickable HTML anchors.
import re as _xv_re
_XV_SUPERSCRIPT_TO_DIGIT = {
    "²": "2", "³": "3",
    "⁰": "0", "¹": "1",
    "⁴": "4", "⁵": "5", "⁶": "6", "⁷": "7",
    "⁸": "8", "⁹": "9",
}
_XV_SUPERSCRIPT_RE = _xv_re.compile(
    "[" + "".join(_XV_SUPERSCRIPT_TO_DIGIT.keys()) + "]+"
)


def wrap_verse_markers(line, chapter_num):
    """Replace inline unicode superscript verse markers with clickable HTML
    anchors. Mirrors GNT readers-gnt/scripts/build_books.py:_wrap_verse_markers
    per atu-method framework.md §v1.6 cross-verse continuity."""
    def _repl(m):
        marker = m.group(0)
        digits = "".join(_XV_SUPERSCRIPT_TO_DIGIT[c] for c in marker)
        inline_id = f"v-{chapter_num}-{digits}-inline"
        return f'<sup class="verse-marker" id="{inline_id}">{marker}</sup>'
    return _XV_SUPERSCRIPT_RE.sub(_repl, line)


def process_line(line, swap_list, chapter_num=None):
    out = wrap_punctuation(fix_articles(fix_participles(apply_swaps(line, swap_list))))
    if chapter_num is not None:
        out = wrap_verse_markers(out, chapter_num)
    return out

# ============================================================================
# V0 PARAGRAPH TEXT — original verse paragraphs for base-layer display
# ============================================================================

V0_DIR = Path(__file__).resolve().parent / 'legacy-data' / 'text-files' / 'v0-bofm-original'

# Map book IDs (lowercase, as used in booklist.txt) → v0 filenames
V0_FILE_MAP = {
    '1nephi': '1_Nephi.txt', '2nephi': '2_Nephi.txt',
    '3nephi': '3_Nephi.txt', '4nephi': '4_Nephi.txt',
    'jacob': 'Jacob.txt', 'enos': 'Enos.txt', 'jarom': 'Jarom.txt',
    'omni': 'Omni.txt', 'words-of-mormon': 'Words_of_Mormon.txt',
    'mosiah': 'Mosiah.txt', 'alma': 'Alma.txt', 'helaman': 'Helaman.txt',
    'mormon': 'Mormon.txt', 'ether': 'Ether.txt', 'moroni': 'Moroni.txt',
}

_v0_cache = {}

def load_v0_paragraphs(book_name):
    """Load v0 original text, return dict of {chapter:verse_num: paragraph_text}."""
    if book_name in _v0_cache:
        return _v0_cache[book_name]
    fname = V0_FILE_MAP.get(book_name)
    if not fname:
        _v0_cache[book_name] = {}
        return {}
    fpath = V0_DIR / fname
    if not fpath.exists():
        _v0_cache[book_name] = {}
        return {}
    result = {}
    with open(fpath, 'r', encoding='utf-8') as f:
        text = f.read()
    for block in text.strip().split('\n\n'):
        lines = block.strip().split('\n')
        if not lines:
            continue
        header = lines[0].strip()
        # v0 format: "1 Nephi 1:1" — extract chapter:verse
        m = re.match(r'.+\s+(\d+):(\d+)$', header)
        if not m:
            continue
        ch, vs = int(m.group(1)), int(m.group(2))
        # Join remaining lines as paragraph text (some long verses wrap in the file)
        para_text = ' '.join(l.strip() for l in lines[1:] if l.strip())
        result[(ch, vs)] = para_text
    # The four Skousen 1830 restorations (data/text-files/v0-skousen-restorations.json) are part of the source the
    # lines are built from, so the paragraph view carries them too - the generator's own helpers, so the two cannot
    # drift. Without them the paragraph of Alma 37:41, 39:11, Ether 1:43 and Mosiah 26:36 read the post-1837 words
    # while the lines read the restored ones (found 2026-12-04 by validate_text_integrity's page arm).
    _scripts = str(Path(__file__).resolve().parent / '5-machinery' / 'scripts')
    if _scripts not in sys.path:
        sys.path.insert(0, _scripts)
    from bofm_generate import _load_skousen_restorations, _apply_skousen_restoration
    for (rb, rc, rv), rs in _load_skousen_restorations().items():
        if rb == book_name and (rc, rv) in result:
            for r in rs:
                result[(rc, rv)] = _apply_skousen_restoration(result[(rc, rv)], r)
    _v0_cache[book_name] = result
    return result

# ============================================================================
# INTERTEXT DATA — Hardy biblical references loaded at build time
# ============================================================================

# Short abbreviations for bible books (displayed inline after verses)
BIBLE_ABBREV = {
    'Genesis': 'Gen', 'Exodus': 'Exo', 'Leviticus': 'Lev', 'Numbers': 'Num',
    'Deuteronomy': 'Deu', 'Joshua': 'Jos', 'Judges': 'Jdg', 'Ruth': 'Rth',
    '1 Samuel': '1Sa', '2 Samuel': '2Sa', '1 Kings': '1Ki', '2 Kings': '2Ki',
    '1 Chronicles': '1Ch', '2 Chronicles': '2Ch', 'Ezra': 'Ezr', 'Nehemiah': 'Neh',
    'Esther': 'Est', 'Job': 'Job', 'Psalms': 'Psa', 'Proverbs': 'Pro',
    'Ecclesiastes': 'Ecc', 'Song of Solomon': 'SoS', 'Isaiah': 'Isa',
    'Jeremiah': 'Jer', 'Lamentations': 'Lam', 'Ezekiel': 'Eze', 'Daniel': 'Dan',
    'Hosea': 'Hos', 'Joel': 'Joe', 'Amos': 'Amo', 'Obadiah': 'Oba',
    'Jonah': 'Jon', 'Micah': 'Mic', 'Nahum': 'Nah', 'Habakkuk': 'Hab',
    'Zephaniah': 'Zep', 'Haggai': 'Hag', 'Zechariah': 'Zec', 'Malachi': 'Mal',
    'Matthew': 'Mat', 'Mark': 'Mrk', 'Luke': 'Luk', 'John': 'Jhn',
    'Acts': 'Act', 'Romans': 'Rom', '1 Corinthians': '1Co', '2 Corinthians': '2Co',
    'Galatians': 'Gal', 'Ephesians': 'Eph', 'Philippians': 'Php',
    'Colossians': 'Col', '1 Thessalonians': '1Th', '2 Thessalonians': '2Th',
    '1 Timothy': '1Ti', '2 Timothy': '2Ti', 'Titus': 'Tit', 'Philemon': 'Phm',
    'Hebrews': 'Heb', 'James': 'Jas', '1 Peter': '1Pe', '2 Peter': '2Pe',
    '1 John': '1Jn', '2 John': '2Jn', '3 John': '3Jn', 'Jude': 'Jud',
    'Revelation': 'Rev',
}
# Sort longest-first so "1 Corinthians" matches before "1 Co..." etc.
_SORTED_BIBLE = sorted(BIBLE_ABBREV.keys(), key=len, reverse=True)

def shorten_bible_ref(ref):
    """Shorten 'Isaiah 40.3' → 'Isa 40.3', 'Matthew 3.3+' → 'Mat 3.3+'."""
    for full in _SORTED_BIBLE:
        if ref.startswith(full):
            return BIBLE_ABBREV[full] + ref[len(full):]
    return ref

_INTERTEXT_INDEX = None  # populated by load_intertext()
_PHRASE_INDEX = None      # populated by load_intertext()
_KJV_DIFF_INDEX = None   # populated by load_intertext()
_PERICOPE_INDEX = None    # populated by load_intertext()

def load_intertext():
    """Load the enriched Hardy intertext index, phrase index, KJV diff, and pericope data."""
    global _INTERTEXT_INDEX, _PHRASE_INDEX, _KJV_DIFF_INDEX, _PERICOPE_INDEX
    base = os.path.dirname(os.path.abspath(__file__))
    intertext_path = os.path.join(base, 'legacy-data', 'hardy_intertext.json')
    phrase_path = os.path.join(base, 'legacy-data', 'hardy_phrase_index.json')
    diff_path = os.path.join(base, 'legacy-data', 'kjv_diff_index.json')
    if os.path.exists(intertext_path):
        with open(intertext_path) as f:
            _INTERTEXT_INDEX = json.load(f)
        total = sum(len(vs) for ch in _INTERTEXT_INDEX.values() for vs in ch.values())
        print(f"Loaded intertext index: {len(_INTERTEXT_INDEX)} books, {total} verse slots")
    else:
        print(f"  No intertext data at {intertext_path}, skipping intertext injection")
        _INTERTEXT_INDEX = {}
    if os.path.exists(phrase_path):
        with open(phrase_path) as f:
            _PHRASE_INDEX = json.load(f)
        total = sum(1 for ch in _PHRASE_INDEX.values() for vs in ch.values() for _ in vs.values())
        print(f"Loaded phrase index: {total} verse entries for phrase-level quotation coloring")
    else:
        print(f"  No phrase index at {phrase_path}, quotations will use full-verse coloring")
        _PHRASE_INDEX = {}
    if os.path.exists(diff_path):
        with open(diff_path) as f:
            _KJV_DIFF_INDEX = json.load(f)
        total = sum(1 for ch in _KJV_DIFF_INDEX.values() for vs in ch.values() for _ in vs.values())
        print(f"Loaded KJV diff index: {total} verse entries for parallel passage visualization")
    else:
        print(f"  No KJV diff index at {diff_path}, skipping diff layer")
        _KJV_DIFF_INDEX = {}
    pericope_path = os.path.join(base, 'legacy-data', 'pericope_index.json')
    if os.path.exists(pericope_path):
        with open(pericope_path, encoding='utf-8') as f:
            _PERICOPE_INDEX = json.load(f)
        total = sum(len(entries) for ch in _PERICOPE_INDEX.values() for entries in ch.values())
        print(f"Loaded pericope index: {total} section headers for Sections layer")
    else:
        print(f"  No pericope index at {pericope_path}, skipping Sections layer")
        _PERICOPE_INDEX = {}
    # Decision a24 (2026-11-30): the "Hebrew Poetry" parallel layer is DERIVED from Parry's
    # published parallels (data/text-files/parry/parry-parallels-full.txt) — third-party
    # arrangement, not ours to publish. It is no longer loaded, so no page carries its
    # data-parallel-* markers; data/parallel_index.json is untracked (gitignored, local only).
    # load_parallel_index(base)
    load_parry_index(base)

_PARALLEL_INDEX = {}

def load_parallel_index(base):
    global _PARALLEL_INDEX
    path = os.path.join(base, 'legacy-data', 'parallel_index.json')
    if os.path.exists(path):
        with open(path) as f:
            _PARALLEL_INDEX = json.load(f)
        total = sum(len(e) for ch in _PARALLEL_INDEX.values() for e in ch.values())
        print(f"Loaded parallel index: {total} structures for Hebrew Poetry layer")
    else:
        print(f"  No parallel index at {path}, skipping Hebrew Poetry layer")
        _PARALLEL_INDEX = {}

def get_parallel_structures(book_id, chapter):
    """Return list of parallel structures for this chapter, or empty list."""
    return _PARALLEL_INDEX.get(book_id, {}).get(str(chapter), [])

# ── Parry parallelism overlay data ──
# DISABLED BY DEFAULT (2026-08-07, copyright). The overlay reproduces Donald
# Parry's published line arrangement — his line divisions, his A/B/a/b/c member
# labels, and his indent levels — from *Poetic Parallelisms in the Book of
# Mormon* (Deseret Book / Maxwell Institute). The Book of Mormon text is public
# domain; Parry's ARRANGEMENT of it is his editorial work, and this repo and
# bomreader.com are public. Shipping it was a good-faith error, not a licensed
# use.
#
# The source data (data/parry_index.json, data/text-files/parry/) stays
# gitignored and local — it remains usable for private research, which is what
# BOFM_PARRY_OVERLAY=1 is for. Never enable it for a build that gets published.
_PARRY_INDEX = {}

def load_parry_index(base):
    global _PARRY_INDEX
    _PARRY_INDEX = {}
    if not os.environ.get('BOFM_PARRY_OVERLAY'):
        print("  Parry overlay DISABLED (copyright; set BOFM_PARRY_OVERLAY=1 "
              "for a local research build only)")
        return
    path = os.path.join(base, 'legacy-data', 'parry_index.json')
    if os.path.exists(path):
        with open(path) as f:
            _PARRY_INDEX = json.load(f)
        total = sum(len(e) for ch in _PARRY_INDEX.values() for e in ch.values())
        print(f"Loaded Parry index: {total} verses for Poetic layer "
              f"— LOCAL RESEARCH BUILD, DO NOT PUBLISH")
    else:
        print(f"  No Parry index at {path}, skipping Parry overlay")

def get_parry_verses(book_id, chapter):
    """Return dict of verse_num → {lines, types} for this chapter from Parry index v2."""
    ch_data = _PARRY_INDEX.get(book_id, {}).get(str(chapter), [])
    result = {}
    for entry in ch_data:
        result[entry['v']] = entry
    return result


def get_pericope(book_id, chapter, verse):
    """Return a pericope section title if this verse starts a new section, or None."""
    if not _PERICOPE_INDEX:
        return None
    entries = _PERICOPE_INDEX.get(book_id, {}).get(str(chapter), [])
    for entry in entries:
        if entry['verse'] == verse:
            return entry['title']
    return None

def format_pericope_header(title):
    """Format a pericope title into a two-tier HTML header.

    Splits on colon to create a main title and subtitle line.
    Extracts parenthetical scripture references (Isaiah X:Y, Malachi X:Y)
    into a separate styled span.

    Examples:
      "The Song of the Vineyard: God's People Fail to Bear Fruit (Isaiah 5:1–7)"
      → main: "The Song of the Vineyard"
      → sub:  "God's People Fail to Bear Fruit"  ref: "Isaiah 5:1–7"

      "Nephi Explains Isaiah's Difficult Prophecies"
      → main: "Nephi Explains Isaiah's Difficult Prophecies"  (no subtitle)
    """
    import re

    # Extract parenthetical scripture reference if present (Isaiah, Malachi, etc.)
    # Also extract verse-range references like (vv. 1–8) or (v. 3)
    ref_match = re.search(r'\s*\(([^)]*(?:Isaiah|Malachi|Genesis|Exodus|Psalm|Isa|Mal|Gen|Exo|Psa|Mic|Deut|Lev)[^)]*)\)\s*$', title)
    ref_html = ''
    if ref_match:
        ref_text = ref_match.group(1)
        ref_html = f'<span class="pericope-ref">{ref_text}</span>'
        title = title[:ref_match.start()]

    # Extract verse-range references like (vv. 1–8) or (v. 3)
    vv_match = re.search(r'\s*\((vv?\.\s*\d+(?:\s*\u2013\s*\d+)?)\)\s*$', title)
    vv_html = ''
    if vv_match:
        vv_text = vv_match.group(1)
        vv_html = f'<span class="pericope-vv">{vv_text}</span>'
        title = title[:vv_match.start()]

    # Split on colon for two-tier display (but not if colon is inside quotes)
    if ': ' in title and "'" not in title.split(': ')[0][-5:]:
        parts = title.split(': ', 1)
        main_title = parts[0].strip()
        subtitle = parts[1].strip()
        inner = f'<span class="pericope-main">{main_title}</span>'
        inner += f'<span class="pericope-sub">{subtitle}</span>'
        if ref_html:
            inner += ref_html
        if vv_html:
            inner += vv_html
        return f'<div class="pericope-header pericope-two-tier">{inner}</div>'
    else:
        # Single-tier: no colon split
        inner = f'<span class="pericope-main">{title}</span>'
        if ref_html:
            inner += ref_html
            if vv_html:
                inner += vv_html
            # Use pericope-with-ref class so ref gets its own line via flex
            return f'<div class="pericope-header pericope-with-ref">{inner}</div>'
        if vv_html:
            inner += vv_html
        return f'<div class="pericope-header">{inner}</div>'

def get_intertext(book_id, chapter, verse):
    """Return list of intertext entries for a given verse, or empty list."""
    if not _INTERTEXT_INDEX:
        return []
    return _INTERTEXT_INDEX.get(book_id, {}).get(str(chapter), {}).get(str(verse), [])

def get_kjv_diff(book_id, chapter, verse):
    """Return KJV diff data for a parallel verse, or None."""
    if not _KJV_DIFF_INDEX:
        return None
    return _KJV_DIFF_INDEX.get(book_id, {}).get(str(chapter), {}).get(str(verse), None)

def render_kjv_diff(diff_data):
    """Render a KJV diff entry as HTML with strikethrough/bold markup.

    Returns an HTML string where:
    - 'delete' words get <del class="kjv-del">
    - 'insert' words get <b class="kjv-ins">
    - 'equal' words are plain text
    Also includes the KJV source reference.
    """
    parts = []
    for segment in diff_data['diff']:
        text = segment['text']
        stype = segment['type']
        if stype == 'delete':
            parts.append(f'<del class="kjv-del">{text}</del>')
        elif stype == 'insert':
            parts.append(f'<b class="kjv-ins">{text}</b>')
        else:
            parts.append(text)
    html = ' '.join(parts)
    # Clean up spacing around punctuation that diff may have split awkwardly
    html = re.sub(r'\s+([.,;:!?])', r'\1', html)
    # Per-verse ref removed — pericope section headers provide the Isaiah/Malachi context
    return f'<span class="kjv-diff-text">{html}</span>'

def get_phrase_matches(book_id, chapter, verse):
    """Return phrase match data for a quotation verse, or None."""
    if not _PHRASE_INDEX:
        return None
    return _PHRASE_INDEX.get(book_id, {}).get(str(chapter), {}).get(str(verse), None)

def _build_text_map(html):
    """Build a mapping between text-only positions and HTML positions.

    Returns (plain_text, text_to_html_map) where text_to_html_map[i] gives
    the HTML position corresponding to plain_text[i]. This allows us to find
    phrases in plain text and map match positions back to the original HTML.
    """
    plain_chars = []
    text_to_html = []
    i = 0
    in_tag = False
    while i < len(html):
        if html[i] == '<':
            in_tag = True
            i += 1
        elif html[i] == '>' and in_tag:
            in_tag = False
            i += 1
        elif in_tag:
            i += 1
        else:
            plain_chars.append(html[i])
            text_to_html.append(i)
            i += 1
    # Sentinel for end-of-string mapping
    text_to_html.append(len(html))
    return ''.join(plain_chars), text_to_html


def apply_phrase_highlights(line_text, phrases, css_class):
    """Wrap matched phrases within a line with <span class="css_class">.

    Uses case-insensitive matching to find phrase text within the line,
    then wraps matched portions. Searches only in visible text (not inside
    HTML tags or attributes) to avoid corrupting existing markup.
    Also matches partial phrases: if a multi-word phrase spans across line
    breaks, we check whether any 3+ word suffix or prefix falls on this line.
    Returns the line with spans inserted.
    """
    if not phrases:
        return line_text

    # Build text-only version for safe phrase matching
    plain_text, text_to_html = _build_text_map(line_text)
    plain_lower = plain_text.lower()

    # Find all phrase occurrences in plain text (case-insensitive)
    text_intervals = []  # intervals in plain_text coordinates
    for phrase in phrases:
        phrase_lower = phrase.lower()
        # Try full phrase first
        start = 0
        found_full = False
        while True:
            idx = plain_lower.find(phrase_lower, start)
            if idx == -1:
                break
            text_intervals.append((idx, idx + len(phrase_lower)))
            start = idx + 1
            found_full = True

        # If full phrase not found, try sub-phrases (for cross-line spanning)
        if not found_full:
            words = phrase_lower.split()
            if len(words) >= 5:
                for n in range(len(words) - 1, 3, -1):
                    prefix = ' '.join(words[:n])
                    idx = plain_lower.find(prefix)
                    if idx != -1:
                        text_intervals.append((idx, idx + len(prefix)))
                        break
                    suffix = ' '.join(words[len(words)-n:])
                    idx = plain_lower.find(suffix)
                    if idx != -1:
                        text_intervals.append((idx, idx + len(suffix)))
                        break

    if not text_intervals:
        return line_text

    # Merge overlapping intervals (in text coordinates)
    text_intervals.sort()
    merged = [text_intervals[0]]
    for s, e in text_intervals[1:]:
        if s <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(merged[-1][1], e))
        else:
            merged.append((s, e))

    # Map text intervals back to HTML positions
    html_intervals = []
    for ts, te in merged:
        hs = text_to_html[ts]
        he = text_to_html[te]
        html_intervals.append((hs, he))

    # Build result with spans around matched portions in original HTML.
    # We must respect existing span boundaries: if our highlight range starts
    # or ends inside an existing <span>, we wrap only the visible-text portions
    # by closing/reopening the highlight span at each tag boundary.
    def _wrap_respecting_tags(html_fragment, cls):
        """Wrap visible text in <span class=cls>, closing and reopening
        around any existing HTML tags so nesting stays valid."""
        parts = []
        inside_highlight = False
        i = 0
        while i < len(html_fragment):
            if html_fragment[i] == '<':
                end_tag = html_fragment.find('>', i)
                if end_tag == -1:
                    break
                tag = html_fragment[i:end_tag + 1]
                if inside_highlight:
                    parts.append('</span>')
                    inside_highlight = False
                parts.append(tag)
                i = end_tag + 1
            else:
                if not inside_highlight:
                    parts.append(f'<span class="{cls}">')
                    inside_highlight = True
                parts.append(html_fragment[i])
                i += 1
        if inside_highlight:
            parts.append('</span>')
        return ''.join(parts)

    result = []
    pos = 0
    for hs, he in html_intervals:
        if pos < hs:
            result.append(line_text[pos:hs])
        result.append(_wrap_respecting_tags(line_text[hs:he], css_class))
        pos = he
    if pos < len(line_text):
        result.append(line_text[pos:])
    return ''.join(result)

# ============================================================================
# HTML GENERATION — outputs standalone book fragments
# ============================================================================

def find_deep_structure_verses(parry_verse_map):
    """Identify verses belonging to structures that go deeper than E.

    Groups labeled verses into structures (separated by gaps of unlabeled verses
    or label resets back to A). If any structure contains an uppercase label
    beyond E (i.e. F-K), ALL verses in that structure are marked as "deep"
    and their uppercase labels should be hidden entirely.

    Returns a set of verse numbers whose uppercase labels should be suppressed.
    """
    MAX_LABEL = 4  # E = ord('E') - ord('A')

    if not parry_verse_map:
        return set()

    # Collect (verse_num, max_uppercase_letter_pos) for labeled verses
    labeled_verses = []
    for vnum in sorted(parry_verse_map.keys()):
        entry = parry_verse_map[vnum]
        uppercase_labels = []
        for line in entry.get('lines', []):
            lbl = line.get('label', '')
            if lbl and lbl[0].isupper():
                pos = ord(lbl.rstrip("'")[0]) - ord('A')
                uppercase_labels.append(pos)
        if uppercase_labels:
            labeled_verses.append((vnum, max(uppercase_labels)))

    if not labeled_verses:
        return set()

    # Group into structures: a new structure starts when we see A (pos=0)
    # after a gap or after seeing the sequence descend back to A.
    structures = []  # list of [(vnum, max_pos), ...]
    current_group = [labeled_verses[0]]

    for i in range(1, len(labeled_verses)):
        vnum, max_pos = labeled_verses[i]
        prev_vnum, prev_max = labeled_verses[i - 1]

        # Heuristic: new structure if label resets to A after gap of 2+ unlabeled verses
        # or if we see A again after the structure has already descended back to A
        gap = vnum - prev_vnum
        has_A = max_pos == 0

        # Check if current group already contains the full mirror (went up and came back)
        group_positions = [p for _, p in current_group]
        peaked = len(group_positions) > 2 and group_positions[-1] <= 1

        if has_A and (gap > 2 or peaked):
            structures.append(current_group)
            current_group = [(vnum, max_pos)]
        else:
            current_group.append((vnum, max_pos))

    structures.append(current_group)

    # Mark all verses in deep structures
    deep_verses = set()
    for group in structures:
        max_depth = max(p for _, p in group)
        if max_depth > MAX_LABEL:
            for vnum, _ in group:
                deep_verses.add(vnum)

    return deep_verses


def _fix_double_that(lines):
    """Two related AICTP fixes:

    1. DOUBLE-THAT: 'it came to pass that [X], / that [Y]' — the AICTP swap
       consumes the first 'that', leaving the second orphaned when it is
       merely a duplicate. Only strip if [Y] is not a genuine new clause.

    2. LINE-SPLIT AICTP (Class I audit fix 2026-04-12): the source breaks
       the AICTP phrase across a line boundary, e.g. 'Wherefore it shall
       come to pass / that when the Lord...'. Here line[i] has no 'that' —
       the 'that' on line[i+1] IS the AICTP complementizer. The per-line
       swap rewrites line[i] to 'And so' / 'For then' / etc., leaving the
       'that' stranded. In this case the 'that' must always be stripped,
       regardless of what word follows it.
    """
    # CLAUSE_STARTERS only applies to the DOUBLE-THAT case, not LINE-SPLIT
    CLAUSE_STARTERS = {
        'thereby', 'they', 'he', 'she', 'it', 'we', 'ye', 'you', 'i',
        'those', 'these', 'this', 'the', 'his', 'her', 'their', 'our',
        'my', 'your', 'a', 'an', 'all', 'many', 'some', 'no', 'every',
        'whosoever', 'whatsoever', 'if', 'when', 'after', 'before',
    }
    # Regex for the LINE-SPLIT case: line[i] ends with an AICTP phrase that
    # has NOT yet consumed its own 'that'.
    LINE_SPLIT_AICTP = re.compile(
        r'\b(?:it\s+came\s+to\s+pass|it\s+shall\s+come\s+to\s+pass)\s*,?\s*$',
        re.IGNORECASE,
    )
    result = list(lines)
    for i in range(len(result) - 1):
        cur_lower = result[i].lower()
        nxt = result[i + 1]
        if not (nxt.startswith('that ') or nxt.startswith('That ')):
            continue

        # Case 2: LINE-SPLIT AICTP — strip the orphan 'that' unconditionally
        # The 'that' is never deleted from the line: it is MARKED, and apply_swaps wraps it in a swap span whose modern
        # form is empty, so the original-wording view keeps it (2026-12-04: deleting it here, before any swap ran,
        # dropped the word from the original view of 7 verses - 3 Ne 27:16, Alma 20:1, 23:4, 50:37, Ether 9:33,
        # Mosiah 5:10, 8:4).
        if LINE_SPLIT_AICTP.search(result[i]):
            result[i + 1] = HIDE_THAT_MARK + nxt
            continue

        # Case 1: DOUBLE-THAT — strip only if not a genuine new clause
        if 'it came to pass that' in cur_lower and result[i].rstrip().endswith(','):
            rest = nxt[5:]
            first_word = rest.split()[0].lower().rstrip('.,;:') if rest.split() else ''
            if first_word in CLAUSE_STARTERS:
                continue  # genuine clause — don't strip
            result[i + 1] = HIDE_THAT_MARK + nxt
    return result


def mark_resumptive_that(texts, key):
    """"And it came to pass when they had arrived …, that they separated": once the formula is modernised that 'that' is
    left stranded. The places are listed by verse (resumptive-that.json, each read), counted over the verse's words; the
    original view keeps the word."""
    want = _RESUMPTIVE.get(key)
    if not want:
        return texts
    out, n = [], 0
    for text in texts:
        parts, last = [], 0
        for m in re.finditer(r'(?<![A-Za-z])[Tt]hat(?![A-Za-z])', text):
            if n in want and not text[:m.start()].endswith(HIDE_THAT_MARK):
                parts += [text[last:m.start()], HIDE_THAT_MARK]
                last = m.start()
            n += 1
        out.append(''.join(parts) + text[last:])
    return out


_RESUMPTIVE = json.loads((Path(__file__).resolve().parent / "5-machinery/scripts/resumptive-that.json").read_text(encoding="utf-8"))


def mark_confound(texts, key):
    """'confound' means put to shame (the Isaiah / psalm sense), silence (in a dispute) or confuse (the languages):
    where the general swaps give the wrong one, the verse's sense is listed (confound-senses.json, each read)."""
    for word, modern in _CONFOUND.get(key, []):
        texts = [re.sub(rf'\b{word}\b', lambda m: ETH_PL_MARK + modern + ETH_PL_MARK + m.group(0) + ETH_PL_MARK, t,
                        flags=re.IGNORECASE) for t in texts]
    return texts


_CONFOUND = json.loads((Path(__file__).resolve().parent / "5-machinery/scripts/confound-senses.json").read_text(encoding="utf-8"))


_GOLD = None


def _gold_verses():
    """{'1nephi 1:1': version} for every verse whose lines are Stan's frozen gold (6-stan-edits/gold/gold.json, each chapter's
    latest entry, held verses excluded) - the hand-lined mark (publication (b)). The lines themselves come from
    v5-published like every other verse; this only marks them."""
    global _GOLD
    if _GOLD is None:
        import json as _json
        _GOLD = {}
        p = Path(__file__).resolve().parent / "6-stan-edits/gold/gold.json"
        if p.exists():
            books = {"1 Ne": "1nephi", "2 Ne": "2nephi", "Jacob": "jacob", "Enos": "enos", "Jarom": "jarom", "Omni": "omni",
                     "W of M": "words-of-mormon", "Mosiah": "mosiah", "Alma": "alma", "Hel": "helaman", "3 Ne": "3nephi",
                     "4 Ne": "4nephi", "Morm": "mormon", "Ether": "ether", "Moro": "moroni"}
            last = {}
            for e in _json.loads(p.read_text(encoding="utf-8")).get("entries", []):
                last[e["chapter"]] = e
            for e in last.values():
                for r in e.get("verses", {}):
                    if r not in (e.get("held") or {}):
                        b, cv = r.rsplit(" ", 1)
                        _GOLD[f"{books[b]} {cv}"] = e["version"]
    return _GOLD


_SCAPS = None


def _sentence_caps():
    """5-machinery/scripts/sentence_caps.py, calibrated once per build (it refuses to build if a check fails)."""
    global _SCAPS
    if _SCAPS is None:
        _scripts = str(Path(__file__).resolve().parent / '5-machinery' / 'scripts')
        if _scripts not in sys.path:
            sys.path.insert(0, _scripts)
        import sentence_caps
        print(sentence_caps.calibrate(), file=sys.stderr)
        _SCAPS = sentence_caps
    return _SCAPS


def gen_verse(verse, swap_list, book_id=None, parallel_map=None, parry_lines=None, deep_structure_verses=None):
    ref = verse['ref']
    fixed_lines = _fix_double_that(verse['lines'])
    _skey = f"{book_id} {verse['chapter']}:{verse['verse']}" if book_id else None
    if _skey:
        fixed_lines = mark_resumptive_that(fixed_lines, _skey)
        fixed_lines = mark_echo(mark_eth_plural(mark_compare_like(mark_did_chain(mark_suffer(fixed_lines, _skey), _skey)), _skey))
        fixed_lines = mark_confound(fixed_lines, _skey)
    processed = [process_line(l, swap_list, chapter_num=verse.get('chapter')) for l in fixed_lines]
    # Sentence capitals (m206, Stan 2026-12-17): a capital that only opens a sentence is the old mark showing through;
    # with punctuation hidden in the Lines view it is lowercased (class "cap", CSS in index.html). Display only.
    if book_id:
        processed = _sentence_caps().wrap_html(
            processed, _sentence_caps().decide(verse['lines'], book_id, verse['chapter'], verse['verse']))

    # Check for intertext references on this verse
    entries = get_intertext(book_id, verse['chapter'], verse['verse']) if book_id else []

    # Compute phrase/allusion data once — used across all three text layers
    quote_phrases = []
    allusion_phrases = []
    sources = ''
    if entries:
        has_quotation = any(e['type'] == 'quotation' for e in entries)
        sources = '; '.join(shorten_bible_ref(e['bible_ref']) for e in entries)

        # Look up phrase-level matches (now includes both quotations and allusions)
        phrase_data = get_phrase_matches(book_id, verse['chapter'], verse['verse'])
        matches = phrase_data.get('matches', []) if phrase_data else []

        # Separate matches by type
        quote_phrases = [m['text'] for m in matches if m.get('type') == 'quotation']
        allusion_phrases = [m['text'] for m in matches if m.get('type') == 'allusion']
        has_any_phrases = bool(quote_phrases or allusion_phrases)

        # Apply highlighting to sense-lines
        wrapped = []
        for i, line in enumerate(processed):
            highlighted = line
            if quote_phrases:
                highlighted = apply_phrase_highlights(highlighted, quote_phrases, 'quote-bible')
            if allusion_phrases:
                highlighted = apply_phrase_highlights(highlighted, allusion_phrases, 'quote-allusion')
            # Add data-source only on the last line
            if i == len(processed) - 1:
                wrapped.append(f'<span data-source="{sources}">{highlighted}</span>')
            else:
                wrapped.append(highlighted)
        processed = wrapped

    # Check for KJV diff data (parallel passage visualization)
    diff_data = get_kjv_diff(book_id, verse['chapter'], verse['verse']) if book_id else None
    has_diff = diff_data is not None  # Mark ALL verses with KJV parallel data, even identical ones

    # ── Paragraph layer (v0 text) ──
    v0 = load_v0_paragraphs(book_id) if book_id else {}
    para_text = v0.get((verse['chapter'], verse['verse']), '')
    para_html = ''
    if para_text:
        # NOTE: Previously stripped "double-that" from paragraph text, but this
        # incorrectly removed genuine purpose/content clause "that" in 31+ verses.
        # The AICTP swap handles the first "that"; the second is usually a real clause.
        # Removed 2026-03-25.
        if _skey:
            para_text = mark_resumptive_that([para_text], _skey)[0]
            para_text = mark_echo(mark_eth_plural(mark_compare_like(mark_did_chain(mark_suffer([para_text], _skey), _skey)), _skey))[0]
            para_text = mark_confound([para_text], _skey)[0]
        para_html = process_line(para_text, swap_list)
        # Apply allusion/quotation highlighting to paragraph layer too
        if quote_phrases:
            para_html = apply_phrase_highlights(para_html, quote_phrases, 'quote-bible')
        if allusion_phrases:
            para_html = apply_phrase_highlights(para_html, allusion_phrases, 'quote-allusion')
        if sources:
            para_html = f'<span data-source="{sources}">{para_html}</span>'

    # Helper to build parallel attributes for a line
    def _par_attrs(line_idx):
        if not parallel_map:
            return ''
        key = (verse['verse'], line_idx)
        if key in parallel_map:
            gid, lvl = parallel_map[key]
            return f' data-parallel-group="{gid}" data-parallel-level="{lvl}"'
        return ''

    div_class = 'verse has-kjv-diff' if has_diff else 'verse'
    gold_attr = ''
    if _skey and _skey in _gold_verses():
        div_class += ' hand-lined'
        gold_attr = f' data-gold="v{_gold_verses()[_skey]}" title="Lined by hand (gold study)"'
    parts = [f'<div class="{div_class}"{gold_attr}><span class="verse-num">{ref}</span>']

    # Paragraph span (base layer — visible by default)
    if para_html:
        parts.append(f'  <span class="line-para">{para_html}</span>')

    # Sense-line spans (hidden by default, shown when "Lines" is active)
    for idx, line in enumerate(processed):
        pa = _par_attrs(idx)
        cls = 'line verse-normal' if has_diff else 'line'
        parts.append(f'  <span class="{cls}"{pa}>{line}</span>')

    # KJV diff annotation (appears after sense-lines when diff layer is on)
    if has_diff:
        diff_html = render_kjv_diff(diff_data)
        parts.append(f'  <span class="line verse-diff">{diff_html}</span>')

    # Poetic / Hebrew Poetry layer (third text mode — hidden by default)
    # parry_lines is a v2 entry: {"v": N, "lines": [{label, text}], "types": [...]}
    #
    # Indent rules:
    #   If this verse belongs to a deep structure (one that goes beyond E),
    #   ALL uppercase labels in that structure are hidden. Only lowercase
    #   sub-structures (a-b, a-b-c) are shown within deep structures.
    #
    #   For non-deep structures:
    #   Uppercase A-E: indent = letter position (A=0, B=1, C=2, D=3, E=4)
    #   Lowercase a-z: indent = last_uppercase_indent + letter_pos + 1
    #   Unlabeled continuation lines: indent 0
    MAX_INDENT = 4  # E
    verse_num = verse.get('verse', 0)
    in_deep_structure = deep_structure_verses and verse_num in deep_structure_verses
    if parry_lines:
        plines = parry_lines.get('lines', [])
        ptypes = parry_lines.get('types', [])
        # Fix double-that in Parry lines
        parry_raw_texts = [pl.get('text', '') for pl in plines]
        parry_raw_texts = _fix_double_that(parry_raw_texts)
        # Also fix single-line Parry entries where the whole verse is one string
        parry_raw_texts = [
            re.sub(r'(it came to pass that\b[^,]+,)\s+that ', r'\1 ', t, flags=re.IGNORECASE)
            for t in parry_raw_texts
        ]
        last_upper_indent = 0
        parry_metadata = []   # (label_html, indent) per Parry line
        parry_texts = []      # processed HTML text per Parry line
        for pl_idx, pl in enumerate(plines):
            raw_label = pl.get('label', '')
            text = parry_raw_texts[pl_idx]

            if raw_label:
                base_char = raw_label.rstrip("'")[0] if raw_label.rstrip("'") else ''
                letter_pos = ord(base_char.upper()) - ord('A') if base_char.isalpha() else 0

                if base_char.isupper() and in_deep_structure:
                    # Verse belongs to a deep structure — hide ALL uppercase labels
                    label_html = '<span class="parry-label-spacer"></span>'
                    indent = 0
                elif base_char.isupper() and letter_pos > MAX_INDENT:
                    # Standalone deep label outside detected structure — hide
                    label_html = '<span class="parry-label-spacer"></span>'
                    indent = 0
                    last_upper_indent = MAX_INDENT
                elif base_char.isupper():
                    indent = letter_pos
                    last_upper_indent = indent
                    label_html = f'<span class="parry-label">{raw_label}</span>'
                else:
                    # Lowercase sub-structure: always shown
                    indent = min(last_upper_indent + letter_pos + 1, MAX_INDENT)
                    label_html = f'<span class="parry-label">{raw_label}</span>'
            else:
                label_html = '<span class="parry-label-spacer"></span>'
                indent = 0

            # Apply swap processing so the Aid layer works in Poetic mode
            processed_text = process_line(text, swap_list)
            # Apply allusion/quotation highlighting to Poetic layer too
            if quote_phrases:
                processed_text = apply_phrase_highlights(processed_text, quote_phrases, 'quote-bible')
            if allusion_phrases:
                processed_text = apply_phrase_highlights(processed_text, allusion_phrases, 'quote-allusion')
            parry_metadata.append((label_html, indent))
            parry_texts.append(processed_text)

        # Wrap each Parry line in its span
        for pl_idx, (processed_text, (label_html, indent)) in enumerate(zip(parry_texts, parry_metadata)):
            # Add data-source on the last Parry line for reference tooltip
            if sources and pl_idx == len(plines) - 1:
                processed_text = f'<span data-source="{sources}">{processed_text}</span>'
            parts.append(f'  <span class="line-parry parry-indent-{indent}">{label_html}{processed_text}</span>')
        # Type annotations (chiasmus, simple alternate, etc.) are no longer
        # rendered visibly — they are metadata only, not displayed to the reader.
    # No fallback branch. The old one emitted an unlabelled `.line-parry` copy of
    # every verse (6,604 elements, a duplicate of the entire text) as filler for
    # the Parry mode. That mode is retired (see load_parry_index), `.line-parry`
    # renders only under `body.show-parry`, and nothing can set that class — so
    # the copy was dead weight in every page. Removed 2026-08-07.

    parts.append('</div>')
    return '\n'.join(parts)

def build_parallel_map(bid, ch_num, ch_verses):
    """Build a map: (verse_num, line_index) -> (group_id, level) for parallel highlighting.

    Matches Parry's text fragments against the raw source lines using word-based scoring.
    Returns dict like {(3, 2): ('p1', 'A'), (3, 3): ('p1', 'B'), ...}

    Quality filters:
    - Skip structures with >10 Parry lines (too sprawling for our sense-line granularity)
    - Skip structures using levels deeper than C (D, E, F... too fine-grained)
    - Stop-words excluded from match scoring (common function words don't count)
    - Structures where <60% of lines match are dropped entirely (too noisy)
    - When multiple Parry lines match the same sense-line, uses the shallowest (A>B>C) level
    - Orphan labels (single label in a verse) are pruned
    - After pruning, skip if matched lines don't show both halves of the pattern (need A and B minimum)
    - First label in reading order must be A (not B, C, or prime variants)
    - No gap of >3 unlabeled lines between adjacent matches within a verse
    """
    structures = get_parallel_structures(bid, ch_num)
    if not structures:
        return {}

    MAX_LINES = 10       # structures larger than this are too sprawling
    MAX_DEPTH = 'C'      # don't display levels deeper than C (D, E, F are too fine-grained)
    MAX_GAP = 3          # max unlabeled lines between adjacent matches in same verse

    # Function words excluded from match scoring — too common to be distinctive
    STOP_WORDS = {
        'the', 'a', 'an', 'and', 'or', 'but', 'of', 'in', 'to', 'for',
        'is', 'it', 'that', 'which', 'with', 'he', 'his', 'him', 'she',
        'her', 'they', 'them', 'their', 'we', 'our', 'us', 'i', 'my',
        'me', 'ye', 'you', 'your', 'unto', 'by', 'as', 'on', 'at',
        'from', 'be', 'was', 'were', 'are', 'been', 'had', 'have', 'has',
        'did', 'do', 'not', 'no', 'this', 'these', 'those',
    }

    # Build a lookup: verse_num -> [(line_index, raw_text), ...]
    verse_lines = {}
    for v in ch_verses:
        vn = v['verse']
        verse_lines[vn] = [(i, line.strip().lower()) for i, line in enumerate(v['lines'])]

    result = {}
    for si, struct in enumerate(structures):
        # Pre-filter: skip structures that are too large or too deep
        if len(struct['lines']) > MAX_LINES:
            continue
        # Check max depth used in structure
        deepest = max((line['level'].rstrip("'") for line in struct['lines']), default='A')
        if deepest > MAX_DEPTH:
            continue

        group_id = f'p{ch_num}-{si}'
        # Track which sense-lines have been consumed within each verse for this structure,
        # so repeated text (e.g., "and he suffereth it" x3) matches sequentially
        consumed_per_verse = {}  # verse_num -> set of line indices already taken

        # First pass: match all lines and collect candidates
        struct_matches = {}  # key -> (group_id, level)
        total_lines = len(struct['lines'])
        matched_count = 0

        for pline in struct['lines']:
            verse_num = pline['verse']
            level = pline['level']
            frag = pline['text_fragment'].strip().lower()
            # Remove Parry markup artifacts
            frag = re.sub(r'^[a-k]\t', '', frag)

            if verse_num not in verse_lines:
                continue

            consumed = consumed_per_verse.setdefault(verse_num, set())

            # Extract first N significant words from fragment for matching
            # Filter out stop-words — they're too common to be useful for matching
            all_frag_words = re.findall(r'[a-z]+', frag)
            frag_content_words = [w for w in all_frag_words if w not in STOP_WORDS][:6]
            frag_first_word = all_frag_words[0] if all_frag_words else ''
            if not frag_content_words:
                continue

            # Find the best matching line NOT YET consumed
            best_match = -1
            best_score = 0

            for li, raw in verse_lines[verse_num]:
                if li in consumed:
                    continue  # Skip already-matched lines
                raw_words = re.findall(r'[a-z]+', raw)
                if not raw_words:
                    continue
                # Count how many content words from fragment appear in this line
                score = sum(1 for w in frag_content_words if w in raw_words)
                # Bonus for matching the first word (even if it's a stop-word)
                if frag_first_word and frag_first_word == raw_words[0]:
                    score += 2
                if score > best_score:
                    best_score = score
                    best_match = li

            # Require a strong match: at least 3 content-word hits, or 50% of content words
            if best_match >= 0 and best_score >= max(3, len(frag_content_words) * 0.5):
                consumed.add(best_match)
                matched_count += 1
                key = (verse_num, best_match)
                # When multiple Parry lines hit the same sense-line, keep the shallowest level
                if key in struct_matches:
                    existing_level = struct_matches[key][1]
                    # Shallowest = closest to 'A' (strip prime for comparison)
                    if level.rstrip("'") < existing_level.rstrip("'"):
                        struct_matches[key] = (group_id, level)
                else:
                    struct_matches[key] = (group_id, level)

        # Quality gate: drop structures where less than 60% of lines matched
        if total_lines > 0 and matched_count / total_lines < 0.6:
            continue

        # Contiguity gate: matched lines should form a coherent block, not scattered orphans.
        # For structures with matches across multiple verses, require at least 2 matched lines
        # in any verse that has matches (drop verses with only 1 orphan label).
        if len(struct_matches) >= 3:
            from collections import Counter
            verse_match_counts = Counter(k[0] for k in struct_matches)
            # Remove orphan matches (single label in a verse with no neighbors)
            orphan_keys = [k for k in struct_matches if verse_match_counts[k[0]] < 2]
            for k in orphan_keys:
                del struct_matches[k]

        # After pruning orphans, need at least 2 lines to be useful
        if len(struct_matches) < 2:
            continue

        # Pattern completeness: must have at least A and B levels to show a real parallel
        remaining_levels = set(v[1].rstrip("'") for v in struct_matches.values())
        if 'A' not in remaining_levels or 'B' not in remaining_levels:
            continue

        # Gap check: the remaining levels should be consecutive (A,B or A,B,C — no A,C skipping B)
        sorted_levels = sorted(remaining_levels)
        has_gaps = False
        for i in range(1, len(sorted_levels)):
            if ord(sorted_levels[i]) - ord(sorted_levels[i-1]) > 1:
                has_gaps = True
                break
        if has_gaps:
            continue

        # Reading-order check: first label must be A (not B, C, or prime variants).
        # Without this, readers see a "b" or "c'" label with no preceding "a" — confusing.
        sorted_keys = sorted(struct_matches.keys())
        first_level = struct_matches[sorted_keys[0]][1]
        if first_level.rstrip("'") != 'A':
            continue

        # Gap-within-verse check: adjacent matched lines shouldn't be >MAX_GAP lines apart.
        # Large gaps make the parallel structure visually unclear.
        from collections import defaultdict
        verse_indices = defaultdict(list)
        for (vn, li) in sorted_keys:
            verse_indices[vn].append(li)
        gap_ok = True
        for vn, indices in verse_indices.items():
            indices.sort()
            for i in range(1, len(indices)):
                if indices[i] - indices[i-1] > MAX_GAP + 1:  # +1 because gap of 3 means 3 lines between
                    gap_ok = False
                    break
            if not gap_ok:
                break
        if not gap_ok:
            continue

        # Level-adjacency check: within each verse, consecutive matched lines should
        # have labels within 1 level of each other (A→B ok, A→C confusing).
        # This catches cases like A, C, B, C where sense-line merging garbles the order.
        level_order_ok = True
        for vn, indices in verse_indices.items():
            verse_keys_sorted = sorted((li, struct_matches[(vn, li)][1]) for li in indices)
            for i in range(1, len(verse_keys_sorted)):
                prev_base = ord(verse_keys_sorted[i-1][1].rstrip("'"))
                curr_base = ord(verse_keys_sorted[i][1].rstrip("'"))
                if abs(curr_base - prev_base) > 1:
                    level_order_ok = False
                    break
            if not level_order_ok:
                break
        if not level_order_ok:
            continue

        # Merge into result — all-or-nothing to avoid orphaned labels.
        # If ANY key in this structure conflicts with an existing assignment,
        # skip the entire structure rather than leaving partial/orphaned entries.
        conflicts = [k for k in struct_matches if k in result]
        if not conflicts:
            result.update(struct_matches)
        else:
            # Check if the non-conflicting subset still has A and B
            remaining = {k: v for k, v in struct_matches.items() if k not in result}
            rem_levels = set(v[1].rstrip("'") for v in remaining.values())
            if 'A' in rem_levels and 'B' in rem_levels and len(remaining) >= 2:
                # Verify first-label and level-adjacency for the subset
                rem_sorted = sorted(remaining.keys())
                if remaining[rem_sorted[0]][1].rstrip("'") == 'A':
                    result.update(remaining)
            # Otherwise: skip entirely — the overlapping structure won

    return result


_LINE_INDEX_PATTERN = re.compile(
    r'<div class="(pericope-header(?:\s+[^"]*)?)"'
    r'|<span class="(line(?:\s+verse-normal)?)"'
)


def inject_line_indices(html):
    """Walk chapter HTML in document order and tag each pericope-header div
    and each .line / .line.verse-normal span with data-line-index="N",
    matching exactly the walk order in 5-machinery/scripts/generate_audio.py.

    These attributes are the single source of truth that audio-manifest
    `lineIndex` values map to. Skips .line.verse-diff (KJV-diff alternate),
    .line-para (prose mode), and .line-parry (poetry mode) — none of those
    receive audio.
    """
    counter = [0]

    def repl(m):
        idx = counter[0]
        counter[0] += 1
        if m.group(1) is not None:
            return f'<div data-line-index="{idx}" class="{m.group(1)}"'
        return f'<span data-line-index="{idx}" class="{m.group(2)}"'

    return _LINE_INDEX_PATTERN.sub(repl, html)


def gen_chapter(bid, ch_num, ch_verses, total_chapters, swap_list):
    p = [f'<div id="ch-{bid}-{ch_num}" class="chapter-content">']
    p.append(f'<div class="chapter-title">Chapter {ch_num}</div>')
    # Prev/Next nav at TOP
    p.append('<div class="chapter-nav">')
    if ch_num > 1:
        p.append(f'  <a href="#" onclick="showChapter(\'{bid}\', {ch_num-1}); return false;" class="chapter-nav-link">&larr; Ch {ch_num-1}</a>')
    else:
        p.append('  <span class="chapter-nav-disabled">&larr; Intro</span>')
    if ch_num < total_chapters:
        p.append(f'  <a href="#" onclick="showChapter(\'{bid}\', {ch_num+1}); return false;" class="chapter-nav-link">Ch {ch_num+1} &rarr;</a>')
    else:
        p.append('  <span class="chapter-nav-disabled">End</span>')
    p.append('</div>')

    # Build parallel structure map for this chapter
    par_map = build_parallel_map(bid, ch_num, ch_verses)

    # Build Parry per-verse map from v2 index (verse_num → entry with lines + types)
    parry_verse_map = get_parry_verses(bid, ch_num)
    deep_verset = find_deep_structure_verses(parry_verse_map)

    for v in ch_verses:
        # Check for pericope section header before this verse
        pericope_title = get_pericope(bid, v['chapter'], v['verse'])
        if pericope_title:
            p.append(format_pericope_header(pericope_title))
        p.append(gen_verse(v, swap_list, book_id=bid, parallel_map=par_map,
                           parry_lines=parry_verse_map.get(v['verse']),
                           deep_structure_verses=deep_verset))
        p.append('')
    p.append('</div>')
    return inject_line_indices('\n'.join(p))

def build_book(bid, source_file, swap_list):
    """Build a single book HTML fragment from a sense-line source file."""
    print(f"\nProcessing {bid} from {source_file}...")
    verses = parse_verses(source_file)
    chapters = {}
    for v in verses:
        chapters.setdefault(v['chapter'], []).append(v)
    total = max(chapters.keys())
    print(f"  {len(verses)} verses, {total} chapters")

    # Generate book content div
    p = [f'<div id="book-{bid}" class="book-content">']
    for ch in range(1, total + 1):
        if ch in chapters:
            p.append(gen_chapter(bid, ch, chapters[ch], total, swap_list))
            p.append('')
    p.append(f'</div>')

    content = '\n'.join(p)

    # Stats
    sc = content.count('<span class="swap"')
    nest = len(re.findall(r'<span class="swap"[^>]*>[^<]*<span class="swap"', content))
    print(f"  Swaps: {sc}, Nested: {nest}")
    if nest > 0:
        print(f"  *** WARNING: {nest} NESTED SWAPS DETECTED ***", file=sys.stderr)

    return content, len(verses), total, sc, nest

# ============================================================================
# MAIN
# ============================================================================

def main():
    args = sys.argv[1:]

    if not args:
        print(__doc__)
        sys.exit(1)

    # Determine output directory
    out_dir = 'books'
    if '--out' in args:
        idx = args.index('--out')
        out_dir = args[idx + 1]
        args = args[:idx] + args[idx+2:]

    os.makedirs(out_dir, exist_ok=True)
    swap_list = build_swap_list()
    load_intertext()

    if args[0] == '--all':
        # Read booklist.txt for all book/file pairs
        listfile = args[1] if len(args) > 1 else 'booklist.txt'
        if not os.path.exists(listfile):
            print(f"ERROR: {listfile} not found. Create it with lines like:")
            print(f"  2nephi 02-2_nephi-stan-v1.txt")
            print(f"  jacob 03-jacob-2020-sb.txt")
            sys.exit(1)
        books = []
        with open(listfile) as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith('#'): continue
                parts = line.split(None, 1)
                if len(parts) == 2:
                    books.append((parts[0], parts[1]))
        print(f"Building {len(books)} books from {listfile}...")
    else:
        # Single book mode: build_book.py BOOK_ID source.txt
        if len(args) < 2:
            print("Usage: python3 build_book.py BOOK_ID source.txt [--out books/]")
            sys.exit(1)
        books = [(args[0], args[1])]

    total_verses = 0
    total_swaps = 0
    results = []
    _calibrate_eth_plural([Path(sf).read_text(encoding='utf-8') for _, sf in books])
    _calibrate_echo()

    for bid, source_file in books:
        content, verses, chapters, swaps, nested = build_book(bid, source_file, swap_list)
        outpath = os.path.join(out_dir, f'{bid}.html')
        with open(outpath, 'w', encoding='utf-8') as f:
            f.write(content + '\n')
        print(f"  → {outpath} ({os.path.getsize(outpath):,} bytes)")
        total_verses += verses
        total_swaps += swaps
        results.append((bid, verses, chapters, swaps, nested))

    # Summary
    print(f"\n{'='*50}")
    print(f"{'BOOK':<20} {'VERSES':>7} {'CHAPTERS':>9} {'SWAPS':>7} {'NESTED':>7}")
    print(f"{'-'*50}")
    for bid, verses, chapters, swaps, nested in results:
        flag = ' ***' if nested > 0 else ''
        print(f"{bid:<20} {verses:>7} {chapters:>9} {swaps:>7} {nested:>7}{flag}")
    print(f"{'-'*50}")
    print(f"{'TOTAL':<20} {total_verses:>7} {'':>9} {total_swaps:>7}")
    print(f"\nOutput directory: {out_dir}/")

if __name__ == '__main__':
    main()
