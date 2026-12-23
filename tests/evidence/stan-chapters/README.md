# stan_chapters_test.py on the script before and after its repair (2026-12-23)

The F68 hardening (77b28d3) made `fault()` refuse without words.tsv, and `stan_chapters.py` still called it without:
the 1 Nephi 18 release (6777d13) found it, and the repair went out in that commit. ClWiki asked for a test of its own.

- `on-77b28d3.txt`: the script as of 77b28d3. Four checks fail: the whole table stops on an assert, so nothing passes,
  and the cut-short table stops without a reason.
- `list-read-from-the-working-file.txt`: today's script, but reading the chapters on the site from layers.json as it
  stands, the old way. Only the second run fails: a run stopped after writing the list hid the new chapter
  ("new to the site: none"), as it did once during the 1 Nephi 18 build.
- `on-the-repair.txt`: today's script, all passed.
