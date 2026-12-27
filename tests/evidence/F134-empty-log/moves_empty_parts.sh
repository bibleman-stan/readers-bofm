#!/usr/bin/env bash
# F134 for moves (CodBM): a group whose six parts all end with exit 0 and print nothing must fail. In a copy of moves.mjs
# each part exits 0 at once, before any browser starts; the group must end with exit 1 and "6 of 6 parts failed".
#   bash moves_empty_parts.sh <work folder>
here=$(git rev-parse --show-toplevel); tmp=$(mktemp -d)
sed 's#^const PART=+process.argv\[5\], OF=+process.argv\[6\]#process.exit(0)\n&#' "$here/tests/browser/moves.mjs" > "$tmp/moves.mjs"
grep -q '^process.exit(0)$' "$tmp/moves.mjs" || { echo "could not plant"; exit 2; }
out=$(timeout 60 node "$tmp/moves.mjs" "$1" site-new quick-front 2>&1); rc=$?; rm -rf "$tmp"
echo "$out"; echo "exit $rc"
[ $rc -eq 1 ] && echo "$out" | grep -q '^6 of 6 parts failed$' && echo "empty parts: failed, as they must" || { echo "empty parts: WRONG"; exit 1; }
