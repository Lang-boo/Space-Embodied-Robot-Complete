param(
    [string]$ProjectRoot = 'F:\China Graduate Future Flight Vehicle Innovation Competition',
    [string]$SolidWorksRoot = 'F:\Windows_profile\solidworks'
)

$ErrorActionPreference = 'Stop'

$interopDir = Join-Path $SolidWorksRoot 'SOLIDWORKS'
$sldworksInterop = Join-Path $interopDir 'SolidWorks.Interop.sldworks.dll'
$swconstInterop = Join-Path $interopDir 'SolidWorks.Interop.swconst.dll'
$source = Join-Path $ProjectRoot '70_tools\solidworks\create_ser_geometry_only_v0_1.cs'

[void][Reflection.Assembly]::LoadFrom($sldworksInterop)
[void][Reflection.Assembly]::LoadFrom($swconstInterop)

Add-Type -Path $source -ReferencedAssemblies @(
    $sldworksInterop,
    'System.Xml.dll',
    'System.Core.dll'
)

[SerGeometryOnlyBuilder]::Run($ProjectRoot, $SolidWorksRoot)
