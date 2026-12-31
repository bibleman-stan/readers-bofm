"""The one commit check: nothing private, licensed or secret enters this public repository.

    py -3 -I -X utf8 checks/private_wall.py            the files staged for this commit (what the Git hook runs)
    py -3 -I -X utf8 checks/private_wall.py --all      every tracked file

Why it stays: a file pushed here is published, and deleting it later does not take it back. It refuses
 1. private folders and files by name (Stan's edition, the private base text, licensed sources, uncleared line tables);
 2. a line table in 0-data/1830/layers that no version in editions/layers.json names;
 3. keys and passwords in the text of a file;
 4. a quoted reading of Royal Skousen's, but for the short notes where the 1830 wording is kept (Stan, 2026-12-20)
    and the notes that give his reading of a word or short phrase, credited by name with his book and page (w398);
 5. a table of Stan's lines, known by what it holds, anywhere but 0-data/1830/layers/layer-stan.tsv; and that table
    holding a chapter not on the list of finished chapters in layers.json, lacking one that is, or missing part of one
    (F68; editions/finished_chapters.py says how the list grows); the table of predicted lines (w454) holding a row
    of his or a chapter not on its own list, and his table holding a predicted row.
It tests itself on known cases first and refuses to run if one comes out wrong.
"""
import json, re, subprocess, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "editions"))
import finished_chapters

NAMES = [re.compile(p, re.I) for p in (
    r"^6-stan-edits/", r"^private/(?!README\.md$)", r"/private/", r"^research/(?!README\.md$)", r"(^|/)\.env(\.|$)",
    r"(^|/)gold[^/]*\.json$", r"(^|/)gold-study", r"(^|/)1830-base(/|\b)", r"(^|/)1830-parse-raw(/|\b)", r"(^|/)lever2(/|$)",
    r"(^|/)v1(-six-joins)?\.tsv$", r"(^|/)layer-(pause_phi|sentence|length|break_words)\b",
    r"(^|/)readings(?!-public-placed\.tsv$)[^/]*\.tsv$",
    r"skousen-breaks", r"(^|/)(parry|parallel_index|hardy_)", r"(^|/)lds-scriptures\.txt$", r"\.pdf$")]
SECRETS = re.compile(r"AIza[0-9A-Za-z_\-]{35}|\bsk[-_](?:ant-|live_|proj-)?[0-9A-Za-z_\-]{32,}|\bgh[pousr]_[0-9A-Za-z]{36}"
                     r"|-----BEGIN [A-Z ]*PRIVATE KEY-----")
# the concordance's packed book scripts (0-data/1830/search/book-N-<12 hex>.js, atu-method's build, which
# tests/accepted_content.py compares byte for byte with the named commit's build) are long base64 runs, where a key's shape
# turns up by chance (UD73's Alma script). Only in a file with that name whose whole text is the build's one form,
# SearchBook(N,"<base64>"); with the N of its name, a key's shape inside the run (base64 characters on both sides) is not
# taken for a key; one beside a quote still is. Any other file, ordinary code under such a name too, keeps the rule above
# (CodAM on 7cc1bd6 and 7349592)
PACKED = re.compile(r"^0-data/1830/search/book-(\d+)-[0-9a-f]{12}\.js$")
PACKED_BODY = re.compile(r'SearchBook\((\d+),"[0-9A-Za-z+/]*={0,2}"\);\n?')
B64 = "[0-9A-Za-z+/]"
SECRETS_PACKED = re.compile(SECRETS.pattern.replace("AIza[0-9A-Za-z_\\-]{35}", f"(?<!{B64})AIza[0-9A-Za-z_\\-]{{35}}|AIza[0-9A-Za-z_\\-]{{35}}(?!{B64})", 1))
assert SECRETS_PACKED.pattern.count("AIza") == 2 and SECRETS.pattern.count("AIza") == 1, "the packed key rule"
# a settings line that gives a password: the value has a digit, so a program's "api_key = os.environ" passes
PASSWORD = re.compile(r"""^\s*["']?(?:\w+[_-])?(?:password|passwd|pwd|secret|api[_-]?key|token)["']?\s*[:=]\s*["']?"""
                      r"""(?=[^\s"']*\d)[^\s"'<>{}$();]{8,}["']?,?\s*$""", re.I | re.M)
LAYERS = "0-data/1830/layers/"
# a table no view reads, cleared to stay: the v2 Clauses lines, kept beside the relative-clause lines (w388)
KEPT_TABLES = {"layer-clause.tsv"}
# his reading, and the two forms and the places in which it may stand: at most four words in quotation marks.
# The second form is for a phrase that the 1830 edition has twice and he has once
READING = re.compile(r"Skousen(?:['\u2019]s)?\s+(?:\w+\s+){0,3}?(?:reads?|readings?|has|prints|accepts|adopts|prefers)(?:\s+is)?:?\s*"
                     r"(?:[\"\u201c]|&quot;|&ldquo;|it once\b)", re.I)
WORDS = r"\u201c(?:[^\s\u201d]+ ?){1,4}\u201d"
KEPT = re.compile(rf"The 1830 edition prints {WORDS}(?:, and this text keeps it\. Royal Skousen[ ]reads {WORDS}"
                  r"| twice, and this text keeps it\. Royal Skousen[ ]reads it once)\.")
# w398: a note may give his reading of a word or short phrase, credited by name: at most four words, and his book and page
KEPT = re.compile(KEPT.pattern + rf"|Royal Skousen[ ]reads {WORDS}(?: for {WORDS})?(?: as a conjecture)? "
                  r"\(The Book of Mormon: The Earliest Text, Yale University Press, 2009, p\. \d+\)")
KEPT_IN = ("0-data/1830/notes/", "0-data/1830/pages/", "0-data/1830/reader/")

# in a file that holds only settings no program line can be meant, so there the value needs no digit
SETTINGS = re.compile(r"\.(ini|cfg|conf|toml|ya?ml|properties)$", re.I)
PASSWORD_THERE = re.compile(PASSWORD.pattern.replace(r"""(?=[^\s"']*\d)""", ""), re.I | re.M)


def faults(path, text, cleared):
    out = [f"private by name ({p.pattern})" for p in NAMES if p.search(path)]
    if path.lower().startswith(LAYERS) and path.lower().endswith(".tsv") and path[len(LAYERS):] not in cleared:
        out.append("a line table that no version in editions/layers.json names")
    name, body = PACKED.search(path), PACKED_BODY.fullmatch(text)
    packed = bool(name and body and name.group(1) == body.group(1))
    if (SECRETS_PACKED if packed else SECRETS).search(text) or (PASSWORD_THERE if SETTINGS.search(path) else PASSWORD).search(text):
        out.append("a key or password")
    if "skousen" in text.lower():
        plain = text.replace("\\u201c", "\u201c").replace("\\u201d", "\u201d")
        if READING.search(KEPT.sub("", plain) if path.startswith(KEPT_IN) else plain):
            out.append("a quoted reading of Skousen's outside the notes where the 1830 is kept")
    return out


def stan_faults(path, text):
    """F68: his lines are known by what the file holds, not by its name"""
    if path != LAYERS + "layer-stan.tsv" and path.lower().endswith((".tsv", ".csv", ".txt")) and finished_chapters.is_stan_table(text):
        return ["a table of Stan's lines outside 0-data/1830/layers/layer-stan.tsv"]
    return []


def calibrate():
    ok = {"layer-clause.tsv", "layer-stan.tsv"}
    note = "The 1830 edition prints \u201cxx\u201d, and this text keeps it. Royal Skousen " + "reads \u201c%s\u201d."
    book = " (The Book of Mormon: The Earliest Text, Yale University Press, 2009, p. 786)."
    w398 = "Royal Skousen " + "reads \u201c%s\u201d for \u201cfor\u201d as a conjecture" + book
    twice = "The 1830 edition prints \u201c%s\u201d twice, and this text keeps it. Royal Skousen " + "reads it once."
    page = "0-data/1830/pages/a.html"
    bad = [("6-stan-edits/a.txt", ""), ("private/x.md", ""), ("a/gold.json", ""), ("0-data/1830-base/1.txt", ""), (".env", ""),
           ("x/layer-sentence.tsv", ""), ("x/readings-private.tsv", ""), ("research/a.pdf", ""), ("x/v1.tsv", ""),
           (LAYERS + "layer-new.tsv", ""), ("a.js", "k='AIza" + "a" * 35 + "'"), ("a.py", "sk-ant-" + "b" * 40),
           ("backup/private/a.txt", ""), (".env.local", ""), (LAYERS + "layer-new.TSV", ""), ("a.tf", "k=AIza" + "a" * 35),
           ("a.js", "jOq7H" + "AIza" + "B6" * 18), ("0-data/1830/search/book-8-0123456789ab.js", "k='AIza" + "a" * 35 + "'"),
           ("0-data/1830/search/book-8-0123456789ab.js", 'SearchBook(8,"' + "AIza" + "a" * 35 + 'B6");'),
           ("0-data/1830/search/book-8-0123456789ab.js", 'SearchBook(8,"B6' + "AIza" + "a" * 35 + '");'),
           ("0-data/1830/search/book-8-x.js", 'SearchBook(8,"jOq7H' + "AIza" + "B6" * 18 + '");'),
           ("a/0-data/1830/search/book-8-0123456789ab.js", 'SearchBook(8,"jOq7H' + "AIza" + "B6" * 18 + '");'),
           # ordinary code under a book script's name, a second statement after the wrapper, and another book's number
           ("0-data/1830/search/book-8-0123456789ab.js", "var k='jOq7H" + "AIza" + "B6" * 18 + "';"),
           ("0-data/1830/search/book-8-0123456789ab.js", 'SearchBook(8,"jOq7H' + "AIza" + "B6" * 18 + '");fetch(1);'),
           ("0-data/1830/search/book-8-0123456789ab.js", 'SearchBook(9,"jOq7H' + "AIza" + "B6" * 18 + '");'),
           # a key with _ or - in it (not base64), inside a packed run (CodBM on 7349592)
           ("0-data/1830/search/book-8-0123456789ab.js", 'SearchBook(8,"jOq7H' + "AIza" + "B6" * 8 + "_x" + "B6" * 9 + '");'),
           ("0-data/1830/search/book-8-0123456789ab.js", 'SearchBook(8,"jOq7H' + "AIza" + "B6" * 8 + "-x" + "B6" * 9 + '");'),
           ("a.ini", "[db]\npassword" + " = hunter22x9\n"), ("b.ini", "password" + "=synthetic-only\n"),
           ("a.md", twice % "xx"), (page, twice % "a b c d e"), (page, "Royal Skousen " + "reads it once."),
           ("a.md", note % "yy"), (page, note % "a b c d e"), (page, "Royal Skousen " + "reads \u201cyy\u201d."),
           ("a.md", "Here Skousen's " + 'reading is "yy".'), ("a.md", w398 % "yy"), (page, w398 % "a b c d e"),
           (page, "Royal Skousen " + "reads \u201cyy\u201d" + book.replace("Yale", "Oxford")), (page, (note % "yy").replace("\u201c", "\\u201c") + " Skousen " + 'has "zz".')]
    good = [("private/README.md", ""), ("research/README.md", ""), ("x/readings-public-placed.tsv", ""), ("index.html", "task-list"),
            (LAYERS + "layer-clause.tsv", ""), (LAYERS + "layer-stan.tsv", ""), ("0-data/1830/pages/alma.html", "golden plates"), ("editions/layers.json", ""),
            ("a.py", "api_key = os.environ.get('KEY')"),
            # a key's shape inside the packed run of a concordance book script (UD73's Alma), after a letter or a + or /
            ("0-data/1830/search/book-8-0123456789ab.js", 'SearchBook(8,"jOq7H' + "AIza" + "B6" * 18 + '");\n'),
            ("0-data/1830/search/book-10-0123456789ab.js", 'SearchBook(10,"q+/' + "AIza" + "B6" * 18 + '/x==");'),
            ("a.yml", "token: ${{ secrets.X }}"),
            (page, twice % "x y z"), (page, note % "yy"), (page, w398 % "therefore"), ("0-data/1830/notes/n.tsv", w398 % "a b c d"),
            ("0-data/1830/notes/n.tsv", note % "a b c d"),
            (page, (note % "yy").replace("\u201c", "\\u201c").replace("\u201d", "\\u201d")),
            ("a.md", "Royal Skousen's work pointed to many of the places we checked.")]
    for p, t in bad:
        assert faults(p, t, ok), f"self-test: {p} must be refused"
    # F68, planted: a chapter not on the list (the pin may well be right: the list decides), and a listed one missing
    head = "word\tbook\tverse\tform\tbreak\tby\topens\n"
    table = head + "1\t1 Nephi\t1:1\tI\t1\tverse\t\n9\t1 Nephi\t2:1\tFor\t1\tverse\t\n"
    two, wt = ["1 Nephi 1", "1 Nephi 2"], "word\tbook\tverse\n1\t1 Nephi\t1:1\n9\t1 Nephi\t2:1\n20\t1 Nephi\t3:1\n"
    assert not finished_chapters.fault(table, two, wt), "self-test: the listed chapters must pass"
    assert finished_chapters.fault(table, two), "self-test: a table not checked against the words must be refused"
    assert "not finished: 1 Nephi 3" in finished_chapters.fault(table + "20\t1 Nephi\t3:1\tAnd\t1\tverse\t\n", two, wt), \
        "self-test: an unlisted chapter must be refused"
    assert "lacks finished chapters: 1 Nephi 2" in finished_chapters.fault(head + "1\t1 Nephi\t1:1\tI\t1\tverse\t\n", two, wt), \
        "self-test: a listed chapter that is missing must be refused"
    assert finished_chapters.fault(table, None, wt), "self-test: a table without a list must be refused"
    # ClAM's two (2026-12-23): the export copied elsewhere, and half of a listed chapter
    text = "word\tbook\tverse\tn\tstart\tend\tform\n1\t1 Nephi\t1:1\t1\t0\t1\tI\n2\t1 Nephi\t1:1\t2\t2\t7\tNephi\n" \
           "9\t1 Nephi\t2:1\t1\t0\t3\tFor\n"
    stan = head + "1\t1 Nephi\t1:1\tI\t1\tverse\t\n2\t1 Nephi\t1:1\tNephi\t1\tstan\t\n9\t1 Nephi\t2:1\tFor\t1\tverse\t\n"
    assert not finished_chapters.fault(stan, two, text), "self-test: whole listed chapters must pass"
    assert "not whole: 1 Nephi 1" in finished_chapters.fault(stan.replace("2\t1 Nephi\t1:1\tNephi\t1\tstan\t\n", ""), two, text), \
        "self-test: a listed chapter with rows missing must be refused"
    # w454: the predicted lines never pass as his, nor his as predicted
    drafted = stan.replace("\tstan\t", "\tpredicted\t")
    assert "rows by predicted" in finished_chapters.fault(drafted, two, text), \
        "self-test: predicted rows in Stan's table must be refused"
    assert not finished_chapters.predicted_fault(drafted, two, text), "self-test: a whole predicted table must pass"
    assert "rows by stan" in finished_chapters.predicted_fault(stan, two, text), \
        "self-test: Stan's rows in the predicted table must be refused"
    assert "not in the form" in finished_chapters.predicted_fault(drafted.replace("\t1\tpredicted\t", "\t1\tnone\t"), two, text), \
        "self-test: a break not by predicted inside a verse of the predicted table must be refused"
    assert "not in the form" in finished_chapters.fault(stan.replace("\t1\tstan\t", "\t2\tstan\t"), two, text), \
        "self-test: a break value other than 0 or 1 must be refused"
    assert stan_faults("export/layer-stan-next.tsv", stan), "self-test: Stan's lines outside layer-stan.tsv must be refused"
    assert stan_faults(LAYERS + "layer-other.tsv", stan), "self-test: Stan's lines in another table must be refused"
    assert not stan_faults(LAYERS + "layer-stan.tsv", stan) and not stan_faults("x/layer-iu.tsv", table), \
        "self-test: the table itself, and a table without his lines, must pass"
    for p, t in good:
        assert not faults(p, t, ok), f"self-test: {p} must pass"


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, check=True).stdout


def staged(names):
    """{name: text} as staged, read in one go; pictures and sound are not read"""
    names = [n for n in names if not re.search(r"\.(mp3|png|jpg|ico|zip|woff2?)$", n, re.I)]
    ask = "".join(f":{n}\n" for n in names).encode("utf-8")
    raw = subprocess.run(["git", "cat-file", "--batch"], input=ask, capture_output=True, check=True).stdout
    out, at = {}, 0
    for n in names:
        end = raw.index(b"\n", at)
        head = raw[at:end].split()
        assert len(head) == 3 and head[1] == b"blob", f"git could not read {n}"
        size = int(head[2])
        out[n] = raw[end + 1:end + 1 + size].decode("utf-8", "replace")
        at = end + size + 2
    return out


def main():
    calibrate()
    every = sys.argv[1:] == ["--all"]
    names = git("ls-files", "-z") if every else git("diff", "--cached", "--name-only", "--diff-filter=d", "-z")
    names = [n for n in names.decode("utf-8").split("\0") if n]
    cleared = {v["table"] for v in json.loads(git("show", ":editions/layers.json")).values()} | KEPT_TABLES
    text = staged(names)
    red = [f"  {n}: {f}" for n in names for f in faults(n, text.get(n, ""), cleared) + stan_faults(n, text.get(n, ""))]
    # F68: whenever his table, its list or the text could have changed, the table as staged against the list and the
    # words as staged, whatever layers.json marks it as
    stan, words = LAYERS + "layer-stan.tsv", "0-data/1830/text/words.tsv"
    if every or {stan, words, "editions/layers.json"} & set(names):
        entry = [v for v in json.loads(git("show", ":editions/layers.json")).values() if v.get("table") == "layer-stan.tsv"]
        bad = finished_chapters.fault(git("show", ":" + stan).decode("utf-8"), entry[0].get("chapters") if len(entry) == 1 else None,
                                      git("show", ":" + words).decode("utf-8"))
        if bad:
            red.append(f"  {stan}: {bad}")
    # w454: the predicted table, when layers.json names one, against its own list and the words, the same way
    for v in json.loads(git("show", ":editions/layers.json")).values():
        if v.get("reader") == "lines-predicted" and (every or {LAYERS + v["table"], words, "editions/layers.json"} & set(names)):
            bad = finished_chapters.predicted_fault(git("show", ":" + LAYERS + v["table"]).decode("utf-8"), v.get("chapters"),
                                                    git("show", ":" + words).decode("utf-8"))
            if bad:
                red.append(f"  {LAYERS + v['table']}: {bad}")
    if red:
        sys.exit("private wall: refused\n" + "\n".join(red))
    print(f"private wall: {len(names)} files, nothing private")


if __name__ == "__main__":
    main()
