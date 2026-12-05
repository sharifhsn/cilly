# Library support

Build cilly with the Rust nightly pinned in [rust-toolchain.toml](../rust-toolchain.toml).
Use that toolchain in the consuming crate too. For the first release, pin cilly
by Git revision or release tag. Cargo obtains the matching runtime-profile crate
from the same source. The demonstrated managed target is `.NET 10` on Linux
x86-64. The `UnityNetStandard21` profile is used by the Rust backend and has its
own validation there. See the roadmap for the status of additional hosts.

## Construct and emit an assembly

Use the public `Assembly`, type, method, node, root and block APIs to construct
IR. For an ordinary managed DLL, `Assembly::emit_dll` consumes that IR and
returns the verified image. For a custom module filename, Portable PDB or
Source Link, use `Assembly::verify_for_export` followed by a
`try_render_pe` method on `ExportReadyAssembly`. This construction and direct-PE
path is the first-release library surface. Pin the full revision when depending
on other exported internals.

Pass a simple assembly name such as `Formulas`. `emit_dll` uses `Formulas.dll`
as the module filename. The optional CLR type name, such as `Demo.Api`,
sets the namespace and type name of the synthetic main module. For a public
static method callable from C#, define its CIL signature and typed body,
give it public access, and assign argument names in signature order. For
forward calls, declare the reference and define a method with the same
owner, name, kind and signature. References to other assemblies carry the
external declaring class and exact CLR signature. Supply the corresponding
runtime assemblies when loading the DLL. [Compiler example](compiler-emitter.md)

## Verification and runtime checks

- `PeEmissionError::Verification` reports a method or assembly invariant
  failure, such as a type mismatch in a method or a surviving missing body.
  Method failures carry the method identity and type-check error.
- `PeEmissionError::Target` reports a construct that the direct PE target
  cannot represent. Direct PE rechecks the IR after the writer interns helper
  references and only returns bytes after verification succeeds.
- The verifier expects structurally valid IR built through the construction
  APIs. It can assert on internal invariants such as invalid interned indexes.
  Keep validation of untrusted input at the producer boundary.
- Check external assembly binding, JIT compilation and execution under the
  selected .NET runtime. A successful emission verifies cilly's IR and direct
  PE checks. Runtime execution supplies separate evidence about the generated
  program. Write the image to disk only after emission returns `Ok`.

## Artifact compatibility

The Rust crate version and serialized artifact ABI have independent lifecycles.
The reader and linker support artifact ABI v11, including the frozen
pre-extraction fixture. Runtime-profile enum order is part of the wire ABI.
Use the versioned artifact reader and linker for separate compilation.
Record intended compatibility for any future schema change and validate it
with independently produced old artifacts. Check the same source through the
current backend and run both outputs against native Rust.
[Frozen fixture](../tests/fixtures/README.md) · [Backend evidence](verification/2026-12-05-standalone.md)
