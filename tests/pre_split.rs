//! This frozen input came from the original backend, not from the current encoder.
use cilly::{DotnetRuntime, decode_assembly_artifact};

#[test]
fn reads_pre_split_v11() {
    let fixture = include_bytes!("fixtures/v11-weighted.cilly");
    let artifact = decode_assembly_artifact(fixture).unwrap();
    assert_eq!(artifact.version(), 11);
    assert_eq!(artifact.abi_config().dotnet_runtime(), DotnetRuntime::Net10);
    let reencoded = artifact.encode().unwrap();
    let reopened = decode_assembly_artifact(&reencoded).unwrap();
    assert_eq!(reopened.abi_config(), artifact.abi_config());
    let asm = reopened.assembly();
    assert!(asm.method_defs().values().any(
        |method| &asm[method.name()] == "weighted" && *method.access() == cilly::Access::Extern
    ));
}
