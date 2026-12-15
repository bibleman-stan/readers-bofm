# Book of Mormon — Text-Fabric

A queryable [Text-Fabric](https://annotation.github.io/text-fabric/) representation of the Book of
Mormon, so the corpus can be queried by structure and compared across the `readers-*` corpora.

Built by [`5-machinery/scripts/build_tf.py`](../../5-machinery/scripts/build_tf.py); Text-Fabric is pinned in
[`5-machinery/requirements-tf.txt`](../../5-machinery/requirements-tf.txt). A version directory is written once and never
rewritten; a new build is a new version.

## Versions

- **1.1** (current, 2026-12-15; stage A, as 1.0). Rebuilt from the current corrected parse and the engine's pre-gold
  edition: it clears 1.0's four stale verses (the where-relative fold) and carries the lines the edition has today. It has
  no line-label feature: TF 1.1's labels (`break_source`, `s_type_engine`) live only in the gold module
  (`data/tf-gold/<sha12>/`), rebuilt at every gold publish.
- **1.0** (stage A: parse-derived, public). Built from the live corrected parse, the lemma fold and the published edition (v5).
  `1.0/MANIFEST.json` carries the provenance tuple: `tf_version`, `parse_version` (content-addressed), `input_commit`, `v5_hash`,
  plus the builder's hash and node / source counts.
- **0.1** (June 2026) was removed once 1.0 was accepted: it predated the parse folds and the lemma table, and nothing read it. It stays in git history.

## Load

```python
from tf.fabric import Fabric
api = Fabric(locations="data/tf", modules="1.0").load("form lemma upos udrel head atu_seq atu_text ref book chapter verse")
F, L, T = api.F, api.L, api.T
```

## Structure (1.0)

Node types: `book` (15), `chapter` (239), `verse` (6,604), `sentence` (8,190), `atu` (24,892), `word` (302,628, the slot).
`atu` is **one published line** (edition v5), `sentence` is a parse sentence; they are separate node types over the same words
(a line can cut a sentence).

Word features: `form`, `lemma` (corrected), `lemma_parser` (the live cache's lemma before the fold), `lemma_source`
(`parser | table-row | table-place | own_lemma | fallback-form`), `lemma_fold_src` (set only where the fold changed the lemma),
`pos` / `upos`, `deprel` / `udrel`, `is_root`, `syn_source` (the parse version), and the `head` edge (dependent to governor).
`atu` features: `atu_seq`, `atu_text`, `boundary_source`.

## The gold module and the line labels

Stan's frozen gold lines are a separate module, `data/tf-gold/<sha12>/`, built by
[`tf_gold_feature.py`](../../5-machinery/scripts/tf_gold_feature.py) at every gold publish and never rewritten. Its node ids
are those of the base it was built on, named in its feature headers and MANIFEST (`base_tf_version`). Load it only with that
base; `locations()` reads the base from the module and refuses any other (1.1's `atu` ids are not 1.0's):

```python
import tf_gold_feature as tgf   # 5-machinery/scripts
api = Fabric(locations=tgf.locations("data/tf-gold/<sha12>"), modules=[""]).load("gold_line gold_held break_source s_type_engine")
```

Modules built on 1.1 carry the line labels: `break_source` (`engine` / `other`) on the `atu` opening each line after a
verse's first, and `s_type_engine` on `engine` only. Labels follow the reader's edition: wherever gold lays or holds a verse,
every label is `other`. The MANIFEST's `labels` field names the label features, or says `none (<why>)` (for example an engine
table older than the current pre-gold edition). A module without labels is not a pass for labels. The engine-side table the
labels start from (`data/tf-build/engine-labels-pregold.json`) describes the pre-gold edition, not the reader's; nothing but
the gold module reads it.

## What the syntax layer is

`head` / `deprel` / `upos` are the live parse in `data/parses/v0-cache`: Stanza's output with the audited corrections and parse
repairs applied. It is a corrected silver parse, not gold, and there is no accuracy measure for it today. Morphological features
(Animacy and others) are not in 1.0.

## Checks and query provenance

- The build refuses unless the parse, conllu export, lemma table and v5 folders are clean in git, the conllu export equals the
  cache token for token, and the Text-Fabric version is readable. It ends with
  [`tf_calibration.py`](../../5-machinery/scripts/tf_calibration.py) (planted must-find / must-not cases); a failure exits non-zero.
- [`validate_tf.py`](../../5-machinery/scripts/validate_tf.py) `1.0` runs the release checks (round trip, atu count equals the published
  line count in every verse, edge integrity, provenance, manifest).
- [`tf_query.py`](../../5-machinery/scripts/tf_query.py) stamps every result with (query, parse version, TF version, input commit) and
  `replay` refuses if the dataset on disk has moved.
