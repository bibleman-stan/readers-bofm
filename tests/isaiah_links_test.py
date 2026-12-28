"""editions/isaiah_links.py on the citations of the Isaiah notes (F151, F159).

    python tests/isaiah_links_test.py [folder holding isaiah_links.py, default editions/]

  1. the forms ClWiki gave for F159 open where they should: Doctrine and Covenants and Joseph Smith–History at the verses
     on the Church's site (a range and one verse), Gill and the Pulpit Commentary at their chapter on Bible Hub;
  2. a reference after a name the file does not know stops, so it can never open a verse of another book (before F159,
     "Doctrine and Covenants 113:1-4" opened 2 Nephi 113:1), whatever white space comes between, and a book name inside
     a longer word is not that book ("NotIsaiah 2:3"; CodBM), and a list of verses in the Doctrine and Covenants or
     Joseph Smith–History stops too, since its address takes one run (CodAM);
  3. every citation in the committed tables links without stopping.
Exit 0 only if all three hold. Standard library only.
"""
import csv, importlib.util, io, pathlib, sys

HERE = pathlib.Path(__file__).resolve().parent.parent
folder = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "editions"
spec = importlib.util.spec_from_file_location("isaiah_links", folder / "isaiah_links.py")
L = importlib.util.module_from_spec(spec); spec.loader.exec_module(L)
C, H = "https://www.churchofjesuschrist.org/study/scriptures/", "https://biblehub.com/commentaries/"
bad = 0

def links(s):
    return {s[a:z]: u for a, z, u in L.spans(s, "2 Nephi")}

want = [("A. Barnes, \u201cNotes\u201d, Isaiah 11:1. Doctrine and Covenants 113:1-4", "Doctrine and Covenants 113:1-4",
         C + "dc-testament/dc/113?lang=eng&id=p1-p4#p1"),
        ("Doctrine and Covenants 113:1", "Doctrine and Covenants 113:1", C + "dc-testament/dc/113?lang=eng&id=p1#p1"),
        ("2 Nephi 27:9-10. Joseph Smith\u2013History 1:63-65", "Joseph Smith\u2013History 1:63-65",
         C + "pgp/js-h/1?lang=eng&id=p63-p65#p63"),
        ("J. Gill, \u201cExposition\u201d, Isaiah 49:16 (the wounds)", "J. Gill, \u201cExposition\u201d", H + "gill/isaiah/49.htm"),
        ("Pulpit Commentary, Isaiah 52:2. Doctrine and Covenants 113:9-10", "Pulpit Commentary", H + "pulpit/isaiah/52.htm"),
        ("2 Nephi 27:9-10. Joseph Smith\u2013History 1:63-65", "2 Nephi 27:9-10", "#2nephi-27-9")]
for s, text, url in want:
    got = links(s).get(text)
    if got != url: bad += 1; print(f"FAIL 1: {text!r} opens {got!r}, not {url!r}")
for s in ["Doctrine and Govenants 113:1-4", "Isaiah 1:1; Pearl Magazine 3:4", "Joseph Smith-History 1:63",
          "Joseph Smith-History  1:63", "Joseph Smith-History\t1:63", "NotIsaiah 2:3", "Isaiah  2:3", "Pearl Magazine  3:4",
          "Doctrine and Covenants 113:1, 5-6", "Doctrine and Covenants 113:1-4, 7-8", "11 Nephi 1:3",
          "Doctrine and Covenants 113:1,5-6", "Doctrine and Covenants 113:1,  5-6", "Joseph Smith\u2013History 1:63,65"]:
    try: L.spans(s, "2 Nephi"); bad += 1; print(f"FAIL 2: {s!r} did not stop")
    except SystemExit: pass
n = 0
for f in sorted((HERE / "0-data/1830/isaiah").glob("notes-*.tsv")):
    for r in csv.DictReader(io.StringIO(f.read_text("utf-8")), delimiter="\t", quoting=csv.QUOTE_NONE):
        n += 1
        try: L.spans(r["source"], r.get("book") or "2 Nephi")
        except SystemExit as e: bad += 1; print(f"FAIL 3: {f.name} {r['verse']}: {e}")
print(("PASS isaiah-links: " if not bad else f"{bad} FAIL: ") + f"{len(want)} forms, 14 that must stop, {n} citations in the tables")
sys.exit(1 if bad else 0)
