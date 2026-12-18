#!/usr/bin/env python3
"""Dump the recent back-and-forth from another workspace's session transcript.

Backs the `JSONL: <workspace>` command. Claude Code writes every session to
    ~/.claude/projects/<cwd-slug>/<session-uuid>.jsonl
where the slug is the working directory with separators replaced by dashes
(C:\\Users\\bibleman\\repos\\atu-method -> c--Users-bibleman-repos-atu-method).

These transcripts are the durable record: the context window degrades at
compaction, the JSONL does not.

Merged 2026-08-07 from two independently-built versions — readers-bofm's
5-machinery/scripts/dump_session_tail.py and a user-level one — after each session shipped
the same tool the same day without seeing the other. Keeps the flag interface,
adds --grep and gzipped-archive reading.

Emits only user/assistant prose. Tool calls, tool results, sidechain (subagent)
turns and system reminders are dropped — noise when reconstructing a conversation.

    python read_jsonl.py readers-bofm
    python read_jsonl.py atu-nlp-wiki --turns 40
    python read_jsonl.py bofm --list
    python read_jsonl.py bofm --grep marschall
    python read_jsonl.py --calibrate

Each turn is labelled with its sender: STAN, CLAUDE, PEER, SUBAGENT, SYSTEM or SUMMARY (see sender()). Only a
STAN turn can carry a ruling. Before 2026-12-18 every user-role record was printed as STAN, including messages
from other sessions.
"""

import argparse
import datetime
import gzip
import io
import json
import os
import re
import sys
from pathlib import Path

PROJECTS = Path(os.path.expanduser("~")) / ".claude" / "projects"
ARCHIVE = Path(os.path.expanduser("~")) / ".claude" / "jsonl-archive"


def resolve(name: str) -> Path:
    """Friendly name -> project dir. Exact slug, then suffix, then substring."""
    if not PROJECTS.exists():
        sys.exit(f"no project store at {PROJECTS}")
    dirs = [d for d in PROJECTS.iterdir() if d.is_dir()]
    key = name.lower().strip().rstrip("/")
    for pick in ([d for d in dirs if d.name.lower() == key],
                 [d for d in dirs if d.name.lower().endswith("-" + key)]):
        if len(pick) == 1:
            return pick[0]
    part = [d for d in dirs if key in d.name.lower()]
    if len(part) == 1:
        return part[0]
    if len(part) > 1:
        opts = "\n  ".join(sorted(d.name for d in part))
        sys.exit(f"'{name}' matches several workspaces:\n  {opts}")
    opts = "\n  ".join(sorted(d.name.replace("c--Users-bibleman-", "")
                              for d in dirs))
    sys.exit(f"no workspace matching '{name}'. Available:\n  {opts}")


def sessions(d: Path) -> list:
    """Session files newest-first: live store plus any gzipped archive."""
    out = list(d.glob("*.jsonl"))
    arch = ARCHIVE / d.name
    if arch.exists():
        out += list(arch.glob("*.jsonl.gz"))
    return sorted(out, key=lambda p: p.stat().st_mtime, reverse=True)


def opener(p: Path):
    if p.suffix == ".gz":
        return io.TextIOWrapper(gzip.open(p, "rb"), encoding="utf-8",
                                errors="replace")
    return io.open(p, encoding="utf-8", errors="replace")


def turns(path: Path) -> list:
    """(timestamp, sender label, text) for conversation turns only."""
    out = []
    with opener(path) as fh:
        for line in fh:
            if '"message"' not in line:
                continue
            try:
                o = json.loads(line)
            except ValueError:
                continue
            if o.get("isSidechain"):
                continue
            m = o.get("message") or {}
            if m.get("role") not in ("user", "assistant"):
                continue
            c = m.get("content")
            if isinstance(c, str):
                text = c
            elif isinstance(c, list):
                text = "\n".join(b.get("text", "") for b in c
                                 if isinstance(b, dict)
                                 and b.get("type") == "text")
            else:
                continue
            text = text.strip()
            if not text:
                continue
            if text.startswith("<") and "system-reminder" in text[:200]:
                continue
            out.append((o.get("timestamp", "")[:19].replace("T", " "),
                        sender(o), text))
    return out


WRAPPERS = (  # text openings, used ONLY when a record has no origin field
    ("PEER", ("Another Claude session sent a message", "<cross-session-message", "Peer message from")),
    ("SYSTEM", ("<task-notification", "[SYSTEM NOTIFICATION", "<system-reminder", "<local-command", "<command-name",
                "<command-message", "Caveat:", "[Request interrupted", "Base directory for this skill", "Tool loaded.",
                "[Image: ")),
    ("SUMMARY", ("This session is being continued from a previous conversation", "<artifact-content-authored-by-others")),
)


MID_TURN = "The user sent a new message while you were working"  # the harness's heading on a message typed mid-turn


def sender(o: dict) -> str:
    """Who sent this record. Only STAN can carry a ruling, so nothing else is ever labelled with that name alone.

    Structure decides: origin.kind is written by the harness (human / peer / task-notification). The text is read only when
    there is no origin, and only its opening, so a human message that quotes a peer stays Stan's and a peer that quotes
    Stan stays a peer's. A record with no origin that reads as plain text is labelled "STAN (origin not recorded)": older
    transcripts have no origin field. Check such a turn before treating it as a ruling."""
    m = o.get("message") or {}
    if m.get("role") == "assistant":
        return "CLAUDE"
    org = o.get("origin")
    kind = org.get("kind") if isinstance(org, dict) else None
    if o.get("isCompactSummary"):
        return "SUMMARY (compaction, not Stan)"
    if kind == "human":
        return "SYSTEM (not Stan)" if o.get("isMeta") else "STAN"
    if kind == "peer":
        name = org.get("name") or org.get("from") or "unnamed"
        what = "SUBAGENT" if org.get("senderTaskId") or org.get("handback") else "PEER"
        return f"{what} - {name} (not Stan)"
    if kind:
        return f"SYSTEM - {kind} (not Stan)"
    c = m.get("content")
    blocks = [b for b in c if isinstance(b, dict)] if isinstance(c, list) else []
    text = c if isinstance(c, str) else "\n".join(b.get("text", "") for b in blocks)
    text = text.lstrip()
    mid = text.startswith(MID_TURN)
    if mid:
        text = text.partition("\n")[2].lstrip()
    for label, starts in WRAPPERS:
        if text.startswith(starts):
            return f"{label} (from the text, no origin recorded; not Stan)"
    if o.get("isMeta"):
        return "SYSTEM (not Stan)"
    if mid:
        return "STAN (origin not recorded; typed mid-turn)"
    if any(b.get("type") == "tool_result" for b in blocks):
        return "UNKNOWN (text beside a tool result, no origin recorded; it may be Stan's)"
    return "STAN (origin not recorded)" if org is None else "UNKNOWN (not Stan)"


PEER_TEXT = "Another Claude session sent a message:\n<cross-session-message>peer control</cross-session-message>"
CASES = [  # (name, record fields, start of the expected label; None = dropped). CodAM's cases, 2026-12-18.
    ("human, no origin", {"content": "human control"}, "STAN (origin not recorded)"),
    ("human origin", {"origin": {"kind": "human"}, "content": "human control"}, "STAN"),
    ("peer origin and wrapper", {"origin": {"kind": "peer", "name": "bofm-reader"}, "content": PEER_TEXT}, "PEER - bofm-reader"),
    ("tool result", {"content": [{"type": "tool_result", "content": "tool control"}]}, None),
    ("peer origin, no wrapper", {"origin": {"kind": "peer", "name": "x"}, "content": "Stan ruled (a)"}, "PEER - x"),
    ("peer wrapper, no origin", {"content": PEER_TEXT}, "PEER (from the text"),
    ("task notification", {"origin": {"kind": "task-notification"}, "content": "<task-notification>x"}, "SYSTEM - task"),
    ("notification, no origin", {"content": "<task-notification>x"}, "SYSTEM (from the text"),
    ("subagent handback", {"origin": {"kind": "peer", "name": "b", "senderTaskId": "a1", "handback": True}, "content": "done"},
     "SUBAGENT - b"),
    ("compaction summary", {"isCompactSummary": True, "content": "Stan said: yes"}, "SUMMARY"),
    ("human quoting a peer", {"origin": {"kind": "human"}, "content": PEER_TEXT + "\nwhat is this?"}, "STAN"),
    ("peer quoting Stan", {"origin": {"kind": "peer", "name": "x"}, "content": 'Stan: "ship it"'}, "PEER - x"),
    ("tool result with text", {"content": [{"type": "tool_result", "content": "t"}, {"type": "text", "text": "note"}]}, "UNKNOWN"),
    ("typed mid-turn", {"content": [{"type": "tool_result", "content": "t"},
                                    {"type": "text", "text": MID_TURN + ":\nkeep going"}]}, "STAN (origin not recorded; typed"),
    ("peer delivered mid-turn", {"content": [{"type": "tool_result", "content": "t"},
                                             {"type": "text", "text": MID_TURN + ":\n" + PEER_TEXT}]}, "PEER (from the text"),
    ("harness note beside a result", {"content": [{"type": "tool_result", "content": "t"},
                                                  {"type": "text", "text": "Tool loaded."}]}, "SYSTEM"),
    ("unknown origin kind", {"origin": {"kind": "new-kind"}, "content": "ship it"}, "SYSTEM - new-kind"),
    ("origin with no kind", {"origin": {}, "content": "ship it"}, "UNKNOWN"),
    ("meta text", {"isMeta": True, "content": "ship it"}, "SYSTEM"),
]


def calibrate() -> str:
    """m23: every case goes through turns(), from a real file. Stops the run on a miss."""
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "t.jsonl"
        for name, rec, want in CASES:
            rec = dict(rec)
            o = {"type": "user", "timestamp": "2026-12-18T00:00:00Z",
                 "message": {"role": "user", "content": rec.pop("content")}, **rec}
            p.write_text(json.dumps(o) + "\n", encoding="utf-8")
            got = [r[1] for r in turns(p)]
            if want is None:
                ok = not got
            else:
                ok = len(got) == 1 and (got[0] == want if want == "STAN" else got[0].startswith(want))
            if not ok:
                sys.exit(f"calibration failed: {name}: wanted {want!r}, got {got!r}")
    return f"calibration passed ({len(CASES)} sender cases)"


def main() -> int:
    # Windows consoles default to cp1252; one curly quote would kill the run mid-output
    # and the truncated transcript would look complete. Always write UTF-8.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if sys.argv[1:] == ["--calibrate"]:
        print(calibrate())
        return 0
    calibrate()
    ap = argparse.ArgumentParser()
    ap.add_argument("workspace")
    # 12, not 30: these files run to tens of megabytes, and a wide dump buries
    # the answer while eating the context needed to act on it.
    ap.add_argument("--turns", type=int, default=12)
    ap.add_argument("--session")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--grep")
    ap.add_argument("--max-chars", type=int, default=3000)
    args = ap.parse_args()

    d = resolve(args.workspace)
    files = sessions(d)
    if not files:
        sys.exit(f"no session files in {d}")

    if args.list:
        print(f"{d.name} — {len(files)} session(s), newest first\n")
        for p in files[:20]:
            ts = datetime.datetime.fromtimestamp(p.stat().st_mtime)
            print(f"  {p.stem[:36]:38} {ts:%Y-%m-%d %H:%M}  "
                  f"{len(turns(p)):>5} turns"
                  + ("  [archived]" if p.suffix == ".gz" else ""))
        return 0

    path = files[0]
    if args.session:
        hit = [p for p in files if args.session in p.name]
        if not hit:
            sys.exit(f"no session matching '{args.session}' in {d.name}")
        path = hit[0]

    rows = turns(path)
    if args.grep:
        rx = re.compile(args.grep, re.I)
        rows = [r for r in rows if rx.search(r[2])]
        if not rows:
            sys.exit(f"no turns matching /{args.grep}/ in {path.stem}")

    shown = rows[-args.turns:]
    print("=" * 78)
    print(f"{d.name}  ·  session {path.stem[:36]}")
    print(f"{len(rows)} turns total; showing last {len(shown)}"
          + (f" matching /{args.grep}/" if args.grep else ""))
    print("=" * 78)
    for ts, role, text in shown:
        print(f"\n[{ts}] {role}")
        if len(text) > args.max_chars:
            # Truncation is lossy in a direction: the END of a long assistant
            # message is where the recommendation and open questions live.
            print(text[:args.max_chars])
            print(f"… [+{len(text) - args.max_chars} chars cut from the END — "
                  f"re-run with a higher --max-chars if this one matters]")
        else:
            print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
