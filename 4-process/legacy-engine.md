# Legacy engine instructions (retired for the 1830 rebuild)

Moved out of [CLAUDE.md](../CLAUDE.md) on 2026-12-19 (Stan, m220/m221). They describe the old engine and the
2020-text reader, which the site still serves at its front page. They direct no new work. Read them only to
maintain or remove that old edition.

**Work here. Do not hand off.** The gates live where the corpus lives: the
pre-commit validators, the parity checks, `quality_meter`, and the baseline
comparison all run in this repo. A session operating on BoFM from elsewhere has
no gate coverage — on 2026-08-06 exactly that produced 103 dangling canon
citations, caught only when this repo's pre-commit hook ran.

## What this is

A colometric reading edition of the Book of Mormon at **bomreader.com**, for ESL
readers, children, and newcomers. Each line renders one **atomic thought unit**
(ATU). Reference implementation for the `readers-*` siblings.

Pipeline (stage numbers per atu-method m34): `v0` source → `v1` parse (Stanza; the live parse
is `legacy-data/parses/v0-cache/<book>.json`) → clause atoms (`bofm_v1_fabric.py`) → `v2` binding rules →
`v3` adjudication: correction layers two line-blind LLM readers agreed on, in
`legacy-data/text-files/v3-adjudication/` (the a61 parse-fix overlay, the describe / identify calls, the participle supplement) → `v4` editorial review (hand-pins, cross-verse merges,
`legacy-data/text-files/v4-editorial/`) → the assembled lines, `legacy-data/text-files/v4-assembled/`
(`bofm_generate.py` writes here) → the w37 seam simulation, `5-machinery/scripts/seam_sim.py`,
run by `publish_edition.py` (it checks the words are unchanged) → the engine's edition,
`legacy-data/text-files/v5-pregold/` (everything that measures, gates, calibrates or feeds the engine reads this one) →
Stan's frozen gold-study lines laid over it last (gold.json, written by `gold_import.py` into a gold folder it creates on the first publish; laid by `gold_layer.py`; a newly frozen chapter goes
live through `gold_publish.py --on-freeze`, run on a cue from Stan or atu-method (a97: the 5-minute Windows task
"readers-bofm gold publish" is disabled; run `gold_publish_task.py` by hand so the backend log still records it; it refuses while main has modified tracked build inputs or is not at origin/main, and tells Stan
so on his page, so don't leave main dirty), and `gold_wall.py` in the pre-commit hook keeps gold out of every measure)
→ `v5` published edition, the reader's
(`legacy-data/text-files/v5-published/`; folder names are stage number + role word, frozen — atu-method
m42 — the old name "v2" is retired and never reused, so an old record that names it means
this folder; book files are `*-2020-sb-v5.txt`) → `build_book.py --all booklist.txt --out books/`
→ `books/*.html` → the site. Bump `sw.js` after source changes, and check the live site.

## Where to look

| For | Go to |
|---|---|
| **decisions waiting on Stan** | [`bofm-pending-decisions.md`](../bofm-pending-decisions.md) — open only, each with an ID (`a1` …) |
| **work Claude still owes (not decisions)** | [`Open-Work.md`](../Open-Work.md) — "nothing pending" in the queue never means nothing left to do |
| **decisions already made** | [`bofm-decision-log.md`](../bofm-decision-log.md) — same IDs; read before re-asking anything |
| the doc map (all five places) | [`3-project/00-index.md`](../3-project/00-index.md) |
| **how the work is meant to improve itself** | [`4-process/00-improvement-loops.md`](../4-process/00-improvement-loops.md) |
| **pipeline + every gate + what nothing catches** | [`4-process/01-pipeline-and-gates.md`](../4-process/01-pipeline-and-gates.md) — read the blind spots twice |
| corpus measurements (the evidence layer) | [`2-evidence/`](../2-evidence/) |
| shell + commit discipline | [`4-process/02-operational-protocols.md`](../4-process/02-operational-protocols.md) |
| at-scale re-break procedure | `.claude/skills/bofm-rebreak-at-scale/` |
| BoFM method canon | `1-method/` (tracked since 2026-08-06) |
| cross-corpus methodology (authoritative for canon) | `atu-method/00-start-here.md` |
| the theory + scholarship behind it | `~/work/atu-nlp-wiki/` |
| the code — pipeline, gates, notebooks | `5-machinery/` (`scripts/`, `validators/`, `colab/`) |

**Before acting on anything decided in another repo, read that repo's session
transcript** — `JSONL: <workspace>`, or `5-machinery/scripts/dump_session_tail.py`. This repo
is one organ of four (`atu-method`, `atu-nlp-wiki`, `meta-wiki`), decisions made
in one routinely govern work here, and a session that cannot see its siblings
will rebuild what one of them already has. It has already happened. The channel
is cheap; see [`4-process/00-improvement-loops.md`](../4-process/00-improvement-loops.md) loop ⓪.

## Live state, and standing facts

**What is live** (which edition, built from what, when) is recorded in one place:
atu-method's [deployment status record](../../atu-method/2-evidence/deployment-status.md).
Read it there and verify against git and the live site. This file keeps no dated snapshot, so it
cannot go stale the way the 2026-08-07 one did (that one described the coarse pre-w37 edition; the
w37 seam-simulation edition shipped 2026-12-03, 2b7a325).

The facts below are standing rules, not a snapshot:

- **There is no accuracy measure today.** The gold yardstick was retired on
  2026-12-01 (a43; Stan's own marks, inconsistent over time). Never tune or
  select rules on it; any score against it is agreement with a retired gold.
  Judge changes by `5-machinery/scripts/boundary_matrix.py audit`
  (self-consistency), each rule's grounded criterion, and reading the verses.
  A new gold with independent annotators is wiki w29.
- **The mechanical binding layer is at its ceiling.** Remaining defects need
  token-in-context judgment. Three levers, in order of preference: rules in the
  engine (the line rules are in `seam_sim.py`, the w37 seam simulation; the clause
  atoms it starts from come from `bofm_v1_fabric.py`); parse corrections to the live
  parse `v0-cache` (lever 2, and a61's overlay); `legacy-data/text-files/v4-editorial/overrides.json`.
- **The EModE parser-training route is CLOSED** — a PCEEC-trained parser lost a
  blind two-adjudicator gate to off-the-shelf Stanza 21–6. Do not reopen without
  real in-register gold. (LLM post-editing of Stanza output is a *different*
  mechanism and is not closed.)
- **The live parse is `legacy-data/parses/v0-cache/<book>.json`** (`bofm_generate.py` CACHE_DIR).
  `legacy-data/parses/v0-cache-conllu/` is its CoNLL-U export (`bofm_generate.py` writes it), and it
  can drift from the live parse. Never `legacy-data/parses/ensemble/stanza/` (superseded
  reference only).
- `5-machinery/scripts/bofm_generate.py --stage v1` renders the bare clause layer to
  `legacy-data/text-files/v1-clauses/` as a parallel view. Default stays `v2`.

## Two gates that will bite you

- **No validator detects over-merge.** It is Stan's red line and the automated
  layer is blind to it. Only adversarial audit and `quality_meter` see it.
  Validator-clean is never evidence that a merge is safe.
- **The baseline is counts-only.** `--baseline-check` compares totals, so a fix and a
  new break cancel out. It was re-set from the shipped w37 edition on 2026-12-03 (2b7a325),
  after the per-violation set-diff explained every rise (a7; Stan's OK in this session, and
  atu-method m113). **Never `--update-baseline` on your own**: a re-baseline needs the
  set-diff (`violation_diff.py`) first and Stan's OK in this session. Many validators still
  encode the pre-w37 canon. Do not `--no-verify` without Stan saying so.

## Third-party material

The Book of Mormon text is public domain; other editors' *arrangements* are not.
Parry's parallelism overlay was removed from the build and the live pages on
2026-08-07. Skousen's and Parry's line data stay gitignored and local. Measured
results (counts, rates) may be committed; **a list of their break positions may
not** — with the public text that losslessly reconstructs the arrangement.

## History

Prior 229-line operational discipline is archived at
[`_archive/2026-05-19-pre-unification/CLAUDE.md`](../_archive/2026-05-19-pre-unification/CLAUDE.md).
This file became a hand-off stub under the 2026-05-19 orchestrator unification,
which the 2026-06-28 repo-autonomy reorganization reversed.

`Audit-skippable per §7.3 (§7.4 — documentation only; no canon, no rule, no data)`
