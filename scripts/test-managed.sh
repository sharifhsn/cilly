#!/usr/bin/env bash
# Build the external Rust example, compile a C# reference to its DLL and run the caller.
set -euo pipefail
root=$(cd "$(dirname "$0")/.." && pwd)
cd "$root"
mkdir -p target
scratch=$(mktemp -d "$root/target/managed-test.XXXXXX")
trap 'rm -rf -- "$scratch"' EXIT
cp examples/managed-dll/caller/{Caller.csproj,Program.cs} "$scratch/"
export CARGO_TARGET_DIR="${CARGO_TARGET_DIR:-$root/target}"
"${CARGO:-cargo}" run --locked --manifest-path examples/managed-dll/Cargo.toml -- "$scratch/Formulas.dll"
"${DOTNET:-dotnet}" build "$scratch/Caller.csproj" --disable-build-servers --nologo -v:q
"${DOTNET:-dotnet}" "$scratch/bin/Debug/net10.0/Caller.dll"
