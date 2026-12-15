$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest

$repo = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$version = '9.20.0'
$root = Join-Path $env:RUNNER_TEMP 'ZeroCaliber-build'
# The upstream portable installer requires a short destination path.
$stage = 'C:\zc-package'
if (Test-Path $stage) { throw "Build staging directory already exists: $stage" }
New-Item -ItemType Directory -Path $root, $stage -Force | Out-Null
$filename = "calibre-portable-installer-$version.exe"
$installer = Join-Path $root $filename
Invoke-WebRequest -Uri "https://download.calibre-ebook.com/$version/$filename" -OutFile $installer
$checksumFile = Join-Path $root "$filename.sha512"
Invoke-WebRequest -Uri "https://calibre-ebook.com/signatures/$filename.sha512" -OutFile $checksumFile
$signature = [System.IO.File]::ReadAllText($checksumFile)
$expected = [regex]::Match($signature, '(?i)\b[0-9a-f]{128}\b').Value
if (-not $expected -or (Get-FileHash $installer -Algorithm SHA512).Hash -ne $expected) {
    throw "Upstream installer SHA512 verification failed. Expected: $expected; actual: $((Get-FileHash $installer -Algorithm SHA512).Hash)"
}
$p = Start-Process -FilePath $installer -ArgumentList $stage -Wait -PassThru
if ($p.ExitCode -ne 0) { throw "Portable extraction failed: $($p.ExitCode)" }
$portable = Join-Path $stage 'Calibre Portable'
$launcher = Join-Path $portable 'calibre-portable.exe'
$debug = Join-Path $portable 'Calibre\calibre-debug.exe'
if (!(Test-Path $launcher) -or !(Test-Path $debug)) { throw 'Portable runtime files missing' }

# Use the upstream frozen runtime with a source overlay of the changed modules.
$overlay = Join-Path $portable 'ZeroCaliberSource'
$files = @(
    'calibre/gui2/actions/store.py',
    'calibre/gui2/store/search/search.py',
    'calibre/gui2/ebook_download.py'
)
foreach ($file in $files) {
    $dest = Join-Path $overlay $file
    New-Item -ItemType Directory -Path (Split-Path $dest) -Force | Out-Null
    Copy-Item (Join-Path $repo "src/$file") $dest
}
@'
@echo off
setlocal
set "CALIBRE_DEVELOP_FROM=%~dp0ZeroCaliberSource"
set "CALIBRE_NO_DEFAULT_PROGRAMS=1"
start "" "%~dp0calibre-portable.exe" %*
'@ | Set-Content -Encoding ASCII (Join-Path $portable 'ZeroCaliber.cmd')

# Verify that the embedded interpreter actually loads our modified module.
$env:CALIBRE_DEVELOP_FROM = $overlay
$env:CALIBRE_CONFIG_DIRECTORY = Join-Path $root 'SmokeSettings'
$env:QT_QPA_PLATFORM = 'offscreen'
& $debug -c "from calibre.gui2.actions.store import StoreAction; from calibre.gui2.store.search.search import SearchDialog; import inspect; assert hasattr(StoreAction, 'open_oceanofpdf'); assert hasattr(SearchDialog, 'download_selected'); print(inspect.getfile(StoreAction))"
if ($LASTEXITCODE -ne 0) { throw 'Modified runtime import smoke test failed' }
Remove-Item Env:CALIBRE_DEVELOP_FROM, Env:CALIBRE_CONFIG_DIRECTORY, Env:QT_QPA_PLATFORM -ErrorAction SilentlyContinue

Copy-Item (Join-Path $repo 'LICENSE') (Join-Path $portable 'ZeroCaliber-LICENSE.txt')
Copy-Item (Join-Path $repo 'ZEROCALIBER_BUILD.md') (Join-Path $portable 'ZeroCaliber-README.md')
$sourceArchive = Join-Path $portable 'ZeroCaliber-source.zip'
& git -C $repo archive --format=zip -o $sourceArchive HEAD
if ($LASTEXITCODE -ne 0) { throw 'Source archive creation failed' }
$dist = Join-Path $repo 'dist'
New-Item -ItemType Directory -Path $dist -Force | Out-Null
$zip = Join-Path $dist "ZeroCaliber-portable-$version-x64.zip"
Add-Type -AssemblyName System.IO.Compression.FileSystem
[System.IO.Compression.ZipFile]::CreateFromDirectory($portable, $zip, [System.IO.Compression.CompressionLevel]::Optimal, $true)
$archive = [System.IO.Compression.ZipFile]::OpenRead($zip)
try {
    $names = @($archive.Entries | ForEach-Object FullName)
    foreach ($required in @('Calibre Portable/ZeroCaliber.cmd','Calibre Portable/calibre-portable.exe','Calibre Portable/ZeroCaliberSource/calibre/gui2/actions/store.py')) {
        if ($required -notin $names) { throw "ZIP missing $required" }
    }
} finally { $archive.Dispose() }
(Get-FileHash $zip -Algorithm SHA256).Hash.ToLowerInvariant() + '  ' + (Split-Path $zip -Leaf) | Set-Content -Encoding ASCII "$zip.sha256"
Write-Host "Portable archive: $zip"
