# One-time setup for the tisza-video skill (Windows). -Check only lists what is missing and installs nothing.
param([switch]$Check)

$venv = Join-Path $HOME '.venvs\tisza-video'
$py = Join-Path $venv 'Scripts\python.exe'

function Test-Cmd($name) { [bool](Get-Command $name -ErrorAction SilentlyContinue) }
function Test-Py($code) {
    if (-not (Test-Path $py)) { return $false }
    & $py -c $code 2>$null | Out-Null
    $LASTEXITCODE -eq 0
}
function Install-App($id) {
    winget install --exact --id $id --accept-package-agreements --accept-source-agreements
    # pick up the new PATH without opening a new terminal
    $env:Path = [Environment]::GetEnvironmentVariable('Path', 'Machine') + ';' + [Environment]::GetEnvironmentVariable('Path', 'User')
}

$steps = @(
    @{ Name = 'FFmpeg'
       Test = { (Test-Cmd ffmpeg) -and (Test-Cmd ffprobe) }
       Install = { Install-App 'Gyan.FFmpeg' } },
    @{ Name = 'Node.js 22 or newer'
       Test = { (Test-Cmd node) -and ([int]((node -v) -replace '^v(\d+).*', '$1') -ge 22) }
       Install = { Install-App 'OpenJS.NodeJS.LTS' } },
    @{ Name = "Python environment ($venv)"
       Test = { Test-Path $py }
       Install = {
           if (Test-Cmd py) { py -3 -m venv $venv }
           if (-not (Test-Path $py)) { Install-App 'Python.Python.3.11'; py -3.11 -m venv $venv }
       } },
    @{ Name = 'NumPy and faster-whisper'
       Test = { Test-Py 'import numpy, faster_whisper' }
       Install = { & $py -m pip install numpy faster-whisper } },
    @{ Name = 'Speech model large-v3 (about 3 GB)'
       Test = { Test-Py "from faster_whisper import download_model; download_model('large-v3', local_files_only=True)" }
       Install = { & $py -c "from faster_whisper import download_model; download_model('large-v3')" } },
    @{ Name = 'yt-dlp (music from the team playlists)'
       Test = { Test-Cmd yt-dlp }
       Install = { Install-App 'yt-dlp.yt-dlp' } },
    @{ Name = 'HyperFrames skills'
       Test = { Test-Path (Join-Path $HOME '.claude\skills\hyperframes\SKILL.md') }
       Install = { npx --yes hyperframes skills } }
)
if (Test-Cmd nvidia-smi) {
    $steps += @{ Name = 'NVIDIA GPU libraries (faster transcription)'
        Test = { Test-Py "import importlib.util as u, sys; sys.exit(0 if u.find_spec('nvidia') and u.find_spec('nvidia.cublas') and u.find_spec('nvidia.cudnn') else 1)" }
        Install = { & $py -m pip install nvidia-cublas-cu12 nvidia-cudnn-cu12 } }
}

$missing = 0
foreach ($s in $steps) {
    if (& $s.Test) { Write-Host "ok       $($s.Name)"; continue }
    if (-not $Check) {
        Write-Host "install  $($s.Name)"
        & $s.Install
        if (& $s.Test) { Write-Host "ok       $($s.Name)"; continue }
    }
    Write-Host "MISSING  $($s.Name)"
    $missing++
}
if ($missing) { Write-Host "$missing missing"; exit 1 }
Write-Host "All set. Run the skill's Python scripts with: $py"
