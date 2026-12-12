# Stage 13 Plan — Controlled Ocean-Temperature Sensitivity

**Date:** 2026-12-10

**Status:** ACTIVE — two prescribed-track arms are complete. The 30-day
primary report is archived in
[`../wiki/stages/stage13/stage13_primary_30d_fixed_track_sensitivity.md`](../wiki/stages/stage13/stage13_primary_30d_fixed_track_sensitivity.md);
the track-end lifetime report is archived in
[`../wiki/stages/stage13/stage13_track_end_lifetime_extension.md`](../wiki/stages/stage13/stage13_track_end_lifetime_extension.md).
The track-end batch `primary_track_end_v4` completed with six passing controls,
15 valid perturbations (including two curated near-zero melt-outs), and 9
rejected cooling cells under D-86/D-87; 21 valid output rows include the
controls. Reduced common cooling levels and the optional
free-drift arm have not been run.

**Stage 12 handoff:** [`../wiki/stages/stage12/stage12_closeout.md`](../wiki/stages/stage12/stage12_closeout.md)

## 1. Question and scope

Quantify how the Stage 12 voxel iceberg model responds to controlled warming
and cooling of the prescribed ocean-temperature field, using the six coastal
2020/2024 reference cases from
[`stage12.20_phi_conn_and_start_selection.md`](../wiki/stages/stage12/stage12.20_phi_conn_and_start_selection.md).
This is a **model sensitivity study under prescribed reanalysis forcing**. It is
not a climate projection, an observational validation of the six free-drift
tracks, or a claim that the reference runs are the “true” iceberg histories.

The six cases form three start locations by two forcing years, not six
independent statistical replicates:

| Case | Year | Start | Baseline duration | Baseline end |
| --- | ---: | --- | ---: | --- |
| FJL_A | 2020 | 80.5°N, 45°E | 323.8 d | Melt-out |
| NZ_A | 2020 | 75°N, 53.583°E | 63.1 d | Strict-ocean stop |
| NZ_B | 2020 | 78°N, 55°E | 161.0 d | Grounded |
| FJL_A | 2024 | 80.5°N, 45°E | 117.5 d | Strict-ocean stop |
| NZ_A | 2024 | 75°N, 53.583°E | 197.1 d | Grounded |
| NZ_B | 2024 | 78°N, 55°E | 49.8 d | Strict-ocean stop |

All six are 100³/1 m free-drift model runs with
`--strict-ocean --stop-on-grounding`; only FJL_A 2020 reaches melt-out. The
saved trajectories are therefore model baselines with unequal, partly censored
durations.

## 2. Controlled perturbation

The proposed forcing transformation is

```text
thetao_perturbed(lat, lon, depth, time) = thetao_baseline(lat, lon, depth, time) + ΔT
```

Apply the uniform additive offset to wet ocean cells used by the experiment,
preserving the baseline spatial, vertical, and temporal structure. Keep
salinity, currents, sea ice, ERA5, iceberg initialization, model constants, and
all other switches unchanged. This isolates temperature forcing as a
one-factor counterfactual; it does **not** create a dynamically or
thermodynamically rebalanced future ocean.

The first read-only check of the six archived `run.nc` files used their
model-sampled `ocean_T_draft`, `ocean_S_draft`, and `draft` series with the
project's EOS-80 `ocean_freezing_point(S,p)` relation. The minimum baseline
thermal forcing at draft is **0.1359 °C** (NZ_A 2024); the other five
case-specific minima are 0.1543–0.6302 °C. Therefore a uniform `−0.5` or
`−1.0 °C` offset would drive at-draft samples below the model's freezing point
and is not an admissible cooling level for the primary liquid-ocean
sensitivity.

| Case | Hourly samples | Minimum `T_w − Tf(S,draft)` |
| --- | ---: | ---: |
| FJL_A 2020 | 7,772 | 0.1543 °C |
| NZ_A 2020 | 1,515 | 0.6302 °C |
| NZ_B 2020 | 3,864 | 0.2767 °C |
| FJL_A 2024 | 2,822 | 0.1974 °C |
| NZ_A 2024 | 4,731 | 0.1359 °C |
| NZ_B 2024 | 1,196 | 0.1951 °C |

The primary matrix tested candidate uniform offsets of
`ΔT = −0.10, −0.05, 0, +0.05, +0.10 °C`. The archived at-draft screen found a
minimum baseline margin of 0.1359 °C, but this is not a whole-profile admission
test and does not certify a diverged free-drift path. A stronger warming-only
extension may be considered separately; do not describe an asymmetric
warming-only extension as a symmetric warming/cooling matrix. If any cooling
level makes a wet forcing value colder than the model-consistent `Tf(S,p)`,
reject or reduce it. Do not silently clip temperatures or alter salinity to
make a scenario pass.

The completed matrix rejected three cooling candidates: FJL_A 2020
`−0.10 °C` and FJL_A 2024 `−0.05/−0.10 °C`. Each is marked
`INVALID_COOLING_TF` and contributes no melt result. Neither cooling level is
a common valid six-case comparison; retain only per-case scenarios that pass
the same profile guard. The detailed `T_new`/`Tf` values are in the
[primary-arm report](../wiki/stages/stage13/stage13_primary_30d_fixed_track_sensitivity.md).

The freezing-point audit must respect the source variable's semantics:
GLORYS12 `thetao` is potential temperature. Check it using the same
temperature/pressure convention as the Stage 12 forcing and melt calculation;
do not compare potential temperature with an in-situ `Tf(S,p)` without a
documented conversion or justification.

The zero-offset control is a mandatory reproduction check against the archived
Stage 12.20 baseline. The completed one-day and 30-day controls establish
preliminary matching criteria below; freeze those criteria before the full
matrix. Record the code revision, run configuration, input checksums, scenario
`ΔT`, and stop reason in a per-run manifest.

## 3. Experiment arms

### Primary: prescribed-baseline-trajectory sensitivity

Replay each Stage 12.20 baseline position track while changing only ocean
temperature. `app/iceberg_run.f90` accepts
`--ocean-temp-offset <deg C>`; its default is zero, and cooling stops with an
error if any sampled profile level crosses the model's `Tf(S,p)` threshold.
It does not clip temperatures. The sequential matrix runner is
[`python/validation/stage13_run_primary_matrix.py`](../../python/validation/stage13_run_primary_matrix.py);
it first runs zero-offset controls and stops before perturbations if a control
does not match. The track exporter is
[`python/validation/stage13_prepare_tracks.py`](../../python/validation/stage13_prepare_tracks.py).
For this primary arm, it exports a five-column trajectory
(`time_s,lat,lon,u_ice_m_s,v_ice_m_s`) so the prescribed step retains the
baseline kinematic velocity used by voxel melt. Existing three-column
trajectory files remain supported and retain their prior zero-velocity
behavior. Pass `--track-atmosphere` so ERA5 is sampled at the prescribed
position; without it, historical prescribed-run behavior is unchanged.

The track exporter must align each saved post-step position/velocity with the
next step's `time_s`; include the true initial position and zero initial
velocity. The first 25 records of a one-day 100³/1 m zero-offset replay of
FJL_A 2020 matched the archived run exactly for mass, draft, at-draft T/S, and
basal/lateral/surface mass-loss diagnostics. A 30-day zero-offset replay remains
a gate before the full matrix. This arm isolates thermodynamic response along
the same modeled path; it is prescribed-trajectory sensitivity, not drift
validation. End the run no later than the final archived trajectory time; do
not let the driver hold the last position and extend the path as though it were
observed.

Use the first 30 days as the common comparison interval for all six cases. Also
report longer available intervals case by case, with strict-ocean, grounding,
and melt-out treated as distinct stop/censoring outcomes.

### Secondary: free-drift response

If the primary arm passes its reproduction and forcing-validity gates, rerun
the same temperature levels from the original start states in free-drift mode.
This measures the integrated model response, including trajectory changes
mediated by melt, mass, draft, and geometry. Do not interpret it as a
temperature-only thermodynamic effect; report the trajectory and stop-reason
changes alongside melt.

## 4. Outcomes and interpretation

For each paired case and scenario, report:

- mass loss and melt rate over the common 30-day interval;
- basal, lateral, and other modeled mass-loss components;
- time to `t50`/`t90` only when reached; otherwise mark as not reached or
  censored at the actual stop;
- ocean temperature and thermal forcing at draft;
- energy-budget diagnostics and any non-finite, freezing-point, grounding, or
  forcing-coverage events;
- for free drift, displacement, track separation from its own baseline, and
  stop reason.

Present paired changes by site-year. Do not treat the six cases as IID
replicates or claim a regional population response from `N=6`. A publishable
result should quantify response magnitude, possible nonlinearity/asymmetry,
and differences between the controlled fixed-track and free-drift responses.

## 5. Pilot evidence, gates, and current status

The canonical execution record is the completed
`data/validation/stage13/primary_30d_v2/run_manifest.json`. It records 30
case/offset entries: 27 `COMPLETE` (six controls plus 21 perturbations) and
three `INVALID_COOLING_TF`. All six zero-control comparisons passed. A duplicate
`primary_30d_v1/` batch has the same run statuses, summaries, and non-log output
hashes; its execution window overlaps v2, so it is not an independent sample
and is not pooled. Use v2 as the canonical batch. A post-run checksum supplement
is at `data/validation/stage13/primary_30d_v2/provenance_supplement.json`;
these local data products are gitignored.

The approved full-track attempt used each case's exact final hourly timestamp.
The first zero control, FJL_A 2020, completed all 7,772 records but failed the
pre-existing exact state/diagnostic comparison after late-run calving. Maximum
differences were 0.03125 kg in mass, `9.54×10⁻⁷ m` in draft, `3.77×10⁻⁵ °C` in
at-draft temperature, and 0.01468 kg in lateral loss per record; basal-loss
difference remained below the 0.02 kg threshold. Final mass, `t50`/`t90`/`t99`,
and the two calving-event records matched exactly. The runner stopped before
the other five long controls and before all long perturbations. Details are in
the local `data/validation/stage13/primary_track_end_v1/run_manifest.json`.
On the shared hourly mass series, all three interpolated threshold times were
identical in the Stage 12.20 reference and the long zero replay:
`t50=135.2326 d`, `t90=224.0080 d`, `t99=285.7716 d`. The maximum transient
mass difference occurred at day 314.708 d and was absent again by the final
record. This is a gate mismatch, not evidence of a temperature response.

The first approved long-horizon gate used fixed absolute limits:
`|Δmass| ≤ 0.05 kg`, `|Δdraft| ≤ 1×10⁻⁶ m`, `|ΔT_draft| ≤ 5×10⁻⁵ °C`,
`|ΔS_draft| ≤ 1×10⁻⁸`, each component loss `≤ 0.02 kg/record`, and
`|Δcalved_mass| ≤ 0.05 kg`, with exact event metadata and `t50/t90/t99` within
one hourly step. The `primary_track_end_v2` rerun passed FJL_A 2020 under this
gate but failed NZ_A 2020: maximum `|Δmass|` was 64 kg at a local mass of
418 thousand t (two float32 spacings), and cumulative basal/lateral-loss
differences were 3.8/11.0 kg against totals of 111/375 thousand t. The `t50`
crossing was identical and `t90/t99` were unreached in both series. Thus the fixed 0.05 kg limit is
below the output's float32 quantization at this mass; it is not evidence of a
physical-model divergence. D-86 now supersedes D-85 with a scale-aware gate:
mass `max(0.05 kg, 2×float32 spacing)`, draft
`max(1×10⁻⁶ m, 2×float32 spacing)`, `T ≤ 5×10⁻⁵ °C`, `S ≤ 1×10⁻⁸`, cumulative
component loss `max(0.05 kg, 1×10⁻⁶ × cumulative total)`, exact event metadata,
and `t50/t90/t99` within one hour. FJL_A 2020 and NZ_A 2020 pass this gate.
NZ_B 2020 matches exactly through the penultimate record; its last archived
record is the grounding transition (`grounded=1` in the reference, `0` in the
prescribed replay), differing by 0.041% in mass and 0.017–0.031% in cumulative
losses. D-87 therefore applies D-86 through record `N-2` and checks that
terminal grounding step separately with a `1×10⁻³` relative limit. All six
long controls pass the final gate. The exact 30-day gate remains unchanged.

The v4 batch was externally interrupted after the first two controls (the
runner and WSL session stopped; no numerical error). It was resumed with
`--resume`: the six track hashes and both completed controls were verified and
reused, and execution continued at NZ_B 2020. The resume event is recorded in
the local `run_manifest.json` under `resume_history`. The completed batch has
30 entries: 19 `COMPLETE`, 9 `INVALID_COOLING_TF`, and 2 `SHORT_RUN` near-zero
FJL warming runs curated as `MELTED_OUT_CURATED`. The lifetime report is in
[`../wiki/stages/stage13/stage13_track_end_lifetime_extension.md`](../wiki/stages/stage13/stage13_track_end_lifetime_extension.md).

### One-day pilot (exploratory only)

FJL_A 2020 was replayed on its saved baseline path for one day at 100³/1 m and
`dt=3600 s`. The track included the saved baseline `u_ice/v_ice` values. The
zero-offset control matched all 25 archived records exactly for mass, draft,
at-draft T/S, and basal/lateral/surface mass-loss diagnostics. Both `−0.05 °C`
and `+0.05 °C` pilot runs completed; the cooling run passed the runtime
freezing-point guard at every sampled profile level over those 25 records.

| Quantity | `ΔT=0` control | `ΔT=−0.05 °C` | Change |
| --- | ---: | ---: | ---: |
| Final mass after 1 d | 905,680,000 kg | 905,981,888 kg | +301,888 kg retained |
| Integrated basal loss | 1,677,419 kg | 1,600,416 kg | −77,003 kg |
| Integrated lateral loss | 2,642,585 kg | 2,417,714 kg | −224,871 kg |

For `+0.05 °C`, final mass was 905,375,424 kg (304,576 kg below the control);
integrated basal and lateral losses increased by 77,618 kg and 226,969 kg,
respectively. Both signs therefore produce the expected local response in this
single case/day.

This is a **pilot and implementation check**, not a Stage 13 matrix result or a
general sensitivity conclusion. Outputs and the local per-run manifest are
under `data/validation/stage13/pilot/` (gitignored).

### Thirty-day cooling pilot (exploratory only)

NZ_A 2024 was replayed on its saved baseline path for 30 days at 100³/1 m and
`dt=3600 s`. The zero-offset control matched the archived 721-record run
exactly for mass, draft, at-draft T/S, lateral loss, and surface loss; the
maximum per-record basal-loss difference was 0.015625 kg. The `−0.10 °C` run
passed the freezing-point guard at all sampled profile levels for all 721
records.

| Quantity | `ΔT=0` control | `ΔT=−0.10 °C` | Change |
| --- | ---: | ---: | ---: |
| Final mass after 30 d | 476,746,912 kg | 488,695,424 kg | +11,948,512 kg retained |
| Integrated basal loss | 99,671,730 kg | 94,823,468 kg | −4,848,262 kg |
| Integrated lateral loss | 329,854,247 kg | 322,835,476 kg | −7,018,771 kg |

This is one case and one 30-day window; it establishes that the controlled
cooling pathway and profile guard work for this case, not a six-case
sensitivity conclusion.

The first zero-offset 30-day invocation was terminated by the 120 s execution
limit; the longer rerun completed and is stored in the local pilot manifest.
Use exact equality for the matching state/diagnostic arrays and at most 0.02 kg
absolute error per basal-loss record as the reproduction criterion for the
remaining primary-arm controls.

### Preflight gates and matrix outcome

| Gate | Status (2026-12-10) | Evidence / remaining work |
| --- | --- | --- |
| Six Stage 12.20 `run.nc` outputs | PASS — present locally | `data/validation/stage12.20/final/<case>/run.nc` for all six cases |
| Annual GLORYS12 forcing and model grid | PASS — present locally | 2020/2024 annual daily NetCDF and `grid.nc`; verify checksums/config in the run manifest |
| At-draft freezing-point screen | PRELIMINARY; insufficient for admission | Minimum baseline margin 0.1359 °C across the six archived time series; runtime profile checks reject FJL_A 2020 `−0.10 °C` and FJL_A 2024 `−0.05/−0.10 °C` |
| Trajectory export and prescribed zero-offset replay | PASS for checked windows | FJL_A 2020 first day matches exactly; NZ_A 2024 matches 30 d with max basal-loss difference 0.015625 kg |
| Paired `±0.05 °C` pilot | PASS for the pilot interval | FJL_A 2020, one day; in the 30-day matrix `−0.05 °C` is invalid for FJL_A 2024 and valid for the other five cases |
| `−0.10 °C` cooling pilot | CASE-SPECIFIC PASS | NZ_A 2024 passed for 30 days; the 30-day matrix rejects `−0.10 °C` for both FJL_A years |
| Sequential matrix runner smoke test | PASS | One-day FJL_A 2020 zero-offset control compared successfully against Stage 12.20 |
| Primary 30-day matrix | PARTIAL SCENARIO GRID COMPLETE | Six controls passed; 21 perturbations completed; three cooling scenarios stopped before output when a profile crossed `Tf(S,p)` |
| Case-specific track-end extension | COMPLETE — D-86/D-87 GATES | `primary_track_end_v4`: six controls passed; 19 `COMPLETE`, 9 invalid cooling, 2 curated near-zero melt-outs; lifetime report archived |

No new data download was started or required. Interpret the completed outputs
only as paired prescribed-track sensitivity for valid case/offset pairs. There
is no complete symmetric five-level cooling/warming grid across all six cases,
and no free-drift response. The 30-day arm provides the common early response;
the track-end arm provides endpoint-censored lifetime thresholds. The track-end
batch is complete and its report is archived; optional free-drift and reduced
common cooling levels remain unrun.

## 6. Relationship to conference materials and prior runs

The two conference series use different experimental populations and should
remain separate in the analysis:

| Material | Runs and mode | Use in Stage 13 |
| --- | --- | --- |
| Timonov readings poster prepared for 2026-12-11 | Stage 12.20: six 100 m, 100³ free-drift cases; three starts × 2020/2024. Only FJL_A 2020 melts out; the other five stop at strict-ocean/grounding limits. | These are the source baselines for Stage 13. Stage 13 zero controls are prescribed 30-day replays, not reruns of the poster's free-drift jobs. The poster is a prepared conference material, not yet published proceedings as of 2026-12-10. |
| MCOI-2027 submission | Stage 12.18: twelve 50 m, 50³ `--grounded-in-place` runs; six starts × 2020/2024. All ground early (median 9.5 d), six melt out, six reach end-of-forcing. | A separate stranded-iceberg scenario, not a control set for Stage 13's 100 m reference trajectories. Its abstract is registered for the May 2027 conference, not published proceedings yet. |

The MCOI-2027 material proposes future offsets of `±0.5, ±1.0, ±2.0 °C`
within the water layer above draft. Stage 13's current candidate matrix instead
uses smaller **uniform profile offsets** (`±0.05, ±0.10 °C`). Cooling
admissibility is horizon-dependent: the 30-day arm rejected three cells, while
the track-end arm rejected nine, including both FJL_A years and most other
cases. Stage 13 must not be described as having completed or
reproduced the MCOI proposal; that would require a separately defined,
physically valid layer-specific design. Stage 12.18 results must likewise not
be pooled with Stage 12.20/Stage 13 as if iceberg size and grounding mode were
matched.

The MCOI-2027 submission is included here only as context for the distinct
Stage 12.18 experiment. This Stage 13 study does not rerun or revise its
calculations, figures, scripts, CSV files, submitted text, conference forms, or
expert-review materials. Stage 13 results are not a validation or replacement
of the submitted MCOI results.

## 7. Physics and claims boundary

- No model equation, coefficient, or production default is changed by a
  forcing-only perturbation.
- The Stage 12 model remains offline and one-way; the ocean does not respond
  dynamically to the iceberg.
- The Stage 12.20 reference trajectories are not observationally validated;
  their early stops and the 100³ resolution limitation remain relevant.
- Stage 12.22 Enderlin23 validation used a different, 8³/12.5 m
  prescribed-trajectory setup and does not validate these six cases.
- Stage 12.9b thesis/publication work continues across stages and is not a
  Stage 13 acceptance gate.
