"""Reading sheet for the w37 seam simulation (seam_sim.py output): the same verses as published, in
the oral band and in the silent band, each added break with its strength (wiki w40 (c) is judged
from these). A seeded random sample, plus Stan's anchors.

    python 5-machinery/scripts/seam_sim_sheet.py <sim_dir> <sheet.md> [n=30] [seed=37]
"""
import sys, json, random
from pathlib import Path as _P
sys.path.insert(0, str(_P(__file__).resolve().parent))
from pathlib import Path

ANCHORS = ["1nephi 19:10", "mosiah 18:2", "mosiah 18:4", "mosiah 2:21"]


def main():
    sim, out = Path(sys.argv[1]), Path(sys.argv[2])
    n = int(sys.argv[3]) if len(sys.argv) > 3 else 30
    seed = int(sys.argv[4]) if len(sys.argv) > 4 else 37
    bands = {b: {r["ref"]: r for r in json.loads((sim / f"changed-{b}.json").read_text(encoding="utf-8"))}
             for b in ("oral", "silent")}
    summ = json.loads((sim / "summary.json").read_text(encoding="utf-8"))
    refs = sorted(set(bands["oral"]) | set(bands["silent"]))
    random.seed(seed)
    sample = [r for r in ANCHORS if r in refs] + sorted(random.sample([r for r in refs if r not in ANCHORS], n))

    def strength(info):
        return "forced" if info["forced"] else f"{info['strength']}"
    L = ["# w37 seam simulation — reading sheet (2026-12-02)", "",
         "**The read-aloud band governs the first edition** (Stan, atu-nlp-wiki w40: \"for now, i envision our "
         "primary target audience as children/non-native english readers\"): length pressure from about 6 words, "
         "weak to 13, strong past it, forced past 25. The silent band (from about 13) is a secondary column; the "
         "fluent-reader level is deferred, not rejected, and every break's strength is kept so it can be added later.", "",
         "Each verse is shown as **published**, in the **read-aloud band** and in the silent band. A line the "
         "simulation added is marked `+`, with the strength of the break before it (higher = surer; *forced* = the "
         "line was over 25 words) and its reasons. Nothing here is published.", ""] + __import__("seam_sim").settings_block() + [
         "| | Read-aloud band (governs) | Silent band (secondary) |", "|---|---:|---:|"]
    for k, lab in (("words_per_line_before", "words per line, published"), ("words_per_line_after", "words per line, simulated"),
                   ("over25_before", "lines over 25 words, published"), ("over25_after", "lines over 25 words, simulated"),
                   ("verses_changed", "verses changed"), ("lines_after", "lines")):
        L.append(f"| {lab} | {summ['bands']['oral'][k]:,} | {summ['bands']['silent'][k]:,} |")
    L += ["", "**Stan's own lines** (must split / must stay joined):", ""] + [f"- {a}" for a in summ["anchors"]] + [""]
    for ref in sample:
        base = (bands["oral"].get(ref) or bands["silent"].get(ref))["before"]
        L += [f"## {ref}" + (" *(Stan's anchor)*" if ref in ANCHORS else ""), "", "**Published**", ""]
        L += [f"> {ln}  " for ln in base] + [""]
        for b, name in (("oral", "Read-aloud band (governs)"), ("silent", "Silent band (secondary)")):
            r = bands[b].get(ref)
            L += [f"**{name}**" + ("" if r else " — unchanged"), ""]
            if not r:
                continue
            starts = {x["word"]: x for x in r["breaks"]}
            seen = set(base)
            for ln in r["after"]:
                mark = "" if ln in seen else "+ "
                info = starts.get(ln.split(" ")[0]) if mark else None
                note = f"  *[{strength(info)}: {'; '.join(info['why'])}]*" if info else ""
                L.append(f"> {mark}{ln}{note}  ")
            L.append("")
    out.write_text("\n".join(L) + "\n", encoding="utf-8")
    print(len(sample), "verses ->", out)


if __name__ == "__main__":
    main()
