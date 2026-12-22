"""Whether a reader release agrees with itself (w405, point 8): the 17 files the page and the worker check, their hashes as
written in both, the page's two stamps and the worker's, and the hash the worker keeps the page by.

    python editions/reader_release.py <folder>     # a folder with index.html, sw.js, text/ and data/: 0-data/1830/reader or _site

make_reader.py runs it on what it writes; the publishing workflow runs it on the assembled site right before the upload.
It raises errors of its own, never assert, so python -O cannot skip it. Standard library only.
"""
import hashlib, json, re, sys
from pathlib import Path

EARLIER = Path(__file__).resolve().parent / "earlier-releases.json"

BOOKS = ["1nephi", "2nephi", "jacob", "enos", "jarom", "omni", "words-of-mormon", "mosiah", "alma", "helaman",
         "3nephi", "4nephi", "mormon", "ether", "moroni"]


class ReleaseError(Exception):
    pass


def need(condition, what):
    if not condition:
        raise ReleaseError(what)


def check(folder):
    folder = Path(folder)
    # read as bytes: read_text() would turn CRLF into LF, and a page with changed line endings would pass here but fail the
    # worker, which hashes the page as served (CodPipe)
    page, worker = ((folder / n).read_bytes().decode("utf-8") for n in ("index.html", "sw.js"))
    found = re.search(r"const VERSION = '([0-9a-f]{10})'", worker)
    need(found, "sw.js: no stamp")
    stamp = found[1]
    need(worker.count(stamp) == 1, "sw.js: the stamp stands once")
    need(page.count(stamp) == 2 and page.count(f"'?v={stamp}'") == 1 and page.count(f"var THIS_RELEASE = '{stamp}'") == 1,
         "index.html: the page's two stamps are not the worker's")
    # the worker shows a newer release's page only if both containers are there and the closing tag ends it (sw.js, whole())
    need('id="scripture-content"' in page and 'id="book-content-container"' in page, "index.html: the two containers")
    need(re.search(r"</html>\s*$", page, re.I), "index.html: the closing tag does not end the page")
    # no earlier stamp stands in the page as it is: a published worker would keep a page cut short that holds its stamp
    earlier = json.loads(EARLIER.read_text(encoding="utf-8"))["stamps"]
    named = [s for s in earlier if s in page]
    need(not named, f"index.html: earlier stamps written out: {', '.join(named)}")
    files = [folder / "text" / f"{b}.html" for b in BOOKS] + [folder / "data" / f"{n}_index.json" for n in ("search", "stem")]
    on_disk = {f.name: hashlib.sha256(f.read_bytes()).hexdigest() for f in files}
    need(len(on_disk) == 17, "the 17 checked files")
    for name, text in (("index.html", page), ("sw.js", worker)):
        listed = re.search(r"SHA256 = (\{[^}]*\})", text)
        need(listed and json.loads(listed[1]) == on_disk, f"{name}: the hashes differ from the files")
    kept = re.search(r"PAGE_SHA256 = '([0-9a-f]{64})'", worker)
    need(kept and kept[1] == hashlib.sha256(page.replace(stamp, "RELEASE").encode("utf-8")).hexdigest(),
         "sw.js: the page's hash")
    return stamp


if __name__ == "__main__":
    try:
        print("reader release", check(sys.argv[1]), "agrees with itself: 17 files, the stamps, the page's hash")
    except (ReleaseError, OSError) as error:
        print("::error::reader release:", error)
        sys.exit(1)
