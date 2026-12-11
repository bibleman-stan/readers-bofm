"""w261 + w263 reach, read-only (atu-method FW-REL-PAIR, FW-SHARED-WORD): published breaks between two verbs that the
two rulings would keep on one line.

    .venv/Scripts/python.exe 5-machinery/scripts/w261_w263.py <out.md>     (PYTHONPATH=../atu-method)

A site is a break before the second of two verbs the parse joins (conj), where the second has no subject of its own.
  w261: the first verb heads a "who" / "which" clause.
  w263: the two share a word written once (a helping verb, "to", "began to"): the second verb has neither a helping verb
        nor "to" of its own, and each verb phrase is six words or fewer. A site that is both is listed under w261.
--candidate <out.md> writes the gate candidate (before / after, with w268's holds). Changes nothing."""
import contextlib, io, json, re, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
for p in (REPO / "5-machinery/scripts", REPO / "5-machinery", REPO):
    sys.path.insert(0, str(p))
import bofm_generate as g
import seam_sim as ss
from ruled_cases import verses, al

LIMIT = 6
# the four builder fixes owed after atu-method's gate (2026-12-11), each switchable so its catch can be counted
FIXES = {"tense", "negative", "series", "yea", "have", "passive", "which-phrase"}
# "size" (count the helping verbs in the six words) is left off: on the first gate it dropped 13 cleared verses to catch 6
HAVE = {"have", "has", "had", "hath", "hast", "hadst"}
BE = {"be", "is", "are", "was", "were", "been", "being", "art", "wast", "am"}
PAST_ONLY = {"came", "went", "saw", "took", "gave", "fell", "began", "ran", "knew", "wrote", "spake", "did", "was", "were",
             "arose", "chose", "drove", "slew", "threw", "grew", "became"}
SAME_PARTICIPLE = {"come", "become", "run", "overrun", "overcome"}
MODAL_DO = {"do", "did", "doth", "dost", "didst", "shall", "should", "will", "would", "may", "might", "can", "could",
            "must", "shalt", "wilt", "canst", "mayest", "shouldst", "wouldst"}


def rel(t):
    return (t.deprel or "").split(":")[0]


def sites(lines, sents):
    """[(line number, rule, first verb, second verb, words in each verb phrase)]"""
    text, where, pos = al(" ".join(lines)), {}, 0
    starts, n = [], 0
    for ln in lines:
        starts.append(n)
        n += len(al(ln))
    for sn, s in enumerate(sents):
        for t in s:
            f = al(t.form or "")
            if f:
                j = text.find(f, pos)
                if j >= 0:
                    where[(sn, int(t.id))] = j
                    pos = j + len(f)
    line_of = lambda off: max(i for i, s_ in enumerate(starts) if s_ <= off)
    out = []
    for sn, s in enumerate(sents):
        by = {int(t.id): t for t in s}
        kids = {}
        for i, t in by.items():
            kids.setdefault(int(t.head or 0), []).append(i)

        def sub(i):
            return [i] + [x for c in kids.get(i, []) for x in sub(c)]

        has = lambda i, *r: any(rel(by[c]) in r for c in kids.get(i, []))
        for v, t in by.items():
            h = int(t.head or 0)
            if rel(t) != "conj" or h not in by or has(v, "nsubj", "expl", "csubj") or not (t.upos in ("VERB", "AUX") or has(v, "cop")):
                continue
            first = by[h]
            if not (first.upos in ("VERB", "AUX") or has(h, "cop")):
                continue
            cc = next((c for c in sorted(kids.get(v, [])) if rel(by[c]) == "cc"), None)
            lead = [x for x in sorted(sub(v)) if by[x].upos != "PUNCT"]
            if not lead or (sn, lead[0]) not in where or (sn, h) not in where:
                continue
            ln = line_of(where[(sn, lead[0])])
            if ln == 0 or where[(sn, lead[0])] != starts[ln] or line_of(where[(sn, h)]) != ln - 1:
                continue                                    # the break falls exactly before the second verb phrase
            second = [x for x in lead if x != cc]
            front = min([h] + [c for c in kids.get(h, []) if rel(by[c]) in ("aux", "cop") and "size" in FIXES])
            one = [x for x in sub(h) if front <= x < lead[0] and by[x].upos != "PUNCT"]
            relword = first.deprel == "acl:relcl" and any((by[x].form or "").lower() in ("who", "which", "whom") for x in sub(h)
                                                          if x < h)
            up = int(first.head or 0)
            shared = ((has(h, "aux") and not has(v, "aux", "mark", "cop"))
                      or (any(rel(by[c]) == "mark" and (by[c].form or "").lower() == "to" for c in kids.get(h, []))
                          and not has(v, "mark", "aux"))
                      or (up in by and (by[up].lemma or "").lower() == "begin" and not has(v, "mark", "aux")))
            size = (len(one), len(second))
            open_ = [(by[x].form or "").lower() for x in lead[:3]]
            if "yea" in FIXES and ("yea" in open_ or al(by[max(x for x in sub(h) if x < lead[0])].form or "") == "yea"):
                continue                                    # never across a stand-alone yea
            negated = lambda i: any((by[c].form or "").lower() in ("not", "never", "neither", "no") for c in kids.get(i, []))
            if "negative" in FIXES and (set(open_) & {"nor", "neither"} or (negated(v) and negated(h))):
                continue                                    # w240: a second negative is a matched denial and keeps its break
            # members of one series share their subject: a conjunct with a subject of its own starts a new clause
            verbs = lambda i: [c for c in kids.get(i, []) if rel(by[c]) == "conj" and (by[c].upos in ("VERB", "AUX"))
                               and not has(c, "nsubj", "expl", "csubj")]
            if "series" in FIXES and (len(verbs(h)) >= 2 or verbs(v) or (rel(first) == "conj" and up in by
                                      and by[up].upos in ("VERB", "AUX") and not has(h, "nsubj", "expl", "csubj"))):
                continue                                    # three or more is a series, not a pair (w265)
            if True:                                        # causes named by the gate's reviewers (held-reasons.json)
                aux = [(by[c].form or "").lower() for c in kids.get(h, []) if rel(by[c]) == "aux"]
                form, lemma = (t.form or "").lower(), (t.lemma or "").lower()
                modal = bool(set(aux) & (MODAL_DO))
                if not modal and not has(v, "aux", "mark"):
                    # after "have" a participle is shared; a simple past or a bare present carries its own tense
                    if "have" in FIXES and set(aux) & HAVE and (form in PAST_ONLY or (form == lemma and lemma not in SAME_PARTICIPLE)):
                        continue
                    # after a passive "be": a bare present, a simple past, or an active verb with its object shares nothing
                    if "passive" in FIXES and set(aux) & BE and (form in PAST_ONLY or form == lemma or has(v, "obj")):
                        continue
                if "which-phrase" in FIXES and relword and any((by[x].form or "").lower() in ("which", "whom")
                        and (rel(by[x]) in ("det", "obl") or has(x, "case")) for x in sub(h) if x < h):
                    continue                                # an adjunct "in which" / "during which": held (w279, waiting on Stan)
            if "tense" in FIXES and shared and not relword:
                # a bare form is shared with to / began / a modal / do; a participle with have / be. Anything else carries
                # its own tense: nothing is shared
                bare = (t.form or "").lower() == (t.lemma or "").lower()
                helpers = {(by[c].form or "").lower() for c in kids.get(h, []) if rel(by[c]) == "aux"}
                if not bare and not helpers - MODAL_DO:      # with have / be the form does not tell
                    continue
            if relword:
                out.append((ln, "w261", first.form, t.form, size))
            elif shared and max(size) <= LIMIT:
                out.append((ln, "w263", first.form, t.form, size))
    return out


def run():
    V = verses(REPO / "data/text-files/v5-published")
    found = []
    for book in sorted(p.stem for p in (REPO / "data/parses/v0-cache").glob("*.json")):
        with contextlib.redirect_stderr(io.StringIO()):
            parsed = g.parse_book(book)
        ss.apply_a61(book, parsed)
        for (c, v), sents in parsed.items():
            key = f"{al(book)} {c}:{v}"
            if key in V:
                found += [(key, V[key], *x) for x in sites(V[key], sents)]
    return found


MAX_JOINED = 25
# w268 (Stan 2026-12-11): held from the join; so is any joined line past 25 words
W268_HELD = {"3nephi 19:14", "alma 34:35", "alma 41:7", "helaman 7:5", "2nephi 9:51",
             "alma 62:36"}     # m101's known-bad verse (framework)


def join(lines, found):
    """(new lines, [(rule, joined line)], [joined lines refused as past 25 words]) for the sites `sites` found"""
    new, done, long_ = list(lines), [], []
    for ln, rule, *_ in sorted(found, reverse=True):
        both = f"{new[ln - 1]} {new[ln]}"
        if len(both.split()) > MAX_JOINED:
            long_.append(both)
            continue
        new[ln - 1:ln + 1] = [both]
        done.append((rule, both))
    return new, done, long_


def candidate(out, addon=False):
    """the gate candidate: before / after per verse. Writes no edition. addon: only the verses carrying a pin or a hand
    edit (w262: breaks set before w254 are not protected; none of these was set since), each with its pin's own note."""
    S = REPO / "5-machinery/scripts"
    keep = {al(k.split()[0]) + " " + k.split()[1] for k in
            list(json.loads((REPO / "data/text-files/v4-editorial/final-pins.json").read_text(encoding="utf-8"))["pins"])
            + list(json.loads((S / "stan-overrides.json").read_text(encoding="utf-8"))["verses"])}
    by_verse = {}
    for key, lines, *site in run():
        by_verse.setdefault(key, (lines, []))[1].append(tuple(site))
    rows, held, stan, long_ = [], [], [], []
    for key, (lines, found) in by_verse.items():
        if key in W268_HELD:
            held.append(key)
            continue
        if addon != (key in keep):
            if addon:
                continue
            stan.append(key)
            continue
        new, done, over = join(lines, found)
        long_ += [(key, x) for x in over]
        if done:
            assert al(" ".join(new)) == al(" ".join(lines)), key
            rows.append((key, sorted({r for r, _ in done}), lines, new))
    assert addon or any(k == "alma 1:2" for k, *_ in rows), "calibration: Alma 1:2 must be in the candidate"
    notes = json.loads((REPO / "data/text-files/v4-editorial/final-pins.json").read_text(encoding="utf-8"))["pins"]
    assert not any(k in W268_HELD for k, *_ in rows)
    M = ["# w261 + w263 gate candidate: verb pairs joined (publishes nothing)", "",
         f"{len(rows)} verses change. Held by name (w268): {', '.join(sorted(held))}. Left alone as Stan's own lines: "
         f"{', '.join(stan) or 'none'}. Joins refused as past {MAX_JOINED} words: {len(long_)}.", ""]
    for key, rules, a, b in rows:
        if addon:
            M += [f"<!-- {key}: {(notes.get(key) or {}).get('ruling', 'hand edit, no pin')} -->", ""]
        M += [f"## {key} ({', '.join(rules)})", "", "Before:", ""] + [f"    {x}" for x in a] + ["", "After:", ""] \
            + [f"    {x}" for x in b] + [""]
    M += ["## Refused as too long", ""] + [f"- {k}: {x}" for k, x in long_]
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Path(out).write_text("\n".join(M) + "\n", encoding="utf-8")
    print("verses", len(rows), "| held by name", len(held), "| Stan's", stan, "| past 25 words", len(long_))


if __name__ == "__main__":
    if sys.argv[1] in ("--candidate", "--addon"):
        candidate(sys.argv[2], sys.argv[1] == "--addon")
        sys.exit()
    found = run()
    got = {(k, r) for k, _l, _n, r, *_ in found}
    assert ("alma 1:2", "w261") in got, "calibration: Alma 1:2 'who was large, / and was noted' not found"
    M = ["# w261 and w263 reach: breaks the two verb-pair rulings would join (read-only; needs Stan's yes to publish)", ""]
    for r, title in (("w261", "Two verbs under one who / which"), ("w263", "Two verbs sharing a word written once, six words or fewer each")):
        rows = [x for x in found if x[3] == r]
        M += [f"## {r}: {title} ({len(rows)} breaks in {len({x[0] for x in rows})} verses)", ""]
        for key, lines, ln, _r, a, b, size in rows:
            joined = f"{lines[ln - 1]} {lines[ln]}"
            M.append(f"- **{key}** ({a} + {b}; {len(joined.split())} words joined): {lines[ln - 1]} / {lines[ln]}")
        M.append("")
    M += ["Not checked: whether the joined line passes the other rules, or whether the parse is right.",
          "Alma 1:5 (Stan's w263 example) is " + ("listed." if ("alma 1:5", "w263") in got else "NOT found by this search.")]
    Path(sys.argv[1]).parent.mkdir(parents=True, exist_ok=True)
    Path(sys.argv[1]).write_text("\n".join(M) + "\n", encoding="utf-8")
    for r in ("w261", "w263"):
        rows = [x for x in found if x[3] == r]
        print(r, "breaks", len(rows), "verses", len({x[0] for x in rows}),
              "| joined past 25 words:", sum(len(f"{x[1][x[2] - 1]} {x[1][x[2]]}".split()) > 25 for x in rows))
        for key, lines, ln, *_ in rows[:4]:
            print("   ", key, "|", lines[ln - 1][-50:], "/", lines[ln][:50])
    print("Alma 1:5 w263:", ("alma 1:5", "w263") in got)
