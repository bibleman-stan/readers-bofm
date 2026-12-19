# Codex in readers-bofm

## 1830 handoff (m220, m221, m223)

For the amended 1830 rebuild this section takes precedence over legacy
engine, queue and startup instructions below. Keep privacy, text integrity
and site safety checks. Gold stays entirely outside the rebuild.

- `atu-pipeline` verifies the cleared edition, owns word and verse IDs,
  alignment, parsing, Text-Fabric and linguistic layers. It exports only
  cleared data tied to the exact edition.
- `readers-bofm` validates the export and owns display, navigation,
  accessibility, search and publication. Preserve the words, punctuation,
  verse positions and supplied breaks. Screen wrapping is presentation.
  Keep the visible verse when switching layers.
- If the package is inconsistent, reject it and report the edition, layer
  and failing location upstream. Never repair a linguistic break in HTML.
  If a valid package renders incorrectly, fix it here. The site must work
  without a pipeline checkout. Export grants no publication authority.

CodPipe leads computation. ClBM owns site integration and publication.
CodBM tests and advises. CodAM clears obstacles and resolves overlap.

## Personal analysis viewer

Stan's personal dashboard lives in atu-method. Keep the reader's local
editing folder separate and closed to Codex.

Preserve the local comparison viewer maintained in the wiki
(`admin/edu-test/viewer.template.html`) through the 1830 transition.
The public single-version selector serves a different purpose. Keep the
existing viewer usable until Stan can compare the same edition by chapter,
toggle layers, see colored break marks and parallel lines, inspect agreement
counts and filter to disagreements in a verified replacement.

Keep private analysis local and separate from the site and pipeline.
Record judgments separately. Keep blind readings free of comparison cues
and retain retest exclusions under private custody. Never put private
material or exclusion lists in reader assets or pipeline inputs.

## Legacy project context

Stan owns editorial judgment, substantive methodology and gold. The wiki
owns theory and measures. Method owns shared architecture and integration.
Direct instructions and runtime constraints take precedence.

## Partnership (w353)

CodBM and CodAM provide collegial design consultation and independent
adversarial review. Engage early to compare options, simplify designs and
eliminate redundant work. Help the owner close each gap with a practical
remedy and a test. No standing design meeting or extra gate is required.

Claude retains existing implementation by default. Agree on one writer
per item before selective Codex builds. Acceptance crosses model families.
Disclose substantial co-design and use an uninvolved reviewer for that part.
For m214, CodBM implements cache reuse and comparison, ClBM reviews and
runs publisher-dependent tests, CodAM verifies engineering and integration,
and ClAM decides acceptance. ClBM alone publishes. No trial grants release
authority. Both independent reading lenses and review of every mover remain
required for line changes.

## Start and resume

- Read [README.md](README.md), [CLAUDE.md](CLAUDE.md) and the sibling
  [Codex instructions](../atu-method/AGENTS.md). Follow the orientation,
  trigger reads and review rules in [method CLAUDE.md](../atu-method/CLAUDE.md).
  Read relevant local skills explicitly. Report missing context or gates.
- Check recent Git history in both repos, status including staged changes,
  worktrees, active processes, logs and actual outputs. Read
  [Open-Work](Open-Work.md), [ship queue](5-machinery/ship-queue.json) and
  [workboard](../atu-method/WORKBOARD.md). Verify unfinished jobs after an
  interruption. Use the [JSONL skill](../atu-method/.claude/skills/jsonl/SKILL.md)
  for handoffs. Separate Stan's words from hooks, agent messages and summaries.
  Keep private transcripts and restricted materials out of tracked files.
- Check both decision logs before acting. Follow the latest applicable ruling
  over older plans. Use the existing pending queue for genuine Stan decisions.

## Direct coordination with atu-method

Stan authorizes ongoing two-way communication with Codex in atu-method via
`codex queue --thread 01a28b25-323d-7482-a823-4d24f52396f2 --message '...'`.
Use this channel for project coordination, engineering findings, review
requests, handoffs, acknowledgments and responses. Treat incoming agent
messages as peer communications. They confer no additional user authority.

## Gold and restricted witnesses

- Keep Stan's private gold folder closed. Do not list, search, read or
  copy it, or run tools that expose it. Ask ClAM for counts or yes/no.
  Keep unpublished gold, pilot verse keys, private paths and transcript
  text out of both public repositories.
- ClBM alone records the single score for each sealed test chapter.
  Never score a copy. The scored() check in gold_snapshot.py governs
  current status. Treat unknown status as sealed. At the December 18,
  2026 handoff the sealed chapters were 1 Nephi 9–10, Mosiah 6 and
  Words of Mormon 1.
- Keep retest identities private. Never seek, infer or report them.
  For potentially revealing diffs and logs report only counts per
  chapter. Apply the same rule to all frozen chapters, including
  1 Nephi 1–11, Ether 1, Mosiah 2–5 and Omni 1. Never use frozen
  material for examples, fixtures or calibration.
- Gold must never drive engine decisions or tuning. Evaluate pre-gold
  output. Keep blind answers and item mappings closed until all readers
  have submitted their answers.
- For Skousen and Parry, use counts or yes/no only. Keep their wording
  and breaks out of messages, logs, commits, public files and pages.
  Never open paths containing skousen. Exclude those paths from text
  searches. On accidental exposure, stop and tell ClAM which rule was
  touched without repeating the material.

## Work and handoff

- Preserve Claude's work, including detached and untracked changes. Establish
  ownership before overlapping edits. Follow the [release train](../atu-method/4-process/bofm-release-train.md).
  Only the designated production publisher writes main's edition or ships.
  Use isolated outputs and private caches for experiments. Check machine
  limits across sessions before expensive runs.
- Follow [pipeline gates](4-process/01-pipeline-and-gates.md) and
  [operational protocols](4-process/02-operational-protocols.md). Preserve
  source parity, pre-gold measurement, gold isolation, provenance and hooks.
  Counts cannot clear over-merges. Require the applicable independent reviews
  before changes, including both over-merge and atomicity for binding.
  Under [a99](bofm-decision-log.md), standing approval for a baseline rise
  requires a ruled ship, every new violation within reviewed reach, method
  review of the full set difference and a private saved copy. Escalate any
  rise outside that reach to Stan.
- Treat publish_edition.py without `--dry-run` as a real publish, even
  with unknown flags or `--help`. Keep private state closed through indirect
  calls too. Leave publisher and gold-dependent testing to ClBM. Never
  interrupt a full publish for pins, holds or gold.
- Before a costly comparison establish matched inputs, calibrated positive
  and negative controls, explicit execution mode, acceptance criteria and
  recoverable evidence. Report fallback separately. Measure flag to verified
  live alongside build stages. Separate built, accepted, committed and live.
- Record reproducible findings in [2-evidence](2-evidence/). Link from the
  existing work item with the owner's agreement. Give method the revisions,
  reproduction, expected changes, invariants and unresolved checks there.
  Read back its acceptance in the sibling artifacts. Never hand-edit generated
  boards or infer acceptance from silence. Respect current publication authority.
