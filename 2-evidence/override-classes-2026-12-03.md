# The overrides that differ from the engine, by engine decision (2026-12-03)

Each break where the shipped layout (override as starting layout, then seam_sim) and the engine alone differ is classed by seam_sim's own decision there. *coarser*: the override breaks and the engine does not; *finer*: the engine breaks and the override does not. Skousen (settled file, 20a597f) sides with the override or the engine at each break. Samples: override and engine lines; Skousen's lines stay local.

**Not classified (1): the engine-alone words differ from the override's** (the generator garbles the verse without its override, so break offsets cannot be compared): jacob 3:3.

**Correction (2026-12-03, after the wiki's sort).** Jacob 3:3 is no longer classified. Without its override the generator garbles the verse ("But, But, wo, wo,"), so the engine-alone words differ from the override's and break offsets cannot be compared (`override_classes.py` now skips and lists such verses). Its 11 breaks were invalid. The tables below are recomputed: **459 differing breaks** (was 470). Batch with Skousen siding with the engine is **135** (a13 drops; was 136); batch with Skousen siding with the override is **286** (was 296). Main classes: S-a 99 (Skousen 67 / 32), generator break kept 59 (41 / 18), no seam opened 35 (29 / 6). Where the prose below still gives the first run's numbers, the tables govern.

**Scope.** 287 overrides differ from the engine alone: 470 differing breaks in 64 classes. The engine alone is the generator without overrides, then seam_sim at default switches, measured before the 138 redundant overrides were dropped (identical for these verses). Until a class is ruled, its overrides stay as they are (m41). Where Skousen sides with the override, the engine probably lacks a rule; that is evidence, not grounding (w73).

**The classes that carry most of it:**
- **taken: S-a** (100 breaks, 90 verses). The engine breaks at a clause seam where the override joins. Skousen sides with the override 68 / 32: the engine may over-split clause seams there.
- **taken: no seam, a generator break kept** (62 / 54). The engine keeps a break the generator made where seam_sim opens no seam (class 2, generator breaks unchecked). Skousen sides with the override 44 / 18.
- **no seam opened** (40 / 34). The override breaks where the engine has no licensed seam. Skousen sides with the override 33 / 7: seam types the engine lacks.
- **taken: S-a at a join-default site** (37 / 35). Positive signs released the join. Skousen sides with the **engine** 26 / 11.
- **barred: a side under 3 words** (30 / 27). The 3-word floor refuses an override break (inventory C1). Skousen sides with the override 20 / 10.
- **held: join-default, reason / purpose** (28 / 26). a21 joins where the override breaks. Skousen sides with the override 26 / 2, which supports m119's lift for reason clauses.
- **barred, speech frame / complement** (15 + 10). The bars SEAM_QUOTE narrows.

These are rule questions, one per class. They go into the w65 basis list.

**Provenance (added 2026-12-03, atu-method).** `override_provenance.py` walks every commit to both homes of the
override layer (first the overrides file in the retired v2-adjudicated folder, then `data/text-files/v4-editorial/overrides.json`) and records, per override, the
commit that introduced it and the commit that set its current lines (words and break positions; a spacing fix does
not count). The setting commit's whole message decides:
- **gold**: a Stan-gold deploy (084fa18, e8ce4ad). a43 retired that gold, so these count as evidence, like batch (atu-method's ruling).
- **stan (hand-set)**: a "Stan adjustments" deploy, or a sentence naming Stan and the verse. These are his deliberate lines; they wait on m121.
- **stan-rule**: lines a ratified Stan ruling produced by class (a53). These are the rule's output.
- **batch**: every other layout (agent adjudication, sprays, pilots, book audits).

Calibrated: Jacob 3:5 was introduced by batch a73b5fe and last set by 13ef17e (a53 class 3). Alma 32:28 was introduced by
Stan-gold e8ce4ad and then reset by a Rule-5 merge (3cede43). Alma 12:15 is Stan's hand edit. 6ce127c, which names
Stan's verses only to exclude them, is not his mark.

Of the 288 overrides: 250 batch-set, 14 gold-set, 10 hand-set, 14 stan-rule-set. Mosiah 2:14 is batch (the Mosiah
book audit, 23e9b01), not Stan's.

Of the 470 differing breaks, with gold-set counted as batch:

| set by | Skousen with engine | Skousen with override |
|---|---|---|
| batch | 135 (a13 drops) | 286 (evidence against the rule, a13 branch 1) |
| hand-set | 2 | 13 |
| stan-rule | 10 | 13 |

The drop / evidence split is per break; a verse with breaks on both sides appears in both. Nothing is dropped yet. The
drops go out as one commit after the w65 basis list, each with a zero-regression receipt.

| class | verses | breaks | engine coarser | engine finer | Skousen: override | engine | n/a |
|---|---|---|---|---|---|---|---|
| taken: S-a | 89 | 99 | 0 | 99 | 67 | 32 | 0 |
| taken: no seam (a generator break kept) | 53 | 59 | 0 | 59 | 41 | 18 | 0 |
| taken: S-a; JD_SITE | 35 | 37 | 0 | 37 | 11 | 26 | 0 |
| no seam opened | 33 | 35 | 35 | 0 | 29 | 6 | 0 |
| barred: a side under 3 words | 27 | 30 | 30 | 0 | 20 | 10 | 0 |
| held: join-default: reason / purpose | 26 | 28 | 28 | 0 | 26 | 2 | 0 |
| taken: S-b | 17 | 18 | 0 | 18 | 10 | 8 | 0 |
| barred: [grammar] a speech frame is cut from what it says | 15 | 15 | 15 | 0 | 11 | 4 | 0 |
| barred: [grammar] a complement is cut from what requires it | 9 | 10 | 10 | 0 | 8 | 2 | 0 |
| taken: S-b; [ours] series of three or more | 7 | 9 | 0 | 9 | 7 | 2 | 0 |
| taken: S-b; member with its own dependent | 7 | 7 | 0 | 7 | 5 | 2 | 0 |
| barred: [grammar] a that relative defines its noun | 5 | 7 | 7 | 0 | 7 | 0 | 0 |
| taken: S-a/S-d | 6 | 6 | 0 | 6 | 3 | 3 | 0 |
| below threshold: S-h without a motivation | 6 | 6 | 6 | 0 | 3 | 3 | 0 |
| barred: [undecided] a participle may define its noun or describe it - the words cannot tell | 5 | 5 | 5 | 0 | 4 | 1 | 0 |
| taken: S-h | 5 | 5 | 0 | 5 | 4 | 1 | 0 |
| taken: S-a/S-c | 4 | 4 | 0 | 4 | 4 | 0 | 0 |
| below threshold: S-b without a motivation | 4 | 4 | 4 | 0 | 4 | 0 | 0 |
| barred: [undecided] a relative may define its noun or describe it - the words cannot tell | 4 | 4 | 4 | 0 | 1 | 3 | 0 |
| taken: S-a/S-b; [ours] series of three or more | 3 | 4 | 0 | 4 | 2 | 2 | 0 |
| below threshold: [tendency m84] a list member without a phrase of its own | 4 | 4 | 4 | 0 | 1 | 3 | 0 |
| below threshold: [ours m37 | 3 | 3 | 3 | 0 | 2 | 1 | 0 |
| barred: [grammar] a naming verb is cut from the name | 3 | 3 | 3 | 0 | 3 | 0 | 0 |
| taken: S-a/S-b | 3 | 3 | 0 | 3 | 2 | 1 | 0 |
| below threshold: S-a without a motivation | 3 | 3 | 3 | 0 | 2 | 1 | 0 |
| below threshold: S-d without a motivation | 3 | 3 | 3 | 0 | 2 | 1 | 0 |
| below threshold: [ours w48] all or none: a member cannot stand as a line | 3 | 3 | 3 | 0 | 3 | 0 | 0 |
| taken: S-f | 2 | 2 | 0 | 2 | 2 | 0 | 0 |
| taken: S-d | 2 | 2 | 0 | 2 | 0 | 2 | 0 |
| below threshold: S-a/S-d without a motivation | 2 | 2 | 2 | 0 | 2 | 0 | 0 |
| barred: [undecided] a when / where relative may define or describe its noun | 2 | 2 | 2 | 0 | 2 | 0 | 0 |
| below threshold: S-f without a motivation | 2 | 2 | 2 | 0 | 1 | 1 | 0 |
| below threshold: S-c without a motivation | 2 | 2 | 2 | 0 | 0 | 2 | 0 |
| taken: S-a; marker | 2 | 2 | 0 | 2 | 0 | 2 | 0 |
| barred: [undecided] a postmodifier on the last member may be shared by the first | 2 | 2 | 2 | 0 | 2 | 0 | 0 |
| taken: S-a/S-b; member with its own dependent | 1 | 1 | 0 | 1 | 1 | 0 | 0 |
| taken: S-b/S-f; new participant | 1 | 1 | 0 | 1 | 1 | 0 | 0 |
| taken: S-b/S-d; [ours] series of three or more | 1 | 1 | 0 | 1 | 1 | 0 | 0 |
| taken: S-f; interruption | 1 | 1 | 0 | 1 | 1 | 0 | 0 |
| barred: [ruling] a coordinator is cut from its member by an aside | 1 | 1 | 1 | 0 | 1 | 0 | 0 |
| barred: [grammar] an adjective is cut from its complement | 1 | 1 | 1 | 0 | 1 | 0 | 0 |
| taken: S-a/S-d; new referent | 1 | 1 | 0 | 1 | 1 | 0 | 0 |
| taken: S-a/S-f | 1 | 1 | 0 | 1 | 1 | 0 | 0 |
| taken: S-a/S-c; interruption | 1 | 1 | 0 | 1 | 1 | 0 | 0 |
| barred: [ours] a head led by that / those / such is defined by its clause | 1 | 1 | 1 | 0 | 1 | 0 | 0 |
| taken: S-d; repeated opener | 1 | 1 | 0 | 1 | 1 | 0 | 0 |
| taken: S-a; [tendency a67] shared subject, own complement | 1 | 1 | 0 | 1 | 0 | 1 | 0 |
| barred: [ours m40] inside a subject whose verb is still to come | 1 | 1 | 1 | 0 | 1 | 0 | 0 |
| below threshold: S-c/S-h without a motivation | 1 | 1 | 1 | 0 | 0 | 1 | 0 |
| taken: S-a; repeated opener | 1 | 1 | 0 | 1 | 1 | 0 | 0 |
| barred: [grammar] a subordinate clause is cut after its subject | 1 | 1 | 1 | 0 | 1 | 0 | 0 |
| barred: [grammar] an obligatory prepositional complement is cut from its verb | 1 | 1 | 1 | 0 | 1 | 0 | 0 |
| taken: S-a/S-b; fronted time frame | 1 | 1 | 0 | 1 | 0 | 1 | 0 |
| barred: [grammar] a bare verb is cut from the auxiliary it shares | 1 | 1 | 1 | 0 | 0 | 1 | 0 |
| taken: S-b/S-d | 1 | 1 | 0 | 1 | 0 | 1 | 0 |
| taken: S-a/S-d; JD_SITE | 1 | 1 | 0 | 1 | 1 | 0 | 0 |
| taken: S-c | 1 | 1 | 0 | 1 | 0 | 1 | 0 |
| barred: [grammar] a verb is cut from the complement it takes after its object | 1 | 1 | 1 | 0 | 0 | 1 | 0 |
| taken: S-c; interruption | 1 | 1 | 0 | 1 | 1 | 0 | 0 |
| taken: S-b; JD_SITE | 1 | 1 | 0 | 1 | 0 | 1 | 0 |
| taken: S-h; repeated opener | 1 | 1 | 0 | 1 | 1 | 0 | 0 |
| taken: S-a; new participant | 1 | 1 | 0 | 1 | 1 | 0 | 0 |
| taken: S-a/S-b/S-d | 1 | 1 | 0 | 1 | 1 | 0 | 0 |
| barred: [undecided] a participle clause after its verb: complement, postmodifier or free | 1 | 1 | 1 | 0 | 1 | 0 | 0 |

## Provenance by class

Who set each override's current lines (override_provenance.py, every commit to both homes of the layer). Breaks, by provenance and by Skousen's side. Under atu-method's reading of a13 (2026-12-03): **batch, Skousen with the engine** = drop; **batch, Skousen with the override** = keep as evidence against the rule (a13 branch 1, to the w65 basis list); **stan** = a question for Stan (m121-style); **stan-rule** = lines a ratified Stan ruling produced by class.

| class | breaks | stan | stan-rule | batch | batch, Skousen with engine (drop) | batch, Skousen with override (evidence) | stan: Skousen override / engine |
|---|---|---|---|---|---|---|---|
| taken: S-a | 99 | 2 | 7 | 90 | 30 | 60 | 2 / 0 |
| taken: no seam (a generator break kept) | 59 | 1 | 7 | 51 | 15 | 36 | 0 / 1 |
| taken: S-a; JD_SITE | 37 | 1 | 0 | 36 | 26 | 10 | 1 / 0 |
| no seam opened | 35 | 3 | 1 | 31 | 5 | 26 | 2 / 1 |
| barred: a side under 3 words | 30 | 1 | 1 | 28 | 10 | 18 | 1 / 0 |
| held: join-default: reason / purpose | 28 | 1 | 1 | 26 | 2 | 24 | 1 / 0 |
| taken: S-b | 18 | 1 | 1 | 16 | 7 | 9 | 1 / 0 |
| barred: [grammar] a speech frame is cut from what it says | 15 | 1 | 0 | 14 | 4 | 10 | 1 / 0 |
| barred: [grammar] a complement is cut from what requires it | 10 | 1 | 0 | 9 | 2 | 7 | 1 / 0 |
| taken: S-b; [ours] series of three or more | 9 | 0 | 1 | 8 | 1 | 7 | 0 / 0 |
| taken: S-b; member with its own dependent | 7 | 0 | 1 | 6 | 1 | 5 | 0 / 0 |
| barred: [grammar] a that relative defines its noun | 7 | 0 | 0 | 7 | 0 | 7 | 0 / 0 |
| taken: S-a/S-d | 6 | 0 | 0 | 6 | 3 | 3 | 0 / 0 |
| below threshold: S-h without a motivation | 6 | 0 | 0 | 6 | 3 | 3 | 0 / 0 |
| barred: [undecided] a participle may define its noun or describe it - the words cannot tell | 5 | 1 | 0 | 4 | 1 | 3 | 1 / 0 |
| taken: S-h | 5 | 0 | 0 | 5 | 1 | 4 | 0 / 0 |
| taken: S-a/S-c | 4 | 0 | 0 | 4 | 0 | 4 | 0 / 0 |
| below threshold: S-b without a motivation | 4 | 0 | 0 | 4 | 0 | 4 | 0 / 0 |
| barred: [undecided] a relative may define its noun or describe it - the words cannot tell | 4 | 0 | 1 | 3 | 2 | 1 | 0 / 0 |
| taken: S-a/S-b; [ours] series of three or more | 4 | 0 | 0 | 4 | 2 | 2 | 0 / 0 |
| below threshold: [tendency m84] a list member without a phrase of its own | 4 | 0 | 1 | 3 | 2 | 1 | 0 / 0 |
| below threshold: [ours m37 | 3 | 0 | 0 | 3 | 1 | 2 | 0 / 0 |
| barred: [grammar] a naming verb is cut from the name | 3 | 0 | 0 | 3 | 0 | 3 | 0 / 0 |
| taken: S-a/S-b | 3 | 0 | 0 | 3 | 1 | 2 | 0 / 0 |
| below threshold: S-a without a motivation | 3 | 0 | 0 | 3 | 1 | 2 | 0 / 0 |
| below threshold: S-d without a motivation | 3 | 0 | 0 | 3 | 1 | 2 | 0 / 0 |
| below threshold: [ours w48] all or none: a member cannot stand as a line | 3 | 0 | 0 | 3 | 0 | 3 | 0 / 0 |
| taken: S-f | 2 | 0 | 0 | 2 | 0 | 2 | 0 / 0 |
| taken: S-d | 2 | 0 | 0 | 2 | 2 | 0 | 0 / 0 |
| below threshold: S-a/S-d without a motivation | 2 | 0 | 0 | 2 | 0 | 2 | 0 / 0 |
| barred: [undecided] a when / where relative may define or describe its noun | 2 | 0 | 0 | 2 | 0 | 2 | 0 / 0 |
| below threshold: S-f without a motivation | 2 | 0 | 0 | 2 | 1 | 1 | 0 / 0 |
| below threshold: S-c without a motivation | 2 | 0 | 0 | 2 | 2 | 0 | 0 / 0 |
| taken: S-a; marker | 2 | 0 | 0 | 2 | 2 | 0 | 0 / 0 |
| barred: [undecided] a postmodifier on the last member may be shared by the first | 2 | 0 | 0 | 2 | 0 | 2 | 0 / 0 |
| taken: S-a/S-b; member with its own dependent | 1 | 0 | 0 | 1 | 0 | 1 | 0 / 0 |
| taken: S-b/S-f; new participant | 1 | 0 | 0 | 1 | 0 | 1 | 0 / 0 |
| taken: S-b/S-d; [ours] series of three or more | 1 | 0 | 0 | 1 | 0 | 1 | 0 / 0 |
| taken: S-f; interruption | 1 | 0 | 0 | 1 | 0 | 1 | 0 / 0 |
| barred: [ruling] a coordinator is cut from its member by an aside | 1 | 0 | 0 | 1 | 0 | 1 | 0 / 0 |
| barred: [grammar] an adjective is cut from its complement | 1 | 0 | 0 | 1 | 0 | 1 | 0 / 0 |
| taken: S-a/S-d; new referent | 1 | 0 | 0 | 1 | 0 | 1 | 0 / 0 |
| taken: S-a/S-f | 1 | 0 | 0 | 1 | 0 | 1 | 0 / 0 |
| taken: S-a/S-c; interruption | 1 | 0 | 0 | 1 | 0 | 1 | 0 / 0 |
| barred: [ours] a head led by that / those / such is defined by its clause | 1 | 1 | 0 | 0 | 0 | 0 | 1 / 0 |
| taken: S-d; repeated opener | 1 | 0 | 0 | 1 | 0 | 1 | 0 / 0 |
| taken: S-a; [tendency a67] shared subject, own complement | 1 | 0 | 0 | 1 | 1 | 0 | 0 / 0 |
| barred: [ours m40] inside a subject whose verb is still to come | 1 | 1 | 0 | 0 | 0 | 0 | 1 / 0 |
| below threshold: S-c/S-h without a motivation | 1 | 0 | 0 | 1 | 1 | 0 | 0 / 0 |
| taken: S-a; repeated opener | 1 | 0 | 0 | 1 | 0 | 1 | 0 / 0 |
| barred: [grammar] a subordinate clause is cut after its subject | 1 | 0 | 0 | 1 | 0 | 1 | 0 / 0 |
| barred: [grammar] an obligatory prepositional complement is cut from its verb | 1 | 0 | 0 | 1 | 0 | 1 | 0 / 0 |
| taken: S-a/S-b; fronted time frame | 1 | 0 | 1 | 0 | 0 | 0 | 0 / 0 |
| barred: [grammar] a bare verb is cut from the auxiliary it shares | 1 | 0 | 0 | 1 | 1 | 0 | 0 / 0 |
| taken: S-b/S-d | 1 | 0 | 0 | 1 | 1 | 0 | 0 / 0 |
| taken: S-a/S-d; JD_SITE | 1 | 0 | 0 | 1 | 0 | 1 | 0 / 0 |
| taken: S-c | 1 | 0 | 0 | 1 | 1 | 0 | 0 / 0 |
| barred: [grammar] a verb is cut from the complement it takes after its object | 1 | 0 | 0 | 1 | 1 | 0 | 0 / 0 |
| taken: S-c; interruption | 1 | 0 | 0 | 1 | 0 | 1 | 0 / 0 |
| taken: S-b; JD_SITE | 1 | 0 | 0 | 1 | 1 | 0 | 0 / 0 |
| taken: S-h; repeated opener | 1 | 0 | 0 | 1 | 0 | 1 | 0 / 0 |
| taken: S-a; new participant | 1 | 0 | 0 | 1 | 0 | 1 | 0 / 0 |
| taken: S-a/S-b/S-d | 1 | 0 | 0 | 1 | 0 | 1 | 0 / 0 |
| barred: [undecided] a participle clause after its verb: complement, postmodifier or free | 1 | 0 | 0 | 1 | 0 | 1 | 0 / 0 |

**All classes:** batch, Skousen with engine: 135; batch, Skousen with override: 286; stan, Skousen with engine: 2; stan, Skousen with override: 13; stan-rule, Skousen with engine: 10; stan-rule, Skousen with override: 13

**Gold-set columns:** gold-set breaks (a43) are counted inside the batch columns above: 25 breaks.

## The Stan-set and gold-set verses

atu-method's ruling (2026-12-03): **gold-set** (a Stan-gold deploy, retired by a43) = evidence, like batch; no question to Stan. **hand-set** (a commit naming Stan and the verse) = his deliberate lines; m121 covers only Stan's earlier JOINS of a reason clause against m119's split; a hand-set SPLIT of a finite reason clause the engine holds under a21 agrees with m119 (the engine joins only while SEAM_M119 is off; Mosiah 18:8 checked engine-alone: with SEAM_M119=1 it splits before '(for thus were they called)'). Every other hand-set break is evidence against the rule that decides it, on the w65 basis list (atu-method, corrected 2026-12-03). No hand-set override waits on m121. The overrides stay as they are until the wiki grades the rules.

| verse | setting commit | differing breaks: engine class, Skousen's side, engine finer / coarser - **label** |
|---|---|---|
| 1nephi 13:34 | 084fa18 | barred: a side under 3 words, Skousen with override, coarser - **gold-set (a43): evidence**; taken: S-a, Skousen with override, finer - **gold-set (a43): evidence**; taken: no seam (a generator break kept), Skousen with engine, finer - **gold-set (a43): evidence**; barred: a side under 3 words, Skousen with engine, coarser - **gold-set (a43): evidence** |
| 2nephi 1:5 | 084fa18 | taken: S-a, Skousen with override, finer - **gold-set (a43): evidence** |
| 2nephi 23:3 | 084fa18 | barred: [grammar] a speech frame is cut from what it says, Skousen with override, coarser - **gold-set (a43): evidence** |
| 3nephi 17:18 | 084fa18 | taken: S-a, Skousen with override, finer - **gold-set (a43): evidence**; barred: a side under 3 words, Skousen with override, coarser - **gold-set (a43): evidence** |
| 3nephi 18:18 | 084fa18 | taken: S-a; JD_SITE, Skousen with override, finer - **gold-set (a43): evidence**; below threshold: S-h without a motivation, Skousen with override, coarser - **gold-set (a43): evidence** |
| alma 12:15 | 365fd33 | taken: S-a, Skousen with override, finer - **hand-set + Skousen: evidence against <taken: S-a> (basis list)**; no seam opened, Skousen with override, coarser - **hand-set + Skousen: evidence against <no seam opened> (basis list)** |
| alma 12:17 | 7041a6d | barred: [ours m40] inside a subject whose verb is still to come, Skousen with override, coarser - **hand-set + Skousen: evidence against <barred: [ours m40] inside a subject whose verb is still to come> (basis list)** |
| alma 12:21 | 7041a6d | taken: S-a, Skousen with override, finer - **hand-set + Skousen: evidence against <taken: S-a> (basis list)**; no seam opened, Skousen with engine, coarser - **hand-set against <no seam opened>, Skousen with the engine (basis list)** |
| alma 32:12 | e8ce4ad | taken: S-a; JD_SITE, Skousen with engine, finer - **gold-set (a43): evidence**; barred: [grammar] an adjective is cut from its complement, Skousen with override, coarser - **gold-set (a43): evidence**; below threshold: S-h without a motivation, Skousen with engine, coarser - **gold-set (a43): evidence** |
| alma 32:13 | e8ce4ad | taken: S-a/S-d; new referent, Skousen with override, finer - **gold-set (a43): evidence**; no seam opened, Skousen with override, coarser - **gold-set (a43): evidence**; taken: S-a/S-d, Skousen with override, finer - **gold-set (a43): evidence**; barred: a side under 3 words, Skousen with override, coarser - **gold-set (a43): evidence** |
| alma 32:16 | e8ce4ad | barred: [grammar] a speech frame is cut from what it says, Skousen with override, coarser - **gold-set (a43): evidence** |
| alma 32:17 | eac497b | barred: [grammar] a speech frame is cut from what it says, Skousen with override, coarser - **hand-set + Skousen: evidence against <barred: [grammar] a speech frame is cut from what it says> (basis list)**; barred: [grammar] a complement is cut from what requires it, Skousen with override, coarser - **hand-set + Skousen: evidence against <barred: [grammar] a complement is cut from what requires it> (basis list)** |
| alma 32:21 | e8ce4ad | below threshold: S-a/S-d without a motivation, Skousen with override, coarser - **gold-set (a43): evidence** |
| alma 32:24 | b576a87 | taken: S-a; JD_SITE, Skousen with override, finer - **hand-set + Skousen: evidence against <taken: S-a; JD_SITE> (basis list)** |
| alma 32:26 | e8ce4ad | taken: S-a, Skousen with engine, finer - **gold-set (a43): evidence** |
| alma 32:41 | e8ce4ad | barred: [undecided] a participle may define its noun or describe it - the words cannot tell, Skousen with override, coarser - **gold-set (a43): evidence**; no seam opened, Skousen with override, coarser - **gold-set (a43): evidence** |
| alma 37:10 | 8e74ab7 | taken: S-b, Skousen with override, finer - **hand-set + Skousen: evidence against <taken: S-b> (basis list)**; barred: a side under 3 words, Skousen with override, coarser - **hand-set + Skousen: evidence against <barred: a side under 3 words> (basis list)** |
| alma 37:14 | 8e74ab7 | barred: [ours] a head led by that / those / such is defined by its clause, Skousen with override, coarser - **hand-set + Skousen: evidence against <barred: [ours] a head led by that / those / such is defined by its clause> (basis list)** |
| alma 7:11 | 084fa18 | taken: S-a, Skousen with override, finer - **gold-set (a43): evidence** |
| jacob 5:43 | 084fa18 | taken: S-a, Skousen with engine, finer - **gold-set (a43): evidence** |
| moroni 7:35 | 084fa18 | taken: S-a, Skousen with engine, finer - **gold-set (a43): evidence** |
| mosiah 18:8 | 2862b0e | held: join-default: reason / purpose, Skousen with override, coarser - **agrees with m119 (Stan split a 'for' reason clause; engine joins only while SEAM_M119 is off)**; no seam opened, Skousen with override, coarser - **hand-set + Skousen: evidence against <no seam opened> (basis list)**; taken: no seam (a generator break kept), Skousen with engine, finer - **hand-set against <taken: no seam (a generator break kept)>, Skousen with the engine (basis list)** |
| mosiah 27:35 | ae56391 | barred: [undecided] a participle may define its noun or describe it - the words cannot tell, Skousen with override, coarser - **hand-set + Skousen: evidence against <barred: [undecided] a participle may define its noun or describe it - the words cannot tell> (basis list)** |

## Samples (3 per class)

### taken: S-a

**1nephi 5:8**

override (shipped):
    And she spake, saying:
    Now I know of a surety that the Lord hath commanded my husband to flee into the wilderness;
    yea, and I also know of a surety that the Lord hath protected my sons,
    and delivered them out of the hands of Laban,
    and given them power
    whereby they could accomplish the thing which the Lord hath commanded them.
    And after this manner of language did she speak.

engine alone:
    And she spake, saying:
    Now I know of a surety that the Lord hath commanded my husband to flee into the wilderness;
    yea, and I also know of a surety
    that the Lord hath protected my sons,
    and delivered them out of the hands of Laban,
    and given them power
    whereby they could accomplish the thing which the Lord hath commanded them.
    And after this manner of language did she speak.

**1nephi 13:34**

override (shipped):
    And it came to pass that the angel of the Lord spake unto me, saying:
    Behold, saith the Lamb of God,
    after I have visited the remnant of the house of Israel
    --and this remnant of whom I speak is the seed of thy father--
    wherefore, after I have visited them in judgment,
    and smitten them by the hand of the Gentiles,
    and after the Gentiles do stumble exceedingly,
    because of the most plain and precious parts of the gospel of the Lamb which have been kept back
    by that abominable church, which is the mother of harlots,
    saith the Lamb
    --I will be merciful unto the Gentiles in that day, insomuch
    that I will bring forth unto them, in mine own power,
    much of my gospel, which shall be plain and precious,
    saith the Lamb.

engine alone:
    And it came to pass that the angel of the Lord spake unto me, saying:
    Behold, saith the Lamb of God,
    after I have visited the remnant of the house of Israel
    --and this remnant of whom I speak is the seed of thy father--wherefore,
    after I have visited them in judgment,
    and smitten them by the hand of the Gentiles,
    and after the Gentiles do stumble exceedingly,
    because of the most plain and precious parts of the gospel of the Lamb which have been kept back
    by that abominable church, which is the mother of harlots,
    saith the Lamb
    --I will be merciful unto the Gentiles in that day,
    insomuch that I will bring forth unto them, in mine own power,
    much of my gospel, which shall be plain and precious,
    saith the Lamb.

**1nephi 10:17**

override (shipped):
    And it came to pass after I, Nephi, having heard all the words of my father, concerning the things which he saw in a vision,
    and also the things which he spake by the power of the Holy Ghost,
    which power he received by faith on the Son of God
    --and the Son of God was the Messiah
    who should come--
    I, Nephi, was desirous also that I might see, and hear,
    and know of these things, by the power of the Holy Ghost, which is the gift of God unto all those who diligently seek him,
    as well in times of old as in the time that he should manifest himself unto the children of men.

engine alone:
    And it came to pass after I, Nephi, having heard all the words of my father, concerning the things which he saw in a vision,
    and also the things which he spake by the power of the Holy Ghost,
    which power he received by faith on the Son of God
    --and the Son of God was the Messiah
    who should come
    --I, Nephi, was desirous also
    that I might see, and hear,
    and know of these things, by the power of the Holy Ghost, which is the gift of God unto all those who diligently seek him,
    as well in times of old as in the time that he should manifest himself unto the children of men.

### taken: no seam (a generator break kept)

**1nephi 17:30**

override (shipped):
    And notwithstanding they being led, the Lord their God, their Redeemer, going before them, leading them by day
    and giving light unto them by night,
    and doing all things for them which were expedient for man to receive,
    they hardened their hearts
    and blinded their minds,
    and reviled against Moses and against the true and living God.

engine alone:
    And notwithstanding they being led,
    the
    Lord their God, their Redeemer, going before them, leading them by day
    and giving light unto them by night,
    and doing all things for them which were expedient for man to receive,
    they hardened their hearts
    and blinded their minds,
    and reviled against Moses and against the true and living God.

**1nephi 17:48**

override (shipped):
    And now it came to pass that when I had spoken these words
    they were angry with me, and were desirous to throw me into the depths of the sea;
    and as they came forth to lay their hands upon me
    I spake unto them, saying:
    In the name of the Almighty God, I command you that ye touch me not,
    for I am filled with the power of God, even unto the consuming of my flesh;
    and whoso shall lay his hands upon me
    shall wither even as a dried reed;
    and he shall be as naught before the power of God,
    for God shall smite him.

engine alone:
    And now it came to pass that when I had spoken these words
    they were angry with me, and were desirous to throw me into the depths of the sea;
    and as they came forth to lay their hands upon me
    I spake unto them, saying:
    In the name of the Almighty God, I command you that ye touch me not,
    for I am filled with the power of God,
    even unto the consuming of my flesh;
    and whoso shall lay his hands upon me
    shall wither even as a dried reed;
    and he shall be as naught before the power of God,
    for God shall smite him.

**1nephi 20:7**

override (shipped):
    They are created now,
    and not from the beginning,
    even before the day when thou heardest them not
    they were declared unto thee, lest thou shouldst say--
    Behold I knew them.

engine alone:
    They are created
    now, and not from the beginning,
    even before the day when thou heardest them not
    they were declared unto thee, lest thou shouldst say--Behold I knew them.

### taken: S-a; JD_SITE

**1nephi 17:10**

override (shipped):
    And it came to pass that the Lord told me whither I should go to find ore, that I might make tools.

engine alone:
    And it came to pass that the Lord told me
    whither I should go to find ore,
    that I might make tools.

**1nephi 17:55**

override (shipped):
    And now, they said:
    We know of a surety that the Lord is with thee,
    for we know that it is the power of the Lord that has shaken us.
    And they fell down before me, and were about to worship me,
    but I would not suffer them, saying:
    I am thy brother,
    yea, even thy younger brother;
    wherefore, worship the Lord thy God,
    and honor thy father and thy mother, that thy days may be long in the land which the Lord thy God shall give thee.

engine alone:
    And now, they said:
    We know of a surety that the Lord is with thee,
    for we know that it is the power of the Lord that has shaken us.
    And they fell down before me, and were about to worship me,
    but I would not suffer them, saying:
    I am thy brother,
    yea, even thy younger brother;
    wherefore, worship the Lord thy God,
    and honor thy father and thy mother,
    that thy days may be long in the land which the Lord thy God shall give thee.

**1nephi 17:11**

override (shipped):
    And it came to pass that I, Nephi,
    did make a bellows wherewith to blow the fire, of the skins of beasts;
    and after I had made a bellows, that I might have wherewith to blow the fire,
    I did smite two stones together that I might make fire.

engine alone:
    And it came to pass that I, Nephi,
    did make a bellows wherewith to blow the fire, of the skins of beasts;
    and after I had made a bellows,
    that I might have wherewith to blow the fire,
    I did smite two stones together
    that I might make fire.

### no seam opened

**1nephi 21:9**

override (shipped):
    That thou mayest say to the prisoners:
    Go forth;
    to them that sit in darkness:
    Show yourselves.
    They shall feed in the ways,
    and their pastures shall be in all high places.

engine alone:
    That thou mayest say to the prisoners:
    Go forth; to them that sit in darkness:
    Show yourselves.
    They shall feed in the ways,
    and their pastures shall be in all high places.

**1nephi 21:25**

override (shipped):
    But thus saith the Lord,
    even the captives of the mighty shall be taken away,
    and the prey of the terrible shall be delivered;
    for I will contend with him that contendeth with thee,
    and I will save thy children.

engine alone:
    But thus saith
    the Lord, even the captives of the mighty shall be taken away,
    and the prey of the terrible shall be delivered;
    for I will contend with him that contendeth with thee,
    and I will save thy children.

**1nephi 3:15**

override (shipped):
    But behold I said unto them
    that: As the Lord liveth, and as we live,
    we will not go down unto our father in the wilderness
    until we have accomplished the thing which the Lord hath commanded us.

engine alone:
    But behold I said unto them that:
    As the Lord liveth,
    and as we live,
    we will not go down unto our father in the wilderness
    until we have accomplished the thing which the Lord hath commanded us.

### barred: a side under 3 words

**1nephi 20:7**

override (shipped):
    They are created now,
    and not from the beginning,
    even before the day when thou heardest them not
    they were declared unto thee, lest thou shouldst say--
    Behold I knew them.

engine alone:
    They are created
    now, and not from the beginning,
    even before the day when thou heardest them not
    they were declared unto thee, lest thou shouldst say--Behold I knew them.

**1nephi 13:34**

override (shipped):
    And it came to pass that the angel of the Lord spake unto me, saying:
    Behold, saith the Lamb of God,
    after I have visited the remnant of the house of Israel
    --and this remnant of whom I speak is the seed of thy father--
    wherefore, after I have visited them in judgment,
    and smitten them by the hand of the Gentiles,
    and after the Gentiles do stumble exceedingly,
    because of the most plain and precious parts of the gospel of the Lamb which have been kept back
    by that abominable church, which is the mother of harlots,
    saith the Lamb
    --I will be merciful unto the Gentiles in that day, insomuch
    that I will bring forth unto them, in mine own power,
    much of my gospel, which shall be plain and precious,
    saith the Lamb.

engine alone:
    And it came to pass that the angel of the Lord spake unto me, saying:
    Behold, saith the Lamb of God,
    after I have visited the remnant of the house of Israel
    --and this remnant of whom I speak is the seed of thy father--wherefore,
    after I have visited them in judgment,
    and smitten them by the hand of the Gentiles,
    and after the Gentiles do stumble exceedingly,
    because of the most plain and precious parts of the gospel of the Lamb which have been kept back
    by that abominable church, which is the mother of harlots,
    saith the Lamb
    --I will be merciful unto the Gentiles in that day,
    insomuch that I will bring forth unto them, in mine own power,
    much of my gospel, which shall be plain and precious,
    saith the Lamb.

**1nephi 8:14**

override (shipped):
    And I looked to behold from whence it came;
    and I saw the head thereof a little way off;
    and at the head thereof I beheld your mother
    Sariah, and Sam, and Nephi;
    and they stood
    as if they knew not whither they should go.

engine alone:
    And I looked to behold from whence
    it came; and I saw the head thereof a little way off;
    and at the head thereof I beheld your mother
    Sariah, and Sam, and Nephi;
    and they stood
    as if they knew not whither
    they should go.

### held: join-default: reason / purpose

**1nephi 12:9**

override (shipped):
    And he said unto me:
    Thou rememberest the twelve apostles of the Lamb?
    Behold they are they who shall judge the twelve tribes of Israel;
    wherefore, the twelve ministers of thy seed shall be judged of them;
    for ye are of the house of Israel.

engine alone:
    And he said unto me:
    Thou rememberest the twelve apostles of the Lamb?
    Behold they are they who shall judge the twelve tribes of Israel;
    wherefore, the twelve ministers of thy seed shall be judged of them; for ye are of the house of Israel.

**1nephi 20:11**

override (shipped):
    For mine own sake,
    yea, for mine own sake will I do this,
    for I will not suffer my name to be polluted,
    and I will not give my glory unto another.

engine alone:
    For mine own sake,
    yea, for mine own sake will I do this, for I will not suffer my name to be polluted,
    and I will not give my glory unto another.

**jacob 5:49**

override (shipped):
    And it came to pass that the Lord of the vineyard said unto the servant:
    Let us go to and hew down the trees of the vineyard
    and cast them into the fire,
    that they shall not cumber the ground of my vineyard,
    for I have done all.
    What could I have done more for my vineyard?

engine alone:
    And it came to pass that the Lord of the vineyard said unto the servant:
    Let us go to and hew down the trees of the vineyard
    and cast them into the fire,
    that they shall not cumber the ground of my vineyard, for I have done all.
    What could I have done more for my vineyard?

### taken: S-b

**1nephi 3:15**

override (shipped):
    But behold I said unto them
    that: As the Lord liveth, and as we live,
    we will not go down unto our father in the wilderness
    until we have accomplished the thing which the Lord hath commanded us.

engine alone:
    But behold I said unto them that:
    As the Lord liveth,
    and as we live,
    we will not go down unto our father in the wilderness
    until we have accomplished the thing which the Lord hath commanded us.

**jacob 6:1**

override (shipped):
    And now, behold, my brethren,
    as I said unto you that I would prophesy,
    behold, this is my prophecy--that the things which this prophet Zenos spake, concerning the house of Israel, in the which he likened them unto a tame olive tree, must surely come to pass.

engine alone:
    And now, behold, my brethren,
    as I said unto you that I would prophesy,
    behold, this is my prophecy
    --that the things which this prophet Zenos spake, concerning the house of Israel, in the which he likened them unto a tame olive tree, must surely come to pass.

**jacob 7:14**

override (shipped):
    And I said unto him:
    What am I that I should tempt God to show unto thee a sign in the thing which thou knowest to be true?
    Yet thou wilt deny it, because thou art of the devil.
    Nevertheless, not my will be done; but if God shall smite thee, let that be a sign unto thee that he has power, both in heaven
    and in earth;
    and also, that Christ shall come.
    And thy will, O Lord, be done, and not mine.

engine alone:
    And I said unto him:
    What am I that I should tempt God to show unto thee a sign in the thing which thou knowest to be true?
    Yet thou wilt deny it, because thou art of the devil.
    Nevertheless, not my will be done;
    but if God shall smite thee, let that be a sign unto thee that he has power, both in heaven and in earth;
    and also, that Christ shall come.
    And thy will, O Lord, be done, and not mine.

### barred: [grammar] a speech frame is cut from what it says

**1nephi 20:7**

override (shipped):
    They are created now,
    and not from the beginning,
    even before the day when thou heardest them not
    they were declared unto thee, lest thou shouldst say--
    Behold I knew them.

engine alone:
    They are created
    now, and not from the beginning,
    even before the day when thou heardest them not
    they were declared unto thee, lest thou shouldst say--Behold I knew them.

**1nephi 22:15**

override (shipped):
    For behold, saith the prophet,
    the time cometh speedily that Satan shall have no more power over the hearts of the children of men;
    for the day soon cometh that all the proud and they who do wickedly shall be as stubble;
    and the day cometh that they must be burned.

engine alone:
    For behold, saith the prophet, the time cometh speedily that Satan shall have no more power over the hearts of the children of men;
    for the day soon cometh that all the proud and they who do wickedly shall be as stubble;
    and the day cometh that they must be burned.

**alma 5:50**

override (shipped):
    Yea, thus saith the Spirit:
    Repent, all ye ends of the earth, for the kingdom of heaven is soon at hand;
    yea, the Son of God cometh in his glory,
    in his might, majesty, power, and dominion.
    Yea, my beloved brethren, I say unto you, that the Spirit saith:
    Behold the glory of the King of all the earth;
    and also the King of heaven shall very soon shine forth among all the children of men.

engine alone:
    Yea, thus saith the Spirit: Repent,
    all ye ends of the earth,
    for the kingdom of heaven is soon at hand;
    yea, the Son of God cometh in his glory,
    in his might, majesty, power, and dominion.
    Yea, my beloved brethren, I say unto you, that the Spirit saith: Behold the glory of the King of all the earth;
    and also the King of heaven shall very soon shine forth among all the children of men.

### barred: [grammar] a complement is cut from what requires it

**alma 32:35**

override (shipped):
    O then, is not this real?
    I say unto you, Yea, because it is light;
    and whatsoever is light, is good, because it is discernible,
    therefore ye must know that it is good;
    and now behold, after ye have tasted this light
    is your knowledge perfect?

engine alone:
    O then, is not this real?
    I say unto you, Yea, because it is light;
    and whatsoever is light,
    is good, because it is discernible,
    therefore ye must know that it is good; and now behold, after ye have tasted this light is your knowledge perfect?

**alma 7:3**

override (shipped):
    And behold, I have come having great hopes and much desire that I should find that ye had humbled yourselves before God,
    and that ye had continued in the supplicating of his grace,
    that I should find that ye were blameless before him,
    that I should find that ye were not in the awful dilemma that our brethren were in at Zarahemla.

engine alone:
    And behold, I have come having great hopes and much desire that I should find that ye had humbled yourselves before God,
    and that ye had continued in the supplicating of his grace, that I should find that ye were blameless before him,
    that I should find that ye were not in the awful dilemma that our brethren were in at Zarahemla.

**alma 34:34**

override (shipped):
    Ye cannot say, when ye are brought to that awful crisis, that I will repent,
    that I will return to my God.
    Nay, ye cannot say this; for that same spirit which doth possess your bodies
    at the time that ye go out of this life, that same spirit will have power to possess your body in that eternal world.

engine alone:
    Ye cannot say, when ye are brought to that awful crisis, that I will repent, that I will return to my God. Nay,
    ye cannot say this; for that same spirit which doth possess your bodies
    at the time that ye go out of this life, that same spirit will have power to possess your body in that eternal world.

### taken: S-b; [ours] series of three or more

**1nephi 17:44**

override (shipped):
    Wherefore, the Lord commanded my father that he should depart into the wilderness;
    and the Jews also sought to take away his life;
    yea, and ye also have sought to take away his life;
    wherefore, ye are murderers in your hearts
    and ye are like unto them.

engine alone:
    Wherefore, the Lord commanded my father that he should depart into the wilderness;
    and the Jews also sought to take away his life;
    yea, and ye also have sought to take away his life;
    wherefore, ye are murderers in your hearts
    and ye are
    like unto them.

**jacob 3:5**

override (shipped):
    Behold, the Lamanites your brethren,
    whom ye hate because of their filthiness and the cursing which hath come upon their skins,
    are more righteous than you;
    for they have not forgotten the commandment of the Lord, which was given unto our father--that they should have save it were one wife,
    and concubines they should have none, and there should not be whoredoms committed among them.

engine alone:
    Behold, the Lamanites your brethren,
    whom ye hate because of their filthiness and the cursing which hath come upon their skins,
    are more righteous than you;
    for they have not forgotten the commandment of the Lord, which was given unto our father--
    that they should have save it
    were one wife, and concubines
    they should have none,
    and there should not be whoredoms committed among them.

**alma 1:30**

override (shipped):
    And thus, in their prosperous circumstances,
    they did not send away any who were naked, or that were hungry, or that were athirst, or that were sick,
    or that had not been nourished;
    and they did not set their hearts upon riches;
    therefore they were liberal to all, both old and young, both bond and free,
    both male and female, whether out of the church or in the church, having no respect to persons as to those who stood in need.

engine alone:
    And thus, in their prosperous circumstances, they did not send away any who were naked,
    or that were hungry,
    or that were athirst,
    or that were sick,
    or that had not been nourished;
    and they did not set their hearts upon riches;
    therefore they were liberal to all, both old and young, both bond and free,
    both male and female, whether out of the church or in the church, having no respect to persons as to those who stood in need.

### taken: S-b; member with its own dependent

**jacob 3:5**

override (shipped):
    Behold, the Lamanites your brethren,
    whom ye hate because of their filthiness and the cursing which hath come upon their skins,
    are more righteous than you;
    for they have not forgotten the commandment of the Lord, which was given unto our father--that they should have save it were one wife,
    and concubines they should have none, and there should not be whoredoms committed among them.

engine alone:
    Behold, the Lamanites your brethren,
    whom ye hate because of their filthiness and the cursing which hath come upon their skins,
    are more righteous than you;
    for they have not forgotten the commandment of the Lord, which was given unto our father--
    that they should have save it
    were one wife, and concubines
    they should have none,
    and there should not be whoredoms committed among them.

**alma 17:25**

override (shipped):
    But Ammon said unto him:
    Nay, but I will be thy servant.
    Therefore Ammon became a servant to king Lamoni.
    And it came to pass that he was set among other servants to watch the flocks of Lamoni, according to the custom of the Lamanites.

engine alone:
    But Ammon said unto him: Nay,
    but I will be thy servant.
    Therefore Ammon became a servant to king Lamoni.
    And it came to pass that he was set among other servants to watch the flocks of Lamoni, according to the custom of the Lamanites.

**alma 16:17**

override (shipped):
    That they might not be hardened against the word,
    that they might not be unbelieving,
    and go on to destruction,
    but that they might receive the word with joy, and as a branch be grafted into the true vine,
    that they might enter into the rest of the Lord their God.

engine alone:
    That they might not be hardened against the word,
    that they might not be unbelieving,
    and go on to destruction,
    but that they might receive the word with joy,
    and as a branch be grafted into the true vine, that they might enter into the rest of the Lord their God.

### barred: [grammar] a that relative defines its noun

**jacob 6:2**

override (shipped):
    And the day that he shall set his hand again the second time to recover his people, is the day,
    yea, even the last time,
    that the servants of the Lord shall go forth in his power, to nourish and prune his vineyard;
    and after that the end soon cometh.

engine alone:
    And the day that he shall set his hand again the second time to recover his people, is the day,
    yea, even the last time, that the servants of the Lord shall go forth in his power, to nourish and prune his vineyard;
    and after that the end soon cometh.

**3nephi 20:40**

override (shipped):
    And then shall they say:
    How beautiful upon the mountains are the feet of him that bringeth good tidings unto them, that publisheth peace;
    that bringeth good tidings unto them of good, that publisheth salvation;
    that saith unto Zion:
    Thy God reigneth!

engine alone:
    And then shall they say:
    How beautiful upon the mountains are the feet of him that bringeth good tidings unto them, that publisheth peace; that bringeth good tidings unto them of good, that publisheth salvation; that saith unto Zion:
    Thy God reigneth!

**2nephi 8:13**

override (shipped):
    And forgettest the Lord thy maker,
    that hath stretched forth the heavens,
    and laid the foundations of the earth,
    and hast feared continually every day, because of the fury of the oppressor,
    as if he were ready to destroy?
    And where is the fury of the oppressor?

engine alone:
    And forgettest the Lord thy maker, that hath stretched forth the heavens,
    and laid the foundations of the earth,
    and hast feared continually every day, because of the fury of the oppressor,
    as if he were ready to destroy?
    And where is the fury of the oppressor?

### taken: S-a/S-d

**1nephi 19:6**

override (shipped):
    Nevertheless, I do not write anything upon plates save it be that I think it be sacred.
    And now, if I do err, even did they err of old;
    not that I would excuse myself because of other men,
    but because of the weakness which is in me, according to the flesh, I would excuse myself.

engine alone:
    Nevertheless, I do not write anything upon plates save it be that I think it be sacred.
    And now, if I do err,
    even did they err of old;
    not that I would excuse myself because of other men,
    but because of the weakness which is in me, according to the flesh, I would excuse myself.

**alma 32:13**

override (shipped):
    And now, because ye are compelled to be humble blessed are ye;
    for a man sometimes,
    if he is compelled to be humble, seeketh repentance;
    and now surely, whosoever repenteth shall find mercy;
    and he that findeth mercy
    and endureth to the end the same shall be saved.

engine alone:
    And now, because ye are compelled to be humble blessed are
    ye; for a man sometimes,
    if he is compelled to be humble,
    seeketh repentance; and now surely, whosoever repenteth shall find mercy;
    and he that findeth mercy
    and endureth to the end the same shall be saved.

**alma 15:18**

override (shipped):
    Now as I said, Alma having seen all these things, therefore he took Amulek
    and came over to the land of Zarahemla,
    and took him to his own house,
    and did administer unto him in his tribulations,
    and strengthened him in the Lord.

engine alone:
    Now as I said,
    Alma having seen all these things,
    therefore he took Amulek
    and came over to the land of Zarahemla,
    and took him to his own house,
    and did administer unto him in his tribulations,
    and strengthened him in the Lord.

### below threshold: S-h without a motivation

**alma 32:12**

override (shipped):
    I say unto you, it is well that ye are cast out of your synagogues, that ye may be humble,
    and that ye may learn wisdom;
    for it is necessary that ye should learn wisdom;
    for it is because that ye are cast out,
    that ye are despised of your brethren
    because of your exceeding poverty,
    that ye are brought to a lowliness of heart;
    for ye are necessarily brought to be humble.

engine alone:
    I say unto you, it is well that ye are cast out of your synagogues,
    that ye may be humble,
    and that ye may learn wisdom;
    for it is necessary that ye should learn wisdom; for it is because that ye are cast out,
    that ye are despised of your brethren because of your exceeding poverty,
    that ye are brought to a lowliness of heart;
    for ye are necessarily brought to be humble.

**3nephi 18:18**

override (shipped):
    Behold, verily, verily, I say unto you, ye must watch and pray always lest ye enter into temptation;
    for Satan desireth to have you, that he may sift you as wheat.

engine alone:
    Behold, verily, verily, I say unto you, ye must watch and pray always
    lest ye enter into temptation; for Satan desireth to have you, that he may sift you as wheat.

**3nephi 20:45**

override (shipped):
    So shall he sprinkle many nations;
    the kings shall shut their mouths at him,
    for that which had not been told them shall they see;
    and that which they had not heard shall they consider.

engine alone:
    So shall he sprinkle many nations;
    the kings shall shut their mouths at him, for that which had not been told them shall they see;
    and that which they had not heard shall they consider.

### barred: [undecided] a participle may define its noun or describe it - the words cannot tell

**alma 32:41**

override (shipped):
    But if ye will nourish the word,
    yea, nourish the tree
    as it beginneth to grow, by your faith with great diligence,
    and with patience,
    looking forward to the fruit thereof,
    it shall take root;
    and behold it shall be a tree springing up unto everlasting life.

engine alone:
    But if ye will nourish the word,
    yea, nourish the tree
    as it beginneth to grow, by your faith with great diligence,
    and with patience, looking forward to the fruit thereof, it shall take root;
    and behold it shall be a tree springing up unto everlasting life.

**helaman 9:19**

override (shipped):
    Nevertheless, they caused that Nephi should be taken and bound and brought before the multitude,
    and they began to question him in divers ways
    that they might cross him,
    that they might accuse him to death--

engine alone:
    Nevertheless, they caused that Nephi should be taken and bound and brought before the multitude,
    and they began to question him in divers ways that they might cross him,
    that they might accuse him to death--

**2nephi 13:24**

override (shipped):
    And it shall come to pass,
    instead of sweet smell there shall be stink;
    and instead of a girdle, a rent;
    and instead of well set hair, baldness;
    and instead of a stomacher,
    a girding of sackcloth;
    burning instead of beauty.

engine alone:
    And it shall come to pass,
    instead of sweet smell there shall be stink; and instead of a girdle, a rent; and instead of well set hair, baldness;
    and instead of a stomacher, a girding of sackcloth; burning instead of beauty.

### taken: S-h

**ether 15:5**

override (shipped):
    And it came to pass that when Shiz had received his epistle
    he wrote an epistle unto Coriantumr, that if he would give himself up, that he might slay him with his own sword,
    that he would spare the lives of the people.

engine alone:
    And it came to pass that when Shiz had received his epistle
    he wrote an epistle unto Coriantumr, that if he would give himself up, that he might slay him
    with his own sword,
    that he would spare the lives of the people.

**2nephi 8:18**

override (shipped):
    And none to guide her among all the sons she hath brought forth;
    neither that taketh her by the hand, of all the sons she hath brought up.

engine alone:
    And none to guide her among all the sons she hath brought forth; neither that taketh her by the hand,
    of all the sons she hath brought up.

**2nephi 9:2**

override (shipped):
    That he has spoken unto the Jews, by the mouth of his holy prophets,
    even from the beginning down, from generation to generation,
    until the time comes that they shall be restored to the true church and fold of God;
    when they shall be gathered home to the lands of their inheritance,
    and shall be established in all their lands of promise.

engine alone:
    That he has spoken unto the Jews, by the mouth of his holy prophets,
    even from the beginning down, from generation to generation,
    until the time comes that they shall be restored
    to the true church and fold of God; when they shall be gathered home
    to the lands of their inheritance,
    and shall be established in all their lands of promise.

### taken: S-a/S-c

**jacob 2:32**

override (shipped):
    And I will not suffer,
    saith the Lord of Hosts, that the cries of the fair daughters of this people, which I have led out of the land of Jerusalem, shall come up unto me
    against the men of my people, saith the Lord of Hosts.

engine alone:
    And I will not suffer,
    saith the Lord of Hosts, that the cries of the fair daughters of this people, which I have led out of the land of Jerusalem, shall come up unto me
    against the men of my people,
    saith the Lord of Hosts.

**alma 17:29**

override (shipped):
    Now they wept because of the fear of being slain.
    Now when Ammon saw this his heart
    was swollen within him with joy;
    for, said he, I will show forth my power unto these my fellow-servants, or the power which is in me, in restoring these flocks unto the king,
    that I may win the hearts of these my fellow-servants,
    that I may lead them to believe in my words.

engine alone:
    Now they wept because of the fear of being slain.
    Now when Ammon saw this his heart
    was swollen within him with joy; for, said
    he, I will show forth my power unto these my fellow-servants, or the power which is in me, in restoring these flocks unto the king,
    that I may win the hearts of these my fellow-servants,
    that I may lead them to believe in my words.

**alma 22:15**

override (shipped):
    And it came to pass that after Aaron had expounded these things unto him,
    the king said:
    What shall I do that I may have this eternal life of which thou hast spoken?
    Yea, what shall I do that I may be born of God,
    having this wicked spirit rooted out of my breast,
    and receive his Spirit,
    that I may be filled with joy,
    that I may not be cast off at the last day?
    Behold, said he, I will give up all that I possess,
    yea, I will forsake my kingdom, that I may receive this great joy.

engine alone:
    And it came to pass that after Aaron had expounded these things unto him,
    the king said:
    What shall I do that I may have this eternal life of which thou hast spoken?
    Yea, what shall I do that I may be born of God,
    having this wicked spirit rooted out of my breast,
    and receive his Spirit, that I may be filled with joy,
    that I may not be cast off at the last day?
    Behold, said
    he, I will give up all that I possess,
    yea, I will forsake my kingdom, that I may receive this great joy.

### below threshold: S-b without a motivation

**alma 14:28**

override (shipped):
    And Alma and Amulek came forth out of the prison,
    and they were not hurt;
    for the Lord had granted unto them power, according to their faith which was in Christ.
    And they straightway came forth out of the prison;
    and they were loosed from their bands;
    and the prison had fallen to the earth,
    and every soul within the walls
    thereof, save it were Alma and Amulek, was slain;
    and they straightway came forth into the city.

engine alone:
    And Alma and Amulek came forth out of the prison, and they were not hurt;
    for the Lord had granted unto them power, according to their faith which was in Christ.
    And they straightway came forth out of the prison;
    and they were loosed from their bands;
    and the prison had fallen to the earth,
    and every soul within the walls
    thereof, save it were Alma and Amulek, was slain;
    and they straightway came forth into the city.

**helaman 13:27**

override (shipped):
    But behold, if a man shall come among you and shall say: Do this,
    and there is no iniquity;
    do that
    and ye shall not suffer;
    yea, he will say:
    Walk after the pride of your own hearts;
    yea, walk after the pride of your eyes, and do
    whatsoever your heart desireth
    --and if a man shall come among you
    and say this, ye will receive him,
    and say that he is a prophet.

engine alone:
    But behold, if a man shall come among you and shall say: Do this,
    and there is no iniquity;
    do that and ye shall not suffer;
    yea, he will say:
    Walk after the pride of your own hearts;
    yea, walk after the pride of your eyes, and do
    whatsoever your heart desireth--
    and if a man shall come among you
    and say this,
    ye will receive him, and say that he is a prophet.

**2nephi 26:25**

override (shipped):
    Behold, doth he cry unto any, saying:
    Depart from me?
    Behold, I say unto you, Nay;
    but he saith:
    Come unto me
    all ye ends of the earth,
    buy milk and honey, without money and without price.

engine alone:
    Behold, doth he cry unto any, saying:
    Depart from me?
    Behold, I say unto you, Nay; but he saith:
    Come unto me
    all ye ends of the earth,
    buy milk and honey, without money and without price.

### barred: [undecided] a relative may define its noun or describe it - the words cannot tell

**alma 32:42**

override (shipped):
    And because of your diligence
    and your faith
    and your patience with the word in nourishing it, that it may take root in you,
    behold, by and by ye shall pluck the fruit thereof,
    which is most precious,
    which is sweet above all that is sweet,
    and which is white above all that is white,
    yea, and pure above all that is pure;
    and ye shall feast upon this fruit
    even until ye are filled, that ye hunger not,
    neither shall ye thirst.

engine alone:
    And because of your diligence
    and your faith
    and your patience with the word in nourishing it, that it may take root in you,
    behold, by and by ye shall pluck the fruit thereof, which is most precious,
    which is sweet above all that is sweet,
    and which is white above all that is white,
    yea, and pure above all that is pure;
    and ye shall feast upon this fruit
    even until ye are filled,
    that ye hunger not,
    neither shall ye thirst.

**2nephi 8:18**

override (shipped):
    And none to guide her among all the sons she hath brought forth;
    neither that taketh her by the hand, of all the sons she hath brought up.

engine alone:
    And none to guide her among all the sons she hath brought forth; neither that taketh her by the hand,
    of all the sons she hath brought up.

**2nephi 15:11**

override (shipped):
    Wo unto them
    that rise up early in the morning,
    that they may follow strong drink,
    that continue until night,
    and wine inflame them!

engine alone:
    Wo unto them that rise up early in the morning, that they may follow strong drink, that continue until night,
    and wine inflame them!

### taken: S-a/S-b; [ours] series of three or more

**helaman 9:15**

override (shipped):
    Now, as for the murder of this man, we know not who has done it;
    and only this much we know,
    we ran and came
    according as ye desired, and behold he was dead,
    according to the words of Nephi.

engine alone:
    Now, as for the murder of this man, we know not who has done it;
    and only this much
    we know,
    we ran and came
    according as ye desired,
    and behold he was dead, according to the words of Nephi.

**3nephi 14:7**

override (shipped):
    Ask, and it shall be given unto you;
    seek, and ye shall find;
    knock, and it shall be opened unto you.

engine alone:
    Ask,
    and it shall be given unto you; seek,
    and ye shall find; knock,
    and it shall be opened unto you.

**mosiah 27:16**

override (shipped):
    Now I say unto thee:
    Go, and remember the captivity of thy fathers in the land of Helam,
    and in the land of Nephi;
    and remember how great things he has done for them;
    for they were in bondage,
    and he has delivered them.
    And now I say unto thee, Alma,
    go thy way,
    and seek to destroy the church no more, that their prayers may be answered,
    and this even if thou wilt of thyself be cast off.

engine alone:
    Now I say unto thee: Go,
    and remember the captivity of thy fathers in the land of Helam,
    and in the land of Nephi;
    and remember how great things he has done for them;
    for they were in bondage,
    and he has delivered them.
    And now I say unto thee, Alma, go thy way,
    and seek to destroy the church no more,
    that their prayers may be answered,
    and this even if thou wilt of thyself be cast off.

### below threshold: [tendency m84] a list member without a phrase of its own

**helaman 8:18**

override (shipped):
    Yea, and behold I say unto you, that Abraham not only knew of these things, but there were many before the days of Abraham who were called by the order of God;
    yea, even after the order of his Son;
    and this that it should be shown unto the people,
    a great many thousand years before his coming,
    that even redemption should come unto them.

engine alone:
    Yea, and behold I say unto you, that Abraham not only knew of these things,
    but there were many before the days of Abraham who were called by the order of God;
    yea, even after the order of his Son; and this that it should be shown unto the people,
    a great many thousand years before his coming,
    that even redemption should come unto them.

**ether 5:4**

override (shipped):
    And in the mouth of three witnesses shall these things be established;
    and the testimony of three,
    and this work, in the which shall be shown forth the power of God
    and also his word, of which the Father, and the Son,
    and the Holy Ghost bear record--
    and all this shall stand
    as a testimony against the world at the last day.

engine alone:
    And in the mouth of three witnesses shall these things be established;
    and the testimony of three,
    and this work, in the which shall be shown forth the power of God and also his word,
    of which
    the Father, and the Son,
    and the Holy Ghost bear record
    --and all this shall stand
    as a testimony against the world at the last day.

**2nephi 9:53**

override (shipped):
    And behold how great the covenants of the Lord,
    and how great his condescensions unto the children of men;
    and because of his greatness,
    and his grace and mercy, he has promised unto us that our seed shall not utterly be destroyed, according to the flesh,
    but that he would preserve them;
    and in future generations they shall become a righteous branch unto the house of Israel.

engine alone:
    And behold how great the covenants of the Lord,
    and how great his condescensions unto the children of men; and because of his greatness, and his grace and mercy,
    he has promised unto us that our seed shall not utterly be destroyed, according to the flesh,
    but that he would preserve them;
    and in future generations they shall become a righteous branch unto the house of Israel.

### below threshold: [ours m37

**1nephi 18:15**

override (shipped):
    And it came to pass that we were about to be swallowed up in the depths of the sea.
    And after we had been driven back upon the waters for the space of four days,
    my brethren began to see that the judgments of God were upon them,
    and that they must perish
    save that they should repent of their iniquities;
    wherefore, they came unto me,
    and loosed the bands which were upon my wrists,
    and behold they had swollen exceedingly;
    and also mine ankles were much swollen,
    and great was the soreness thereof.

engine alone:
    And it came to pass that we were about to be swallowed up in the depths of the sea.
    And after we had been driven back upon the waters for the space of four days,
    my brethren began to see that the judgments of God were upon them,
    and that they must perish
    save that they should repent of their iniquities;
    wherefore, they came unto me,
    and loosed the bands which were upon my wrists,
    and behold they had swollen exceedingly;
    and also mine ankles were much swollen, and great was the soreness thereof.

**jacob 7:14**

override (shipped):
    And I said unto him:
    What am I that I should tempt God to show unto thee a sign in the thing which thou knowest to be true?
    Yet thou wilt deny it, because thou art of the devil.
    Nevertheless, not my will be done; but if God shall smite thee, let that be a sign unto thee that he has power, both in heaven
    and in earth;
    and also, that Christ shall come.
    And thy will, O Lord, be done, and not mine.

engine alone:
    And I said unto him:
    What am I that I should tempt God to show unto thee a sign in the thing which thou knowest to be true?
    Yet thou wilt deny it, because thou art of the devil.
    Nevertheless, not my will be done;
    but if God shall smite thee, let that be a sign unto thee that he has power, both in heaven and in earth;
    and also, that Christ shall come.
    And thy will, O Lord, be done, and not mine.

**alma 31:28**

override (shipped):
    Behold, O my God,
    their costly apparel,
    and their ringlets, and their bracelets,
    and their ornaments of gold,
    and all their precious things
    which they are ornamented with;
    and behold, their hearts are set upon them,
    and yet they cry unto thee and say
    --We thank thee, O God, for we are a chosen people unto thee,
    while others shall perish.

engine alone:
    Behold, O my God,
    their costly apparel,
    and their ringlets, and their bracelets,
    and their ornaments of gold,
    and all their precious things
    which they are ornamented with; and behold, their hearts are set upon them,
    and yet they cry unto thee and say
    --We thank thee, O God, for we are a chosen people unto thee,
    while others shall perish.

### barred: [grammar] a naming verb is cut from the name

**1nephi 20:12**

override (shipped):
    Hearken unto me, O Jacob, and Israel my called,
    for I am he;
    I am the first,
    and I am also the last.

engine alone:
    Hearken unto me, O Jacob,
    and Israel my called, for I am he;
    I am the first,
    and I am also the last.

**2nephi 22:4**

override (shipped):
    And in that day shall ye say:
    Praise the Lord,
    call upon his name,
    declare his doings among the people,
    make mention that his name is exalted.

engine alone:
    And in that day shall ye say:
    Praise the Lord,
    call upon his name, declare his doings among the people,
    make mention that his name is exalted.

**mosiah 4:11**

override (shipped):
    And again I say unto you as I have said before,
    that as ye have come to the knowledge of the glory of God,
    or if ye have known of his goodness and have tasted of his love, and have received a remission of your sins,
    which causeth such exceedingly great joy in your souls,
    even so I would that ye should remember, and always retain in remembrance,
    the greatness of God,
    and your own nothingness,
    and his goodness and long-suffering towards you, unworthy creatures,
    and humble yourselves
    even in the depths of humility,
    calling on the name of the Lord daily,
    and standing steadfastly in the faith of that which is to come, which was spoken by the mouth of the angel.

engine alone:
    And again I say unto you as I have said before,
    that as ye have come to the knowledge of the glory of God,
    or if ye have known of his goodness and have tasted of his love,
    and have received a remission of your sins,
    which causeth such exceedingly great joy in your souls,
    even so I would that ye should remember, and always retain in remembrance,
    the greatness of God,
    and your own nothingness,
    and his goodness and long-suffering towards you, unworthy creatures,
    and humble yourselves
    even in the depths of humility,
    calling on the name of the Lord daily, and standing steadfastly
    in the faith of that which is to come, which was spoken by the mouth of the angel.

### taken: S-a/S-b

**1nephi 17:7**

override (shipped):
    And it came to pass that after I, Nephi,
    had been in the land of Bountiful for the space of many days,
    the voice of the Lord came unto me, saying:
    Arise, and get thee into the mountain.
    And it came to pass that I arose
    and went up into the mountain,
    and cried unto the Lord.

engine alone:
    And it came to pass that after I, Nephi,
    had been in the land of Bountiful for the space of many days,
    the voice of the Lord came unto me, saying:
    Arise,
    and get thee into the mountain.
    And it came to pass that I arose
    and went up into the mountain,
    and cried unto the Lord.

**helaman 8:18**

override (shipped):
    Yea, and behold I say unto you, that Abraham not only knew of these things, but there were many before the days of Abraham who were called by the order of God;
    yea, even after the order of his Son;
    and this that it should be shown unto the people,
    a great many thousand years before his coming,
    that even redemption should come unto them.

engine alone:
    Yea, and behold I say unto you, that Abraham not only knew of these things,
    but there were many before the days of Abraham who were called by the order of God;
    yea, even after the order of his Son; and this that it should be shown unto the people,
    a great many thousand years before his coming,
    that even redemption should come unto them.

**2nephi 16:9**

override (shipped):
    And he said:
    Go and tell this people--
    Hear ye indeed, but they understood not;
    and see ye indeed, but they perceived not.

engine alone:
    And he said:
    Go and tell this people--Hear ye indeed,
    but they understood not; and see ye indeed,
    but they perceived not.

### below threshold: S-a without a motivation

**alma 43:16**

override (shipped):
    Now, the leader of the Nephites, or the man who had been appointed to be the chief captain over the Nephites--
    now the chief captain took the command of all the armies of the Nephites--
    and his name was Moroni;

engine alone:
    Now, the leader of the Nephites, or the man who had been appointed to be the chief captain over the Nephites--now the chief captain took the command of all the armies of the Nephites
    --and his name was Moroni;

**3nephi 20:11**

override (shipped):
    Ye remember that I spake unto you, and said that when the words of Isaiah should be fulfilled--
    behold they are written,
    ye have them before you,
    therefore search them--

engine alone:
    Ye remember that I spake unto you, and said that when the words of Isaiah should be fulfilled--behold they are written,
    ye have them before you,
    therefore search them--

**3nephi 12:9**

override (shipped):
    And blessed are
    all the peacemakers, for they shall be called the children of God.

engine alone:
    And blessed are all the peacemakers,
    for they shall be called the children of God.

### below threshold: S-d without a motivation

**alma 48:21**

override (shipped):
    But, as I have said, in the latter end of the nineteenth year,
    yea, notwithstanding their peace amongst themselves,
    they were compelled reluctantly to contend with their brethren, the Lamanites.

engine alone:
    But, as I have said, in the latter end of the nineteenth year,
    yea, notwithstanding their peace amongst themselves, they were compelled reluctantly to contend with their brethren, the Lamanites.

**alma 1:30**

override (shipped):
    And thus, in their prosperous circumstances,
    they did not send away any who were naked, or that were hungry, or that were athirst, or that were sick,
    or that had not been nourished;
    and they did not set their hearts upon riches;
    therefore they were liberal to all, both old and young, both bond and free,
    both male and female, whether out of the church or in the church, having no respect to persons as to those who stood in need.

engine alone:
    And thus, in their prosperous circumstances, they did not send away any who were naked,
    or that were hungry,
    or that were athirst,
    or that were sick,
    or that had not been nourished;
    and they did not set their hearts upon riches;
    therefore they were liberal to all, both old and young, both bond and free,
    both male and female, whether out of the church or in the church, having no respect to persons as to those who stood in need.

**3nephi 16:7**

override (shipped):
    Behold, because of their belief in me,
    saith the Father, and because of the unbelief of you, O house of Israel, in the latter day shall the truth come unto the Gentiles, that the fulness of these things shall be made known unto them.

engine alone:
    Behold, because of their belief in me, saith the Father,
    and because of the unbelief of you, O house of Israel, in the latter day shall the truth come unto the Gentiles, that the fulness of these things shall be made known unto them.

### below threshold: [ours w48] all or none: a member cannot stand as a line

**3nephi 4:7**

override (shipped):
    And it came to pass that they did come up to battle;
    and it was in the sixth month;
    and behold, great and terrible was the day that they did come up to battle;
    and they were girded about after the manner of robbers;
    and they had a lamb-skin about their loins,
    and they were dyed in blood,
    and their heads were shorn,
    and they had head-plates upon them;
    and great and terrible was the appearance of the armies of Giddianhi, because of their armor,
    and because of their being dyed in blood.

engine alone:
    And it came to pass that they did come up to battle;
    and it was in the sixth month;
    and behold, great and terrible was the day that they did come up to battle;
    and they were girded about after the manner of robbers;
    and they had a lamb-skin about their loins,
    and they were dyed in blood,
    and their heads were shorn,
    and they had head-plates upon them; and great and terrible was the appearance of the armies of Giddianhi, because of their armor,
    and because of their being dyed in blood.

**2nephi 9:42**

override (shipped):
    And whoso knocketh, to him will he open;
    and the wise, and the learned, and they that are rich, who are puffed up because of their learning, and their wisdom, and their riches--yea, they are they whom he despiseth;
    and save they shall cast these things away,
    and consider themselves fools before God,
    and come down in the depths of humility,
    he will not open unto them.

engine alone:
    And whoso knocketh, to him will he open; and the wise, and the learned,
    and they that are rich, who are puffed up because of their learning, and their wisdom, and their riches--
    yea, they are they whom he despiseth;
    and save they shall cast these things away,
    and consider themselves fools before God,
    and come down in the depths of humility,
    he will not open unto them.

**2nephi 16:9**

override (shipped):
    And he said:
    Go and tell this people--
    Hear ye indeed, but they understood not;
    and see ye indeed, but they perceived not.

engine alone:
    And he said:
    Go and tell this people--Hear ye indeed,
    but they understood not; and see ye indeed,
    but they perceived not.

### taken: S-f

**alma 5:3**

override (shipped):
    I, Alma, having been consecrated by my father, Alma,
    to be a high priest over the church of God,
    he having power and authority from God
    to do these things,
    behold, I say unto you that he began to establish a church in the land which was in the borders of Nephi;
    yea, the land which was called the land of Mormon;
    yea, and he did baptize his brethren in the waters of Mormon.

engine alone:
    I, Alma,
    having been consecrated by my father, Alma,
    to be a high priest over the church of God,
    he having power and authority from God
    to do these things,
    behold, I say unto you that he began to establish a church in the land which was in the borders of Nephi;
    yea, the land which was called the land of Mormon;
    yea, and he did baptize his brethren in the waters of Mormon.

**3nephi 15:6**

override (shipped):
    Behold, I do not destroy the prophets, for as many as have not been fulfilled in me,
    verily I say unto you, shall all be fulfilled.

engine alone:
    Behold, I do not destroy the prophets, for as many as have not been fulfilled in me,
    verily
    I say unto you, shall all be fulfilled.

### taken: S-d

**alma 42:2**

override (shipped):
    Now behold, my son, I will explain this thing unto thee.
    For behold, after the Lord God sent our first parents forth from the garden of Eden, to till the ground,
    from whence they were taken--
    yea, he drew out the man,
    and he placed at the east end of the garden of Eden, cherubim,
    and a flaming sword which turned every way, to keep the tree of life--

engine alone:
    Now behold, my son,
    I will explain this thing unto thee. For behold, after the Lord God sent our first parents forth from the garden of Eden,
    to till the ground,
    from whence
    they were taken--
    yea, he drew out the man,
    and he placed at the east end of the garden of Eden, cherubim,
    and a flaming sword which turned every way, to keep the tree of life--

**3nephi 13:3**

override (shipped):
    But when thou doest alms let not thy left hand know what thy right hand doeth;

engine alone:
    But when thou
    doest
    alms
    let not thy left hand know what thy right hand doeth;

### below threshold: S-a/S-d without a motivation

**alma 32:21**

override (shipped):
    And now as I said concerning faith--
    faith is not to have a perfect knowledge of things;
    therefore if ye have faith
    ye hope for things which are not seen, which are true.

engine alone:
    And now as I said concerning faith--faith is not to have a perfect knowledge of things;
    therefore if ye have faith
    ye hope for things which are not seen, which are true.

**2nephi 1:10**

override (shipped):
    But behold, when the time cometh that they shall dwindle in unbelief,
    after they have received so great blessings from the hand of the Lord
    --having a knowledge of the creation of the earth, and all men,
    knowing the great and marvelous works of the Lord from the creation of the world;
    having power given them to do all things by faith;
    having all the commandments from the beginning,
    and having been brought by his infinite goodness into this precious land of promise
    --behold, I say, if the day shall come that they will reject the Holy One of Israel, the true Messiah, their Redeemer and their God,
    behold, the judgments of him that is just shall rest upon them.

engine alone:
    But behold, when the time cometh that they shall dwindle in unbelief,
    after they have received so great blessings from the hand of the Lord--having a knowledge of the creation of the earth,
    and all men, knowing the great and marvelous works of the Lord from the creation of the world;
    having power given them to do all things by faith;
    having all the commandments from the beginning,
    and having been brought by his infinite goodness into this precious land of promise
    --behold, I say, if the day shall come that they will reject the Holy One of Israel, the true Messiah, their Redeemer and their God,
    behold, the judgments of him that is just shall rest upon them.

### barred: [undecided] a when / where relative may define or describe its noun

**alma 33:5**

override (shipped):
    Yea, O God, and thou wast merciful unto me
    when I did cry unto thee in my field;
    when I did cry unto thee in my prayer,
    and thou didst hear me.

engine alone:
    Yea, O God, and thou wast merciful unto me
    when I did cry unto thee in my field; when I did cry unto thee in my prayer,
    and thou didst hear me.

**2nephi 9:2**

override (shipped):
    That he has spoken unto the Jews, by the mouth of his holy prophets,
    even from the beginning down, from generation to generation,
    until the time comes that they shall be restored to the true church and fold of God;
    when they shall be gathered home to the lands of their inheritance,
    and shall be established in all their lands of promise.

engine alone:
    That he has spoken unto the Jews, by the mouth of his holy prophets,
    even from the beginning down, from generation to generation,
    until the time comes that they shall be restored
    to the true church and fold of God; when they shall be gathered home
    to the lands of their inheritance,
    and shall be established in all their lands of promise.

### below threshold: S-f without a motivation

**alma 26:21**

override (shipped):
    And now behold, my brethren,
    what natural man is there that knoweth these things?
    I say unto you, there is none that knoweth these things,
    save it be the penitent.

engine alone:
    And now behold, my brethren, what natural man is there
    that knoweth these things?
    I say unto you, there is none that knoweth these things,
    save it be the penitent.

**2nephi 24:31**

override (shipped):
    Howl, O gate;
    cry, O city;
    thou, whole Palestina, art dissolved;
    for there shall come from the north a smoke,
    and none shall be alone in his appointed times.

engine alone:
    Howl, O gate; cry, O city; thou, whole Palestina, art dissolved;
    for there shall come from the north a smoke,
    and none shall be alone in his appointed times.

### below threshold: S-c without a motivation

**3nephi 16:13**

override (shipped):
    But if the Gentiles will repent and return unto me,
    saith the Father, behold they shall be numbered among my people,
    O house of Israel.

engine alone:
    But if the Gentiles will repent and return unto me,
    saith the Father,
    behold they shall be numbered among my people, O house of Israel.

**2nephi 13:24**

override (shipped):
    And it shall come to pass,
    instead of sweet smell there shall be stink;
    and instead of a girdle, a rent;
    and instead of well set hair, baldness;
    and instead of a stomacher,
    a girding of sackcloth;
    burning instead of beauty.

engine alone:
    And it shall come to pass,
    instead of sweet smell there shall be stink; and instead of a girdle, a rent; and instead of well set hair, baldness;
    and instead of a stomacher, a girding of sackcloth; burning instead of beauty.

### taken: S-a; marker

**2nephi 28:21**

override (shipped):
    And others will he pacify, and lull them away into carnal security, that they will say:
    All is well in Zion; yea,
    Zion prospereth,
    all is well
    --and thus the devil cheateth their souls,
    and leadeth them away carefully down to hell.

engine alone:
    And others will he pacify, and lull them away into carnal security, that they will say:
    All is well in Zion;
    yea, Zion prospereth,
    all is well
    --and thus the devil cheateth their souls,
    and leadeth them away carefully down to hell.

**2nephi 9:42**

override (shipped):
    And whoso knocketh, to him will he open;
    and the wise, and the learned, and they that are rich, who are puffed up because of their learning, and their wisdom, and their riches--yea, they are they whom he despiseth;
    and save they shall cast these things away,
    and consider themselves fools before God,
    and come down in the depths of humility,
    he will not open unto them.

engine alone:
    And whoso knocketh, to him will he open; and the wise, and the learned,
    and they that are rich, who are puffed up because of their learning, and their wisdom, and their riches--
    yea, they are they whom he despiseth;
    and save they shall cast these things away,
    and consider themselves fools before God,
    and come down in the depths of humility,
    he will not open unto them.

### barred: [undecided] a postmodifier on the last member may be shared by the first

**2nephi 7:6**

override (shipped):
    I gave my back to the smiter,
    and my cheeks to them that plucked off the hair.
    I hid not my face from shame and spitting.

engine alone:
    I gave my back to the smiter, and my cheeks to them that plucked off the hair.
    I hid not my face from shame and spitting.

**2nephi 13:24**

override (shipped):
    And it shall come to pass,
    instead of sweet smell there shall be stink;
    and instead of a girdle, a rent;
    and instead of well set hair, baldness;
    and instead of a stomacher,
    a girding of sackcloth;
    burning instead of beauty.

engine alone:
    And it shall come to pass,
    instead of sweet smell there shall be stink; and instead of a girdle, a rent; and instead of well set hair, baldness;
    and instead of a stomacher, a girding of sackcloth; burning instead of beauty.

### taken: S-a/S-b; member with its own dependent

**1nephi 17:43**

override (shipped):
    And now, after all these things, the time has come that they have become wicked,
    yea, nearly unto ripeness;
    and I know not but they are at this day about to be destroyed;
    for I know that the day must surely come that they must be destroyed,
    save a few only, who shall be led away into captivity.

engine alone:
    And now, after all these things, the time has come that they have become wicked,
    yea, nearly unto ripeness;
    and I know not
    but they are at this day about to be destroyed;
    for I know that the day must surely come that they must be destroyed,
    save a few only, who shall be led away into captivity.

### taken: S-b/S-f; new participant

**1nephi 20:12**

override (shipped):
    Hearken unto me, O Jacob, and Israel my called,
    for I am he;
    I am the first,
    and I am also the last.

engine alone:
    Hearken unto me, O Jacob,
    and Israel my called, for I am he;
    I am the first,
    and I am also the last.

### taken: S-b/S-d; [ours] series of three or more

**alma 19:17**

override (shipped):
    Thus, having been converted to the Lord, and never having made it known,
    therefore, when she saw that all the servants of Lamoni had fallen to the earth,
    and also her mistress, the queen, and the king, and Ammon lay prostrate upon the earth,
    she knew that it was the power of God;
    and supposing that this opportunity,
    by making known unto the people what had happened among them,
    that by beholding this scene
    it would cause them to believe in the power of God,
    therefore she ran forth from house to house,
    making it known unto the people.

engine alone:
    Thus, having been converted to the Lord,
    and never having made it known,
    therefore, when she saw that all the servants of Lamoni had fallen to the earth,
    and also her mistress, the queen, and the king, and Ammon lay prostrate upon the earth,
    she knew that it was the power of God;
    and supposing that this opportunity,
    by making known unto the people what had happened among them,
    that by beholding this scene
    it would cause them to believe in the power of God,
    therefore she ran forth from house to house,
    making it known unto the people.

### taken: S-f; interruption

**alma 42:2**

override (shipped):
    Now behold, my son, I will explain this thing unto thee.
    For behold, after the Lord God sent our first parents forth from the garden of Eden, to till the ground,
    from whence they were taken--
    yea, he drew out the man,
    and he placed at the east end of the garden of Eden, cherubim,
    and a flaming sword which turned every way, to keep the tree of life--

engine alone:
    Now behold, my son,
    I will explain this thing unto thee. For behold, after the Lord God sent our first parents forth from the garden of Eden,
    to till the ground,
    from whence
    they were taken--
    yea, he drew out the man,
    and he placed at the east end of the garden of Eden, cherubim,
    and a flaming sword which turned every way, to keep the tree of life--

### barred: [ruling] a coordinator is cut from its member by an aside

**alma 22:7**

override (shipped):
    And Aaron answered him
    and said unto him:
    Believest thou that there is a God?
    And the king said:
    I know that the Amalekites say that there is a God,
    and I have granted unto them that they should build sanctuaries, that they may assemble themselves together to worship him.
    And if now thou sayest there is a God,
    behold I will believe.

engine alone:
    And Aaron answered him
    and said unto him:
    Believest thou that there is a God?
    And the king said:
    I know that the Amalekites say that there is a God,
    and I have granted unto them that they should build sanctuaries,
    that they may assemble themselves together to worship him.
    And if now thou sayest there is a God, behold I will believe.

### barred: [grammar] an adjective is cut from its complement

**alma 32:12**

override (shipped):
    I say unto you, it is well that ye are cast out of your synagogues, that ye may be humble,
    and that ye may learn wisdom;
    for it is necessary that ye should learn wisdom;
    for it is because that ye are cast out,
    that ye are despised of your brethren
    because of your exceeding poverty,
    that ye are brought to a lowliness of heart;
    for ye are necessarily brought to be humble.

engine alone:
    I say unto you, it is well that ye are cast out of your synagogues,
    that ye may be humble,
    and that ye may learn wisdom;
    for it is necessary that ye should learn wisdom; for it is because that ye are cast out,
    that ye are despised of your brethren because of your exceeding poverty,
    that ye are brought to a lowliness of heart;
    for ye are necessarily brought to be humble.

### taken: S-a/S-d; new referent

**alma 32:13**

override (shipped):
    And now, because ye are compelled to be humble blessed are ye;
    for a man sometimes,
    if he is compelled to be humble, seeketh repentance;
    and now surely, whosoever repenteth shall find mercy;
    and he that findeth mercy
    and endureth to the end the same shall be saved.

engine alone:
    And now, because ye are compelled to be humble blessed are
    ye; for a man sometimes,
    if he is compelled to be humble,
    seeketh repentance; and now surely, whosoever repenteth shall find mercy;
    and he that findeth mercy
    and endureth to the end the same shall be saved.

### taken: S-a/S-f

**alma 28:2**

override (shipped):
    And thus there was a tremendous battle;
    yea, even such an one as never had been known among all the people in the land from the time Lehi left Jerusalem;
    yea, and tens of thousands of the Lamanites were slain and scattered abroad.

engine alone:
    And thus there was a tremendous battle;
    yea, even such an one
    as never had been known among all the people in the land from the time Lehi left Jerusalem;
    yea, and tens of thousands of the Lamanites were slain and scattered abroad.

### taken: S-a/S-c; interruption

**alma 33:4**

override (shipped):
    For he said:
    Thou art merciful, O God, for thou hast heard my prayer,
    even when I was in the wilderness;
    yea, thou wast merciful
    when I prayed concerning those who were mine enemies,
    and thou didst turn them to me.

engine alone:
    For he said:
    Thou art merciful,
    O God, for thou hast heard my prayer,
    even when I was in the wilderness;
    yea, thou wast merciful
    when I prayed concerning those who were mine enemies,
    and thou didst turn them to me.

### barred: [ours] a head led by that / those / such is defined by its clause

**alma 37:14**

override (shipped):
    And now remember, my son, that God has entrusted you with these things, which are sacred,
    which he has kept sacred,
    and also which he will keep and preserve
    for a wise purpose in him, that he may show forth his power unto future generations.

engine alone:
    And now remember, my son, that God has entrusted you with these things, which are sacred, which he has kept sacred,
    and also which he will keep and preserve
    for a wise purpose in him, that he may show forth his power unto future generations.

### taken: S-d; repeated opener

**alma 34:34**

override (shipped):
    Ye cannot say, when ye are brought to that awful crisis, that I will repent,
    that I will return to my God.
    Nay, ye cannot say this; for that same spirit which doth possess your bodies
    at the time that ye go out of this life, that same spirit will have power to possess your body in that eternal world.

engine alone:
    Ye cannot say, when ye are brought to that awful crisis, that I will repent, that I will return to my God. Nay,
    ye cannot say this; for that same spirit which doth possess your bodies
    at the time that ye go out of this life, that same spirit will have power to possess your body in that eternal world.

### taken: S-a; [tendency a67] shared subject, own complement

**alma 3:11**

override (shipped):
    And it came to pass that whosoever would not believe in the tradition of the Lamanites,
    but believed those records which were brought out of the land of Jerusalem,
    and also in the tradition of their fathers, which were correct, who believed in the commandments of God and kept them, were called the Nephites, or the people of Nephi, from that time forth--

engine alone:
    And it came to pass that whosoever would not believe in the tradition of the Lamanites,
    but believed those records which were brought out of the land of Jerusalem,
    and also in the tradition of their fathers, which were correct,
    who believed in the commandments of God
    and kept them,
    were called the Nephites, or the people of Nephi, from that time forth--

### barred: [ours m40] inside a subject whose verb is still to come

**alma 12:17**

override (shipped):
    Then is the time when their torments shall be as a lake of fire and brimstone, whose flame ascendeth up forever and ever;
    and then is the time that they shall be chained down to an everlasting destruction, according to the power and captivity of Satan,
    he having subjected them according to his will.

engine alone:
    Then is the time when their torments shall be as a lake of fire and brimstone, whose flame ascendeth up forever and ever; and then is the time that they shall be chained down to an everlasting destruction, according to the power and captivity of Satan,
    he having subjected them according to his will.

### below threshold: S-c/S-h without a motivation

**helaman 9:15**

override (shipped):
    Now, as for the murder of this man, we know not who has done it;
    and only this much we know,
    we ran and came
    according as ye desired, and behold he was dead,
    according to the words of Nephi.

engine alone:
    Now, as for the murder of this man, we know not who has done it;
    and only this much
    we know,
    we ran and came
    according as ye desired,
    and behold he was dead, according to the words of Nephi.

### taken: S-a; repeated opener

**helaman 5:8**

override (shipped):
    And now my sons, behold I have somewhat more to desire of you,
    which desire is, that ye may not do these things that ye may boast,
    but that ye may do these things to lay up for yourselves a treasure in heaven,
    yea, which is eternal, and which fadeth not away;
    yea, that ye may have that precious gift of eternal life,
    which we have reason to suppose hath been given to our fathers.

engine alone:
    And now my sons, behold I have somewhat more to desire of you,
    which desire is,
    that ye may not do these things
    that ye may boast,
    but that ye may do these things to lay up for yourselves a treasure in heaven,
    yea, which is eternal,
    and which fadeth not away;
    yea, that ye may have that precious gift of eternal life,
    which we have reason to suppose hath been given to our fathers.

### barred: [grammar] a subordinate clause is cut after its subject

**helaman 14:28**

override (shipped):
    And the angel said unto me that many shall see greater things than these,
    to the intent that they might believe that these signs and these wonders should come to pass upon all the face of this land,
    to the intent that there should be no cause for unbelief among the children of men--

engine alone:
    And the angel said unto me that many shall see greater things than these, to the intent that they might believe that these signs and these wonders should come to pass upon all the face of this land, to the intent that there should be no cause for unbelief among the children of men--

### barred: [grammar] an obligatory prepositional complement is cut from its verb

**helaman 14:28**

override (shipped):
    And the angel said unto me that many shall see greater things than these,
    to the intent that they might believe that these signs and these wonders should come to pass upon all the face of this land,
    to the intent that there should be no cause for unbelief among the children of men--

engine alone:
    And the angel said unto me that many shall see greater things than these, to the intent that they might believe that these signs and these wonders should come to pass upon all the face of this land, to the intent that there should be no cause for unbelief among the children of men--

### taken: S-a/S-b; fronted time frame

**3nephi 6:17**

override (shipped):
    And thus, in the commencement of the thirtieth year--the people
    having been delivered up for the space of a long time to be carried about by the temptations of the devil whithersoever
    he desired to carry them,
    and to do whatsoever iniquity
    he desired they should--and thus in the commencement of this, the thirtieth year, they were in a state of awful wickedness.

engine alone:
    And thus,
    in the commencement of the thirtieth year--the people
    having been delivered up for the space of a long time to be carried about by the temptations of the devil whithersoever
    he desired to carry them,
    and to do whatsoever iniquity
    he desired they should
    --and thus in the commencement of this, the thirtieth year, they were in a state of awful wickedness.

### barred: [grammar] a bare verb is cut from the auxiliary it shares

**3nephi 24:18**

override (shipped):
    Then shall ye return
    and discern between the righteous and the wicked,
    between him that serveth God
    and him that serveth him not.

engine alone:
    Then shall ye return and discern between the righteous and the wicked, between him that serveth God
    and him that serveth him not.

### taken: S-b/S-d

**3nephi 5:5**

override (shipped):
    But as many as there were who did not enter into a covenant, and who did still continue to have those secret murders in their hearts,
    yea, as many as were found breathing out threatenings against their brethren
    were condemned and punished according to the law.

engine alone:
    But as many as there were who did not enter into a covenant,
    and who did still continue to have those secret murders in their hearts,
    yea, as many as were found breathing out threatenings against their brethren
    were condemned and punished according to the law.

### taken: S-a/S-d; JD_SITE

**3nephi 13:16**

override (shipped):
    Moreover, when ye fast be not as the hypocrites, of a sad countenance,
    for they disfigure their faces that they may appear unto men to fast.
    Verily I say unto you, they have their reward.

engine alone:
    Moreover, when ye fast be not as the hypocrites, of a sad countenance,
    for they disfigure their faces
    that they may appear unto men to fast.
    Verily I say unto you, they have their reward.

### taken: S-c

**ether 5:4**

override (shipped):
    And in the mouth of three witnesses shall these things be established;
    and the testimony of three,
    and this work, in the which shall be shown forth the power of God
    and also his word, of which the Father, and the Son,
    and the Holy Ghost bear record--
    and all this shall stand
    as a testimony against the world at the last day.

engine alone:
    And in the mouth of three witnesses shall these things be established;
    and the testimony of three,
    and this work, in the which shall be shown forth the power of God and also his word,
    of which
    the Father, and the Son,
    and the Holy Ghost bear record
    --and all this shall stand
    as a testimony against the world at the last day.

### barred: [grammar] a verb is cut from the complement it takes after its object

**ether 12:3**

override (shipped):
    For he did cry from the morning,
    even until the going down of the sun,
    exhorting the people to believe in God unto repentance lest they should be destroyed,
    saying unto them that by faith all things are fulfilled--

engine alone:
    For he did cry from the morning, even until the going down of the sun,
    exhorting the people to believe in God unto repentance lest they should be destroyed,
    saying unto them that by faith all things are fulfilled--

### taken: S-c; interruption

**2nephi 12:6**

override (shipped):
    Therefore, O Lord, thou hast forsaken thy people, the house of Jacob,
    because they be replenished from the east,
    and hearken unto soothsayers like the Philistines,
    and they please themselves in the children of strangers.

engine alone:
    Therefore, O Lord, thou hast forsaken thy people,
    the house of Jacob, because they be replenished from the east,
    and hearken unto soothsayers like the Philistines,
    and they please themselves in the children of strangers.

### taken: S-b; JD_SITE

**2nephi 1:19**

override (shipped):
    O my sons, that these things might not come upon you, but that ye might be a choice and a favored people of the Lord.
    But behold, his will be done;
    for his ways are righteousness forever.

engine alone:
    O my sons, that these things might not come upon you,
    but that ye might be a choice and a favored people of the Lord.
    But behold, his will be done;
    for his ways are righteousness forever.

### taken: S-h; repeated opener

**2nephi 9:2**

override (shipped):
    That he has spoken unto the Jews, by the mouth of his holy prophets,
    even from the beginning down, from generation to generation,
    until the time comes that they shall be restored to the true church and fold of God;
    when they shall be gathered home to the lands of their inheritance,
    and shall be established in all their lands of promise.

engine alone:
    That he has spoken unto the Jews, by the mouth of his holy prophets,
    even from the beginning down, from generation to generation,
    until the time comes that they shall be restored
    to the true church and fold of God; when they shall be gathered home
    to the lands of their inheritance,
    and shall be established in all their lands of promise.

### taken: S-a; new participant

**mosiah 19:7**

override (shipped):
    And now the king cried out in the anguish of his soul, saying:
    Gideon, spare me, for the Lamanites are upon us,
    and they will destroy us;
    yea, they will destroy my people.

engine alone:
    And now the king cried out in the anguish of his soul,
    saying: Gideon, spare me, for the Lamanites are upon us,
    and they will destroy us;
    yea, they will destroy my people.

### taken: S-a/S-b/S-d

**mosiah 4:21**

override (shipped):
    And now, if God, who has created you,
    on whom you are dependent
    for your lives and for all that ye have and are, doth grant unto you whatsoever ye ask that is right, in faith,
    believing that ye shall receive,
    O then, how ye ought to impart of the substance that ye have one to another.

engine alone:
    And now, if God, who has created you,
    on whom you are dependent for your lives
    and for all that ye have and are, doth grant unto you whatsoever ye ask that is right, in faith,
    believing that ye shall receive,
    O then, how ye ought to impart of the substance that ye have one to another.

### barred: [undecided] a participle clause after its verb: complement, postmodifier or free

**enos 1:20**

override (shipped):
    And I bear record that the people of Nephi did seek diligently
    to restore the Lamanites unto the true faith in God.
    But our labors were vain;
    their hatred was fixed,
    and they were led by their evil nature that they became wild, and ferocious,
    and a blood-thirsty people, full of idolatry and filthiness;
    feeding upon beasts of prey;
    dwelling in tents,
    and wandering about in the wilderness with a short skin girdle about their loins and their heads shaven;
    and their skill was in the bow, and in the cimeter, and the ax.
    And many of them did eat nothing
    save it was raw meat;
    and they were continually seeking to destroy us.

engine alone:
    And I bear record that the people of Nephi did seek diligently
    to restore the Lamanites unto the true faith in God.
    But our labors were vain;
    their hatred was fixed,
    and they were led by their evil nature that they became wild, and ferocious,
    and a blood-thirsty people, full of idolatry and filthiness; feeding upon beasts of prey;
    dwelling in tents,
    and wandering about in the wilderness with a short skin girdle about their loins and their heads shaven;
    and their skill was in the bow, and in the cimeter, and the ax.
    And many of them did eat nothing
    save it was raw meat;
    and they were continually seeking to destroy us.

