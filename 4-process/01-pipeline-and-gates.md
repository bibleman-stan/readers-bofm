# Pipeline and Gates — what runs, what blocks, and what nothing catches

Historical reference for the earlier edition only. For the 1830 reader follow [the current handoff](../AGENTS.md).

**Purpose**: one place to see how a segmentation change travels from idea to bomreader.com, which gate stands at each seam, and — most important — **which failure classes have no gate at all**. Written 2026-08-06 after a cross-repo edit introduced 103 dangling canon citations that this repo's pre-commit gate caught and the originating repo's checker did not.

**The one-line lesson from that incident**: *a gate only sees what it is pointed at.* The repointing tool skipped `private/`, and the integrity checker in the other repo could not see what the repointer refused to walk. Two tools shared a blind spot and both reported clean.

---

## The corpus pipeline

```mermaid
%%{init: {"flowchart": {"useMaxWidth": true}} }%%
flowchart LR
    V0["v0<br/>source text"] --> P["Stanza parse<br/>→ v0-cache-conllu"]
    P --> V1["v1<br/>clause atoms<br/>(bofm_v1_fabric)"]
    V1 --> V2["v2<br/>binding rules<br/>(bofm_decisions, apply_rule_*)"]
    V2 --> PG["v5-pregold<br/>the engine's edition<br/>(every measure reads this)"]
    OV["v4 editorial<br/>overrides.json (pins)"] --> PG
    PG --> V5["v5<br/>published ATU lines<br/>(folder data/text-files/v5-published/)"]
    GOLD["gold study<br/>gold.json"] --> V5
    V5 --> HTML["build_book.py<br/>→ books/*.html"]
    HTML --> SITE(("bomreader.com"))
    linkStyle default stroke:#26A69A,stroke-width:2px
```

```
 v0 ──parse──▶ v0-cache-conllu ──▶ v1 clause atoms ──▶ v2 binding rules ──▶ v5-pregold
                                        v4 editorial: overrides.json ─────▶ v5-pregold
 v5-pregold + gold layer (gold.json) ──▶ v5-published
 v5-published ──build_book.py──▶ books/*.html ──▶ bomreader.com   (+ bump sw.js cache)
```

**Two editions (publication (b), 2026-12-14).** `publish_edition.py` writes both: `v5-pregold/` is the
engine's edition (engine, pins, holds, ruled steps) and is what every measure, gate, calibration
and engine input reads; `v5-published/` is the reader's, the pre-gold edition with Stan's frozen
gold-study lines laid over it last (`gold_layer.py`; retest-held verses and unsure gaps keep the
pre-gold line). A newly frozen chapter goes live through `gold_publish.py --on-freeze`, which never
carries an engine change (it asserts pre-gold unchanged). **`gold_wall.py`**, first in the
pre-commit hook on every commit, refuses any script outside the gold side that reads gold.json,
the reader's edition or publish_edition, any gold content in a measured file, a reader's edition
that is not exactly the gold layer over pre-gold, and a gold Text-Fabric module
(`data/tf-gold/<sha12>/`) that disagrees with gold.json.

Stage numbers follow atu-method m34 (v3 = LLM adjudication, not built); folder names are
stage number + role word, frozen (m42): `v1-clauses/`, `v4-editorial/`, `v5-published/`. The
old folder `data/text-files/v2/` is now `v5-published/`; a dated record naming `v2/` means it.

Three levers change what the published edition (v5) says, in ascending order of preference:

1. **Binding rules** in `bofm_v1_fabric.py` / `apply_rule_*` — permanent, corpus-wide, cheapest to maintain. Try first.
2. **UD corrections** to `v0-cache-conllu` — fixes the substrate the rules read. All 781 full-class candidates were run in June (ee9adf6: 499 with edits, 482 passed the gate, 17 failed, 282 no correction; lever-2 review, `2-evidence/lever2-fitness-review-2026-12-02.md`). The validators read `data/parses/llm-direct/` (May 2026), not this live parse, and that copy has 218 malformed trees; do not rerun these workflows as written: their prompts put line rules above UD (same review, Q4).
3. **`data/text-files/v4-editorial/overrides.json`** — judgment residuals neither of the above reaches. Token-exact and parity-safe.

## Where the gates stand

```mermaid
%%{init: {"flowchart": {"useMaxWidth": true}} }%%
flowchart LR
    PROP["proposed change"] --> G1{"§7.3<br/>audit trigger?"}
    G1 -->|"yes"| AUD["2 parallel audits<br/>over-merge + atomicity"]
    G1 -->|"no · §7.4"| APPLY
    AUD -->|"survivors of BOTH"| APPLY["apply"]
    APPLY --> G2{"parity<br/>text identical?"}
    G2 -->|"no"| STOP1["STOP"]
    G2 -->|"yes"| G3{"pre-commit<br/>validators<br/>vs baseline"}
    G3 -->|"regression"| STOP2["BLOCKED"]
    G3 -->|"clean"| G4{"quality_meter<br/>beats baseline?"}
    G4 -->|"no"| STOP3["do not deploy"]
    G4 -->|"yes"| SHIP["ship + verify live DOM"]
    linkStyle 0,1,2,3,4,6,8,10 stroke:#26A69A,stroke-width:2px
    linkStyle 5,7,9 stroke:#E57373,stroke-width:2px
```

```
 change ─▶ [§7.3 audit?] ─yes─▶ 2 audits ─survivors─┐
              └─no (§7.4)───────────────────────────┴─▶ apply
 apply ─▶ [parity] ─▶ [pre-commit validators vs baseline] ─▶ [quality_meter] ─▶ ship
            │ fail          │ regression                       │ not better
            STOP            BLOCKED                             do not deploy
```

| Gate | Where | Catches | Blind to |
|---|---|---|---|
| **§7.3 audit triggers** | before any canon edit | new rules, scope claims, closed-list extensions, retiring live rules | anything not recognised as a trigger |
| **2 parallel adversarial audits** | inside the spray Workflow | over-merge, over-fragmentation | classes the candidate scan never surfaced |
| **Text parity** | `apply_spray_survivors.py` | any change that alters characters rather than break positions | nothing — this one is reliable |
| **Pre-commit validators** | `.git/hooks/pre-commit` → `5-machinery/validators/run_all.py --baseline-check` | canon-conformance regressions per rule | **over-merge entirely**; see below |
| **quality_meter** | before deploy | net defect delta vs baseline, by genre | needs an LLM adjudication pass to produce verdicts |
| **Live-DOM verify** | after push | "commit succeeded but the page didn't change" | nothing, if actually run |

## The blind spots — read this part twice

```mermaid
%%{init: {"flowchart": {"useMaxWidth": true}} }%%
flowchart LR
    C["a change"] --> B1["over-merge<br/>NO validator detects it"]
    C --> B2["BOFM_PUBLISHED_DIR ignored<br/>by ~15 validators"]
    C --> B3["baseline is counts-only<br/>offsetting errors cancel"]
    C --> B4["gates skip what<br/>tools refuse to walk"]
    B1 --> H["ships silently"]
    B2 --> H
    B3 --> H
    B4 --> H
    linkStyle default stroke:#E57373,stroke-width:2px
```

- **No validator detects over-merge.** This is Stan's red line and the automated layer is blind to it. Only the adversarial audits and `quality_meter` see it. Never let a merge reach deploy on validator-clean alone.
- **~15 older validators ignore `BOFM_PUBLISHED_DIR`** (formerly `BOFM_V2_DIR`; both names are honoured) and glob the real published directory, so a prototype scored through the override silently measures the *old* corpus.
- **`--baseline-check` is counts-only.** A fix and a new break of equal size cancel out. Honest triage needs a per-violation set diff.
- **`--update-baseline` on a regressed run is forbidden.** It converts a regression into the new normal.
- **A gate only sees what it is pointed at** — the 2026-08-06 incident. Cross-repo tooling must walk the canon under `private/`, not just public docs.
- **A git call inside a hook inherits the hook's `GIT_*` variables** — the 2026-12-14 incident. gold_wall's new rule 4 calibration ran `git init` and `git add` on a throwaway repo from inside the pre-commit hook. The hook's `GIT_DIR` and `GIT_INDEX_FILE` leaked in: the init rewrote this repository's shared `.git/config` with `core.bare=true` (07:24:35 local), so every git command in main failed. The add also put the fixture files in a worktree's index. core.bare was set back to false within minutes; no commit was lost and none strayed (reflog checked). A 5-minute gold publish run in that window would have failed on git. Fix (ad45de2): every git call gold_wall makes passes an environment without `GIT_*` (`_git_env`), and `-C` names the repository. Rule for any script a hook runs: never let a subprocess git inherit `GIT_*`.
- **main must not be left dirty, even for a default-off switch** — 2026-12-14. A SEAM_W320 edit in progress in main's working copy made the 5-minute task refuse Stan's frozen 1 Ne 4 (14:02Z). Engine work happens in a scratch worktree, and main takes only finished commits.

## Current gate state (2026-08-06)

`validate_doc_pointers.py` is CLEAN. Four validators sit **above baseline and are not from this session's work** — `data/`, `books/`, `5-machinery/validators/` were untouched:

| Validator | Baseline | Current |
|---|---|---|
| `validate_rule_12_compound_verb.py` | 1 | 3 |
| `validate_rule_15_vocative.py` | 227 | 230 |
| `validate_rule_19_ud.py` | 960 | 970 |
| `validate_rule_29_ud.py` | 3 | 4 |

These currently **block any commit that stages canon or corpus**. Doc-only commits skip the check. Resolving them is a Stan decision: investigate, or waive with `--no-verify` and say why in the message.

## Before a release: the assembled file must reproduce

`.venv/Scripts/python.exe 5-machinery/scripts/assemble_check.py <scratch folder>` regenerates `v4-assembled` and
compares; it must report 0 verses differing. A parse or generator change that moves it is committed with the
regenerated file, and any verse that would move on the site is held or gated. The file went stale unnoticed from
12-03 to 12-11 for want of this check.

## The parse cache is a build product

`data/parses/v0-cache/` is the June base parse plus the corrections in `5-machinery/parse/ledger.jsonl`.
`python 5-machinery/parse/build_cache.py` must report that the two are equal. To correct the parse, append a ledger
record and run it with `--write`; do not edit a cache file. The modern word the parser is shown for an archaic one comes
from `5-machinery/parse/normalizer-table.json`, frozen: changing it changes parses.

## Related

- `4-process/02-operational-protocols.md` — shell and commit discipline
- `../atu-method/1-method/framework.md` §7 — the change protocol the §7.3 gate implements
- `../atu-method/4-process/improvement-loops.md` — why gates that never run are the actual failure mode
