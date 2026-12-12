# Stage 13 — Primary 30-day Prescribed-Track Temperature Sensitivity

**Date:** 2026-12-10

**Status:** COMPLETED — primary fixed-track arm, partial scenario grid; overall
Stage 13 remains ACTIVE.

**Classification:** B — sensitivity of the current working model; not
observational validation.

**Run source commit:** `79c4e8b78fa825a00a1b0094832a00e16d3c8ba5`; the worktree
was dirty. The executable SHA-256 is recorded in the local run manifest.

## DONE

- Completed the six-case, 30-day primary arm using prescribed Stage 12.20
  trajectories at 100³/1 m resolution and `dt=3600 s`.
- Passed all six zero-offset reproduction controls.
- Completed 21 valid perturbed runs. Three cooling scenarios were rejected by
  the model's profile freezing-point guard and are excluded from response
  metrics.
- Produced manifest-driven summary evidence and seven figures, including two
  matched 3-D snapshot comparisons. The primary arm's scope is complete as
  executed; the missing cooling cells were not silently filled or clipped.

## CHANGED

- Added manifest-driven analysis and figure generation in
  `python/analysis/stage13_primary_matrix.py`, with focused checks in
  `python/tests/test_stage13_primary_matrix.py`.
- Added the curated 30-run summary, QA record, and provenance extract under
  `evidence/`, plus figures under `figures/primary_30d/`.
- Updated the active Stage 13 plan and project status indexes. No submitted
  MCOI material, calculations, CSVs, scripts, or expert-review documents were
  changed.

## Study design and reproduction

For each of the six Stage 12.20 cases, the primary arm replayed the saved
30-day position and velocity path while applying a uniform ocean-temperature
offset to the GLORYS profile. The levels were
`ΔT = 0, ±0.05, ±0.10 °C`; salinity, currents, atmosphere, sea-ice forcing,
model constants, and the prescribed trajectory were otherwise held fixed.
ERA5 was sampled at the prescribed position. The runs used
`--strict-ocean --stop-on-grounding --prescribed_trajectory --track-atmosphere`,
`VOXEL_ENABLED=true`, `VOXEL_PHI_CONN=0.3`,
`VOXEL_CONNECTIVITY_HOURS=6`, and waves/Stokes drift disabled. Each output
contains the initial state plus 720 hourly steps. In prescribed mode,
`--stop-on-grounding` does not truncate the saved baseline track.

This is a fixed-track counterfactual, not a drift prediction. The iceberg's
mass, geometry, and draft remain prognostic, so the sampled ocean fields at
draft may change as the iceberg responds. The model remains offline and
one-way; these runs are neither a climate projection nor observational
validation.

All six zero-offset runs completed 721 records through day 30 and passed the
runner's comparison against the corresponding Stage 12.20 outputs. Time, mass,
draft, at-draft temperature/salinity, and the compared loss diagnostics matched
exactly except for a maximum basal-loss difference of **0.015625 kg** in
NZ_A 2024, below the frozen **0.02 kg** reproduction tolerance. The prescribed
latitude/longitude, time, ERA5 temperature/winds, and sea-ice concentration
were identical across each valid offset pair. At the initial sample, the
at-draft temperature offset matched the requested value to within
`8.35×10⁻⁸ °C`.

## Matrix completeness and invalid cooling cells

The canonical manifest is the local, gitignored
`data/validation/stage13/primary_30d_v2/run_manifest.json`. It records all
30 case/offset combinations: **27 COMPLETE** (six controls plus 21 valid
perturbations) and **3 INVALID_COOLING_TF**. There were no failed or timed-out
valid runs. The runner's overall status is
`PARTIAL_WITH_INVALID_OR_FAILED_RUNS` because invalid cooling candidates are
retained as rejected entries, not because the controls or remaining runs
failed.

| Case | `ΔT` [°C] | First rejected depth [m] | `T_new` [°C] | `Tf(S,p)` [°C] | `T_new−Tf` [°C] |
| --- | ---: | ---: | ---: | ---: | ---: |
| FJL_A 2020 | −0.10 | 0.49402 | −1.89550 | −1.89467 | −0.00083 |
| FJL_A 2024 | −0.05 | 0.49402 | −1.87370 | −1.87340 | −0.00030 |
| FJL_A 2024 | −0.10 | 0.49402 | −1.89293 | −1.89179 | −0.00114 |

These runs stopped before producing NetCDF results and are not melt responses.
At-draft margins in the **valid output runs** remained positive
(0.250–1.954 °C); that at-draft diagnostic alone would not have caught the
profile-level failures above. Therefore `−0.05 °C` is valid for five of six
cases and `−0.10 °C` for four of six. No complete common five-level cooling
matrix exists across all six cases.

## Paired day-30 mass response

The table gives the change in final mass relative to that case's zero-offset
control. **Positive values mean more mass retained; negative values mean less
mass retained.** Values are paired by case, not pooled as independent
replicates.

| Case | Control mass loss [%] | `−0.10 °C` [10³ t] | `−0.05 °C` [10³ t] | `+0.05 °C` [10³ t] | `+0.10 °C` [10³ t] |
| --- | ---: | ---: | ---: | ---: | ---: |
| FJL_A 2020 | 18.379 | INVALID | +7.387 | −6.674 | −13.519 |
| NZ_A 2020 | 38.289 | +7.572 | +4.528 | −8.790 | −18.019 |
| NZ_B 2020 | 17.541 | +14.506 | +7.248 | −7.969 | −15.681 |
| FJL_A 2024 | 19.172 | INVALID | INVALID | −6.077 | −11.462 |
| NZ_A 2024 | 47.602 | +11.949 | +7.951 | −5.770 | −20.428 |
| NZ_B 2024 | 25.366 | +10.946 | +5.211 | −8.509 | −19.274 |

For the valid pairs, cooling retained more mass than the control and warming
retained less. The case-specific day-30 retention changes range from **+4.528
to +7.951 thousand t** at `−0.05 °C`, **+7.572 to +14.506 thousand t** at
`−0.10 °C`, **−5.770 to −8.790 thousand t** at `+0.05 °C`, and **−11.462 to
−20.428 thousand t** at `+0.10 °C` (1 thousand t = 10³ t = 10⁶ kg). These
ranges describe the tested cases only; they are not regional population
estimates.

Control runs lost 17.54–47.60% of initial mass over 30 days. No valid run
reached `t50` or `t90`; even the largest loss was 49.8465% at NZ_A 2024 with
`+0.10 °C`. Thus this matrix does not establish a lifetime response.

Basal losses were 39.733–104.534 thousand t and lateral losses 94.354–345.144
thousand t. Surface mass loss and calving were zero in all valid 30-day runs;
recorded flush/removal mass was 1.133–3.848 thousand t. At-draft thermal
forcing was recomputed from the output `ocean_T_draft`, salinity mass fraction,
and draft using the
implemented `ocean_freezing_point` relation in `src/iceberg_types.f90`; the
valid-run mean forcing ranged from 1.137 to 3.074 °C.
GLORYS `thetao` is potential temperature; the diagnostic follows the model's
implemented comparison convention and does not apply a separate
potential-to-in-situ temperature conversion.

## Energy and mass diagnostics

Across valid runs, the maximum absolute energy-ledger residual was
0.028–0.878% of the cumulative latent term; the maximum absolute mass
residual was 61.3 kg. These are internal diagnostics, not independent
validation of the thermodynamic model. The exact per-run values are in
[`evidence/stage13_primary_30d_summary.csv`](evidence/stage13_primary_30d_summary.csv);
the curated run metadata and artifact hashes are in
[`evidence/stage13_primary_30d_provenance.json`](evidence/stage13_primary_30d_provenance.json).

## Figures

- [30-day remaining-mass curves](figures/primary_30d/mass_curves_30d.png)
- [Paired day-30 mass response](figures/primary_30d/paired_mass_response_30d.png)
- [Thermal forcing at draft](figures/primary_30d/thermal_forcing_at_draft_30d.png)
- [Basal/lateral melt-component response](figures/primary_30d/melt_components_response_30d.png)
- [Maximum energy-ledger residual](figures/primary_30d/energy_residual_30d.png)
- [NZ_A 2024 matched 3-D ice-fraction snapshots](figures/primary_30d/NZ_A_2024_phi_3d_comparison.png)
- [NZ_A 2024 matched 3-D ice-surface-temperature snapshots](figures/primary_30d/NZ_A_2024_temperature_3d_comparison.png)

The two 3-D panels compare the valid `−0.10/0/+0.10 °C` NZ_A 2024 cases at
their stored day 0, approximately day 15, and day 30 snapshots. They are an
illustrative geometry/thermal comparison, not a lifetime figure or a summary
of all six cases.

Tracks are not plotted as a sensitivity outcome because the primary arm
prescribes the same paths for every valid offset; their zero difference is
instead checked in the QA record.

## DIAGNOSTICS AND PROVENANCE

Two local batch directories, `primary_30d_v1` and `primary_30d_v2`, contain
overlapping execution windows on 2026-12-10. Their run keys, statuses,
summaries, and non-log output SHA-256 values are identical; v2 is the canonical
batch and v1 is a duplicate execution, **not an independent replicate**. No
results are pooled across those directories.

The original runner manifest recorded forcing paths and sizes but not
reanalysis input checksums. A separate local-only
`data/validation/stage13/primary_30d_v2/provenance_supplement.json` records
post-run SHA-256 checksums for the GLORYS12, ERA5, grid, static, trajectory,
and exported-track inputs; all listed input mtimes precede the matrix window.
It also verifies the sizes of all output artifacts and rechecks the hashes of
111 non-snapshot output files. The 27 large voxel snapshot files were checked
for path and size; their recorded hashes match between the duplicate manifests
but were not recomputed after the run. The supplement is gitignored with the
rest of `data/validation/stage13/`.

The tracked
[`curated provenance extract`](evidence/stage13_primary_30d_provenance.json)
retains the run statuses, summaries, artifact SHA-256 values, source commit,
executable hash, and hashes of the local provenance records without copying
the raw NetCDF outputs into the archive.

The Timonov poster is used only as context for the six Stage 12.20 100 m
free-drift source cases; this Stage 13 primary arm replays prescribed paths.
The submitted MCOI material describes the distinct Stage 12.18 50 m
grounded-in-place series. No MCOI calculations, figures, scripts, CSV files,
submitted text, conference forms, or expert-review materials were revised.
Stage 13 does not reproduce the MCOI layer-specific `±0.5/±1/±2 °C` proposal.

## PHYSICS

No equation, melt coefficient, model constant, or production default changed
in this sensitivity matrix. The experiment changes only the prescribed ocean
temperature field and excludes cooling cases when any sampled wet profile
crosses the model-consistent `Tf(S,p)` guard.

## ASSUMPTIONS AND LIMITATIONS

- The six model-generated Stage 12.20 trajectories have different stop causes
  and durations; prescribed replay isolates thermal response on those paths,
  not free drift.
- The six cases are not six independent regional replicates.
- The matrix covers only the first 30 days and does not resolve `t50`/`t90`.
- The 100³ model remains subject to its documented resolution and physics
  limitations. This is not a climate projection, an observational validation,
  or a production-validated prognostic ocean.
- The common cooling design is incomplete because three candidates failed
  `Tf`; no smaller shared cooling level was run.
- The optional free-drift response arm has not been run.

## TESTS

- `python python/tests/test_stage13_primary_matrix.py` — 4 checks, 0 errors.
- Manifest-driven analysis read all 27 completed NetCDF/energy outputs and
  verified the six zero-control gates, fixed-track/atmosphere invariants,
  requested initial temperature offsets, and 30-day record coverage.
- The [QA record](evidence/stage13_primary_30d_qa.json) retains status counts,
  invalid cases, and invariant-field checks.
- `scripts/check_docs_links.py` — 331 local links checked, 0 broken;
  `git diff --check` — clean.

## TODO UPDATED

The active Stage 13 plan and issue index record the partial cooling coverage
and deferred free-drift arm. The Stage 13 archive indexes this completed
primary-arm report without closing the overall Stage 13 study.

## GIT

The report and its evidence/figures were archived in commit `85d0d3b`; a
follow-up commit corrected mass units and figure labels. Raw run outputs and the
provenance supplement remain under the gitignored `data/validation/stage13/`.

## NEXT

Stage 13 remains active. The track-end lifetime arm is complete and reported
in [`stage13_track_end_lifetime_extension.md`](stage13_track_end_lifetime_extension.md);
it extends the same cases to their exact Stage 12.20 endpoints under D-86/D-87.
Any reduced common cooling level or optional free-drift arm requires a
separately approved follow-up design and the same profile freezing-point gate.
