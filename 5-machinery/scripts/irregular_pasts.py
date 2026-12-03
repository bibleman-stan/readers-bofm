"""English irregular past and past-participle forms -> base (a closed grammatical class, Quirk et al.
1985 §3.12-3.19, with the EModE forms the Book of Mormon uses: spake, sware, brake, bare, drave,
clave). Used to repair verbs the parse lemmatizes as themselves ("slew" -> lemma "slew", Alma 62:36;
atu-method m101 rev 3: "a parse fix, not a rule fix").

Forms that are ALSO a base verb are left out, because form == lemma is then correct as often as not:
found (to found), lay (to lay), bore (to bore), wound (to wound), ground (to ground), saw (to saw),
felt is kept (no base "felt" in the corpus). Only VERB tokens are repaired.

    from irregular_pasts import repair_lemmas; repair_lemmas(sentence_tokens)
"""
PAST_TO_BASE = {
    "slew": "slay", "slain": "slay", "swore": "swear", "sware": "swear", "sworn": "swear",
    "rent": "rend", "smote": "smite", "smitten": "smite", "spake": "speak", "spoke": "speak",
    "spoken": "speak", "came": "come", "went": "go", "gone": "go", "took": "take", "taken": "take",
    "gave": "give", "given": "give", "began": "begin", "begun": "begin", "wrote": "write",
    "written": "write", "rose": "rise", "risen": "rise", "fell": "fall", "fallen": "fall",
    "bare": "bear", "borne": "bear", "born": "bear", "brake": "break", "broke": "break",
    "broken": "break", "drave": "drive", "drove": "drive", "driven": "drive", "sat": "sit",
    "stood": "stand", "clave": "cleave", "cleft": "cleave", "hid": "hide", "hidden": "hide",
    "led": "lead", "fled": "flee", "sent": "send", "spent": "spend", "built": "build",
    "kept": "keep", "slept": "sleep", "wept": "weep", "knew": "know", "known": "know",
    "grew": "grow", "grown": "grow", "threw": "throw", "thrown": "throw", "drew": "draw",
    "drawn": "draw", "flew": "fly", "bound": "bind", "fought": "fight", "brought": "bring",
    "thought": "think", "sought": "seek", "taught": "teach", "caught": "catch", "bought": "buy",
    "sold": "sell", "told": "tell", "held": "hold", "left": "leave", "lost": "lose",
    "made": "make", "met": "meet", "said": "say", "saith": "say", "heard": "hear", "ate": "eat",
    "eaten": "eat", "did": "do", "done": "do", "had": "have", "hath": "have", "was": "be",
    "were": "be", "been": "be", "wast": "be", "wert": "be", "beheld": "behold", "forgot": "forget",
    "forgotten": "forget", "forsook": "forsake", "forsaken": "forsake", "overcame": "overcome",
    "understood": "understand", "withstood": "withstand", "arose": "arise", "arisen": "arise",
    "awoke": "awake", "chose": "choose", "chosen": "choose", "froze": "freeze", "shook": "shake",
    "shaken": "shake", "stole": "steal", "stolen": "steal", "strove": "strive", "striven": "strive",
    "swam": "swim", "tore": "tear", "torn": "tear", "wore": "wear", "worn": "wear", "won": "win",
    "wrought": "work", "dwelt": "dwell", "felt": "feel", "fed": "feed", "bled": "bleed",
    "bred": "breed", "crept": "creep", "dealt": "deal", "dreamt": "dream", "knelt": "kneel",
    "meant": "mean", "slid": "slide", "spat": "spit", "sped": "speed", "spun": "spin",
    "stuck": "stick", "stung": "sting", "struck": "strike", "stricken": "strike", "swept": "sweep",
    "wove": "weave", "woven": "weave", "wrung": "wring", "begat": "beget", "begotten": "beget",
    "sang": "sing", "sung": "sing", "sank": "sink", "sunk": "sink", "drank": "drink",
    "drunk": "drink", "rang": "ring", "rung": "ring", "sprang": "spring", "sprung": "spring",
    "shone": "shine", "shot": "shoot", "fought": "fight", "laid": "lay", "paid": "pay",
    "lain": "lie", "ran": "run", "seen": "see",
}


def repair_lemmas(sent):
    """Set the base lemma on VERB / AUX tokens the parse left as their own past form. Returns the count."""
    n = 0
    for t in sent:
        f = (t.form or "").lower()
        if t.upos in ("VERB", "AUX") and f in PAST_TO_BASE and (t.lemma or "").lower() == f:
            t.lemma = PAST_TO_BASE[f]; n += 1
    return n
