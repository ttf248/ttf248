"""Replay the three rounds using the same four inputs and actual language runtimes."""

import argparse
import json
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from clock import utc_time


HERE = Path(__file__).resolve().parent


def run(args, data=""):
    return subprocess.run(args, input=data, text=True, encoding="utf-8",
                          stdout=subprocess.PIPE, check=True).stdout


def build_and_replay():
    with TemporaryDirectory() as tmp:
        ext = ".exe" if os.name == "nt" else ""
        go = Path(tmp) / ("merge" + ext)
        cpp = Path(tmp) / ("timeline" + ext)
        run(["go", "build", "-o", go, HERE / "merge.go"])
        run([os.getenv("CXX", "g++"), "-std=c++17", "-o", cpp, HERE / "timeline.cpp"])

        samples = json.loads((HERE / "photos.json").read_text(encoding="utf-8"))
        for photo in samples:
            photo["incoming"] = utc_time(photo["camera"])
        measured = [p for p in samples if p["incoming"] is not None]
        raw = [p["id"] for p in sorted(measured, key=lambda p: p["camera"])]
        normalized = [p["id"] for p in sorted(measured, key=lambda p: p["incoming"])]
        pending = [p["id"] for p in samples if p["incoming"] is None]
        assert (raw, normalized, pending) == (["B", "C", "A"], ["A", "B", "C"], ["D"])

        data = json.dumps(samples)
        frozen = json.loads(run([go, "-freeze-all"], data))
        merged = json.loads(run([go], data))
        assert frozen[0]["prior_utc"] == samples[0]["prior_utc"]
        assert merged[0]["prior_utc"] == samples[0]["incoming"]
        assert merged[1]["prior_utc"] == samples[1]["prior_utc"] and merged[1]["prior_kind"] == "manual"
        assert merged[2]["prior_utc"] == samples[2]["incoming"] and merged[3]["prior_utc"] is None
        assert json.loads(run([go], json.dumps(merged))) == merged

        valid = [p for p in merged if p["prior_utc"] is not None]
        def sort(photos, *options):
            rows = "".join(f"{p['id']} {p['prior_utc']}\n" for p in photos)
            return run([cpp, *options], rows).splitlines()

        scans = [valid, list(reversed(valid))]
        stable = [sort(scan, "--time-only") for scan in scans]
        fixed = [sort(scan) for scan in scans]
        assert stable == [["A", "B", "C"], ["A", "C", "B"]]
        assert fixed == [["A", "B", "C"], ["A", "B", "C"]]

        def times(photos):
            return {p["id"]: p["prior_utc"][11:16] if p["prior_utc"] else None for p in photos}

        return {"clock": {"raw": raw, "utc": normalized, "pending": pending},
                "merge": {"freeze_all": times(frozen), "preserve_manual": times(merged), "retry_equal": True},
                "sort": {"time_only": stable, "time_and_id": fixed}}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="emit machine-readable results")
    args = parser.parse_args()
    result = build_and_replay()
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        for round_name, measured in result.items():
            print(round_name, json.dumps(measured, ensure_ascii=False))
