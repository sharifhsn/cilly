# Standalone release candidate, December 5, 2026

The release rehearsal used commit `2971611033fadd3c2780ff695edd461cdcba5298`
and package version `0.1.1`. Both production consumers still point to cilly
`b05b4e21779b806f2d7a312ddc6c52391e3dca51`.

The environment was Aster Linux x86-64, pinned nightly
`nightly-2026-09-18` (`330d31712`), .NET SDK 10.0.404 and
`Microsoft.NETCore.App` 10.0.15. The Aster Cargo wrapper admitted one top-level
invocation from this trial at a time, with one compiler job except for the
backend’s existing smoke test, which requests two.

| Check | Command and observation |
| --- | --- |
| Library | `uv run scripts/dev.py check` checked formatting and generated the Rust API reference. 425 library tests, seven linker tests, one frozen v11 test and 29 doctests passed. Two existing doctests are ignored. The external crate emitted a forward call. C# checked the assembly and module names, `Answer() == 42`, `Identity(-7) == -7`, and the reflected parameter name `value`. |
| Release archives | `uv run scripts/dev.py package v0.1.1` produced a source archive, two Cargo-verified packages and a SHA-256 manifest. `sha256sum -c cilly-0.1.1.sha256` passed for all three. The commit from `git get-tar-commit-id` and both `.cargo_vcs_info.json` records matched the candidate. |
| Unpacked source | `uv run scripts/dev.py managed` from the extracted source archive built the external crate and passed the same C# check. |
| Extracted packages | A separate crate with its own lockfile depended on the extracted cilly crate and resolved its exact runtime-profile dependency from the extracted companion crate using `[patch.crates-io]`. `cargo run --locked -- caller/Formulas.dll` and `dotnet run --project caller/Caller.csproj --disable-build-servers` passed the same C# check. |
| Git tag | An isolated Git source tagged the rehearsal commit `v0.1.1`. A second external client pinned that tag with `cilly = { git = "file:///…/tag-source", tag = "v0.1.1" }`. With the example’s tested dependency versions and both cilly packages locked to that Git commit, the offline Cargo build and C# caller passed. |
| Imre compatibility | `python3 -B verify_graph.py` in the isolated adapter built against the candidate library. All 28 in-memory telemetry calls matched CPython, all 258 application cases plus `/dev/full` matched CPython and native Imre, and Luhn passed 10 upstream tests, five doctests and 1,064 file-protocol cases. [Pinned workloads](2026-12-05-telemetry-graph.md) |
| Rust backend | `./feasibility/shared_cilly_smoke.sh` in the isolated backend checkout at `675a351` used the candidate for the CLR backend and linker. C# matched native Rust on both the freshly emitted DLL and the DLL linked from the frozen pre-extraction v11 fixture, yielding `0, -62, 98, 2147483642, 2147483647`. |

Logs on Aster are under `target/posture/release-check.log`,
`target/posture/release-package.log` and
`target/release-trial/`, including `external-and-backend.log`,
`git-tag-client.log` and `imre-bench/consumer-corpus.log`.

## Portability

Aster supplied native Linux x86-64 for this rehearsal. The local CI candidate
offers a manual `portability` input that runs the same external Rust/C# check
on GitHub-hosted `ubuntu-24.04-arm` and `macos-15` and records the host, compiler
and .NET runtime. The workflow has been checked locally for its inputs, matrix
and smoke command. An actual hosted run on each native arm64 host is pending
publication of the candidate branch. Advertise those hosts after recording the
runtime results. [GitHub hosted runner architectures](https://docs.github.com/en/actions/reference/runners/github-hosted-runners#standard-github-hosted-runners-for-public-repositories)

## Publishing decision

Use matching Git tag and GitHub release `v0.1.1` for the first distribution.
Attach the verified source archive, both Cargo archives and their checksum
manifest. Treat registry distribution as a separate decision because it
requires publishing the runtime-profile crate before cilly. The tag and hosted
checks should identify the candidate commit that the maintainer selects for
publication. [Release procedure](../../CONTRIBUTING.md)
