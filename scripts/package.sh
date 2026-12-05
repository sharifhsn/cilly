#!/usr/bin/env bash
# Package committed sources. The temporary workspace lets Cargo verify both
# crates together while consumers can still include cilly in their own workspace.
set -euo pipefail
root=$(cd "$(dirname "$0")/.." && pwd)
cd "$root"
if (( $# > 1 )); then echo "usage: $0 [vVERSION]" >&2; exit 2; fi
revision=$(git rev-parse HEAD)
mkdir -p target
stage=$(mktemp -d "$root/target/package.XXXXXX")
trap 'rm -rf -- "$stage"' EXIT
git clone -q --local --no-checkout "$root" "$stage/cilly"
git -C "$stage/cilly" checkout -q --detach "$revision"

version=$(python3 -c 'import sys,tomllib; print(tomllib.load(open(sys.argv[1],"rb"))["package"]["version"])' "$stage/cilly/Cargo.toml")
if [[ $# == 1 && $1 != "v$version" ]]; then
    echo "Expected v$version for commit $revision, received $1" >&2
    exit 1
fi

cat > "$stage/Cargo.toml" <<'TOML'
[workspace]
resolver = "3"
members = ["cilly", "cilly/runtime-profile"]
TOML
cp "$stage/cilly/Cargo.lock" "$stage/Cargo.lock"
"${CARGO:-cargo}" package --locked --workspace --manifest-path "$stage/Cargo.toml" --target-dir "$stage/build"

dist="$root/target/dist"
mkdir -p "$dist"
git archive --format=tar.gz --prefix="cilly-$version/" "$revision" -o "$stage/cilly-$version.tar.gz"
cp "$stage/build/package/"*.crate "$stage/cilly-$version.tar.gz" "$dist/"
echo "Packaged $revision in $dist"
