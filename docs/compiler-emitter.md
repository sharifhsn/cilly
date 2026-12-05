# Emitting a module with forward calls

A compiler client can declare its method references in a first pass, then define each body in a second pass. Keep the interned references indexed by the frontend’s checked function ID. This lets a caller refer to a function that occurs later in the source.

1. Create an `Assembly` and obtain its owner with `asm.main_module()`. For each module function, call `asm.static_mref(name, input_types, output_type)`. Keep the ordered parameter names alongside the returned reference. An external framework method has its own declaring class, assembly and signature. Use `new_methodref` with that class, or `ClassRef::static_mref` when working with a class reference directly.
2. Lower the checked body to nodes and roots. Use the saved method reference in `CILNode::call`. A typed local needs a slot in the method’s local signature. `CILRoot::StLoc` stores a value and `CILNode::LdLoc` loads it. For conditional execution, finish the current block with conditional and unconditional branches to labeled blocks. Put the work for each arm in its destination block so only the selected arm executes.
3. Define the method with `MethodDef::from_blocks` and insert it with `asm.new_method(def)`. Pass the original owner, name, kind and signature (`asm[reference].sig()`), plus blocks, locals and interned parameter names. This preserves the identity used by forward calls and the names a C# caller can see via reflection. `MethodRef::into_def` is a shorter path when parameter names can all be absent.
4. Use `Assembly::emit_dll` for a named DLL on the standalone revision, or `verify_for_export()?.try_render_pe(&options)` for explicit PE options. The latter works on the older consumer pin as well. Write the resulting image after the call succeeds. Package any custom managed runtime assembly referenced by the emitted code alongside the caller.

The standalone external crate follows this pattern with a forward call to
`Identity(int value)`. Its C# caller checks the assembly identity, module
filename, parameter name, and results of both methods. [Rust example](../examples/emit_dll.rs)

The trial scalar emitter used `static_mref` and `from_blocks` for all six original modules. Their DLLs matched the pinned outputs byte-for-byte. The existing C# probe checked the parameter names and resolved call targets. The graph emitter also uses predeclared references, with explicit `MethodDef::new` for its generated bodies. [Consumer evidence](verification/2026-12-05-telemetry-graph.md)
