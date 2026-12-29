# Reader work for the emended 1830 edition

See [pending decisions](bofm-pending-decisions.md) for questions awaiting
Stan and [decisions](bofm-decision-log.md) for their history. Check each
item against the current build before resuming. Record the closing commit
when removing a completed item.

## Now, on the 1830 edition (2026-12-21)

- Each chapter Stan freezes joins the reader's Lines (w378, w379): ClWiki exports his lines against the current
  text, ClBM repins `0-data/1830/layers/layer-stan.tsv`. Elsewhere Lines shows the predicted lines (w454) once their
  table is in, Cola until then.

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
