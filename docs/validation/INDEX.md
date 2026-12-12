# Stage 13 Validation Workspace and Stage 12 Acquisition Provenance

Stage 12 was **closed with documented limitations on 2026-12-10**. Its report
set and scope handoff are indexed in
[`../wiki/stages/stage12/README.md`](../wiki/stages/stage12/README.md) and
[`../wiki/stages/stage12/stage12_closeout.md`](../wiki/stages/stage12/stage12_closeout.md).
Stage 13 remains the **current active study**. Its prescribed-track work now
has two completed arms: the 30-day primary sensitivity and the track-end
lifetime extension. The completed reports are archived at
[`../wiki/stages/stage13/stage13_primary_30d_fixed_track_sensitivity.md`](../wiki/stages/stage13/stage13_primary_30d_fixed_track_sensitivity.md)
and
[`../wiki/stages/stage13/stage13_track_end_lifetime_extension.md`](../wiki/stages/stage13/stage13_track_end_lifetime_extension.md).
The track-end arm completed all six controls, 15 valid perturbations (including
two curated near-zero melt-outs), and 9 rejected cooling cells; 21 valid output
rows include the controls. Optional free-drift and reduced-cooling follow-ups
remain unrun.

## Current Stage 13 work

- Study: controlled ocean-temperature sensitivity of the six Stage 12.20
  2020/2024 reference cases. The scope, provisional scenario matrix, validity
  gates, and preflight status are in
  [`stage13_ocean_temperature_sensitivity_plan.md`](stage13_ocean_temperature_sensitivity_plan.md).
- The baseline runs are model-generated controls under reanalysis forcing, not
  observations or a validated “truth” set. The Stage 12.20 trajectories have
  different early-stop causes and durations; the plan treats these explicitly.
- Thesis and publication work initiated as Stage 12.9b continues across stages
  and is not a Stage 12 closure gate.
- **Local data preflight (2026-12-10):** all six Stage 12.20 `run.nc` outputs,
  annual GLORYS12 forcing files for 2020/2024, and `grid.nc` are present locally.
  The first at-draft freezing-point audit found a minimum baseline margin of
  0.1359 °C, but the at-draft screen was insufficient to admit cooling levels.
  The completed matrix rejected three cooling scenarios at profile depth
  0.49402 m; see the report for the case/offset list. A one-day zero-offset
  FJL_A 2020 prescribed replay matched the archived outputs exactly. Paired
  `±0.05 °C` pilots completed for that case, with cooling passing the freezing
  guard over the first day. A 30-day NZ_A 2024 zero-offset replay also matched
  the archived state and diagnostics within the plan's documented tolerance.
  The 30-day NZ_A 2024 `−0.10 °C` pilot passed the profile freezing-point
  guard. The canonical execution record is
  `data/validation/stage13/primary_30d_v2/run_manifest.json` (local/gitignored).
  A duplicate `primary_30d_v1/` batch has the same statuses, summaries, and
  non-log output hashes; it is not an independent sample. Input checksums
  computed after the run are recorded in the local
  `primary_30d_v2/provenance_supplement.json`. The completed track-end batch is
  under `data/validation/stage13/primary_track_end_v4/`; it uses exact Stage
  12.20 endpoints, the approved scale-aware gate D-86, and the D-87 terminal
  grounding-step exception. Its six controls pass; 15 valid perturbations
  (13 `COMPLETE` plus 2 curated near-zero melt-outs) and 9 rejected cooling
  cells are recorded. `primary_track_end_v1/` (strict gate),
  `v2/` (fixed-limit gate), and `v3/` (pre-terminal-exception gate) are
  retained as audit evidence, not as independent results.

## Stage 12 canonical acquisition provenance

| Manifest | Git state | Meaning |
| --- | --- | --- |
| `stage12.9_glorys_manifest.json` | tracked | Versioned acquisition provenance for the completed GLORYS12 subset. |
| `stage12.9_wam_manifest.json` | tracked | Versioned acquisition provenance for the completed WAM subset. |
| `stage12.9_era5_manifest.json` | tracked | Versioned acquisition provenance for the completed ERA5 subset. |
| `stage12.11_data_audit.json` | tracked | Stage 12.11 local data audit. |

These manifests record acquisition provenance, not validation results. Stage
12.9a acquired 24/24 months for ERA5, GLORYS12, and WAM. The required GLORYS12
and Stage 12.20 artifacts are present locally for the current preflight; no
additional acquisition has been started for Stage 13.

## Completed Stage 12 reports

- Stage 12 report index: [`../wiki/stages/stage12/README.md`](../wiki/stages/stage12/README.md)
- Stage 12 closeout: [`../wiki/stages/stage12/stage12_closeout.md`](../wiki/stages/stage12/stage12_closeout.md)
- Historical archive: [`../wiki/INDEX.md`](../wiki/INDEX.md)
- Decisions: [`../DECISIONS.md`](../DECISIONS.md)
- Open issues: [`../../KNOWN_ISSUES.md`](../../KNOWN_ISSUES.md)
