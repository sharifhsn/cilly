# Measuring Imre emission and managed execution

This benchmark uses the original telemetry comparison and application entry
files, plus the unchanged Luhn library with the trial’s four export wrappers.
The build uses the local imre-dotnet graph trial
`65a883ae137c80e49737a6a50e51df487b08b0bf` and pinned upstream Imre
`c5e6864ecae47d18ca3159eaf44efbc90569741b`.

## December 5, 2026 baseline

Measured cilly `2971611033fadd3c2780ff695edd461cdcba5298` on Aster
(Ryzen 5 5600X, Linux x86-64) with Rust nightly `330d31712`, Cargo’s
release profile without debug symbols, .NET runtime 10.0.15 and CPython
3.13.5. Times in the table are medians.

| Workload | DLL bytes | CIL construction | Initial verification | PE render and recheck | Managed execution |
| --- | ---: | ---: | ---: | ---: | ---: |
| Telemetry summary, five records per input | 16,384 | 304.1 µs | 126.4 µs | 1,196.8 µs | 7.0 µs per warmed call |
| Telemetry report, same inputs | 34,304 | 583.5 µs | 260.4 µs | 2,491.9 µs | 55.5 ms per fresh process |
| Luhn library, append to a ten-digit string | 4,096 | 83.0 µs | 33.0 µs | 302.2 µs | 3.3 µs per warmed call |

The shared managed support DLL was 22,016 bytes. Process measurements ranged
from 53.7 to 58.0 ms. Warm batch averages ranged from 6.9 to 22.9 µs for
the summary and 3.2 to 18.8 µs for Luhn. The PE render with its recheck
was the largest of the measured emission phases for all three DLLs. The
separate process-start result includes managed host startup, file I/O and
execution. The measurements begin after Imre checks and lowers the source.
Raw samples and assembly hashes are in
`target/release-trial/imre-bench/measurements.json` on Aster.

## Preparation

Use an isolated checkout of the adapter trial. Check out the cilly revision to
measure in its `cilly/` directory. Stage that gitlink in the isolated checkout
if using the adapter’s build command, which checks the index against the
actual dependency. Keep the initial consumer checkout and its pinned gitlink
for normal use.

Apply [the benchmark instrumentation](../../scripts/imre-benchmark.patch)
to the adapter checkout with
`git apply --unidiff-zero /absolute/path/to/cilly/scripts/imre-benchmark.patch`.
Then use the adapter’s `./build.sh` to populate `.work/imre`, apply its
checked-graph patch and copy the compiler sources. Build the timed release
compiler from that patched checkout. On Aster, set `CARGO` and
`ASTER_CARGO` to the shared Cargo wrapper, `CARGO_BUILD_JOBS=1`, set
`TMPDIR` and an absolute `CARGO_TARGET_DIR` under the workspace, and select
the cilly-pinned Rust toolchain.

```sh
RUSTC_BOOTSTRAP=cilly CARGO_PROFILE_RELEASE_DEBUG=0 "$CARGO" build \
  --manifest-path "$ADAPTER/.work/imre/Cargo.toml" --release --locked \
  -p imre-compiler --features verify-ir,managed-dotnet --example compile_graph
"$DOTNET" build "$ADAPTER/graph-probe/GraphProbe.csproj" \
  -c Release --disable-build-servers -v:q
uv run scripts/bench-imre.py "$ADAPTER" \
  "$CARGO_TARGET_DIR/release/examples/compile_graph" --json target/imre-bench.json
```

The runner saves the individual timings and DLL hashes. It takes medians of
30 warmed emission samples out of 35 in one compiler process. Rust timings
start when the checked graph enters managed CIL construction and stop after
direct PE and the post-render recheck. The check before rendering has its own
measurement. All 35 images in each run must be byte-identical. The compiled
applications use the separate `Imre.Managed.dll` runtime whose size is reported
alongside the images.

The telemetry application uses the original five-record inputs in `report`
mode with threshold 3 and one repetition. The runner compares stdout, stderr
and report bytes with CPython for 15 new .NET host processes. These are
process-start measurements on an already running host. The warmed C# probe
loads the assembly once and prepares typed delegates and boxed inputs before
starting the timer. It discards 5,000 initial calls, measures ten batches of
10,000 calls and checks the result against CPython. Its telemetry input is the
same five-record pair and its Luhn input is `append("7992739871")`.
