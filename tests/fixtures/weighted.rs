#![no_std]

#[unsafe(no_mangle)]
pub extern "C" fn weighted(left: i32, right: i32) -> i32 {
    left * 7 - right
}

#[cfg(managed_probe)]
#[panic_handler]
fn panic(_: &core::panic::PanicInfo<'_>) -> ! {
    loop {}
}
