# Developing cilly

Start in a fresh clone with Git, Bash, rustup, Python 3.11 or later for packaging,
and a .NET 10 SDK for execution tests. Rustup reads `rust-toolchain.toml` from
the checkout. The build uses Cargo.lock. The library and linker build with
`cargo build --locked`. A source checkout of either compiler is optional.

## Local checks

Run `./scripts/check.sh` from the checkout. It checks formatting, builds the
library and binaries, runs Rust tests and doctests, builds the API reference
and runs an external Rust crate that emits a DLL for a statically bound C#
caller. The same command runs in CI on Linux x64. For just the managed check,
run `./scripts/test-managed.sh`. Both scripts accept `CARGO` and `DOTNET` as
executable paths. Set `DOTNET_ROOT` to the SDK directory to exercise the
optional PE runtime tests when the SDK lives outside `~/.dotnet`.

## Compatibility

- Keep assembly construction, verification, serialization and PE emission in
  cilly. Imre owns Python semantics. rustc_codegen_clr owns MIR lowering.
- Prefer additive Rust API changes. The backend includes cilly in its Cargo
  workspace, so the root manifest must work as a member of a larger workspace.
- The crate version and serialized artifact version have separate lifecycles.
  Keep the pre-split v11 input frozen and test it with `cargo test --locked
  --test pre_split`. For a wire-format change, document how older inputs are
  handled and test that behavior with artifacts produced by the older encoder.
- For changes affecting emitted code or the artifact format, run the
  relevant consumers from isolated checkouts. Include the compiler revisions,
  command and observed managed output in the change description. The recorded
  trials cover Imre's C# comparison with CPython and the Rust backend's
  comparison with native Rust. [Consumer trial commands](docs/verification/2026-12-04-emit-dll.md)

## Preparing a release

1. Update the changelog, both package versions, the exact runtime-profile
   dependency in the root manifest, and the root and example lockfiles for the
   intended release. Commit the candidate.
2. Run `./scripts/check.sh` and `./scripts/package.sh vVERSION` from that commit.
   For a rehearsal at the current manifest version, omit the argument.
3. Inspect `target/dist/`. It contains the Cargo-verified `cilly` and
   `cilly-runtime-profile` packages and a source archive of the commit. That
   archive includes the lockfile, toolchain pin, runtime profile, tests,
   example and licenses. The packaging script uses a temporary workspace so
   Cargo can verify both packages before either appears in a registry.
4. When a maintainer pushes a matching version tag to a GitHub remote, the
   workflow runs both checks and retains the archives as a workflow artifact.
   A maintainer can attach those archives to a release. If distributing
   through a Cargo registry, publish the runtime profile first and then cilly
   after its exact dependency version resolves.
