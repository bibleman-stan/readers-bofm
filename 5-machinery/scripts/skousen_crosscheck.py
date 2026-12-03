"""Cross-check our derived Skousen lineation (data/text-files/v1-skousen-breaks/, local) against atu-nlp-wiki's
extractor, which reads raw/Skousen-2009-full.pdf directly (sk.tsv: page, label, printed line). Aligned by TEXT,
not by label (the extractor's labels slip around Enos / Jarom / Omni): both become word streams with a
"line ends after this word" flag, walked in step, resyncing past small text differences (restorations,
spelling). Reports break agreement book-wide and the verses where the two disagree; with --settle, also
the 42 dash sites fix_skousen_dash.py left unresolved. Counts and verse names only (third-party data).

    python 5-machinery/scripts/skousen_crosscheck.py <sk.tsv>
"""
import sys, re
from collections import Counter
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SKD = REPO / "data/text-files/v1-skousen-breaks"
words = lambda s: re.findall(r"[a-z0-9']+", s.lower().replace("--", " "))


def ext_stream(tsv):
    out = []                                   # [(word, break_after)]
    for ln in Path(tsv).read_text(encoding="utf-8").splitlines():
        parts = ln.split("\t")
        if len(parts) < 3:
            continue
        ws = words(re.sub(r"^\s*\d+\s+", "", parts[2]))
        for k, w in enumerate(ws):
            out.append((w, k == len(ws) - 1))
    return out


def ours_stream():
    out = []                                   # [(word, break_after, ref, file, line index)]
    for f in sorted(SKD.glob("*.txt")):
        book = f.name.split("-", 2)[1]
        cur = None
        for li, ln in enumerate(f.read_text(encoding="utf-8").splitlines()):
            s = ln.strip()
            if re.fullmatch(r"\d+:\d+", s):
                cur = s; continue
            ws = words(s)
            for k, w in enumerate(ws):
                out.append((w, k == len(ws) - 1, f"{book} {cur}", f, li))
    return out


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    E, O = ext_stream(sys.argv[1]), ours_stream()
    # start: the first of our words located in the extractor stream (skips its front matter)
    i = next(k for k in range(len(E) - 5) if [e[0] for e in E[k:k + 6]] == [o[0] for o in O[:6]])
    j = 0
    agree, dis, unmatched = Counter(), Counter(), 0
    pair = {}
    bad_verses = Counter()
    while i < len(E) and j < len(O):
        if E[i][0] == O[j][0]:
            eb, ob = E[i][1], O[j][1]
            pair[j] = i
            if eb == ob:
                agree["break" if eb else "no break"] += 1
            else:
                dis["ours only" if ob else "extractor only"] += 1
                bad_verses[O[j][2]] += 1
            i += 1; j += 1
            continue
        # resync: the nearest point where 4 words match again, within a window
        best = None
        for di in range(0, 40):
            for dj in range(0, 40):
                if (di or dj) and i + di + 4 <= len(E) and j + dj + 4 <= len(O) and \
                        [e[0] for e in E[i + di:i + di + 4]] == [o[0] for o in O[j + dj:j + dj + 4]]:
                    if best is None or di + dj < best[0] + best[1]:
                        best = (di, dj)
            if best and best[0] + best[1] <= di:
                break
        if best is None:
            i += 1; j += 1; unmatched += 1
            continue
        unmatched += max(best)
        i += best[0]; j += best[1]
    tot_b = agree["break"] + dis["ours only"] + dis["extractor only"]
    print(f"aligned words: {sum(agree.values()) + sum(dis.values())}; skipped in resync: {unmatched}")
    print(f"line breaks - both: {agree['break']}; ours only: {dis['ours only']}; extractor only: {dis['extractor only']}")
    print(f"break agreement: {100 * agree['break'] / max(1, tot_b):.1f}%")
    print(f"verses with a disagreeing break: {len(bad_verses)}")
    print("most affected:", ", ".join(f"{v} ({n})" for v, n in bad_verses.most_common(15)))
    if "--settle" in sys.argv:
        # a derived line ending in a dash-glued token "a--b" where the extractor breaks after "a", not "b":
        # move "b" to the next line (the printed break), as fix_skousen_dash.py does from adjacent lines
        edits = {}
        for j in range(1, len(O)):
            w, ob, ref, f, li = O[j]
            if not ob or j not in pair or (j - 1) not in pair:
                continue
            if E[pair[j - 1]][1] and not E[pair[j]][1]:
                edits.setdefault(f, []).append((li, ref))
        settled = []
        for f, items in edits.items():
            L = f.read_text(encoding="utf-8").splitlines()
            for li, ref in items:
                m = re.search(r"(\S+)--([A-Za-z][\w']*)([,;:.!?]*)$", L[li].strip())
                if not m or li + 1 >= len(L) or not L[li + 1].strip() or re.fullmatch(r"\d+:\d+", L[li + 1].strip()):
                    continue
                head = L[li].rstrip()
                L[li] = head[: len(head) - len(m.group(2) + m.group(3))].rstrip()
                L[li + 1] = m.group(2) + m.group(3) + " " + L[li + 1].strip()
                settled.append(ref)
            f.write_text("\n".join(L) + "\n", encoding="utf-8")
        print(f"settled from the extractor: {len(settled)} dash sites:", ", ".join(settled[:30]))


if __name__ == "__main__":
    main()
