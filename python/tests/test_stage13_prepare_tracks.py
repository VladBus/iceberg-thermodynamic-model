#!/usr/bin/env python3
"""Unit checks for the Stage 13 prescribed-track exporter."""
from __future__ import annotations

import csv
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "python" / "validation"))

from stage13_prepare_tracks import export_track  # noqa: E402


def main() -> int:
    checks = 0
    errors = 0

    def check(condition: bool, label: str) -> None:
        nonlocal checks, errors
        checks += 1
        if condition:
            print(f"PASS {label}")
        else:
            errors += 1
            print(f"FAIL {label}")

    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        source = root / "forces.csv"
        output = root / "track.csv"
        source.write_text(
            "time_s,lat,lon,u_ice_m_s,v_ice_m_s\n"
            "0,70.0,20.0,0.1,0.2\n"
            "3600,70.1,20.1,0.3,0.4\n"
            "7200,70.2,20.2,0.5,0.6\n",
            encoding="utf-8",
        )
        info = export_track(source, output, 70.0, 20.0, 7200, 3600)
        with output.open("r", newline="", encoding="utf-8") as stream:
            rows = list(csv.DictReader(stream))
        check(info["records"] == 3, "record count includes initial state")
        check(
            rows[0]["time_s"] == "0"
            and rows[0]["u_ice_m_s"] == "0"
            and rows[0]["v_ice_m_s"] == "0",
            "initial state has zero velocity",
        )
        check(
            rows[1]["time_s"] == "3600.0"
            and rows[1]["lat"] == "70.0"
            and rows[1]["u_ice_m_s"] == "0.1",
            "saved post-step record is shifted to the next step time",
        )
        check(rows[-1]["time_s"] == "7200.0", "track ends at requested duration")

        short_output = root / "short.csv"
        try:
            export_track(source, short_output, 70.0, 20.0, 14400, 3600)
        except ValueError:
            check(True, "insufficient source duration is rejected")
        else:
            check(False, "insufficient source duration is rejected")

        bad_source = root / "bad.csv"
        bad_source.write_text(
            "time_s,lat,lon,u_ice_m_s,v_ice_m_s\n"
            "0,70.0,20.0,0.1,0.2\n"
            "7200,70.2,20.2,0.5,0.6\n",
            encoding="utf-8",
        )
        try:
            export_track(bad_source, root / "bad_track.csv", 70.0, 20.0, 7200, 3600)
        except ValueError:
            check(True, "gapped source timeline is rejected")
        else:
            check(False, "gapped source timeline is rejected")

    print(f"TOTAL CHECKS: {checks} ERRORS: {errors}")
    return 0 if errors == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
