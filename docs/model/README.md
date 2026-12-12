# Current Model Documentation

This directory describes **how the model works now**: physical formulations,
equations, units, switches, and numerical schemes. It contains no stage plans
or historical reports. History lives in `docs/wiki/`.

## Authoritative sources (one fact — one source)

| Document                        | What type of information it covers                                                                             |
| ------------------------------- | -------------------------------------------------------------------------------------------------------------- |
| `model_description.md`          | integral narrative description: formulation, components, data, processes, numerical implementation             |
| `model_physics_status.md`       | status of every physics block: implemented/experimental/limitations; what is on by default, what is selectable |
| `model_equation_ledger.md`      | mathematical specification: equations, variables, units, sign conventions, coefficients, EOS, code links       |
| `numerical_scheme_inventory.md` | inventory of the numerical schemes currently implemented |

## Current development status

- **Stage 11 — FROZEN** research artifact (D-51, tag `stage11-final-frozen`;
  see `../wiki/stages/stage11/STAGE11_FREEZE.md`). The prognostic ocean is **not** a
  production-validated ocean (N²/tides/90-day gates unresolved).
- **Stage 12 — CLOSED WITH DOCUMENTED LIMITATIONS**; the implemented science
  path remains the offline/prescribed voxel iceberg (D-51). Its report set runs
  through 12.22d; 12.8 remains exploratory fallback forcing, 12.22 is
  Enderlin23 validation only, and neither implies production validation.
- **Stage 13 — CURRENT**, controlled ocean-temperature sensitivity; the
  primary 30-day prescribed-track arm is reported as a partial scenario grid
  (six controls passed, 21 perturbations completed, three cooling scenarios
  rejected by the profile freezing-point guard). No common full cooling matrix
  or free-drift response is available. An approved long-horizon tolerance gate
  (D-86/D-87, superseding D-85) passed all six controls; the track-end lifetime
  arm is complete and archived in
  [`Stage 13 track-end report`](../wiki/stages/stage13/stage13_track_end_lifetime_extension.md).
  Optional free-drift/reduced-cooling follow-ups remain unrun.
  Thesis/publication synthesis continues
  across stages. See `../references/reanalysis_data_plan.md`,
  `../validation/INDEX.md`, the
  [`Stage 13 primary-arm report`](../wiki/stages/stage13/stage13_primary_30d_fixed_track_sensitivity.md), and
  `../wiki/stages/stage12/stage12_closeout.md`.

## Related directories

- Active Stage 13 validation work: `../validation/INDEX.md`
- Historical stage reports: `../wiki/INDEX.md`
- Key decisions: `../DECISIONS.md`
- Current known issues: `../../KNOWN_ISSUES.md`

## Maintenance rules

- When physics/code changes, update `model_physics_status.md` (status,
  switches, limitations) and `model_equation_ledger.md` (equations); update
  `model_description.md` for substantial changes.
- The current state is determined by code and tests, not by old reports.
- If a later stage overturns a conclusion of an old report, the old report
  stays unchanged; the correction goes here and in `../DECISIONS.md`.
