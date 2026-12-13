"""Where each override came from (atu-method, 2026-12-03, on the override classification): for every key in
data/text-files/v4-editorial/overrides.json, the commit that introduced it and the commit that set its current
lines, walked through the history of both homes the layer has had (data/text-files/v2-adjudicated/overrides.json,
then data/text-files/v4-editorial/overrides.json; d56df92 moved it). This is `git log -S"<key>"` done exactly:
every commit touching either file is loaded, and a key's first appearance (and the last change to its value) is
recorded, so a key mentioned elsewhere in the file cannot match by accident.

Each override is sorted by the commit that SET ITS CURRENT LINES, read from the whole commit message:
  gold        - set by a Stan-gold deploy (his yardstick marks, retired by a43: evidence like batch, atu-method
                2026-12-03 - "my vote is we need to dump the current 'gold' and use our other criteria");
  stan        - Stan's hand-set lines for THIS verse: a "Stan adjustments" deploy, or a passage of the
                message (a sentence or bullet) that names both Stan and this verse (his hand edits, a Stan-
                flagged or Stan-adjudicated verse);
  stan-rule   - a ruling of Stan's applied by class (the message quotes "Stan:" with an a-ID class
                application): the lines come from a ratified rule, not from his marks for the verse;
  batch       - every other layout: agent / LLM adjudication, sprays, pilots, book audits, survivors;
  unknown     - no message could be read.
Lines are compared by words and break positions only, so a spacing or dash-rendering fix (05a6dda) does not
reset the commit.
Calibration (m23): Jacob 3:5 must come out introduced by batch a73b5fe (atu-method's own trace) and last set by
13ef17e (a53 class 3, a pin join turned into a break by the method's tests); Alma 32:28 must come out
introduced as gold (e8ce4ad, "deploy Stan-gold Alma 32") and set by a later commit (3cede43, a Rule-5 merge);
Alma 12:15 must come out stan (Stan's hand edit, 365fd33 / 7041a6d); a verse the a13 agent corrections replaced
(6ce127c, whose message names Stan's verses only to EXCLUDE them) must come out batch.

    python 5-machinery/scripts/override_provenance.py [--table]
"""
import sys, json, re, subprocess
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
PATHS = ["data/text-files/v2-adjudicated/overrides.json", "data/text-files/v4-editorial/overrides.json"]
BATCH = re.compile(r"batch|spray|pilot|survivor|sweep|class\b|book-audit|residual|deploy \d+", re.I)


def git(*a):
    return subprocess.run(["git", *a], cwd=REPO, capture_output=True, text=True, encoding="utf-8").stdout


def norm(k):
    book, cv = k.rsplit(" ", 1)
    return re.sub(r"[^a-z0-9]", "", book.lower()) + " " + cv


def layout(v):
    """words and break positions only (spacing / dash rendering ignored)"""
    if isinstance(v, dict):
        v = v.get("lines", v)
    if not isinstance(v, list):
        return json.dumps(v, sort_keys=True)
    al = lambda x: re.sub(r"[^a-z0-9]", "", str(x).lower())
    return "|".join(al(x) for x in v)


def load(commit, path):
    raw = git("show", f"{commit}:{path}")
    try:
        d = json.loads(raw)
    except Exception:
        return None
    if isinstance(d, dict) and "overrides" in d and isinstance(d["overrides"], dict):
        d = d["overrides"]
    return {norm(k): layout(v) for k, v in d.items() if isinstance(k, str) and " " in k}


BOOKS = r"(1 ?Ne(?:phi)?|2 ?Ne(?:phi)?|3 ?Ne(?:phi)?|4 ?Ne(?:phi)?|Jacob|Enos|Jarom|Omni|Words of Mormon|WoM|Mosiah|Alma|Hel(?:aman)?|Mormon|Morm|Ether|Moro(?:ni)?)"
FULL = {"1ne": "1nephi", "2ne": "2nephi", "3ne": "3nephi", "4ne": "4nephi", "hel": "helaman", "morm": "mormon",
        "moro": "moroni", "wom": "words-of-mormon", "wordsofmormon": "words-of-mormon"}   # the engine's key


def refs(text):
    """verse keys named in a passage: 'Mosiah 2:21, 18:8-10; Alma 12:15' -> mosiah 2:21, 18:8, 18:9, 18:10, alma 12:15"""
    out, book = set(), None
    for m in re.finditer(BOOKS + r"|(\d+):(\d+)(?:-(\d+))?", text, re.I):
        if m.group(1):
            b = re.sub(r"[^a-z0-9]", "", m.group(1).lower()); book = FULL.get(b, b)
        elif book:
            c, v1, v2 = int(m.group(2)), int(m.group(3)), int(m.group(4) or m.group(3))
            for v in range(v1, min(v2, v1 + 40) + 1):
                out.add(f"{book} {c}:{v}")
    return out


BODY = {}


def body(h):
    if h not in BODY:
        BODY[h] = git("log", "-1", "--format=%B", h)
    return BODY[h]


def bucket(h, key):
    b = body(h)
    if not b:
        return "unknown"
    subject = b.split(chr(10), 1)[0]
    if re.search(r"Stan-gold", subject):
        return "gold"
    if re.search(r"Stan adjustments", subject):
        return "stan"
    # a commit about this verse alone whose body says Stan flagged / adjudicated it (c970324, Alma 37:4)
    if refs(subject) == {key} and re.search(r"Stan[- ](?:flagged|adjudicated)", b):
        return "stan"
    # a sentence or bullet naming both Stan and this verse; a sentence that names Stan's verses to exclude
    # them, or that only puts a question to Stan, is not his mark
    for passage in re.split(r"\n\s*\n|\n\s*-\s|(?<=[.])\s+(?=[A-Z0-9])", b):
        if re.search(r"\bStan", passage) and key in refs(passage) and \
                not re.search(r"exclud|never replaced|question to Stan", passage, re.I):
            return "stan"
    if re.search(r"\(Stan: ?[\"']", b) or re.search(r"Stan: pins are evidence", b):
        return "stan-rule"
    return "batch"


def provenance():
    log = git("log", "--reverse", "--format=%h\t%ad\t%s", "--date=short", "--", *PATHS).splitlines()
    first, setby, value = {}, {}, {}
    for line in log:
        h, date, subj = line.split("\t", 2)
        state = {}
        for p in PATHS:                       # union of both homes at this commit
            d = load(h, p)
            if d:
                state.update(d)
        for k, v in state.items():
            if k not in first:
                first[k] = (h, date, subj)
            if value.get(k) != v:
                setby[k] = (h, date, subj); value[k] = v
    cur = json.loads((REPO / PATHS[1]).read_text(encoding="utf-8"))
    out = {}
    for k in cur:
        n = norm(k)
        f, s = first.get(n), setby.get(n)
        out[k] = {"first": f, "set": s, "bucket": bucket(s[0], n) if s else "unknown",
                  "first_bucket": bucket(f[0], n) if f else "unknown"}
    return out


def calibrate(P):
    j = P.get("jacob 3:5")
    assert j and j["first_bucket"] == "batch" and j["first"][0].startswith("a73b5fe") and j["set"][0].startswith("13ef17e"),         f"calibration: Jacob 3:5 must be introduced by batch a73b5fe, its lines last set by a53 class 3 13ef17e ({j})"
    a = P.get("alma 32:28")
    assert a and a["first_bucket"] == "gold" and a["first"][0].startswith("e8ce4ad") and a["set"][0].startswith("3cede43"),         f"calibration: Alma 32:28 must be introduced by Stan-gold e8ce4ad, set by 3cede43 ({a})"
    assert bucket("365fd33", "alma 12:15") == "stan", "calibration: Alma 12:15 (Stan's hand edit) must be stan"
    assert bucket("6ce127c", "alma 12:15") != "stan", "calibration: 6ce127c names Stan's verses only to exclude them"
    assert refs("Mosiah 2:21, 18:8-10; Alma 11:22") >= {"mosiah 2:21", "mosiah 18:9", "alma 11:22"}, "calibration: refs"
    assert refs("Words of Mormon 1:5; WoM 1:7") == {"words-of-mormon 1:5", "words-of-mormon 1:7"}, "calibration: refs WoM key"


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    P = provenance()
    calibrate(P)
    from collections import Counter
    print("set-by x introduced-by:", Counter((v["bucket"], v["first_bucket"]) for v in P.values()))
    if "--table" in sys.argv:
        c = Counter((v["bucket"], v["set"][0] if v["set"] else "-", (v["set"][2] if v["set"] else "")[:90]) for v in P.values())
        for (b, h, s), n in sorted(c.items(), key=lambda x: -x[1]):
            print(f"{n:4d}  {b:7s} {h}  {s}")


if __name__ == "__main__":
    main()
