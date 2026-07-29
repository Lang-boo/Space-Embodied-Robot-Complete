param(
    [string]$ProjectRoot = 'F:\China Graduate Future Flight Vehicle Innovation Competition'
)

$ErrorActionPreference = 'Stop'
$evidenceRoot = Join-Path $ProjectRoot '20_engineering\cad\Space_Embodied_Robot_CAD_V1_0\evidence'
$manifestPath = Join-Path $evidenceRoot 'evidence_seal_manifest.csv'

if (-not (Test-Path -LiteralPath $evidenceRoot)) {
    throw "Evidence root not found: $evidenceRoot"
}

$files = Get-ChildItem -LiteralPath $evidenceRoot -Recurse -File |
    Where-Object { $_.FullName -ne $manifestPath } |
    Sort-Object FullName

$rows = foreach ($file in $files) {
    $relative = $file.FullName.Substring($evidenceRoot.Length).TrimStart('\').Replace('\', '/')
    $hash = (Get-FileHash -LiteralPath $file.FullName -Algorithm SHA256).Hash.ToLowerInvariant()
    [pscustomobject]@{
        relative_path = $relative
        bytes = $file.Length
        sha256 = $hash
    }
}

$csv = $rows | ConvertTo-Csv -NoTypeInformation
[System.IO.File]::WriteAllLines($manifestPath, $csv, [System.Text.UTF8Encoding]::new($false))

Write-Output "EVIDENCE_SEAL_CREATED|records=$($rows.Count)|path=$manifestPath"
