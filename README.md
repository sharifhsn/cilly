# cilly

Rust library and linker for constructing, checking, optimizing and emitting .NET assemblies. The IR, artifact envelope and direct PE emitter can be used independently of rustc. The linker also supplies Rust-specific final-link services.

Extracted from the cilly directory in sharifhsn/rustc_codegen_clr at `0d4ef4414dd9fe0e300a7c502fd61e5a97454b84`, preserving its path history and original MIT and Apache license files. The serialized runtime profile was moved verbatim from the SDK core at that revision. Its variant order is part of artifact ABI version 11.

## Build and test

Build the library and linker with `cargo build --locked`; run the library checks with `cargo test --locked --lib`. The checkout pins the compiler nightly. Consumers can use the cilly crate from this repository as a Git or path dependency. For a Git dependency, pin the full commit with Cargo's `rev` field.

Run `./scripts/check.sh` with the pinned Rust toolchain and a .NET 10 SDK to test
a checkout on Linux. The check builds and calls a DLL using only this repository.
`cargo doc --locked --no-deps --lib --open` opens the Rust API reference.

## Emit a DLL from Rust

For sibling checkouts, add `cilly = { path = "../cilly" }` under your crate's
`[dependencies]` and use the nightly in cilly's `rust-toolchain.toml`. The [Rust example](examples/emit_dll.rs)
builds a public static method returning `42`. Once its body is in the assembly,
verification and emission take one call.

```rust
let image = asm.emit_dll(DotnetRuntime::Net10, "Formulas", Some("Demo.Api"))?;
std::fs::write("Formulas.dll", image)?;
```

Run `./scripts/test-managed.sh` to build that crate, compile a C# project
referencing its DLL, and execute `Demo.Api.Answer()`. It prints
`Demo.Api.Answer() = 42`. The assembly name determines
the DLL's metadata identity and module filename. The optional type name exposes
methods defined on cilly's main module under that name.

`emit_dll` returns the image after cilly's verifier and direct PE target checks
succeed. Match `PeEmissionError::Verification` or `PeEmissionError::Target` to
handle those failures. For debug symbols or a custom module filename, use
`Assembly::verify_for_export` and `ExportReadyAssembly::try_render_pe` with
`pe_exporter::export::ExportOptions`.

The [external consumer checks](docs/verification/2026-12-04-emit-dll.md) cover this
example, Imre's C# caller and the Rust backend's frozen v11 artifact.

## Project

The repository ships two Rust packages, `cilly` and `cilly-runtime-profile`.
The main package also builds the `linker` and `asmstat` binaries. Maintainers
can build verified source packages from a commit with `./scripts/package.sh`.
See the [development and release guide](CONTRIBUTING.md), [changelog](CHANGELOG.md)
and original [MIT](LICENSE) and [Apache-2.0](LICENSE-Apache) licenses.

The [standalone verification record](docs/verification/2026-12-05-standalone.md)
includes a tested Git dependency declaration and results from the packaged source.
