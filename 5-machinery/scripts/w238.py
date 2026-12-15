"""atu-nlp-wiki w238 (framework FW-DENIED): no break before a trailing "because" or purpose clause that is itself what
the sentence denies ("not ... because X, but because Y"). A step after the holds; --apply-folder joins only the gated verses.

    python 5-machinery/scripts/w238.py <out.md>     lists the published breaks the ruling would close

MARKED (a candidate to join): a line opens with "because" / "that", the line or lines before it in the same sentence
have "not" / "no" / "never", and the sentence goes on with "but because" / "but that" (or "just because" opens it).
UNMARKED (listed apart, a judgment): "not" before the "because" line with no "but because" after it."""
import glob, json, re, sys
from pathlib import Path
from publish_steps import literal_hit, take_protected_out   # C4's skip writer (step provenance, group 3)

REPO = Path(__file__).resolve().parents[2]
REF = re.compile(r"^\d+:\d+$")
OPEN = re.compile(r"^\W*(and |or |nor )?(just )?(because|that)\b", re.I)
NEG = re.compile(r"\b(not|no|never|neither|cannot)\b", re.I)
BUT = re.compile(r"\bbut\b[^.?!]{0,40}?\b(because|that)\b", re.I)
END = re.compile(r"[.?!][\"')]*$")


def classify(lines, i):
    """lines[i] opens a clause after a break. Returns 'marked', 'unmarked' or None"""
    m = OPEN.match(lines[i])
    if not m or i == 0 or END.search(lines[i - 1].rstrip()):
        return None
    purpose = m.group(3).lower() == "that"
    j = i - 1
    while j > 0 and not END.search(lines[j - 1].rstrip()) and i - j < 3:
        j -= 1
    before = " ".join(lines[j:i])
    if not NEG.search(lines[i - 1]):
        return None
    k, after = i, lines[i]
    while k + 1 < len(lines) and not END.search(lines[k].rstrip()) and k - i < 3:
        k += 1
        after += " " + lines[k]
    if BUT.search(after) or (m.group(2) and NEG.search(before)):
        return "marked"
    return None if purpose else "unmarked"


_T = ["we do not say these things", "because we are angry,", "but because we love you."]
assert classify(_T, 1) == "marked", "calibration must-find"
assert classify(["he did not go,", "because he was sick."], 1) == "unmarked", "calibration: no 'but because'"
assert classify(["he went,", "because he was able."], 1) is None, "calibration must-not: nothing denied"
assert classify(["he did not go.", "Because of this they wept."], 1) is None, "calibration must-not: a new sentence"


# the gate's verses (atu-method gates sec. 84): which clause is denied is a judgment, so each is named, by how its
# line opens. Alma 14:15 was judged to stay broken.
GATED = {"alma 60:13": "because they are slain", "mormon 9:31": "because of his imperfection",
         "2nephi 24:29": "because the rod"}


def apply_folder(folder):
    """Join the gated verses. A gated verse whose clause already comes in joined (the engine's SEAM_DENIED_LIST reaches
    2 Ne 24:29; Mormon 9:31's line comes out of the engine as gated) is left alone and named as upstream, so the ruling
    runs in one place per verse; the step reads no engine switch and the engine reads no verse list (atu-method
    2026-12-13: "one ruling runs in two places")"""
    sys.path.insert(0, str(REPO / "5-machinery/scripts"))
    from w218 import _verses
    done, upstream = [], []
    for f in sorted(Path(folder).glob("*.txt")):
        book = f.stem.split("-2020")[0].split("-", 1)[1].replace("_", "")
        L, nl, spans = _verses(f)
        for cv, i, e in reversed(spans):
            key = f"{book} {cv}"
            phrase = literal_hit("GATED", key, GATED)    # C4: the list sets the step's verdict for the verse
            if phrase is None:
                continue
            assert phrase in " ".join(L[i:e]).lower(), key
            hit_ = False
            for n in range(e - 1, i, -1):
                if L[n].lower().startswith(phrase):
                    L[n - 1:n + 1] = [L[n - 1].rstrip() + " " + L[n].lstrip()]
                    done.append(key)
                    hit_ = True
            if not hit_:
                upstream.append(key)
        f.write_bytes(nl.join(L).encode("utf-8"))
    return sorted(done), sorted(set(upstream))


def main(out_path):
    pins = set(json.loads((REPO / "data/text-files/v4-editorial/final-pins.json").read_text(encoding="utf-8"))["pins"])
    verses = []
    for f in sorted(glob.glob(str(REPO / "data/text-files/v5-pregold/*.txt"))):
        book = Path(f).stem.split("-2020")[0].split("-", 1)[1].replace("_", "")
        for line in Path(f).read_text(encoding="utf-8").splitlines():
            if REF.match(line.strip()):
                verses.append((f"{book} {line.strip()}", []))
            elif line.strip() and verses:
                verses[-1][1].append(line.strip())
    got = {"marked": [], "unmarked": []}
    for key, ls in verses:
        for i in range(len(ls)):
            c = classify(ls, i)
            if c:
                got[c].append((key, key in pins, ls[max(0, i - 1):i + 2], ls))
    M = ["# No break before a denied because / purpose clause (w238; review only)", "",
         f"- Marked (would join): **{len(got['marked'])}**. Unmarked, a judgment: {len(got['unmarked'])}.", ""]
    for name in ("marked", "unmarked"):
        M += [f"## {name.title()}", ""]
        for key, pinned, _near, ls in got[name]:
            M += [f"**{key}**" + (" (pinned: stays)" if pinned else ""), ""] + [f"> {x}  " for x in ls] + [""]
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    Path(out_path).write_text("\n".join(M) + "\n", encoding="utf-8")
    print("marked", len(got["marked"]), "| unmarked", len(got["unmarked"]))
    for key, pinned, near, _ls in got["marked"]:
        print(("[pinned] " if pinned else "") + f"{key}: " + " / ".join(near))


if __name__ == "__main__":
    take_protected_out()   # C4: takes '--protected-out <path>' off sys.argv before anything reads it
    if sys.argv[1] == "--apply-folder":
        done_, up_ = apply_folder(sys.argv[2])
        print(f"denied because clause joined: {len(done_)} verses ({', '.join(done_)}); already joined upstream: "
              f"{', '.join(up_) or 'none'}")
    else:
        main(sys.argv[1])
