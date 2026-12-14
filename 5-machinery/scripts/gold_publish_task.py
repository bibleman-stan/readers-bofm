"""The 5-minute trigger for publication (b): Stan freezes a chapter on the gold-study page, and within five minutes it is
committed, pushed and checked live (gold_publish.py --on-freeze; m193: freeze = go live).

Windows Task Scheduler runs this file every 5 minutes with the repo's .venv\\Scripts\\pythonw.exe, so no console window
opens on Stan's screen; it starts gold_publish.py in the .venv's python.exe with no window (CREATE_NO_WINDOW: git, the
hooks and `py -3` inherit that hidden console). It sets PYTHONIOENCODING and PYTHONPATH (atu-method) itself.

  - every run writes its time and exit code to backend/publish-readers-bofm.checked (the task is alive);
  - a run that does anything (a publish, a refusal, an error) appends its full output to backend/publish-readers-bofm.log;
    "nothing new frozen" and "another run holds the lock" are not logged;
  - overlapping runs: gold_publish's own lock, and the task's "do not start a new instance" setting.

Registered (once, in Stan's account; runs only while he is logged on, on battery too):
  $a = New-ScheduledTaskAction -Execute "<repo>\\.venv\\Scripts\\pythonw.exe" -Argument "<repo>\\5-machinery\\scripts\\gold_publish_task.py" -WorkingDirectory "<repo>"
  $t = New-ScheduledTaskTrigger -Once -At (Get-Date) -RepetitionInterval (New-TimeSpan -Minutes 5)
  $s = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -MultipleInstances IgnoreNew -ExecutionTimeLimit (New-TimeSpan -Hours 1) -StartWhenAvailable
  Register-ScheduledTask -TaskName "readers-bofm gold publish" -Action $a -Trigger $t -Settings $s
Stop it: Disable-ScheduledTask -TaskName "readers-bofm gold publish"."""
import os, subprocess, sys, time
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
GOLD = Path.home() / "Dropbox/bom-reader-private/gold-study"
DATA = Path.home() / "work/atu-nlp-wiki/admin/gold-study"
ATU = REPO.parent / "atu-method"
PY = REPO / ".venv/Scripts/python.exe"
QUIET = ("nothing new frozen", "another run holds the lock")


def main():
    t0 = time.strftime("%Y-%m-%dT%H:%M:%S")
    env = {**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONPATH": str(ATU)}
    try:
        r = subprocess.run([str(PY), "-u", str(REPO / "5-machinery/scripts/gold_publish.py"), "--on-freeze",
                            "--gold", str(GOLD), "--data", str(DATA)], cwd=REPO, env=env, capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=3600,
                           creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        out, code = (r.stdout or "") + (r.stderr or ""), r.returncode
    except Exception as e:
        out, code = f"gold_publish_task: {type(e).__name__}: {e}", -1
    be = GOLD / "backend"
    be.mkdir(parents=True, exist_ok=True)
    (be / "publish-readers-bofm.checked").write_text(f"{t0} exit {code}\n", encoding="utf-8")
    if not (code == 0 and out.strip().startswith(QUIET)):
        with open(be / "publish-readers-bofm.log", "a", encoding="utf-8") as f:
            f.write(f"===== {t0} exit {code}\n{out.rstrip()}\n")
    return code


if __name__ == "__main__":
    sys.exit(main())
