"""F33: display_only.py's own test (CodAM's third safeguard, 2026-12-28 10:06Z: "planted changes that must be rejected,
including executable changes disguised as label edits"). Each plant is made in the text of this checkout's own files and
must come out FULL; each true display change must come out allowed, with font-late for spacing. Then three commits of the
history, each a known code or data change, must come out FULL. No browser, no build.
    py -3 -X utf8 tests/display_only_test.py
Why it stays: a classifier that lets one disguised code change through would send a code change by the short run."""
import subprocess, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import display_only as d

ROOT = Path(__file__).resolve().parent.parent
READER = (ROOT / "editions/reader.html").read_text(encoding="utf-8")
MAKE = (ROOT / "editions/make_1830.py").read_text(encoding="utf-8")
RELEASES = (ROOT / "editions/earlier-releases.json").read_text(encoding="utf-8")
failed = 0


def sub(text, old, new):
    assert text.count(old) == 1, f"the plant's anchor is not there once: {old[:60]!r}"
    return text.replace(old, new)


def expect(name, path, old, new, allowed, kinds=None, status="M"):
    global failed
    try:
        got, _ = d.classify_file(path, status, old, new)
        verdict, why = "allowed", ", ".join(sorted(got)) or "-"
    except d.Full as e:
        verdict, why, got = "FULL", str(e), None
    good = (verdict == "allowed") == allowed and (kinds is None or got == kinds)
    failed += not good
    print(("ok   " if good else "FAIL ") + f"{name}: {verdict} ({why})")


R = "editions/reader.html"
# ---- planted: each must be FULL -------------------------------------------------------------------------------------
expect("a label the code compares in lower case (Medium -> Compact; markSize)", R, READER,
       sub(READER, '<span class="label">Medium</span>', '<span class="label">Compact</span>'), False)
expect("a custom property with capitals used for a height", R,
       "<style>.a{--Row-H:10px}.b{height:var(--Row-H)}</style><p>x</p>",
       "<style>.a{--Row-H:12px}.b{height:var(--Row-H)}</style><p>x</p>", False)
expect("a custom property used in an inline style", R,
       '<style>.a{--h:10px}</style><div style="height:var(--h)">x</div>',
       '<style>.a{--h:12px}</style><div style="height:var(--h)">x</div>', False)
expect("a custom property used through VAR( for a height", R,
       "<style>.a{--Ink:1px;border:var(--Ink) solid;height:VAR(--Ink)}</style><p>x</p>",
       "<style>.a{--Ink:2px;border:var(--Ink) solid;height:VAR(--Ink)}</style><p>x</p>", False)
expect("a custom property with no use found", R, "<style>.a{--q:1px}</style><p>x</p>", "<style>.a{--q:2px}</style><p>x</p>", False)
expect("a word in the code that looks like a label (the strip's Close button)", R, READER,
       sub(READER, "x.textContent='Close'", "x.textContent='Shut'"), False)
expect("a comment inside a script", R, READER,
       sub(READER, "var x=document.createElement('button');", "var x=document.createElement('button');/* label */"), False)
expect("an onclick attribute", R, READER,
       sub(READER, "onclick=\"window.scrollTo({top:0, behavior:'smooth'}); return false;\"",
           "onclick=\"window.scrollTo({top:0}); return false;\""), False)
expect("a title that smuggles in an onclick", R, READER,
       sub(READER, 'title="Back to top">', 'title="Back to top" onclick="history.back()">'), False)
expect("a class changed beside a label", R, READER,
       sub(READER, 'id="back-to-top" onclick', 'id="back-to-top" class="hidden" onclick'), False)
expect("display:none on a control's rule", R, READER, sub(READER, "  .float-nav {\n", "  .float-nav {\n    display: none;\n")
       if "  .float-nav {\n" in READER else sub(READER, "  .float-nav {\r\n", "  .float-nav {\r\n    display: none;\r\n"), False)
expect("opacity on the Modern words", R, READER,
       sub(READER, "    text-underline-offset: 3px;\n  }\n  /* High", "    text-underline-offset: 3px;\n    opacity: 0;\n  }\n  /* High")
       if "    text-underline-offset: 3px;\n  }\n  /* High" in READER else
       sub(READER, "    text-underline-offset: 3px;\r\n  }\r\n  /* High",
           "    text-underline-offset: 3px;\r\n    opacity: 0;\r\n  }\r\n  /* High"), False)
expect("a selector changed", R, READER, sub(READER, "body.light-mode.aid-active .swap{", "body.light-mode .swap{"), False)
expect("a CSS rule added", R, READER, sub(READER, "<style>.heading-1830{", "<style>.verse{color:red}.heading-1830{"), False)
expect("a custom property the code sets (--font-size)", R, READER,
       sub(READER, "    --font-size: 17px;", "    --font-size: 18px;"), False)
expect("a label whose old words the code looks for", R,
       "<div aria-label=\"Select a verse\"></div><script>if(t==='Select a verse')go()</script>",
       "<div aria-label=\"Pick a verse\"></div><script>if(t==='Select a verse')go()</script>", False)
expect("a tag added inside a label's text", R, READER,
       sub(READER, "<!-- Back to top button -->", "<!-- Back to top button --><b>Top</b>"), False)
expect("a script added", R, READER, sub(READER, "<!-- Back to top button -->", "<script>alert(1)</script><!-- Back to top button -->"),
       False)
expect("the generator's code (make_1830.py)", "editions/make_1830.py", MAKE,
       sub(MAKE, 'OUT = DATA / "pages"', 'OUT = DATA / "pages2"'), False)
expect("a script constant of the generator (THEME_SCRIPT)", "editions/make_1830.py", MAKE,
       sub(MAKE, 'THEME_SCRIPT = """<script>(function(){', 'THEME_SCRIPT = """<script>(function(){alert(1);'), False)
expect("TAG_STYLE made to carry a script", "editions/make_1830.py", MAKE,
       sub(MAKE, '.w.on{background:#f4e3b2;color:#1f1d1a}</style>"""',
           '.w.on{background:#f4e3b2;color:#1f1d1a}</style><script>alert(1)</script>"""'), False)
expect("display in the Analysis CSS", "editions/make_1830.py", MAKE,
       sub(MAKE, "a{color:var(--accent)}", "a{color:var(--accent);display:none}"), False)
expect("the offline worker", "editions/sw.js", "const A = 1;", "const A = 2;", False)
expect("a data table", "editions/modern-1830.tsv", "a\tb\n", "a\tc\n", False)
expect("the text", "0-data/1830/text/words.tsv", "a\n", "b\n", False)
expect("a reader book", "0-data/1830/reader/text/enos.html", "a", "b", False)
expect("a built page without --rebuild", "0-data/1830/pages/alma.html", "a", "b", False)
expect("the built reader without --rebuild", "0-data/1830/reader/index.html", "a", "b", False)
expect("a browser test", "tests/browser/keys.mjs", "a", "b", False)
expect("publishing", ".github/workflows/pages.yml", "a", "b", False)
expect("the commit check", "checks/private_wall.py", "a", "b", False)
expect("a file added", "editions/new.css", None, "a{color:red}", False, status="A")
expect("a file deleted", "README.md", "a", None, False, status="D")
expect("the release list changed in its middle", "editions/earlier-releases.json", RELEASES,
       RELEASES.replace('"1fbd7bfc01"', '"0000000000"', 1), False)
expect("an unknown file", "manifest.json", "{}", '{"a":1}', False)
# ---- true display changes: each must be allowed ---------------------------------------------------------------------
expect("a visible label text", R, READER, sub(READER, '<div class="verse-popover-subtitle">Select a verse:</div>',
                                             '<div class="verse-popover-subtitle">Choose a verse:</div>'), True, {"text"})
expect("a placeholder", R, READER, sub(READER, 'placeholder="Search..."', 'placeholder="Search the text..."'), True, {"text"})
expect("an aria-label", R, READER, sub(READER, 'aria-label="Search the text"', 'aria-label="Search the 1830 text"'), True,
       {"text"})
expect("a colour", R, READER, sub(READER, "body.light-mode.aid-active .swap{color:#3a7a92 !important}",
                                  "body.light-mode.aid-active .swap{color:#2a6a82 !important}"), True, {"paint"})
expect("a colour custom property used only for colour (--text-dim)", R, READER,
       sub(READER, "    --text-dim: #8899aa;", "    --text-dim: #8a9bab;"), True, {"paint"})
expect("a font size (spacing: font-late)", R, READER, sub(READER, "opacity:.65;font-size:.9em;", "opacity:.65;font-size:.92em;"),
       True, {"spacing"})
expect("a comment in the markup", R, READER, sub(READER, "<!-- Back to top button -->", "<!-- the Back to top button -->"),
       True, set())
expect("a colour in the Analysis CSS", "editions/make_1830.py", MAKE, sub(MAKE, "--dim:#8899aa;", "--dim:#8a9bab;"), True,
       {"paint"})
expect("TAG_STYLE's colour", "editions/make_1830.py", MAKE,
       sub(MAKE, ".w.on{background:#f4e3b2;color:#1f1d1a}</style>", ".w.on{background:#f0dfae;color:#1f1d1a}</style>"), True, {"paint"})
expect("the last release put at the top of the list", "editions/earlier-releases.json", RELEASES,
       RELEASES.replace('"stamps": [', '"stamps": [\n  "abcdef0123",', 1), True, set())
expect("the README", "README.md", "a", "b", True, set())
expect("a custom property with capitals used only for a colour", R,
       "<style>.a{--Ink:#111}.b{color:var(--Ink)}</style><p>x</p>",
       "<style>.a{--Ink:#222}.b{color:var(--Ink)}</style><p>x</p>", True, {"paint"})
expect("a test record", "tests/evidence/x/README.md", "a", "b", True, set())

# ---- whole commits from the history: code and data changes, all FULL -----------------------------------------------
for old, new, what in (("5fb9979", "61f663e", "F140 + F103, code"), ("af2c88b", "fbf6133", "F21, a button and its code"),
                       ("817e442", "5fb9979", "Modern table 11, data")):
    try:
        lines, ok, _ = d.classify(old, new)
    except subprocess.CalledProcessError:
        print(f"FAIL {what}: {old}..{new} not in this checkout")
        failed += 1
        continue
    good = not ok
    failed += not good
    print(("ok   " if good else "FAIL ") + f"{what} ({old}..{new}): {'FULL' if not ok else 'DISPLAY-ONLY'}; "
          + "; ".join(l for l in lines if l.startswith("FULL"))[:160])

# ---- a source of the build changed, the built files did not (found by the --rebuild trial, case C) ------------------
real_git, real_show = d.git, d.show
d.git = lambda *a, **k: b"M\teditions/reader.html\n" if a[0] == "diff" else real_git(*a, **k)
d.show = lambda rev, path: READER if rev == "old" else sub(READER, "opacity:.65;font-size:.9em;", "opacity:.65;font-size:.92em;")
try:
    lines, ok, _ = d.classify("old", "new")
finally:
    d.git, d.show = real_git, real_show
failed += ok
print(("FAIL " if ok else "ok   ") + "reader.html changed, nothing rebuilt: " + ("DISPLAY-ONLY" if ok else "FULL"))

print(f"{failed} FAILED" if failed else "all passed")
sys.exit(1 if failed else 0)
