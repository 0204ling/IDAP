[CmdletBinding()]
param(
    [switch]$SkipUpdate,
    [switch]$OpenIndex
)

$ErrorActionPreference = "Stop"
$projectRoot = Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath $projectRoot

$gitCommand = Get-Command git -ErrorAction Stop
$gitRoot = Split-Path -Parent (Split-Path -Parent $gitCommand.Source)
$gitUnixBin = Join-Path $gitRoot "usr\bin"
if ((Test-Path -LiteralPath $gitUnixBin) -and ($env:Path -notlike "*$gitUnixBin*")) {
    $env:Path = "$gitUnixBin;$env:Path"
}

function Invoke-GitCommand {
    param([string[]]$Arguments)

    & git -c "safe.directory=$projectRoot" @Arguments
    if ($LASTEXITCODE -ne 0) {
        throw "Git command failed: git $($Arguments -join ' ')"
    }
}

function Get-ProjectPython {
    param([string]$ProjectPath)

    $venvPython = Join-Path $ProjectPath ".venv\Scripts\python.exe"
    if (Test-Path -LiteralPath $venvPython) {
        return $venvPython
    }

    $pythonCommand = Get-Command python -ErrorAction SilentlyContinue
    if ($null -eq $pythonCommand) {
        throw "Python was not found. Install Python 3.10 or later, then run this script again."
    }

    & $pythonCommand.Source -m venv (Join-Path $ProjectPath ".venv")
    if ($LASTEXITCODE -ne 0) {
        throw "Could not create the virtual environment for $ProjectPath."
    }

    & $venvPython -m pip install -r (Join-Path $ProjectPath "requirements.txt")
    if ($LASTEXITCODE -ne 0) {
        throw "Could not install dependencies for $ProjectPath."
    }

    return $venvPython
}

function Build-HospitalComparisonData {
    param([string]$ProjectPath, [string]$PythonPath)

    $resultFile = Join-Path $ProjectPath "data\processed\monthly_indicator_results.csv"
    if (Test-Path -LiteralPath $resultFile) {
        return
    }

    $demoDataDirectory = Join-Path $ProjectPath "demo_data"
    if (-not (Test-Path -LiteralPath $demoDataDirectory)) {
        Write-Warning "Hospital comparison is missing demo_data and cannot build $resultFile. Provide source or demo data, then rerun this script."
        return
    }

    Push-Location -LiteralPath $ProjectPath
    try {
        & $PythonPath "scripts\build_processed_dataset.py"
        if ($LASTEXITCODE -ne 0) {
            throw "Could not build the hospital comparison dataset."
        }
    }
    finally {
        Pop-Location
    }
}

function Start-StreamlitService {
    param([string]$Name, [string]$ProjectPath, [int]$Port)

    $listener = Get-NetTCPConnection -LocalPort $Port -State Listen -ErrorAction SilentlyContinue
    if ($listener) {
        Write-Host "$Name is already listening on http://localhost:$Port"
        return
    }

    $pythonPath = Get-ProjectPython -ProjectPath $ProjectPath
    if ($Name -eq "Hospital comparison") {
        Build-HospitalComparisonData -ProjectPath $ProjectPath -PythonPath $pythonPath
    }

    $process = Start-Process -FilePath $pythonPath -ArgumentList "-m", "streamlit", "run", "app.py", "--server.port", "$Port", "--server.headless", "true", "--browser.gatherUsageStats", "false" -WorkingDirectory $ProjectPath -WindowStyle Hidden -PassThru
    Write-Host "$Name started on http://localhost:$Port (PID $($process.Id))"
}

if (-not $SkipUpdate) {
    Invoke-GitCommand -Arguments @("submodule", "update", "--init", "--remote", "--recursive")
}

$services = @(
    @{ Name = "AKI risk prediction"; Path = (Join-Path $projectRoot "AKI_Web"); Port = 8501 },
    @{ Name = "MDD"; Path = (Join-Path $projectRoot "MDD"); Port = 8502 },
    @{ Name = "Province-wide QC"; Path = (Join-Path $projectRoot "Quality_Control_Province_Wide"); Port = 8503 },
    @{ Name = "Hospital comparison"; Path = (Join-Path $projectRoot "Quality_Control_Hospital_Comparison"); Port = 8504 }
)

foreach ($service in $services) {
    Start-StreamlitService -Name $service.Name -ProjectPath $service.Path -Port $service.Port
}

if ($OpenIndex) {
    Start-Process -FilePath (Join-Path $projectRoot "index.html")
}
