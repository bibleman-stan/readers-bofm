# Gold-yardstick score — rules alone, decisions OFF vs ON

Gold: `private\substrate\emode-substrate\bofm-atu-gold-yardstick.json` (177 verses; 177 scored). Hand-pins are not consulted. *Over-split* = breaks the rules make that the gold does not; *over-merge* = gold breaks the rules miss. F1 combines both (1.0 = perfect).

Verses whose lines the decisions change: 60.

| genre | F1 OFF | F1 ON | over-split OFF → ON | over-merge OFF → ON |
|---|---:|---:|---:|---:|
| ALL | 0.727 | 0.764 | 64 → 74 | 165 → 134 |
| CHRIST-DISCOURSE | 0.667 | 0.667 | 2 → 0 | 2 → 3 |
| COVENANT | 0.640 | 0.786 | 3 → 3 | 15 → 9 |
| DOCTRINAL | 0.690 | 0.710 | 3 → 4 | 6 → 5 |
| ISAIAH-QUOTE | 0.545 | 0.545 | 4 → 4 | 1 → 1 |
| LITURGICAL | 0.758 | 0.743 | 7 → 10 | 9 → 8 |
| NARRATIVE | 0.809 | 0.851 | 2 → 1 | 7 → 6 |
| SERMON | 0.697 | 0.693 | 27 → 32 | 32 → 30 |
| SPRAY_PARALLEL_STACK | 0.746 | 0.797 | 16 → 20 | 93 → 72 |
