# .ycd.xml -> binary .ycd through CodeWalker.Core, then loads it back and lists clips and animations (Windows PowerShell 5.1).
# Example: ycd.ps1 -CodeWalker X:\CodeWalker -Xml export\my_anim_v1.ycd.xml -Out export\my_anim_v1.ycd
param(
	[Parameter(Mandatory)][string]$CodeWalker,
	[Parameter(Mandatory)][string]$Xml,
	[Parameter(Mandatory)][string]$Out
)
$ErrorActionPreference = "Stop"
[Reflection.Assembly]::LoadFrom((Join-Path $CodeWalker "CodeWalker.Core.dll")) | Out-Null
$paths = $ExecutionContext.SessionState.Path
$Xml = $paths.GetUnresolvedProviderPathFromPSPath($Xml)
$Out = $paths.GetUnresolvedProviderPathFromPSPath($Out)
[IO.Directory]::CreateDirectory((Split-Path $Out)) | Out-Null

$doc = New-Object Xml.XmlDocument
$doc.Load($Xml)
$bytes = [CodeWalker.GameFiles.XmlMeta]::GetYcdData($doc)
[IO.File]::WriteAllBytes($Out,$bytes)

$entry = [CodeWalker.GameFiles.RpfFile]::CreateResourceFileEntry([ref]$bytes,0)
$ycd = New-Object CodeWalker.GameFiles.YcdFile
$ycd.Load([CodeWalker.GameFiles.ResourceBuilder]::Decompress($bytes),$entry)
"clips: $($ycd.ClipMap.Count) anims: $($ycd.AnimMap.Count)"
foreach ($c in $ycd.ClipMap.Values) { "clip $($c.Hash) start $($c.Clip.StartTime) end $($c.Clip.EndTime)" }
foreach ($a in $ycd.AnimMap.Values) { "anim hash $($a.Hash) frames $($a.Animation.Frames) dur $($a.Animation.Duration) bones $($a.Animation.BoneIds.data_items.Count)" }
