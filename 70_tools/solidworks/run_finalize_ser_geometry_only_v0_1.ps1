param(
    [string]$ProjectRoot = 'F:\China Graduate Future Flight Vehicle Innovation Competition',
    [string]$SolidWorksRoot = 'F:\Windows_profile\solidworks'
)

$ErrorActionPreference = 'Stop'

$interopDir = Join-Path $SolidWorksRoot 'SOLIDWORKS'
$sldworksInterop = Join-Path $interopDir 'SolidWorks.Interop.sldworks.dll'
$source = Join-Path $ProjectRoot '70_tools\solidworks\finalize_ser_geometry_only_v0_1.cs'

[void][Reflection.Assembly]::LoadFrom($sldworksInterop)

Add-Type -Path $source -ReferencedAssemblies @(
    $sldworksInterop,
    'System.Core.dll'
)

[SerGeometryOnlyFinalizer]::Run($ProjectRoot)
