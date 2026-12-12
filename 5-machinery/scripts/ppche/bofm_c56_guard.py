"""Privacy layer for the C5/C6a Book of Mormon driver (design v3 section 6). No reader is called here.

  redirect_fds(run_dir)      stdout AND stderr (file descriptors 1 and 2, so a C-level or child write too) go to files in the private run
                             folder, BEFORE the driver imports anything that could print. Nothing reaches the session transcript.
  run_guarded(main, run_dir, current_item)
                             catches BaseException; the only thing written to the (redirected) stderr is the exception CLASS NAME and the
                             current item id (or "no-item"). No message, no traceback, no argument text.
  emit_counts(d, keys, path) writes a counts file only if the key set is exactly `keys` and every value is an int or float (bool refused).
  assign_ids(items, seed)    shuffles with a seeded generator, THEN numbers q000001.. in drawn order; the id carries no corpus order. The
                             id-to-verse map is returned for the caller to write to a private file; it is never printed.
  ItemTable                  a dict by item id whose miss raises a bare LookupError with no key, so a verse reference cannot leak through
                             a KeyError message.

selftest() plants a secret string in an exception message, in a stdout write and in a raw fd-2 write inside a child process, and requires
that none of it reaches the child's captured stdout/stderr or the class-name log; a mutation (calling main unguarded) must leak.
"""
import os, sys, random, subprocess, tempfile
from pathlib import Path

SECRET = "PLANTED-SECRET-verse-ref-1-Nephi-3-7"


def redirect_fds(run_dir):
    run_dir = Path(run_dir)
    run_dir.mkdir(parents=True, exist_ok=True)
    out = os.open(str(run_dir / "stdout.log"), os.O_WRONLY | os.O_CREAT | os.O_APPEND)
    err = os.open(str(run_dir / "stderr.log"), os.O_WRONLY | os.O_CREAT | os.O_APPEND)
    sys.stdout.flush(); sys.stderr.flush()
    os.dup2(out, 1); os.dup2(err, 2)
    os.close(out); os.close(err)
    sys.stdout = open(1, "w", encoding="utf-8", closefd=False)
    sys.stderr = open(2, "w", encoding="utf-8", closefd=False)


def run_guarded(main, run_dir, current_item=lambda: None):
    redirect_fds(run_dir)
    try:
        main()
        return 0
    except BaseException as e:                       # noqa: BLE001: reduced to the class name on purpose
        item = current_item()
        sys.stderr.write(f"{type(e).__name__} item={item if item is not None else 'no-item'}\n")
        sys.stderr.flush()
        return 1


def emit_counts(d, keys, path):
    if set(d) != set(keys):
        raise ValueError("counts: key set differs")            # no key text in the message
    for k, v in d.items():
        if isinstance(v, bool) or not isinstance(v, (int, float)):
            raise TypeError("counts: a value is not a number")
    Path(path).write_text("\n".join(f"{k}\t{d[k]}" for k in keys) + "\n", encoding="utf-8")


def assign_ids(items, seed):
    """items: list of (verse_key, payload). -> ([(id, payload)], {id: verse_key}); ids are numbered after the shuffle."""
    order = list(range(len(items)))
    random.Random(seed).shuffle(order)
    rows, vmap = [], {}
    for n, j in enumerate(order, 1):
        qid = f"q{n:06d}"
        rows.append((qid, items[j][1]))
        vmap[qid] = items[j][0]
    return rows, vmap


class ItemTable(dict):
    def __missing__(self, key):
        raise LookupError()


_CHILD = r'''
import sys, os
sys.path.insert(0, {here!r})
import bofm_c56_guard as g
def main():
    print({secret!r})
    os.write(2, {secret!r}.encode())
    raise ValueError({secret!r})
if {guard!r}:
    sys.exit(g.run_guarded(main, {run!r}, lambda: "q000007"))
main()
'''


def _child(guard, run):
    code = _CHILD.format(here=str(Path(__file__).resolve().parent), secret=SECRET, guard=guard, run=str(run))
    p = subprocess.run([sys.executable, "-I", "-c", code], capture_output=True, text=True)
    return p.stdout + p.stderr


def selftest():
    with tempfile.TemporaryDirectory() as d:
        # guarded: nothing of the secret on the child's own streams, and the class-name log carries the class and the item id only
        seen = _child(True, Path(d) / "g")
        assert SECRET not in seen, "guard leaked to the session streams"
        log = (Path(d) / "g" / "stderr.log").read_text(encoding="utf-8")
        assert "ValueError item=q000007" in log, "guard did not log the class and the item id"
        assert "Traceback" not in log, "guard logged a traceback"
        # mutation: unguarded main must leak, or the test could not tell
        leaked = _child(False, Path(d) / "u")
        assert SECRET in leaked, "mutation (unguarded) did not leak: the leak test is blind"
        # counts allow-list
        emit_counts({"a": 1, "b": 2.5}, ["a", "b"], Path(d) / "c.txt")
        for bad in ({"a": 1}, {"a": 1, "b": "x"}, {"a": 1, "b": True}, {"a": 1, "b": 2, "c": 3}):
            try:
                emit_counts(bad, ["a", "b"], Path(d) / "c2.txt")
            except (ValueError, TypeError):
                continue
            raise AssertionError("emit_counts accepted a bad table")
        # ids: assigned after the shuffle, no corpus order, deterministic, map is the only link
        items = [(f"v{i}", i) for i in range(500)]
        r1, m1 = assign_ids(items, 5)
        r2, m2 = assign_ids(items, 5)
        assert r1 == r2 and m1 == m2, "ids not deterministic for a seed"
        assert [p for _q, p in r1] != list(range(500)), "ids follow corpus order"
        assert sorted(m1) == [f"q{n:06d}" for n in range(1, 501)]
        # a lookup miss carries no key
        t = ItemTable({"q000001": 1})
        try:
            t["PLANTED-KEY"]
        except LookupError as e:
            assert "PLANTED-KEY" not in str(e) and not e.args
        else:
            raise AssertionError("ItemTable miss did not raise")
    return True


if __name__ == "__main__":
    print("guard selftest", selftest())
