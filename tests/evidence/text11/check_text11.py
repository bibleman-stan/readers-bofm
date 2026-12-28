"""Text 11's own check (rule 2 of atu-method reviews/2026-12-28-release-pace/README.md; ClAM, 2026-12-28).
Text 11 (64eb0843) is text 10 with "I remembered" at Enos 1:3 (w448): every word number from 64032 on goes up by two
(its changes-from-text-10.tsv).

    python -X utf8 check_text11.py --live REPO --t11 FOLDER [--cand FOLDER] [--expect 10|11] [--moved FOLDER] [--commit C]

Each folder comes from its argument or else from an environment setting; one that is not given, or not there, fails,
named. No folder is written into this file.
--live   (BOFM_LIVE)     this repository, as checked out: its text 10, its tables and its built books
--t11    (TEXT11)        the text 11 export: text/ (with manifest.json and manifest-cleared.json) and changes-from-text-10.tsv
--cand   (TEXT11_CAND)   the tables to check: layer-*.tsv, notes-1830.tsv, the Isaiah notes-*.tsv, modern-1830.tsv,
                         which-who-1830.tsv, modern-verses.json, found by name under it (not under tests/, .git/, pages/).
                         Default: --live, whose tables stand on text 10 (then --expect 10)
--expect 11: every row stands on its word in text 11 and equals the live row moved by the change list, or the table
         ClWiki moved (--moved); 10: every row stands on its word in text 10, and in text 11 once moved
--moved  (TEXT11_MOVED)  ClWiki's moved tables: modern-1830.tsv, which-who-1830.tsv, notes-<chapter>-text11.tsv; needed with --expect 11
--commit                 a commit of --live that must not hold boundaries.tsv either (its HEAD is always checked)

Checks, one line each, every failure named (table, book, verse, word number):
 0. no file named boundaries.tsv in the export, the candidate, the repository or the commit: it quotes a text that is
    never copied; text 11 holds exactly the files manifest-cleared.json lists, each with its checksum, and every file the
    full manifest lists but boundaries.tsv; manifest-cleared.json names the full manifest by its checksum; the repository's
    text 10 files match its manifest, and the build's 18 are there
 1. every table keyed by word number stands on its own word (see --expect)
 2. Enos 1:3 has "I remembered" as its words 11 and 12 (word numbers 64032, 64033) in text 11
 3. in both texts every verse starts at its own first word: numbers run 1..N with no gap, each verse's n runs 1..k, and
    each word's offsets give its form in the verse text
 4. every verse other than Enos 1:3 has the same words and text in text 11 as in text 10 and as the live built books show
"ALL AS EXPECTED" is printed only if every check passes."""
import argparse, csv, hashlib, html, json, os, re, subprocess, sys
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("--live", default=os.environ.get("BOFM_LIVE"))
ap.add_argument("--t11", default=os.environ.get("TEXT11"))
ap.add_argument("--cand", default=os.environ.get("TEXT11_CAND"))
ap.add_argument("--moved", default=os.environ.get("TEXT11_MOVED"))
ap.add_argument("--expect", choices=["10", "11"])
ap.add_argument("--commit")
a = ap.parse_args()
missing = [f"{name} ({env})" for name, env, v in (("--live", "BOFM_LIVE", a.live), ("--t11", "TEXT11", a.t11))
           if not v or not Path(v).is_dir()]
if a.cand and not Path(a.cand).is_dir():
    missing.append("--cand (TEXT11_CAND)")
LIVE, T11 = Path(a.live or "."), Path(a.t11 or ".")
CAND = Path(a.cand) if a.cand else LIVE
EXPECT = a.expect or ("10" if CAND == LIVE else "11")
if EXPECT == "11" and (not a.moved or not Path(a.moved).is_dir()):
    missing.append("--moved (TEXT11_MOVED)")
if missing:
    print("FAIL a folder not given or not there: " + ", ".join(missing))
    print("1 WRONG")
    sys.exit(1)
MOVED = Path(a.moved) if a.moved else None
BOOKS = ["1 Nephi", "2 Nephi", "Jacob", "Enos", "Jarom", "Omni", "Words of Mormon", "Mosiah", "Alma", "Helaman",
         "3 Nephi", "4 Nephi", "Mormon", "Ether", "Moroni"]
book_id = lambda b: "words-of-mormon" if b == "Words of Mormon" else b.lower().replace(" ", "")
fails, lines = [], []


def say(name, n_ok, bad, detail=""):
    lines.append(f"{'ok  ' if not bad else 'FAIL'} {name}: {n_ok} ok, {len(bad)} wrong{(' ' + detail) if detail else ''}")
    for b in bad[:40]:
        lines.append(f"     {b}")
    if len(bad) > 40:
        lines.append(f"     ... and {len(bad) - 40} more")
    fails.extend(bad)


def rows(p):
    with open(p, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE))


def text_of(folder):
    words = rows(folder / "words.tsv")
    verses = {}
    for b in BOOKS:
        raw = (folder / f"{b.replace(' ', '_')}.txt").read_text(encoding="utf-8").replace("\r\n", "\n")
        for block in raw.strip().split("\n\n"):
            head, _, body = block.strip("\n").partition("\n")
            verses[b, head.rsplit(" ", 1)[1]] = body
    return words, verses


sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
WITHHELD = "boundaries.tsv"
# --- 0. boundaries.tsv nowhere; the files of both texts
bad, n = [], 0
for where in {T11, CAND, LIVE}:
    for p in where.rglob("*"):
        if p.name.lower() == WITHHELD and ".git" not in p.relative_to(where).parts:
            bad.append(f"{p.relative_to(where).as_posix()} in {'the export' if where == T11 else 'the candidate' if where == CAND else 'the repository'}: {WITHHELD} must never be present")
for c in ["HEAD"] + ([a.commit] if a.commit else []):
    r = subprocess.run(["git", "-C", str(LIVE), "ls-tree", "-r", "--name-only", c], capture_output=True, text=True)
    if r.returncode:
        bad.append(f"commit {c}: not readable in --live")
    bad += [f"{f} in commit {c}: {WITHHELD} must never be committed" for f in r.stdout.split() if f.split("/")[-1].lower() == WITHHELD]
say(f"0 no {WITHHELD} in the export, the candidate, the repository or its commit", 1 if not bad else 0, bad)
t10dir, t11dir = LIVE / "0-data/1830/text", T11 / "text"
bad = []
full = json.loads((t11dir / "manifest.json").read_text(encoding="utf-8"))
cleared = json.loads((t11dir / "manifest-cleared.json").read_text(encoding="utf-8"))
if cleared.get("full_manifest_sha256") != sha(t11dir / "manifest.json"):
    bad.append("manifest-cleared.json does not name text 11's manifest.json by its checksum")
if set(cleared.get("withheld", {})) != {WITHHELD}:
    bad.append(f"manifest-cleared.json withholds {sorted(cleared.get('withheld', {}))}, not only {WITHHELD}")
present = {p.name for p in t11dir.iterdir() if p.is_file()} - {"manifest.json", "manifest-cleared.json"}
want = set(cleared["sha256"])
bad += [f"text 11 {f}: listed as cleared, not there" for f in sorted(want - present)]
bad += [f"text 11 {f}: there, not listed as cleared" for f in sorted(present - want)]
bad += [f"text 11 {f}: not the checksum manifest-cleared.json gives" for f in sorted(want & present) if sha(t11dir / f) != cleared["sha256"][f]]
bad += [f"text 11 {f}: listed in the full manifest, not cleared" for f in sorted(set(full["sha256"]) - want - {WITHHELD})]
bad += [f"text 11 {f}: its checksum differs between the two manifests" for f in sorted(want & set(full["sha256"])) if full["sha256"][f] != cleared["sha256"][f]]
n = len(want & present)
say(f"0 text 11 holds exactly the {len(want)} cleared files, each with its checksum", n, bad)
bad = []
listed = json.loads((t10dir / "manifest.json").read_text(encoding="utf-8"))["sha256"]
build = [f"{b.replace(' ', '_')}.txt" for b in BOOKS] + ["headings.tsv", "words.tsv", "paragraphs.tsv"]
bad += [f"text 10 {f}: the build reads it, not there" for f in build if not (t10dir / f).exists()]
there = [f for f in listed if (t10dir / f).exists()]
bad += [f"text 10 {f}: not the manifest's" for f in there if sha(t10dir / f) != listed[f]]
bad += [f"text 10 {p.name}: not in its manifest" for p in t10dir.iterdir() if p.is_file() and p.name != "manifest.json" and p.name not in listed]
not_there = sorted(set(listed) - set(there) - {WITHHELD})
say("0 text 10 in the repository: the build's 18 files there, each the manifest's", len(there), bad,
    f"(listed and not served: {', '.join(not_there) or 'none'})")

W10, V10 = text_of(t10dir)
W11, V11 = text_of(t11dir)
CH = [(int(r["old_from"]), (int(r["new_to"]) - int(r["new_from"])) - (int(r["old_to"]) - int(r["old_from"])))
      for r in rows(T11 / "changes-from-text-10.tsv")]
move = lambda k: k + sum(d for f, d in CH if k >= f)
FIRST_MOVED = min(f for f, _ in CH)
at10 = {int(w["word"]): w for w in W10}
at11 = {int(w["word"]): w for w in W11}
TX = {"10": (at10, V10, W10), "11": (at11, V11, W11)}


def verse_words(W):
    out = {}
    for w in W:
        out.setdefault((w["book"], w["verse"]), []).append(w)
    return out


VW10, VW11 = verse_words(W10), verse_words(W11)

# --- 3. every verse starts at its own first word, in both texts
for name, W, V in (("text 10", W10, V10), ("text 11", W11, V11)):
    bad, last, prev_key, k = [], 0, None, 0
    for w in W:
        num, key = int(w["word"]), (w["book"], w["verse"])
        if num != last + 1:
            bad.append(f"{name} word {num} follows {last}")
        last = num
        k = k + 1 if key == prev_key else 1
        if int(w["n"]) != k:
            bad.append(f"{name} {key[0]} {key[1]} word {num}: n {w['n']}, expected {k}")
        prev_key = key
        if V.get(key, "")[int(w["start"]):int(w["end"])] != w["form"]:
            bad.append(f"{name} {key[0]} {key[1]} word {num}: offsets give {V.get(key, '')[int(w['start']):int(w['end'])]!r}, not {w['form']!r}")
    missing = set(V) - {(w["book"], w["verse"]) for w in W}
    bad += [f"{name} {b} {r}: a verse with no words" for b, r in sorted(missing)]
    say(f"3 {name}: every verse starts at its own first word", len(W), bad, f"({len(V)} verses, words 1..{last})")

# --- 2. Enos 1:3 in text 11
e = [w for w in W11 if (w["book"], w["verse"]) == ("Enos", "1:3")]
got = [(int(w["word"]), int(w["n"]), w["form"]) for w in e[10:12]]
bad = [] if got == [(64032, 11, "I"), (64033, 12, "remembered")] else [f"Enos 1:3 words 11-12 are {got}"]
say('2 Enos 1:3 has "I remembered" as words 11 and 12 (64032, 64033) in text 11', 1 - len(bad), bad)

# --- 4. every verse but Enos 1:3 the same, and as the live built books show it
built = {}
for b in BOOKS:
    t = (LIVE / f"0-data/1830/reader/text/{book_id(b)}.html").read_text(encoding="utf-8")
    for m in re.finditer(r'<span class="verse-num">([0-9]+:[0-9]+)</span>\s*<span class="line-para">(.*?)</span>\n', t, re.S):
        built[b, m.group(1)] = html.unescape(re.sub(r"<[^>]+>", "", m.group(2)))
bad, same, diff = [], 0, []
for key in V10:
    w10 = [w["form"] for w in VW10.get(key, [])]
    w11 = [w["form"] for w in VW11.get(key, [])]
    if key == ("Enos", "1:3"):
        diff.append(key)
        if w11 != w10[:10] + ["I", "remembered"] + w10[10:]:
            bad.append(f"Enos 1:3: text 11's words are not text 10's with 'I remembered' after word 10")
        continue
    if key not in V11:
        bad.append(f"{key[0]} {key[1]}: not in text 11"); continue
    if V11[key] != V10[key] or w11 != w10:
        bad.append(f"{key[0]} {key[1]}: text 11 differs from text 10")
    elif built.get(key) != V11[key]:
        bad.append(f"{key[0]} {key[1]}: the live built book reads {(built.get(key) or '')[:60]!r}")
    else:
        same += 1
bad += [f"{b} {r}: only in text 11" for b, r in sorted(set(V11) - set(V10))]
say("4 every verse but Enos 1:3 the same in text 11, text 10 and the live built books", same, bad,
    f"(of {len(V10)} verses; {len(built)} found in the built books; differs as expected: Enos 1:3)")


# --- 1. the tables
def find(name, many=False):
    skip = {"tests", ".git", "pages", "node_modules"}
    hits = [p for p in CAND.rglob(name) if not skip & set(p.relative_to(CAND).parts)]
    if not many and len(hits) > 1:
        sys.exit(f"{name}: {len(hits)} files under {CAND}: {hits}")
    return hits if many else (hits[0] if hits else None)


def wiki(name):
    """ClWiki's moved table of that name, or None"""
    p = MOVED / name
    return p.read_text(encoding="utf-8") if p.exists() else None


def stands(t, num, book, ref, form=None, ci=False):
    w = TX[t][0].get(num)
    if not w or (w["book"], w["verse"]) != (book, ref):
        return False
    return form is None or (w["form"].lower() == form.lower() if ci else w["form"] == form)


def judge(table, recs):
    """recs: [(label, number, ok_in(text) -> bool)]. With --expect 10 a row must stand in text 10 at its number and in
    text 11 at its moved number, and move exactly when it is from 64032 on; with --expect 11 it must stand in text 11"""
    bad, moved = [], 0
    for label, num, ok_in in recs:
        if EXPECT == "11":
            if not ok_in("11", num):
                bad.append(f"{table} {label}: not on its word in text 11")
        else:
            if not ok_in("10", num):
                bad.append(f"{table} {label}: not on its word in text 10")
            elif not ok_in("11", move(num)):
                bad.append(f"{table} {label}: not on its word in text 11 at {move(num)}")
            moved += move(num) != num
    say(f"1 {table}", len(recs) - len(bad), bad, f"({len(recs)} rows; {moved} move by the Enos 1:3 change)" if EXPECT == "10" else f"({len(recs)} rows)")


LAYER_T10 = {p.name: p for p in (LIVE / "0-data/1830/layers").glob("layer-*.tsv")}
for p in sorted(find("layer-*.tsv", many=True)):
    R = rows(p)
    recs = [(f"word {r['word']} ({r['book']} {r['verse']} {r['form']})", int(r["word"]),
             lambda t, k, r=r: stands(t, k, r["book"], r["verse"], r["form"])) for r in R]
    judge(p.name, recs)
    if EXPECT == "11" and p.name in LAYER_T10:    # the same breaks as the live layer, moved
        old = {move(int(r["word"])): (r["break"], r["by"], r["opens"]) for r in rows(LAYER_T10[p.name])}
        new = {int(r["word"]): (r["break"], r["by"], r["opens"]) for r in R}
        bad = [f"{p.name} word {k}: {new.get(k)} where the live layer moved has {old[k]}" for k in sorted(old) if new.get(k) != old[k]]
        added = sorted(set(new) - set(old))
        bad += [f"{p.name} word {k}: a row the live layer has no word for" for k in added if not FIRST_MOVED <= k < move(FIRST_MOVED)]
        say(f"1 {p.name} = the live layer moved", len(old) - len([b for b in bad if 'live layer moved' in b]), bad,
            f"(new rows for the added words: {[k for k in added if FIRST_MOVED <= k < move(FIRST_MOVED)]})")

p = find("notes-1830.tsv")
if p:
    R, t = rows(p), "11" if EXPECT == "11" else "10"
    bad = []
    for r in R:
        key, k, c = (r["book"], r["verse"]), int(r["n"]), int(r["words"])
        vw = (VW11 if t == "11" else VW10).get(key, [])
        if c and " ".join(w["form"] for w in vw[k - 1:k - 1 + c]) != r["this text"]:
            bad.append(f"notes-1830.tsv {key[0]} {key[1]} word {k}: text {t} has {' '.join(w['form'] for w in vw[k - 1:k - 1 + c])!r}, not {r['this text']!r}")
        elif not c and k > len(vw) + 1:
            bad.append(f"notes-1830.tsv {key[0]} {key[1]} word {k}: past the verse's end in text {t}")
    say(f"1 notes-1830.tsv (by word in its verse, text {t})", len(R) - len(bad), bad, f"({len(R)} rows; sha256 {hashlib.sha256(p.read_bytes()).hexdigest()[:8]})")

for p in sorted(x for x in find("notes-*.tsv", many=True) if x.name != "notes-1830.tsv"):
    R = rows(p)
    recs = []
    for i, r in enumerate(R, 2):
        book, ref = r.get("book") or "2 Nephi", r["verse"]
        first, last = r.get("first") or r.get("first_word"), r.get("last") or r.get("last_word")
        f, l = int(first), int(last) if last else None

        def ok_in(t, k, f=f, l=l, book=book, ref=ref, r=r):
            at, V = TX[t][0], TX[t][1]
            # the last word moves with the first when a text-10 table is read on text 11
            kl = None if l is None else move(l) if (EXPECT == "10" and t == "11") else l
            if not stands(t, k, book, ref):
                return False
            if kl is None:
                return True
            if not stands(t, kl, book, ref) or kl < k:
                return False
            return V[book, ref][int(at[k]["start"]):int(at[kl]["end"])] == r["words"]
        recs.append((f"row {i} ({book} {ref} words {first}-{last})", f, ok_in))
    judge(p.name, recs)
    if EXPECT == "11":
        w = wiki(p.name.replace(".tsv", "-text11.tsv"))
        live = LIVE / "0-data/1830/isaiah" / p.name
        want = w if w is not None else live.read_text(encoding="utf-8") if live.exists() else None
        got = p.read_text(encoding="utf-8")
        same_ = want is not None and want.replace("\r\n", "\n") == got.replace("\r\n", "\n")
        say(f"1 {p.name} = {'ClWiki' + chr(39) + 's moved table' if w is not None else 'the live table'}", int(same_), [] if same_ else [f"{p.name}: differs"])

for name in ("modern-1830.tsv", "which-who-1830.tsv"):
    p = find(name)
    if not p:
        continue
    R = rows(p)
    recs = [(f"word {r['word']} ({r['verse']} {r['form']})", int(r["word"]),
             lambda t, k, r=r: stands(t, k, r["verse"].rsplit(" ", 1)[0], r["verse"].rsplit(" ", 1)[1], r["form"], ci=True))
            for r in R]
    judge(name, recs)
    if EXPECT == "11":
        w = wiki(name)
        same_ = w is not None and w.replace("\r\n", "\n") == p.read_text(encoding="utf-8").replace("\r\n", "\n")
        say(f"1 {name} = ClWiki's moved table", int(same_), [] if same_ else [f"{name}: differs from ClWiki's"])

p = find("modern-verses.json")
if p:
    M = json.loads(p.read_text(encoding="utf-8"))
    V = V11
    key_of = {f"{book_id(b)} {r}": (b, r) for b, r in V}
    bad, n = [], 0
    for key, counts in M.get("counts", {}).items():
        for word, c in counts.items():
            n += 1
            now = len(re.findall(rf"\b(?:{word})\b", V.get(key_of.get(key), ""), re.I))
            if now != c:
                bad.append(f"modern-verses.json counts {key} '{word}': {c} then, {now} in text 11")
    for key, rws in M.get("phrase", {}).items():
        for old, k, new, total in rws:
            n += 1
            now = len(re.findall(rf"(?<!\w){re.escape(old)}(?!\w)", V.get(key_of.get(key), "")))
            if now != total:
                bad.append(f"modern-verses.json phrase {key} '{old}': {total} then, {now} in text 11")
    enos = [k for sec in M.values() if isinstance(sec, dict) for k in sec if k == "enos 1:3"]
    say("1 modern-verses.json (counted within the verse) on text 11", n - len(bad), bad, f"(rows in Enos 1:3: {len(enos)})")

print(f"candidate tables: {CAND} (expected on text {EXPECT}); text 11: {T11}; live: {LIVE}")
print("\n".join(lines))
print("ALL AS EXPECTED" if not fails else f"{len(fails)} WRONG")
sys.exit(1 if fails else 0)
