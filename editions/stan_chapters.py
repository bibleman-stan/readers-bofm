"""Stan's finished chapters onto the site in one command (w378, w379): from the table ClWiki hands over to the build.

    python editions/stan_chapters.py <layer-stan.tsv from ClWiki> <its SHA-256 as ClWiki gave it>

Checks the file's SHA-256 against the one given, copies it byte for byte to 0-data/1830/layers/layer-stan.tsv, writes
its pin and its list of finished chapters into editions/layers.json and the short pin into the layers README heading,
then runs make_1830.py and make_reader.py, which check every verse against the text. It prints the chapters that are new
to the site and those that left. It changes nothing else: if make_reader.py stops because the last published stamp is
not yet on editions/earlier-releases.json, put it there by hand (w405) and run this again. Commit the result in one
commit that names ClWiki's message.

Why it stays: Stan's chapters come in batches, and each batch must change table, pin and list together (F68); one
command keeps them from drifting apart. Standard library only.
"""
import hashlib, json, re, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
from finished_chapters import chapters_in, fault  # noqa: E402

TABLE = ROOT / "0-data/1830/layers/layer-stan.tsv"
LAYERS = HERE / "layers.json"
README = ROOT / "0-data/1830/layers/README.md"


def order(names):
    def key(n):
        book, ch = n.rsplit(" ", 1)
        return (book, int(ch))
    return sorted(names, key=key)


def main(src, want):
    data = Path(src).read_bytes()
    got = hashlib.sha256(data).hexdigest()
    if got != want.lower():
        sys.exit(f"stopped: the file's SHA-256 is {got}, not the {want} given")
    text = data.decode("utf-8")
    chapters = order(chapters_in(text))
    bad = fault(text, chapters, (ROOT / "0-data/1830/text/words.tsv").read_text(encoding="utf-8"))
    if bad:
        sys.exit(f"stopped: {bad}")

    layers = LAYERS.read_text(encoding="utf-8")
    entry = re.search(r'"stan": \{.*?\n \}', layers, re.S)
    assert entry, "no stan entry in layers.json"
    # the chapters on the site: the list as committed (a run stopped after writing the list must not hide them)
    shown = subprocess.run(["git", "show", "HEAD:editions/layers.json"], cwd=ROOT, capture_output=True,
                           encoding="utf-8", check=True)
    old_list = json.loads(shown.stdout)["stan"]["chapters"]
    new = entry[0]
    new, n1 = re.subn(r'"sha256": "[0-9a-f]{64}"', f'"sha256": "{got}"', new)
    new, n2 = re.subn(r'"chapters": \[[^\]]*\]', '"chapters": ' + json.dumps(chapters, ensure_ascii=False), new)
    assert (n1, n2) == (1, 1), "the stan entry's pin and list"
    LAYERS.write_text(layers.replace(entry[0], new), encoding="utf-8", newline="\n")

    readme = README.read_text(encoding="utf-8")
    readme, n = re.subn(r"## layer-stan\.tsv \([0-9a-f]{8}\)", f"## layer-stan.tsv ({got[:8]})", readme)
    assert n == 1, "the layers README heading"
    README.write_bytes(readme.encode("utf-8"))
    TABLE.write_bytes(data)

    for gen in ("make_1830.py", "make_reader.py"):
        r = subprocess.run([sys.executable, str(HERE / gen)], cwd=ROOT)
        if r.returncode:
            sys.exit(f"stopped: {gen} exited {r.returncode}")

    rows = text.count("\n") - 1
    verses = len({tuple(r.split("\t")[1:3]) for r in text.splitlines()[1:] if r.strip()})
    print(f"layer-stan.tsv {got[:8]}: {rows} rows, {verses} verses, {len(chapters)} chapters")
    print("new to the site:", ", ".join(c for c in chapters if c not in old_list) or "none")
    print("left the site:", ", ".join(c for c in old_list if c not in chapters) or "none")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
