# Changelog

## Unreleased

- Extracted cilly and its serialized runtime profile into an independent repository.
  The linker reads the frozen v11 artifact produced by the original backend.
- Added `Assembly::emit_dll` for callers that need verified DLL bytes and a named
  public module. Imre and the Rust codegen backend have exercised the library.
- Added a standalone Rust and C# example that validates a forward call and
  exported parameter metadata, automated Linux checks and checksummed packaging.
