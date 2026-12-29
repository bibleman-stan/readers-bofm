# The short run's check that a test subset gave every result it must, by width and name (CodBM, 2026-12-28): ONLY can
# pick no case, or a case can stop at one width, and the test still print "all passed".
#   py -3 -X utf8 tests/expect_results.py <the test's log> <list of expected results: width, a tab, the name>
# Each (width, name) must be given as many times as listed, no more and no fewer, with ok or FAIL; any result not
# listed fails too. Exit 0 only if the log gives exactly the list.
import re, sys
from collections import Counter

RESULT = re.compile(r"^(ok|FAIL) +(\d+) px, (.*?)(?: \| .*)?$")
want = Counter(tuple(l.rstrip("\n").split("\t", 1)) for l in open(sys.argv[2], encoding="utf-8")
               if l.strip() and not l.startswith("#"))
got = Counter()
for line in open(sys.argv[1], encoding="utf-8"):
    m = RESULT.match(line.rstrip("\n"))
    if m:
        got[(m.group(2), m.group(3))] += 1
bad = 0
for key in sorted(set(want) | set(got)):
    if want[key] != got[key]:
        bad += 1
        print(f"EXPECTED {want[key]}, GOT {got[key]}: {key[0]} px, {key[1]}")
n = sum(want.values())
if bad or not n:
    print(f"FAIL {bad} results not as listed ({sum(got.values())} given, {n} listed)")
    sys.exit(1)
print(f"PASS all {n} listed results given, each as often as listed, by width and name")
