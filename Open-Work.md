# Reader work for the emended 1830 edition

See [pending decisions](bofm-pending-decisions.md) for questions awaiting
Stan and [decisions](bofm-decision-log.md) for their history. Check each
item against the current build before resuming. Record the closing commit
when removing a completed item.

## Now, on the 1830 edition (2026-12-19)

- Replace the front page with the 1830 reader: only on Stan's word. The reader is built, with two buttons (Lines, Modern)
  and an Analysis link (a109), and is live as a preview at https://bomreader.com/preview/1830/. The front page is still
  the earlier edition.
- Stan's gold edit will become the Lines view when Stan brings it in; until then Lines shows Cola.
- Take in the second 1830 text when ClWiki releases it: check every word-number table, rebuild, reread Modern at
  3 Nephi 5:22 and 27:5.
- Three difference notes change with the next text version (Alma 3:7, 26:27, 38:1); no page patches.

## Views and audio

The [1830 edition](https://bomreader.com/1830/) already offers several
views. Keep verse position when integrating the selector into the main
interface. Use the view names in [the reader configuration](editions/layers.json).

## Audio highlighting is out of step (found 2026-12-19; build with the 1830 text, not before)

The page matches timed lines to page lines by line number (narration.js findLineElement). The timing files date from
spring 2026: about 2,400 of 26,000 timed lines sit at their recorded position (quick script, spot-checked on 1 Ne 1).
Sound is unaffected. Likely fix: match by the words, which the timing files store; no re-recording. It must handle
changed wording too, so build it once, with the 1830 build (atu-method, 2026-12-19).

## Earlier requests to reconcile

- Confirm the status of a25(b) with Stan. Keep a28 in force when
  considering audio visibility. A timing repair does not authorize release.
- Check whether the decision ID validator runs for both decision files.
  Confirm the scope of w58 before changing audit labels.
- The December 11 request for relative-word annotations belongs with
  CodPipe and ClWiki. On 2026-12-19 CodPipe confirmed that TF-2 includes
  general syntax but lacks dedicated relative-word and antecedent annotations.
  The pipeline inventory covers earlier research only. Track this gap with
  the pipeline team. Keep annotations and supporting evidence private.
  See the original specification in this file at revision `00278db`,
  lines 905 through 916.

The previous edition's engine backlog is in Git at `00278db`. Its tasks
are retired under m220.
