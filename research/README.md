# research/ — third-party sources (payloads untracked, this manifest tracked)

Nothing here is committed except this file. **This repo is public**, so what
lands in it is a publication decision, not a filing one.

Our own analysis does not live here.

## Copyrighted — may never be committed

| File | Source |
|---|---|
| `GrantHardy_2023_BiblicalQuotationsAll_TheAnnotatedBookofMor.pdf` | Grant Hardy, *The Annotated Book of Mormon* (Oxford, 2023) |
| `Marschall-2023.pdf` | Marschall 2023 |

## Derived from copyrighted sources — undecided, deliberately left here

These are extractions of Hardy's apparatus rather than our own observations. A
complete extraction of another scholar's annotation set is a different question
from a metric we computed ourselves, and committing it to a public repo would
publish it. **Pending Stan's decision; do not move without it.**

- `hardy_biblical_references.json`, `hardy_biblical_references.xlsx`, `hardy_intertext.json`, `hardy_phrase_index.json`:
  **superseded, do not use** (F104, 2026-12-26). The JSON does not match Hardy's printed index: about 300 of its 1,785
  entries are not in print, and 199 printed ones are missing (ClWiki). The XLSX was made with it and `hardy_intertext.json`
  from it; where `hardy_phrase_index.json` came from is not known. Nothing on the site uses any of them. For Hardy, read the printed pages.
- `allusion_extractions_all.json`, `allusion_extractions_batch1_2.json`, `allusion_analysis.xlsx`: made from the same
  Hardy index (CodBM, from the old scripts that made them), so **superseded, do not use** with it (F104)
- `bom_geographic_verses.xlsx` — provenance unconfirmed; grouped here rather than
  published on an assumption

`carmack-pos/` and `isaiah-gold/` are empty.

## Why this file exists

The folder is ignored by Git, so nothing would show that its contents went missing, or that they may not be committed.
