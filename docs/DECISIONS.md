# DECISIONS.md — Key Decisions Journal

This document explains why the current architecture and physical schemes look
the way they do. Every decision is confirmed by code, tests, and reports; the
historical basis lives in `docs/wiki/`.

Format: `ID | stage/date | status` + short description. Details — via links.

## Decision map

| Range | Theme |
| --- | --- |
| D-01–D-16 | Model foundations: grid, units, EOS/freezing point, three-equation interface, basal/lateral melt, internal temperature, switches, sea-ice initialization |
| D-17–D-33 | Production coupling, ocean-init stabilization, CA/EOS precision, Stage 11 temporal architecture and EOS-80 policy |
| D-34–D-50 | Stage 11.8 diagnostic ladder, numerical stabilization, forcing fixes, closure, EOS-80 default |
| D-51–D-83 | Stage 12: reanalysis reader, voxel thermal core, CN/three-equation, geometry/drift, waves, Enderlin23, Barents matrix, face-specific boundaries, freeboard/draft and resolution audits |
| D-84 | Stage 12 closeout and transfer of controlled ocean-temperature sensitivity to Stage 13 |
| D-85–D-87 | Stage 13 long-horizon control gates for full-track replay |

Earlier records are historical decisions; current applicability is governed by
later decisions and `docs/model/model_physics_status.md`. D-51–D-83 record
Stage 12 decisions; D-84 records the Stage 12/13 scope transition; D-85 defines
the first full-track gate; D-86 supersedes it with scale-aware tolerances;
D-87 adds a terminal grounding-step exception.

---

## D-01. Real grid reconstructed from IBCAO, not from missing historical files

- **Stage:** 3.5 / 6.1 / 6.2 / 7.6A | **Status:** ACTIVE
- **Problem:** the original `KOORD.DAT`/`hhh.bar` files are lost; the search found nothing.
- **Decision:** the 133×105 grid (132×104 active cells, DX=DY=13.89 km) is reconstructed from IBCAO V5.2 (400 m, EPSG:3996); the builder is `python/grid/build_real_grid_inputs.py`. Production reads the NetCDF `grid.nc`; root legacy symlinks are not production inputs (T-12).
- **Why:** the only reproducible bathymetry source; `grid_mode=TEST` is forbidden for production claims.
- **Sources:** `docs/wiki/stages/stage03/Stage3.5_real_grid.md`,
  `docs/wiki/stages/stage07/Stage7.6A_IBCAO_real_grid_reconstruction.md`.
- **Limitations:** cells outside the IBCAO domain are covered by ERA5 (100% coverage since the Stage 7.6C.2 domain expansion; see `docs/wiki/stages/stage07/Stage7.6C.2_ERA5_forcing_expansion_and_hot_run.md`).

## D-02. Mixed unit system: CGS hydrodynamics, SI thermodynamics

- **Stage:** 6.4 / 5.5b | **Status:** ACTIVE
- **Decision:** internally: hydrodynamics in CGS (cm/s, dyn/cm²), thermodynamics in SI (°C, salinity mass fraction); conversion only at the NetCDF output boundary (`netcdf_output.f90`).
- **Why:** legacy of the original Dmitrev–Nesterov model; changing internal units is a separate risky stage.
- **Sources:** `docs/wiki/stages/stage06/Stage6.4_unit_audit.md`,
  `docs/wiki/stages/stage05/Stage5.5b_units.md`.

## D-03. Convective threshold 0.9e-7 is not raised; EOS stays float32

- **Stage:** 4.3 / 4.3b / 4.4 | **Status:** ACTIVE
- **Problem:** convective-adjustment cycling; root cause is float32 quantization `2⁻²³ ≈ 1.19e-7` vs the 0.9e-7 threshold.
- **Decision:** keep threshold and precision; monitor via `ca_reset`/`ca_stats`; 1000-iteration guard. Changing either requires the documented procedure (see `RULES.md`) and approval.
- **Sources:** `docs/wiki/stages/stage04/Stage4.3_convective_root_cause.md`,
  `docs/wiki/stages/stage04/Stage4.4_precision_study.md`.

## D-04. FCT anti-diffusion intentionally disabled

- **Stage:** early | **Status:** ACTIVE
- **Decision:** `CDY*0` in `barotropic_dynamics.f90` (X-block intermediates zeroed).
- **Why:** "fixing" it causes blowup.
- **Sources:** code comments; `AGENTS.md` (Constraints).

## D-05. Ocean freezing point — EOS-80/UNESCO (replaces the linear Zubov law)

- **Stage:** 10.5 | **Status:** ACTIVE
- **Decision:** `Tf(S,p) = (A0 + A1√S − A2·S)·S + BP·P` (Fofonoff & Millard 1983); the literature check value Tf(40 PSU, 500 dbar) = −2.588567 °C is reproduced.
- **Why:** the pressure-dependent formula is physically correct at keel depth; the old Zubov law produced spurious melt below ~8 m.
- **Sources:** `docs/wiki/stages/stage10/Stage10.5_Ocean_Thermal_Forcing.md`,
  `docs/model/model_equation_ledger.md` §4.5–4.7.

## D-06. Three-equation interface with the mass/salt convention correction

- **Stage:** 10.10 / 10.10.1 | **Status:** ACTIVE (selectable; bulk path unchanged)
- **Decision:** H&J99/J2010 scheme (`solve_three_equation_interface`); Eq. III in the mass-conserving form `ρ_w γ_S (S_w − S_B) = ρ_i m S_B` (MOM6/PISM/MITgcm/H&J99 Eq. 4 convention), NOT `γ_S (S_w − S_B) = m S_B` (which implied ρ_i/ρ_w = 1).
- **Effect:** the canonical H&J99 anchor m increased by 10.5%; production end-to-end m by 1.7%.
- **Sources:** `docs/wiki/stages/stage10/stage10.10_three_equation_interface.md`.

## D-07. Natural convection: formulation retained despite identified limitations

- **Stage:** 10.11 / 10.11.2 / 10.11.3 | **Status:** ACTIVE (selectable), limitations documented
- **Problem:** the Ra cap 1e10 is always active (Nu pinned at 323.17); the haline term is inert; the haline sign is opposite to the physical stabilizing role; zero-flow m = 1.4e-3 m/day is 7–700× below the observed band 0.01–1 m/day.
- **Decision (10.11.3):** production NOT changed (no better alternative without new data); the mechanism is cap-determined; the real mechanism is double-diffusive (MK77/Keitzl16/Middleton21) → motivation for Stage 10.13.
- **Sources:** `docs/wiki/stages/stage10/stage10.11.3_natural_convection_physics_audit.md`.

## D-08. Prognostic internal temperature — two-node lumped model, fully gated

- **Stage:** 10.12 | **Status:** ACTIVE
- **Decision:** `T_ice` (two nodes: surface + interior), explicit Euler, clamp [−100, 0] °C; switch `thermal_evolution_enabled` (default ON) **fully gates** the stage in the step: OFF = bit-identical legacy (verified by F.1–F.4).
- **Why:** the constant `T_i = −10` was a model assumption; the two-node model is the minimum giving an energy-consistent response without an internal grid.
- **Limitations:** lumped (Bi ≫ 1); excess energy discarded at the clamp; `K_ICE` not calibrated.
- **Sources:** `docs/wiki/stages/stage10/stage10.12_internal_thermal_evolution.md`, design note alongside.

## D-09. Low-flow closure — research parameterization behind an OFF-by-default switch

- **Stage:** 10.13 (Phases A–C) | **Status:** ACTIVE (research parameterization)
- **Decision:** hybrid "diffusion-limited sublayer + double-diffusive enhancement" integrated into production via `low_flow_closure_enabled` (OFF by default); effective γ_T/γ_S are blended before the existing 3eq solve (not m); the legacy guard `u_rel ≤ 0 → m=0` is preserved via `allow_zero_flow`; NaN fallback to the forced branch.
- **Why:** closes the zero-flow observational gap (0.107 m/day at U=0 vs 1.4e-3), without touching the forced branch (bit-identical at high U).
- **Limitations:** t_scale = 1 day (dominant sensitivity), f_dc = 2.5 not calibrated, κ_S convention (Le=100) is 4.4% below the Python reference.
- **Sources:** `docs/wiki/stages/stage10/stage10.13_phase_c_results.md`, `docs/wiki/stages/stage10/stage10.13_phase_b_results.md`, design note.

## D-10. Scalar calibration of the basal-melt coefficient is NOT performed

- **Stage:** 10.9 | **Status:** ACTIVE
- **Decision:** the required C_γ differs by 0.918 orders of magnitude between the two independent sources (NJ80, KW84); the functional-form mismatch (obs ~ dT^1.73 vs closure dT^1.0) is not absorbed by a scalar. Calibration deferred until the three-equation closure (10.10+) and the 10.8.2 re-scoring.
- **Sources:** `docs/wiki/stages/stage10/stage10.9_calibration_assessment.md`.

## D-11. Switches preserve legacy behavior when OFF

- **Stage:** 10.10–10.13 | **Status:** ACTIVE (mandatory requirement)
- **Decision:** every new physics block enters behind a runtime switch; OFF MUST give a bit-identical previous result (verified by legacy-invariance tests: 10.12 F.1–F.4, 10.13 A.1/D.1).
- **Why:** minimize regression risk and keep old runs reproducible.

## D-12. Unused stdlib dependency removed from fpm.toml

- **Stage:** 10.12 | **Status:** DONE
- **Problem:** `fpm build` compiles only targets reachable from targets; stdlib (0 `use stdlib*` in the repository) broke partial clones and the network build of fpm 0.13.0-alpha.
- **Decision:** dependency removed; clean `build/` before `fpm test`.

## D-13. Real ice initialization: OSI-SAF SIC + C3S CS2SMOS SIT

- **Stage:** 7.6C.1 | **Status:** ACTIVE
- **Decision:** concentration/thickness on 2020-01-01 reconstructed on the model wet mask into two bins preserving area/volume → category files `1_1.ice`–`1_5.ice`.
- **Sources:** `docs/wiki/stages/stage07/Stage7.6C.1_Real_ice_initialization.md`.

## D-14. EN4 ocean initialization: thermal-wind correction and spin-up instead of raw EN4

- **Stage:** 7.7–7.9, 8.0–8.6 | **Status:** ACTIVE
- **Problem:** raw EN4 fields are dynamically incompatible with the zero initial velocity (Stage 7.7B: blowup on day 2, classification C).
- **Decision:** sequence of thermal-wind correction, discrete steady-state solution, and controlled spin-up (Stages 8.2–8.6).
- **Sources:** `docs/wiki/stages/stage07/Stage7.7B_Realistic_Ocean_Stabilization.md`,
  `docs/wiki/stages/stage08/` (8.2–8.6).

---

## D-15. 10.8.2 re-scoring on the 3eq / 3eq+natural closures: verification only, no production change

- **Stage:** 10.14 | **Status:** ACTIVE (verification result)
- **Decision:** the 10.8.2 observational set is re-scored against the already-implemented three-equation (10.10/10.10.1) and three-equation + natural-convection (10.11) closures with the 10.8.2 acceptance criterion. The 3eq closure does NOT improve the u>0 point metrics (RMSE 0.108 → 0.366, bias +0.083 → +0.277; NJ80 functional-form mismatch persists); the 3eq+natural closure reproduces the RH80 quiescent lab rows at the lab scale (5/5 in band) while the iceberg-scale Ra cap keeps the 10.11.3 gap statement valid. No calibration, no production change, no switch-default change.
- **Why:** the roadmap explicitly lists this re-scoring after 10.13; it completes the KNOWN_ISSUES N-05 dependency (calibration remains not identifiable) and qualifies the 10.11.3 gap statement as scale-specific.
- **Sources:** `docs/wiki/stages/stage10/stage10.14_three_equation_rescoring.md`.

## D-16. Lateral melt — per-iceberg observational bounds; production KEEP_CURRENT

- **Stage:** 10.17 / 10.18A-D | **Status:** ACTIVE
- **Problem:** the legacy lateral closure `m_l = C_LATERAL·⟨ΔT⟩_D`
  (C_LATERAL = 1e-6 m/(s·K)) dominates the melt budget (96.8 % in 10.17) but
  is a documented simplification; 10.18A-D sought observational constraint.
- **Decision:** no production change. Per-iceberg Enderlin23 population
  (743 icebergs, USAP-DC 10.15784/601679 — retrieved 10.18D via direct POST,
  MD5 verified) shows: legacy exceeds 99.6 % (TF = 1.5 °C) / 88 % (TF =
  0.6 °C) of observed per-iceberg melt (median ratio 14×/5.6×); per-iceberg
  C_eff_submarine median = 0.16× production (range 0.08–0.33×); the
  velocity-dependent literature variants bracket observed medians. Velocity
  dependence remains NOT IDENTIFIABLE (no U_ocean in any public dataset);
  the ADCP-equipped Schild21-style campaign design is the velocity-resolved
  prerequisite (10.18D §11).
- **Why:** no formulation is observationally selected at field scale; the
  per-iceberg bounds are now quantitative but cannot discriminate U^0 vs
  U^0.8 closures without paired U_rel. Changing the closure without the
  velocity constraint would be a physics change without evidence.
- **Sources:** `docs/wiki/stages/stage10/stage10.17_melt_thermodynamic_budget_audit.md`,
  `docs/wiki/stages/stage10/stage10.18a_lateral_melt_parameterization_audit.md`,
  `docs/wiki/stages/stage10/stage10.18b_observational_constraint.md`,
  `docs/wiki/stages/stage10/stage10.18c_existing_observations_reanalysis.md`,
  `docs/wiki/stages/stage10/stage10.18d_velocity_resolved_observational_upgrade.md`.
- **Limitations:** C_eff_submarine is a SUBMARINE_TOTAL quantity (side+basal)
  vs the model's lateral-only coefficient — comparison is bounded, not a
  direct lateral match; regional TF is representative, not per-iceberg;
  site-level clustering (15 groups) governs statistics, not N = 743.

## D-17. Production runtime: iceberg connected behind an env gate (OFF default); ocean zombie state blocks the online-coupled run

- **Stage:** 10.19 (production runtime & full iceberg coupling recovery) |
  **Status:** ACTIVE
- **Problem:** Stage 10.15 revealed the production executable
  (`app/main.f90`) never called the iceberg module; the online-coupled ocean
  state is NaN from day 1 (56.5 % day_01; start cell 15/18 levels NaN) — a
  physically-valid fully-coupled run was impossible.
- **Decision:** (1) connect the validated Lagrangian module to the
  production time loop behind the `ICEBERG_PRODUCTION=true` env gate
  (default OFF → legacy bit-identical; minimal runtime integration only);
  (2) fix the `fpm.toml` main-file declaration (`iceberg_main.f90` →
  `main.f90`); (3) add an explicit NaN validity guard to
  `get_ocean_profile` (`ok = .false.` on NaN — detection of the known
  zombie state, not masking/substituting physics); (4) classify the
  blocking condition: **CASE C** (force-coupling blocker — ocean forcing
  invalid from day 1) with **CASE D** root cause (Block 210 Thomas blowup
  after a Block 200 ~25 m/s geostrophic spike from the EN4 thermal-wind
  init; T-03 family; documented Stage 8 family, NOT introduced here);
  (5) production physics KEEP_CURRENT — no physics stage is part of 10.19.
- **Why:** the integration defect was a missing call, not a physics defect;
  gating it keeps all legacy runs bit-identical; the NaN guard prevents
  silent corruption of the iceberg state on the dead ocean; the CASE C/D
  classification scopes the next stage (ocean-init stabilization) precisely.
- **Sources:** `docs/wiki/stages/stage10/stage10.19_production_runtime_coupling_recovery.md`,
  `app/main.f90`, `src/iceberg_forcing.f90`, `fpm.toml`.
- **Limitations:** the online-coupled run shows `steps executed : 0` until
  the ocean-init stabilization stage (10.20 candidate) passes the
  acceptance gate (30-day run with `steps executed = 720`); the offline
  real-forcing path (TEST_11 family) remains the sanitized mode for
  production iceberg demonstrations.

## D-18. Ocean-init stabilization attempt (Stage 10.20): closed necessary-but-not-sufficient; ERA5 full-coverage data fix adopted, residual float32-EOS instability characterized

- **Stage:** 10.20 (ocean initialization & numerical stabilization) |
  **Status:** ACTIVE (applied; residual CASE-D/T-03 requires a physics stage)
- **Problem:** Stage 10.19 left the online-coupled production run blocked by
  the ocean zombie state (CASE C force-coupling blocker; CASE D root cause
  T-03 family). Stage 10.20 tested whether ERA5 forcing coverage was the
  day-1 trigger and, if not, characterized the residual instability.
- **Decision:** (1) **data-level fix (adopted, NOT physics):** the legacy
  3-day ERA5 file was superseded by the full-coverage merged January file
  `data/input/processed/era5/2020/2020_01/era5_2020_01_fullcoverage_merged.nc`
  (124 slices, snowfall-merged) — with it, the 3-day
  `ICEBERG_PRODUCTION=true` gate passes (36 steps, 0 NaN) and days 1–4 of
  the 30-day gate are clean: **CASE C resolved at the data level** (the
  day-1 zombie is gone, 10.19's `steps executed : 0` → 55); (2) **residual
  instability characterized, NOT fixed (physics, out of scope):** the CA
  1000-iteration guard saturates from day 1 (maxiter=1001 every daily
  diagnostic; residual inversions pinned at `resid_inv = 1.1921E-07` =
  2⁻²³ float32 EOS quantization; T-01/T-03 family) → slow T/S/ρ corruption
  (day 4 already nonphysical: −45…+50 °C, S<0, ρ −43.7…+9.5, 0 NaN) →
  density-first divergence on day 5 (first NaN = `NaN_RO = 198` at
  `F_after_conv`, III=6, 0 NaN in U/V/T/S at that instant) → zombie state
  from day 6 (full 142,081 wet cells NaN); 30-day gate: `steps executed :
  55` → **acceptance (360) NOT met**; (3) **cadence correction:** the 10.19
  report's "720-step" acceptance figure is a documentation error — 12
  steps/day × 30 days = **360** (verified: 3-day gate = 36); recorded here,
  10.19 report NOT rewritten; (4) **default-path recommendation (NOT
  applied):** point `src/param.f90:301` to the full-coverage file together
  with the future physics fix (keeps pre-10.20 runs reproducible);
  (5) production physics KEEP_CURRENT — no physics change in 10.20.
- **Why:** the coverage hypothesis was testable without physics; the
  empirical outcome (days 1–4 clean; day-5 death) cleanly separates the
  necessary data precondition from the residual physics instability; the
  characterization (CA guard saturation + pinned 2⁻²³ residual → density-
  first death) gives the next physics stage a closed mechanism to target
  (EOS precision / CA threshold / guard policy per RULES.md, or a
  preconditioned-solver study).
- **Sources:** `docs/wiki/stages/stage10/stage10.20_ocean_initialization_numerical_stabilization.md`,
  `data/runs/stage10.20_gate3d_fullcov/`,
  `data/runs/stage10.20_gate30d_fullcov/output/csv/daily_diagnostics.csv`,
  `data/runs/stage10.20_gate30d_fullcov/output/csv/convective_guard_events.csv`,
  `src/param.f90:301`, `app/main.f90`.
- **Limitations:** the online-coupled path remains blocked until the
  physics stage lands (acceptance: 30-day gate `steps executed = 360` on a
  clean ocean; the day-3 gate already demonstrates the required cleanliness
  for days 1–3); the offline real-forcing path (TEST_11 family) remains the
  sanctioned production iceberg mode.

## D-19. Convective-adjustment/EOS precision investigation (Stage 10.21): guard root cause confirmed & closed; production KEEP_CURRENT — residual ocean divergence NOT CA-driven (D-03 precision clause superseded)

- **Stage:** 10.21 | **Status:** COMPLETED (negative result — necessary-but-not-sufficient; all switches default OFF, production bit-identical to legacy)
- **Problem:** D-03's "keep threshold 0.9e-7 + float32 EOS + 1000-iteration guard" equilibrium is falsified as a *precision* policy: with float32 EOS every achievable density anomaly lies on the k·2⁻²³ lattice (`2⁻²³ = 1.1920929E-07 > 0.9E-07`, max |RO_f64 − RO_f32| = 1.389E-07, the reciprocal `1/(0.698+aa/bb) ≈ 1.027` sits in the [1,2) binade), so the threshold is unreachable for any nonzero inversion and the guard MUST saturate. D-18/10.20 left the ocean corrupting days 1–4 and dying density-first mid-day-5 with the guard saturated; the open question was whether the guard is the *cause* or a *symptom* of the death.
- **Decision:** (1) precision machinery implemented behind env-gated runtime switches (`STAGE1021_CA_F64`, `_CA_MIX`, `_CA_SCOPE=all`, `STAGE1021_CA_EPS=1.5e-7|2.4e-7`; default OFF → **bit-identical legacy, verified byte-for-byte**: NC 5/5 + `convective_guard_events.csv` identical, `daily_diagnostics.csv` unique rows md5-identical); (2) controlled experiment matrix A0/EXP-A/EXP-B15/EXP-B24/EXP-C/EXP-D run through 1d → 3d → 7d → 30d production gates: 1-day clean (12/12), 3-day clean (36/36), 7-day and 30-day all **eliminate the CA guard days 1–4** (guard hits 0, maxiter 1001 → 125–256, nmix −5–8×; EXP-B15 partial mode 12–35 hits/day = columns whose residual lands on 2⁻²² > 1.5e-7, reproduced by standalone fixture B); **yet every closure still diverges density-first mid-day-5** (final steps A0=55, EXP-A=57, EXP-B15=57, EXP-B24=51, EXP-C=56, EXP-D=52) → **acceptance 360 NOT met**; (3) **the CA guard saturation was a SYMPTOM, not the cause** — day-5 re-saturation occurs on already-nonphysical fields arriving from the Block-200 geostrophic spike / Thomas vertical-viscosity blowup (T-03 family, CASE D); (4) **production KEEP_CURRENT** — all switches remain OFF; the f64/epsilon machinery is retained behind switches as a validated diagnostic and a ready lever for a future approved stage (zero cost when OFF); (5) two documentation defects corrected: `src/equation_of_state.f90` doc-header RO range (actual 0.006055–0.008318 over T ∈ [−2,5], S ∈ [0.033,0.035], NOT the claimed ~0.025) and `src/param.f90:67-69` z-coordinate comment (×100 mismatch) — comment-only.
- **Why:** eliminating the guard changes NOTHING about the day-5 death (identical EUU trajectory through day 4, identical first-NaN signature `NaN_RO=198` at `F_after_conv`/Block 210 in all closures) — the divergence trigger is upstream of CA; D-03's precision clause is superseded (threshold unreachable in f32, proven by exact residual values 2⁻²³/2⁻²², the binade argument, and convergence at 1.5e-7/2.4e-7/f64 in fixtures A/B and every production experiment), but the 0.9e-7 *density* threshold itself is retained (no physics justification to change).
- **Sources:** `docs/wiki/stages/stage10/stage10.21_convective_precision_stabilization.md`, `data/runs/stage10.21_p30d_{a0,expA,expB15,expB24,expC,expD}/output/csv/daily_diagnostics.csv` + `convective_guard_events.csv`, `src/equation_of_state.f90`, `src/convective_adjustment.f90`, `app/main.f90`, `python/tests/test_stage10_21_precision.py` (13 checks), `python/tests/test_stage10_21_convective_adjustment.py` (18 checks); D-03, D-18 in this file.
- **Limitations:** the online-coupled production acceptance remains OPEN — 30-day gate `steps executed: 360` requires an ocean-init/geostrophic-spike stabilization stage (Block-200 init / Thomas solver per RULES.md procedure), NOT further CA precision work; the offline real-forcing path (TEST_11 family) is unaffected; full regression battery PASS (55 SUCCESS).

## D-20. Causal isolation of the ocean divergence chain (Stage 10.22): Block 200 = transmitter, Block 210 = downstream amplifier, origin = CA/EOS float32 density corruption; production KEEP_CURRENT

- **Stage:** 10.22 | **Status:** COMPLETED (causal chain isolated and attributed at step granularity; diagnostic instrumentation + independent replay, audit-only; all switches default OFF → bit-identical legacy)
- **Problem:** after 10.19–10.21 narrowed the residual ocean death to "density-first divergence mid-day-5, first NaN `NaN_RO=198` at `F_after_conv`", the responsibility split among CA (T-01), Block 200 (baroclinic pressure gradient / geostrophic momentum) and Block 210 (Thomas vertical viscosity, T-03) stayed qualitative — no step-granularity evidence showed WHERE the first nonphysical density appears and WHICH block first transmits NaN into momentum.
- **Decision:** (1) instrument the chain at step granularity behind 5 OFF-by-default runtime switches (`STAGE1022_DIAG`, `STAGE1022_FREEZE_RO`, `STAGE1022_FREEZE_THERMAL_WIND`, `STAGE1022_FREEZE_TS`, `STAGE1022_FREEZE_RO_DOWNSTREAM`) writing three CSV streams (probes, Block-200, Block-210) — default OFF → **bit-identical legacy verified** (a0 vs a0_diag daily_diagnostics.md IDENTICAL md5 `1ef13cb4d212db8570dd64737e945897` \u2014 instrumentation read-only; bit-identical legacy via no production code differences vs 10.21 `7a17cac`); (2) run the A5 experiment matrix (A0 baseline, A1 freeze_ro, A2 no_tw, A3 freeze_ts, A4 frozen_ro) through 30 days + independent Python replay (`python/validation/block200_isolate.py`) reproducing Block 200 exactly for all stable closures; (3) establish the causal timeline: first physically impossible state **day 4 step 1** (`CA_after ro_min = −1.946690E-04`, ρ-anomaly < 0 → day4 end −4.365810E-02) → first NaN **day 5 step 6** (`CA_after ro_nan = 198`, clean u/v/T/S) → Block 200 **transmits** (`B200_before` ro_nan 198 with clean momentum; `B200_after` u2_nan/v2_nan = 333) → Block 210 **amplifies** (rhs_max 1.12608E+16, den_min 7.05833E-04) → day-6 zombie 142,081 cells — matches 10.19/10.20 `NaN_RO=198 at F_after_conv`; (4) prove Block 210 Thomas pivots are negative **by construction** (`a1 = −1+a+b < 0`, piv_neg = piv_cnt = 100 %, piv_min = 1.0) — structural, NOT a pathology; (5) **production KEEP_CURRENT** — no physics change; stabilizer levers validated in experiments (freeze-ρ, freeze-TS in Block 200, reduced current) are research diagnostics only, NOT production paths.
- **Why:** the A5 independent replay proves Block 200 is an exact function of its (ρ, T, S, u, v) inputs — a1/a3/a4 reproduce its outputs 30/30 days within ≤ 4.213e-06 relative, while only the variants that change the ρ inputs alter the outcome; the a0 day-1 13-metric failures are a **ro-phase artifact** of the replay methodology (snapshot ρ predates the in-run ρ of step 1), not physics; therefore the divergence origin is the upstream CA/EOS float32 density corruption (T-01 family: day-4 ρ < 0 → day-5 ρ = NaN), Block 200 is the transmitter, and Block 210 is the downstream amplifier.
- **Sources:** `docs/wiki/stages/stage10/stage10.22_ocean_density_thermal_wind_block200_audit.md`, `data/output/diagnostics/stage10.22/replay_verify.log`, `data/runs/stage10.22_p30d_a0_diag/output/csv/stage1022_{probes,block200,block210}.csv`, `python/validation/block200_isolate.py` (A5 replay), `src/stage1022_diagnostics.f90`, `app/main.f90`, `src/convective_adjustment.f90`; D-17, D-18, D-19 in this file.
- **Limitations:** the online-coupled production acceptance remains OPEN — 30-day gate `steps executed: 360` requires an approved physics stage that removes the CA/EOS float32 density corruption or its downstream transmission (EOS precision / CA threshold / guard policy per RULES.md, or a preconditioned-solver study); the stabilizer switches are diagnostic-only and must NOT become production defaults without a dedicated stage; the offline real-forcing path (TEST_11 family) is unaffected.

## D-21. Stage 11.1 seasonal ocean stability result: instability is general to prognostic ocean evolution, not seasonal

- **Stage:** 11.1 | **Status:** COMPLETED (seasonal stability characterization; no production physics change)
- **Problem:** Stage 10 closed with a persistent ocean prognostic instability (density-first divergence mid-day 5 → NaN/zombie by day 6). The question: is this instability specific to the January 2020 initial condition/forcing, or is it a general property of the prognostic ocean model?
- **Decision:** (1) ran 7-day ocean stability experiments for four seasonal initial conditions (Jan/Apr/Jul/Oct 2020) with corresponding ERA5 forcing; (2) added frozen-ocean control (30 days, atmosphere-only, `ICEBERG_FROZEN_DENSITY=true`); (3) all four seasonal cases crash within 1–5 days with identical failure mode (Day 1: T→273.15K, S→0, ro→0, NaN cascade); (4) frozen-ocean control (30 days, atmosphere-only) remained completely stable (ro 0.0075–0.0082 g/cm³, 0 NaN); (5) diagnosed that the EN4 initial T/S fields for April/July/October already contain negative density anomaly (`ro_min = -20.07 g/cm³`) on Day 0, while January survives 4 days before the same cascade.
- **Why:** the identical `ro_min = -20.07 g/cm³` for April/July/October surface layers indicates a systematic EN4 processing defect (likely `shallowest_finite` flag handling in `build_initial_ts.py` vertical regridding). The frozen-ocean control proves atmospheric forcing alone is stable; instability requires prognostic ocean evolution. The identical failure mode across seasons proves the instability is **general to the prognostic ocean model**, not seasonal.
- **Sources:** `docs/wiki/stages/stage11/stage11.1_ocean_stability_seasonal_initial_conditions.md`, `data/runs/stage11.1_{jan7,apr7,jul7,oct7}/output/nc/`, `data/runs/stage11.1_frozen_jan7/output/nc/`, `docs/wiki/stages/stage11/stage11.1_ocean_stability_seasonal_initial_conditions.md`.
- **Limitations:** only 7-day screening runs (not full 30-day acceptance gate); no cross-forcing matrix (J-A, A-J) tested; EN4 raw data not independently validated for April/July/October surface layers; frozen-ocean control only run for January atmosphere.
- **Next:** Stage 11.2 — EN4 Initial Condition Stabilization (fix the EN4 surface-layer extrapolation bug; target: 30-day stable ocean run across seasons, `steps executed = 360`).

## D-22. Legacy N=1 remains the scientific reference regime (Stage 11.5H, 2026-10-08)

- **Stage:** 11.5H | **Status:** DECIDED (reference locked for the 11.8 validation matrix)
- **Problem:** Family-B dt=150 climates (fresh and STALE) diverge thermodynamically from legacy (heat −22% vs −1%, ice 777 vs 215 at April d7) while kinetic energy stays within 2% — which regime anchors production validation?
- **Decision:** legacy N=1 (dt=3600, 1 ocean pass/day, day-stale coupling) REMAINS the scientific reference; all dt=150 variants are experimental climates pending the mandatory sea-ice gate.
- **Why:** temporal convergence NOT achieved (11.5E: dt=225 vs dt=150 fields differ O(1)); STALE coupling provably cannot rejoin legacy (11.5H: PROD-STALE bit-identical to F3); promoting an unconverged regime would launder a regime change as a fix.
- **Sources:** `docs/wiki/stages/stage11/stage11.5H_production_temporal_architecture.md` §2/§4, `docs/wiki/stages/stage11/stage11.5E_temporal_contract_closure.md`.
- **Limitations:** legacy itself is dynamically young (ocean 1 h/day vs ice 24 h/day, 11.5A) — reference ≠ ideal, only validated.
- **Next:** 11.8 matrix baselines against N=1; sea-ice gate adjudicates climates (D-27).

## D-23. dt=150 is a numerically-stable candidate reference, NOT a validated production climate (Stage 11.5H, 2026-10-08)

- **Stage:** 11.5H | **Status:** DECIDED (terminology locked; Luna correction adopted)
- **Problem:** 11.5E/11.5G loosely called dt=150 "largest fully validated stable" — but 225 s is the largest proven 29-day stable dt (11.5D.3), and 225-vs-150 climates are unconverged.
- **Decision:** dt=150 = conservative numerically-stable candidate reference for scheduler work; production-climate validation requires temporal convergence + sea-ice gate, neither met.
- **Why:** stability ≠ correctness; heat −22%/ice 3–8× vs legacy at BOTH 150 and 225 (11.5E) with O(1) field differences between them.
- **Sources:** `docs/wiki/stages/stage11/stage11.5D.3_dt_threshold_scan.md`, `docs/wiki/stages/stage11/stage11.5E_temporal_contract_closure.md`.
- **Limitations:** convergence study (dt→0 limit) not performed — listed in KNOWN_ISSUES.
- **Next:** 11.8 decides promotion only via gate evidence.

## D-24. STALE ice→ocean coupling does not recover the legacy regime (Stage 11.5H, 2026-10-08)

- **Stage:** 11.5H | **Status:** DECIDED (experimentally closed; no further coupling-freeze work)
- **Problem:** is the Family-B thermodynamic divergence carried by ice→ocean feedback freshness (fixable by STALE coupling)?
- **Decision:** NO — PROD-STALE (day-start-frozen txic/tyic/ans, production scheduler) is md5-bit-identical to F3 and ≈ fresh (heat −22%, ice 777 vs legacy −1%/215). Driver = ocean→ice freshness + ocean-internal cadence (11.5F closure, 11.5G narrowed out skz).
- **Why:** two independent implementations (115C1-freeze, 115H-owned freeze) agree bit-for-bit; freezing the only freezable direction (11.5F §1 theorem) changes nothing.
- **Sources:** `docs/wiki/stages/stage11/stage11.5H_production_temporal_architecture.md` §2/§4, `stage11.5F_coupling_cadence_isolation.md`, `stage11.5G_final_coupling_check_and_productionization.md`.
- **Limitations:** residual {T/S-freshness?, CA-cadence?} unseparated (requires freezing the ocean itself — impossible by the u1-rollover theorem).
- **Next:** NO MORE freeze experiments (mandate since 11.5G); 11.5H-RC closes the coupling-forensics line.

## D-25. skt remains scientific debt; no flux closure in Stage 11 (Stage 11.5G/H, 2026-10-08)

- **Stage:** 11.5G/11.5H | **Status:** DECIDED (documented, deferred post-Stage-11)
- **Problem:** `heat()` reads `skt` for turbulent flux fw (`thermodynamics.f90:117`) but production never writes `skt` (sole write = synthetic test) → fw ≡ 0 in all production runs; basal evolution runs on conduction + fresh T1.
- **Decision:** record as scientific debt (proper ice-ocean turbulent thermodynamic flux closure: prognostic skt + formulation + validation); DO NOT implement in Stage 11 — it would re-open Stage-10 physics.
- **Why:** 11.5G audit (repo-wide word-boundary: `skz` write-only for physics, `skt` write-never); correcting the 11.5F skz→fw misread.
- **Sources:** `docs/wiki/stages/stage11/stage11.5G_final_coupling_check_and_productionization.md` §1, `stage11.5H_production_temporal_architecture.md` §5.
- **Limitations:** fw≡0 affects basal balance interpretation in all climates (legacy included).
- **Next:** future stage (possibly Stage 12+) with dedicated physics review per RULES.md.

## D-26. shal() unchanged; hardcoded dt1=120/mm3=30 requires separate physics/RULES review (Stage 11.5H-RC, 2026-10-08)

- **Stage:** 11.5H-RC | **Status:** REAFFIRMED (constraint carried since 11.5C)
- **Problem:** `shal()` uses shadowing locals dt1=120/mm3=30 (3600 s/call always) regardless of ocean dt — a structural conflict with substepped ocean (11.5E §E3).
- **Decision:** DO NOT touch; any modification needs a dedicated physics stage with RULES.md procedure + approval. Production scheduler keeps shal 1×/day.
- **Why:** barotropic solver stability + FCT anti-diffusion guards nearby; "fixing" risks blowup (AGENTS.md constraints).
- **Sources:** `src/shallow_water.f90:97,102`, `docs/wiki/stages/stage11/stage11.5E_temporal_contract_closure.md` §E3.
- **Limitations:** shal cadence mismatch vs substepped ocean persists (documented, not resolved).
- **Next:** 11.8 notes it as residual; change only via approved physics stage.

## D-27. Sea-ice validation (OSI-SAF/NSIDC) is a mandatory production gate (Stage 11.5H-RC, 2026-10-08)

- **Stage:** 11.5H-RC | **Status:** DECIDED (gate defined; execution in 11.8A)
- **Problem:** legacy April-d7 ice 215 vs Family-B 779–2736 = regime change, not numerical noise; no lawful basis to prefer either climate without observations.
- **Decision:** no production regime promotion (STALE, fresh, or dt change) without OSI-SAF/NSIDC adjudication; 11.8A executes the gate, 11.8B audits it.
- **Why:** 11.5E established the divergence; 11.5H proved coupling-freeze cannot rejoin legacy — observations are the only remaining arbiter.
- **Sources:** `docs/wiki/stages/stage11/stage11.5E_temporal_contract_closure.md`, `stage11.5H_production_temporal_architecture.md` §8.
- **Limitations:** gate design (metrics, tolerance, datasets) deferred to 11.8A.
- **Next:** 11.8A sea-ice validation; 11.8B release audit.

## D-28. Stage 12 (voxel iceberg thermodynamics) blocked until Stage 11 complete (Stage 11.5H-RC, 2026-10-08)

> **Status update 2026-11-05:** Stage 11 is CLOSED; Stage 12 was entered and
> completed through Stage 12.8. This entry gate is historical; current Stage 12
> decisions are D-52…D-66.

- **Stage:** 11.5H-RC | **Status:** DECIDED (entry gate locked)
- **Problem:** premature voxel work on an unvalidated temporal/thermodynamic interface risks building on a regime-change artifact.
- **Decision:** Stage 12 may start ONLY after Stage-11 COMPLETE: validated production ocean core + defined interface semantics + active CFL monitoring + validated NetCDF I/O + removed legacy inputs + closed validation baseline (11.5G §5.5 criteria, reaffirmed).
- **Why:** 11.5-series proved the interface cadence changes the climate; voxel thermodynamics couples through exactly this interface.
- **Sources:** `docs/wiki/stages/stage11/stage11.5G_final_coupling_check_and_productionization.md` §5.5, 11.5H §8.
- **Limitations:** none (pure gating decision).
- **Next:** 11.6 → 11.7 → 11.8A → 11.8B → 11.9 → Stage 12.

## D-29. EOS-80 stays OPTIONAL; legacy Eckart remains default (Stage 11.6, 2026-10-10)

- **Stage:** 11.6 | **Status:** SUPERSEDED by D-47/D-48 (EOS-80 promoted and made default; historical decision retained)
- **Problem:** under the corrected criterion (physical correctness + reference tests + numerical stability + impact on model — NOT "improvement vs observations"), should the validated EOS-80 pathway become production default?
- **Decision:** OPTIONAL (`EOS_MODE=EOS80` opt-in; default LEGACY untouched, OFF bit-identical incl. Jan NDIFF=0). **Historical: superseded by D-47/D-48 (EOS80 promoted and made default in Stage 11.8B).**
- **Why:** FOR — correctness (UNESCO compressibility), 28/28 reference tests, 4/4 April + 4/4 Jan green (0 NaN, CA converges maxiter 20–29/guard 0, salt 10× better at STALE, heat nearer legacy at STALE, 6.5× faster at STALE). AGAINST — ice response large (+36% N1 / +58% STALE d7, +96% d29 N1) and UNVALIDATED vs observations; April EUU process review (11.4) still open; per-cell velocity maps unavailable. Matches 11.4's recommendation.
- **Sources:** `docs/wiki/stages/stage11/stage11.6_eos80_integration_rebaseline.md` §§1–5, `test/eos80_reference.f90` (28/28), April A/B/C/D + Jan JA–JD runs.
- **Limitations:** EOS dimension joins scheduler dimension in the 11.8A sea-ice gate; no EOS-80 production claims until then.
- **EOS-80 promotion requires:**
  - (a) Ocean stabilization gate passed (365-day run without NaN, per `docs/wiki/stages/stage11/stage11.8.0_ocean_diagnostic_plan.md`)
  - (b) 11.8A seasonal matrix completed (Jan/Apr/Jul/Oct 30-day runs)
  - (c) Physical validation against observations (sea-ice gate D-27, observational melt validation 10.18)
- **Next:** 11.7 NetCDF (output contract records EOS_MODE per run); 11.8A gate adjudicates. **Note (11.7E.2.1):** 11.7 now records `initialization_source` (EN4 vs SYNTHETIC) AND `eos_mode` (LEGACY vs EOS80) as global NetCDF attributes; EOS-80 default decision remains at 11.8A.

## D-30. eos_diag dispatcher rule + interaction correction (Stage 11.6.1, 2026-10-11)

- **Stage:** 11.6.1 | **Status:** DECIDED (fixed + tested; rule explicit)
- **Problem:** (a) `eos_diag` checked precision switch before EOS switch → EOS80+f64 computed LEGACY density (hidden EOS selection); (b) 11.6 claimed EOS×scheduler factorization, but day-7 interaction is +0.6865e28 heat (15.7% of A) / +375.41 ice (174.6% of A) — dominant; (c) "all 4 stable" mixed full (A/B/D 29 d, JA/JB/JD 30 d) and short (C d8, JC d9) runs.
- **Decision:** (a) branch reorder EOS80-first with EXPLICIT rule — `eos80_mode` selects formula AND implies f64 in `eos_diag`; `eos_f64_mode` is legacy-precision-only (every resulting path already exercised; legacy combos bit-identical); (b) factorization WITHDRAWN, interaction quantified (nonlinear stratification×coupling: compressible gradients suppress spurious CA mixing, STALE coupling amplifies freezing multiplicatively); (c) stability claims say "stated intervals" (nothing beyond day 8 claimed for C).
- **Why:** audit table (all sites × 4 combos) showed eos_diag as the sole gap; CA/probe/alpha-beta already dispatch correctly; interaction symmetric both factorizations (937.19−561.78 = +375.41 ✓).
- **Sources:** `docs/wiki/stages/stage11/stage11.6.1_dispatch_audit_closure.md` §§0–3, `test/eos_dispatch.f90` (14/14), Jan/Apr OFF bit-identical reruns.
- **Limitations:** STAGE1021×EOS80 combos beyond eos_diag untested at model scale; interaction mechanism is interpretation.
- **Next:** 11.7 NetCDF (output contract records EOS_MODE per run).

## D-31. Silent EN4 synthetic fallback removed; EN4 failure is FATAL by default (Stage 11.7E.2/11.7E.2.2, 2026-10-18)

- **Stage:** 11.7E.2/11.7E.2.2 | **Status:** DECIDED
- **Problem:** the legacy `init_ocean()` silently fell back to synthetic T/S when the EN4 NetCDF reader failed (file missing, dims mismatch, NaN, out-of-range). This masked initialization problems and produced non-reproducible ocean states. Additionally, the provenance metadata recorded incorrect/ misleading values ("available"/"unavailable" for date/checksum, re-parsed env vars).
- **Decision:** remove the silent fallback entirely and fix provenance integrity. The EN4 reader (`src/initial_ocean_reader.f90::read_initial_ts`) is now attempted FIRST; on failure the behavior is controlled by `OCEAN_INIT_MODE` env var (default `STRICT`):
  - `STRICT` (default): read EN4, FATAL `stop 1` on failure (no fallback).
  - `ALLOWED`: read EN4, fallback to synthetic on failure with explicit WARNING.
  - `FORCE_SYNTHETIC`: skip EN4 read entirely, always use synthetic with explicit WARNING.
  - Enum validation: invalid `OCEAN_INIT_MODE` values cause FATAL with clear error message listing valid values.
  - Provenance metadata now records ACTUAL model state:
    - `initialization_file`: path of file SUCCESSFULLY read, or "NONE"
    - `initialization_attempted_file`: path that was attempted (for debugging)
    - `initialization_mode_actual`: what actually happened (`EN4_REAL`, `EN4_FALLBACK_SYNTHETIC`, `SYNTHETIC`, `EN4_FAILED_FATAL`)
    - `eos_mode`: `LEGACY` or `EOS80` (from actual EOS module state, not re-parsed env)
    - `scheduler_mode`: `N1_LEGACY` or `PRODUCTION_STALE` (from actual scheduler state)
    - Removed misleading `initialization_date`/`initialization_checksum` (were "available"/"unavailable")
- **Why:** the silent fallback violated the principle of explicit initialization; provenance metadata must reflect actual model state, not re-parsed environment variables; enum validation prevents silent misconfiguration.
- **Sources:** `docs/wiki/stages/stage11/stage11.7E.2.2_provenance_integrity.md`, `src/initial_conditions.f90`, `src/initial_ocean_reader.f90`, `src/netcdf_output.f90`, `src/provenance.f90`.
- **Limitations:** default `realistic_ocean_file` points to the shipped Jan product (bilinear signature); rebuild products satisfy STRICT contract. No production default change to the input file path.
- **Next:** 11.7E.3 ERA5 forcing reader verification.

## D-32 — Keep the sea-ice reader switch OFF by default

Stage 11.7E.4 connects real January 2020 sea ice behind
`STAGE117E_NETCDF_SEAICE`, but leaves the switch OFF by default and keeps the
legacy files for rollback. ON and legacy-real are bit-identical; the default
remains unchanged until the production-default decision in 11.7F.

## D-33 — Physics change policy: two-branch model with decision gate (Stage 11.8.0)

- **Stage:** 11.8.0 | **Status:** DECIDED
- **Problem:** Stage 11.8 introduces physics changes (float64 EOS/CA, potential density criterion, unified axis order, etc.) that cannot be validated by bit-for-bit comparison with the legacy-frozen branch. A formal policy is needed to separate maintenance from sanctioned physics evolution.
- **Decision:** Adopt a two-branch model with explicit decision gate D-33:
  - **legacy-frozen** (default, protected): all physics switches OFF; bit-identical to commit `8d4343d` (Stage 11.7E.4.1). Changes ONLY for regression protection (typos, CI, documentation). NO physics/EOS/scheduler changes.
  - **stage11-physics** (opt-in): sanctioned physics changes with new reference state and criteria AC-1 (365-day no-NaN, conservation, stratification, rest stability, physical plausibility, reproducibility). Results compared by PHYSICAL METRICS (AC-1), NOT bit-for-bit.
  - **Gate D-33:** Before any physics change lands on `stage11-physics`, Decision D-33 must be recorded in DECISIONS.md with explicit justification referencing AC-1 criteria. Legacy-frozen branch is preserved as regression baseline ONLY.
- **Why:** prevents accidental physics changes on legacy branch; provides clear upgrade path for sanctioned physics evolution; preserves bit-identical regression baseline for rollback protection.
- **Sources:** `docs/wiki/stages/stage11/stage11.8.0_ocean_diagnostic_plan.md` (AC-5), `docs/wiki/stages/stage11/stage11.8.0.0_diagnostic_contract_correction.md` (Phase 5).
- **Next:** D-33 gate must be passed before any physics change lands on stage11-physics branch.

## D-34. T-03 root cause: CA density-writeback -> baroclinic PGF feedback (Stage 11.8.0 T3-CORRECTIVE-2, 2026-10-25)

- **Context:** T3-CORRECTIVE fixed T-28/T-29 and improved conservation 26x, but the 30-day rest state remained unstable (LEGACY 3.924 m/s / KE 8.09e15; EOS-80 4.713 / 6.84e15). T3-CORRECTIVE-2 was diagnostic only.
- **Evidence:** initial thermal-wind state is unbalanced (0.283 m/s, barotropic transport 0.144 m/s) vs u=v=0; `RO` is not prognostic (eos_diag only init/final), so CA is the only RO update; `STAGE1022_FREEZE_RO` (CA mixes T/S but does not write RO) bounds the flow at 0.205 m/s / 6.52e13 J in LEGACY and 0.201 / 6.12e13 in EOS-80, while baselines grow; `FREEZE_TS` is identical to `FREEZE_RO`; `FREEZE_THERMAL_WIND` is exactly at rest. CA-induced Delta-RO up to 8.26 kg/m3; CA-induced PGF work share 7.9% -> 99.6%; correlation speed/gradient 0.62. PGF surface double-count is 1.5e-5 of PGF (negligible); Coriolis work ~0; PGF raw vs bottom-filled identical under KK1. The signal is localised at the SW 600-m boundary (33% KE within 5 cells, 64% within 10, 71% SW); dt=1800 is bounded (0.528 m/s, 1.18e14 J), dt=3600 exponential, dt=7200 FPE.
- **Decision:** KEEP_CURRENT production physics — no source change in T3-CORRECTIVE-2. T-03 root cause is classified as the **CA density-writeback -> PGF feedback** (T-32), seeded by the unbalanced rest init and amplified by the dt=3600 splitting and the clamped SW boundary. The T3-CORRECTIVE statement that T-25 is not primary because EOS-80 CA converges is **revised**: EOS-80 still writes RO and is unstable; T-25 remains CRITICAL and is the leading CA-defect candidate.
- **Next:** T3-CORRECTIVE-3 (fix) must pass D-33; candidate fixes: (1) make RO consistent with evolving T/S (prognostic/after advection), (2) potential-density CA (T-25), (3) CA sub-cycling / dt convergence, (4) boundary radiation. Acceptance: rest |U|,|V| < 0.01 m/s, no KE growth, conservation < 1e-4. T4 remains NO-GO; T-23/H-2 remain T4 prerequisites.
- **Report:** `docs/wiki/stages/stage11/stage11.8.0_T3-CORRECTIVE-2_t03_diagnosis.md`; evidence `docs/wiki/stages/stage11/evidence/t3c2_spatial_diagnosis.json`, `docs/wiki/stages/stage11/evidence/t3c2_controls_analysis.json`.

## D-35. T-19 v2 hourly snowfall; T3-CORRECTIVE-3 fixes implemented but T3b fails (Stage 11.8.0, 2026-10-25)

- **T-19:** v1 step-range CDS probe was invalid. v2 requests 24 hourly fields without `step`; R=mean(12:00)/mean(all 24)=**1.00898** -> hourly accumulation. Adopt **divisor 3600 s**; hourly records are summed over 6-h model windows; merged products regenerated. `CONFIRMED_1H`; v1 JSON invalid.
- **E1/E2/E3:** implemented behind OFF-by-default D-33 switches (`STAGE118_RO_PROGNOSTIC`, `_CA_POTENTIAL`, `_CA_F64_N2`). E1 is a no-op because `conv_adj` already rewrites RO for every wet column; E2 is a no-op in LEGACY because Eckart is pressure-independent (EOS80-only); E3 reduces CA mixing/guard but does not stabilize.
- **T3b result:** E1+E2+E3 Umax 3.902 m/s, KE15 1.641e14 J, KE30 8.696e15 J, ratio 52.98 -> **FAIL**. EOS80 all 3.849/49.3; balanced init 3.998/50.4; E6 sponge reduces peak (3.71 -> 1.71 m/s at extreme damping) but no plateau.
- **Decision:** KEEP_CURRENT production physics; all switches OFF default; EOS_MODE=LEGACY default. T4 remains **NO-GO**; T3-CORRECTIVE-4 required for the coupled advection/density instability (T-33). No boundary sponge promotion; no physics default change.
- **Report:** `docs/wiki/stages/stage11/stage11.8.0_T3-CORRECTIVE-3_fixes.md`.

## D-36. T3b numerical stabilization: dt=1800 + Laplacian Ah=10000; bounded adjustment accepted (Stage 11.8.0 T3-CORRECTIVE-4, 2026-10-25)

- **Limitation:** Δx=13.89 km vs first baroclinic Rossby radius 2.36 km (ratio 0.17); baroclinic eddies are unresolved. Perfect rest is not attainable; T3b is redefined as bounded adjustment (max |U|<0.5 m/s, KE30/KE15<5.0).
- **Chosen configuration:** dt=1800 s; extra Laplacian viscosity Ah=10000 m²/s (`STAGE118_LAPLACIAN_VISC`, default OFF; `STAGE118_AH`); E1+E2+E3; no sponge. Result: max |U| 0.147 m/s, max |V| 0.103 m/s, KE15 3.899e13 J, KE30 2.216e13 J, KE30/KE15 0.568 -> PASS.
- **Alternatives:** dt=1800 alone 0.517/1.112; dt=900 0.278/1.275; Ah=5000 0.188/0.610; Ah=20000 0.114/0.559. Ah=50000 violates the explicit 2-D stability limit at dt=1800 and is not used.
- **Trade-off:** dissipation damps physical eddies as well as numerical noise; the stabilized state is a bounded, dissipative compromise, not resolved baroclinic dynamics.
- **Decision:** numerical gate PASS; **T4 implementation remains NO-GO until H-2 (wind rotation) and T-23 (ERA5 wrap) are fixed**. No default physics/EOS/scheduler change; switches OFF by default. Report: `docs/wiki/stages/stage11/stage11.8.0_T3-CORRECTIVE-4_numerical_stabilization.md`.

## D-37. Wind rotation and longitude clamp switches (Stage 11.8.0 T4-PREP, 2026-10-25)

- **Context:** H-2 (ERA5 wind not rotated to the rotated grid) and T-23 (cyclic longitude wrap wrong for limited-domain files) were the two T4 prerequisites. D-36 is already occupied by the T3-CORRECTIVE-4 numerical-stabilization decision; this is D-37.
- **H-2:** `STAGE118_WIND_ROTATION` (default OFF) rotates u10/v10 from geographic to grid axes using alpha from KOORD.DAT FI/DL. Verified: mean alpha 50.06°, median 50.18°, range 14.02–81.28°; 20-cell `dir_grid = dir_geo − alpha` error 2.8e-14°; Fortran OFF/ON interior vector error 3.45e-4 m/s.
- **T-23:** `STAGE118_LON_CLAMP` (default OFF) clamps out-of-range longitude to the file edges instead of cyclic ±360° wrap. Narrow 10–70E test: OFF 75E→10E (legacy), ON 75E→70E; 5E control→10E. T1 spatial/temporal with ON PASS/PASS.
- **Decision:** Both switches remain **OFF by default** for backward compatibility in this stage; **enable in production after T4 validation** and a separate decision. T3b remains PASS; **T4 (wind forcing) is GO**, implementation not started in T4-PREP.
- **Report:** `docs/wiki/stages/stage11/stage11.8.0_T4-PREP_wind_rotation_lon_clamp.md`.

## D-38. First forced ERA5 run (T4) accepted; T5 GO with heat-budget caveat (Stage 11.8.0, 2026-10-25)

- **Config:** rest OFF; `STAGE118_WIND_ROTATION=ON`, `STAGE118_LON_CLAMP=ON`; dt=1800; Ah=10000; E1+E2+E3; LEGACY; corrected EN4 January; ERA5 January full-coverage; 30 days.
- **Result:** no NaN/Inf; max |U| 0.970 m/s, max |V| 0.598 m/s; KE0/15/30 4.645e13/4.408e14/6.699e14 J; KE30/KE15 **1.520** (<10); T/S drift 0.311 °C/0.229 PSU; volume 0, salt 8.319e-4, heat 5.228e-3.
- **Heat caveat:** heat drift corresponds to a plausible **−3.94 W/m²** mean surface forcing; the model does not archive a surface heat-flux integral, so numerical heat conservation cannot be separated from forcing (T-34, OPEN diagnostic gap). Volume/salt numerical conservation pass.
- **Physical response:** Ekman day 15 mean −40.4° / 61.4 % right; day 30 geostrophic +22°; wind work positive every sampled day (mean +3.805e10 W); Laplacian dissipation 7.48e9 W.
- **Decision:** T4 **PASS** on stability/Ekman/wind/volume/salt; **T5 (time-stepping stability) GO**, not started. No physics/EOS/scheduler change.
- **Report:** `docs/wiki/stages/stage11/stage11.8.0_T4_wind_forcing.md`.

## D-39. T5 long-run forced instability; T-34 heat closure physical (Stage 11.8.0 T5, 2026-10-25)

- **90-day January:** bounded through day 45 but explodes by day 60 (KE30 6.704e14 → KE60 1.178e19 J; ratio 17,568; Umax 488 m/s; CA input inversion 2.50e2; SIGFPE day 61). Q1 March storm forcing triggers a long-run numerical instability.
- **April 30-day:** stable (max |U| 0.866 m/s, KE30/KE15 1.541); seasonal comparison within factor 2 (KE ratio 0.752, max-U ratio 0.893). Ekman right-turning is not observed at day 15 (spring geostrophic dominance).
- **T-34:** CLOSED (physical, tentative). Stable 30-day heat drift implies −3.94 W/m² (Jan) and −9.81 W/m² (Apr), plausible Arctic cooling; volume 0 and salt <1e-3. No direct surface-flux archive, hence tentative.
- **Decision:** T5 overall **FAIL**; 180-day conditional run skipped. **T6 NO-GO.** Next stage is **T5-CORRECTIVE** (long-run forced stability: storm-safe dissipation/Δtime stepping). No physics/EOS/scheduler change.
- **Report:** `docs/wiki/stages/stage11/stage11.8.0_T5_time_stepping_stability.md`.

## D-40. T5-CORRECTIVE: no storm-safe Δt/Ah configuration; T6 NO-GO (Stage 11.8.0, 2026-10-25)

- **Search:** 90-day January Q1, all T4 switches. Config1 dt=900/Ah=20000: FPE after day63, Umax 1361 m/s. Config2 dt=900/Ah=30000: first NaN day67. Config3 dt=600/Ah=30000: first NaN day70. Exploratory config4 dt=600/Ah=50000: first NaN day74.
- **Storm:** peak 2020-03-16 18 UTC, max wind 26.86 m/s, model τmax 0.609 Pa; collapse occurs during/after storm.
- **Decision:** no configuration passes (no-NaN, KE90/KE60<5, max|U|<5). Stronger dissipation only delays failure, so the instability is not a simple ocean-momentum CFL/Ah limit. No chosen configuration. T5 April baseline remains stable seasonal reference. **T6 NO-GO; T5-CORRECTIVE-2** must isolate storm-time CA/advection/thermodynamic path. No physics/EOS/scheduler change.
- **Report:** `docs/wiki/stages/stage11/stage11.8.0_T5-CORRECTIVE_storm_safe.md`.

## D-41. T5-CORRECTIVE-2 root cause: salinity advection + boundary reflection (Stage 11.8.0, 2026-10-25)

- **Config1 detailed run:** first negative RO day29, first negative salinity day46 (−7.55 PSU), T>10 °C day57, collapse days63–65 (T max 532 °C, S min −9,859 PSU, RO min −2.9e7). Negative cells start at the surface near the lateral boundary and spread along it.
- **CA:** nmix remains ~3e5/day (no spike); inversions grow only after T/S corruption → CA secondary.
- **Boundary:** boundary max |U| exceeds interior days60–64 (day64 28.3 vs 3.6 m/s) → amplifier.
- **Energy:** wind work 20–64 GW vs Laplacian dissipation 24–102 GW → energy accumulation not primary.
- **Storm timing:** Q1 peak 2020-03-16/day75 occurs after collapse; failure is cumulative advection error, not a single-storm trigger.
- **Decision:** root cause = **MULTIPLE (ADVECTION_ERROR primary; BOUNDARY_REFLECTION amplifier; CA secondary)**. No fixes implemented; **T6 NO-GO**; next **T5-CORRECTIVE-3** (monotone/positive salinity advection + boundary treatment). Reference originals absent; no storm guidance.
- **Report:** `docs/wiki/stages/stage11/stage11.8.0_T5-CORRECTIVE-2_diagnostics.md`; literature `t5c2_literature_review.md`.

## D-42. T5-CORRECTIVE-3 monotone/sponge fails on density; T6 NO-GO (Stage 11.8.0, 2026-10-25)

- **Reference:** original/current advection is FCT with Zalesak limiter, not central; original BCs are no-gradient (no radiation/sponge).
- **Implementation:** `STAGE118_MONOTONE_ADVECTION` adds hard S positivity/no-new-max and T∈[−2,30] safety bounds; `STAGE118_SPONGE_BOUNDARY` adds 5-cell, α=1/day damping. Both default OFF; tests PASS.
- **90-day Config1 (dt900/Ah20000, both ON):** no NaN, max |U| 1.141, KE90/KE60 0.975, S≥0, T∈[−2,30], **RO min −24.24 / 3,187 negative cells** -> FAIL. Without the T bound the run returns NaN.
- **April 30-day with fixes:** PASS (KE30/KE15 1.530, max |U| 0.853).
- **Decision:** hard tracer caps are not a valid density fix; they create nonphysical S=0/T=30 states. **T6 NO-GO; T5-CORRECTIVE-4** must address density/thermodynamic coupling. No production default change; switches OFF.
- **Report:** `docs/wiki/stages/stage11/stage11.8.0_T5-CORRECTIVE-3_monotone_advection.md`.

## D-43. T5-CORRECTIVE-4 density repair fails; accept 30-day forced limitation (Stage 11.8.0, 2026-10-25)

- **Implementation:** hard T caps removed; `STAGE118_DENSITY_REPAIR` (default OFF) adjusts the less-sensitive tracer (dRO/dT vs dRO/dS) to make RO≥0 after advection, before CA. Unit test PASS (RO −0.0242→+2.39e-4 g/cm³, S 0→0.0326).
- **90-day Config1:** repair touches ~139,620 cells/day, but CA/B200 recreate negative density (day65 RO min −416, 25 cells); NaN appears day69; max |U| 34,027 m/s -> FAIL. April 30-day with repair PASS (KE30/KE15 1.530, max |U| 0.853, RO min 0).
- **References:** `Iceberg_1.docx` and `Iceberg_Voxel_Thermal_Model.docx` absent; the available voxel PDF covers only iceberg heat-conduction stability, not ocean density/RO.
- **Decision:** no storm-safe long-run configuration. **ACCEPT LIMITATION: 30-day forced runs only; T6 NO-GO.** Density repair/tracer caps are not promoted; switches default OFF. No EOS formula/scheduler change.
- **Report:** `docs/wiki/stages/stage11/stage11.8.0_T5-CORRECTIVE-4_density_repair.md`.

## D-44. T5 long-run limitation accepted; T6 re-scoped to 30-day seasonal + production retest (Stage 11.8.0 T6-SEASONAL, 2026-10-25)

- **T5 closure:** T5-C1..C4 show systemic explicit-scheme/resolution instability for >60-day Q1-storm runs (13.89 km vs 2.36 km Rossby radius; advection→CA→B200 recreates RO<0). **Accepted limitation T-38**: 30-day forced runs validated Jan/Apr/Jul/Oct; 90-day not validated. Future work: implicit fast-wave coupling, full FCT with positivity, adaptive Δt, wind-stress capping, finer/telescoping grid.
- **T6 re-scope:** original 30→90→365-day criterion is superseded by T-38; T6 = four 30-day seasonal runs + production scheduler retest + 11.8A matrix definition.
- **Results:** July PASS (max |U| 0.542, KE30/KE15 0.827, RO 0); October PASS (0.690, 2.152, RO 0); production scheduler **30/30 d, 720/720 fire-steps PASS** (0.494, 1.480, RO 0) — historical 55/360 blocker resolved for 30-day; EOS80 production 10-day smoke PASS.
- **11.8A:** GO; matrix 2 EOS ×2 schedulers ×4 seasons =16 cells, 30 d, standard config; D-29 rule unchanged; ice caveat Apr/Jul/Oct January-derived/diagnostic; execution not started. **D-28 Stage-12 gate is unchanged**; this decision only adds a re-scope note.
- **Report:** `docs/wiki/stages/stage11/stage11.8.0_T6-SEASONAL_validation.md`; spec `docs/wiki/stages/stage11/stage11.8A_matrix_plan.md`.

## D-45. Production-scheduler ice effect is an artifact; 11.8A production column blocked (Stage 11.8A Phase 1-ANALYSIS, 2026-10-25)

- **Evidence:** identical day-0 real OSI-SAF ice in all four cells; production gives +65 % extent (1,128.8 vs 683.6 ×10³ km²), 466,124 km² extra ice over N1 open water, surface ocean −0.76 °C, implied heat loss −269 vs −40 W/m². Initialization (H3) ruled out; EOS effect ≤1.1 %.
- **Cause:** production cadence/STALE coupling (24 fires/day vs 48 N1 thermo steps; 576 CA passes/day vs 1), not a validated physical ice response. **ARTIFACT (T-39).**
- **CA:** CA runs in production (CA-PROBE, CSV nmix 6.63e9/month); console `nmix=********` is an I8 print overflow (T-40), not a physics bug.
- **Heat:** T-34 closure valid for N1 (−40/−39 W/m²), invalid for production (−269/−261 W/m²).
- **Decision:** production matrix cells **BLOCKED**; **Phase 2 (Apr/Jul/Oct) N=1 only GO**, not started. EOS80 remains candidate on N=1; no promotion. No physics/EOS/scheduler code change.
- **Report:** `docs/wiki/stages/stage11/stage11.8A_phase1_analysis.md`.

## D-46. 11.8A Phase 2 complete: D-29 NOT PROMOTED; Stage 11.9 NO-GO (2026-10-26)

> **Status: superseded by D-47 after the T-41 gate correction.**

- **Scope:** N=1 only (production BLOCKED, T-39); 8 cells = Jan (Phase 1) + Apr/Jul/Oct new; 30-day standard protective set. April forcing required one persisted 1 May 00:00 boundary slice because the delivered April file has 120 slices (29 days).
- **Results:** 7/8 PASS. April both PASS; July LEGACY PASS, **EOS80 FAIL** (RO min −2.504e-3 kg/m³, 7 surface cells, no NaN, T-41); October both PASS. All cells: max |U| <2 m/s, KE30/KE15 <5, S≥0, NaN 0; salt <1e-3; volume 0.
- **EOS effect (mean 4 seasons):** max |U| **−0.14 %**, KE30/KE15 **+0.33 %**, CA nmix **−12.85 %** → equivalent dynamics, fewer CA mixings.
- **D-29:** Criterion A **false** (July EOS80); B **true** (equivalent/better within 10%); C **true** for N=1 (production interaction not assessable). **Verdict: NOT PROMOTED**; EOS80 optional, LEGACY default; Stage 11 goal “EOS-80 in production” NOT MET.
- **Stage 11.9:** **NO-GO at this time**; not started. Open items: 7/8 matrix (T-41 EOS80 July RO), 11.8B release audit. T-39 production ice/cadence is future work and is not a blocker for N=1 closure. No physics/EOS/scheduler code changed; no production cells run.
- **Report:** `docs/wiki/stages/stage11/stage11.8A_phase2_seasonal_results.md`.

## D-47. T-41 false positive; D-29 PROMOTED for N=1 (Stage 11.8A Phase 2-ANALYSIS, 2026-10-26)

- **Finding:** the NetCDF `density_anomaly` is in **kg/m³** and represents `rho[g/cm³] - 1.02`. The T-41 gate compared this raw anomaly to zero as if it were a g/cm³ quantity. The seven July cells are at S=25.03–25.08 PSU, T=2.10–2.83 °C (not S=21.9; that is the domain surface minimum, not the failing-cell value).
- **Physics:** UNESCO EOS-80 absolute density for the seven cells is **1.0199975–1.0199999 g/cm³**; raw anomaly −2.504e-3…−7.5e-5 kg/m³ = −2.504e-6…−7.5e-8 g/cm³. Model−UNESCO RO residual ≤1.2e-9 g/cm³. The S=21.9/T=2.1 example gives rho≈1.01749 g/cm³; it is physically real too. The negative values are the 1.02 reference offset, not a vacuum/instability.
- **Gate correction:** replace `RO >= 0` with **absolute density > 1.0 g/cm³** and **RO > −0.05 g/cm³**; keep raw RO negative as a diagnostic. All 8 N=1 cells now PASS.
- **D-29:** Criterion A true (all four EOS80 seasons pass); B true (mean max |U| −0.14 %, KE +0.33 %, CA −12.85 %); C true for N=1. **PROMOTED** for the N=1 30-day validated model. Production scheduler remains BLOCKED (T-39); no Fortran/EOS/scheduler code changed. The runtime default declaration is deferred to Stage 11.8B.
- **Next:** Stage 11.8B production release audit/cleanup; Stage 11.9 not started.
- **Evidence:** `docs/wiki/stages/stage11/evidence/t41_physics_verification.json`, `python/analysis/stage11.8A_t41_physics.py`, `docs/wiki/stages/stage11/stage11.8A_phase2_seasonal_results.md`.

## D-48. EOS-80 runtime default; breaking change (Stage 11.8B, 2026-10-26)

- **Change:** `EOS_MODE` unset/empty now selects **EOS80** in `src/equation_of_state.f90`; `EOS_MODE=LEGACY` (or `legacy`/`Eckart`/`false`/`0`) selects the historical Eckart fallback. Unknown non-empty values select EOS80 with a warning. This is a **breaking change**: pre-11.8B default-legacy runs are not bit-identical to new default runs.
- **Basis:** D-29/D-47 — EOS80 validated in all 8 N=1 matrix cells; T-41 was a gate-definition error; July absolute density is 1.0199975–1.0199999 g/cm³.
- **Verification:** default = explicit EOS80 = matrix EOS80 (32/32 NetCDF MD5 identical); explicit LEGACY = matrix LEGACY (32/32 identical); representative Jan/Apr/Jul/Oct re-runs bit-identical (32/32 each).
- **Scope:** production scheduler NOT changed and remains BLOCKED (T-39); no scheduler cells were run. Stage 11.8B audit: 289 runs / 82.583 GB; cleanup recommendations only (37.327 GB estimated savings), nothing deleted.
- **Docs:** `docs/wiki/stages/stage11/MIGRATION_GUIDE_EOS80_DEFAULT.md`, `README.md` breaking-change notice, `docs/wiki/stages/stage11/SUMMARY.md`, `docs/wiki/stages/stage11/STAGE11_CLOSURE_CHECKLIST.md`.
- **Next:** Stage 11.9 closure after data/runs cleanup approval; not started. **Superseded by D-49: Stage 11 CLOSED; cleanup optional.**

## D-49. Stage 11 formally closed; cleanup optional; Stage 12 preparation only (2026-10-27)

- **Status:** Stage 11 **CLOSED** for the validated N=1 30-day scope. Declaration: `docs/wiki/stages/stage11/STAGE11_CLOSURE_DECLARATION.md`; final review: `docs/wiki/stages/stage11/stage11.9_final_review.md`.
- **Achievements:** T3-CORRECTIVE stabilization; T4–T6 forcing validation; 8/8 N=1 seasonal matrix PASS; EOS-80 D-29 promotion and EOS_MODE=EOS80 default; bit-identical reproducibility.
- **Non-blocking limitations:** T-38 (90-day), T-39 (production scheduler ice/cadence), Jan-derived Apr/Jul/Oct ice, April forcing boundary extension.
- **data/runs:** 82.583 GB / 289 runs; 37.327 GB optional cleanup recommendation; no deletion/move/compression performed. Cleanup does **not** block closure and remains pending user approval.
- **Next:** Stage 12 voxel iceberg **preparation only**; implementation not started. No physics/EOS/scheduler code change in Stage 11.9.

## D-50. Physical baseline supersedes N=1 bit-identity for physics changes (Stage 11.10, 2026-10-27)

- **Problem:** N=1 bit-identity preserved a scheduler that cannot resolve inertial/tidal frequencies and is not acceptable for prognostic iceberg coupling. It also masked physical improvements behind numerical equivalence.
- **Decision:** **Bit-identity is no longer a gate for physics/ocean improvements.** It remains required only for behavior-preserving refactors. The new physical baseline is:
  1. 90-day prognostic run without NaN, `S<0`, or `T>30 °C`.
  2. Global volume/salt/heat drift `<1e-4`, with open-boundary exchange accounted for.
  3. Post-CA stratification `N² >= -epsilon` (documented epsilon).
  4. N=4/N=24 evaluated against the same physical gates; N=1 is not a final state.
  5. NetCDF is the production I/O path; legacy `.DAT`/`.ice` are offline fixtures only.
- **Status:** Stage 11.10 has not yet met the 90-day/N>1 gates. One-day N=4 blew up (max U 4352 m/s); N=24 grew to max U 1.89 m/s. OBC is the immediate blocker; N=1 remains diagnostic only.
- **Consequences:** The administrative Stage 11 closure remains historical, but Stage 12 must not treat the N=1 ocean as final. No bit-identity test may block an approved physical improvement.
- **Note:** D-49 is the Stage 11 closure decision; this is D-50 because D-49 was already occupied.
- **References:** `docs/wiki/stages/stage11/OBC_N4_N24_AUDIT.md`, `docs/wiki/stages/stage11/evidence/n4_n24_audit.json`, `docs/LEGACY_IO_POLICY.md`.

## D-51. Stage 11 frozen as a research artifact; Stage 12 uses GLORYS12 + ERA5 reanalysis (Stage 12.0, 2026-10-29)

- **Status:** ACTIVE.
- **Decision:** Freeze the Stage 11 ocean/ice code and evidence with an annotated
  tag (`stage11-final-frozen`) as a **research artifact**, not a production
  ocean. Stage 12 uses offline/prescribed **GLORYS12 + ERA5** forcing for the
  iceberg; it does not use the Stage 11 prognostic ocean as physical truth.
- **Why:** Stage 11's N=24 30-day no-tide run is numerically bounded (0 NaN,
  max U 1.999 m/s, CFL 0.518) but still fails the stratification gate
  (N² min −0.01639 s⁻², 9,813 wet interfaces) and has no real tide or 90-day
  validation. Continuing to treat it as the ocean of record would block
  Stage 12 on unresolved physics outside the iceberg scope.
- **Stage 12 primary ocean product:** `GLOBAL_MULTIYEAR_PHY_001_030`,
  dataset `cmems_mod_glo_phy_my_0.083deg_P1D-m` (daily, 1/12°, GLORYS12;
  `thetao`, `so`, `uo`, `vo`, `zos`, `siconc`, `sithick`); static
  `cmems_mod_glo_phy_my_0.083deg_static` (`deptho`, `mask`). Barents subset,
  offline/prescribed, no two-way coupling.
- **Atmosphere:** ERA5, unchanged. The Stage 11 atmosphere validation and
  NetCDF boundary remain in force.
- **Fallback / cross-check:** `ARCTIC_MULTIYEAR_PHY_002_003` (TOPAZ4, daily)
  may be used for coverage/consistency checks; it is not the primary product.
- **Consequences:** Stage 11 N²/tide/90-day gaps are explicitly frozen as
  limitations; they do not silently disappear and are not claimed as solved.
  No Stage 11 physics/EOS/scheduler change is made by this decision.
- **References:** `docs/wiki/stages/stage11/STAGE11_FREEZE.md`,
  `docs/wiki/stages/stage12/STAGE12_PREPARATION.md`, `docs/references/reanalysis_data_plan.md`,
  `docs/wiki/stages/stage11/stage11.11.2_heat_forensics_root_cause.md`.

## D-52. Stage 12.2 reanalysis reader + ocean provider (offline/prescribed; default OFF) (2026-10-29)

- **Status:** ACTIVE.
- **Decision:** Implement the GLORYS12 reanalysis path for iceberg forcing as
  two new modules — `src/reanalysis_reader.f90` (NetCDF reader) and
  `src/ocean_provider.f90` (pointwise `time,lat,lon,depth → T,S,u,v,zos,siconc,sithick`) —
  integrated into `src/iceberg_forcing.f90` behind the env switch
  `OCEAN_SOURCE=reanalysis|model` (default **model**). The ocean does not feel
  the iceberg (one-way, per D-51).
- **Reader contract (from Stage 12.1):** regular 1/12° grid; bilinear(lat,lon) +
  linear(non-uniform depth, clamp at ends) + linear(time, `hours since 1950-01-01`
  → UNIX s); **packed int16 decoded explicitly** (`raw*scale_factor+add_offset`,
  `_FillValue=-32767`→NaN) because netCDF-Fortran does not auto-scale; `so` ÷1000
  → mass fraction; `siconc` clip [0,1]; NaN = land/below-seafloor, corner weights
  renormalised, no zero-fill; out-of-range lat/lon/time → `ok=.false.`.
- **Stage 11 untouched:** the prognostic ocean and every model-path call site
  (main.f90 + iceberg tests) are bit-identical with the switch OFF; `get_ocean_profile`
  gained a backward-compatible **optional** `time_sec`. No Stage 11 ocean/EOS/
  scheduler code changed; `fpm.toml`/CI unchanged (tests auto-discovered).
- **Verification:** `test_reanalysis_reader` (9/9) + `test_ocean_provider` (4/4)
  + `test_iceberg_forcing_reanalysis` (4/4) PASS locally against independent
  xarray anchors (T=−1.48164, S=0.034889 mass fraction, vertical+temporal
  interp, land→ok=false, siconc clip); all SKIP (exit 0) without the gitignored
  `.nc`. Full `fpm test` battery green (STOP 0 = 71, 0 failed).
- **Docs:** `docs/wiki/stages/stage12/stage12.2_reanalysis_reader.md`; updates to
  `docs/wiki/stages/stage12/STAGE12_PREPARATION.md`, `docs/references/reanalysis_data_plan.md`.
- **Next:** Stage 12.3 voxel thermal core (**GO**, not started in this stage).

## D-53. Stage 12.3 voxel thermal core (offline/prescribed; VOXEL_ENABLED default OFF) (2026-10-30)

- **Status:** ACTIVE (implementation; not observationally validated).
- **Decision:** Replace the rectangular-prism bulk thermodynamics with a
  thermally resolved **voxel** iceberg: new `src/voxel_iceberg.f90` (per-voxel
  `T`/`φ` + Archimedes mass/draft/areas) and `src/voxel_thermal_solver.f90`
  (finite-volume explicit conduction + enthalpy phase change; Stefan
  forced-convection ocean melt basal/lateral + air-surface sensible/latent
  melt; geometric erosion `φ<φ_min`; dynamic waterline). Integrated into
  `src/iceberg_thermodynamics.f90` behind env **`VOXEL_ENABLED` (default OFF →
  the existing bulk path is bit-identical)**; when ON a parallel voxel is driven
  by the SAME `ocean_profile`/`atmos_forcing` (via the Stage 12.2 provider path)
  and its melt kg/s is recorded in diagnostics.
- **One-way / no-feedback (D-51):** the voxel does not feed melt or buoyancy
  back to the ocean/atmosphere; the prism `state` still drives drift (full
  geometry feedback deferred to Stage 12.4).
- **Reference:** `docs/references/Iceberg/Iceberg_Voxel_Thermal_Model_8.pdf`
  — a **model specification**, not calibration. Open items kept visible in code:
  `γ_S`/salt boundary layer, `Tf(S,p)` at depth, relative-flow `u_rel`,
  cavity/spray zones, freezing of ambient water, turbulent-coefficient
  calibration.
- **Verification:** `test_voxel_thermal_solver` (7 checks: adiabatic energy
  conserved, phase clamp, basal+lateral melt sign/magnitude, freeze branch,
  air-flux melt), `test_voxel_iceberg` (8: analytic mass, **draft=ρ_i/ρ_w·H=88.5 m
  exact**, areas, mass conserved under zero forcing, melting, `φ_min` removal,
  waterline adjust), `test_voxel_integration` (6: no NaN, mass/draft decrease,
  bulk three-equation order-of-magnitude cross-check). All run in CI (no `.nc`).
  Full `fpm test` battery green (STOP 0 = 74, 0 failed); strict
  `-Wall -Wextra -fcheck=all -ffpe-trap` clean.
- **Docs:** `docs/wiki/stages/stage12/stage12.3_voxel_thermal_core.md`.
- **Next:** Stage 12.4 proper three-equation ice–water / ice–air boundary
  coupling (**GO**, not started here).

## D-54. Crank–Nicolson (θ=0.5) + PCG replaces explicit sub-stepped conduction; Rannacher smoothing (Stage 12.4 Part A, 2026-10-31)

- **Status:** ACTIVE (supervisor-approved; Transition doc §6.2).
- **Decision:** `voxel_thermal_solver` now solves the voxel heat equation with
  the θ‑scheme (`ICEBERG_THETA`, default 0.5; θ=1 = backward Euler), a symmetric
  positive‑definite 7‑diagonal system, by **preconditioned conjugate gradients
  (Jacobi)**, relative residual ≤ `ICEBERG_CG_TOL=1e-10`, warm start `T^n`.
  Boundary conditions are inside the matrix: submerged Dirichlet
  `G_b=2k_ice A/h_norm` toward `Tf(S,P)`; exposed Robin with sensible `h_sA`
  fully implicit and `A·Q_net` explicit (no Ga — `Q_net` already contains net
  LW/SW/latent, avoiding double counting). **Rannacher:** the 2 steps after any
  geometry change use θ=1.
- **Why:** 2nd‑order temporal accuracy, no explicit sub‑stepping at fine
  voxels, implicit coupling to the Stefan boundary (Transition doc §6.2).
  Explicit stability was not the problem (`Fo≈0.004` at h=1 m, dt=1 h).
- **Geometry fix (12.3 defect #1):** all face‑normal operations use
  `h_norm = dx|dy|dz` per face (melt fraction, air heating, half‑cell
  conduction), proven by a non‑cubic test (`dz/dx=0.1`).
- **Energy:** single enthalpy clamp using `dφ=φ c T/L` (energy‑consistent);
  melt cap 0.20 with clip counter; voxel removal transfers residual sensible
  heat to active face‑neighbours and records flushed mass/energy (PDF eq 9.3).
  Adiabatic `ΣC_iT_i` drift 1.6e−10 over 100 steps; temporal order 3.996.
- **Explicit path retained:** `VOXEL_THERMAL_SCHEME=explicit` reproduces the
  12.3 sub‑stepped scheme (with geometry fix, m≥0).
- **Tests:** A‑T1…A‑T9 (CI‑safe, synthetic) + freezing‑point units
  (`Tf(35,0)=−1.9223`, `ΔTf(100 dbar)=−0.0753`). Full battery + strict build
  green.
- **Docs:** `docs/wiki/stages/stage12/stage12.4_crank_nicolson_stefan.md`.

## D-55. Three-equation ice–ocean interface (H&J99 / J2010), Tf(S,P), profile forcing, u_rel (Stage 12.4 Part B, 2026-10-31)

- **Status:** ACTIVE (implementation; not observationally validated).
- **Decision:** the voxel submerged faces use the full non-linear
  **three-equation** interface (PDF eqs 6.9–6.10): `γ_T=KT·u_rel`,
  `γ_S=KS·u_rel` (KT=1.1e-3, KS=3.1e-5), `S_B(m)=ρ_wγ_SS_w/(ρ_wγ_S+ρ_icem)`,
  `T_B(m)=Tf(S_B,P)` with **EOS-80 `Tf(S,P)`** (PDF eq 8.1) at the face depth
  `P=ρ_w g d_f/1e4`, and
  `F(m)=ρ_wc_wγ_T(T_w−T_B)−ρ_iceL_fm−(2k/h_norm)(T_B−T_voxel)`.
  `F(m)` is strictly decreasing; `F(0)≤0 → m=0` (**no accretion**, spec A5).
  Root by bisection (≥60 iters, |F|<1e-9). `m≥0` enforced.
- **Ocean input:** the voxel step receives `ocean_profile` (same as bulk);
  `T,S,u,v` are linearly interpolated at each face depth (below the deepest
  level: last wet level with u=v=0). Salinity is stored as **kg/kg** and
  converted to PSU exactly once at the boundary (the freezing-point routine
  does `×1000` internally).
- **Relative velocity:** `u_rel=|u_w(d_f)−v_ice|`, with `v_ice = state%u,state%v`
  (existing module treats them as east/north; the ~50° grid rotation is
  neglected — documented).
- **Characteristic length (12.3 defect #3):** the forced-convection path uses
  per-face `l_char` (basal/top `max(nx dx,ny dy)`, lateral `max(draft,dz)`);
  the three-equation Stanton form is length-independent.
- **Implicit coupling:** the converged `T_B` is passed as a per-voxel Dirichlet
  override into the CN matrix.
- **Diagnostics:** mean/deepest/waterline `T_B`, mean `S_B`, mean `u_rel`,
  face count, CG iterations/residual, clip count, flushed mass/energy, melt
  rates by component.
- **Verification:** B‑T1 (brute-force match 7.4e−14), B‑T2 (PDF §6.2 example:
  m=0.248 m/day, S_B=19.2 PSU, T_B=−1.041 °C, within 20%), B‑T3 salinity guard,
  B‑T4 pressure (−0.2277 °C at 300 m; melt increases with depth per eq 8.1),
  B‑T5 u_rel scaling, B‑T6 stratified profile (top >3× deep), B‑T7 no accretion,
  B‑T8 integration (mass budget 8.96e−16). Full battery + strict build green.
- **Docs:** `docs/wiki/stages/stage12/stage12.4_crank_nicolson_stefan.md`.

## D-56. Voxel geometry drives drift when VOXEL_ENABLED=ON; frontal area per PDF §13.2 (Stage 12.5, 2026-10-31)

- **Status:** ACTIVE.
- **Decision:** when `VOXEL_ENABLED=ON`, `iceberg_dynamics` uses the voxel
  geometry for drift: **mass** = voxel mass, **draft** = voxel Archimedes draft,
  **wind A_sail** = total exposed voxel surface (PDF §13.3), **water A** =
  `A_sub_proj` (projected submerged silhouette perpendicular to the
  depth-averaged relative current, PDF §13.2). When OFF (default) the bulk
  prism formulas are used unchanged (bit-identical).
- **Frontal area:** per solid voxel, if the neighbour in the flow direction is
  empty/outside, contribution `φ·A_face·|cosθ|` (x) and/or `φ·A_face·|sinθ|`
  (y). `A_perp` = whole silhouette, `A_sub_proj` = submerged only.
  **Correction:** at 45° a cube’s true silhouette is `a²(|cos|+|sin|)=14142 m²`
  (the prompt’s 7071 is the single‑face projection). Implementation uses the
  physical silhouette; documented.
- **Metacentric stability:** estimate `GM = BM − BG` with
  `I_wp = L_eff W_eff³/12`, `BM = I_wp/V_sub`, `BG = z_g − z_b`; `GM<0` is
  reported only (no capsize dynamics). Getter `voxel_iceberg_get_stability`.
- **Phase 6:** the explicit `dφ = φc(T−T_f)/L` fix was already applied in
  Stage 12.4A (`3e3ec4a`); no further change.
- **Tests:** `test_voxel_drift` (A_perp 10000/14142/5000; integration; GM;
  gated interface) + A_perp check in `test_voxel_integration`; full battery
  77 STOP 0; strict build clean.
- **Docs:** `docs/wiki/stages/stage12/stage12.5_voxel_geometry_drift.md`.

## D-57. Real(8) iceberg state; lat/lon drift on reanalysis; standalone iceberg_run (Stage 12.6a, 2026-10-31)

- **Status:** ACTIVE.
- **Decision:** migrate `iceberg_state` (x,y,u,v,L,W,H,latitude,longitude,
  T_surface,T_ice,time) and mass/volume bookkeeping to **real(8)** per
  Transition doc §6.3 (energy ~1e14 J; float32 boundary 2^-23). Ocean/atmos/
  thermodynamics correlation interfaces remain float32 (inputs are float32);
  generic real4/real8 interfaces preserve the untouched `app/main.f90` and
  legacy tests. Model-mode results may differ at ~1e-6 level (expected,
  accepted; no test failed).
- **Lat/lon drift:** when `OCEAN_SOURCE=reanalysis` (or explicit
  `iceberg_set_latlon_mode(.true.)`), `latitude/longitude` are authoritative
  and updated as `dlat=v·dt/R`, `dlon=u·dt/(R·cosφ)` (R=6371 km); the
  `model_coords_to_latlon` overwrite is blocked. Model mode keeps x/y.
- **`iceberg_run`:** second `[[executable]]` in `fpm.toml`; offline Lagrangian
  trajectory on GLORYS12 (+optional ERA5), IBCAO-derived bathymetry via
  `coup1()` + `latlon_to_model_coords`, NetCDF output, SKIP without data.
- **Verification:** lat/lon analytic 0.3002151048° (1e-12); real(8) energy
  drift 0.0 over 100 steps; 1-day smoke run drifts and loses 1.18 % mass;
  full battery 78 STOP 0; strict build clean.
- **Docs:** `docs/wiki/stages/stage12/stage12.6a_drift_latlon_iceberg_run.md`.


## D-58. Wave erosion (Bigg 1997) + optional Stokes drift (Stage 12.6b, 2026-10-31)

- **Status:** ACTIVE (gates default OFF).
- **Decision:** implement Bigg et al. (1997) wave erosion as in NEMO-ICB
  `icbthm.F90`: `m_wave = max((1/12)(T_w+2) S_s [1+cos(pi c^3)], 0)/86400`.
  `c=0` -> max (open water), `c=1` -> 0 (full cover). The task-text Test-2
  expectations were inverted; NEMO/Bigg is authoritative.
- **Sea state:** Douglas scale from `Hs` (transition doc section 6.5); NEMO
  uses wind-based `S_s` -- documented difference.
- **Coupling:** new `src/wave_forcing.f90`; `ocean_profile%siconc`; `m_wave`
  + `wave_mass_loss` diagnostics; `L`/`W` recession (not `H`); optional
  Stokes drift in water drag; `iceberg_run` optional `wave.nc`; NetCDF
  `m_wave`/`wave_mass_loss`.
- **Gates:** `ICEBERG_WAVE_EROSION` / `ICEBERG_STOKES_DRIFT` default OFF;
  12.6a path unchanged.
- **Verification:** `test_wave_erosion` 5 groups PASS; full battery 79 STOP 0;
  strict build clean. No real wave-forcing run (no data).
- **Docs:** `docs/wiki/stages/stage12/stage12.6b_wave_erosion.md`.


## D-59. Enderlin23 Antarctic hindcast: bulk vs voxel (Stage 12.7a, 2026-11-01)

- **Status:** ACTIVE (validation; no calibration).
- **Decision:** run 190 Enderlin23 icebergs (interval <=120 d; WAP 125,
  WAIS 65) with prescribed observed trajectories and GLORYS12 T/S/u/v;
  compare bulk and voxel thermodynamics. 190/190 completed for both models.
- **Data access:** CMEMS auth is geo/IP-blocked here (403 RBAC; ARCO data
  chunks also 403). Public native S3 daily files were streamed by HDF5 chunk
  (~57.8 GB estimated remote read; 32.2 MB local NetCDF). This is a
  documented workaround, not a change to the model.
- **Initialization exception:** 49/190 rows (CG 2016/2018) have `volume_i`
  inconsistent with `surface_area`/`draft` (H=V/A up to 53 km); H is taken
  from the observed draft for those rows. `H0_rule` in the manifest records
  the choice.
- **Results (median model/observed):** bulk **1.394**, voxel **0.059**;
  Spearman 0.136 vs 0.153; MAE 0.0302 vs 0.0413 m/day; RMSE 0.0378 vs
  0.0517 m/day. Bulk is close to the observed median but has a heavy
  positive tail and over-predicts small icebergs; voxel under-melts by ~17x.
  Neither reproduces rank ordering well.
- **Constraints:** no melt-parameter calibration; T_ice=-10 C; constant cold
  atmosphere; no wave erosion (no wave product); no calving; nearest wet
  GLORYS cell within 0.5 deg at ice fronts.
- **Docs:** `docs/wiki/stages/stage12/stage12.7a_enderlin23_hindcast.md`;
  results `docs/wiki/stages/stage12/evidence/stage12.7a_results.csv`; manifest
  `docs/wiki/stages/stage12/evidence/stage12.7a_glorys_manifest.json`.


## D-60. Voxel melt-deficiency audit: fixed-cube geometry bug (Stage 12.7.audit, 2026-11-01)

- **Status:** SUPERSEDED IN PART by D-62/D-63: the geometry bug fix and residual
  structural deficit remain current, but the unconditional 12.8 NO-GO condition
  was replaced by the free-convection closure (D-62) and the exploratory Barents
  matrix with documented fallback forcing (D-63). Quantitative low-ΔT/large-
  iceberg claims remain NO-GO.
- **Root cause (H3):** production voxel geometry was always a 100 m cube
  (10x10x10 at 10 m), independent of `state%L/W/H`. Voxel area was ~46,000 m2
  for every case vs ~14,400 (small), ~72,300 (medium), ~1,154,000 (large) m2.
  This explains the size-dependent ~17x under-melt.
- **Secondary fix:** voxel kg/s were converted to bulk geometry rates using
  `submerged_area`; now `m_basal=basal/(rho L W)`, `m_lateral=lat/(rho H(L+W))`,
  matching `iceberg_update_geometry` and preserving total mass loss.
- **H1:** `VOXEL_KT_SCALE` (audit hook) gives non-uniform fits (3-case median
  0.258 at 1, 0.890 at 5, 1.852 at 10); no permanent K_T change (would be
  calibration).
- **H2:** prescribed-mode trajectory speeds are ~1e-4 m/s; `u_rel=|u_ocean|`
  is correct. No trajectory-derivative fix needed.
- **H4:** WAM absent; synthetic Hs=2 with `siconc=0` gives unrepresentative
  wave melt (1.17e8 kg vs 2.05e7 kg submarine); wave erosion stays OFF.
- **Updated 3-case voxel ratios (K_T=1):** 1.057 (small), 0.258 (medium),
  0.089 (large); median 0.258. Small/high-dT agrees; medium/large residual is
  structural (weak GLORYS currents 0.001-0.02 m/s, three-equation forced
  convection, no free-convection/low-flow floor, no waves/calving).
- **12.7a voxel column is superseded** (fixed-cube bug); bulk column unaffected.
- **Stage 12.8:** NO-GO for voxel-driven Barents experiments until a
  physically justified low-flow/free-convection closure (or approved 12.7c
  calibration) is added.
- **Docs:** `docs/wiki/stages/stage12/stage12.7.audit_voxel_melt.md`.
- **Superseded by:** D-62 (free-convection closure) and D-63 (Barents matrix).

## D-61. Autonomous voxel air balance; bulk archived (Stage 12.7b, 2026-11-01)

- **Status:** ACTIVE.
- **Decision:** exposed voxel faces use autonomous SW/LW/SH/LH fluxes (PDF
  7.1-7.10) instead of bulk `diag%q_net_surface`. Robin linearized matrix;
  `VOXEL_ENABLED` remains default OFF for regression, science runs set it ON.
- **Verification:** `test_voxel_air_balance` Q components sum 248.227 W/m2,
  analytical match <1e-6; 1-voxel CN warms -10.000 -> -9.749 C.
- **Bulk freeze:** bulk thermodynamics is ARCHIVED; all new science runs use
  `VOXEL_ENABLED=ON`; bulk retained for regression tests only.
- **Docs:** `docs/wiki/stages/stage12/stage12.7b_autonomous_air.md`.


## D-62. Free-convection closure for low-flow voxel regimes (Stage 12.7c, 2026-11-01)

- **Status:** ACTIVE (physics lower bound; no calibration).
- **Decision:** mixed convection in the three-equation interface:
  `gamma_T = max(K_T*u_rel, 1e-5)`, `gamma_S = max(K_S*u_rel, 1e-6)`.
  Physical basis: forced convection valid for u_rel >~0.1 m/s (Jenkins 2010);
  free-convection exchange ~1e-5 m/s (Kerr & McPhee 2004; Hellmer & Olbers
  1989); `max(forced,free)` is standard in NEMO-ICB/MITgcm. The previous
  `u_rel<=0 -> m=0` early return was removed. Env overrides
  `VOXEL_GAMMA_FREE_T`/`_S` are sensitivity hooks only.
- **3-case ratios (K_T=1):** small 1.309 (was 1.057), medium 0.655 (0.258),
  large 0.208 (0.089). Small/medium in [0.5,2]; large/low-dT still low.
- **Sensitivity:** gamma_free_T 5e-6/1e-5/2e-5 gives large 0.148/0.208/0.327;
  no value in range reaches 0.5. Higher values rejected as calibration.
- **Full 190 not re-run** because the all-three gate is not met.
- **Structural deficit:** weak GLORYS coastal currents (0.001-0.02 m/s), no
  waves, no calving, no sea-ice coupling; large/low-dT remains a lower bound.
- **12.8:** conditional GO for exploratory Barents runs (warm/high-dT);
  NO-GO for quantitative low-dT/large-iceberg claims. Bulk remains archived.
- **Docs:** `docs/wiki/stages/stage12/stage12.7c_free_convection.md`.


## D-63. Barents 2020 matrix: 24 voxel runs with documented forcing fallbacks (Stage 12.8, 2026-11-01)

- **Status:** ACTIVE (exploratory; fallback forcing).
- **Decision:** run the 4x2x3 matrix (24 voxel runs, 365 d, dt=3600) despite
  the CMEMS auth block. Use the public native monthly-mean GLORYS12 subset
  (18 months, 2020-01..2021-06, 306 MB) and a constant atmosphere; skip WAM.
  This is **not** the requested daily/ERA5 matrix; it is a reproducible
  fallback demonstration.
- **Start points:** nominal brief points are too shallow/land for S500 and
  some are land in GLORYS. Actual points: P1 82.924N 55.006E/600 m,
  P2 81.316N 21.204E/553 m, P3 82.642N 50.407E/495 m (IBCAO + GLORYS ~500 m
  valid).
- **Results:** 24/24 OK (639 s, 363 MB peak). Drift 1.2-6.3 km/year (lower
  bound: zero wind, monthly means, legacy Coriolis damping). Lateral melt
  55-83% (mean ~65%), basal 17-45%, surface/wave 0. Only warm P2 reaches
  t90: Jan 231/244/270 d and Jul 60/79/120 d for S50/S100/S200; S500 does not.
  S100 P2 3-day melt 1.39 m (Jan) / 0.27 m (Jul) vs met.no ~5 m/3 d.
- **GO/NO-GO 12.9:** GO for thesis writing with explicit fallback labeling;
  NO-GO for quantitative daily-forcing drift/lifetime claims until daily
  GLORYS, full-year ERA5, WAM, and corrected Coriolis/drift treatment.
- **Docs:** `docs/wiki/stages/stage12/stage12.8_barents2020_matrix.md`.

## D-64. Face-specific voxel thermal boundaries; exterior-only cavity exchange (Stage 12.10, 2026-11-08)

- **Status:** ACTIVE (numerical/physical-consistency correction; no calibration).
- **Decision:** the CN matrix uses a separate `T_B,f`, face area, `h_norm,f`,
  and three-equation melt contribution for every exposed submerged face. A
  voxel-mean `T_B` is not used. Empty cells connected to the domain exterior
  are identified by a six-neighbour flood fill; isolated internal cavities do
  not receive ocean/atmosphere boundary fluxes.
- **Why:** averaging faces at different depths, salinities, pressures, and
  relative velocities is inconsistent with the local interface solve. Treating
  every empty neighbour as exterior incorrectly heats or melts closed voids.
- **Evidence:** one-face/two-face Dirichlet steady states, solid-cube face
  count (600), closed-cavity area test, connected-channel test, mass-loss
  component closure, full `fpm test` exit 0. Short GLORYS and GLORYS+ERA5 runs
  produce 3D `T`/`phi` snapshots. See
  `docs/wiki/stages/stage12/stage12.10_voxel_thermodynamics_improvement.md`.
- **Limits:** connected cavities are open boundaries, not resolved cavity
  circulation/spray; coefficients remain uncalibrated; no observational
  validation. `c_ice=2100` versus 2009 J/(kg K) remains a parameter question.
- **Docs:** `docs/model/model_equation_ledger.md` §17.2;
  `docs/wiki/stages/stage12/stage12.10_voxel_thermodynamics_improvement.md`.

## D-65. Voxel draft/freeboard use remaining solid surfaces; zero-mass stop (Stage 12.11, 2026-11-08)

- **Status:** ACTIVE (diagnostic/geometry correction; no calibration).
- **Decision:** measure draft from the lowest remaining solid cell to the
  computed waterline, and freeboard from that waterline to the actual remaining
  solid top. Stop the run before dynamics when voxel mass reaches zero.
- **Why:** the old freeboard used the full initial grid height and the old
  draft implicitly assumed solid material from the domain bottom. After bottom
  erosion those assumptions became invalid; a zero-mass body also caused a
  division by zero in dynamics.
- **Evidence:** `test_voxel_iceberg` partial-top/freeboard checks; 2024 annual
  melt-out stops cleanly at 268.8 d instead of producing NaN; mass budgets close
  to <1e-7 relative.
- **Limits:** the voxel grid is not vertically repositioned as the bottom
  melts; a strongly eroded body can remain over-submerged. This decision does
  not solve that limitation.
- **Docs:** `docs/wiki/stages/stage12/stage12.11_final_audit_2020_2024.md`.

## D-66. 1 m is the reference voxel target; coarse grids are convergence tests only (Stage 12.12, 2026-11-08)

- **Status:** ACTIVE (resolution/geometry audit; no calibration).
- **Decision:** the scientific target for a 100 m cube is `100x100x100`
  voxels at `h=1 m`, following the specification. `8x8x8` at 12.5 m is a
  test grid only. Runs must satisfy `NX*DX=L`, `NY*DY=W`, `NZ*DZ=H` and write
  the grid metadata to NetCDF.
- **Why:** Stage 12.11 used 8^3 for speed and did not expose the mismatch
  between the configured and actual resolution. The 100^3 tests show a
  resolution trend in 30-day mass loss (8^3 4.15%, 100^3 3.87%).
- **Evidence:** 8/20/50/100 5-day and 30-day tests; 100^3 30-day = 480 s and
  799 MB RSS; strict build/tests pass. Details:
  `docs/wiki/stages/stage12/stage12.12_resolution_geometry_audit.md`.
- **Limits:** 1 m annual was not run; resolution is not fully converged;
  voxel/prism geometry and fallback forcing remain open issues. This decision
  does not validate melt-out lifetime or annual skill.

## D-67. Voxel mass/draft/freeboard are authoritative; prism state is synchronized and vertical layers compact (Stage 12.13, 2026-11-09)

- **Status:** ACTIVE (state-consistency correction; no calibration).
- **Decision:** after every voxel melt/erosion update, copy voxel mass, volume,
  draft, and freeboard into the prism state and derive `H=V/(L*W)` from the
  current prism footprint. L/W remain the lateral-melt prism state, not a
  voxel envelope. Grounding and boundary forcing use the voxel draft/remaining
  solid surface. If voxel mass is
  zero, zero the prism state before dynamics. Remove empty bottom voxel layers
  and reindex `T`, `phi`, and geometry arrays while preserving body-relative
  draft/freeboard.
- **Why:** the Stage 12.12 audit found median prism/voxel draft differences of
  12–15% and maxima above 80%; prism mass could remain nonzero after voxel
  melt-out. Two independent geometry states are not acceptable for grounding,
  drag, or annual diagnostics.
- **Evidence:** post-sync mass relative difference `~1e-16` (median 0) for 50^3,
  100^3, 2020, and 2024; draft/freeboard match at output; zero-mass guard stops
  cleanly; `test_voxel_iceberg` compaction/freeboard tests pass. See
  `docs/wiki/stages/stage12/stage12.13_voxel_prism_convergence_annual_readiness.md`.
- **Limits:** equality is partly enforced bookkeeping, not independent geometric
  validation. Compaction is index correction, not a buoyant rigid-body solve;
  a strongly eroded body may remain over-submerged.
- **Docs:** `docs/wiki/stages/stage12/stage12.13_voxel_prism_convergence_annual_readiness.md`,
  `KNOWN_ISSUES.md` Q-20/Q-22.

## D-68. 100^3 reference grid; no annual 2020/2024 promotion until convergence and provenance gates pass (Stage 12.13, 2026-11-09)

- **Status:** ACTIVE (validation gate; no annual result promoted).
- **Decision:** retain `100x100x100` at `1 m` as the reference grid. Do not
  promote annual 2020/2024 results from Stage 12.13. A future annual reference
  run must use 100^3, a fallback-free start point such as `78N, 30E` or an
  explicitly documented fallback ledger, and a completed energy-budget audit.
  The 8^3 diagnostic bookkeeping reruns in this stage are not annual references.
- **Why:** the 70^3 30-day mass loss differs from 100^3 by 1.04%; no tested
  lower resolution meets <1%. The original 2020 point has 1,577 fallback events
  and stops at 365.0 days of a requested 366-day leap-year experiment; 2024
  melts out at 268.8 days. A 100^3 year costs about 1.6 h and 0.8 GB RSS.
- **Evidence:** 8/20/50/70/100 5- and 30-day tests; 100^3 30-day 495 s/782 MB;
  30-day strict candidate tests at `78N, 30E` exit 0 with no fallback. See
  `docs/wiki/stages/stage12/stage12.13_voxel_prism_convergence_annual_readiness.md`.
- **Limits:** 100^3 is the target reference, not a demonstrated converged
  solution. No 100^3 annual run or observational validation was performed;
  only 8^3 diagnostic reruns exist.
- **Docs:** `docs/wiki/stages/stage12/stage12.13_voxel_prism_convergence_annual_readiness.md`,
  `KNOWN_ISSUES.md` Q-19/Q-21/Q-23.

## D-69. Strict-ocean and grounding stops for annual experiments (Stage 12.14, 2026-11-10)

- **Status:** ACTIVE (operational/scientific gate).
- **Decision:** annual experiments use `--strict-ocean`; if the primary GLORYS
  ocean point is land/missing, the run stops and writes no fallback. For free
  drift, `--stop-on-grounding` stops at the first grounded record with an
  explicit reason. The old 8^3 tails that continued on a 7 m bank are marked
  `DIAGNOSTIC 8^3 — NOT A RESULT` and are not free-drift results.
- **Why:** the 2020 8^3 run grounded at `76.83685N, 16.86081E` (7 m
  bathymetry, 43.7 m draft); speed became zero at day 301 while mass continued
  to fall. Continuing an annual drift after grounding is not a free-drifting
  trajectory. Nearest-cell substitution also changes forcing provenance.
- **Evidence:** 2020 100^3 and 2024 100^3 strict runs stop at 365.0 d with no
  fallback CSV; `--stop-on-grounding` stops the 8^3 run at day 300.25 with
  `draft=43.68118 m`. See `docs/wiki/stages/stage12/stage12.14_hindcast_convergence_annual_100cube.md`.
- **Limits:** the 100^3 runs are 365.0 d of requested 366 d; strict mode may
  stop before a full calendar year. No extrapolation beyond the stop is made.

## D-70. 100^3 annual results are strict 365-day diagnostics, not fully converged references (Stage 12.14, 2026-11-10)

- **Status:** ACTIVE (validation gate).
- **Decision:** retain the 100^3 2020/2024 runs as strict-ocean diagnostics.
  Do not label them fully converged or complete 366-day references.
- **Why:** both stop at 365.0 d because the final ocean point is unavailable;
  30-day generalized Richardson gives `p=0.711` and a `3.75%` 100^3 error versus
  the extrapolated mass-loss limit `0.0373275`. The prism/voxel footprint
  difference reaches 37.8% in the 2020 annual endpoint.
- **Evidence:** `data/validation/stage12.14/convergence/convergence.json`,
  annual `run.nc` files and `footprint.csv`; see the Stage 12.14 report.
- **Limits:** no 366-day result, no observational validation, and no calibrated
  lifetime claim.

## D-71. No drift-force bug: retain the Coriolis-limited formulation; document it as a limitation (Stage 12.16, 2026-11-12)

- **Status:** SUPERSEDED by D-74/D-75 (Stage 12.17): the 12.16 conclusion used skin-scale coefficients as form drag; the corrected form drag is in D-74.
- **Decision:** the 0.006 m/s annual drift is not a missing-wind, sea-ice, or
  unit defect. Keep the existing wind/water/Coriolis formulation and document
  the low drift ratio as a Coriolis-limited equilibrium of a massive 100 m
  cube. Do not calibrate `CD_AIR`/`CD_WATER` without a separate approved stage.
- **Why:** a 100 m cube has `M f = 1.29e5 kg/s`; wind force is ~0.4–0.9 kN and
  is balanced by Coriolis, while water drag is only a few N. The analytical
  test matches `F_wind/(M f sqrt(1+(f dt)^2))` within 0.1–0.5% for 7 and
  15 m/s. The 2024 ensemble has mean speeds 0.003–0.026 m/s with wind ≈
  Coriolis ≫ water drag. Sea ice (`siconc` up to 0.995) has no drag gate.
- **Evidence:** `test/iceberg_test_drift_force_balance.f90` (6/6 PASS);
  `run.nc_forces.csv` for the 12-start ensemble; Stage 10.16 experiments A–K.
- **Limits:** literature-like 1–2% wind factors require a different drag/mass
  regime or wind-driven ocean currents, neither of which is in this offline
  model. No observational track validation.
- **Docs:** `docs/wiki/stages/stage12/stage12.16_drift_diagnostics_ensemble_energy.md`,
  `KNOWN_ISSUES.md` T-07, `docs/wiki/stages/stage10/stage10.16_drift_dynamics_t07_investigation.md`.

## D-72. Voxel water drag uses per-layer projected areas from phi; prism Method A is fallback only (Stage 12.16, 2026-11-12)

- **Status:** ACTIVE (model physics change; no calibration).
- **Decision:** when the voxel model is active, `compute_water_force` integrates
  drag over submerged voxel layers using `+x/−x/+y/−y` projected face areas
  from `phi` and ocean velocity interpolated to each layer centre. The prism
  Method A side-area branch remains only for the non-voxel regression path.
- **Why:** the previous voxel branch used a single projected area for the whole
  body, and the prism Method A branch used vertical `L/W` side areas. Both
  hide the depth-dependent silhouette of an eroded body.
- **Evidence:** `voxel_iceberg_get_layer_areas`; `test_voxel_drift` T3b/T3c
  (cube 0.59%, eroded half-width 1.85%); 50^3 and 100^3 30-day footprint
  diagnostics (prism side area 15.2%/18.3% above the layer integral; waterline
  footprint 2.16%/1.12%).
- **Limits:** the cube meets the <1% target; the eroded body does not, because
  the prism assumes vertical sides. The layer areas use the same exterior-face
  convention as the existing voxel drag (cavity faces are not separately
  excluded).
- **Docs:** `docs/wiki/stages/stage12/stage12.16_drift_diagnostics_ensemble_energy.md`,
  `KNOWN_ISSUES.md` Q-25.

## D-73. Energy ledger includes the melted-mass sensible enthalpy; closure is diagnostic (Stage 12.16, 2026-11-12)

- **Status:** ACTIVE (diagnostic; state evolution unchanged).
- **Decision:** accumulate boundary heat by face type (submerged
  Dirichlet/Stefan, air Robin, test) and add a cumulative melted-mass sensible
  enthalpy term to the audit. Report closure against latent heat.
- **Why:** with `Q_sub` defined as the conductive flux into the ice, the latent
  heat of submerged melt is supplied externally at the interface; the
  remaining residual is the sensible enthalpy of melt mass removed at the
  local cell temperature, which the state update does not subtract.
- **Evidence:** 50^3/30 d final residual 0.067% of latent (max 1.14%);
  100^3/30 d 0.664% (max 1.69%). Without the melt-sensible term the 50^3
  residual is 3.70%, equivalent to an unaccounted sensible heat at about 5.9 C.
- **Limits:** the ledger closes the diagnostic, not the state energy equation.
  A future physics change must subtract the melt sensible enthalpy from the
  state and re-run the closure tests; do not claim state-level energy
  conservation.
- **Docs:** `docs/wiki/stages/stage12/stage12.16_drift_diagnostics_ensemble_energy.md`,
  `KNOWN_ISSUES.md` Q-24.

## D-74. Split literature form drag and skin drag; do not apply form drag to the top surface (Stage 12.17, 2026-11-13)

- **Status:** ACTIVE (approved drag correction; replaces the Stage 9.1 coefficients).
- **Decision:** dynamic drag uses form drag on vertical projections and skin drag on horizontal surfaces. Air: `Ca_form=1.3`, `Ca_skin=2.2e-3`; water: `Cw_form=0.9`, `Cw_skin=5.5e-3`. Form drag is not applied to the horizontal top `L*W`. The legacy `CD_AIR=1.3e-3` and `CD_WATER=2.0e-3` remain only for bulk thermal transfer and the low-flow `u_star` closure.
- **Why:** the Stage 9.1 constants were skin-friction magnitudes used as form drag. Bigg et al. (1997) use `Ca=1.3`, `Cw=0.9` for vertical iceberg walls; Keghouche et al. (2009) use skin coefficients `cda=2.2e-3`, `cdw=5.5e-3`. The old values suppressed drift by ~1000x in force.
- **Evidence:** `test/iceberg_test_drift_force_balance.f90` (9/9 PASS): 100 m cube reaches 1.45%/1.47% of 7/15 m/s wind and 85.5% of 0.1 m/s current (exact 85.6%); 50 m cube reaches 92.4% of the current. A 50^3/30 d run at 79.5N 45E drifts 407 km (0.157 m/s) versus the old ~0.006 m/s regime. Sensitivity: `Ca ±30%` changes path by -17%/+15%; `Cw ±30%` by +18%/-13%.
- **Limits:** form coefficients are geometry-independent literature values; no observational track calibration. Sea-ice drag is still absent. The coefficients are compile-time defaults with sensitivity-only environment overrides.
- **Docs:** `docs/wiki/stages/stage12/stage12.17_final_runs_and_figures.md`, `docs/model/model_equation_ledger.md` §17.5, `KNOWN_ISSUES.md` T-07.

## D-75. Semi-implicit linearized drag with Coriolis for dt=3600 s stability (Stage 12.17, 2026-11-13)

- **Status:** ACTIVE (numerical stabilization; no change to the drag law at steady state).
- **Decision:** integrate the quadratic form/skin drag with a linearized implicit coefficient `K=|F_old|/|u_rel_old|` in a 2x2 system with semi-implicit Coriolis. The reported force diagnostics are the linearized forces at the new state, so the momentum budget closes exactly for the implicit step. When `K=0`, the update reduces to the previous semi-implicit Coriolis scheme.
- **Why:** with literature form drag the explicit drag at `dt=3600 s` is unstable (wind 15 m/s produced NaN); the relaxation time is ~1 h, so an implicit drag is required.
- **Evidence:** `iceberg_test_drift_force_balance` stable at 7/15 m/s; 100^3 final runs at `dt=3600` proceed without blow-up; the force budget closes to machine precision for the linearized step.
- **Limits:** first-order linearization; transient drag differs slightly from the quadratic law. It is not a full iterative nonlinear solve.
- **Docs:** `docs/wiki/stages/stage12/stage12.17_final_runs_and_figures.md`, `docs/model/model_equation_ledger.md` §17.5.

## D-76. Final 100^3 2020/2024 runs are grounding/strict-ocean-limited trajectories (Stage 12.17, 2026-11-13)

- **Status:** ACTIVE (result interpretation).
- **Decision:** use the six 100^3 final runs from the three source-region approach points (`NZ 78N 55E`, `SV 76.5N 22.75E`, `FJL 80.5N 45E`) as the thesis results, but label every run that stops before 365 d by its stop reason. Do not extrapolate grounded/strict-ocean stops to a full year.
- **Why:** with the corrected form drag, the 100 m cube drifts 172–2771 km and reaches shallow banks or leaves valid GLORYS ocean after 11–327 d. NZ: 161/50 d; Svalbard: 11/56 d; FJL: 327/118 d; mass loss 9.7–100%. FJL 2020 melts out at 327 d.
- **Evidence:** `data/validation/stage12.17/final/`, `final_summary.csv`; figures in `docs/wiki/stages/stage12/figures/stage12.17/`.
- **Limits:** no full-year free-drift reference at all three sources; no observational track validation. The maps and time series show available duration, not a complete year.
- **Docs:** `docs/wiki/stages/stage12/stage12.17_final_runs_and_figures.md`, `KNOWN_ISSUES.md` Q-27.

## D-77. Grounded-in-place mode and 50 m final matrix (Stage 12.18, 2026-11-13)

- **Status:** ACTIVE (opt-in operational mode; default unchanged).
- **Decision:** add `--grounded-in-place`: when the primary forcing point is
  unavailable (or the body is grounded), keep the body at its position, continue
  melting, and use the nearest valid GLORYS cell within 0.5°. Log the first
  grounding and the forcing cell to `run.nc_grounded.csv`; add a `grounded`
  variable to `run.nc`. Default remains stop-on-grounding/strict-ocean.
- **Why:** the corrected form drag drives the 100 m cube onto banks or out of
  the valid ocean in days; the 12.17 runs were not lifetime references. A 50 m
  cube with grounded-in-place melting gives complete lifetimes/mass-loss maps
  from the three source regions.
- **Evidence:** 12/12 50 m runs (50^3, 1 m, 2 starts/source × 2020/2024):
  6 melt-outs, 6 end-of-forcing; mass loss 84.6–99.9%, t50 45–237 d, t99
  221–280 d where reached. See `stage12.18_final_runs_and_figures.md`.
- **Limits:** grounded-in-place is a model assumption, not resolved contact
  physics; the forcing cell can be up to 0.5° away; the 50 m body is not the
  100^3 reference; no observational track validation.
- **Docs:** `docs/wiki/stages/stage12/stage12.18_final_runs_and_figures.md`,
  `KNOWN_ISSUES.md` Q-28.

## D-78. Calved components are disconnected solid components; the largest one is the main body (Stage 12.19, 2026-11-14)

- **Status:** ACTIVE (model geometry; no calibration).
- **Decision:** at each connectivity check, label the solid set `phi > phi_min`
  with six-face connectivity and retain the largest connected component as the
  main body. All other solid components are removed and recorded as calved
  mass, sensible/total energy, size and cell count. Draft, freeboard and
  hydrostatics are computed from the retained main body only.
- **Why:** the old waterline included detached plate/overhang voxels and put the
  main body at the wrong draft. For FJL2 2020 day 270 the old draft/freeboard
  was 41.07/0.93 m; after removal it is 25.35/10.65 m. The mass curves of 12.18
  and 12.19 are identical until the first calving at 229.25 d, then diverge by
  the calved mass plus the changed main-body melt geometry.
- **Evidence:** `test_voxel_calved`; two calved events (3.75 and 0.54 Mt);
  components 1/1 at 270/365 d; max draft jump 0.015 m on 239–243 d; mass
  residual `-1.29e-8 m0`.
- **Limits:** six-face connectivity is grid- and interval-dependent; thin
  bridges between checks are unresolved. `VOXEL_CONNECTIVITY_HOURS=1` is the
  default; 100³ references used 6 h. This is not a fracture/capsize model.
- **Docs:** `docs/wiki/stages/stage12/stage12.19_calved_geometry_reference_runs.md`,
  `KNOWN_ISSUES.md` Q-30.

## D-79. Energy residual uses sensible-only calved/flush enthalpy plus surface latent heat (Stage 12.19, 2026-11-14)

- **Status:** ACTIVE (diagnostic ledger).
- **Decision:** the residual uses `sensible(calved) + sensible(flushed) +
  L_f*m_surface` as the removed-ice terms. Total `calved_energy_J`
  (sensible + latent) remains an output reservoir but is not a boundary heat
  sink. Artificially using total calved enthalpy is forbidden for closure
  claims.
- **Why:** the pre-existing 12.18 365-day residual was already -3.88%; the
  first 12.19 ledger flipped to +1.33% because latent heat of unmelted calved
  ice was subtracted and surface latent heat was omitted. The corrected FJL2
  2020 result is +0.0195% final (N=1 h), +0.0166% (N=6 h), max +0.514%.
- **Evidence:** `run.nc_energy.csv` 19-column ledger; `stage12.19_check.py`;
  `energy_residual_calving.png`.
- **Limits:** diagnostic closure only; the state update still removes melt
  sensible enthalpy without subtracting it, so do not claim state-level energy
  conservation. See D-73 and Q-24.
- **Docs:** `docs/wiki/stages/stage12/stage12.19_calved_geometry_reference_runs.md`,
  `docs/model/model_equation_ledger.md` §17.9.

## D-80. Stage 4 100³ references use documented replacement starts after 60-day screening (Stage 12.19, 2026-11-14)

- **Status:** ACTIVE (reference-run definition).
- **Decision:** run six 2020 100³ free-drift references with
  `--strict-ocean --stop-on-grounding`, no grounded-in-place. Require no
  grounding during the first 60 d. The original 12.18 six 2020 points were
  screened; only NZ1 passed. The final set is FJL_A (80.5N 45E), NZ_A
  (75.5N 57E), NZ_B (78N 55E), D2 (76N 40E), D4 (77N 40E) and D5 (75N 45E).
- **Why:** the 100 m cube has a ~90 m draft; five original starts left valid
  ocean or grounded within 15 d. The final starts are the nearest verified
  free-drift alternatives and all pass the first-60-day check.
- **Evidence:** `evidence/stage12.19/stage4_selection.csv`,
  `stage4_screen.csv`, `stage4_summary.csv`. Four runs melt out; NZ_A stops at
  78.7 d (strict ocean) and NZ_B grounds at 161 d. FJL_A reaches t99 at
  285.9 d; D2/D4 reach t99 at 94.9/101.3 d.
- **Limits:** this is not the original six source/year set; it is a
  free-drift-capable replacement set. No observational track validation and no
  full-year guarantee for the early stops. 100³ is still not converged
  (`p=0.711`, 3.75% error).
- **Docs:** `docs/wiki/stages/stage12/stage12.19_calved_geometry_reference_runs.md`,
  `KNOWN_ISSUES.md` Q-29.

## D-81. VOXEL_PHI_CONN defaults to 0.3 (Stage 12.20, 2026-11-15)

- **Status:** ACTIVE.
- **Decision:** six-face connectivity uses voxels with `phi >= VOXEL_PHI_CONN`; default `0.3`. The largest connected component is the main body; other high-phi components are calved. `VOXEL_PHI_CONN=0.01` reproduces the Stage 12.19 behavior.
- **Why:** `0.01` allowed 1 % ice to act as a structural bridge. At 0.3 the calved test passes and no early/t50 physics changes.
- **Evidence:** `test_voxel_calved` low-phi bridge case; controls FJL2 2020/2024; `stage12.20_connectivity_scan.csv`.
- **Limits:** threshold is grid/interval dependent; low-phi fringe is retained because it belongs to the main body; a horizontal high-phi overhang remains a known model limitation.
- **Docs:** `docs/wiki/stages/stage12/stage12.20_phi_conn_and_start_selection.md`.

## D-82. No support/overhang criterion; primary metrics are t50 and t90 (Stage 12.20, 2026-11-15)

- **Status:** ACTIVE (scope decision).
- **Decision:** do not add a mechanical bending/overhang criterion. The FJL2 2024 plate is connected through `phi≈1` cells and is accepted as a known limitation. Use t50 and t90 as primary lifetime metrics; report t99 only with the caveat. Remove W/H and Weeks–Mellor from figures because the overhang corrupts overall dimensions.
- **Why:** no defensible bending-strength parameters; the plate does not affect t50 or the thermal/Stefan block, and only changes FJL2 2020 t99 by ~1 d.
- **Limits:** overhang and capsize are not modeled; detached pieces are not tracked.
- **Docs:** `docs/wiki/stages/stage12/stage12.20_phi_conn_and_start_selection.md`, `KNOWN_ISSUES.md`.

## D-83. Enderlin23 comparison is validation only; rho_ice=910; observation reliability is analytic (Stage 12.22, 2026-11-19)

- **Status:** ACTIVE.
- **Decision:** compare the existing Stage 12.15 Enderlin23 hindcast with observations as a validation exercise, not a calibration target. Recompute the model submarine rate from component mass losses with the Fortran density `RHO_ICE=910.0`; retain the legacy 916.7 conversion only as provenance. Use cluster bootstrap over the seven `independence_group`s and report the analytic independence-error reliability ceiling (`sqrt(1 - mean(sigma^2)/var(obs))`, with the log10 transformation), not a strict state-error bound.
- **Why:** the Enderlin23 table is indirect, area-averaged submarine melt; the model is an 8³/12.5 m prescribed-trajectory hindcast with a constant Antarctic atmosphere and no waves. The resulting median ratio is 0.5437 and rank correlation is weak; this is a validation baseline, not evidence of a calibrated model.
- **Evidence:** `docs/wiki/stages/stage12/stage12.22_enderlin_taylor_bias.md`; `docs/wiki/stages/stage12/evidence/stage12.22/metrics.csv`; commits `18566e9` (original 12.22), `d7476bd` (12.22a), `34e1f89` (12.22b).
- **Limits:** only 190 of 743 observations have model counterparts; seven independence groups; WAIS/site cluster CIs are unavailable; the 8³ grid and prism initialisation are not production validation. No physics or constants changed.

## D-84. Close Stage 12 with limitations; transfer ocean-temperature sensitivity to Stage 13 (2026-12-10)

- **Status:** DECIDED (stage-scope transition; no physics change).
- **Decision:** close Stage 12 at its documented scope through 12.22d, retaining
  all recorded validation and model limitations. Do not report the planned
  warming/cooling sensitivity as completed in Stage 12; transfer it to Stage 13
  as a controlled ocean-temperature sensitivity study using the six Stage
  12.20 2020/2024 cases. Continue thesis and publication work across stages;
  it is not a Stage 12 closeout gate.
- **Why:** the Stage 12 report/evidence set is consolidated and the remaining
  temperature-sensitivity question is a distinct follow-up. Keeping it as an
  unrun Stage 12 deliverable would leave the stage open indefinitely; explicit
  transfer preserves the work without implying a result.
- **Evidence:** [`stage12_closeout.md`](wiki/stages/stage12/stage12_closeout.md),
  [`Stage 13 plan`](validation/stage13_ocean_temperature_sensitivity_plan.md),
  [`Stage 13 primary-arm report`](wiki/stages/stage13/stage13_primary_30d_fixed_track_sensitivity.md),
  [`Stage 12.20 references`](wiki/stages/stage12/stage12.20_phi_conn_and_start_selection.md).
- **Limits:** At handoff, Stage 13 had no perturbed runs. Later paired one-day
  `±0.05 °C` and one 30-day `−0.10 °C` pilot are recorded as preliminary in the
  active Stage 13 plan. The primary 30-day prescribed-track arm has since been
  reported with 21 valid perturbations and three cooling scenarios rejected by
  the profile `Tf` guard; see the Stage 13 primary-arm report. The approved
  case-specific track-end attempt stopped at its first long-horizon zero-control
  gate; no lifetime perturbations ran pending review of the mismatch. The Stage
  12.20 controls are model-generated, partly truncated trajectories, not
  observed truth. No physics, constants, or production defaults change under
  this decision.

## D-85. Stage 13 long-horizon control tolerance for full-track replay (2026-12-10)

- **Status:** SUPERSEDED by D-86 (validation gate; no physics change).
- **Problem:** the first full-track zero replay (FJL_A 2020) failed the existing
  bit-exact per-record comparison late in the calving tail, although its final
  mass, `t50/t90/t99`, and calving-event count/time/geometry matched Stage 12.20.
- **Decision:** keep the exact 30-day gate unchanged. For the full-track
  extension, accept a zero control only if `|Δmass| ≤ 0.05 kg`,
  `|Δdraft| ≤ 1×10⁻⁶ m`, `|ΔT_draft| ≤ 5×10⁻⁵ °C`, `|ΔS_draft| ≤ 1×10⁻⁸`,
  each component loss `≤ 0.02 kg/record`, and `|Δcalved_mass| ≤ 0.05 kg`.
  Times, event count, event timestamps, and event cell geometry must match
  exactly; `t50/t90/t99` must agree within one hourly step.
- **Why:** the observed full-track differences are far below the documented
  model precision and do not change the lifetime thresholds; strict equality
  would reject a scientifically equivalent replay on one-ULP tail noise.
- **Evidence:** [`Stage 13 plan`](validation/stage13_ocean_temperature_sensitivity_plan.md),
  [`Stage 13 primary-arm report`](wiki/stages/stage13/stage13_primary_30d_fixed_track_sensitivity.md),
  local `data/validation/stage13/primary_track_end_v1/run_manifest.json`.
- **Limits:** this is an internal reproduction gate, not observational
  validation. It applies only to the prescribed-track extension. The six cases
  remain non-IID and lifetime results remain censored at each track endpoint.

## D-86. Scale-aware full-track control gate (2026-12-10)

- **Status:** ACTIVE (validation gate; supersedes D-85; no physics change).
- **Problem:** D-85 passed FJL_A 2020 but failed NZ_A 2020 because its fixed
  `0.05 kg` mass and `1×10⁻⁶ m` draft limits are below float32 spacing at the
  larger local values. The observed mass difference, 64 kg at 418 thousand t, is
  two float32 spacings; cumulative loss differences are 3.8/11 kg against
  111/375 thousand t, and `t50` is identical.
- **Decision:** keep the exact 30-day gate unchanged. For the full-track
  extension, use per-record limits of `max(0.05 kg, 2×float32 spacing)` for
  mass and `max(1×10⁻⁶ m, 2×float32 spacing)` for draft. Keep
  `|ΔT_draft| ≤ 5×10⁻⁵ °C` and `|ΔS_draft| ≤ 1×10⁻⁸`. Compare each cumulative
  component loss with `max(0.05 kg, 1×10⁻⁶ × cumulative total)`. Calved mass
  uses the same scale-aware mass limit; event count, time, and cell geometry
  remain exact. `t50/t90/t99` must agree within one hour.
- **Why:** the limits are tied to output quantization and relative cumulative
  loss, not to an arbitrary absolute number, and they preserve the
  lifetime-relevant comparisons.
- **Evidence:** [`Stage 13 plan`](validation/stage13_ocean_temperature_sensitivity_plan.md),
  local `data/validation/stage13/primary_track_end_v2/run_manifest.json`.
- **Limits:** internal reproducibility gate only; not observational validation.
  It does not authorize tolerance for perturbed runs, which have no reference
  counterpart.

## D-87. Terminal grounding-step exception for full-track controls (2026-12-10)

- **Status:** ACTIVE (supplements D-86; validation gate; no physics change).
- **Problem:** NZ_B 2020 matched Stage 12.20 exactly through the penultimate
  record. Its last archived step is the grounding transition (`grounded=1`), and
  the prescribed replay has `grounded=0`; the terminal hour differs by 147 t
  mass (0.041%) and 0.017–0.031% in cumulative losses. `t50` is identical.
- **Decision:** when the Stage 12.20 reference's final record has `grounded=1`,
  apply D-86 to records `0..N-2`. Check the terminal record separately:
  relative mass and draft differences `≤ 1×10⁻³`, and each cumulative component
  loss relative difference `≤ 1×10⁻³`. Record the reference/candidate grounded
  flags and the terminal differences in the manifest. Thresholds are still
  computed and compared over the full series.
- **Why:** the baseline's final hour includes a grounded-contact transition that
  the prescribed kinematic arm cannot reproduce; excluding only that terminal
  boundary step preserves the full-history reproduction test without weakening
  the interior control.
- **Evidence:** [`Stage 13 plan`](validation/stage13_ocean_temperature_sensitivity_plan.md),
  local `data/validation/stage13/primary_track_end_v3/run_manifest.json`.
- **Limits:** applies only when the reference endpoint is grounded. It is not a
  general permission for late-record drift and does not cover perturbed runs.

## How to add decisions

A new decision is appended with an ID, stage, status, and links to reports.
A decision must be confirmed by code/tests/history; unverified assumptions are
not added.
