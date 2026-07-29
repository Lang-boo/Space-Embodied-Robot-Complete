param(
    [string]$ProjectRoot = 'F:\China Graduate Future Flight Vehicle Innovation Competition',
    [string]$SolidWorksRoot = 'F:\Windows_profile\solidworks'
)

$ErrorActionPreference = 'Stop'

$interopDir = Join-Path $SolidWorksRoot 'SOLIDWORKS'
$sldworksInterop = Join-Path $interopDir 'SolidWorks.Interop.sldworks.dll'
$swconstInterop = Join-Path $interopDir 'SolidWorks.Interop.swconst.dll'
$source = Join-Path $ProjectRoot '70_tools\solidworks\inspect_ser_engineering_visual_v1_0.cs'

[void][Reflection.Assembly]::LoadFrom($sldworksInterop)
[void][Reflection.Assembly]::LoadFrom($swconstInterop)

Add-Type -Path $source -ReferencedAssemblies @(
    $sldworksInterop,
    'System.Core.dll',
    'System.Security.dll',
    'System.Xml.dll'
)

[SerEngineeringVisualV1Inspector]::Run($ProjectRoot)
