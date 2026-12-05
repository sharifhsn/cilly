# cilly

Rust library and linker for constructing, checking, optimizing and emitting .NET assemblies. The IR, artifact envelope and direct PE emitter can be used independently of rustc. The linker also supplies Rust-specific final-link services.

Extracted from the cilly directory in sharifhsn/rustc_codegen_clr at `0d4ef4414dd9fe0e300a7c502fd61e5a97454b84`, preserving its path history and original MIT and Apache license files. The serialized runtime profile was moved verbatim from the SDK core at that revision. Its variant order is part of artifact ABI version 11.

Build the library and linker with `cargo build --locked`; run the library checks with `cargo test --locked --lib`. The checkout pins the compiler nightly. Consumers can use the cilly crate from this repository as a Git or path dependency.
