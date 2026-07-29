param(
    [string]$ProjectRoot = 'F:\China Graduate Future Flight Vehicle Innovation Competition'
)

$ErrorActionPreference = 'Stop'

$source = Join-Path $ProjectRoot '70_tools\solidworks\annotate_ser_engineering_visual_views_v1_0.cs'

Add-Type -Path $source -ReferencedAssemblies @(
    'System.Core.dll',
    'System.Drawing.dll',
    'System.Security.dll'
)

[SerEngineeringVisualV1ViewAnnotator]::Run($ProjectRoot)
