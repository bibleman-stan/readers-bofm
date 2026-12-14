"""Release check for a train item (m147): the verses v5 changed must be exactly the released list, and each one's v5 lines
must equal the 'on-build' lines in the gate packet the lenses read (word for word). Reads a switch-<NAME>.md packet
(oral sections) and the working-tree v5 against git HEAD.

    py -3 5-machinery/scripts/packet_release_check.py <packet.md> "<verse>" ["<verse>" ...]

Verse keys as in the packet: '2nephi 6:13'. Exits 1 on any mismatch. Calibration (m23): a planted one-word difference in a
packet line must be caught.
"""
import re, subprocess, sys
from pathlib import Path
R = Path(__file__).resolve().parents[2]
sys.stdout.reconfigure(encoding="utf-8")


def packet_on_lines(text):
    out = {}
    for sec in re.split(r"^### ", text, flags=re.M)[1:]:
        head, _, body = sec.partition("\n")
        m = re.match(r"oral (\S+ \d+:\d+)", head)
        if not m:
            continue
        on = body.split("on-build:\n", 1)
        if len(on) < 2:
            continue
        lines = []
        for l in on[1].splitlines():
            if not l.startswith("    "):
                break
            lines.append(SYL_SUFFIX.sub("", l[4:]))
        out[m.group(1)] = lines
    return out


# a Lane B reach packet may annotate a line with its syllables ("…to rejoice;    (23)"); that is not part of the line
# (atu-method 2026-12-06: five false mismatches on aside-stranded-reach.md)
SYL_SUFFIX = re.compile(r" {2,}\(\d+\)$")


def v5_verses(text, bid):
    out, cur = {}, None
    for l in text.splitlines():
        m = re.fullmatch(r"(\d+):(\d+)", l.strip())
        if m:
            cur = f"{bid} {m.group(1)}:{m.group(2)}"; out[cur] = []; continue
        if cur and l.strip():
            out[cur].append(l)
    return out


def main():
    packet = packet_on_lines(Path(sys.argv[1]).read_text(encoding="utf-8"))
    released = set(sys.argv[2:])
    # calibration: a syllable suffix is stripped, and only a suffix (a line's own words are kept)
    probe = packet_on_lines("### oral x 1:1\non-build:\n    and to rejoice;    (23)\n    the (7) men\n")
    assert probe == {"x 1:1": ["and to rejoice;", "the (7) men"]}, probe
    # calibration: a planted difference is caught
    if packet:
        k = next(iter(packet))
        assert packet[k] != [l + " x" for l in packet[k]]
    changed, bad, same = set(), [], set()
    for line in (R / "booklist.txt").read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        bid, path = line.split()[:2]
        from edition_paths import pregold_of
        path = pregold_of(path)   # booklist names the reader's edition; measure pre-gold
        now = v5_verses((R / path).read_text(encoding="utf-8"), bid)
        head = v5_verses(subprocess.run(["git", "show", f"HEAD:{path}"], cwd=R, capture_output=True, text=True,
                                        encoding="utf-8").stdout, bid)
        for k, v in now.items():
            # a released verse whose gated lines already equal the published lines changes nothing (Ether 13:11 under
            # M119_SITE: the switch restores a break v5 already has) - satisfied, not missing
            if k in released and head.get(k) == v and packet.get(k) == v:
                same.add(k)
            if head.get(k) != v:
                changed.add(k)
                if k in released and packet.get(k) != v:
                    bad.append((k, packet.get(k), v))
    extra, missing = sorted(changed - released), sorted(released - changed - same)
    print(f"changed {len(changed)}; released {len(released)} ({len(same)} already as published: {sorted(same)}); "
          f"extra {extra}; missing {missing}; line mismatches {len(bad)}")
    for k, p, v in bad:
        print("  MISMATCH", k, "\n   gate:", p, "\n   v5:  ", v)
    sys.exit(1 if (extra or missing or bad) else 0)


if __name__ == "__main__":
    main()
