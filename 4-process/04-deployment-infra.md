# 06 — Deployment & Infrastructure

> **Current (2026-12-19):** publishing is `.github/workflows/pages.yml`, which serves only `.github/site-files.txt` and maps `0-data/1830/pages/` to `/1830/`. The dated updates below are history.

## Hosting
- **GitHub Pages** from `main` branch
- **Domain:** bomreader.com (CNAME file in repo root)
- **Repo:** github.com/bibleman-stan/readers-bofm (public)

## Service Worker (sw.js)
- Strategy: cache app shell eagerly, cache books lazily (on first open)
- Option to pre-cache all books at once via message from page
- **Current version:** see `sw.js` line 5 (`CACHE_NAME`); incremented per commit
- **Versioning:** Every CSS/JS/HTML change requires a cache version bump. Versions advance rapidly during heavy iteration; that's normal.
- Users need hard refresh (Ctrl+Shift+R) or wait for SW update cycle to see changes

## Git Workflow
- All work on `main` branch (no feature branches)
- Stan pushes from his local machine (sandbox can't push — gets 403 proxy error)
- Commits should be made proactively without being asked
- Audio files (large MP3s) are committed directly to the repo (no LFS)

## Security Alerts
- **GitHub secrets alert:** Google API key formerly in `annotations.js` line 26 (file deleted 2026-12-01, a49; the key remains in git history). Needs restriction in Google Cloud Console.
- **ElevenLabs API key** is in the Colab notebooks (not in the committed repo code — only in "Copy to Drive" versions with Find & Replace applied).

## Offline Support
- Service worker caches app shell on install
- "Save for offline" button in bottom sheet pre-caches all book HTML fragments
- Audio files cached on first play

---
### Update — 2026-03-18
- Cache version bumped from v61 to v62 after Mosiah HTML rebuild
- Additional unpushed commits: structured handoff docs creation, colometry handoff, Mosiah text edits, and HTML rebuild

---
*Last updated: 2026-03-18*

---
### Update — 2026-03-19
- COWORK deprecated; Claude Code (VSCode extension) is now the primary AI tool for all file/code/commit work
- Established workflow: Claude Code commits, Stan pushes via GitHub Desktop
- Obsidian vault created pointed at repo root; `.obsidian/` and `Welcome.md` added to `.gitignore`
- Stale `bom-reader/` subfolder (prior vault artifact) removed from repo
- CLAUDE.md added to repo root as Claude Code orientation document for new sessions

---
*Last updated: 2026-03-19*

---
### Update — 2026-03-21
- Major repo structure cleanup: scripts consolidated into `scripts/`, dead files deleted from root, root reduced from ~40 to ~11 files
- Service worker cache bumped from v63 to v70 across multiple rebuilds this session
- Old handoff files deleted from repo root: COWORK-HANDOFF.md, COWORK-HANDOFF-KJV.md, HANDOFF.md (superseded by docs/ directory)
- External Obsidian vault (C:\vaults-nano\gospel\11-Readers_BofM) deleted after unique content extracted into repo
- research/ folder created and gitignored for pre-publication materials (analysis CSVs, paper notes, PDFs)
- Colab folder cleaned to single canonical notebook (samuel_pipeline.ipynb)

---
*Last updated: 2026-03-21*

---
### Update — 2026-03-25

#### Google Analytics 4 Added

- **Measurement ID:** G-RZKBGPM7CR
- **Dashboard:** https://analytics.google.com/analytics/web/provision/#/a388883428p529989979/reports/intelligenthome
- **Tracking:** Pageviews + SPA hash navigation (every book/chapter change fires a virtual pageview)
- **Code location:** `index.html` lines 4-13 (in `<head>`)
- **Note:** The GA4 property is under Stan's Google account. Data collection began 2026-03-25.

---
*Last updated: 2026-03-25*

---
### Update — 2026-03-28–29
- Major UI refactor — navigation panel replaces full-screen picker. Topbar restructured (hamburger left, book name centered, tools right). Multiple commits to iterate on alignment, layout, and mobile compatibility.
- Annotation system (Firebase) was disabled in a prior session.

---
*Last updated: 2026-03-29*
