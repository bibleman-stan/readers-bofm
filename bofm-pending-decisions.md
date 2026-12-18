# Pending Decisions — readers-bofm

Open decisions only, each Stan's to make; ruled ones are in [`bofm-decision-log.md`](bofm-decision-log.md), the convention in [`4-process/decisions-convention.md`](4-process/decisions-convention.md).
Next ID: **a107** (a104 was spent as a run label, the m205 content-noun sweep; a105 and a106 are below).

---

## Open — Stan's to make

### a106 — Keep VS Code from indexing the agent worktrees?

**The ask.** Memory, not cores, now limits how many workers a publish can use (m209; about 2.4 GB was free on
2026-12-18). The biggest single process is a Pylance language server at about 1.48 GB. This repo's
`.vscode/settings.json` already keeps VS Code from scanning `.venv`, `audio` and `data/parses`, but not
`.claude/worktrees/`, where agent worktrees (each a full copy of the repo, with a 36,854-line seam_sim.py) are made.
16 such copies stood there until 2026-12-18. They were pruned that day (their unsaved work went to
bom-reader-private `builds/worktree-prune-2026-12-18/`), so none stands there now, but new agents make new ones.
The change: add `"**/.claude/worktrees/**": true` to `files.watcherExclude` and `search.exclude`, and the same path to
`python.analysis.exclude`. It is your editor's config, so it is yours to OK (raised by atu-method).

**Options.** (1) Yes: add the three excludes; Pylance's memory is compared after your next window reload. (2) No: leave
the settings as they are.

**Recommendation: (1).** It changes nothing in the edition, and it keeps future agent worktrees from costing memory.

### a105 — Mosiah 18:13: take your pin off?

**The ask.** In a100 you kept Mosiah 18:13 pinned by name. The pin is your hand edit from 6-stan-edits round 1
(2026-12-10). The reason it was kept (the rules did not join the opening frame) is now fixed: since SEAM_FJ_NONVERBAL_PRED
(ba1fce9) the rules give the joined line. Taking the pin off moves three places against your lines, and atu-method's two
lenses passed all three (gates sec. 116 for the two later joins, sec. 127 for the frame join).

| your pin (live now) | the rules' lines (after the unpin) |
|---|---|
| And when he had said these words, / the Spirit of the Lord was upon him, | And when he had said these words, the Spirit of the Lord was upon him, |
| having authority from the Almighty God, / as a testimony that ye have entered into a covenant to serve him | having authority from the Almighty God, as a testimony that ye have entered into a covenant to serve him |
| and may he grant unto you eternal life, / through the redemption of Christ, | and may he grant unto you eternal life, through the redemption of Christ, |

Every other line of the verse stays as it is (the rules' own lines, `engine-1813-ce4b624.log`). Reach, measured: a dry
publish without the pin (at ce4b624, kept for the ship) changes **Mosiah 18:13 only**, in both the reader's edition and
the engine's, to exactly the lines on the right; every other verse in all 15 books is unchanged (private
`reviews/m204-holds-2026-12-16/builds/mosiah-18-13-unpin/`).

**Options.** (1) Yes: unpin; the real publish must equal the dry run's kept copy. (2) No: the pin stays and your lines stand.

**Recommendation: (1)**, because each of the three joins is a lensed rule outcome. (2) costs nothing if you prefer your lines.
