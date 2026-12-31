# Installation

There are three ways to install the workshop:

1. **Original**: you have normal internet.
2. **Mirror**: GitHub or PyPI is blocked or slow.
3. **Offline kit**: you have no internet at all.

## 1. Original

Follow the instructions in [README.md](README.md).

## 2. Mirror

[install/china.toml](install/china.toml) tells uv to use mirrors in China: Python from npmmirror, packages from Tsinghua.

1. Install uv. If the official installer does not work, use one of these:
   - `pip install uv -i https://pypi.tuna.tsinghua.edu.cn/simple`
   - the uv in the offline kit (option 3)
2. In the workshop folder run `uv sync --config-file install/china.toml`.

uv writes the mirror into `uv.lock`. The versions stay the same. Later commands such as `uv run` need no extra option.

To use another mirror, change the URLs in `china.toml`.

## 3. Offline kit

The folder `install/offline/` holds uv, Python and all packages, about 270 MB.

The kit works on:

- Windows x64
- macOS on Apple Silicon (M1 or newer)
- Linux x64 or arm64 with glibc 2.34 or newer, for example Ubuntu 22.04, Debian 12, RHEL 9 or newer

It does not work on Intel Macs or Windows on ARM.

**Trainer, with internet, before the workshop:**

1. Get the workshop folder from GitHub.
2. In the workshop folder run `uv run install/build_offline_kit.py`. It creates `install/offline/`. Run it again only when `uv.lock` changes.
3. Copy the workshop folder with `install/offline/` to a USB stick or a file share. Leave out `.git`, `.venv`, `solutions`, `slides`, `__pycache__` and `.vscode`. On Windows, change both paths and run:

   ```powershell
   robocopy "D:\Project\WoT GB\workshop" "E:\path\to\export" /E /XD .git .venv solutions slides __pycache__ .vscode
   ```

**Participant, without internet:**

1. Copy the workshop folder to your laptop.
2. In the workshop folder run:
   - Windows: `powershell -ExecutionPolicy Bypass -File install\install-offline.ps1`
   - macOS and Linux: `sh install/install-offline.sh`
3. Open a new terminal and run `uv run coffee_machine.py`.

The script installs uv to `~/.local/bin` if uv is missing. Then it installs Python and the packages into `.venv`.