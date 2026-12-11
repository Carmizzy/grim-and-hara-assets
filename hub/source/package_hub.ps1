$ErrorActionPreference = 'Stop'
$HubPackageRoot = Split-Path -Parent $PSScriptRoot
$HubFiles = @(
    'README.md',
    'source/deaths-bungalow.blend', 'source/build_hub.py', 'source/hub_geometry.py',
    'source/verify_hub.py', 'source/verify_exports.mjs', 'source/package_hub.ps1',
    'source/concept-reference.png',
    'exports/deaths-bungalow.glb', 'exports/deaths-bungalow-context.glb',
    'exports/deaths-bungalow.scene.json', 'exports/build-report.json',
    'exports/validation-report.json', 'exports/blender-verification.json',
    'renders/hub-overview.png', 'renders/bungalow-detail.png',
    'renders/bungalow-interior.png', 'renders/hub-layout.png',
    'docs/HANDOFF.md'
)
$HubChecksums = foreach ($HubRelative in $HubFiles) {
    $HubHash = (Get-FileHash -LiteralPath (Join-Path $HubPackageRoot $HubRelative) -Algorithm SHA256).Hash.ToLowerInvariant()
    "$HubHash  $HubRelative"
}
$HubChecksums | Set-Content -LiteralPath (Join-Path $HubPackageRoot 'exports/SHA256SUMS.txt') -Encoding ascii
$HubFiles += 'exports/SHA256SUMS.txt'
$HubZipPath = Join-Path $HubPackageRoot 'Grim-and-Hara_Deaths-Bungalow-Model.zip'
$HubZipStream = [System.IO.File]::Open($HubZipPath, [System.IO.FileMode]::Create)
$HubArchive = [System.IO.Compression.ZipArchive]::new($HubZipStream, [System.IO.Compression.ZipArchiveMode]::Create)
try {
    foreach ($HubRelative in $HubFiles) {
        [System.IO.Compression.ZipFileExtensions]::CreateEntryFromFile($HubArchive, (Join-Path $HubPackageRoot $HubRelative), $HubRelative, [System.IO.Compression.CompressionLevel]::Optimal) | Out-Null
    }
} finally { $HubArchive.Dispose(); $HubZipStream.Dispose() }
$HubReadArchive = [System.IO.Compression.ZipFile]::OpenRead($HubZipPath)
try {
    if ($HubReadArchive.Entries.Count -ne $HubFiles.Count) { throw 'Archive entry count mismatch.' }
    foreach ($HubRelative in $HubFiles) {
        $HubEntry = $HubReadArchive.GetEntry($HubRelative)
        if (-not $HubEntry) { throw "Missing archive entry: $HubRelative" }
        if ($HubEntry.Length -ne (Get-Item -LiteralPath (Join-Path $HubPackageRoot $HubRelative)).Length) { throw "Size mismatch: $HubRelative" }
        $HubEntryStream = $HubEntry.Open()
        $HubHasher = [System.Security.Cryptography.SHA256]::Create()
        try { $HubEntryHash = [Convert]::ToHexString($HubHasher.ComputeHash($HubEntryStream)) } finally { $HubHasher.Dispose(); $HubEntryStream.Dispose() }
        if ($HubEntryHash -ne (Get-FileHash -LiteralPath (Join-Path $HubPackageRoot $HubRelative) -Algorithm SHA256).Hash) { throw "Hash mismatch: $HubRelative" }
    }
    "Verified $($HubReadArchive.Entries.Count) archive entries."
} finally { $HubReadArchive.Dispose() }
Get-Item -LiteralPath $HubZipPath | Select-Object FullName, Length
