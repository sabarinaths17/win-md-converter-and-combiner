# Build exe -> build compressed installer -> install/update on this PC -> (optionally) publish to GitHub.
#   .\release.ps1              build + installer + install locally
#   .\release.ps1 -Publish     ...and create a GitHub Release v<version> with the installer attached
# Version comes from APP_VERSION in main.py (bump it first; installers of older versions stay on GitHub Releases).
param([switch]$Publish, [string]$Notes = "")
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

$ver = (Select-String -Path main.py -Pattern '^APP_VERSION\s*=\s*"([^"]+)"').Matches[0].Groups[1].Value
Write-Host "== Convert to MD $ver ==" -ForegroundColor Cyan

# Never close an app the user has open (it may be mid-conversion); only the dist build blocks the rebuild.
if (Get-Process "Convert to MD", ConvertToMD -ErrorAction SilentlyContinue | Where-Object { $_.Path -like "$PSScriptRoot\dist\*" }) { throw "Close dist\Convert to MD.exe first" }

Write-Host "Building exe..." -ForegroundColor Cyan
$ErrorActionPreference = "Continue"   # PyInstaller writes progress to stderr
& venv\Scripts\python.exe -m PyInstaller --noconfirm --clean --onefile --windowed --name "Convert to MD" --icon icon.ico `
  --collect-all markitdown --collect-binaries pymupdf --hidden-import=pymupdf `
  --exclude-module pymupdf4llm --exclude-module pymupdf_layout --exclude-module matplotlib --exclude-module scipy `
  --exclude-module networkx --exclude-module IPython --exclude-module pytest `
  --collect-all winrt --collect-all magika --collect-all tkinterdnd2 --collect-all customtkinter `
  --hidden-import=markitdown --hidden-import=tkinterdnd2 --hidden-import=customtkinter --hidden-import=PIL `
  --hidden-import=pptx --hidden-import=docx --hidden-import=winrt.windows.media.ocr `
  --hidden-import=winrt.windows.graphics.imaging --hidden-import=winrt.windows.storage.streams `
  --hidden-import=winrt.windows.globalization --hidden-import=winrt.windows.foundation `
  --hidden-import=winrt.windows.foundation.collections --hidden-import=openpyxl --hidden-import=pandas `
  --hidden-import=pdfminer --hidden-import=pdfminer.high_level --hidden-import=bs4 `
  --add-data "venv\Lib\site-packages\tkinterdnd2;tkinterdnd2" main.py *> build.log
$ErrorActionPreference = "Stop"
if ($LASTEXITCODE -ne 0) { Get-Content build.log -Tail 20; throw "PyInstaller failed" }
Remove-Item build.log -ErrorAction SilentlyContinue

Write-Host "Building installer..." -ForegroundColor Cyan
$iscc = @("$env:LOCALAPPDATA\Programs\Inno Setup 6\ISCC.exe", "${env:ProgramFiles(x86)}\Inno Setup 6\ISCC.exe") |
        Where-Object { Test-Path $_ } | Select-Object -First 1
if (-not $iscc) { throw "Inno Setup not found (winget install JRSoftware.InnoSetup)" }
& $iscc "/DAppVersion=$ver" installer.iss | Select-Object -Last 3
if ($LASTEXITCODE -ne 0) { throw "ISCC failed" }
$setup = "installer\ConvertToMD-Setup-$ver.exe"
"{0}: {1:N1} MB" -f $setup, ((Get-Item $setup).Length / 1MB)

Write-Host "Installing/updating on this PC..." -ForegroundColor Cyan
if (Get-Process "Convert to MD", ConvertToMD -ErrorAction SilentlyContinue) {
  Write-Warning "Convert to MD is open - not installing. Close it, then run $setup"
} else {
  Start-Process $setup -ArgumentList "/SILENT","/TASKS=desktopicon","/NORESTART" -Wait
  "Installed $ver"
}

if ($Publish) {
  Write-Host "Publishing GitHub Release v$ver..." -ForegroundColor Cyan
  if (-not $Notes) { $Notes = "Convert to MD $ver installer (per-user, no admin needed)." }
  gh release create "v$ver" $setup --title "Convert to MD $ver" --notes $Notes
}
