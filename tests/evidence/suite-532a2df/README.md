# The whole suite on the fix branch, 532a2df (F61, F79, F81, F83, F84; live 1d343e2 merged in)

`bash tests/run.sh 532a2df origin/main` (origin/main = 1d343e2), 2026-12-24 12:33-13:30, the machine to itself (ClPipe
paused). All 25 tests passed, the new `moves-mix` group (ClAM's 48 mixed walks) among them. `suite.log` is the run, each
`.txt` a test's output. Closest to the 600 s limit: moves-late-verse 509 s, verse-address 465 s (its F83 and F84 cases are new).
F84's own runs are in `../f84/`.
