# Stage 13 — Controlled Ocean-Temperature Sensitivity

Stage 13 remains the **current active study**. The archive contains two
completed prescribed-track arms: the 30-day primary sensitivity and the
track-end lifetime extension. The scenario grid is partial because several
cooling cells failed the runtime freezing-point guard. The active plan and any
approved free-drift/reduced-cooling follow-up remain in
[`docs/validation/INDEX.md`](../../../validation/INDEX.md).

## Reports

| Report | Scope | Status |
| --- | --- | --- |
| [`stage13_primary_30d_fixed_track_sensitivity.md`](stage13_primary_30d_fixed_track_sensitivity.md) | Six Stage 12.20 baseline paths, 30-day uniform ocean-temperature offsets, zero-control reproduction, valid paired response, and limitations | COMPLETED — primary 30-day arm |
| [`stage13_track_end_lifetime_extension.md`](stage13_track_end_lifetime_extension.md) | Six cases extended to exact Stage 12.20 endpoints; t50/t90/t99 with censoring; D-86/D-87 controls; 3-D comparison | COMPLETED — track-end arm |

Neither report closes the overall Stage 13 scope, claims a full symmetric
cooling matrix, or includes a free-drift response arm.

## Curated evidence

- `evidence/stage13_primary_30d_summary.csv` — one row per case/offset, with
  invalid cooling entries retained and their response fields left blank.
- `evidence/stage13_primary_30d_qa.json` — control gate, status counts, and
  fixed-track/forcing invariance checks.
- `evidence/stage13_primary_30d_provenance.json` — compact manifest extract
  with run summaries and recorded artifact hashes.
- `figures/primary_30d/` — paired mass, thermal-forcing, melt-component, and
  energy-residual figures, plus matched 3-D NZ_A 2024 control/cooling/warming
  snapshots.
- `evidence/track_end/` — track-end lifetime summary, QA, and provenance.
- `figures/track_end/` — mass curves, t50/t90/t99 thresholds, comparative
  heatmaps, per-case time series/profiles/final-state 3-D panels, and
  three-frame φ/T GIFs.
