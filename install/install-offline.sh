#!/bin/sh
# Installs the workshop from install/offline without internet. Start it in the workshop folder:
#   sh install/install-offline.sh
set -eu

here=$(cd "$(dirname "$0")" && pwd)
kit="$here/offline"
root=$(dirname "$here")
. "$kit/versions.txt"

case "$(uname -s)-$(uname -m)" in
    Darwin-arm64) target=aarch64-apple-darwin; platform=macos-aarch64-none ;;
    Linux-x86_64) target=x86_64-unknown-linux-gnu; platform=linux-x86_64-gnu ;;
    Linux-aarch64 | Linux-arm64) target=aarch64-unknown-linux-gnu; platform=linux-aarch64-gnu ;;
    *) echo "The offline kit does not support $(uname -s) $(uname -m)." >&2; exit 1 ;;
esac
python="cpython-$PYTHON_VERSION-$platform"

tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
tar -xzf "$kit/uv/uv-$target.tar.gz" -C "$tmp"
uv="$tmp/uv-$target/uv"
if [ "$(uname -s)" = Darwin ]; then
    xattr -dr com.apple.quarantine "$tmp" 2>/dev/null || true
fi

if ! command -v uv >/dev/null 2>&1; then
    bin="${UV_INSTALL_DIR:-$HOME/.local/bin}"
    echo "Installing uv $UV_VERSION to $bin"
    mkdir -p "$bin"
    cp "$uv" "$tmp/uv-$target/uvx" "$bin/"
    if [ -z "${UV_NO_MODIFY_PATH:-}" ]; then
        UV_TOOL_BIN_DIR="$bin" "$uv" --offline tool update-shell
    fi
fi

cd "$root"
"$uv" --offline python install "$python" --no-bin --mirror "file://$kit/python"
"$uv" --offline venv --clear --python "$python"
"$uv" --offline pip install --no-index --find-links "$kit/wheels" -r "$kit/requirements.txt"
"$uv" --offline run python -c 'import wotpy'
echo "Done. Open a new terminal and start: uv run coffee_machine.py"
