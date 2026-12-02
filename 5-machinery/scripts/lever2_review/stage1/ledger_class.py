"""Q1 ledger part 2: attribute each commit's token edits to a class through the survivor files,
and test whether wave-3 (10ce1eb) survivor edits actually landed."""
import json
from collections import Counter, defaultdict
from common import REPO, SCR, load_book, ID, HEAD, DEPREL

AUD = REPO / "data/parses/audit"
edits = json.loads((SCR / "ledger_edits.json").read_text(encoding="utf-8"))


def refs_of(fname):
    d = json.loads((AUD / fname).read_text(encoding="utf-8"))
    if isinstance(d, dict) and isinstance(d.get("result"), dict):
        d = d["result"]
    sv = d.get("survivors", d) if isinstance(d, dict) else d
    out = set()
    for s in sv:
        if isinstance(s, dict) and "ref" in s:
            out.add(s["ref"])
    return out, sv


CLASS_FILES = {
    "ee9adf6": [("PTA", "ud-fullclass-gated-survivors.json")],
    "4534cce": [("LDA", "merged-survivors-LDA.json"), ("BDD", "merged-survivors-BDD.json")],
    "93469eb": [("PDS", "merged-survivors-PDS.json")],
    "76dd5fe": [("LDA", "wave2-survivors-combined.json")],
    "53ddb1b": [("PDS", "pds-wave2a-survivors.json")],
    "64b4703": [("PDS", "pds-wave2b-survivors.json")],
    "79b4083": [("PDS", "pds-wave2c-survivors.json")],
    "10ce1eb": [("LDA", "lda-wave3-survivors.json"), ("BDD", "bdd-wave3-survivors.json")],
    "869bfa8": [("CSA/LDA4/BDD4", "lever2-wave-alma37_4-survivors.json")],
    "b96f9bf": [("CSA", "lever2-wave5-survivors.json")],
}

for c, files in CLASS_FILES.items():
    es = [e for e in edits if e["commit"] == c]
    verses = {f"{e['book']} {e['verse']}" for e in es}
    print(f"\n{c}: {len(es)} token edits in {len(verses)} verses")
    covered = set()
    for cls, f in files:
        try:
            refs, sv = refs_of(f)
        except Exception as ex:
            print("   ", f, "ERR", ex)
            continue
        hit = verses & refs
        covered |= hit
        fate = Counter(e["fate"] for e in es if f"{e['book']} {e['verse']}" in refs)
        # count the file's own edit rows
        nrows = sum(len(g.get("edits", [])) for s in sv if isinstance(s, dict) for g in s.get("edit_groups", [])[:1])
        cl = Counter(s.get("class") or s.get("anomaly_class") or "" for s in sv if isinstance(s, dict))
        print(f"   {cls:14} {f}: {len(sv)} survivor records / {len(refs)} refs / {nrows} edit rows; "
              f"{len(hit)} refs have a token edit in this commit; fates {dict(fate)}; classes-in-file {dict(cl) if len(cl) < 8 else len(cl)}")
    print(f"   verses edited in commit but in none of the files: {len(verses - covered)} {sorted(verses - covered)[:8]}")

# wave-3: did survivor edits land? Look at each edit's token in parent and at commit.
print("\n== wave-3 (10ce1eb) landing check ==")
for f in ("lda-wave3-survivors.json", "bdd-wave3-survivors.json"):
    refs, sv = refs_of(f)
    st = Counter()
    for s in sv:
        book, cv = s["ref"].rsplit(" ", 1)
        for e in s["edit_groups"][0]["edits"]:
            si = int(e["sent_id"].rsplit("_s", 1)[1])
            col = HEAD if e["column"].upper() == "HEAD" else DEPREL if e["column"].upper() == "DEPREL" else None
            if col is None:
                st["other-column:" + e["column"]] += 1
                continue
            def val(commit):
                sents = load_book(commit, book).get(cv, [])
                if si >= len(sents):
                    return "<no such sentence>"
                t = next((t for t in sents[si] if t[ID] == e["token"]), None)
                return str(t[col]) if t else "<no such token>"
            before, after, now = val("79b4083"), val("10ce1eb"), val("WORK")
            new, base = str(e["new"]), str(e["baseline"])
            if before == new:
                st["already == new before the commit"] += 1
            elif after == new:
                st["landed in commit"] += 1
            else:
                st[f"NOT landed (before={'baseline' if before == base else 'other'})"] += 1
            st["now==new" if now == new else "now!=new"] += 1
    print(f, len(sv), "records:", dict(st))
