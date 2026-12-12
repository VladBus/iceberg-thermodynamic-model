# Stage 12 — Voxel Iceberg on Reanalysis Forcing

Stage 12 was **closed with documented limitations on 2026-12-10**. This
directory stores its completed reports, curated evidence, and
[closeout/handoff record](stage12_closeout.md); unfinished Stage 13 work lives
in `docs/validation/`. The report set runs through 12.22d. The acquisition
manifests remain in `docs/validation/` as canonical Stage 12 provenance.
Controlled ocean-temperature sensitivity against the six 2020/2024 references
was not run in Stage 12 and is transferred to
[Stage 13](../../../validation/stage13_ocean_temperature_sensitivity_plan.md).
Thesis and publication work continues across stages.

> **Path note:** older planning notes in this directory preserve their original
> wording and paths. Use this README and `docs/validation/INDEX.md` for current
> locations and work status.

## Completed reports

| Stage | Report | Main result |
| --- | --- | --- |
| 12.1 | [`stage12.1_glorys12_validation.md`](stage12.1_glorys12_validation.md) | GLORYS12 Barents reconnaissance |
| 12.2 | [`stage12.2_reanalysis_reader.md`](stage12.2_reanalysis_reader.md) | Reanalysis reader and ocean provider |
| 12.3 | [`stage12.3_voxel_thermal_core.md`](stage12.3_voxel_thermal_core.md) | Voxel thermal core |
| 12.4 | [`stage12.4_crank_nicolson_stefan.md`](stage12.4_crank_nicolson_stefan.md) | Crank–Nicolson and three-equation interface |
| 12.5 | [`stage12.5_voxel_geometry_drift.md`](stage12.5_voxel_geometry_drift.md) | Voxel geometry drives iceberg drift |
| 12.6a | [`stage12.6a_drift_latlon_iceberg_run.md`](stage12.6a_drift_latlon_iceberg_run.md) | Latitude/longitude drift and `iceberg_run` |
| 12.6b | [`stage12.6b_wave_erosion.md`](stage12.6b_wave_erosion.md) | Wave erosion and optional Stokes drift |
| 12.7.audit | [`stage12.7.audit_voxel_melt.md`](stage12.7.audit_voxel_melt.md) | Voxel geometry/mass mapping audit |
| 12.7a | [`stage12.7a_enderlin23_hindcast.md`](stage12.7a_enderlin23_hindcast.md) | Prescribed Enderlin23 hindcast |
| 12.7b | [`stage12.7b_autonomous_air.md`](stage12.7b_autonomous_air.md) | Autonomous voxel air balance |
| 12.7c | [`stage12.7c_free_convection.md`](stage12.7c_free_convection.md) | Free-convection closure and remaining deficit |
| 12.8 | [`stage12.8_barents2020_matrix.md`](stage12.8_barents2020_matrix.md) | Exploratory 24-run Barents matrix with fallback forcing |
| 12.9a | [`stage12.9a_daily_forcing_acquisition.md`](stage12.9a_daily_forcing_acquisition.md) | Completed 24-month ERA5/GLORYS/WAM acquisition with provenance |
| 12.10 | [`stage12.10_voxel_thermodynamics_improvement.md`](stage12.10_voxel_thermodynamics_improvement.md) | Face-specific thermal BCs, cavity classification, 3D output and short real-data experiments |
| 12.11 | [`stage12.11_final_audit_2020_2024.md`](stage12.11_final_audit_2020_2024.md) | Final audit, visualization/freeboard corrections, data audit and 2020/2024 readiness |
| 12.12 | [`stage12.12_resolution_geometry_audit.md`](stage12.12_resolution_geometry_audit.md) | Resolution recovery, geometry correction, voxel/prism audit and fallback transparency |
| 12.13 | [`stage12.13_voxel_prism_convergence_annual_readiness.md`](stage12.13_voxel_prism_convergence_annual_readiness.md) | Voxel-authoritative prism sync, vertical compaction, convergence/sensitivity audit, palettes/S plots and no annual promotion |
| 12.14 | [`stage12.14_hindcast_convergence_annual_100cube.md`](stage12.14_hindcast_convergence_annual_100cube.md) | Enderlin blocked by missing site data; Richardson p=0.711; 100^3 2020/2024 strict-ocean 365-day runs; footprint/energy diagnostics |
| 12.15 | [`stage12.15_enderlin_current_and_drift_maps.md`](stage12.15_enderlin_current_and_drift_maps.md) | Current-code Enderlin 190/190; 2020/2024 drift maps; force-diagnostic CSV. The 12.15 metrics are superseded for validation by 12.22 (median 0.5437 after the 910 density correction) |
| 12.16 | [`stage12.16_drift_diagnostics_ensemble_energy.md`](stage12.16_drift_diagnostics_ensemble_energy.md) | Drift-force audit (superseded drift conclusion), Enderlin baselines, 12-start 2024 ensemble, layer-resolved drag, energy ledger |
| 12.17 | [`stage12.17_final_runs_and_figures.md`](stage12.17_final_runs_and_figures.md) | Literature form/skin drag, stable semi-implicit drag, final 100^3 2020/2024 runs and thesis figures |
| 12.18 | [`stage12.18_final_runs_and_figures.md`](stage12.18_final_runs_and_figures.md) | 12-run 50 m final matrix, grounded-in-place mode, corrected 3D/GIF/map figures |
| 12.19 | [`stage12.19_calved_geometry_reference_runs.md`](stage12.19_calved_geometry_reference_runs.md) | Connected-component calving, main-body hydrostatics/energy closure, Stage 2 figures, offline drift/melt maps, six 100³ 2020 references |
| 12.20 | [`stage12.20_phi_conn_and_start_selection.md`](stage12.20_phi_conn_and_start_selection.md) | `phi_conn=0.3`, 50³ controls, Svalbard negative start result, six coastal 100³ 2020/2024 references with snapshots and full figure set |
| 12.21 | [`stage12.21_forcing_figures.md`](stage12.21_forcing_figures.md) | English forcing/region figures from existing ERA5/GLORYS12; publication-layout audit complete; no model runs |
| 12.22 | [`stage12.22_enderlin_taylor_bias.md`](stage12.22_enderlin_taylor_bias.md) | Enderlin23 independent-case Taylor/bias validation; 190 cases, 7 groups; median ratio 0.5437 after the 12.22a density correction; no calibration or model runs |
| Closeout | [`stage12_closeout.md`](stage12_closeout.md) | Formal Stage 12 scope closure with documented limitations and Stage 13 handoff |

The 12.8 drift and lifetime results are lower bounds from monthly GLORYS and
constant-atmosphere fallbacks; they are not daily-forcing validation. Stage
12.20 contains daily-forcing model reference trajectories, but they are not
validated predictions or a quantitative daily-forcing skill assessment.

## Evidence and figures

- `evidence/` — Stage 12.7 and 12.8 manifests, result tables, and summaries.
- `evidence/stage12.16/` — drift test log, Enderlin baseline/correlation/site tables, ensemble CSV/JSON, and energy/footprint closure JSONs (Stage 12.16).
- `evidence/stage12.17/` — drag test log, Ca/Cw sensitivity, 30-day site screening, run estimate and final-run summary (Stage 12.17).
- `evidence/stage12.18/` — 12-run summary, site manifest, grounded-event example, drift test and run estimate (Stage 12.18).
- `evidence/stage12.19/` — Stage 2 fixed-case checks, Stage 3 diagnostics, Stage 4 selection/screening and six-run summary (Stage 12.19).
- `figures/stage12.20/final/` — six coastal 100³ runs, two 50³ controls, 3D snapshots, profiles, time series, GIFs, tracks, common map/curves/table, and a separate controls figure (Stage 12.20).
- `figures/enderlin23/` — plots from Stage 12.7a.
- `figures/barents2020/` — plots from Stage 12.8.
- `figures/voxel_demo/` — spatial fields and diagnostics from Stage 12.10.
- `figures/stage12.11/` — control and annual diagnostics for 2020/2024 (Stage 12.11).
- `figures/stage12.12/` — resolution convergence, 100^3 fields and voxel/prism consistency (Stage 12.12).
- `figures/stage12.13/` — updated palettes, salinity/cut-away, face profiles, convergence and prism-sync diagnostics (Stage 12.13).
- `figures/stage12.14/` — 100^3 annual fields, convergence, face profiles and footprint diagnostics (Stage 12.14).
- `figures/stage12.15/` — current-code Enderlin scatter/metrics and 2020/2024 drift/melt maps (Stage 12.15).
- `figures/stage12.16/` — Enderlin ratio drivers and 2024 12-start ensemble maps (Stage 12.16; drift conclusion superseded).
- `figures/stage12.17/` — final-run tracks, time series, 3D snapshots/GIFs and summary maps (Stage 12.17).
- `figures/stage12.18/` — 12-run 50 m tracks, time series, corrected 3D snapshots/GIFs and 2020/2024 summary map (Stage 12.18).
- `figures/stage12.19/` — Stage 2 3×5 matrix/profiles/GIFs, Stage 3 drift/melt maps, Stage 4 100³ summary (Stage 12.19).
- `STAGE12_PREPARATION.md` and `transition_analysis.md` — archived planning
  records, not active work plans.

## Stage 12 status and handoff

**CLOSED WITH DOCUMENTED LIMITATIONS (2026-12-10).** Stage 12.22d closed the
documentation consolidation; this closeout record now closes the stage scope.
It does not claim production validation or close the open scientific issues
listed in `KNOWN_ISSUES.md`.

The controlled ocean-temperature sensitivity experiment remains unrun and is
now Stage 13 work. See the [active plan](../../../validation/stage13_ocean_temperature_sensitivity_plan.md)
and [`docs/validation/INDEX.md`](../../../validation/INDEX.md).

**12.20 status (CLOSED 2026-11-17, with limitations):** `VOXEL_PHI_CONN=0.3` is the
default. Six coastal 100³ 2020/2024 references with 10-day snapshots were produced:
FJL_A 2020 (323.8 d, melted), NZ_A 2020 (63.1 d, strict), NZ_B 2020 (161.0 d,
grounded), FJL_A 2024 (117.5 d, strict), NZ_A 2024 (197.1 d, grounded) and
NZ_B 2024 (49.8 d, strict). All three points are identical in both years:
80.5N 45E, 75N 53.583E and 78N 55E. Six exploratory Barents open-water runs
were excluded from the final coastal set. Svalbard has no valid 100³ start in
5–25°E: shelf grounding or strict-ocean; this is a negative result, not
substituted. The FJL2 2024 horizontal overhang is accepted as a known
limitation (D-82); t50/t90 are primary metrics. See
[`stage12.20_phi_conn_and_start_selection.md`](stage12.20_phi_conn_and_start_selection.md).

Stage 12.9 acquisition provenance:

| Workstream | Status |
| --- | --- |
| 12.9a Daily-forcing acquisition | **COMPLETE (2026-11-07)**; 24/24 months for ERA5, GLORYS12, and WAM. No further downloads are needed. |
| Thesis/publication synthesis | Continues across stages; not a Stage 12 closeout gate. Stage 12.8 results remain exploratory, not daily-forcing validation. |

**12.11 audit status:** the 2020 annual run is a 365-day run with 3,154
land/no-data forcing fallback warnings; the 2024 run melts out at 268.8 days.
Neither is a publication-quality full-year comparison. See
[`stage12.11_final_audit_2020_2024.md`](stage12.11_final_audit_2020_2024.md).

**12.12 audit status:** the 1 m / 100^3 science grid is restored as the target;
8^3 is a test grid only. The 100^3 30-day test took 480 s and 799 MB RSS, but
resolution is not fully converged and no annual 100^3 run was performed. See
[`stage12.12_resolution_geometry_audit.md`](stage12.12_resolution_geometry_audit.md).

**12.13 audit status:** voxel/prism mass and draft/freeboard are synchronized; the
100^3 30-day run took about 495 s and 782 MB RSS. The 70^3 30-day mass loss
differs from 100^3 by 1.04%, so no lower resolution meets <1%. The 2020/2024
annual runs were **not** promoted; the 2020 fallback-free candidate is
`78N, 30E` in short tests, but no annual run was made. See
[`stage12.13_voxel_prism_convergence_annual_readiness.md`](stage12.13_voxel_prism_convergence_annual_readiness.md).

**12.14 audit status:** Enderlin rerun is blocked by absent Antarctic site forcing; 30-day order is `p=0.711` with a `3.75%` 100^3 error; 100^3 2020/2024 strict-ocean runs reached 365.0 d of requested 366 d with no fallback. See [`stage12.14_hindcast_convergence_annual_100cube.md`](stage12.14_hindcast_convergence_annual_100cube.md).

**12.19 status:** six-face calved-component removal uses the largest connected body for draft/freeboard and hydrostatics; the 50³ control closes mass to −1.29e-8 m0 and the corrected energy ledger to +0.0195% (final; max 0.514%). Stage 2 figures use three 50³ cases; Stage 3 drift and stationary melt are explicitly **offline diagnostics**, not no-thermodynamics model runs. Stage 4 has six 100³ 2020 free-drift references after 60-day screening; five original starts failed, so the replacements are recorded in `evidence/stage12.19/stage4_selection.csv`. Only NZ_A stops at 78.7 d (strict ocean) and NZ_B grounds at 161 d; the other four melt out. See [`stage12.19_calved_geometry_reference_runs.md`](stage12.19_calved_geometry_reference_runs.md).

**12.18 status:** twelve 50 m cube runs (50^3 / 1 m, 2 starts per
source × 2020/2024) use `--grounded-in-place`; 6 melt out and 6 reach the end
of forcing. Lifetimes/t99 are 224–366 d / 221–280 d where reached; mass loss
84.6–99.9%. The 3D figures now use metre axes, whole-cube/cut-away rows,
T surface+slices, S_B shell, shared colorbars, and GIFs with date/mass; the
summary map is 2020/2024 × mass loss/t99. See
[`stage12.18_final_runs_and_figures.md`](stage12.18_final_runs_and_figures.md).

**12.17 status:** dynamic drag is split into literature form drag (`Ca=1.3`,
`Cw=0.9`) and skin drag (`2.2e-3`, `5.5e-3`); a semi-implicit linearized
drag/Coriolis update stabilizes `dt=3600 s`. The 100 m cube reaches 1.45–1.47%
of 7/15 m/s wind and 85.5% of a 0.1 m/s current (50 m cube 92.4%). Six final
100^3 2020/2024 runs from Novaya Zemlya, the Svalbard approach, and Franz Josef
Land are grounding/strict-ocean limited: 11–327 days, 9.7–100% mass loss; only
FJL 2020 reaches melt-out (327 d). Figures and evidence are in
`figures/stage12.17/` and `evidence/stage12.17/`. See
[`stage12.17_final_runs_and_figures.md`](stage12.17_final_runs_and_figures.md).

**12.16 status:** the drift audit confirms the wind force is applied and
Coriolis-limited (7/15 m/s analytical test matches the discrete equilibrium;
ensemble mean speeds 0.003–0.026 m/s), not a missing-wind/sea-ice/unit bug.
Twelve 2024 50^3 starts give 26.8–97.0% mass loss for the nine long runs, with
P08/P11 grounding early and P10 leaving ocean data at day 41; only P04 reaches
10% remaining mass (t90 = 311 d). Layer-resolved voxel drag replaces the
prism side-area integral for active voxel runs; the 30-day energy residual is
0.067% (50^3) and 0.664% (100^3) of latent after adding the melted-mass
sensible enthalpy. See
[`stage12.16_drift_diagnostics_ensemble_energy.md`](stage12.16_drift_diagnostics_ensemble_energy.md).

**12.15 status:** with the site forcing present, the Enderlin23 hindcast
completed 190/190 on the current code: median ratio 0.540, mean 1.081,
Spearman 0.156, MAE 0.0287 m/day, bias −0.0219 m/day; median ratios by size
are 1.248 (≤100 m), 0.832 (100–300 m), 0.407 (>300 m). The 8^3 test grid was
used, so this is not a resolution-converged result. The 2020/2024 100^3
trajectories are 192.0/168.2 km with mean speeds 0.00607/0.00532 m/s, the
documented Coriolis-limited drift regime. See
[`stage12.15_enderlin_current_and_drift_maps.md`](stage12.15_enderlin_current_and_drift_maps.md).

Check `docs/validation/INDEX.md` for active work and
`docs/references/reanalysis_data_plan.md` for the data contract.
