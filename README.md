# cilly

Rust library and linker for constructing, checking, optimizing and emitting .NET assemblies. The IR, artifact envelope and direct PE emitter can be used independently of rustc. The linker also supplies Rust-specific final-link services.

Extracted from the cilly directory in sharifhsn/rustc_codegen_clr at `0d4ef4414dd9fe0e300a7c502fd61e5a97454b84`, preserving its path history and original MIT and Apache license files. The serialized runtime profile was moved verbatim from the SDK core at that revision. Its variant order is part of artifact ABI version 11.

Build the library and linker with `cargo build --locked`; run the library checks with `cargo test --locked --lib`. The checkout pins the compiler nightly. Consumers can use the cilly crate from this repository as a Git or path dependency.

## Emit a DLL from Rust

For sibling checkouts, add `cilly = { path = "../cilly" }` under your crate's
`[dependencies]` and use the nightly in cilly's `rust-toolchain.toml`. This Rust
program writes a .NET 10 library exposing `Demo.Api.Answer()` to C#.

```rust
use cilly::{
    Access, Assembly, BasicBlock, CILRoot, Const, DotnetRuntime, Int, MethodDef, Type,
    cilnode::MethodKind,
};

fn main() -> Result<(), Box<dyn std::error::Error>> {
    let mut asm = Assembly::default();
    let owner = asm.main_module();
    let signature = asm.sig([], Type::Int(Int::I32));
    let answer = asm.alloc_node(Const::I32(42));
    let ret = asm.alloc_root(CILRoot::Ret(answer));
    let method = MethodDef::from_blocks(
        Access::Public, owner, "Answer", signature, MethodKind::Static,
        vec![BasicBlock::new(vec![ret], 0, None)], vec![], vec![], &mut asm,
    );
    asm.new_method(method);

    let image = asm.emit_dll(DotnetRuntime::Net10, "Formulas", Some("Demo.Api"))?;
    std::fs::write("Formulas.dll", image)?;
    Ok(())
}
```

Reference `Formulas.dll` in a .NET 10 project and call
`Console.WriteLine(Demo.Api.Answer())` to print `42`. The assembly name determines
the DLL's metadata identity and module filename. The optional type name exposes
methods defined on cilly's main module under that name.

`emit_dll` returns the image after cilly's verifier and direct PE target checks
succeed. Match `PeEmissionError::Verification` or `PeEmissionError::Target` to
handle those failures. For debug symbols or a custom module filename, use
`Assembly::verify_for_export` and `ExportReadyAssembly::try_render_pe` with
`pe_exporter::export::ExportOptions`.

The [external consumer checks](docs/verification/2026-12-04-emit-dll.md) cover this
example, Imre's C# caller and the Rust backend's frozen v11 artifact.
