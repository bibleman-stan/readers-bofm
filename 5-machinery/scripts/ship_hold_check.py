"""Pre-ship hold check (atu-method 2026-12-18, wiki grounding audit; ledger on_wiki_audit_pass).
No NEW ship may move Alma 47:2, Alma 7:16 or any "whosoever ... the same" site until Stan rules w349 (re-ruling w241)
and w350 (re-ruling w329 (c2)). Run on every ship's mover list before its real publish is committed.

usage: py -3 ship_hold_check.py <repo> <movers.txt>
  movers.txt: one "book c:v" per line (changed_vs_head's OUTSIDE keys, e.g. "alma 47:2", "3nephi 12:40").
Exit 1 and prints each held mover if any mover is held; exit 0 otherwise. Calibrated in-script: a planted named verse
and a planted whosoever-site verse must be caught, a plain verse must not."""
import re, sys
from pathlib import Path

# alma 34:13 added 2026-12-18 (wiki class re-audit, atu-nlp-wiki 89932ff): a corrective "or" with a delayed shared word,
# w349 with alma 47:2. alma 43:10 added the same day: a whosoever fronted object with no "the same" (w350), which WHOSO misses.
# mosiah 9:2 and 17:4 added 2026-12-18 (atu-method): w348 is open with Stan, and under (a) these two would move.
NAMED = {"alma 47:2", "alma 7:16", "alma 34:13", "alma 43:10", "mosiah 9:2", "mosiah 17:4"}
WHOSO = re.compile(r"\bwhosoever\b.*\bthe same\b", re.I | re.S)
VERSE = re.compile(r"^(\d+):(\d+)\s*$")


def verse_texts(repo):
    """book c:v -> verse text, from v5-pregold (the same words as the site). Book keys as changed_vs_head writes them."""
    out = {}
    for f in sorted((Path(repo) / "data/text-files/v5-pregold").glob("*-sb-v5.txt")):
        book = re.sub(r"^\d+-", "", f.name.split("-2020-")[0]).replace("_", "")
        cur, buf = None, []
        for ln in f.read_text(encoding="utf-8").splitlines():
            s = ln.strip()
            if not s or s.startswith("#"):
                continue
            m = VERSE.match(s)
            if m:
                if cur:
                    out[cur] = " ".join(buf)
                cur, buf = f"{book} {m.group(1)}:{m.group(2)}", []
            elif cur:
                buf.append(s)
        if cur:
            out[cur] = " ".join(buf)
    return out


def held(key, texts):
    k = key.replace("words-of-mormon", "wordsofmormon")
    if k in NAMED:
        return "named (a pending ruling: w348 / w349 / w350)"
    if WHOSO.search(texts.get(k, "")):
        return "a whosoever ... the same site (w350 pending)"
    return None


def calibrate(texts):
    assert texts, "no verses read"
    assert all(held(k, texts) for k in NAMED), "must catch every named verse"
    site = next((k for k, t in texts.items() if WHOSO.search(t)), None)
    assert site and held(site, texts), "must catch a whosoever ... the same site (none found: the parse of v5 is broken)"
    plain = next(k for k, t in texts.items() if k not in NAMED and not WHOSO.search(t))
    assert held(plain, texts) is None, "must not catch a plain verse"
    return sum(1 for t in texts.values() if WHOSO.search(t))


def main():
    repo, movers = sys.argv[1], sys.argv[2]
    texts = verse_texts(repo)
    n_sites = calibrate(texts)
    keys = [l.strip() for l in Path(movers).read_text(encoding="utf-8").splitlines() if l.strip()]
    hits = [(k, why) for k in keys if (why := held(k, texts))]
    print(f"ship hold check: {len(keys)} movers; {len(texts)} verses read; whosoever ... the same sites {n_sites}; "
          f"calibration passed; held movers {len(hits)}")
    for k, why in hits:
        print(f"  HELD {k}: {why} - stop and send to atu-method")
    return 1 if hits else 0


if __name__ == "__main__":
    sys.exit(main())
