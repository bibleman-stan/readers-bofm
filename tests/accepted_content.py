# Whether a release's content is what the partners accepted, not only what its own checksums say (CodWiki's item 3 for
# the short run, atu-method reviews/2026-12-28-release-pace/short-run-faults.md): a mistake built consistently, with its
# checksums brought into line, passes every check that compares the site with itself.
#   py -3 -X utf8 tests/accepted_content.py [--export DIR] [--wiki DIR] [--pipeline DIR]
# It checks the checkout it sits in against editions/accepted.json, which names only what was accepted: an export's name,
# full checksums, and the commits of the partners' own records. It never says where anything is on a machine; the folders
# come from this one: --export or ACCEPTED_EXPORT (ClPipe's export folder, holding its manifest.json), --wiki or
# ACCEPTED_WIKI (a clone of atu-nlp-wiki), --pipeline or ACCEPTED_PIPELINE (a clone of atu-pipeline). A missing one is a
# failure, never a skip. A checksum is never taken from readers-bofm alone: changing a table and its checksum in
# accepted.json together (CodPipe's trial) fails, because the checksum must stand in the partner's record, at a commit on
# that repository's main branch, compared in full (64 hex).
#   1. the export: CodPipe's record (atu-pipeline docs/reviews/accepted-exports.json at the commit named) lists the export
#      by its name with the same manifest checksum as accepted.json and as the folder's manifest, and the same reader
#      checksum as the manifest's "reader"; every file the manifest lists has its checksum, and every text, parse, notes
#      and line table it lists is held byte for byte under 0-data/1830/; nothing else is held there but the site's own.
#      One exception, fixed below by three full checksums (NOTES_REPLACED): for the one export named there, its notes
#      table is held as the one replacement table named, a note changed without a new export (Mosiah 15:9, CodBM);
#      3 still checks that table against the notes record. It goes when the next export carries the table;
#   2. Stan's lines (layers/layer-stan.tsv), the predicted lines (layers/layer-draft.tsv, w454), and each of
#      editions/modern-1830.tsv, which-who-1830.tsv, modern-verses.json and layers.json: the newest "EXPORT-SHA256 <name>
#      <64 hex>" line of ClWiki's wiki/log.md for its name (the name, or the name and "-" and more) at the commit named
#      carries the committed file's checksum; one with no record fails. A file outside 0-data/ is taken as git stores it
#      (its line ends as committed), since git turns them on checkout on Windows; 0-data/ is never turned (.gitattributes);
#   3. the notes table (notes/notes-1830.tsv): its full checksum is recorded in the wiki at the commit named;
#   4. ClWiki's tables: each Isaiah notes table and each Modern table is a file at its wiki commit with its full checksum;
#      the Isaiah notes held are those tables byte for byte, and no other; every row of each Modern table shows in its
#      verse as the table says (the word swaps);
#   6. every file under 0-data/1830/ and every table under editions/ is of a class checked here, or built from them by
#      the unchanged generators (the built books and pages, which run.sh's rebuild step checks): any other fails;
#   5. both layouts of every verse of every built book (0-data/1830/reader/text/) read back to the text: the paragraph
#      letter for letter, the lines letter for letter apart from spaces;
#   7. the Analysis concordance (0-data/1830/search/, F175): atu-method's build.cjs at the commit named (on its main
#      branch), run with two arguments on this checkout's 0-data/1830 in a new folder, makes exactly the files held there,
#      byte for byte; and that folder's release.json, the export manifest the page takes the names of the text and parse
#      from, has the accepted export's manifest checksum, so the page cannot name another export (F188, ClWiki, ClAM).
#      --method or ACCEPTED_METHOD (a clone of atu-method), and Node, are needed; a missing one fails.
# Prints "PASS accepted content" only if all of it holds; exit 1 otherwise.
import argparse, csv, hashlib, html, io, json, os, re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "0-data" / "1830"
ap = argparse.ArgumentParser()
ap.add_argument("--export", default=os.environ.get("ACCEPTED_EXPORT"))
ap.add_argument("--wiki", default=os.environ.get("ACCEPTED_WIKI"))
ap.add_argument("--pipeline", default=os.environ.get("ACCEPTED_PIPELINE"))
ap.add_argument("--method", default=os.environ.get("ACCEPTED_METHOD"))
opt = ap.parse_args()
bad = []
say = lambda x: bad.append(x) or print("FAIL", x)
sha = lambda b: hashlib.sha256(b).hexdigest()
full64 = lambda h: isinstance(h, str) and re.fullmatch(r"[0-9a-f]{64}", h) is not None
acc = json.loads((ROOT / "editions" / "accepted.json").read_text(encoding="utf-8"))


def repo(path, what, setting):
    if not path:
        say(f"no {what} folder: give --{setting.split('_')[1].lower()} or {setting}"); return None
    if not (Path(path) / ".git").exists():
        say(f"the {what} folder given is not a git clone"); return None
    return path


def git(r, *a):
    return subprocess.run(["git", "-C", r, "-c", "core.autocrlf=false", *a], capture_output=True)


MAIN = {}


def on_main(r, commit, what):
    """the full commit, if commit is in the repository and an ancestor of its main branch (main, else origin/main, else
    master, else origin/master: the wiki's main branch is called master); None, said, if not"""
    full = git(r, "rev-parse", "--verify", "-q", str(commit) + "^{commit}").stdout.decode().strip()
    if len(str(commit)) < 7 or not full.startswith(str(commit)):
        say(f"{what}: commit {commit} not found"); return None
    if r not in MAIN:
        MAIN[r] = next((b for b in ("main", "origin/main", "master", "origin/master")
                        if git(r, "rev-parse", "--verify", "-q", b).returncode == 0), None)
        print(f"main branch of {Path(r).name}: {MAIN[r]}")
    if not MAIN[r] or git(r, "merge-base", "--is-ancestor", full, MAIN[r]).returncode != 0:
        say(f"{what}: commit {commit[:8]} is not on {MAIN[r] or 'a main branch'}"); return None
    return full


wiki = repo(opt.wiki, "wiki", "ACCEPTED_WIKI")
pipe = repo(opt.pipeline, "pipeline", "ACCEPTED_PIPELINE")
meth = repo(opt.method, "method", "ACCEPTED_METHOD")

# 1. the export
ex = acc["export"]
# the export's two files the site does not hold, and the site's own files beside the export: fixed here, never taken from
# accepted.json, so a release cannot let a table through by naming it there (CodBM's and CodPipe's reviews of 51fc017); an
# accepted.json that names other sets, or the same in another order, is refused, and so is an export-only file in 0-data
NOT_HELD = ["text/manifest-cleared.json", "text/marks.tsv"]
OWN = ["layers/README.md", "layers/layer-draft.tsv", "layers/layer-stan.tsv"]
# a note changed without a new export (Mosiah 15:9, 2027-01-01): for this export only (its manifest), its notes table
# (the first checksum) is held as the second; fixed here, never taken from accepted.json (CodBM). Remove it when the next
# export carries the table. (The note at Mosiah 7:20 came in a new export, UD70, and needed none.)
NOTES_REPLACED = {"a59e7dc6373db263374e3222200730329b598d238d1165eb6ab66c2ac5058448":
                  ("8adcffbaa274637d99db6850c361aa9c391d24410fe4e50df691a86f0e931422",
                   "8ad72b8cceb8c72a4cf3090b75fbaa40c0063798db1663f111e4f89701c0f1b2")}
for key, fixed in (("not_held", NOT_HELD), ("own", OWN)):
    if ex.get(key) != fixed:
        say(f"accepted.json: export.{key} is {ex.get(key)}, not the checker's {fixed}")
for rel in NOT_HELD:
    if (DATA / rel).exists():
        say(f"0-data/1830/{rel}: an export-only file is in the site source")
if not full64(ex.get("manifest_sha256")):
    say("accepted.json: the export's manifest checksum is not 64 hex")
rec = None
if pipe:
    c = on_main(pipe, ex.get("pipeline", ""), "the export's record in atu-pipeline")
    if c:
        out = git(pipe, "show", f"{c}:docs/reviews/accepted-exports.json")
        records = json.loads(out.stdout) if out.returncode == 0 else {}
        rec = records.get(ex["name"])
        if rec is None:
            say(f"atu-pipeline {c[:8]}: no accepted export called {ex['name']}")
        elif rec.get("manifest_sha256") != ex.get("manifest_sha256"):
            say(f"atu-pipeline {c[:8]}: {ex['name']}'s manifest is {rec.get('manifest_sha256')}, accepted.json says "
                f"{ex.get('manifest_sha256')}")
            rec = None
        else:
            print(f"export {ex['name']}: manifest {ex['manifest_sha256'][:8]} as atu-pipeline {c[:8]} records it")
if not opt.export:
    say("no export folder: give --export or ACCEPTED_EXPORT")
elif not (Path(opt.export) / "manifest.json").is_file():
    say("no manifest.json in the export folder given")
else:
    E = Path(opt.export)
    raw = (E / "manifest.json").read_bytes()
    man = json.loads(raw)
    if sha(raw) != ex.get("manifest_sha256"):
        say(f"the export given is not {ex['name']}: its manifest is {sha(raw)}, accepted {ex.get('manifest_sha256')}")
    else:
        # the reader checksum CodPipe records is the one the export's manifest names as "reader" (the pipeline's reader
        # manifest, which the export was cut from)
        if rec is not None and rec.get("reader_sha256") != man.get("reader"):
            say(f"the export's manifest names reader {man.get('reader')}, atu-pipeline records {rec.get('reader_sha256')}")
        listed = man["sha256"]
        held = 0
        for rel, h in sorted(listed.items()):
            f = E / rel
            if not f.is_file() or sha(f.read_bytes()) != h:
                say(f"export {ex['name']}: {rel} missing or not its listed checksum"); continue
            if rel in NOT_HELD:
                continue
            mine = DATA / rel
            if not mine.is_file():
                say(f"0-data/1830/{rel}: in the accepted export, not held"); continue
            if mine.read_bytes() != f.read_bytes():
                if rel == "notes/notes-1830.tsv" and NOTES_REPLACED.get(ex.get("manifest_sha256")) == (h, sha(mine.read_bytes())):
                    print(f"0-data/1830/{rel}: held as {sha(mine.read_bytes())[:8]} in place of the export's {h[:8]}, as NOTES_REPLACED names for this export; checked in 3")
                    continue
                say(f"0-data/1830/{rel}: not the accepted export's"); continue
            held += 1
        for d in ("text", "parse", "notes", "layers"):
            for f in sorted((DATA / d).iterdir()):
                rel = f"{d}/{f.name}"
                if rel not in listed and rel not in OWN:
                    say(f"0-data/1830/{rel}: neither in the accepted export nor named as the site's own")
        for rel in NOT_HELD:
            if rel not in listed:
                say(f"accepted.json: {rel} is named as not held but the export does not list it")
        print(f"export {ex['name']} ({ex['manifest_sha256'][:8]}): {len(listed)} files whole; {held} held byte for byte")

# 2. files recorded in ClWiki's log: the newest EXPORT-SHA256 line for the file's name at the commit named
LINE = r"^EXPORT-SHA256 (\S+) ([0-9a-f]{64})$"


def logged(rel, rec, what):
    """the committed file rel against its record: the newest EXPORT-SHA256 line for rec["name"] in ClWiki's wiki/log.md
    at rec["wiki"], or in atu-pipeline at rec["pipeline"] (in each file there that has lines for the name, the last); a
    record in either repository named, at a commit on its main branch, counts"""
    f = ROOT / rel
    b = f.read_bytes() if f.is_file() else None
    if b is not None and not rel.startswith("0-data/"):
        b = b.replace(b"\r\n", b"\n")    # as git stores it: core.autocrlf turns these files' line ends on checkout
    h = sha(b) if b is not None else ""
    if not rec or not (rec.get("wiki") or rec.get("pipeline")):
        say(f"{rel}: no outside record named in accepted.json ({what})"); return
    name, why, good = rec["name"], [], None
    mine = lambda m: m.group(1) == name or m.group(1).startswith(name + "-")
    for where, r in (("wiki", wiki), ("pipeline", pipe)):
        if not rec.get(where):
            continue
        if not r:
            why.append(f"no {where} folder given"); continue
        c = on_main(r, rec[where], what)
        if not c:
            why.append(f"{where} commit {str(rec[where])[:8]} not on its main branch"); continue
        if where == "wiki":
            out = git(r, "show", f"{c}:wiki/log.md").stdout.decode("utf-8", "replace")
            files = {"wiki/log.md": [m for m in re.finditer(LINE, out, re.M) if mine(m)]}
        else:
            files = {}
            hits = git(r, "grep", "-I", "-l", "-E", "^EXPORT-SHA256 ", c).stdout.decode().split()
            for hit in hits:
                path = hit.split(":", 1)[1]
                out = git(r, "show", f"{c}:{path}").stdout.decode("utf-8", "replace")
                found = [m for m in re.finditer(LINE, out, re.M) if mine(m)]
                if found:
                    files[path] = found
        files = {k: v for k, v in files.items() if v}
        if not files:
            why.append(f"{where} {c[:8]}: no EXPORT-SHA256 line for {name}"); continue
        last = {k: v[-1] for k, v in files.items()}    # each file written oldest first: its newest line is its last
        if all(m.group(2) == h for m in last.values()):
            good = f"the newest {name} record ({', '.join(m.group(1) for m in last.values())}) in {where} {c[:8]}"
            break
        older = any(m.group(2) == h for v in files.values() for m in v)
        why.append(f"the newest record of {name} in {where} {c[:8]} is " +
                   ", ".join(f"{m.group(1)} ({m.group(2)[:8]})" for m in last.values()) + (" (it is an older one)" if older else ""))
    if good:
        print(f"{rel}: {h[:8]}, {good}")
    else:
        say(f"{rel}: {h[:8]}: " + "; ".join(why))


st = acc["stan"]
f = DATA / "layers" / "layer-stan.tsv"
if (sha(f.read_bytes()) if f.is_file() else "") != st.get("sha256") or not full64(st.get("sha256")):
    say(f"0-data/1830/layers/layer-stan.tsv: not the full checksum accepted.json gives for {st['label']}")
logged("0-data/1830/layers/layer-stan.tsv", {"wiki": st.get("wiki", ""), "name": "export-lines"}, st["label"])
dr = acc.get("draft") or {}
f = DATA / "layers" / "layer-draft.tsv"
if f.is_file() or dr:
    if (sha(f.read_bytes()) if f.is_file() else "") != dr.get("sha256") or not full64(dr.get("sha256")):
        say("0-data/1830/layers/layer-draft.tsv: not the full checksum accepted.json gives for the predicted lines")
    logged("0-data/1830/layers/layer-draft.tsv", {"wiki": dr.get("wiki", ""), "name": dr.get("name", "draft-lines")},
           dr.get("label", "the predicted lines"))
RECORDED = ["editions/modern-1830.tsv", "editions/which-who-1830.tsv", "editions/modern-verses.json", "editions/layers.json"]
for rel in RECORDED + sorted(x.relative_to(ROOT).as_posix() for x in (ROOT / "editions").glob("*.tsv")
                             if x.relative_to(ROOT).as_posix() not in RECORDED):
    logged(rel, acc.get("records", {}).get(rel), rel)

# 3. the notes table: its full checksum recorded in the wiki at the commit named
nt = acc.get("notes") or {"label": "the notes table (no notes record in accepted.json)"}
f = DATA / "notes" / "notes-1830.tsv"
h = sha(f.read_bytes()) if f.is_file() else ""
if h != nt.get("sha256") or not full64(nt.get("sha256")):
    say(f"0-data/1830/notes/notes-1830.tsv: {h[:8]}, not the full checksum accepted.json gives for {nt['label']}")
elif wiki:
    c = on_main(wiki, nt.get("wiki", ""), nt["label"])
    if c:
        hits = git(wiki, "grep", "-l", "-F", h, c).stdout.decode().split()
        if not hits:
            say(f"wiki {c[:8]}: does not record the notes table's checksum {h[:8]} in full")
        else:
            print(f"{nt['label']}: {h[:8]}, recorded in full in wiki {c[:8]}")


def wiki_file(commit, name, want, what):
    """the bytes of the wiki file called name at commit (on main), found by its name in that commit's tree, with the
    full checksum want"""
    if not full64(want):
        say(f"accepted.json: {name}'s checksum is not 64 hex"); return None
    c = on_main(wiki, commit, what)
    if not c:
        return None
    paths = [p for p in git(wiki, "ls-tree", "-r", "--name-only", c).stdout.decode().splitlines() if p.rsplit("/", 1)[-1] == name]
    hits = [b for b in (git(wiki, "show", f"{c}:{p}").stdout for p in paths) if sha(b) == want]
    if len(hits) != 1:
        say(f"wiki {c[:8]}: {len(hits)} files called {name} with checksum {want[:8]} (want exactly 1)"); return None
    return hits[0]


# 4. ClWiki's tables
if wiki:
    isa = acc["isaiah"]
    names = {f.name for f in (DATA / "isaiah").glob("notes-*.tsv")}
    if names != set(isa["tables"]):
        say(f"Isaiah notes held {sorted(names ^ set(isa['tables']))} differ from the tables accepted")
    same = 0
    for name, want in sorted(isa["tables"].items()):
        b = wiki_file(isa["commit"], name, want, f"Isaiah {name}")
        if b is None:
            continue
        mine = DATA / "isaiah" / name
        if not mine.is_file() or mine.read_bytes() != b:
            say(f"0-data/1830/isaiah/{name}: not wiki {isa['commit'][:8]}'s table"); continue
        same += 1
    print(f"Isaiah notes: {same} of {len(isa['tables'])} tables byte for byte those of wiki {isa['commit'][:8]}")
    # the Isaiah folder's manifest is made from the tables: its list must be theirs, and it holds nothing else that counts
    im = json.loads((DATA / "isaiah" / "manifest.json").read_text(encoding="utf-8"))
    if im.get("sha256") != isa["tables"] or set(im) - {"why", "from", "sha256"}:
        say("0-data/1830/isaiah/manifest.json: its list is not the accepted tables', or it holds more than why, from and sha256")

    sys.path.insert(0, str(ROOT / "editions"))
    import make_reader as r
    m = r.m
    books = r.setup()[0]
    words = {}
    for w in m.table_rows(DATA / "text" / "words.tsv"):
        words.setdefault((w["book"], w["verse"]), {})[int(w["n"])] = w
    toks = lambda x: re.findall(r"[\w'\u2019]+", x.lower())
    results = []    # (table order, table, row, verse, word span or None, shown)
    for order, t in enumerate(acc["modern"]):
        b = wiki_file(t["commit"], t["table"], t["sha256"], f"Modern {t['table']}")
        if b is None:
            continue
        for row in csv.DictReader(io.StringIO(b.decode("utf-8")), delimiter="\t", quoting=csv.QUOTE_NONE):
            book, ref, old, after = row["book"], row["verse"], toks(row["old"]), row["modern_after"]
            # three kinds of row: a new reading; no reading and none before it, the words dropped (no word, or the
            # reader's sign for a dropped phrase); none after one before it, or the old words again: no swap at all
            gone = not after and not row.get("modern_before")
            none = (not after and row.get("modern_before")) or toks(after) == old
            text, vw = books.get(book, {}).get(ref), words.get((book, ref), {})
            if text is None:
                results.append((order, t, row, (book, ref), None, False)); continue
            if row.get("nth_word"):
                starts = [int(row["nth_word"])]
            else:    # table 1 names no word number: any place in the verse where the old words stand
                starts = [k for k in sorted(vw) if [vw[j]["form"].lower() for j in range(k, k + len(old)) if j in vw] == old]
            sw = m.modern_at([text], book, ref, text)[0]
            ok, span = False, None
            for i in starts:
                if [vw[k]["form"].lower() if k in vw else None for k in range(i, i + len(old))] != old:
                    continue
                span = (i, i + len(old) - 1)
                x, y = int(vw[i]["start"]), int(vw[i + len(old) - 1]["end"])
                want = after[0].upper() + after[1:] if after and text[x].isupper() else after
                at = [s for s in sw if s[0] == x and s[1] in (y, y + 1)]
                if none:
                    ok = ok or not any(s[0] < y and s[1] > x for s in sw)
                elif gone:
                    ok = ok or any(s[2] in ("", "\u25e6") for s in at)
                else:
                    ok = ok or any(s[2].rstrip(",") == want.rstrip(",") for s in at)
            results.append((order, t, row, (book, ref), span, ok))
    # a row a later accepted table replaced over the same words (1 Nephi 7:7: table 3's "and it came to pass", table 9's
    # "And it came to pass in the which") stands as that later row says
    later = {}
    for order, t, row, v, span, ok in results:
        if ok and span:
            later.setdefault(v, []).append((order, span))
    tally = {}
    for order, t, row, v, span, ok in results:
        c = tally.setdefault(t["table"], [0, 0, 0])
        c[0] += 1
        if ok:
            c[1] += 1
        elif span and any(o > order and s[0] <= span[1] and s[1] >= span[0] for o, s in later.get(v, [])):
            c[2] += 1
        else:
            say(f"{t['table']}: {v[0]} {v[1]} word {row.get('nth_word') or '?'} \"{row['old']}\" -> \"{row['modern_after']}\" not shown so")
    for t in acc["modern"]:
        if t["table"] in tally:
            n, ok, rep = tally[t["table"]]
            print(f"Modern {t['table']} (wiki {t['commit'][:8]}): {ok} of {n} rows shown as the table says, {rep} replaced by a later table")

# 6. nothing the short run lets through goes unchecked: every file under 0-data/1830/ and every table under editions/
# is of a class above, or built by the unchanged generators from them (checked by short_gate.sh's rebuild, which empties
# the generated folders (pages, forward, reader) first, so a file there that neither generator writes is refused)
BUILT = ("0-data/1830/pages/", "0-data/1830/reader/", "0-data/1830/search/", "0-data/1830/forward/")    # search/: by 7 below; forward/: make_1830.py (F201)
EXPORTED = (set(OWN) | ({f"{k}" for k in (man["sha256"] if opt.export and (Path(opt.export) / "manifest.json").is_file()
                                          and sha((Path(opt.export) / "manifest.json").read_bytes()) == ex.get("manifest_sha256") else {})})) - set(NOT_HELD)
OTHER = {"0-data/1830/layers/layer-stan.tsv", "0-data/1830/layers/layer-draft.tsv", "0-data/1830/notes/notes-1830.tsv", "0-data/1830/isaiah/manifest.json"} | \
        {f"0-data/1830/isaiah/{n}" for n in acc["isaiah"]["tables"]}
for f in sorted(DATA.rglob("*")):
    if not f.is_file():
        continue
    rel = f.relative_to(ROOT).as_posix()
    if rel.startswith(BUILT) or rel in OTHER or rel[len("0-data/1830/"):] in EXPORTED:
        continue
    say(f"{rel}: of no class with an outside record")
for f in sorted((ROOT / "editions").glob("*")):
    rel = f.relative_to(ROOT).as_posix()
    if f.suffix in (".tsv", ".json") and rel not in RECORDED + ["editions/accepted.json", "editions/earlier-releases.json"] \
            and not rel.endswith(".tsv"):
        say(f"{rel}: of no class with an outside record")

# 5. the built books against the text
text = {}
for f in sorted((DATA / "text").glob("*.txt")):
    for block in f.read_text(encoding="utf-8").split("\n\n"):
        head, _, body = block.strip("\n").partition("\n")
        if body:
            book, ref = head.rsplit(" ", 1)
            text[book, ref] = body
bid = lambda b: "words-of-mormon" if b == "Words of Mormon" else b.lower().replace(" ", "")
plain = lambda x: html.unescape(re.sub(r"<[^>]*>", "", x))
para_ok, lines_ok = 0, 0
by_book = {}
for (book, ref), body in text.items():
    by_book.setdefault(bid(book), {})[ref] = body.replace("--", "\u2014")
for f in sorted((DATA / "reader" / "text").glob("*.html")):
    want = by_book.get(f.stem)
    if want is None:
        say(f"reader/text/{f.name}: no such book in the text"); continue
    got = {}
    for v in re.split(r'\n(?=<div class="verse">)', f.read_text(encoding="utf-8")):
        mref = re.match(r'<div class="verse"><span class="verse-num">([0-9]+:[0-9]+)</span>\n', v)
        if not mref:
            continue
        rows = v.split("\n")
        para = [x for x in rows if x.startswith('  <span class="line-para">')]
        lines = [x for x in rows[2:] if x.startswith("  <span class=\"line") and not x.startswith('  <span class="line-para">')]
        got[mref.group(1)] = (para, lines)
    if set(got) != set(want):
        say(f"reader/text/{f.name}: verses {sorted(set(got) ^ set(want))[:5]} not both in the book and the text")
    for ref in sorted(set(got) & set(want)):
        para, lines = got[ref]
        if len(para) != 1 or plain(para[0]).strip() != want[ref]:
            say(f"reader/text/{f.name} {ref}: the paragraph does not read back to the text")
        else:
            para_ok += 1
        if not lines or "".join(plain("".join(lines)).split()) != "".join(want[ref].split()):
            say(f"reader/text/{f.name} {ref}: the lines do not read back to the text")
        else:
            lines_ok += 1
print(f"built books: {para_ok} paragraphs and {lines_ok} sets of lines read back to the text, of {len(text)} verses")

# 7. the Analysis concordance: atu-method's own build at the commit named makes exactly what is held
se = acc.get("search") or {}
held = {f.name: f.read_bytes() for f in (DATA / "search").iterdir() if f.is_file()} if (DATA / "search").is_dir() else {}
if set(se) != {"label", "commit", "folder"}:
    say("accepted.json: search names other than label, commit and folder")
elif meth:
    c = on_main(meth, se["commit"], "the concordance's build")
    if c:
        import shutil, tempfile
        tmp = Path(tempfile.mkdtemp())
        try:
            arc = git(meth, "archive", c, se["folder"])
            if arc.returncode != 0:
                say(f"atu-method {c[:8]}: no folder {se['folder']}")
            else:
                subprocess.run(["tar", "-x", "-C", str(tmp)], input=arc.stdout, check=True)
                rel = tmp / se["folder"] / "release.json"
                if not rel.is_file():
                    say(f"atu-method {c[:8]}: no release.json in {se['folder']}")
                elif sha(rel.read_bytes()) != ex.get("manifest_sha256"):
                    say(f"atu-method {c[:8]}: release.json is not the accepted export's manifest "
                        f"({sha(rel.read_bytes())[:12]}, accepted {str(ex.get('manifest_sha256'))[:12]})")
                else:
                    print(f"Analysis concordance: its release.json is the manifest of export {ex.get('name')}")
                run = subprocess.run(["node", str(tmp / se["folder"] / "build.cjs"), str(DATA), str(tmp / "public")],
                                     capture_output=True, text=True)
                if run.returncode != 0:
                    say(f"the concordance's build at atu-method {c[:8]} stops on this text and parse: "
                        f"{(run.stderr.strip().splitlines() or ['?'])[-1][:200]}")
                else:
                    made = {f.name: f.read_bytes() for f in (tmp / "public").iterdir() if f.is_file()}
                    for n in sorted(set(made) | set(held)):
                        if made.get(n) != held.get(n):
                            say(f"0-data/1830/search/{n}: " + ("not made by the build" if n not in made else
                                "missing" if n not in held else "not the build's bytes"))
                    print(f"Analysis concordance: {sum(made.get(n) == b for n, b in held.items())} of {len(made)} files "
                          f"byte for byte atu-method {c[:8]}'s build")
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
if bad:
    print(f"FAIL accepted content: {len(bad)} problems")
    sys.exit(1)
print("PASS accepted content")
