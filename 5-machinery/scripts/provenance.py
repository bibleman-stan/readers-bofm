"""Step provenance, the in-build step chain (design v5.1, 4-process/design-step-provenance-v5.1-2026-12-14.md, C1 and C3;
build order step 3, first part). publish_edition.py runs every writer of the oral folder after seam_sim through one Chain:
apply_pins, hold_drift, attach_amen, and the ruled subprocess steps in its order (w214, w218, series-in-twos, ...).

What it is (C1): a serialisation check. It records each writer's effect - the verses whose break set the writer changed -
and does not test that effect. The chain is what it tests:
  - the first before-snapshot equals the oral folder as seam_sim wrote it (the A7 read-back point; the record's kept
    seam_sim set is compared there once the record lands);
  - each writer's before-snapshot equals the previous writer's after-snapshot, so a write between two writers that no
    writer covers breaks a link and stops the build (ChainBroken);
  - close(): the folder at the end of the build (after gold_layer.build, so a write to it after the last writer is
    caught too, C10) equals the last after-snapshot.
A writer that is off takes no snapshot: the link runs from the last writer that ran.

Units (C3): a verse's break set is its line starts in al() units (seam_probe.al: letters and digits only, lower-cased) -
the same units the record and seam_sim use. al() cannot tell which side of a "--" a break falls on; where a layout has two
breaks at one al() offset (a line with no letter or digit) the snapshot stops the build and names the verse, and picks no
side. The file's sha256 is kept beside the break sets, so a write that changes the text and no break is still a write.

Calibrated on import (m23): on a planted two-verse folder, a covered write is recorded and passes; an uncovered write
between two writers is red; a write after the last writer is red at close(); two breaks at one offset are refused."""
import hashlib, re, tempfile
from pathlib import Path

_VERSE = re.compile(r"\d+:\d+")


def al(s):
    """seam_probe.al's units: letters and digits only, lower-cased (seam_probe.py l.30)"""
    return re.sub(r"[^a-z0-9]", "", s.lower())


class ChainBroken(Exception):
    """a link of the step chain does not hold: a write no writer covers"""


class OffsetCollision(Exception):
    """two breaks of one layout at one al() offset (C3): the comparison cannot place them"""


def _breaks(lines):
    """the verse's break set: each line start after the first, in al() units"""
    out, acc = [], 0
    for x in lines[:-1]:
        acc += len(al(x))
        out.append(acc)
    return tuple(out)


def snapshot(folder):
    """{"<file> <c:v>": break set} for every verse of every *-v5.txt book file, and {file: sha256}"""
    sets, hashes = {}, {}
    for f in sorted(Path(folder).glob("*-v5.txt")):
        raw = f.read_bytes()
        hashes[f.name] = hashlib.sha256(raw).hexdigest()
        cur, lines = None, []

        def flush():
            if cur is not None:
                b = _breaks(lines)
                if len(set(b)) != len(b) or (b and min(b) == 0):
                    raise OffsetCollision(f"{f.name} {cur}: two breaks at one al() offset (a line with no letter or "
                                          f"digit) - the comparison cannot place them (design v5.1 C3)")
                sets[f"{f.name} {cur}"] = b
        for ln in raw.decode("utf-8").splitlines():
            s = ln.strip()
            if not s:
                continue
            if _VERSE.fullmatch(s):
                flush()
                cur, lines = s, []
            elif cur is not None:
                lines.append(s)
        flush()
    return sets, hashes


def _diff(a, b):
    """the verse keys whose break sets differ between snapshots a and b, and the files whose bytes differ"""
    (sa, ha), (sb, hb) = a, b
    verses = sorted(k for k in set(sa) | set(sb) if sa.get(k) != sb.get(k))
    files = sorted(k for k in set(ha) | set(hb) if ha.get(k) != hb.get(k))
    return verses, files


class Chain:
    """the ordered writers of one folder, each between a before- and an after-snapshot (C1)"""

    def __init__(self, folder, start="seam_sim"):
        self.folder = Path(folder)
        self.last = start
        self.prev = snapshot(self.folder)
        self.links = []          # (writer, verses whose break set it changed, files whose bytes it changed)
        self.closed = False

    def _link(self, label):
        now = snapshot(self.folder)
        verses, files = _diff(self.prev, now)
        if verses or files:
            raise ChainBroken(f"step chain broken between '{self.last}' and '{label}': a write no writer covers - "
                              f"{len(verses)} verse(s) changed their breaks ({', '.join(verses[:3])}), "
                              f"{len(files)} file(s) their bytes ({', '.join(files[:3])})")
        return now

    def step(self, label, fn, *args, **kw):
        """run the writer fn(*args, **kw) between two snapshots; returns what fn returns"""
        assert not self.closed, f"step chain: '{label}' after close()"
        before = self._link(label)
        out = fn(*args, **kw)
        after = snapshot(self.folder)
        verses, files = _diff(before, after)
        self.links.append((label, verses, files))
        self.prev, self.last = after, label
        return out

    def close(self, label="close"):
        """the folder at the build's end equals the last writer's after-snapshot"""
        self._link(label)
        self.closed = True

    def summary(self):
        return (f"step chain: {len(self.links)} writers after seam_sim, every link holds; breaks changed per writer: "
                + ", ".join(f"{w} {len(v)}" for w, v, _f in self.links))


def _calibrate():
    """m23: must-find - an uncovered write between two writers, and one after the last; must-not - covered writes"""
    with tempfile.TemporaryDirectory() as td:
        d = Path(td)
        f = d / "01-x-2020-sb-v5.txt"
        f.write_text("Header\n\n1:1\nAnd it came to pass\nthat he went\n\n1:2\nAnd he did go forth\n", encoding="utf-8")

        def join_first(folder):
            p = Path(folder) / f.name
            p.write_text(p.read_text(encoding="utf-8").replace("to pass\nthat", "to pass that"), encoding="utf-8")
        ch = Chain(d)
        ch.step("w-a", join_first, d)
        ch.step("w-b", lambda: None)
        assert ch.links[0][1] == [f"{f.name} 1:1"] and ch.links[1][1] == [], \
            f"calibration: step chain - the covered write is recorded on its writer ({ch.links})"
        ch.close()
        # must-find: a write between w-c and w-d
        ch = Chain(d)
        ch.step("w-c", lambda: None)
        f.write_text(f.read_text(encoding="utf-8").replace("And he did go forth", "And he did\ngo forth"), encoding="utf-8")
        try:
            ch.step("w-d", lambda: None)
            raise AssertionError("calibration: step chain - an uncovered write between two writers must be red")
        except ChainBroken as e:
            assert "between 'w-c' and 'w-d'" in str(e) and "1:2" in str(e), f"calibration: step chain - the red names ({e})"
        # must-find: a write after the last writer, at close()
        ch = Chain(d)
        ch.step("w-e", lambda: None)
        f.write_text(f.read_text(encoding="utf-8") + "\n", encoding="utf-8")   # bytes only, no break
        try:
            ch.close()
            raise AssertionError("calibration: step chain - a write after the last writer must be red at close()")
        except ChainBroken as e:
            assert "0 verse(s)" in str(e) and "1 file(s)" in str(e), f"calibration: step chain - bytes-only write ({e})"
        # C3: two breaks at one al() offset are refused
        f.write_text("1:1\nAnd he said\n--\nthat\n", encoding="utf-8")
        try:
            snapshot(d)
            raise AssertionError("calibration: C3 - two breaks at one al() offset must be refused")
        except OffsetCollision:
            pass


_calibrate()
