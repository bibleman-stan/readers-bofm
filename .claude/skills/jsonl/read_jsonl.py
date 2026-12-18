#!/usr/bin/env python3
"""Dump the recent back-and-forth from another workspace's session transcript.

Backs the `JSONL: <workspace>` command. Reads Claude Code's own session record,
which is the authoritative account of what was said — unlike a summary, which is
lossy, or memory, which after compaction is worse.

Resolves a friendly name ("readers-bofm", "wiki", "bofm") against the project
directories under ~/.claude/projects/, picks the most recently active session,
and prints the last N user/assistant exchanges VERBATIM.

Deliberately excluded, because they are noise rather than conversation:
tool calls and tool results, sidechain turns (subagent work), and system
reminders. What remains is what Stan said and what Claude said back.

    python read_jsonl.py readers-bofm
    python read_jsonl.py atu-method --turns 40
    python read_jsonl.py bofm --user           # Stan's turns only (intent scan)
    python read_jsonl.py bofm --list           # sessions, newest first
    python read_jsonl.py bofm --session <id>
    python read_jsonl.py bofm --grep marschall
"""

import argparse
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
    exact = [d for d in dirs if d.name.lower() == key]
    if exact:
        return exact[0]
    tail = [d for d in dirs if d.name.lower().endswith("-" + key)]
    if len(tail) == 1:
        return tail[0]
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
    """Session files newest-first, live store plus any gzipped archive."""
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


# Who wrote a user-role record. Claude Code stores peer messages, task notices and hook text under role "user" too, so
# the role alone never means Stan (CodAM's audit and retest, 2026-12-18). The recorded origin decides, so a message of
# Stan's that quotes a peer stays Stan's. Without an origin the text can show a record is NOT Stan's, never that it is:
# a plain old record is UNCONFIRMED, and one mixed with tool results is UNKNOWN. A message typed while the session was
# working is not a user record at all: it is an attachment, "queued_command", with its own origin. Tests: test_read_jsonl.py.
_PEER = re.compile(r"\s*(Another Claude session sent|<cross-session-message|<agent-message|Peer (message|report|request|relay|reply|context|acknowledg\w*)\b|\[Cross-session)", re.I)
_SYSTEM = re.compile(r"\s*(<task-notification|\[SYSTEM NOTIFICATION|\[Subagent hand-back|Stop hook feedback|<local-command|<command-name|\[Request interrupted|\[Image: source|Caveat: The messages below)", re.I)


def queued(o: dict):
    """the queued_command attachment, or None"""
    a = o.get("attachment")
    return a if o.get("type") == "attachment" and isinstance(a, dict) and a.get("type") == "queued_command" else None


def text_of(o: dict) -> str:
    """the words of a record: a message's text blocks, or a queued message's prompt"""
    q = queued(o)
    c = q.get("prompt") if q else (o.get("message") or {}).get("content")
    if isinstance(c, list):
        c = "\n".join(b.get("text", "") for b in c if isinstance(b, dict) and b.get("type") == "text")
    return c.strip() if isinstance(c, str) else ""


def speaker(o: dict, text: str) -> str:
    o = queued(o) or o
    m = o.get("message") or {}
    if m.get("role") == "assistant" or o.get("type") == "assistant":
        return "CLAUDE"
    if o.get("isCompactSummary"):
        return "SUMMARY"
    origin = o.get("origin")
    if origin:
        kind = origin.get("kind") if isinstance(origin, dict) else None
        return {"human": "STAN", "peer": "PEER", "task-notification": "SYSTEM"}.get(kind, "UNKNOWN")
    if _PEER.match(text):
        return "PEER"
    if _SYSTEM.match(text) or o.get("isMeta"):
        return "SYSTEM"
    c = m.get("content")
    mixed = isinstance(c, list) and any(isinstance(b, dict) and b.get("type") == "tool_result" for b in c)
    return "UNKNOWN" if mixed or "promptSource" in o else "UNCONFIRMED"


def turns(path: Path) -> list:
    """(timestamp, role, text) for real conversation turns only."""
    out = []
    with opener(path) as fh:
        for line in fh:
            if '"message"' not in line and '"queued_command"' not in line:
                continue
            try:
                o = json.loads(line)
            except ValueError:
                continue
            if o.get("isSidechain"):          # subagent work, not the dialogue
                continue
            # only these three are the conversation; an "api-request-blob" holds second copies of it (ClBM, 2026-12-18)
            if o.get("type") not in ("user", "assistant") and not queued(o):
                continue
            text = text_of(o)
            if not text:                      # tool-only turn
                continue
            if text.startswith("<") and "system-reminder" in text[:200]:
                continue
            out.append((o.get("timestamp", "")[:19].replace("T", " "), speaker(o, text), text))
    return out


def selfcheck() -> None:
    """A wrong name here can turn into a false ruling, so no transcript is read until the planted cases pass."""
    import importlib.util
    f = Path(__file__).resolve().with_name("test_read_jsonl.py")
    if not f.exists():
        sys.exit(f"refusing to read: {f.name} is missing beside this script")
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location("test_read_jsonl", f)
    t = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(t)
    bad = t.cases(turns)
    if bad:
        sys.exit("refusing to read: who-wrote-it self-check failed: " + "; ".join(bad))


def main() -> int:
    # Windows consoles default to cp1252; one curly quote would kill the run mid-output
    # and the truncated transcript would look complete. Always write UTF-8.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser()
    ap.add_argument("workspace")
    ap.add_argument("--turns", type=int, default=30)
    ap.add_argument("--user", action="store_true",
                    help="Stan's turns only (fast intent scan)")
    ap.add_argument("--legacy", action="store_true",
                    help="with --user: add old records that carry no origin (UNCONFIRMED, never proof of Stan's word)")
    ap.add_argument("--session")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--grep")
    ap.add_argument("--max-chars", type=int, default=3000)
    args = ap.parse_args()

    selfcheck()
    d = resolve(args.workspace)
    files = sessions(d)
    if not files:
        sys.exit(f"no session files in {d}")

    if args.list:
        print(f"{d.name} — {len(files)} session(s), newest first\n")
        for p in files[:20]:
            n = len(turns(p))
            import datetime
            ts = datetime.datetime.fromtimestamp(p.stat().st_mtime)
            print(f"  {p.stem[:36]:38} {ts:%Y-%m-%d %H:%M}  {n:>4} turns"
                  + ("  [archived]" if p.suffix == ".gz" else ""))
        return 0

    path = files[0]
    if args.session:
        hit = [p for p in files if args.session in p.name]
        if not hit:
            sys.exit(f"no session matching '{args.session}' in {d.name}")
        path = hit[0]

    rows = turns(path)
    if args.user:
        old = [r for r in rows if r[1] == "UNCONFIRMED"]
        rows = [r for r in rows if r[1] == "STAN" or (args.legacy and r[1] == "UNCONFIRMED")]
        if old and not args.legacy:
            print(f"note: {len(old)} record(s) carry no origin and are left out; --legacy adds them, marked UNCONFIRMED")
    if args.grep:
        rx = re.compile(args.grep, re.I)
        rows = [r for r in rows if rx.search(r[2])]
        if not rows:
            sys.exit(f"no turns matching /{args.grep}/ in {path.stem}")

    shown = rows[-args.turns:]
    print("=" * 78)
    print(f"{d.name}  ·  session {path.stem[:36]}")
    print(f"{len(rows)} turns total; showing last {len(shown)}"
          + (" (Stan only)" if args.user else "")
          + (f" matching /{args.grep}/" if args.grep else ""))
    print("=" * 78)
    for ts, who, text in shown:
        print(f"\n[{ts}] {who}")
        if len(text) > args.max_chars:
            print(text[:args.max_chars])
            print(f"… [+{len(text) - args.max_chars} chars truncated; "
                  f"raise --max-chars to see the rest]")
        else:
            print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
