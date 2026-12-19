# Hand-pins — `overrides.json`

A **hand-pin** fixes the line breaks of one verse by hand, overriding what the rules
produce. `bofm_generate.py` uses a pin instead of the rules' output whenever one exists
for the verse (`_apply_override`), provided the pinned lines contain exactly the verse's
words — a pin may move line breaks, never change a word.

## The rule for pins (decision a13, 2026-11-30)

**A pin is a flag, not a silent fix.** Every pin must record three things:

1. **what the rules give** for this verse,
2. **what we want** instead,
3. **why** — and which of these it is:
   - **evidence that a rule is missing or wrong** → it also goes into
     [`bofm-pending-decisions.md`](../../../bofm-pending-decisions.md) as a rule proposal, and the
     pin is dropped once the rule is in the code; or
   - **a genuine one-off judgment** (usually a garbled parse the rules cannot read) →
     the pin stays, with its reason written down.

A pin with no reason is not allowed. Remember that a pin freezes **the whole verse**,
not just the line it was made for — check every line of the verse against the rules
before pinning it.

## Status

The existing pins predate this rule: every one is a bare list of lines with no reason.
They are being sorted once (decision a13, part 2) into *drop* · *drop once an approved
rule is in code* · *fix* · *keep and write the reason*. The sort report is in
[`2-evidence/`](../../../2-evidence/). The file format and the loader change after the
sort, so the reasons have somewhere to live.

`cross-verse-merges.json` (verses joined across a verse boundary) is a separate layer and
is not covered by this sort.
