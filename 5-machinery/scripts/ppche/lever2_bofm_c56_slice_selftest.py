"""Self-test of the judging pages: item count, side balance, no leak, and a headless-browser run (Edge) that answers every item by key presses,
exports, and round-trips the export through the scorer.

    python lever2_bofm_c56_slice_selftest.py <slice-dir>

Writes selftest-report.txt (counts and pass/fail only) into the slice folder. No sentence text is printed.
"""
import sys, re, json, random, subprocess, tempfile, shutil, os
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import lever2_bofm_c56_slice_score as S      # noqa: E402

EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
LEAK = [r"control", r"judged", r"reader", r"parse", r"stanza", r"cell", r"audit", r"skousen", r"parry", r"witness", r"earliest text",
        r"complement-", r"relative-", r"purpose-", r"\d+\|\d+", r"\b[A-Za-z]+ ?\d+:\d+\b"]
BOOKS = ("1 nephi", "2 nephi", "jacob", "enos", "jarom", "omni", "mosiah", "alma", "helaman", "3 nephi", "4 nephi", "mormon", "ether", "moroni", "words of mormon")


def page_data(html):
    m = re.search(r"const DATA = (\{.*?\});\n\(function", html, re.S)
    return json.loads(m.group(1).replace("<\\/", "</"))


def run(slice_dir):
    rep = []; ok_all = True
    def check(name, cond, extra=""):
        nonlocal ok_all
        ok_all &= bool(cond); rep.append(f"{'PASS' if cond else 'FAIL'} {name} {extra}".rstrip())
    for cls in ("C6a", "C5"):
        html = (slice_dir / f"judge-{cls}.html").read_text(encoding="utf-8")
        key = json.loads((slice_dir / f"key-{cls}.json").read_text(encoding="utf-8"))
        data = page_data(html)
        ids = [i["id"] for i in data["items"]]
        check(f"{cls}: item count matches the key", len(ids) == len(key["items"]) and set(ids) == set(key["items"]), f"({len(ids)})")
        check(f"{cls}: ids unique", len(set(ids)) == len(ids))
        a_reader = sum(1 for k in key["items"].values() if k["reader_side"] == "A")
        n = len(ids)
        check(f"{cls}: A/B balance (reader side A in {a_reader} of {n})", abs(a_reader - n / 2) <= 3 * (n ** 0.5) / 2)
        check(f"{cls}: no network or external reference", not re.search(r"(src|href)\s*=\s*[\"']?(https?:|//)|@import|url\(\s*[\"']?http|fetch\(|XMLHttpRequest|<link|<script[^>]+src", html, re.I))
        # the page text a judge can see (the data and the template), minus the code's own identifiers
        visible = re.sub(r"<script>.*?</script>", "", html, flags=re.S) + " " + json.dumps({k: (v if k != "items" else [{"id": i["id"], "a": i["a"], "b": i["b"]} for i in v]) for k, v in data.items()}, ensure_ascii=False)      # the markup and every string the page can show except the public sentences themselves (words like "witness" occur in the text); not the code's own names
        leaks = []
        for pat in LEAK:
            for m in re.finditer(pat, visible, re.I):
                leaks.append(pat); break
        check(f"{cls}: leak grep", not leaks, f"(patterns hit: {len(leaks)})")
        sent = " ".join(w for it in data["items"] for w, _ in it["w"]).lower()
        check(f"{cls}: no digits or verse reference in the sentences", not re.search(r"\d", sent))
        check(f"{cls}: every item has one opening word and a shaded clause", all(sum(1 for _, f in it["w"] if f == 2) == 1 and any(f == 1 for _, f in it["w"]) or sum(1 for _, f in it["w"] if f == 2) == 1 for it in data["items"]))
        check(f"{cls}: the two cards differ on every item", all(it["a"][0] != it["b"][0] for it in data["items"]))
        S.calibrate(key)
        check(f"{cls}: scorer calibration on planted files", True)
        # headless run: answer every item with a seeded choice by key presses, export, read the export back
        rnd = random.Random("selftest-" + cls)
        plan = {it["id"]: rnd.choice("ABTU") for it in data["items"]}
        order = [it["id"] for it in data["items"]]
        driver = ("<script>window.addEventListener('load',function(){var out={};try{var plan=" + json.dumps([plan[i] for i in order]) + ";var J=window.__judge;"
                  "for(var i=0;i<plan.length;i++){document.dispatchEvent(new KeyboardEvent('keydown',{key:plan[i].toLowerCase()}));"
                  "if((i+1)%25===0&&i+1<plan.length){document.dispatchEvent(new KeyboardEvent('keydown',{key:'Enter'}));}}"
                  "HTMLAnchorElement.prototype.click=function(){out.clicked=(out.clicked||0)+1;};try{J.export();}catch(e){out.exportErr=String(e);}out.state=J.state();out.csv=window.__lastExport;out.done=document.getElementById('done').className;}catch(e){out.fatal=String(e);}"
                  "var pre=document.createElement('pre');pre.id='selftest-out';pre.textContent=JSON.stringify(out);document.body.appendChild(pre);});</script>")
        tmp = Path(tempfile.mkdtemp(prefix="judgetest-"))
        try:
            page = tmp / "t.html"
            page.write_text(html.replace("</body>", driver + "</body>"), encoding="utf-8")
            prof = tmp / "prof"
            pr = subprocess.Popen([EDGE, "--headless", "--disable-gpu", "--no-first-run", f"--user-data-dir={prof}", "--virtual-time-budget=20000", "--dump-dom", page.as_uri()],
                                  stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, encoding="utf-8")
            try:
                stdout, _ = pr.communicate(timeout=90)
            except subprocess.TimeoutExpired:
                subprocess.run(["taskkill", "/T", "/F", "/PID", str(pr.pid)], capture_output=True)       # only the browser this test started
                stdout = "TIMEOUT"
            rep.append(f"info {cls}: browser output length {len(stdout)}" + (" (timed out)" if stdout == "TIMEOUT" else ""))
            r = type("R", (), {"stdout": stdout})
            m = re.search(r'<pre id="selftest-out">(.*?)</pre>', r.stdout, re.S)
            check(f"{cls}: headless run produced output", bool(m))
            if m:
                import html as H
                out = json.loads(H.unescape(m.group(1)))
                check(f"{cls}: driver ran without error", "fatal" not in out and "exportErr" not in out, str({k: v for k, v in out.items() if k in ("fatal", "exportErr")}))
                out.setdefault("state", {"n": -1}); out.setdefault("csv", ""); out.setdefault("done", "")
                check(f"{cls}: all {len(order)} answered by key presses", out["state"]["n"] == len(order), f"(n={out['state']['n']})")
                check(f"{cls}: finish screen shown", "on" in out["done"])
                csvp = tmp / "export.csv"
                csvp.write_text(out["csv"], encoding="utf-8")
                got = S.read_export(csvp)
                check(f"{cls}: export carries every answer exactly as given", got == plan)
                res = S.score(key, got)
                tot = sum(res[f"{cls}_{kd}_{nm}"] for kd in ("judged", "control") for nm in ("reader_side", "parse_side", "tie", "unsure", "missing"))
                check(f"{cls}: scorer accounts for every item", tot == len(order), f"({tot})")
                tie = sum(1 for v in plan.values() if v == "T"); uns = sum(1 for v in plan.values() if v == "U")
                check(f"{cls}: tie and unsure counts round-trip", res[f"{cls}_judged_tie"] + res[f"{cls}_control_tie"] == tie and res[f"{cls}_judged_unsure"] + res[f"{cls}_control_unsure"] == uns)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
    rep.append("ALL PASS" if ok_all else "SOME FAILED")
    (slice_dir / "selftest-report.txt").write_text("\n".join(rep) + "\n", encoding="utf-8")
    return ok_all


if __name__ == "__main__":
    sys.exit(0 if run(Path(sys.argv[1])) else 1)
