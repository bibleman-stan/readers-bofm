"""editions/stan_chapters.py, the step that puts Stan's finished chapters on the site, run on a copy of what it touches.

    python tests/stan_chapters_test.py [folder holding stan_chapters.py and finished_chapters.py, default editions/]

In a new git repository in the temp folder: layers.json, the layers README, words.tsv and Stan's table as committed, with
the last chapter of the table taken off the committed list, as if ClWiki had just sent it. The two generators are
replaced by stand-ins that do nothing; the generators have their own checks. Then:
  1. the whole table passes, and the chapter taken off is named as new;
  2. the same table run again names it again (the list is read as committed, not as the first run left it);
  3. a table with one chapter cut short stops, says why, and changes nothing;
  4. a table whose SHA-256 is not the one given stops and changes nothing.
Exit 0 only if all four hold. Standard library only.
"""
import contextlib, hashlib, importlib.util, io, json, pathlib, shutil, subprocess, sys, tempfile

REPO = pathlib.Path(__file__).resolve().parents[1]
CODE = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else REPO / "editions"
failed = []


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what)
    if not ok:
        failed.append(what)


def run(mod, table, sha):
    out = io.StringIO()
    try:
        with contextlib.redirect_stdout(out):
            mod.main(str(table), sha)
        return 0, out.getvalue()
    except SystemExit as e:
        return 1, out.getvalue() + str(e.code)
    except Exception as e:    # an assert or a crash is a stop without a reason given
        return 2, out.getvalue() + f"{type(e).__name__}: {e}"


with tempfile.TemporaryDirectory() as tmp:
    root = pathlib.Path(tmp)
    ed, layers_dir, text_dir = root / "editions", root / "0-data/1830/layers", root / "0-data/1830/text"
    for d in (ed, layers_dir, text_dir):
        d.mkdir(parents=True)
    for name in ("stan_chapters.py", "finished_chapters.py"):
        shutil.copyfile(CODE / name, ed / name)
    for name in ("make_1830.py", "make_reader.py"):
        (ed / name).write_text("", encoding="utf-8")
    shutil.copyfile(REPO / "0-data/1830/text/words.tsv", text_dir / "words.tsv")
    shutil.copyfile(REPO / "0-data/1830/layers/README.md", layers_dir / "README.md")
    full = (REPO / "0-data/1830/layers/layer-stan.tsv").read_bytes()
    layers = json.loads((REPO / "editions/layers.json").read_text(encoding="utf-8"))
    shown = layers["stan"]["chapters"]
    newest = shown[-1]
    layers["stan"]["chapters"] = shown[:-1]
    (ed / "layers.json").write_text(json.dumps(layers, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    lines = full.decode("utf-8").splitlines(keepends=True)
    book, ch = newest.rsplit(" ", 1)
    in_newest = lambda l: l.split("\t")[1:2] == [book] and l.split("\t")[2].startswith(ch + ":")    # word, book, verse, ...
    (layers_dir / "layer-stan.tsv").write_text("".join(l for l in lines if not in_newest(l)), encoding="utf-8", newline="")
    git = lambda *a: subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *a], cwd=root, check=True,
                                    capture_output=True)
    git("init", "-q")
    git("add", "-A")
    git("commit", "-q", "-m", "as published")

    spec = importlib.util.spec_from_file_location("stan_chapters", ed / "stan_chapters.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    whole = root / "whole.tsv"
    whole.write_bytes(full)
    sha = hashlib.sha256(full).hexdigest()
    rc, said = run(mod, whole, sha)
    check(rc == 0 and f"new to the site: {newest}" in said, f"1. the whole table passes and names {newest} as new")
    check((layers_dir / "layer-stan.tsv").read_bytes() == full, "   the table is copied byte for byte")
    rc, said = run(mod, whole, sha)
    check(rc == 0 and f"new to the site: {newest}" in said, f"2. run again, {newest} is still named as new")

    before = {p: p.read_bytes() for p in (ed / "layers.json", layers_dir / "README.md", layers_dir / "layer-stan.tsv")}
    last = max(i for i, l in enumerate(lines) if in_newest(l))
    short = root / "short.tsv"
    short.write_text("".join(lines[:last] + lines[last + 1:]), encoding="utf-8", newline="")
    rc, said = run(mod, short, hashlib.sha256(short.read_bytes()).hexdigest())
    check(rc == 1 and "not whole" in said, "3. a chapter cut short stops, with the reason: " + said.strip().splitlines()[-1])
    check(all(p.read_bytes() == b for p, b in before.items()), "   and changes nothing")
    rc, said = run(mod, whole, "0" * 64)
    check(rc == 1 and "SHA-256" in said, "4. a SHA-256 that is not the file's stops")
    check(all(p.read_bytes() == b for p, b in before.items()), "   and changes nothing")

print(f"{len(failed)} FAILED" if failed else "all passed")
sys.exit(1 if failed else 0)
