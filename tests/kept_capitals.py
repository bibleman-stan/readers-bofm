"""The capitals editions/sentence_caps.py keeps by name (its KEEP, F243) are kept on every page of a built site.

    python tests/kept_capitals.py <built site folder>

With punctuation hidden, the reader (text/*.html) lowers a sentence-opening capital through <span class="cap">W</span>
or a swap whose class holds "cap"; the Analysis pages (analysis/**/*.html) through <i class="cap">W</i> or a swap
<u class="sw ... cap">, also escaped inside the Compare pages' JSON strings. For every word in KEEP this test counts
its occurrences in those pages (there must be some, so it cannot pass on nothing) and fails on any that is marked to
be lowered. First run on UD76's live build, where the second "Rabbanah" of Alma 18:13 is lowered in 10 places (the
reader and 9 Analysis pages, Compare's among them): it must fail there. Standard library only.
"""
import importlib.util, pathlib, re, sys

HERE = pathlib.Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("sentence_caps", HERE / "editions" / "sentence_caps.py")
S = importlib.util.module_from_spec(spec); spec.loader.exec_module(S)
site = pathlib.Path(sys.argv[1])
pages = sorted(site.glob("text/*.html")) + sorted(site.glob("analysis/**/*.html"))
assert pages, f"no pages in {site}"
bad = 0
# the words this test requires on its own (CodBM's review of b5f9ced): a word named here is checked whether or not
# KEEP still holds it, and its leaving KEEP fails too, so deleting an exception cannot silence the check
REQUIRED = {"Rabbanah": "F243, Alma 18:13"}
for w in REQUIRED:
    if w not in S.KEEP:
        print(f"FAIL {w}: no longer in sentence_caps.KEEP ({REQUIRED[w]})"); bad += 1
for w in sorted(set(S.KEEP) | set(REQUIRED)):
    e = re.escape(w)
    seen = re.compile(rf"(?<![A-Za-z]){e}(?![A-Za-z])")
    # q: a quote as on the page, or escaped inside a JSON string (the Compare pages hold their verses so: \" and <\/)
    q = r'\\?"'
    low = re.compile(rf'<(span|i) class={q}cap{q}>{e}<\\?/\1>'                 # a plain word marked
                     rf'|<span class={q}cap swap[^"]*{q} data-orig={q}{e}\b'   # the reader's swap, lowered whole
                     rf'|<u class={q}sw[^"]*\bcap{q} data-m={q}[^"]*?{q}>{e}\b')  # the Analysis swap, lowered whole
    n, where = 0, []
    for p in pages:
        t = p.read_text(encoding="utf-8")
        n += len(seen.findall(t))
        where += [f"{p.relative_to(site).as_posix()}: ...{t[max(0, m.start() - 60):m.end() + 20]}..." for m in low.finditer(t)]
    if n == 0:
        print(f"FAIL {w}: not found on any page, so nothing was checked"); bad += 1
    elif where:
        print(f"FAIL {w}: lowered {len(where)} times, of {n} on the pages ({S.KEEP.get(w) or REQUIRED.get(w)})")
        for x in where[:20]:
            print("  " + x)
        bad += 1
    else:
        print(f"ok {w}: {n} on {len(pages)} pages, none lowered")
print("all passed" if not bad else f"{bad} failed")
sys.exit(1 if bad else 0)
