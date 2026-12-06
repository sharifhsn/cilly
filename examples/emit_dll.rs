use cilly::{
    Access, Assembly, BasicBlock, CILNode, CILRoot, Const, DotnetRuntime, Int, MethodDef, Type,
    cilnode::MethodKind,
};

fn main() -> Result<(), Box<dyn std::error::Error>> {
    let mut asm = Assembly::default();
    let owner = asm.main_module();
    let int32 = Type::Int(Int::I32);
    let answer_ref = asm.static_mref("Answer", [], int32);
    let identity_ref = asm.static_mref("Identity", [int32], int32);

    let value = asm.alloc_node(Const::I32(42));
    let answer = asm.alloc_node(CILNode::call(identity_ref, [value]));
    let ret = asm.alloc_root(CILRoot::Ret(answer));
    let method = MethodDef::from_blocks(
        Access::Public,
        owner,
        "Answer",
        asm[answer_ref].sig(),
        MethodKind::Static,
        vec![BasicBlock::new(vec![ret], 0, None)],
        vec![],
        vec![],
        &mut asm,
    );
    asm.new_method(method);

    let input = asm.alloc_node(CILNode::LdArg(0));
    let ret = asm.alloc_root(CILRoot::Ret(input));
    let input_name = asm.alloc_string("value");
    let identity = MethodDef::from_blocks(
        Access::Public,
        owner,
        "Identity",
        asm[identity_ref].sig(),
        MethodKind::Static,
        vec![BasicBlock::new(vec![ret], 0, None)],
        vec![],
        vec![Some(input_name)],
        &mut asm,
    );
    asm.new_method(identity);

    let image = asm.emit_dll(DotnetRuntime::Net11, "Formulas", Some("Demo.Api"))?;
    let output = std::env::args_os()
        .nth(1)
        .unwrap_or_else(|| "Formulas.dll".into());
    std::fs::write(output, image)?;
    Ok(())
}
