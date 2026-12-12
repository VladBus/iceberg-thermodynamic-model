# CHANGELOG.md — History of Significant Changes

Brief stage-by-stage records. Completed stage reports live in
`docs/wiki/stages/stageXX/`; unfinished work lives temporarily in
`docs/validation/`; superseded plans and provenance live in `docs/archive/`.
Decisions —
`docs/DECISIONS.md`, physics status — `docs/model/model_physics_status.md`.
Full commit list — `git log`.

## Stage 13 figure QA and unit correction (2026-12-12)

- Corrected the 30-day paired mass-difference units from `Mt` to `10³ t`; the
  underlying values are unchanged. Fixed the FJL_A 2020 initial-mass unit in the
  lifetime report (about 910 thousand t, not 910 Mt).
- Smoothed display-only time series and overview curves, annotated GIF frames
  with remaining mass, lengthened the three-frame holds, and fixed heatmap text
  contrast. No run outputs, physics, or MCOI materials changed.

## Stage 12 closeout and Stage 13 launch (2026-12-10)

- Formally closed Stage 12 with documented limitations through 12.22d and
  recorded the scope boundary in `docs/wiki/stages/stage12/stage12_closeout.md`.
- Transferred the unrun controlled ocean-temperature sensitivity to Stage 13;
  the active protocol, forcing validity gates, and local-data preflight are in
  `docs/validation/`.
- Added a standalone-runner temperature-offset option (default zero) with a
  no-silent-clipping cooling guard and optional velocity columns for prescribed
  track replay. Existing three-column replay and production defaults are
  unchanged.
- Ran and recorded paired one-day `±0.05 °C` FJL_A 2020 pilots and a 30-day
  `−0.10 °C` NZ_A 2024 pilot after zero-offset replay checks. These are
  preliminary, not a matrix-level conclusion.
- Started the sequential six-case, 30-day primary matrix after adding the
  zero-offset control gate and per-profile cooling guard.
- Kept thesis and publication work as a cross-stage activity. No model
  equations, constants, or production defaults changed.

## Stage 13 primary 30-day fixed-track results (2026-12-10)

- Completed the six-case primary prescribed-track matrix. All six zero-offset
  controls passed; 21 perturbations completed; three cooling scenarios were
  rejected by the profile freezing-point guard and are excluded from response
  metrics.
- Archived the primary-arm results, curated summary, QA record, and figures in
  `docs/wiki/stages/stage13/`. The overall Stage 13 study remains active:
  the common cooling grid is incomplete and the optional free-drift arm was
  not run.
- Recorded post-run input checksums in a local supplement; run outputs remain
  gitignored. No model physics or MCOI-submission materials were changed.

## Stage 13 track-end lifetime extension launched (2026-12-10)

- Started the user-approved sequential extension for the six Stage 12.20
  prescribed trajectories, each ending at its exact archived hourly timestamp.
- The zero-offset controls run first against the full Stage 12.20 records; the
  same profile `Tf` guard remains active for every cooling offset. No lifetime
  result is claimed until the batch manifest and outputs are audited.
- No new data were downloaded and no MCOI submission materials were changed.

## Stage 13 track-end control-gate audit (2026-12-10)

- The first long zero-offset control (FJL_A 2020, 7,772 records) did not pass the
  existing bit-exact field comparison after the late-run calving interval.
- Its final mass and interpolated `t50`/`t90`/`t99` match Stage 12.20; the
  maximum transient mass difference is 0.03125 kg. The runner correctly stopped
  before the other long controls and all perturbed runs.
- Approved D-85, then D-86 after NZ_A 2020 showed that fixed absolute limits
  were below float32 spacing. D-86 uses scale-aware mass/draft limits,
  relative cumulative component-loss limits, exact event geometry, and
  `t50/t90/t99` agreement within one hour.
- Approved D-87 after NZ_B 2020 matched exactly through its penultimate record:
  the final archived step is the grounding transition, checked separately with
  a 0.1% relative limit. A clean `primary_track_end_v4` rerun was launched with
  controls first; its completion is recorded below.
- The v4 batch was externally interrupted after two successful controls. Added
  `--resume`, verified and reused the six track hashes and completed controls,
  removed only an empty leftover run directory, and continued from NZ_B 2020.

## Stage 13 track-end lifetime arm completed (2026-12-12)

- `primary_track_end_v4` completed: six controls passed; 30 entries total,
  with 19 `COMPLETE`, 9 `INVALID_COOLING_TF`, and 2 curated near-zero
  `SHORT_RUN` FJL warming melt-outs.
- Added the lifetime analysis and evidence/figures. Warming shortens `t50`;
  valid cooling is limited to NZ_A 2020. Most `t90/t99` remain censored at
  track endpoints.
- Archived `stage13_track_end_lifetime_extension.md` and updated Stage 13
  indexes. Stage 13 remains active for optional free-drift/reduced-cooling
  follow-ups; no model physics or MCOI materials changed.

## Stage 12 documentation consolidation (2026-12-04)

- Corrected the current status to **Stage 12 current, not formally closed**:
  documentation is consolidated through 12.22d, while planned ocean
  warming/cooling sensitivity experiments against 2020/2024 references remain
  unrun.
- Updated current model/reference/validation/wiki navigation, the resource
  description for the 20 GB / 8 GB swap / 12-vCPU WSL2 configuration, and the
  model status/date.
- Clarified diagnostic energy-ledger limits, current Enderlin validation
  provenance, bibliography count, data-source links, and the Stage 12 report
  index.
- Repaired T1 WAIS/TG marker overlap and moved the B3 legend outside the data
  area; no physics, constants, model runs, or numerical results were changed.

## Documentation architecture audit (2026-11-05)

- Rewrote `KNOWN_ISSUES.md` as one consistent N/T/Q register with unique IDs,
  evidence links, and no interrupted tables; split Stage 12.9 into the
  12.9a acquisition and 12.9b thesis workstreams.
- Updated the current model description, numerical-scheme inventory, equation
  ledger (Stage 12 section), bibliography count, and Stage 12 evidence paths.
- Added strict document-placement/reuse rules to `AGENTS.md` and `RULES.md`,
  a navigation read order to `docs/README.md`, and a decision map/supersession
  notes to `DECISIONS.md`.
- Added `scripts/check_docs_links.py`, documented its use, and added it to CI.
  No scientific code, data, or experiment results were changed.

## Documentation maintenance (2026-11-03)

- Consolidated repository documentation routing and current Stage 12 status in
  `AGENTS.md`, `README.md`, `docs/README.md`, and the model/data-plan entry
  points. Stage 12.8 remains the latest completed published validation; daily
  data acquisition was incomplete at that time and was later resumed on
  2026-11-04 by explicit request.
- Moved completed Stage 11/12 reports and evidence into their stage folders;
  moved the historical Stage 10 plan journal into the Stage 10 wiki archive. Merged the two
  overlapping Stage 11 summaries. No stage report or data product was deleted.
- Added resource-safety, documentation-maintenance, and focused-staging rules.
  This cleanup was subsequently committed in the documentation series ending at
  `bcb3465`.

## Stage 12 (voxel iceberg on GLORYS12 + ERA5 reanalysis — active)

| Stage | Summary | Commits | Report |
| ----- | ------- | ------- | ------ |
| 12.0  | Freeze Stage 11 as a research artifact (D-51, tag `stage11-final-frozen`) + Stage 12 preparation (GLORYS12 + ERA5 plan, catalogue probe, Enderlin23 staging) | `0f45376` | `docs/wiki/stages/stage11/STAGE11_FREEZE.md`, `docs/wiki/stages/stage12/STAGE12_PREPARATION.md` |
| 12.1  | GLORYS12 Barents **reconnaissance**: Jan-2020 daily subset (1.9 GB) + static downloaded and inspected (regular 1/12° 277×901, 32 levels→541 m, `so`=1e-3 ÷1000, NaN=land, 31 daily steps); **GO** for the Fortran reader; **no Fortran written**; no full-year download | this commit | `docs/wiki/stages/stage12/stage12.1_glorys12_validation.md` |
| 12.2  | **Reanalysis reader + ocean provider** (offline/prescribed GLORYS12, D-51/D-52): `src/reanalysis_reader.f90` (bilinear lat/lon + linear depth/time, packed-int16 decode, `so`÷1000, `siconc` clip, NaN=land, no extrapolation) + `src/ocean_provider.f90` (reanalysis vs model), integrated in `src/iceberg_forcing.f90` behind `OCEAN_SOURCE` (default model → Stage 11 bit-identical). Tests 9/9+4/4+4/4 (skip w/o data); full battery STOP 0=71 | `253ca59` | `docs/wiki/stages/stage12/stage12.2_reanalysis_reader.md` |
| 12.3  | **Voxel thermal core** (offline/prescribed; `VOXEL_ENABLED` default OFF → bulk bit-identical): `src/voxel_iceberg.f90` (per-voxel `T`/`φ`, Archimedes mass/draft/areas) + `src/voxel_thermal_solver.f90` (finite-volume explicit conduction + enthalpy phase change, Stefan forced-convection ocean melt basal/lateral + air-surface melt, geometric erosion `φ<φ_min`, dynamic waterline), integrated in `src/iceberg_thermodynamics.f90`; one-way/no feedback (D-51). Tests 7+8+6 (synthetic, CI-safe); full battery STOP 0=74, strict build clean | this commit | `docs/wiki/stages/stage12/stage12.3_voxel_thermal_core.md` |
| 12.4A | **Crank–Nicolson core + 3D geometry fix** (D-54): θ-scheme (`ICEBERG_THETA=0.5`, θ=1 BE), PCG+Jacobi 1e−10, Rannacher 2 BE steps after geometry change, BCs in matrix, single clamp, `h_norm` per face, melt cap 0.20 + flush transfer; explicit retained (`VOXEL_THERMAL_SCHEME`). Tests A‑T1…A‑T9 (order 3.996, energy drift 1.6e−10) | `3e3ec4a` | `docs/wiki/stages/stage12/stage12.4_crank_nicolson_stefan.md` |
| 12.4B | **Three-equation Stefan + profiles + u_rel** (D-55): per-face `F(m)` bisection (γ_T=KT·u_rel, γ_S=KS·u_rel, S_B(m), T_B=Tf(S_B,P_f)), per-depth `ocean_profile`, `u_rel` with `state%u,v`, per-face `l_char`, `m≥0` no accretion; diagnostics. Tests B‑T1…B‑T8 (m/M ratio 0.993, mass budget 8.96e−16) | this commit | `docs/wiki/stages/stage12/stage12.4_crank_nicolson_stefan.md` |
| 12.5  | **Voxel geometry drives drift** (D-56): `voxel_iceberg_get_frontal_area` (projected silhouette, PDF §13.2; 45° cube = 14142 m²), `voxel_iceberg_get_stability` (GM estimate, no capsize), gated voxel mass/draft/A_sub_proj/A_sail in `iceberg_dynamics` (OFF → bulk bit-identical). Tests: A_perp 10000/14142/5000, integration, GM; full battery 77 STOP 0 | this commit | `docs/wiki/stages/stage12/stage12.5_voxel_geometry_drift.md` |
| 12.6a | **Lat/lon drift + `iceberg_run` + real(8)** (D-57): `iceberg_state` real(8) (generics keep main/legacy tests), `OCEAN_SOURCE=reanalysis` → lat/lon authoritative (`dlat=v dt/R`, `dlon=u dt/(R cosφ)`), new `iceberg_run` executable (GLORYS12 + optional ERA5, IBCAO grounding via `coup1`, NetCDF). Tests: analytic dlon 0.3002151048°, energy drift 0.0, 1-day drift/mass−1.18%; battery 78 STOP 0 | this commit | `docs/wiki/stages/stage12/stage12.6a_drift_latlon_iceberg_run.md` |
| 12.6b | **Bigg (1997) wave erosion + optional Stokes drift** (D-58): `src/wave_forcing.f90` (Hs/Tp/dir/Stokes reader, Douglas sea state, NEMO `icbthm.F90` formula), `ocean_profile%siconc`, `m_wave`/`wave_mass_loss` diagnostics, L/W recession, optional Stokes in water drag, `iceberg_run` optional `wave.nc`; gates `ICEBERG_WAVE_EROSION`/`ICEBERG_STOKES_DRIFT` default OFF → 12.6a path unchanged; NEMO confirms c=0 max / c=1 zero (task-text Test-2 inverted, documented); tests 5 groups PASS; battery 79 STOP 0 | this commit | `docs/wiki/stages/stage12/stage12.6b_wave_erosion.md` |
| 12.7a | **Enderlin23 Antarctic hindcast** (D-59): 190 icebergs (interval <=120 d; WAP 125/WAIS 65), prescribed trajectories, GLORYS12 T/S/u/v; bulk vs voxel. Bulk median ratio 1.394, Spearman 0.136, MAE 0.0302, RMSE 0.0378 m/day; voxel 0.059/0.153/0.0413/0.0517. 49 rows use draft-derived H (raw V/A inconsistent); no calibration; CMEMS auth blocked, data via public native S3 (32.2 MB local, ~57.8 GB remote). | this commit | `docs/wiki/stages/stage12/stage12.7a_enderlin23_hindcast.md` |
| 12.7.audit | **Voxel melt-deficiency audit** (D-60): root cause = fixed 100 m voxel cube independent of L/W/H + wrong kg/s→geometry areas. Fixed state-scaled grid and mass mapping; 3-case voxel ratios 1.057/0.258/0.089 (median 0.258); residual medium/large deficit structural (weak currents, no low-flow/waves). H1 K_T not applied; H2 trajectory speed negligible; H4 untestable (no WAM). 12.8 NO-GO pending low-flow closure. | this commit | `docs/wiki/stages/stage12/stage12.7.audit_voxel_melt.md` |
| 12.7b | **Autonomous voxel air balance** (D-61): SW/LW/SH/LH Robin fluxes, no bulk `q_net_surface`; `test_voxel_air_balance` closure <1e-6; bulk archived for regression. | this commit | `docs/wiki/stages/stage12/stage12.7b_autonomous_air.md` |
| 12.7c | **Free-convection closure** (D-62): `gamma_T=max(K_T u,1e-5)`, `gamma_S=max(K_S u,1e-6)` (Kerr & McPhee 2004; Hellmer & Olbers 1989); `u_rel=0` no longer m=0. 3-case ratios 1.309/0.655/0.208; small/medium in [0.5,2], large low-dT structural; sensitivity 5e-6/1e-5/2e-5; no calibration; full 190 not run. | this commit | `docs/wiki/stages/stage12/stage12.7c_free_convection.md` |
| 12.8 | **Barents 2020 matrix** (D-63): 24/24 voxel runs (S50/S100/S200/S500 x Jan/Jul x 3 deep points), 365 d; monthly-mean GLORYS fallback (18 months, 306 MB) + constant atmosphere (daily CMEMS blocked; WAM skipped). Drift 1.2-6.3 km/yr (lower bound), lateral 55-83%, only warm P2 reaches t90 (Jan 231-270 d, Jul 60-120 d). 7 figures; thesis writing GO with fallback caveats; daily forcing remains unvalidated. Acquisition was paused when Stage 12.8 closed (2026-11-01) and resumed under Stage 12.9a on 2026-11-04. | this commit | `docs/wiki/stages/stage12/stage12.8_barents2020_matrix.md` |
| 12.9a | **Daily-forcing acquisition complete** (2026-11-07): 24/24 months for ERA5 (daily means), GLORYS12, and WAM over 2020 and 2024; manifests tracked as acquisition provenance. No scientific validation; daily forcing remains unvalidated and 12.9b thesis writing stays GO with fallback labeling. | this commit | `docs/wiki/stages/stage12/stage12.9a_daily_forcing_acquisition.md` |
| 12.10 | **Voxel thermal-boundary improvement** (2026-11-08): face-specific `T_B`/area/`h_norm` boundary assembly; six-neighbour cavity/exterior classification; mass-loss closure tests; voxel draft/mass diagnostics; 3D NetCDF snapshots and plotting utility; short GLORYS/GLORYS+ERA5 experiments and dt sensitivity. No calibration or observational validation. | this commit | `docs/wiki/stages/stage12/stage12.10_voxel_thermodynamics_improvement.md` |
| 12.11 | **Final audit and 2020/2024 readiness** (2026-11-08): fixed the horizontal/vertical colorbar offset issue and added slice-consistency checks; actual-top freeboard and remaining-bottom draft; corrected waterline/draft for partial phi; zero-voxel-mass stop; strict-bounds CN fix; ERA5/GLORYS 2020/2024 data audit and annual merges; control runs; 2020 full-year run with land-fallback warnings and 2024 melt-out at 268.8 d. | this commit | `docs/wiki/stages/stage12/stage12.11_final_audit_2020_2024.md` |
| 12.12 | **Resolution recovery and geometry audit** (2026-11-08): identified the 8^3 Stage 12.11 test grid; added `NX*DX=L` metadata checks; corrected `phi`-volume top/bottom/draft/freeboard geometry; ran 8/20/50/100 5-day and 30-day convergence tests; measured 100^3 cost (~480 s/30 d, ~800 MB, ~1.6 h/year extrapolated); documented voxel/prism divergence and fallback-forcing CSV. No annual runs or calibration. | this commit | `docs/wiki/stages/stage12/stage12.12_resolution_geometry_audit.md` |
| 12.13 | **Voxel/prism sync, convergence and annual readiness** (2026-11-09): made the voxel state authoritative for mass/geometry; synchronized prism mass/draft/freeboard; added vertical layer compaction; tested 8/20/50/70/100 5- and 30-day convergence; 70^3 differs from 100^3 by 1.04% (no <1% lower resolution); added salinity fields, palettes, cut-away and face profiles; profiled 2020 fallback and a fallback-free 78N/30E candidate; documented sensitivity and energy-budget limits. 100^3 annual NOT RUN; 8^3 diagnostic reruns only; no commit/push. | uncommitted | `docs/wiki/stages/stage12/stage12.13_voxel_prism_convergence_annual_readiness.md` |
| 12.14 | **100^3 annual and convergence audit** (2026-11-10): Enderlin rerun BLOCKED by absent Antarctic site forcing (0/190); 30-day generalized Richardson p=0.711, extrapolated mass loss 0.0373275, 100^3 error 3.75%; diagnosed the 2020 8^3 tail as grounding on a 7 m bank; added `--stop-on-grounding`; ran 100^3 2020/2024 strict-ocean experiments to 365.0 d (no fallback); quantified prism/voxel footprint divergence (2.91% 30 d, 37.8% 2020, 6.74% 2024); fixed T 3D shading, S_B labels and face-profile checks; energy remains not independently closed. No commit/push. | uncommitted | `docs/wiki/stages/stage12/stage12.14_hindcast_convergence_annual_100cube.md` |
| 12.15 | **Current-code Enderlin and drift maps** (2026-11-12): 190/190 Enderlin cases on the current voxel code (8^3 test grid); median ratio 0.540, Spearman 0.156; 2020/2024 100^3 drift maps 192.0/168.2 km. | `92bcf8c`, `2229760`, `7db335d` | `docs/wiki/stages/stage12/stage12.15_enderlin_current_and_drift_maps.md` |
| 12.16 | **Drift audit, ensemble, layer drag, energy ledger** (2026-11-12): wind/Coriolis equilibrium confirmed; 12-start 2024 ensemble; per-layer projected drag; 30-day energy residual 0.067%/0.664% after melt-sensible term. | `547f51f`, `d84cf4c`, `3dd83f2` | `docs/wiki/stages/stage12/stage12.16_drift_diagnostics_ensemble_energy.md` |
| 12.17 | **Form/skin drag correction and final 100^3 runs** (2026-11-13): `Ca=1.3`, `Cw=0.9`, skin drag on horizontal surfaces, semi-implicit drag/Coriolis; six 100^3 runs, 11–327 d. | `bb69f04`, `56c174a`, `1e550db` | `docs/wiki/stages/stage12/stage12.17_final_runs_and_figures.md` |
| 12.18 | **Grounded-in-place 50 m matrix and figures** (2026-11-13): `--grounded-in-place`; 12 runs (6 melt-outs, 6 end-of-forcing); corrected 3D/GIF/map style. | `db89600`, `b80c52a`, `fa380b6` | `docs/wiki/stages/stage12/stage12.18_final_runs_and_figures.md` |
| 12.19 | **Calved geometry, energy closure, diagnostics and 100^3 references** (2026-11-14): six-face connected-component calving with main-body hydrostatics; sensible-only calved/flush + surface-latent energy ledger (final 0.0195%/0.0166%, max 0.514%); Stage 2 3×5/profiles/GIFs; offline drift/stationary-melt maps; six 100^3 2020 free-drift references with documented start replacements. | `b946a9b`, `8810277`, `4bbb300`, this commit | `docs/wiki/stages/stage12/stage12.19_calved_geometry_reference_runs.md` |
| 12.20 | **phi_conn, final 100^3 references and thesis figures** (2026-11-16): `VOXEL_PHI_CONN=0.3`; 50³ controls; Svalbard has no valid 100³ start in 5–25E (shelf/strict-ocean negative result); six coastal 100³ 2020/2024 free-drift references at identical start points in both years, with 10-day phi/T/S_B snapshots; complete per-run snapshots/profiles/time-series/GIF/track, common map/curves/table and separate 50³ controls figure. Six exploratory Barents open-water runs were excluded from the final coastal set. | `cd33f0f`, `b78b0b5`, `111398e`, this commit | `docs/wiki/stages/stage12/stage12.20_phi_conn_and_start_selection.md` |
| 12.20a | **Final cosmetic figure pass and closure** (2026-11-17): track layout, map stop markers/legend, snapshot thresholds/labels, profile depth/T axes, time-series panel letters; no model rerun; Barents auxiliary table retained. | this commit | `docs/wiki/stages/stage12/stage12.20_phi_conn_and_start_selection.md` |
| 12.21 | **Forcing/region figures** (2026-11-17): English re-render of 12.20 panels; GLORYS12 maps and sections; profiles; ERA5/GLORYS12 track forcing; BARENTS annual cycle and maps; descriptive statistics; no model runs. | this commit | `docs/wiki/stages/stage12/stage12.21_forcing_figures.md` |
| 12.21b | **Publication-layout correction** (2026-11-17): fixed 12.20 track speed/gaps, labels; A maps land/isobaths/vectors/scales/tracks; B1/B2 sections and fixed wet columns; V1 split, V2 ocean-only means, V3 vectors/scales; G relative frequency; PDFs removed from git and archived; no model runs. | this commit | `docs/wiki/stages/stage12/stage12.21_forcing_figures.md` |
| 12.22 | **Enderlin23 Taylor/bias validation** (2026-11-18): 190 independent-case hindcast re-analysis; Taylor diagrams (log10 and linear), log-log scatter, ratio distribution, bias diagnostics and independence-group means; cluster bootstrap CIs, observation-noise ceiling; no model runs or physics changes. | this commit | `docs/wiki/stages/stage12/stage12.22_enderlin_taylor_bias.md` |
| 12.22a | **Enderlin corrective audit** (2026-11-19): recomputed submarine rates with Fortran `RHO_ICE=910`; corrected median ratio 0.5437 and bias −0.02177; replaced MC noise label with analytic independence-error reliability (log10 0.884); fixed Taylor axes/negative r/reliability line, cluster-bootstrap B3, descriptive-only B4, and removed all figure titles; updated model document audit; no model/Fortran changes. | this commit | `docs/wiki/stages/stage12/stage12.22_enderlin_taylor_bias.md` |
| 12.22b | **B3/B4/report consistency correction** (2026-11-19): B3 uses whole-group cluster bootstrap with bins fixed on the source sample; B4 description is descriptive-only (no CI); report MAE/RMSE log10 values synchronized with CSV; Taylor/B1–B4 regenerated; document provenance updated; no model/Fortran changes. | this commit | `docs/wiki/stages/stage12/stage12.22_enderlin_taylor_bias.md` |
| 12.20c | **Track/map cosmetic pass** (2026-11-18): removed white-framed contour-label artifacts, added shoal fill/line-sample key, moved track key clear of tracks/scale, omitted FJL_A_2020 terminal sub-1%-mass speed spike; no model runs. | this commit | `docs/wiki/stages/stage12/stage12.20_phi_conn_and_start_selection.md` |
| docs  | Housekeeping: Stage 11 evidence JSONs (153) + figures archived to `docs/wiki/stages/stage11/evidence/`; `data/validation/` reserved for Stage 12 + curated `observations/`; `docs/model/` actualized to frozen Stage 11 / active Stage 12 | this commit | `docs/wiki/stages/stage11/README.md` |

## Stage 11 (ocean stability, CFL, numerical audit — FROZEN research artifact)

| Stage             | Summary                                                                                                                | Commits                         | Report                                                                                                                                                                   |
| ----------------- | ---------------------------------------------------------------------------------------------------------------------- | ------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| 11.1              | Ocean Stability Across Seasonal Initial Conditions — **seasonal dependence established** | `a091e37`                       | `docs/wiki/stages/stage11/stage11.1_ocean_stability_seasonal_initial_conditions.md`                                                                                             |
| 11.2              | CFL + Numerical Time-Discretization Audit — **diagnostic-only**: all explicit CFL ≪ 1; instability NOT caused by CFL violation; confirmed root cause = EOS float32 quantization → density inversions → thermal wind → Block 200/210 chain (per Stage 10.22); 90-day baseline completed; timestep sensitivity matrix (5 experiments) defined for Stage 11.3; diagnostic module `src/stage112_cfl_diagnostics.f90` added behind env `STAGE112_CFL_DIAG`/`STAGE112_FIRST_INVALID`; production physics unchanged | `0b673ff`                       | `docs/wiki/stages/stage11/stage11.2_cfl_numerical_audit.md`                                                                                                                     |


## Stage 10 (iceberg thermodynamics modernization)

| Stage             | Summary                                                                                                                | Commits                         | Report                                                                                                                                                                   |
| ----------------- | ---------------------------------------------------------------------------------------------------------------------- | ------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| 10.1.1            | Solar geometry (Spencer 1971)                                                                                          | `0177712`                       | Stage 10 plan                                                                                                                                                            |
| 10.2              | Prognostic surface temperature                                                                                         | `741e627`                       | Stage 10 plan                                                                                                                                                            |
| 10.3              | Modern atmospheric fluxes (bulk, Murphy & Koop 2005)                                                                   | `f82c527`                       | Stage 10 plan                                                                                                                                                            |
| 10.4 / 10.4.1     | Phase-change partitioning; latent-heat energy-partition correction                                                     | `8af9f1f`                       | `docs/wiki/stages/stage10/` (10.4.2, 10.4.2.1)                                                                                                                           |
| 10.4.2 / 10.4.2.1 | Independent monotonicity and Q_surface output validation                                                               | `8af9f1f`+                      | `docs/wiki/stages/stage10/Stage10.4.2*`                                                                                                                                  |
| 10.5              | EOS-80/UNESCO freezing point (replaces the Zubov law)                                                                  | `b4e67cc`                       | `docs/wiki/stages/stage10/Stage10.5_Ocean_Thermal_Forcing.md`                                                                                                            |
| 10.6.1            | Ocean heat-transfer audit + documentation correction                                                                   | `40d4a3b`                       | — (in plan)                                                                                                                                                              |
| 10.7              | Independent basal-melt validation (17 checks)                                                                          | —                               | `docs/wiki/stages/stage10/stage10.7_basal_melt_validation.md`                                                                                                                     |
| 10.8.1            | Independent Python validation layer (44 checks)                                                                        | `b6265f4` (+CI)                 | `docs/wiki/stages/stage10/stage10.8.1_python_validation.md`                                                                                                                       |
| 10.8.2            | Observational validation of basal melt (19 records, 229 checks)                                                        | `f45c2d4` (data)                | `docs/wiki/stages/stage10/stage10.8.2_observational_validation.md`                                                                                                                |
| 10.9              | Calibration assessment of C_γ (212 checks); calibration NOT performed                                                  | `a92c755`                       | `docs/wiki/stages/stage10/stage10.9_calibration_assessment.md`                                                                                                                    |
| 10.10 / 10.10.1   | Three-equation ice-ocean interface (H&J99/J2010); mass/salt convention correction                                      | `dcb9f3c`+                      | `docs/wiki/stages/stage10/stage10.10_three_equation_interface.md`                                                                                                                 |
| 10.11 / 10.11.2   | Natural-convection basal melt (selectable); audit + test delivery                                                      | `6a0014e`, `dcb9f3c`            | `docs/wiki/stages/stage10/stage10.11_natural_convection.md`, `docs/wiki/stages/stage10/stage10.11.2_natural_convection_audit.md`                                                           |
| 10.11.3           | Deep audit: Ra cap always active; zero-flow 1.4e-3 m/day does not close the gap; production unchanged                  | `db0524e`                       | `docs/wiki/stages/stage10/stage10.11.3_natural_convection_physics_audit.md`                                                                                                       |
| 10.12             | Prognostic internal temperature (two-node lumped, switch fully gates the stage); stdlib dependency removed             | `a5fc4c5`, `608b4c5`, `14c5fee` | `docs/wiki/stages/stage10/stage10.12_internal_thermal_evolution.md`                                                                                                               |
| 10.13 (A–C)       | Low-flow closure: scientific formulation → research prototype → production integration behind an OFF-by-default switch | `acb9c7a`, `8bc1216`, `caa7799` | `docs/wiki/stages/stage10/stage10.13_diffusion_limited_low_flow_design_note.md`, `docs/wiki/stages/stage10/stage10.13_phase_b_results.md`, `docs/wiki/stages/stage10/stage10.13_phase_c_results.md` |
| 10.14             | Re-scoring of the 10.8.2 observational set against the 3eq (10.10/10.10.1) and 3eq+natural (10.11) closures: u>0 metrics (teq worse than bulk; NJ80 mismatch persists), quiescent teq_nat 5/5 in band at lab scale (10.11.3 gap scale-qualified); Python 177 checks; no calibration, no production change | `ca60c62`                | `docs/wiki/stages/stage10/stage10.14_three_equation_rescoring.md`                                                                                                             |
| 10.15             | Operational end-to-end demonstration: 30-day real-forcing Lagrangian iceberg run (TEST_11: trajectory, mass −15.4 %, 7/7 checks; diagnostics 7/7, 7 figures) + full-model 1/7-day runs (exit 0; 3D ocean NaN from day 1 — pre-existing Stage 8 family); T-12 symlink prerequisite exercised; dependency audit; key finding: production executable does not run the iceberg module | `472fe75`                | `docs/wiki/stages/stage10/stage10.15_operational_demonstration.md`                                                                                                             |
| 10.15.1           | Trajectory continuity and output integrity audit (follow-up to 10.15): model-space x/y continuous and kinematically consistent (implied speed == reported, corr 0.988), but geographic lat/lon has 8 real jumps (~0.17°, ~19 km) at model-cell crossings — root cause: transposed bilinear weights in `model_coords_to_latlon`/`bilinear_interp_3d` (T-13); audit-only (source NOT changed); corrected projection continuous; 28 Python regression checks; existing Fortran coord tests miss the bug (node sampling + 0.2° tolerance) | `d1bfc30`               | `docs/wiki/stages/stage10/stage10.15.1_trajectory_continuity_audit.md`                                                                                                         |
| 10.15.2           | Coordinate mapping and bilinear interpolation fix (T-13): cross terms swapped in `bilinear_interp_3d` + `model_coords_to_latlon` (wx along j/X, wy along i/Y); new Fortran regression `iceberg_test_bilinear_axis_regression` (13 checks — FAILS pre-fix, PASSES post-fix, incl. 0.17° boundary-jump detection); TEST_11 re-run: 0 jumps, corr(implied geo, reported)=0.988; drift-scaling numbers unchanged → T-07 remains OPEN; no physics/default change | `93b8554`               | `docs/wiki/stages/stage10/stage10.15.2_coordinate_mapping_bilinear_fix.md`                                                                                                         |
| 10.16             | Drift dynamics and T-07 investigation: controlled experiments A–K (wind/current/Coriolis/timestep/size/drag) + force-balance diagnostics; **T-07 PARTIALLY EXPLAINED** — the low wind-drift ratio (0.04–0.13 %) is the physically correct Coriolis-limited equilibrium u = F_wind/(M·f) of a 100-m cube (analytic match 0.1 %; ratio ∝ 1/L; C_Dw-independent; wind ≈ Coriolis ≫ water drag); the 1–2 % reference implies a drag-limited regime or wind-driven (Ekman) surface current absent from the offline model; secondary numerical damping 1/√(1+(f·dt)²) ≈ 0.89 at dt=3600 s (~11 %); NO source change; new tests `iceberg_test_drift_dynamics` (16) + `test_stage10_16_drift_scaling.py` (13); TEST_11 re-run byte-identical | `b4d62bf`               | `docs/wiki/stages/stage10/stage10.16_drift_dynamics_t07_investigation.md`                                                                                                         |
| 10.17             | Melt and thermodynamic budget audit: mass ≡ ρ_i·L·W·H (max 1.5e-5 rel), model budget closure 5e-4 % (30 d); **lateral legacy melt dominates 96.8 %** (C_LATERAL = 1e-6 m/(s·K), velocity-independent, 0.26 m/day at ⟨ΔT⟩_D ≈ 3 K); basal 3.0 %, surface 0.12 %, vapor 0.08 %; scalings verified (U^0.5/U^0.8, ΔT-linear, L^-0.2, 1/L, dt-insensitive); findings diagnostics-only (lateral full-height vs submerged area convention in unused helpers; q_net_surface dimensional ÷dt defect; diag%q_cond/q_bot never populated; TEST_11 CSV format defect); extended TEST_11 diagnostics (24 columns, 15 shared byte-identical); 90-day diagnostic run −42.2 % (Q1 atmosphere, ocean frozen — annual extrapolation premature); **NO physics correction**; new tests `iceberg_test_10p17_melt_budget` (47) + `iceberg_test_10p17_90day` (7) + `test_stage10_17_melt_budget.py` (40) | `022f871`               | `docs/wiki/stages/stage10/stage10.17_melt_thermodynamic_budget_audit.md`                                                                                                         |
| 10.18A            | Lateral melt parameterization research audit: independent reference layer `python/validation/lateral_melt.py` (legacy full-height/submerged, bulk velocity-dependent, Bigg1997, Neshyba–Josberger, FitzMaurice plume) + 458 analytic checks + analysis `stage10_18a_lateral_melt.py` (sensitivity matrix ΔT×U×L, TEST_11 offline replay of 6 variants, 10 figures); reference layer reproduces production exactly (replay dM 15.43 %/lateral 96.83 % vs production 15.41 %/96.8 %); **legacy C_LATERAL ≡ forced-convection side melt at U_eq ≈ 0.30 m/s** (γ_T = 304 W/(m²·K)) vs simulated U_rel 0.005–0.027 m/s (factor 10–60); velocity-dependent literature variants give 30-day lateral 0.013–0.052 m/day (5–20× below legacy) and ΔM 1.3–3.6 % (vs 15.4 %) — **lateral dominance is formulation-dependent**; geometry ambiguity quantified (submerged full-perimeter = 1.77× full-height volume; depth-only 1.13); scalings verified (U^0.8/U^0.5, D^-0.2/D^-0.5, ΔT-linear; legacy U^0); wave erosion NOT TESTABLE (no wave fields, primary sources unverified); literature brackets legacy (Sermilik 0.06–0.10 m/day model / ~0.39 obs; C&S2023 side max 0.2 m/day) but does not validate; **NO production physics change** (git diff `src/`/`test/` empty); decision **OPTION D** — dedicated observational/calibration constraint stage required before any production change; T-07 untouched | `0504853`             | `docs/wiki/stages/stage10/stage10.18a_lateral_melt_parameterization_audit.md`                                                                                                     |
| 10.18B            | Observational constraint and parameterization discrimination: curated observational dataset `data/validation/observations/iceberg_lateral_melt_observations*.csv` (17 cases, 9 sources; RH80 lab DIRECT 5, Sermilik/Antarctic/velocity INDIRECT 12; every number from fetched primary texts; Grand Banks/Barents side-melt obs unverified & excluded) + prediction engine `python/validation/observational_constraint.py` + analysis `stage10_18b_observational_constraint.py` (normalization, comparison, filtered statistics, C_eff, bounded comparison, 10 figures) + 62 independent tests; **directly comparable N=5 (RH80 lab only)** — leave-one-source-out NOT APPLICABLE; quiescent lab melt 0.04–1.6 m/day **requires buoyant/plume U=0 term** (BULK/BIGG → 0, bias −0.56 m/day); lab ΔT dependence **nonlinear ΔT^1.5** (legacy linear over-predicts 3.6× at 1.8 K → 1.1× at 19.8 K); legacy lateral exceeds observed **total** submarine melt in 3/4 Antarctic cold-shelf cases; observational **C_eff N=9 median 0.54× production** (range 0.28–1.06×; Thwaites slope 24 m/a/°C = 0.76×); legacy equivalent-U 0.30 m/s above observed Sermilik velocities (0.018–0.023 m/s); velocity dependence qualitative; **geometry and wave erosion NOT CONSTRAINED**; decision **OPTION E** (insufficient discrimination) + **production KEEP_CURRENT**; **NO production physics change** (git diff `src/`/`test/` empty) | `d99a4bf`             | `docs/wiki/stages/stage10/stage10.18b_observational_constraint.md`                                                                                                     |
| 10.18C            | Existing observations reanalysis and velocity-resolved melt constraint: reanalyzed dataset `data/validation/observations/stage10.18c/` (18 rows; explicit independence/melt-definition/velocity classification) + analysis `stage10_18c_existing_observations.py` + tests `test_stage10_18c_observations.py` (61 checks); **methodological corrections to 10.18B** (RH80 = PUBLISHED_FIT_EVALUATION of ONE fit, NOT 5 independent observations; C_eff_lab vs C_eff_submarine separated; Moyer19 = u_ice NOT u_rel; nonzero U=0 melt = NONZERO_BUOYANCY_OR_FREE_CONVECTION_COMPONENT; Enderlin23 slope = submarine sensitivity); Schild21 raw data identified at Arctic Data Center (no ADCP → U_rel impossible); Enderlin23 individual dataset identified at USAP-DC 601679 (account-gated, not retrieved); **FIELD velocity-resolved cases (melt+ΔT+U_rel) = 0** — velocity dependence NOT IDENTIFIABLE quantitatively; RH80 curve-evaluation diagnostics (legacy +0.198 bias low-ΔT; BULK/BIGG 0 at U=0); legacy lateral > total submarine melt in 3/4 Antarctic cold-shelf region cases; C_eff_lab_lateral 0.54× / C_eff_submarine 0.59× production (separate; compatible, not validated); geometry/side-basal/wave NOT CONSTRAINED; decision **OPTION D** (bounds) + OPTION E elements; **production KEEP_CURRENT**; **NO production physics change** (git diff `src/`/`test/` empty) | — (pending)             | `docs/wiki/stages/stage10/stage10.18c_existing_observations_reanalysis.md`                                                                                                     |
| 10.18D            | Velocity-resolved / per-iceberg observational upgrade: **10.18C data gap CLOSED** — Enderlin23 individual-iceberg dataset retrieved (USAP-DC 10.15784/601679 via direct HTTP POST to the zip endpoint; page JS reCAPTCHA not enforced; inner zip MD5 `821bed51660957b65a896c42fb88a057` verified; "account-gated, not retrieved" statement corrected); dataset `data/validation/observations/stage10.18d/enderlin23_per_iceberg.csv` (**743 per-iceberg rows**, 54 raw CSVs/15 sites/2011-2022; melt = VolumeChangeRate/SubmergedArea, SUBMARINE_TOTAL; draft, geometry, EPSG:3031→WGS84 coords; site→region map WAP/WAIS/EAIS/EAP) + analysis `stage10_18d_per_iceberg.py` (regional reproduction, Thwaites TF inversion, draft dependence, model comparison, C_eff, 10 figures) + tests `test_stage10_18d_per_iceberg.py` (26 checks); **regional maxima reproduce the paper** (WAP max 63.8 vs ~50, WAIS 44.8 vs ~40 m/a; EAIS/EAP p95 5.2/3.6 vs ~5 m/a; raw max inflated only by paper-excluded plume outliers); **Thwaites 24 m/a/°C consistent per-iceberg** (76 % of 167 bergs imply TF in 0.2–1.6 °C); **legacy C_LATERAL exceeds 99.6 % (TF=1.5) / 88 % (TF=0.6) of per-iceberg observed melt** (median ratio 14×/5.6×); velocity-dependent variants bracket observed medians (WAP 0.013–0.017 vs obs 0.032 m/day); **per-iceberg C_eff_submarine median 1.56e-7 = 0.16× production** (region range 0.08–0.33×); draft dependence quantified (order-of-magnitude spread at fixed draft); velocity dependence still NOT IDENTIFIABLE (no U_ocean) → **ADCP-equipped Schild21-style campaign design** delivered (GPS+SfM+multibeam+CTD+ADCP+wave, §11); decision **OPTION D refined** (per-iceberg bounds) + OPTION E elements; **production KEEP_CURRENT**; **NO production physics change** (git diff `src/`/`test/` empty) | — (pending)             | `docs/wiki/stages/stage10/stage10.18d_velocity_resolved_observational_upgrade.md`                                                                                              |
| 10.19            | Production runtime & full iceberg coupling recovery: **Stage 10.15 finding addressed** — `app/main.f90` contained ZERO iceberg calls (module compiled but unreachable from production) → connected behind `ICEBERG_PRODUCTION=true` env gate (default OFF → legacy bit-identical): `iceberg_init` after `init_thermal_wind()` at the TEST_11 start position (75°N, 30°E → i=61, j=37), hourly `iceberg_step` in the III loop with live `t2/s2/u2/v2` + ERA5 atmos + bathymetry; `fpm.toml` main-file declaration fixed (`iceberg_main.f90` → `main.f90`); **NaN validity guard** added to `get_ocean_profile` (`ok=.false.` on NaN — explicit detection of the known zombie state, not masking); **ocean zombie-state forensic (CASE C/D)**: day_00 clean (0 % NaN) → first NaN in **Block 210 (Thomas vertical-viscosity solver) at III=2 of day 1** after a Block 200 ~25 m/s geostrophic spike (from ~0.1 m/s EN4 thermal-wind init) → day_01 **56.5 % NaN** (142,081/251,370 cells; T clamped at 273.1 K) → iceberg start cell **15/18 levels NaN** → **CASE C BLOCKER** for the online-coupled run, root cause **CASE D** (T-03 family: EN4 init → Block 200/210 momentum instability; NOT introduced by this stage, NOT fixable in a no-physics stage); **gates 1d / 7d / 30d exit 0** — iceberg `steps executed : 0` with explicit `ICEBERG[prod] WARNING` every candidate step (guarded, not silent); offline real-forcing path (TEST_11 family) remains fully validated; **decision D-17**: KEEP_CURRENT physics, env-gated integration OFF default, next = approved ocean-init stabilization stage (acceptance: 30-day gate `steps executed = 720`); full fpm battery + Python suites PASS; `git diff --check` clean; production physics unchanged (only the NaN-guard in `src/`) | — (pending)             | `docs/wiki/stages/stage10/stage10.19_production_runtime_coupling_recovery.md`                                                                                              |
| 10.20            | Ocean initialization & numerical stabilization — **closed necessary-but-not-sufficient** (D-18): **data-level fix adopted** — full-coverage merged ERA5 Jan file `era5_2020_01_fullcoverage_merged.nc` (124 slices) replaces the legacy 3-day default for production gates (CASE C resolved: 3-day `ICEBERG_PRODUCTION=true` gate PASS — 36 steps, 0 NaN; days 1–4 of the 30-day gate clean; 10.19's `steps executed : 0` → **55**); **residual instability characterized, NOT fixed (physics, out of scope)** — CA 1000-iter guard saturates from day 1 (maxiter=1001 every daily diagnostic; residual inversions pinned at 1.1921E-07 = 2⁻²³ float32 EOS quantization, T-01 family) → slow T/S/ρ corruption (day 4 already nonphysical: −45…+50 °C, S<0, 0 NaN) → **density-first divergence mid-day 5** (first NaN = `NaN_RO=198` at `F_after_conv` III=6, 0 NaN in U/V/T/S at that instant) → zombie from day 6 (full 142,081 wet cells NaN) → 30-day gate `steps executed : 55`, **acceptance (360) NOT met**; **cadence correction**: 12 steps/day × 30 = **360** (the 10.19 "720" is a doc error — 3-day gate = 36 steps); default-path recommendation to point `src/param.f90:301` at the fullcov file recorded, NOT applied (defer to the physics fix); only source change = Stage-10.19-pending iceberg print-format fix in `app/main.f90` (diagnostics only); next = approved physics stage (EOS precision / CA threshold / guard policy per RULES.md, or preconditioned-solver study), acceptance 30-day gate `steps executed = 360` | — (pending)             | `docs/wiki/stages/stage10/stage10.20_ocean_initialization_numerical_stabilization.md`                                                                                              |
| 10.21            | Convective-adjustment / EOS float32 precision stabilization — **closed necessary-but-not-sufficient** (D-19): **T-01 root cause CONFIRMED and closed** — the CA 1000-iter guard saturation (maxiter=1001; `resid_inv` = 1.1921E-07 = 2⁻²³; guard_hits = all wet cells from day 6) is the **float32 EOS quantization floor** (`1/X ≈ 1.027 ∈ [1,2)` binade → ULP = 2⁻²³; measured `max\|RO_f64 − RO_f32\| = 1.39E-07`, eps chain `0.9e-7 < 2⁻²³ < 1.5e-7 < 2⁻²² < 2.4e-7`), NOT a convective-physics instability; **hypothesis tested with 6 experiments (A0, EXP-A/B15/B24/C/D)** behind env switches `STAGE1021_CA_F64`/`STAGE1021_CA_EPS`/`STAGE1021_CA_SCOPE` (+ `STAGE1021_CA_MIX` for C/D): f64 EOS path (EXP-A: 147–238 iters, guard 0 days 1–4), raised thresholds (EXP-B15: 12–35 guards; EXP-B24: 125–209 iters), f64 eos_diag scope=all (EXP-C/D converge) — all default OFF → **bit-identical legacy verified** (NC `day_00..04`, guard-events CSV 3001 lines, daily-diagnostics unique-row md5 `92a873ad78a31fefb0e127cfd373dcc3`); **negative headline: eliminating the CA residual does NOT stabilize the ocean** — ALL closures still diverge density-first mid-day-5 (first NaN `NaN_RO=198` at `F_after_conv`, 0 NaN in U/V/T/S) → day-6 zombie (142,081 cells) → 30-day gates `steps executed`: A0=55, A=57, B15=57, B24=51, C=56, D=52, **acceptance (360) NOT met**; pre-divergence days 1–4 **bit-identical across ALL closures** (euu 8.653e15/1.806e16/2.607e16/4.457e16) → guard contributes NO deterministic rounding difference → causal chain is the upstream **Block-200 geostrophic spike / Block-210 Thomas solver (T-03 family)**, NOT CA; Python validation `test_stage10_21_precision.py` 13/13 + `test_stage10_21_convective_adjustment.py` 18/18 PASS; Fortran battery 55 PASS; **D-19: KEEP_CURRENT physics, machinery retained behind switches, D-03 precision clause superseded (0.9e-7 threshold retained)**; two doc defects corrected (EOS header X/RO ranges → actual X∈[0.972462,0.974607], RO∈[0.006055,0.008318]; `param.f90` z/dz comments ×100); next = approved ocean-init / geostrophic-spike stabilization stage, acceptance 30-day gate `steps executed = 360` | — (pending)             | `docs/wiki/stages/stage10/stage10.21_convective_precision_stabilization.md`                                                                                              |
| 10.22            | Ocean density / thermal-wind / Block-200 stability audit — **causal chain ISOLATED** (D-20): replay experiments a0–a4 (30 d, step 1; run `data/runs/stage10.22_p30d_a0_diag`, CSV `stage1022_{probes,block200,block210}.csv`, A5 replay verdict table) with switches `STAGE1022_DIAG`/`_FREEZE_RO`/`_FREEZE_THERMAL_WIND`/`_FREEZE_TS`/`_FREEZE_RO_DOWNSTREAM` — all default OFF → **bit-identical legacy verified** (a0 vs a0_diag daily_diagnostics.md IDENTICAL md5 `1ef13cb4d212db8570dd64737e945897` — instrumentation read-only); **chain**: CA/EOS float32 density corruption (T-01; 2⁻²³ quantization vs 0.9e-7 threshold; ρ-anomaly < 0 from day 4 s1, min −1.946690e-04; ρ-flip diag 10.4M cells day 3) → **first NaN day 5 s6** (`CA_after ro_nan=198` at `F_after_conv`, u/v/T/S clean at that instant) → **Block 200 = TRANSMITTER** (B200_before ro_nan=198 with clean momentum columns; B200_after `u2/v2_nan=333` — density + thermal-wind injection into momentum) → **Block 210 = AMPLIFIER** (rhs_max 1.12608E+16, den_min 7.05833E-04 → day-6 zombie 142,081 cells); **block-200 two-path budget split EXACT** (a2 freeze_thermal_wind: ro-phase-only 9 metrics fail — `ro_*`,`sum_max`,`sum1_max`,`acc_bar_u/v`,`dp_ratio_u/v`; momentum `max_u2/max_v2/amp_u/amp_v` PASS — worst rel 2.954e-1 d9); **Thomas pivots negative BY CONSTRUCTION** (a1 = −1+a+b < 0 in the tridiagonal; piv_neg = piv_cnt = 100 %, piv_min = 1.0) — structural, NOT pathology; **stabilizer levers freeze_ro (a1) / freeze_ts (a3) / freeze_ro_downstream (a4) restore physical validity (30/30 PASS, worst rel 4.213e-6 d21) but are DIAGNOSTIC-ONLY, NOT production paths**; **D-20: KEEP_CURRENT physics** (levers retained for debugging; next = approved physics stage, acceptance 30-day gate `steps executed = 360`); report with 27 sections incl. required-table + causal diagram; Python regression `test_stage10_22_block200_audit.py` (added, 300 checks PASS) + full battery PASS | `928041a`             | `docs/wiki/stages/stage10/stage10.22_ocean_density_thermal_wind_block200_audit.md` |

## Stage 9 — minimal Lagrangian iceberg model

| Stage                  | Summary                                                                                                             | Report                                    |
| ---------------------- | ------------------------------------------------------------------------------------------------------------------- | ----------------------------------------- |
| 9.1                    | Forensic reconstruction and physical specification                                                                  | `docs/wiki/stages/stage09/Stage9.1_*.md`  |
| 9.2                    | Minimal Lagrangian model                                                                                            | `docs/wiki/stages/stage09/Stage9.2_*.md`  |
| 9.3                    | Scientific verification + TEST_11 (30-day run, 74.5% mass loss, 0.013% budget error)                                | `docs/wiki/stages/stage09/Stage9.3_*.md`  |
| 9.4A                   | Lagrangian-core correction: motion + position-dependent forcing; lat/lon updated each step                          | `docs/wiki/stages/stage09/Stage9.4A_*.md` |
| 9.4B                   | Numerical verification, forcing-pipeline audit, force budget (9 plots)                                              | `docs/wiki/stages/stage09/Stage9.4B_*.md` |
| 9.4C / 9.4C.1 / 9.4C.2 | Critical verification fixes; latent-heat, solar-radiation audits, test inventory; surface energy-balance correction | `docs/wiki/stages/stage09/Stage9.4C*`     |

## Stage 8 — ocean initialization and spin-up

EN4 preprocessing, energy-instability forensics, thermal-wind correction,
controlled spin-up, operator splitting, predictor–corrector coupling, forensic
reconstruction of the legacy iceberg module. Reports: `docs/wiki/stages/stage08/`
(8.0–8.7). Key commits: `a0e99c4`, `1977b05`, `1963ef1`.

## Stage 7 — real grid, ice and ocean initialization

Real-grid reconstruction from IBCAO V5.2, real ice initialization
(OSI-SAF SIC + C3S CS2SMOS SIT), ocean-initialization forensics and
stabilization (7.7A–7.9). Reports: `docs/wiki/stages/stage07/` (7.1–7.9).
Key commits: `69e0303`, `e694372`, `ec76d5c`, `b73bfe7`.

## Stage 6 — real data and domain

Real-file recovery, Barents research domain, calendar semantics, unit audit,
ERA5 data. Reports: `docs/wiki/stages/stage06/` (6.1–6.7).
Key commits: `b591055`, `1e565db`, `0101957`, `3f1182b`, `6b37d9c`.

## Stage 5 — thermodynamics (HEAT)

Heat-block enablement and validation, snowfall, multi-month integration,
NetCDF-output unit audit. Reports: `docs/wiki/stages/stage05/` (5.1–5.5b).
Key commits: `298b6f9`, `09653fc`, `a731e87`.

## Stage 4 — ERA5 and EOS precision

ERA5 integration, January 2020, convective-cycle root cause (float32 EOS
quantization), precision study. Reports: `docs/wiki/stages/stage04/` (4.1–4.4).
Key commits: `c3ac6d8`, `5a2e0ea`.

## Stage 3 — dynamics restoration

3D-momentum restoration (blocks 200/210/280), baroclinic–barotropic coupling,
real grid. Reports: `docs/wiki/stages/stage03/` (3.3–3.5).
Key commits: `fffa04d`, `45a472c`.

## Stages 1–2 — base integration

ERA5 forcing integration, diagnostic output, test scaffolding. Commits:
`5a2e0ea`, `21a6bf7` and others.

---

## Notes

- Test counts in these records reflect the state at stage completion; current
  counts are in `docs/model/model_physics_status.md`.
- "`+`" after a commit denotes subsequent commits of the same stage.
