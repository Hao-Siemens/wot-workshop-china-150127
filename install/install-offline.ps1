# Installs the workshop from install\offline without internet. Start it in the workshop folder:
#   powershell -ExecutionPolicy Bypass -File install\install-offline.ps1

$kit = Join-Path $PSScriptRoot 'offline'
$root = Split-Path $PSScriptRoot
$versions = ConvertFrom-StringData (Get-Content -Raw (Join-Path $kit 'versions.txt') -ErrorAction Stop)
$python = "cpython-$($versions.PYTHON_VERSION)-windows-x86_64-none"
$mirror = 'file:///' + ((Join-Path $kit 'python') -replace '\\', '/')
$tmp = Join-Path ([IO.Path]::GetTempPath()) ([Guid]::NewGuid())

function Invoke-Uv {
    & $uv --offline @args
    if ($LASTEXITCODE) { throw "uv $args failed" }
}

try {
    Expand-Archive (Join-Path $kit 'uv\uv-x86_64-pc-windows-msvc.zip') $tmp -ErrorAction Stop
    $uv = Join-Path $tmp 'uv.exe'

    if (-not (Get-Command uv -ErrorAction SilentlyContinue)) {
        $bin = if ($env:UV_INSTALL_DIR) { $env:UV_INSTALL_DIR } else { Join-Path $HOME '.local\bin' }
        Write-Host "Installing uv $($versions.UV_VERSION) to $bin"
        New-Item -ItemType Directory -Force $bin | Out-Null
        Copy-Item (Join-Path $tmp '*.exe') $bin -ErrorAction Stop
        if (-not $env:UV_NO_MODIFY_PATH) {
            $env:UV_TOOL_BIN_DIR = $bin
            Invoke-Uv tool update-shell
            Remove-Item Env:UV_TOOL_BIN_DIR
        }
    }

    Push-Location $root
    try {
        Invoke-Uv python install $python --no-bin --mirror $mirror
        Invoke-Uv venv --clear --python $python
        Invoke-Uv pip install --no-index --find-links (Join-Path $kit 'wheels') -r (Join-Path $kit 'requirements.txt')
        Invoke-Uv run python -c 'import wotpy'
    }
    finally {
        Pop-Location
    }
    Write-Host 'Done. Open a new terminal and start: uv run coffee_machine.py'
}
catch {
    Write-Host $_ -ForegroundColor Red
    exit 1
}
finally {
    Remove-Item $tmp -Recurse -Force -ErrorAction SilentlyContinue
}
