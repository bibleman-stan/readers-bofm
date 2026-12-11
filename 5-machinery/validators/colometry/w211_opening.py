"""The layout atu-nlp-wiki w211 rules (framework FW-W211; 2026-12-10), shared by the four frame checks that must not
flag it: an opening "when", "after" or "if" clause of six syllables or more, outside "it came to pass that", takes a
break before its main clause. The ruling is applied by 5-machinery/scripts/w211.py; this module only recognises it.

No dictionary: syllables are counted by spelling, so the answer is the same under every interpreter the checks run in."""
import re

LEAD = {"and", "now", "yea", "behold", "but", "for", "wherefore", "therefore", "o", "then", "again", "nevertheless",
        "so", "even", "also", "lo"}
OPEN = {"when", "after", "if"}


def syllables(text: str) -> int:
    total = 0
    for w in re.findall(r"[a-z]+", text.lower()):
        n = len(re.findall(r"[aeiouy]+", w))
        if w.endswith("e") and not w.endswith(("le", "ee", "ye")) and n > 1:
            n -= 1
        if w.endswith("ed") and not w.endswith(("ted", "ded")) and n > 1:
            n -= 1
        if re.match(r"(where|there|here)[a-z]", w):
            n -= 1
        total += max(n, 1)
    return total


def _starts_sentence(previous: str | None) -> bool:
    """the clause starts its sentence: the line above is nothing, a verse number, or a finished sentence"""
    p = (previous or "").strip()
    return not p or bool(re.fullmatch(r"\d+:\d+", p)) or p.rstrip("\"')").endswith((".", "?", "!", ":", ";", "--"))


def ruled_opening(clause: str, previous: str | None) -> bool:
    """clause: the opening clause's text (its lines joined); previous: the line above its first line"""
    words = re.findall(r"[A-Za-z']+", clause)
    n = 0
    while n < len(words) and words[n].lower() in LEAD:
        n += 1
    if n >= len(words) or words[n].lower() not in OPEN:
        return False
    return syllables(" ".join(words[n:])) >= 6 and _starts_sentence(previous)


def ruled_at(lines: list, i: int, clause: str | None = None) -> bool:
    """lines[i] (0-based) is the clause's first line"""
    if not 0 <= i < len(lines):
        return False
    return ruled_opening(clause if clause is not None else lines[i], lines[i - 1] if i else None)


assert ruled_opening("And after the angel had spoken unto us,", "he departed."), "calibration must-find: 1 Ne 3:31"
assert ruled_opening("And now, if ye believe all these things", "3:10"), "calibration must-find: a verse's first line"
for _c, _p, _why in (
        ("And if so,", "3:1", "a short clause"),
        ("And it came to pass that when the angel had spoken unto us,", "3:1", "inside 'it came to pass that'"),
        ("And because of their iniquity and their abominations,", "3:1", "not when / after / if"),
        ("And when the angel had spoken unto us,", "and they went forth,", "the clause does not start its sentence")):
    assert not ruled_opening(_c, _p), f"calibration must-not: {_why}"
