# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Measure the isolated Imre telemetry and Luhn trial against a cilly candidate."""

import argparse
import hashlib
import json
import os
import shutil
import statistics
import subprocess
import sys
import tempfile
import time
from pathlib import Path


EMISSIONS = 35
COLD_PROCESSES = 15
TARGET = Path(__file__).resolve().parents[1] / "target"
DOTNET = os.environ.get("DOTNET", "dotnet")


def run(*args: str | Path, **options) -> subprocess.CompletedProcess:
    return subprocess.run(args, text=True, capture_output=True, check=True, **options)


def samples(path: Path) -> list[list[str]]:
    return [row.split() for row in path.read_text().splitlines()[1:]]


def measure(compiler: Path, probe: Path, adapter: Path, scratch: Path) -> dict:
    examples = adapter / ".work/imre/examples"
    telemetry = examples / "telemetry_comparison"
    reference = telemetry / "sample/reference.txt"
    observed = telemetry / "sample/observed.txt"
    luhn_source = scratch / "luhn"
    luhn_source.mkdir()
    shutil.copyfile(examples / "luhn_checksum/luhn.py", luhn_source / "luhn.py")
    shutil.copyfile(adapter / "graph-probe/luhn_exports.py", luhn_source / "exports.py")
    targets = {
        "Summary": (telemetry / "compare.py", examples),
        "Telemetry": (telemetry / "__main__.py", examples),
        "Luhn": (luhn_source / "exports.py", luhn_source),
    }
    env = {**os.environ, "CILLY_BENCH_REPEATS": str(EMISSIONS)}
    results = {}
    for workload, (entry, root) in targets.items():
        image = scratch / f"{workload}.dll"
        emission = run(compiler, entry, root, image, env=env)
        phases = [list(map(int, row.split())) for row in emission.stderr.splitlines()]
        assert len(phases) == EMISSIONS
        assert {row[3] for row in phases} == {image.stat().st_size}
        results[workload] = {
            "image_bytes": image.stat().st_size,
            "sha256": hashlib.sha256(image.read_bytes()).hexdigest(),
            "first_emission_ns": phases[0][:3],
            "warmed_emission_ns": [row[:3] for row in phases[5:]],
        }

    report = scratch / "report.txt"
    app_args = ("report", reference, observed, report, "3", "1")
    python = run(sys.executable, "-B", "-m", "telemetry_comparison", *app_args, cwd=examples)
    expected_report = report.read_bytes()
    assert python.stdout == "OK\n60\n"
    assert python.stderr == ""
    results["Telemetry"]["cold_process_ns"] = []
    for _ in range(COLD_PROCESSES):
        report.unlink()
        start = time.perf_counter_ns()
        managed = run(DOTNET, probe, scratch / "Telemetry.dll", "--run", *app_args)
        results["Telemetry"]["cold_process_ns"].append(time.perf_counter_ns() - start)
        assert (managed.stdout, managed.stderr) == (python.stdout, python.stderr)
        assert report.read_bytes() == expected_report

    calls = {
        "Summary": ["summarize", samples(reference), samples(observed), "3"],
        "Luhn": ["append", "7992739871"],
    }
    # Read the same pinned Python implementations to check all returned fields.
    oracle = """
import json, sys
from telemetry_comparison.compare import summarize
from telemetry_comparison.model import Sample
from luhn import append

_, ref, obs, threshold = json.loads(sys.argv[1])
def samples(rows):
    return [Sample(*map(int, row)) for row in rows]
summary = vars(summarize(samples(ref), samples(obs), int(threshold)))
print(json.dumps({key: str(value) if type(value) is int else value for key, value in summary.items()}))
print(json.dumps(append("7992739871")))
"""
    expected = run(
        sys.executable, "-B", "-c", oracle, json.dumps(calls["Summary"]),
        cwd=examples, env={**os.environ, "PYTHONPATH": str(luhn_source)},
    )
    for (workload, row), expected_line in zip(calls.items(), expected.stdout.splitlines(), strict=True):
        image = scratch / f"{workload}.dll"
        timings = run(DOTNET, probe, image, "--warm", input=json.dumps(row))
        *elapsed, output = timings.stdout.splitlines()
        assert len(elapsed) == 10
        assert json.loads(output) == json.loads(expected_line)
        results[workload]["warmed_call_ns"] = list(map(float, elapsed))
    results["support_image_bytes"] = (probe.parent / "Imre.Managed.dll").stat().st_size
    return results


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("adapter", type=Path)
    parser.add_argument("compiler", type=Path)
    parser.add_argument("--json", type=Path, required=True)
    args = parser.parse_args()
    adapter = args.adapter.resolve()
    probe = adapter / "graph-probe/bin/Release/net10.0/GraphProbe.dll"
    TARGET.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=TARGET) as tmp:
        data = measure(args.compiler.resolve(), probe, adapter, Path(tmp))
    args.json.write_text(json.dumps(data, indent=2) + "\n")

    for workload in ("Summary", "Telemetry", "Luhn"):
        result = data[workload]
        construction, verify, render = map(statistics.median, zip(*result["warmed_emission_ns"]))
        print(f"{workload}: {result['image_bytes']} B, "
              f"CIL {construction / 1000:.1f} µs, verify {verify / 1000:.1f} µs, "
              f"PE and reverify {render / 1000:.1f} µs")
        if "warmed_call_ns" in result:
            print(f"  warm C# call {statistics.median(result['warmed_call_ns']) / 1000:.1f} µs")
        else:
            print(f"  new .NET process {statistics.median(result['cold_process_ns']) / 1e6:.1f} ms")
    print(f"Imre.Managed.dll: {data['support_image_bytes']} B")


if __name__ == "__main__":
    main()
