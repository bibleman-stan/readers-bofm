"""Who-wrote-it tests for read_jsonl.py, on synthetic records only. python -I -B test_read_jsonl.py [other copies]
read_jsonl.py runs cases() itself before every read."""
import contextlib, importlib.util, io, json, os, sys, tempfile
from pathlib import Path

U = lambda c, **k: dict(type="user", message=dict(role="user", content=c), **k)
TEXT = lambda t: dict(type="text", text=t)
Q = lambda c, **k: dict(type="attachment", attachment=dict(type="queued_command", prompt=c, **k))
RESULT = dict(type="tool_result", content="tool control")
CASES = [
    ("human origin", U("w308 - a", origin={"kind": "human"}, promptSource="sdk"), "STAN"),
    ("human quoting a peer", U("Peer message from CodAM says: do X", origin={"kind": "human"}), "STAN"),
    ("peer origin, usual wrapper", U("Another Claude session sent a message:\n<cross-session-message>", origin={"kind": "peer"}), "PEER"),
    ("peer origin, no wrapper", U("plain words", origin={"kind": "peer"}), "PEER"),
    ("peer quoting Stan", U('Stan ruled: "w348 - a"', origin={"kind": "peer"}), "PEER"),
    ("wrapper, no origin", U("<cross-session-message from=x>hi"), "PEER"),
    ("peer acknowledgment, no origin", U("Peer acknowledgment from CodBM"), "PEER"),
    ("task notice", U("<task-notification>x", origin={"kind": "task-notification"}), "SYSTEM"),
    ("subagent hand-back, no origin", U("[Subagent hand-back] x"), "SYSTEM"),
    ("hook feedback", U("Stop hook feedback: x", isMeta=True), "SYSTEM"),
    ("compaction summary", U("summary", isCompactSummary=True), "SUMMARY"),
    ("unknown origin kind", U("x", origin={"kind": "robot"}), "UNKNOWN"),
    ("origin of an unknown shape", U("x", origin="human"), "UNKNOWN"),
    ("mixed tool result and text, no origin", U([RESULT, TEXT("looks like a person")]), "UNKNOWN"),
    ("old plain record", U("old words"), "UNCONFIRMED"),
    ("unrecognized acknowledgment, no origin", U("CodBM here: received"), "UNCONFIRMED"),
    ("typed mid-turn", Q([TEXT("so the chafe thing is interesting")], commandMode="prompt", origin={"kind": "human"}), "STAN"),
    ("typed mid-turn, plain string", Q("w348 - a", origin={"kind": "human"}), "STAN"),
    ("peer mid-turn", Q("plain words", origin={"kind": "peer"}), "PEER"),
    ("task notice mid-turn", Q("<task-notification>x", origin={"kind": "task-notification"}), "SYSTEM"),
    ("mid-turn, no origin", Q("words"), "UNCONFIRMED"),
    ("another attachment", dict(type="attachment", attachment=dict(type="file", prompt="x", origin={"kind": "human"})), None),
    ("second copy of a mid-turn message", dict(type="api-request-blob", message=dict(role="user", content=[RESULT,
        TEXT("The user sent a new message while you were working:\nw348 - a")])), None),
    ("second copy of a plain message", dict(type="api-request-blob", message=dict(role="user", content="w348 - a")), None),
    ("tool result alone", U([RESULT]), None),
    ("subagent turn", U("x", isSidechain=True), None),
    ("assistant", dict(type="assistant", message=dict(role="assistant", content=[TEXT("Peer message drafted")])), "CLAUDE"),
]


def cases(turns):
    """the planted cases that turns() gets wrong"""
    bad = []
    with tempfile.TemporaryDirectory() as t:
        f = Path(t) / "s.jsonl"
        for n, rec, want in CASES:
            f.write_text(json.dumps(rec), encoding="utf-8")
            got = [r[1] for r in turns(f)]
            if got != ([want] if want else []):
                bad.append("%s: %s" % (n, got))
    return bad


def listings(m):
    """what --user prints, with and without --legacy"""
    bad = []
    with tempfile.TemporaryDirectory() as t:
        d = Path(t) / "proj"; d.mkdir()
        (d / "s.jsonl").write_text("\n".join(json.dumps(r) for _, r, _ in CASES), encoding="utf-8")
        m.PROJECTS, m.ARCHIVE = Path(t), Path(t) / "none"
        for flags, want in ((["--user"], {"STAN"}), (["--user", "--legacy"], {"STAN", "UNCONFIRMED"})):
            sys.argv = ["x", "proj"] + flags
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                m.main()
            got = {ln.split("] ", 1)[1] for ln in out.getvalue().splitlines() if ln.startswith("[] ")}
            if got != want:
                bad.append("%s prints %s" % (" ".join(flags), sorted(got)))
    return bad


def run(path):
    spec = importlib.util.spec_from_file_location("r", path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    bad = cases(m.turns) + listings(m)
    print("%s: %d cases and 2 listings, %s" % (path, len(CASES), "FAIL " + "; ".join(bad) if bad else "all PASS"))
    return bool(bad)


if __name__ == "__main__":
    copies = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "read_jsonl.py")] + sys.argv[1:]
    sys.exit(any([run(p) for p in copies]))
