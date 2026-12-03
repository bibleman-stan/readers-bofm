# *insomuch that* out of a21's join set (`SEAM_INSOMUCH_SPLIT`, 2026-12-03)

**Why.** The code still lists *insomuch* among a21's join-default openers. The canon disagrees:
- framework l.127: "*insomuch that* is a split default under w67 (a)";
- BOFM-R27, colometry-canon l.2035: "a split default".

This conflicts with existing canon, not with w75 (atu-method). The flag removes it from the join set.

**The rule.** The flag removes *insomuch* only when *that* directly follows it.
- *insomuch as* ('since') is a different word and stays where it was.
- Calibration case: 2 Ne 9:15. The parse also hands that clause the frame's own *that*, so a set test could not tell the two apart.

**Calibration** (in `calibrate_new`):
- Alma 17:37 must break before "insomuch that they began";
- 2 Ne 9:15 ("insomuch as") must lay out exactly as with the flag off.

The default output is byte-identical (both bands, diffed).

**Against the flag-off run:**

| band | verses | breaks added | breaks removed |
|---|---|---|---|
| oral | 15 | 15 | 0 |
| silent | 8 | 7 | 2 |

- **Oral verses:** Alma 12:13, 17:37, 21:17, 30:53, 51:32, 58:29, 62:51; Hel 1:20, 3:20, 9:18, 14:3; 3 Ne 10:18; 4 Ne 1:27; Mormon 3:7; Ether 8:11.
- **Silent verses:** 1 Ne 16:39, Alma 12:13, 17:37, 62:51, Hel 1:20, 14:3, 3 Ne 10:18, 4 Ne 1:27.
- **The silent removals:**
  - Alma 12:13 loses its "insomuch / that" cut;
  - 1 Ne 16:39 now runs "insomuch that the Lord did bless us again with food, that we did not perish".
- Typical add: "we did beat them, / insomuch that they did return to their own lands again" (Mormon 3:7).

**Skousen** (overridden or pinned verses left out):
- oral: 14 compared, 13 toward / 1 away;
- silent: 8 compared, 9 breaks, 9 toward / 0 away.

**The one away is a defect the flag exposes, not one it makes: Alma 30:53.**
- The new layout reads "even until I had much success, insomuch that I / verily believed that they were true;".
- The break before *verily* is an **S-c disjunct seam** (seam_probe's *verily* opener). The m105 bare-pronoun bar does not stop a break there: "I" is left at a line's end before its verb.
- This is an m105 detector gap. It is recorded below for its own fix, which needs the two-lens audit.

**Other defects seen on the way** (none from this flag):
- **Hel 14:3** keeps a generator break "no darkness, insomuch / that it shall appear". seam_sim never tests the generator's breaks (the w65 basis list's no-ruling row, and the wiki's work order).
- **The a73 frame test matches only "it came to pass".** An early version of this flag, which also caught *insomuch as*, split 2 Ne 9:15 as "And it shall come to pass / that when …". "it shall come to pass" passes the bar unseen.

Default off. To both lenses.
