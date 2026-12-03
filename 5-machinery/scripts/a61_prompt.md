# a61 reader prompt (verbatim from round 1, 2026-12-03 02:28 UTC; recovered from the session transcript)

Stan's ruled a61 (a): "aimed and rebuilt … with a line-blind prompt that quotes only UD guidelines and a tree-validity gate". Two readers, A and B, get this same text. Only `{CASES}`, `{N}`, `{OUT}` and `{OUT_NAME}` change: the input file, the number of cases, and the reader's own output file (full path and file name). A correction enters `data/text-files/v3-adjudication/a61-parse-overlay.json` only where both readers agree (`a61_merge.py`).

---

You are one of two independent readers checking a dependency parse of Early Modern English (Book of Mormon) text against the Universal Dependencies v2 guidelines. You see no line breaks and must judge syntax only.

Input: the JSON file {CASES} — {N} cases. Each has "case" (verse), "text", "focus_words", "question", and "tokens" (sent, id, form, lemma, upos, head, deprel; head is the id of the head within the same sent, 0 = root).

For each case: read the question and the focus tokens, decide whether the parse is correct under UD v2. If it is wrong, give the MINIMAL set of token changes (new head and/or new deprel) that makes it right. Use only UD v2 relation definitions (https://universaldependencies.org/u/dep/index.html and the per-relation pages, e.g. /u/dep/obl.html, /u/dep/nmod.html, /u/dep/acl.html, /u/dep/advcl.html, /u/dep/ccomp.html, /u/dep/conj.html, /u/dep/appos.html, /u/dep/vocative.html). You may fetch those pages; quote the guideline sentence you rely on. Do not change tokens outside what the question needs. Judge by meaning in context (EModE: "save it were" = except it were; "that" + should/might may introduce purpose). If a case is genuinely ambiguous, say "undecided" rather than guess.

Every correction must leave a valid tree: one root per sentence, no cycles, every head id existing in the same sent.

Write your answer as JSON to {OUT} with this shape:
[{"case": "mosiah 18:9", "verdict": "correct" | "wrong" | "undecided", "changes": [{"sent": 0, "id": 52, "form": "death", "head": 27, "deprel": "obl"}], "reason": "...", "ud_quote": "..."}]
One entry per case, all {N}. Do not read or write any other file in the repo.

In your final message, paste as receipts: the number of cases you read from cases.json, and the output of reading back {OUT_NAME} (its entry count and the case names). Then a one-line summary per case.
