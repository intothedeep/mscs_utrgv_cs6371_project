# SW screen memo (template)

- Status: TEMPLATE. Written 2026-11-17, while the SW runs were in progress. No outcome is known.
- Every `{...}` is a key path in `results/real/SW/SW_verdict.json`. Fill it from that file only (`rules/answering.md` §3).
- Criteria: `prereg/step2_screen.json`. Script: `results/real/SW/sw_verdict.py`.
- On `state` = `no_verdict`, fill sections 1 to 4.
- On `state` = `PASS` or `FAIL`, fill sections 1 to 3, 5 and 6. Section 5.3 is for `FAIL` arms only.

## 1. Conclusion

On `no_verdict`, write this line:

**State: `{state}`. Reasons: `{no_verdict_reasons}`.**

On `PASS` or `FAIL`, write this line:

**State: `{state}`. Winner: `{winner}`. Fail signature: `{fail_signature}`. K1 signature: `{K1_signature}`.**

- Action from the criteria file (`PASS` or `FAIL` only): `{action}`.

## 2. Why this screen ran

- Question: which out-leg attribute set, if any, is fixed in every S2 qmap config (criteria `serves`).
- Screen on tuning seeds 1001 to 1030 (D-022). No improvement is claimed from it.

## 3. Data used

| Item | Key |
| --- | --- |
| Usable cells | `{gate.n_cells_usable}` of `{gate.n_cells_expected}` |
| Code commit | `{gate.code_commit}` |
| Check results | `{gate.checker.counts}` |
| Criteria sha256 | `{criteria_sha256}` |
| Script sha256 | `{script_sha256}` |
| runs.csv sha256 | `{runs_csv_sha256}` |

## 4. No-verdict root cause (state `no_verdict` only)

- Fired states, in the file's order: `{no_verdict_reasons}`.
- Detail per state: `{gate.details.<state>}`.
- Counter sources: `{gate.counters.sources}`. Differences: `{gate.counters.manifest_vs_stdout_differences}`.
- Switch detail: `{gate.switch.<arm>}`.

| Fired state | Detail key | Root cause | Fix, under `no_verdict_states.rule` |
| --- | --- | --- | --- |
| `{no_verdict_reasons[i]}` | `{gate.details.<state>}` | to fill | to fill |

## 5. Per-arm result (state `PASS` or `FAIL`)

### 5.1 Lines

| Distribution | sigma cpfa | Line (minus) |
| --- | --- | --- |
| random | `{lines.sigma_cpfa.random}` | `{lines.delta_d_SW.random}` |
| powerlaw | `{lines.sigma_cpfa.powerlaw}` | `{lines.delta_d_SW.powerlaw}` |
| clustered | `{lines.sigma_cpfa.clustered}` | `{lines.delta_d_SW.clustered}` |

- Preview, never the line: `{report_only.delta_random_preview.delta_random_T7}`.

### 5.2 C1 to C3 per tactic arm

Write one row per arm in `qmap-sw`, `qmap-sw1`, `qmap-arr` and `qmap-t7b`.

| Arm | C1 delta | C1 95 % interval | C2 powerlaw | C2 clustered | C3 p powerlaw | C3 p clustered | Verdict |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `<arm>` | `{arms.<arm>.C1.delta}` | `{arms.<arm>.C1.ci}` | `{arms.<arm>.C2.per_distribution.powerlaw.delta}` | `{arms.<arm>.C2.per_distribution.clustered.delta}` | `{arms.<arm>.C3.per_distribution.powerlaw.p}` | `{arms.<arm>.C3.per_distribution.clustered.p}` | `{arms.<arm>.arm_verdict}` |

- Near-line flags, reported and never decisive: `{arms.<arm>.C1.near_line}`, `{arms.<arm>.C2.per_distribution.<d>.near_line}`.
- Pick: `{passing_arms}`, `score_3d` = `{arms.<arm>.score_3d}`, ties `{tied_at_best}`.

### 5.3 Root cause per failed arm (repo-root `CLAUDE.md`, 2026-11-11)

| Arm | Failed check | Distribution | Root cause | Evidence key |
| --- | --- | --- | --- | --- |
| `<arm>` | `{arms.<arm>.failed_conditions}` | `{arms.<arm>.failed_where}` | to fill from section 6 | to fill |

## 6. Report-only readings (no threshold, no verdict)

| Reading | Key |
| --- | --- |
| Trip table per arm | `{report_only.trip_readings.per_arm.<arm>.<d>}` |
| Booked s per trip | `{...per_arm.<arm>.<d>.booked_s_per_trip}` |
| Items per trip | `{...per_arm.<arm>.<d>.items_per_trip}` |
| Leg 1 and leg 2 of find trips | `{...per_arm.<arm>.<d>.legs_by_kind}` |
| Switches per trip | `{...per_arm.<arm>.<d>.counters.n_switch_on_travel_per_trip}` |
| Share of map trips that arrive | `{...per_arm.<arm>.<d>.counters.n_map_arrivals_over_map_trips}` |
| Out-leg s per arrival | `{...per_arm.<arm>.<d>.counters.mean_outleg_s_per_arrival}` |
| Travel pickups per run | `{...per_arm.<arm>.<d>.counters.n_travel_pickups_per_run}` |
| Give-ups per run | `{...per_arm.<arm>.<d>.n_giveup_mean}` |
| Collapse count | `{report_only.collapse_count.<d>.flagged_runs}` |
| C3 b and c per arm | `{arms.<arm>.C3.per_distribution.<d>.b}`, `{arms.<arm>.C3.per_distribution.<d>.c}` |
| T7 reproduction | `{report_only.t7_reproduction.<arm>.pairs_equal}`, `{...pairs_differ}` |
| Contrasts vs `qmap-ref` | `SW_contrasts.csv` rows with `kind` = `report_only` |

- Trip labels: `map_reached0` is a travel pickup in `qmap-t7b` and a switch in `qmap-sw` and `qmap-sw1`. Read it per arm.
- A report-only block with an `error` key failed in the script. The verdict is not affected.

## 7. Reproduction note (M4 review N4, 2026-11-17)

- `sw_verdict.py` does not reproduce on today's tree. It needs the `runs.csv` of its commit.
- Input it needs: `results/real/runs.csv` at commit `c19a621` (`git show c19a621:results/real/runs.csv`).
- Put that file in place on a scratchpad copy. Do not edit the repo.
- With it, a scratchpad re-run gave byte-equal `SW_verdict.json` and `SW_contrasts.csv` (2 of 2).
- Source: `results/reviews/M4_gate.md` check 5 and item N4.

## 8. Dirty first S0v2 pass (M4 review N7, 2026-11-17)

- `results/real/SW/run_log.txt` line 1 starts the 05:07 S0v2 pass on v6. The line does not say the tree was dirty.
- That pass ran before the v6 commit, so its manifests have `git_dirty` 1 (`STATUS.md:116`).
- Its folder is `x_runs_archive/S0v2_v6dirty`. Its result is `x_invariance_v6dirty.json`.
- The clean S0v2 re-run is at commit `c2ff72c`, `git_dirty` 0 (`STATUS.md:117`).
- The run log stays as written. This note is the correction.
- Source: `results/reviews/M4_gate.md` check 7 and item N7.
