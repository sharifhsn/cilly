# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Run cilly's developer tasks with uv run scripts/dev.py."""

import argparse
import hashlib
import os
import shutil
import subprocess
import tempfile
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / "target"
CARGO = os.environ.get("CARGO", "cargo")
DOTNET = os.environ.get("DOTNET", "dotnet")


def run(*args: str | Path, cwd: Path = ROOT) -> None:
    subprocess.run(args, cwd=cwd, check=True)


def managed() -> None:
    """Build a path consumer and call its newly emitted DLL from C#."""
    example = ROOT / "examples/managed-dll"
    with tempfile.TemporaryDirectory(dir=TARGET) as tmp:
        caller = Path(tmp) / "caller"
        caller.mkdir()
        for name in ("Caller.csproj", "Program.cs"):
            shutil.copyfile(example / "caller" / name, caller / name)
        run(CARGO, "run", "--locked", "--manifest-path", example / "Cargo.toml",
            "--", caller / "Formulas.dll")
        run(DOTNET, "run", "--project", caller / "Caller.csproj", "--disable-build-servers")


def check() -> None:
    run(CARGO, "fmt", "--all", "--", "--check")
    run(CARGO, "fmt", "--manifest-path", "runtime-profile/Cargo.toml", "--", "--check")
    run(CARGO, "test", "--locked")
    run(CARGO, "doc", "--locked", "--no-deps", "--lib")
    managed()


def package(tag: str | None) -> None:
    """Verify both packages together without making cilly a nested workspace."""
    rev = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    with tempfile.TemporaryDirectory(dir=TARGET) as tmp:
        workspace = Path(tmp)
        source = workspace / "cilly"
        run("git", "clone", "--quiet", "--no-checkout", ROOT, source)
        run("git", "checkout", "--quiet", "--detach", rev, cwd=source)
        with (source / "Cargo.toml").open("rb") as manifest:
            version = tomllib.load(manifest)["package"]["version"]
        if tag and tag != f"v{version}":
            raise SystemExit(f"Expected v{version} for commit {rev}, received {tag}")

        (workspace / "Cargo.toml").write_text(
            '[workspace]\nresolver = "3"\nmembers = ["cilly", "cilly/runtime-profile"]\n'
        )
        shutil.copyfile(source / "Cargo.lock", workspace / "Cargo.lock")
        build = workspace / "build"
        run(CARGO, "package", "--locked", "--workspace", "--manifest-path",
            workspace / "Cargo.toml", "--target-dir", build)

        archive = workspace / f"cilly-{version}.tar.gz"
        run("git", "archive", "--format=tar.gz", f"--prefix=cilly-{version}/",
            "-o", archive, rev)
        dist = TARGET / "dist"
        dist.mkdir(exist_ok=True)
        artifacts = [archive]
        for crate in ("cilly", "cilly-runtime-profile"):
            artifacts.append(build / "package" / f"{crate}-{version}.crate")
        checksums = []
        for artifact in artifacts:
            shutil.copy2(artifact, dist / artifact.name)
            with artifact.open("rb") as file:
                digest = hashlib.file_digest(file, "sha256").hexdigest()
            checksums.append(f"{digest}  {artifact.name}\n")
            print(dist / artifact.name)
        manifest = dist / f"cilly-{version}.sha256"
        manifest.write_text("".join(checksums), encoding="ascii", newline="\n")
        print(manifest)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("check", help="check the Rust packages and C# consumer")
    commands.add_parser("managed", help="run only the C# consumer")
    commands.add_parser("package", help="verify release archives").add_argument("tag", nargs="?")
    args = parser.parse_args()
    TARGET.mkdir(exist_ok=True)
    os.environ.setdefault("CARGO_TARGET_DIR", str(TARGET))
    if args.command == "package":
        package(args.tag)
    elif args.command == "managed":
        managed()
    else:
        check()
