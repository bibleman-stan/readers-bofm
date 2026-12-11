"""Parser trial, parse step only (atu-method, 2026-12-10; Open-Work). Writes a trial cache; touches no live parse.

    python 5-machinery/scripts/parse_trial.py <package> <out dir>      package: default | default_accurate

Text is parsed with punctuation tokens removed (sentence splits still come from the original text, as today). Each book
gets <book>.json in the live cache's format and <book>.feats.json with XPOS and features. A finished book is skipped,
so the run can be restarted."""
import json, os, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "5-machinery/scripts"))


def main(package, out_dir):
    os.chdir(REPO)
    import stanza
    import bofm_generate as g
    from archaic_normalize import normalize
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    books = sorted(p.stem for p in (REPO / "data/parses/v0-cache").glob("*.json"))
    tok = stanza.Pipeline("en", processors="tokenize", verbose=False, download_method=None)
    kw = {} if package == "default" else {"package": package, "model_dir": os.environ["STANZA_TRIAL_DIR"]}   # own folder: the live models stay untouched
    parse = stanza.Pipeline("en", processors="tokenize,pos,lemma,depparse", tokenize_pretokenized=True, verbose=False,
                            download_method=None if package == "default" else stanza.DownloadMethod.REUSE_RESOURCES, **kw)
    for book in books:
        if (out / f"{book}.json").exists():
            continue
        verses = g.read_v0(book)
        flat, meta = [], []
        for key in sorted(verses):
            for s in tok(verses[key]).sentences:
                ws = [w for w in s.words if any(c.isalnum() for c in w.text)]
                if ws:
                    flat.append([normalize(w.text) for w in ws])
                    meta.append((key, ws))
        parsed = parse(flat).sentences
        cache, feats = {}, {}
        for (key, ows), psent in zip(meta, parsed):
            assert len(ows) == len(psent.words), (book, key)
            toks = []
            for ow, pw in zip(ows, psent.words):
                t = g.Tok.__new__(g.Tok)
                t.id, t.head, t.deprel, t.upos = pw.id, pw.head, pw.deprel, pw.upos
                t.lemma, t.form = pw.lemma, ow.text
                t.start, t.end = ow.start_char, ow.end_char
                toks.append(t)
            k = f"{key[0]}:{key[1]}"
            cache.setdefault(k, []).append([t.as_list() for t in toks])
            feats.setdefault(k, []).append([[pw.xpos, pw.feats] for pw in psent.words])
        (out / f"{book}.feats.json").write_text(json.dumps(feats), encoding="utf-8")
        (out / f"{book}.json").write_text(json.dumps(cache), encoding="utf-8")
        print(book, len(flat), "sentences", flush=True)
    print("done", package)


if __name__ == "__main__":
    main(*sys.argv[1:3])
