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
- Take in the third 1830 text when ClWiki releases it with its line tables: check every word-number table, rebuild, reread
  Modern at 3 Nephi 5:22 and 27:5.
- Remove `5-machinery/` when ClAM's and ClWiki's programs read `atu-pipeline`'s copy of the normalizer.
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

## Waiting

- a25(b), Stan's to do: restrict the Google key in the Google console.
- a28 holds: audio stays hidden until Stan decides. Repairing its timing does not release it.
- Relative-word notes (Stan, 2026-12-11) belong with CodPipe and ClWiki: the Text-Fabric data has general syntax but no
  relative-word and antecedent notes. The request is in this file at `00278db`, lines 905 to 916.
