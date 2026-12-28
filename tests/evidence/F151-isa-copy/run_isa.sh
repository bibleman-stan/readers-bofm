# F151: isa-copy.mjs whole on a site (a commit, or "." the worktree), its own server. bash run_isa.sh <worktree> <ref|.> <work> <log>
wt=$1; ref=$2; W=$3; log=$(realpath -m "$4"); cd "$wt"; win() { cygpath -w "$1"; }
bash tests/site_at.sh "$ref" "$W/site" > /dev/null || exit 1
py -3 -m http.server 8841 --bind 127.0.0.1 --directory "$(win "$W/site")" > /dev/null 2>&1 & s=$!
trap 'kill $s 2>/dev/null' EXIT; sleep 2
node tests/browser/isa-copy.mjs "$(win "$W")" http://127.0.0.1:8841/ > "$log" 2>&1; echo "exit $? | $(tail -1 "$log")"
