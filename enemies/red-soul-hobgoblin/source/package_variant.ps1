$ErrorActionPreference = 'Stop'
$VariantRoot = Split-Path -Parent $PSScriptRoot
$VariantFiles = @(
    'README.md', 'docs/HANDOFF.md',
    'source/red-soul-hobgoblin.blend', 'source/base-soul-hobgoblin.blend',
    'source/build_red_variant.py', 'source/character_geometry.py',
    'source/verify_variant.py', 'source/verify_exports.mjs', 'source/package_variant.ps1',
    'exports/red-soul-hobgoblin-rigged.glb', 'exports/red-soul-hobgoblin-static.glb',
    'exports/red-soul-hobgoblin-casting-demo.glb', 'exports/hobgoblin-fireball.glb',
    'exports/red-soul-hobgoblin.asset.json', 'exports/build-report.json',
    'exports/validation-report.json', 'exports/blender-verification.json',
    'renders/red-hobgoblin-casting.png', 'renders/red-hobgoblin-front.png', 'renders/fireball-detail.png'
)
$VariantChecksums = foreach ($VariantRelative in $VariantFiles) {
    $VariantHash = (Get-FileHash -LiteralPath (Join-Path $VariantRoot $VariantRelative) -Algorithm SHA256).Hash.ToLowerInvariant()
    "$VariantHash  $VariantRelative"
}
$VariantChecksums | Set-Content -LiteralPath (Join-Path $VariantRoot 'exports/SHA256SUMS.txt') -Encoding ascii
$VariantFiles += 'exports/SHA256SUMS.txt'
$VariantZipPath = Join-Path $VariantRoot 'Grim-and-Hara_Red-Soul-Hobgoblin-Firecaster.zip'
$VariantStream = [System.IO.File]::Open($VariantZipPath, [System.IO.FileMode]::Create)
$VariantArchive = [System.IO.Compression.ZipArchive]::new($VariantStream, [System.IO.Compression.ZipArchiveMode]::Create)
try {
    foreach ($VariantRelative in $VariantFiles) {
        [System.IO.Compression.ZipFileExtensions]::CreateEntryFromFile($VariantArchive, (Join-Path $VariantRoot $VariantRelative), $VariantRelative, [System.IO.Compression.CompressionLevel]::Optimal) | Out-Null
    }
} finally { $VariantArchive.Dispose(); $VariantStream.Dispose() }
$VariantReadArchive = [System.IO.Compression.ZipFile]::OpenRead($VariantZipPath)
try {
    if ($VariantReadArchive.Entries.Count -ne $VariantFiles.Count) { throw 'Archive entry count mismatch.' }
    foreach ($VariantRelative in $VariantFiles) {
        $VariantEntry = $VariantReadArchive.GetEntry($VariantRelative)
        if (-not $VariantEntry) { throw "Missing archive entry: $VariantRelative" }
        $VariantEntryStream = $VariantEntry.Open()
        $VariantHasher = [System.Security.Cryptography.SHA256]::Create()
        try { $VariantEntryHash = [Convert]::ToHexString($VariantHasher.ComputeHash($VariantEntryStream)) } finally { $VariantHasher.Dispose(); $VariantEntryStream.Dispose() }
        if ($VariantEntryHash -ne (Get-FileHash -LiteralPath (Join-Path $VariantRoot $VariantRelative) -Algorithm SHA256).Hash) { throw "Hash mismatch: $VariantRelative" }
    }
    "Verified $($VariantReadArchive.Entries.Count) archive entries and SHA256 hashes."
} finally { $VariantReadArchive.Dispose() }
Get-Item -LiteralPath $VariantZipPath | Select-Object FullName, Length
