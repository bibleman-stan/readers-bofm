# F151: isa-copy.mjs on 225b4cd's site (with this test) and with each piece planted out. bash plants.sh <worktree> <work> <logs>
here=$(cd "$(dirname "$0")" && pwd); wt=$1; W=$2; L=$(realpath -m "$3"); mkdir -p "$L"; cd "$wt"
bash "$here/run_isa.sh" . 225b4cd "$W" "$L/isa-copy-on-225b4cd.txt"
cp editions/reader.html "$W/reader.fixed.html"
for k in no-select-css no-press always-selectable no-note-links no-self-link; do
  py -3 -X utf8 "$here/plant.py" editions/reader.html $k && python editions/make_reader.py > /dev/null 2>&1 || echo "plant $k: build failed"
  bash "$here/run_isa.sh" . . "$W" "$L/isa-copy-plant-$k.txt"
  cp "$W/reader.fixed.html" editions/reader.html
done
python editions/make_reader.py | tail -1
