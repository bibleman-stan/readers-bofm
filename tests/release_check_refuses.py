"""editions/reader_release.py must pass the reader as built and refuse each broken copy (exit 1), also under python -O.

    python tests/release_check_refuses.py <reader folder> <work folder> [checker]     # exit 0 when every case is as expected

The reader folder holds index.html, sw.js, text/ and data/ (0-data/1830/reader, or an assembled site). The checker is
this checkout's editions/reader_release.py unless another is named (an older one, to show what it let through).
"""
import shutil, subprocess, sys, pathlib, re
SRC = pathlib.Path(sys.argv[1]); S = pathlib.Path(sys.argv[2])
CHECK = pathlib.Path(sys.argv[3]) if len(sys.argv) > 3 else pathlib.Path(__file__).resolve().parents[1] / "editions/reader_release.py"

WRONG = []

def run(folder, opt):
    cmd = [sys.executable, "-X", "utf8"] + (["-O"] if opt else []) + [str(CHECK), str(folder)]
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
    return r.returncode, (r.stdout + r.stderr).strip().splitlines()[-1:]

def case(name, breaker, reason=None):
    """reason: words the refusal must contain, so a copy refused for some other fault does not count"""
    d = S / f"neg3-{name}"
    if d.exists(): shutil.rmtree(d)
    d.mkdir(parents=True)
    for part in ("index.html", "sw.js", "text", "data"):
        (shutil.copytree if (SRC / part).is_dir() else shutil.copyfile)(SRC / part, d / part)
    if breaker: breaker(d)
    for opt in (False, True):
        code, last = run(d, opt)
        want = 0 if breaker is None else 1
        right = code == want and (reason is None or any(reason in line for line in last))
        if not right: WRONG.append(f"{name} {'-O' if opt else ''}")
        print(f"{'ok  ' if right else 'FAIL'} {name:14} {'-O' if opt else '  '} exit {code}  {last}")
    shutil.rmtree(d)

stamp = re.search(r"VERSION = '([0-9a-f]{10})'", (SRC / "sw.js").read_text(encoding="utf-8")).group(1)
print("stamp", stamp)

def book_byte(d):
    p = d / "text/jarom.html"; b = bytearray(p.read_bytes()); b[-20] ^= 1; p.write_bytes(bytes(b))
def page_stamp(d):
    p = d / "index.html"; t = p.read_text(encoding="utf-8")
    assert t.count(stamp) == 2; p.write_text(t.replace(f"'?v={stamp}'", "'?v=RELEASE'", 1), encoding="utf-8", newline="\n")
def worker_stamp(d):
    p = d / "sw.js"; t = p.read_text(encoding="utf-8")
    p.write_text(t.replace(f"VERSION = '{stamp}'", "VERSION = '0123456789'"), encoding="utf-8", newline="\n")

def page_crlf(d):
    p = d / "index.html"; b = p.read_bytes(); assert b"\r\n" not in b; p.write_bytes(b.replace(b"\n", b"\r\n"))

def no_container(d):
    p = d / "index.html"; t = p.read_text(encoding="utf-8"); assert t.count('id="scripture-content"') == 1
    p.write_text(t.replace('id="scripture-content"', 'id="scripture"'), encoding="utf-8", newline="\n")

def no_closing_tag(d):
    p = d / "index.html"; t = p.read_text(encoding="utf-8"); assert t.rstrip().endswith("</html>")
    p.write_text(t.rstrip()[:-len("</html>")], encoding="utf-8", newline="\n")
def earlier_literal(d):
    p = d / "index.html"; t = p.read_text(encoding="utf-8")
    p.write_text(t.replace("</body>", "<!-- 8514a019c6 --></body>", 1), encoding="utf-8", newline="\n")

case("unbroken", None)
case("no-closing-tag", no_closing_tag, "closing tag")
case("earlier-literal", earlier_literal, "earlier stamps written out")
case("no-container", no_container, "containers")
case("page-crlf", page_crlf, "hash")
case("book-byte", book_byte, "hashes differ from the files")
case("page-stamp", page_stamp, "two stamps")
case("worker-stamp", worker_stamp, "two stamps")
print("all as expected" if not WRONG else "FAILED: " + ", ".join(WRONG))
sys.exit(1 if WRONG else 0)
