# Design: m149 v6-stan sync, v3 (v2 re-audit fixes N1-N12 folded in; for a quick re-read)

**Ruling:** m149 (atu-method Decision-Log l.161), with its implementation rulings (atu-method rulings-execution.json m149, 26d8c10).

- Stan, 2026-12-06: *"a v6 folder with verses i could be changing"*; *"build it and let's see how it goes"*.
- Folder placement is (B).
- Edits go in their own tracked layer.
- The word check is hardened first (B1).

**v1 audit:** REDESIGN, limited to storage and comparison (the private audit report, m149-audit-2026-12-06, in the bom-reader-private review folder). Below, each blocker (B1–B5) and major (M1–M7) cites the fix that answers it.

## 0. Prerequisite (B1, shipped separately before any m149 code)

`publish_edition._words` compares exact whitespace-split tokens with `--` as its own token: case, punctuation and every word are kept; SPACING beside a dash is the one stated exception (a line break at a dash records no space either way - Alma 9:28, Hel 12:13). It replaces the letters-and-digits `_norm` in all three checks (apply_pins, the drift-hold check, the parity check). Its in-script calibration refuses each planted change ("men,to", "Godunto", "mani festations", "To profit", "+", "/", a dropped comma, "." to ";", unto to to, a deleted "--", a dropped marker) and accepts the two real dash shapes. Residual: a pin may change the spacing at a dash. The §2 slot tokenizer uses the same dash rule.

## 1. The folder (M7, M4, M5)

- **Where:** `readers-bofm/6-stan-edits/<v5 stem>.md`, one file per book, gitignored. The `.md` extension makes it visible in the vault; Stan's Obsidian config is untouched. Inside, the format is v5's own: a `c:v` line, then the lines, then a blank line.
- **Stem round-trip.** On every run, assert that each file's stem maps to exactly one v5 book file and back. Any other file in the folder gets a stray-file warning and is never read.
- **Normalised reading (M4).** Line endings go to LF. Trailing whitespace is stripped. Blank lines inside a verse are ignored, and any frontmatter is ignored. Each `# read to c:v` marker is removed before comparison (see §6). A file that was only opened and saved yields 0 edits. The calibration asserts this with a CRLF round-trip of a whole book.
- **Init (B3)** copies from `git show HEAD:<v5 file>` only, never the working tree, and records the base commit and time in a base record inside the folder.
- **Backup (M5).** Every sync and every refresh first copies the folder to `bom-reader-private/stan-v6-snapshots/<timestamp>/`.

## 2. The layer: a new tracked file, stan-v6-edits (json) beside final-pins in v4-editorial, (B2, B3, B4)

It is tracked and separate from final-pins.json; the sync never writes final-pins. Each verse's entry is a list of BREAK OPERATIONS:

- `{"op": "join"|"split", "slot": <break-slot index>, "ctx": [3 tokens left, 3 right], "before": [pre-edit lines], "base": <commit>, "ts": ..., "state": "live"|"dormant"}`
- **Break slots (N4):** the verse is tokenised DASH-AWARE: `--` is its own token, so 'Jews-- / even' and 'Jews / --even' are distinct slots. `slot` = the gap after token k in that stream. The 226 published breaks at a dash and the 198 verses whose per-line token count differs from `len(_words)` (incl. pinned 1 Ne 10:4, 10:17) are the calibration set: every v5 break must map to a slot and back.
- **Fingerprint (N5):** `ctx` must match the current verse at the slot; if not (a cross-verse merge, a moved neighbouring break, a re-pin), the op is NOT applied and is reported as orphaned.
- `before` holds the verse's lines as Stan saw them.

**Publish (N2)** applies the layer LAST - after the engine, the pins AND the holds - to the verse exactly as it would otherwise ship. Holds are NOT skipped: a held verse ships its held (published) lines with Stan's ops on top; an unheld verse ships the engine's gated lines with Stan's ops on top. So no ungated engine line ships through an m149 verse, and accepted switches still reach it. Each operation:

- A join at its `slot` applies only if the current lines have a break there; a split only if they don't.
- **Dormant, never deleted (N3):** an op whose break state the shipped verse already has (the engine or a release made it) becomes `dormant` - kept, not applied. If a later build loses that break, the op re-applies. Only Stan reverting it in his folder removes it (m92 (1)/(4)).
- So a stale base can never roll back a gated release (B3). Only Stan's own breaks move, and the result is checked with `_words`.

**Revert (B2).** An operation is dropped when Stan's current folder no longer contains it, judged at its own slot and fingerprint, not against the folder's base. A refresh never drops a shipped edit.

**Mass-drop guard (N6):** a sync that would drop more than 5 ops, or any re-init of the folder, refuses unless `--confirm-drop N` names the exact count.

**Existing pins (B4).** final-pins.json is not merged.

- On a pinned verse, the operations apply on top of the pin's lines.
- If an operation touches a `stan_lines` line of an existing pin, the sync reports it and does not apply it. Two Stan rulings conflict, so Stan decides.
- CLASS pins (atu-method's gated-change pins, no Stan ruling) take operations normally. Every other pin falls under the Stan-line rule below.
- **One class rule (N7):** an op on any verse whose lines are Stan's (a pin whose ruling cites Stan with or without `stan_lines`, MUST_JOIN, ANCHORS_SPLIT) is tagged (c), APPLIED and reported to Stan, naming the earlier ruling it supersedes (release train §2: "The pin ships anyway"; m149: a conflict "goes back to Stan to confirm or reverse" - reversing is one edit back in his folder); seam_sim's asserts on pinned lines read final-pins only, so they are unaffected.

## 3. The sync (one new script, sync_v6, M1, B5)

`sync_v6 [--apply]` diffs each verse of the folder against the folder's OWN BASE (the v5 commit in its base record) - never the current v5 (N1). If HEAD's v5 differs from that base (a release landed), the sync REFUSES and says: run `--refresh` first. So a release's moved breaks can never be read as Stan's ops. HEAD must be clean (scripts and v5).

1. **Word guard:** `_words(folder verse) == _words(v5 verse)`, else the verse is refused and reported. A token that moves across a verse boundary is reported as a cross-verse move request, not merged.
2. **Each OPERATION is tagged on its own (M1):**
   - **(a) engine-agrees.** The break state equals what publish would SHIP at HEAD: one dry publish per sync, cached by HEAD commit, no SEAM_ env, holds and pins applied, m149 off (B5, N10). The op is still stored, as `dormant` (N3).
   - **(c) conflict.** For a SPLIT: the engine's score at that seam carries a `[ruling …]` / `[grammar …]` bar, or the engine sees NO seam there at all (N9 - the risky case). For a JOIN: the break it removes is a required one (a seam the engine scores as a bar to joining, or a published break of a Stan line). Reason and FW id quoted from framework.md. Plus any op on a Stan-line verse (N7).
   - **(b) class.** Matched against a small machine-readable {class: [verse]} map that atu-method keeps (M1: the ledger itself is prose).
   - **untagged.** Anything else - listed, and sent to atu-method in the packet (N9), not to Stan.
   - Every tag SHIPS (m149, train §2). (c) items are also reported to Stan to confirm or reverse; atu-method writes the §2.1 walkthrough for each (c) and untagged edit from the packet (N11, accepted 251f055); (a) needs none; (b) is checked at its class gate.
3. **`--apply`** writes the layer file, a log line per operation to a tracked edit log (the source for the release train's JSONL check, M2), and a packet (§5). It never writes v5, books or final-pins.

## 4. Refresh after a release

Pending (unsynced) folder edits are derived against the OLD base first - never against the new v5 - so a release's moved breaks cannot enter as Stan's ops (N1 holds through refresh).

`sync_v6 --refresh` takes a snapshot first.

- For each verse it rebuilds the folder text as the NEW v5 plus Stan's stored operations: unsynced folder edits are first saved as pending operations, then re-applied.
- An operation that no longer applies is reported.
- No whole-verse three-way merge is needed, because operations are positional on the word stream.

## 5. Release train §2 (M2, M3)

Each `--apply` writes a review packet under `bom-reader-private/reviews/stan-v6/` in the switch-packet format:

- `### oral <verse> [m149: a|b|c|untagged]`, `v5 (published):`, `on-build:` with the operations applied, and the before lines.
- `packet_release_check` runs against it at release, and packet_release_check itself applies the layer to the packet's on-build lines before comparing (N8, enforced once there rather than in every packet generator).
- atu-method keeps the record; the per-pin walkthrough moves to atu-method from the packet and the edit log - a transfer from release train l.17 that atu-method records (N11).
- The 3-in-flight cap counts an m149 batch as one item.
- `stan_lines` for an m149 verse means the word spans its operations touch (M3), so the m148 lister must read the spans. No lister exists yet: a script listing each non-Stan engine difference per pinned or m149 verse is part of this build.

## 5b. Housekeeping (N12)

- `.gitignore`: `6-stan-edits/` (checked with `git check-ignore`).
- Refresh writes each file atomically (temp file + rename), re-reading the target just before the rename and retrying if it changed, so an edit Stan saves mid-refresh is never clobbered.
- A repo rule (CLAUDE.md, with Stan's OK) that only `sync_v6 --refresh` writes in the folder.

## 6. Progress measure (minor)

- `# read to c:v` per book, stripped before comparison and stored in the folder's base record.
- It only moves forward, and is raised to at least the last edited verse.
- The report gives edits per verses read, per tag.

## Calibration (dry run before telling Stan)

**Must REFUSE:** each planted B1 word change and a cross-verse move. **Must SHIP and REPORT:** an op on a Stan-line verse and a split the engine bars - applied, tagged (c), reported with the superseded ruling.

**Must KEEP:**
- an open-and-save in CRLF gives 0 edits;
- a refresh keeps a shipped operation;
- a stale-base operation doesn't undo a gated release;
- an operation on a pinned verse with `stan_lines` is reported, not applied.

**Must TAG:**
- (a) a join the shipped build already has (not Moroni 10:8, which is ud-fold held: use an unheld verse);
- (b) a FRAME_JOIN-held verse in the class map;
- (c) a split the engine bars with a cited FW id.

**Must DROP:** a reverted operation.

**v3 additions:** must REFUSE a sync after a release without refresh (N1); a held verse with an op ships held lines + op, an unheld one engine lines + op (N2); a satisfied op stays dormant and re-applies when a build loses the break (N3); every v5 break at a dash round-trips through the slot index, and an op at 'Jews-- / even' lands on that slot (N4); an op whose fingerprint no longer matches is orphaned, not applied (N5); >5 drops refuse without `--confirm-drop` (N6).
