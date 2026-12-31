"""Builds the offline kit in install/offline. Needs internet. Start it in the workshop folder:

    uv run install/build_offline_kit.py

The kit holds uv, Python and every package in uv.lock for the platforms in TARGETS.
Build it again after you change pyproject.toml or uv.lock.
"""

import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from urllib.parse import unquote

PYTHON = "3.14"
KIT = Path(__file__).resolve().parent / "offline"
ROOT = KIT.parent.parent
UV = os.environ.get("UV", "uv")
PYTHON_RELEASES = "https://github.com/astral-sh/python-build-standalone/releases/download/"


def manylinux(arch):
    return [f"manylinux_2_{minor}_{arch}" for minor in range(34, 4, -1)] + [
        f"manylinux2014_{arch}", f"manylinux2010_{arch}", f"manylinux1_{arch}"]


# uv release name: (Python download os, arch, libc), uv --python-platform, wheel platform tags.
# Intel Macs are missing: argon2-cffi-bindings has no wheel for them.
# Linux needs glibc 2.34 or newer: cryptography and lakers-python have no older wheels.
TARGETS = {
    "x86_64-pc-windows-msvc": (("windows", "x86_64", "none"), "x86_64-pc-windows-msvc", ["win_amd64"]),
    "aarch64-apple-darwin": (("macos", "aarch64", "none"), "aarch64-apple-darwin", ["macosx_11_0_arm64"]),
    "x86_64-unknown-linux-gnu": (("linux", "x86_64", "gnu"), "x86_64-manylinux_2_34", manylinux("x86_64")),
    "aarch64-unknown-linux-gnu": (("linux", "aarch64", "gnu"), "aarch64-manylinux_2_34", manylinux("aarch64")),
}


def run(*args):
    result = subprocess.run(args, capture_output=True, text=True, cwd=ROOT)
    if result.returncode:
        sys.exit(f"Failed: {' '.join(args)}\n{result.stderr}")
    return result.stdout


def download(url, path, sha256=None):
    print("  ", path.name)
    path.parent.mkdir(parents=True, exist_ok=True)
    run("curl", "-fsSL", "--retry", "3", "-o", str(path), url)
    if sha256 and hashlib.sha256(path.read_bytes()).hexdigest() != sha256:
        sys.exit(f"Wrong checksum: {path}")


def add_uv(version):
    print(f"uv {version}")
    for target in TARGETS:
        name = f"uv-{target}.zip" if "windows" in target else f"uv-{target}.tar.gz"
        url = f"https://github.com/astral-sh/uv/releases/download/{version}/{name}"
        download(url, KIT / "uv" / name, sha256=run("curl", "-fsSL", url + ".sha256").split()[0])


def add_python():
    # Same uv version as in the kit, so the laptop asks for exactly these files.
    downloads = json.loads(run(UV, "python", "list", "--all-platforms", "--all-arches",
                               "--only-downloads", "--show-urls", "--output-format", "json"))
    builds = [d for d in downloads if d["implementation"] == "cpython" and d["variant"] == "default"
              and re.fullmatch(rf"{re.escape(PYTHON)}\.\d+", d["version"])]
    version = max((d["version"] for d in builds), key=lambda v: [int(n) for n in v.split(".")])
    print(f"Python {version}")
    for platform, _, _ in TARGETS.values():
        build = next(d for d in builds if d["version"] == version and (d["os"], d["arch"], d["libc"]) == platform)
        # The laptop uses install/offline/python as mirror for PYTHON_RELEASES.
        download(build["url"], KIT / "python" / unquote(build["url"].removeprefix(PYTHON_RELEASES)))
    return version


def add_packages():
    print("Packages")
    requirements = KIT / "requirements.txt"
    run(UV, "export", "--frozen", "--no-emit-project", "--quiet", "-o", str(requirements))
    wheels = KIT / "wheels"
    py = PYTHON.replace(".", "")
    with tempfile.TemporaryDirectory() as tmp:
        for target, (_, uv_platform, platforms) in TARGETS.items():
            print("  ", target)
            pins = Path(tmp) / f"{target}.txt"
            run(UV, "pip", "compile", str(requirements), "--no-deps", "--quiet", "--no-header", "--no-annotate",
                "--python-platform", uv_platform, "--python-version", PYTHON, "-o", str(pins))
            tags = [arg for platform in platforms for arg in ("--platform", platform)]
            run(UV, "tool", "run", "pip", "download", "--quiet", "--no-deps", "--only-binary=:all:",
                "--implementation", "cp", "--python-version", py, "--abi", f"cp{py}", "--abi", "abi3",
                "--abi", "none", *tags, "-r", str(pins), "-d", str(wheels))
            # Fails if a package for this platform is missing in the kit.
            run(UV, "pip", "install", "--dry-run", "--offline", "--no-index", "--find-links", str(wheels),
                "-r", str(requirements), "--python-platform", uv_platform, "--python-version", PYTHON,
                "--target", str(Path(tmp) / "check"))


def main():
    shutil.rmtree(KIT, ignore_errors=True)
    uv_version = run(UV, "--version").split()[1]
    add_uv(uv_version)
    python_version = add_python()
    add_packages()
    (KIT / "versions.txt").write_text(
        f"UV_VERSION={uv_version}\nPYTHON_VERSION={python_version}\n", encoding="utf-8", newline="\n")
    size = sum(f.stat().st_size for f in KIT.rglob("*") if f.is_file())
    print(f"Done: {KIT} ({size // 2**20} MB)")


if __name__ == "__main__":
    main()
