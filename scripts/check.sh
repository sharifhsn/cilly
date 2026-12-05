#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
cargo=${CARGO:-cargo}
"$cargo" fmt --all -- --check
"$cargo" fmt --manifest-path runtime-profile/Cargo.toml -- --check
"$cargo" fmt --manifest-path examples/managed-dll/Cargo.toml -- --check
"$cargo" build --locked
"$cargo" test --locked
"$cargo" doc --locked --no-deps --lib
./scripts/test-managed.sh
