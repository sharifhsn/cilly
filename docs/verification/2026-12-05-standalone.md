# Standalone repository checks, December 5, 2026

Tested `47374e759c8272a21a35ef2fa76a787e22741eef` on Aster, Linux x64,
with the pinned nightly and .NET SDK 10.0.404. Cargo commands ran sequentially
through `/home/lain/.local/bin/cargo`. Builds used one or two compiler jobs.
Commands in the table refer to that revision. Current commands are in [CONTRIBUTING.md](../../CONTRIBUTING.md).

| Check | Command | Observation |
| --- | --- | --- |
| Distribution | `./scripts/package.sh v0.1.1` | Cargo verified both normalized crate archives, resolving cilly's exact profile dependency from its temporary registry. The source archive contained both packages, the lockfiles, toolchain, tests, licenses and example. Both crates recorded the candidate Git revision. |
| Version check | `./scripts/package.sh v0.0.0` | Exited with status 1 and identified the required tag as `v0.1.1`. |
| Unpacked source | Extract `cilly-0.1.1.tar.gz` and run `./scripts/check.sh` inside it. | Formatting, build and API documentation succeeded. 425 library tests, seven linker tests, the frozen v11 test and 29 doctests passed. Two existing doctests were marked ignored. The external Rust crate emitted `Formulas.dll` and the C# caller printed `Demo.Api.Answer() = 42`. |
| Git dependency | In a separate crate, run `cargo run --locked -- Formulas.dll`, build the example's `Caller.csproj` and run `dotnet bin/Debug/net10.0/Caller.dll`. | Cargo resolved both packages from the pinned Git commit below. C# verified the assembly and module names and printed `Demo.Api.Answer() = 42`. |
| Imre compatibility | In an isolated imre-dotnet clone at `1bc6b25`, run `./run.sh` using the trial emitter and candidate cilly gitlink. | Six emitted DLLs matched the pinned outputs byte-for-byte. The managed probe matched CPython on 40 invocations, the direct square call matched four inputs and nine unsupported programs were rejected. |
| Rust backend compatibility | In an isolated rustc_codegen_clr clone at `675a351` with the candidate at `cilly/`, run `./feasibility/shared_cilly_smoke.sh`. | C# called fresh Rust output and the linked pre-split v11 fixture. Both matched native Rust on all five inputs. |

The external Git client on Aster used this Cargo dependency. A remote clone URL
can replace the local file URL when the repository is hosted.

```toml
[dependencies]
cilly = { git = "file:///home/lain/lain/projects/cilly", rev = "47374e759c8272a21a35ef2fa76a787e22741eef" }
```

Both original consumer worktrees retained their clean `b05b4e2` gitlinks.
The previous verification record describes the trial emitter and fixture. The
Aster checkout retains the raw logs under `target/posture/`, including
`package-final.log`, `standalone-final.log`, `git-client.log` and
`consumers/{imre,backend}.log`. The GitHub workflow was checked locally by
running its two scripts. [Consumer trial details](2026-12-04-emit-dll.md)
