<#
  Builds FeedLab for Windows:
    build\cm-FeedLab\         portable folder (embedded Python + packages + app)
    dist\cm-FeedLab-<ver>-portable.zip
    dist\cm-FeedLab-Setup-<ver>.exe   (if Inno Setup is installed)

  Requirements: Windows 10/11 x64, a regular Python 3.x x64 on PATH (same minor version as -PyVersion),
  internet access. Usage (PowerShell):  .\windows\build.ps1 [-Version 0.3.0] [-PyVersion 3.13.9] [-Edition PRO]
  -Edition PRO: cm-FeedLab PRO (Palace and simulations on Linux servers), installed next to cm-FeedLab.
#>
param(
  [string]$Version = "",
  [string]$PyVersion = "",
  [string]$Edition = ""
)
$ErrorActionPreference = "Stop"
$ProgressPreference = "SilentlyContinue"
$root  = Split-Path $PSScriptRoot -Parent
$name  = if ($Edition) { "cm-FeedLab $Edition" } else { "cm-FeedLab" }      # shown name
$stem  = $name -replace " ", "-"                                            # folder and file names
$build = Join-Path $root "build\cm-FeedLab"
$dist  = Join-Path $root "dist"

if (-not $Version) {
  $Version = (Select-String -Path "$root\pyproject.toml" -Pattern '^version = "(.+)"').Matches[0].Groups[1].Value
}
if (-not $PyVersion) { $PyVersion = (python -c "import platform; print(platform.python_version())").Trim() }
$tag = ($PyVersion.Split(".")[0..1] -join "")
Write-Host "FeedLab $Version  -  Python $PyVersion (embedded)"

if (Test-Path $build) { Remove-Item -Recurse -Force $build }
New-Item -ItemType Directory -Force $build, $dist | Out-Null

# 1. embedded Python
$zip = Join-Path $env:TEMP "python-$PyVersion-embed-amd64.zip"
if (-not (Test-Path $zip)) {
  Invoke-WebRequest "https://www.python.org/ftp/python/$PyVersion/python-$PyVersion-embed-amd64.zip" -OutFile $zip
}
Expand-Archive $zip -DestinationPath "$build\python"
# search path: stdlib zip, site-packages (with .pth processing) and the app folder
Set-Content -Encoding ascii "$build\python\python$tag._pth" "python$tag.zip`r`n.`r`nLib\site-packages`r`n..\app`r`nimport site`r`n"

# 2. packages (installed by a regular Python of the same version into the embedded site-packages)
python -m pip install --upgrade pip
python -m pip install --target "$build\python\Lib\site-packages" --no-warn-script-location `
  -r "$root\requirements-desktop.txt" pip setuptools
if ($LASTEXITCODE -ne 0) { throw "pip install failed" }

if ($Edition) {
  # Palace needs Gmsh (tetrahedral mesh), the servers paramiko (SSH), the phone notifications segno (QR code)
  $sp = "$build\python\Lib\site-packages"
  python -m pip install --target $sp --no-warn-script-location "gmsh>=4.13" "paramiko>=3.4" "segno>=1.6"
  if ($LASTEXITCODE -ne 0) { throw "pip install (edition) failed" }
  # the gmsh DLL is in the wheel's "data": with --target it does not land next to gmsh.py
  if (-not (Get-ChildItem $sp -Filter "gmsh*.dll" -ErrorAction SilentlyContinue)) {
    $dll = Get-ChildItem -Recurse "$build\python" -Filter "gmsh*.dll" -ErrorAction SilentlyContinue | Select-Object -First 1
    if (-not $dll) {
      $wd = Join-Path $env:TEMP "gmshwhl"; Remove-Item -Recurse -Force $wd -ErrorAction SilentlyContinue
      $gv = (Get-ChildItem $sp -Directory -Filter "gmsh-*.dist-info" | Select-Object -First 1).Name -replace '^gmsh-(.*)\.dist-info$','$1'
      python -m pip download --no-deps --only-binary=:all: -d $wd "gmsh==$gv"
      if ($LASTEXITCODE -ne 0) { throw "gmsh wheel download failed" }
      $whl = Get-ChildItem $wd -Filter "gmsh-*.whl" | Select-Object -First 1
      Copy-Item $whl.FullName "$wd\g.zip"; Expand-Archive "$wd\g.zip" -DestinationPath "$wd\x"
      $dll = Get-ChildItem -Recurse "$wd\x" -Filter "gmsh*.dll" | Select-Object -First 1
    }
    if (-not $dll) { throw "gmsh DLL not found" }
    Copy-Item $dll.FullName "$sp\"
    Write-Host "gmsh DLL: $($dll.Name) -> site-packages"
  }
}

# 3. the app
New-Item -ItemType Directory -Force "$build\app" | Out-Null
Copy-Item -Recurse "$root\feedlab" "$build\app\feedlab"
Copy-Item -Recurse "$root\feedlab_x" "$build\app\feedlab_x"      # 3 cm: FeedLab 1.1.0
# the code shared with mm-FeedLab (git submodule core/), next to the program package
if (-not (Test-Path "$root\core\feedlab_core\__init__.py")) { throw "FeedLab-core missing: git submodule update --init" }
Copy-Item -Recurse "$root\core\feedlab_core" "$build\app\feedlab_core"
Copy-Item -Recurse "$root\.streamlit" "$build\app\.streamlit"
Copy-Item -Recurse "$root\docs" "$build\app\docs"
# the PDFs are enough: the manual sources (screenshots, scripts) stay in the repository
Remove-Item -Recurse -Force "$build\app\docs\manual\img", "$build\app\docs\manual\tools", "$build\app\docs\web", "$build\app\docs\manual\FeedLab_Manuale_IT.pdf" -ErrorAction SilentlyContinue
Copy-Item "$root\feedlab_main.py", "$root\README.md", "$root\LICENSE" "$build\app\"
Copy-Item "$root\LICENSE" "$build\LICENSE.txt"
# a new icon file name for every version: Windows caches icons by file name (shortcuts, taskbar)
Copy-Item "$root\windows\feedlab.ico" "$build\$stem-$Version.ico"
if ($Edition) { Set-Content -Encoding ascii "$build\app\feedlab\EDITION" "$Edition $Version" }
Get-ChildItem -Recurse -Directory -Filter "__pycache__" "$build\app" | Remove-Item -Recurse -Force

# 4. launchers. The Python interpreters are used exactly as published by python.org, with the Python
# Software Foundation's digital signature intact: a renamed / re-iconed copy (formerly FeedLab.exe, made with
# rcedit) has a broken signature and is what antivirus heuristics flag. The FeedLab icon comes from the
# shortcuts (and from the window, set at run time).
Set-Content -Encoding ascii "$build\$name.bat" "@start `"`" `"%~dp0python\pythonw.exe`" -m feedlab.desktop %*`r`n"
Set-Content -Encoding ascii "$build\$name (browser).bat" "@start `"`" `"%~dp0python\pythonw.exe`" -m feedlab.desktop --browser`r`n"
Set-Content -Encoding utf8 "$build\LEGGIMI.txt" @"
$name $Version - Progettazione di feed per parabole a 23, 13, 9, 6 e 3 cm
Avvio: doppio clic su $name.bat (finestra propria) oppure "$name (browser).bat".
openEMS (opzionale, per la deep analysis full-wave): scheda "Full-wave openEMS" > Installazione.
Progetto: https://github.com/IZ0JNY/FeedLab-cm
"@

# 5. precompile and self-test with the embedded interpreter
& "$build\python\python.exe" -m compileall -q "$build\app\feedlab" "$build\app\feedlab_x" "$build\app\feedlab_core" | Out-Null
& "$build\python\python.exe" -m feedlab.desktop --selftest
if ($LASTEXITCODE -ne 0) { throw "self-test failed" }

# 6. portable zip
$portable = Join-Path $dist "$stem-$Version-portable.zip"
if (Test-Path $portable) { Remove-Item $portable }
Compress-Archive -Path $build -DestinationPath $portable -CompressionLevel Optimal

# 7. installer
$iscc = (Get-Command iscc -ErrorAction SilentlyContinue).Source
if (-not $iscc) {
  foreach ($p in @("${env:ProgramFiles(x86)}\Inno Setup 6\ISCC.exe", "$env:ProgramFiles\Inno Setup 6\ISCC.exe",
                   "$env:LOCALAPPDATA\Programs\Inno Setup 6\ISCC.exe")) { if (Test-Path $p) { $iscc = $p } }
}
if ($iscc) {
  $defs = @("/DMyAppVersion=$Version")
  if ($Edition) {
    $defs += "/DMyAppName=$name", "/DMyAppDir=$stem", "/DMyAppIdGuid=7D3B9A51-4C2E-4F8A-9B6D-0E5F1A2C3D4E",
             "/DMyAppUserModelID=IZ0JNY.FeedLabCm$Edition"
  }
  & $iscc @defs "$root\windows\feedlab.iss"
  if ($LASTEXITCODE -ne 0) { throw "Inno Setup failed" }
} else {
  Write-Warning "Inno Setup non trovato: creato solo lo zip portatile."
}
# 8. SHA-256 checksums of what is published (users can check the download: Get-FileHash <file>)
$sums = Get-ChildItem $dist -File | Where-Object { $_.Name -like "cm-FeedLab-*" } | ForEach-Object {
  "{0}  {1}" -f (Get-FileHash $_.FullName -Algorithm SHA256).Hash.ToLower(), $_.Name }
Set-Content -Encoding ascii (Join-Path $dist "SHA256SUMS.txt") $sums
Get-ChildItem $dist | Format-Table Name, Length
