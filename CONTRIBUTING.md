# Developing cilly

Start in a fresh clone with Git, uv, rustup,
and a .NET 10 SDK for execution tests. Rustup reads `rust-toolchain.toml` from
the checkout. The build uses Cargo.lock. The library and linker build with
`cargo build --locked`. A source checkout of either compiler is optional.

## Local checks

Run `uv run scripts/dev.py check` from the checkout. It checks formatting, runs the
library and linker tests and doctests, builds the API reference
and runs an external Rust crate that emits a DLL for a statically bound C#
caller. The same command runs in CI on Linux x64. For just the managed check,
run `uv run scripts/dev.py managed`. The tasks accept `CARGO` and `DOTNET` as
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
2. Run `uv run scripts/dev.py check` and `uv run scripts/dev.py package vVERSION` from that commit.
   For a rehearsal at the current manifest version, omit the argument.
3. Inspect `target/dist/`. Verify the three archives listed in
   `cilly-VERSION.sha256` with `sha256sum -c cilly-VERSION.sha256` from that
   directory. The Cargo-verified `cilly` and `cilly-runtime-profile`
   packages carry the candidate commit in `.cargo_vcs_info.json`. The source
   archive of the same commit contains the lockfiles, toolchain pin, runtime
   profile, tests, example and licenses. The packaging task uses a temporary
   workspace so Cargo can verify both packages before a registry publication.
4. When a maintainer pushes a matching version tag to a GitHub remote, the
   workflow runs both checks and retains the archives as a workflow artifact.
   Attach the three archives and their checksum manifest to the GitHub release.
   Consumers can pin the release tag directly as a Git dependency. For a later
   Cargo registry release, publish the runtime profile first and then cilly
   after its exact dependency version resolves.
