$ErrorActionPreference = 'Stop'
$CharacterRoot = Split-Path -Parent $PSScriptRoot
$CharacterFiles = @(
    'README.md', 'docs/HANDOFF.md',
    'source/soul-hobgoblin.blend', 'source/build_hobgoblin.py', 'source/character_geometry.py',
    'source/verify_character.py', 'source/verify_exports.mjs', 'source/package_character.ps1', 'source/concept-reference.png',
    'exports/soul-hobgoblin-static.glb', 'exports/soul-hobgoblin-rigged.glb',
    'exports/soul-hobgoblin.asset.json', 'exports/build-report.json',
    'exports/validation-report.json', 'exports/blender-verification.json',
    'renders/soul-hobgoblin-three-quarter.png', 'renders/soul-hobgoblin-front.png', 'renders/soul-hobgoblin-back.png'
)
$CharacterChecksums = foreach ($CharacterRelative in $CharacterFiles) {
    $CharacterHash = (Get-FileHash -LiteralPath (Join-Path $CharacterRoot $CharacterRelative) -Algorithm SHA256).Hash.ToLowerInvariant()
    "$CharacterHash  $CharacterRelative"
}
$CharacterChecksums | Set-Content -LiteralPath (Join-Path $CharacterRoot 'exports/SHA256SUMS.txt') -Encoding ascii
$CharacterFiles += 'exports/SHA256SUMS.txt'
$CharacterZipPath = Join-Path $CharacterRoot 'Grim-and-Hara_Soul-Hobgoblin-Model.zip'
$CharacterStream = [System.IO.File]::Open($CharacterZipPath, [System.IO.FileMode]::Create)
$CharacterArchive = [System.IO.Compression.ZipArchive]::new($CharacterStream, [System.IO.Compression.ZipArchiveMode]::Create)
try {
    foreach ($CharacterRelative in $CharacterFiles) {
        [System.IO.Compression.ZipFileExtensions]::CreateEntryFromFile($CharacterArchive, (Join-Path $CharacterRoot $CharacterRelative), $CharacterRelative, [System.IO.Compression.CompressionLevel]::Optimal) | Out-Null
    }
} finally { $CharacterArchive.Dispose(); $CharacterStream.Dispose() }
$CharacterReadArchive = [System.IO.Compression.ZipFile]::OpenRead($CharacterZipPath)
try {
    if ($CharacterReadArchive.Entries.Count -ne $CharacterFiles.Count) { throw 'Archive entry count mismatch.' }
    foreach ($CharacterRelative in $CharacterFiles) {
        $CharacterEntry = $CharacterReadArchive.GetEntry($CharacterRelative)
        if (-not $CharacterEntry) { throw "Missing archive entry: $CharacterRelative" }
        $CharacterEntryStream = $CharacterEntry.Open()
        $CharacterHasher = [System.Security.Cryptography.SHA256]::Create()
        try { $CharacterEntryHash = [Convert]::ToHexString($CharacterHasher.ComputeHash($CharacterEntryStream)) } finally { $CharacterHasher.Dispose(); $CharacterEntryStream.Dispose() }
        if ($CharacterEntryHash -ne (Get-FileHash -LiteralPath (Join-Path $CharacterRoot $CharacterRelative) -Algorithm SHA256).Hash) { throw "Hash mismatch: $CharacterRelative" }
    }
    "Verified $($CharacterReadArchive.Entries.Count) archive entries and SHA256 hashes."
} finally { $CharacterReadArchive.Dispose() }
Get-Item -LiteralPath $CharacterZipPath | Select-Object FullName, Length
