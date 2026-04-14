# Robust local runner for Windows PowerShell
# Usage: Open PowerShell, navigate to this folder and run: .\run_local.ps1

$projectDir = Split-Path -Path $MyInvocation.MyCommand.Definition -Parent
Set-Location -LiteralPath $projectDir

Write-Host "Project directory: $projectDir"

# Check Python availability
$pythonCmd = Get-Command python -ErrorAction SilentlyContinue
if (-not $pythonCmd) {
    Write-Host "Python was not found. Install Python (https://www.python.org/) and ensure it's on PATH." -ForegroundColor Red
    exit 1
}

Write-Host "Python found: $($pythonCmd.Source)"

# Create virtual environment if missing
if (-not (Test-Path -Path ".venv")) {
    Write-Host "Creating virtual environment .venv..."
    python -m venv .venv
} else {
    Write-Host "Virtual environment .venv already exists."
}

# Ensure activation script exists
$activatePath = Join-Path -Path ".venv\Scripts" -ChildPath "Activate.ps1"
if (-not (Test-Path -Path $activatePath)) {
    Write-Host "Activation script not found at $activatePath; recreate venv or check permissions." -ForegroundColor Red
    exit 1
}

# Allow script activation for this session
Write-Host "Setting execution policy for this session..."
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope Process -Force

# Activate venv
Write-Host "Activating virtual environment..."
. .\.venv\Scripts\Activate.ps1

# Upgrade pip and install Streamlit
Write-Host "Upgrading pip and installing Streamlit..."
python -m pip install --upgrade pip setuptools wheel
pip install streamlit

# Run Streamlit using python -m to avoid PATH issues
Write-Host "Starting Streamlit app..."
python -m streamlit run app.py
