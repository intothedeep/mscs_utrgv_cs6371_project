# M1 gate cycle 2: root cause of the ISSUE

- Review: `M1_gate.md` "Cycle 2 (2026-11-16)". Verdict ISSUE. K1 fired (2 cycles, no PASS, approach 0).
- Cycle-1 blockers B1 to B4 were closed in code. The cycle-2 blockers are C1 and C2.

## C1: gate run order and log form (main session)

| What happened | Evidence | Cause |
| --- | --- | --- |
| `report.py` ran before `invariance.py`, `--headroom` and `--bench` | `results/mock/mvp1/gate_log.txt` lines 32 and 43 to 57 | The main session wrote its own gate script. It did not copy the order of `M1_recover_architect.md` §6 step 3 (items 4 to 9 before 11) |
| Stages 4 and 5 were saved as "skipped" | `stage_4_invariance_MOCK.html`, `stage_5_headroom_MOCK.html` | Same cause: their inputs did not exist yet when `report.py` ran |
| Log lines were cut at 220 characters, without the `OMP_NUM_THREADS=1 timeout 300` form | `gate_log.txt` lines 75 to 89 | The script piped FAIL lines through `cut -c1-220` and logged the command without its environment prefix |
| `STATUS.md` said "exits 1 to 12 pass" | `STATUS.md` line 64 | The main session read exit codes only, not the saved stage pages |

## C2: overlapping x labels (developer)

- `fig_stage_mock_runs_MOCK.png` and `fig_stage_collect_MOCK.png` overlap at `S2 qmap-s2c90` and `S2 qmap-s2c91`. The fix belongs in `tools/report_common.py` `bar_figure`.
- The main session rendered only `index.html` and stage 7. It did not open every stage page.

## Fix (approach 1, D-042)

1. The gate script copies architect §6 step 3 items 0 to 11 in order. It logs every command in its full form and never cuts output.
2. The main session renders every stage page and reads each screenshot before writing a pass line.
3. A developer fixes C2 and the non-blocking N11 and N13.
