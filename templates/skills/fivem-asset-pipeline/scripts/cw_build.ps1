# XML -> binary for an addon ped component, assembling a FiveM stream folder, then load-back checks.
# -Meta: folder from gen_clothing_meta.py  -Textures: folder with the .dds  -Ydd: exported drawable  -Out: stream folder
param(
	[Parameter(Mandatory)][string]$CodeWalker,
	[Parameter(Mandatory)][string]$Meta,
	[Parameter(Mandatory)][string]$Textures,
	[Parameter(Mandatory)][string]$Ydd,
	[Parameter(Mandatory)][string]$Out
)
$ErrorActionPreference = "Stop"
[Reflection.Assembly]::LoadFrom((Join-Path $CodeWalker "CodeWalker.Core.dll")) | Out-Null
New-Item -ItemType Directory -Force $Out | Out-Null
$Out = (Resolve-Path $Out).Path
$Textures = (Resolve-Path $Textures).Path
$ymtXml = Get-ChildItem $Meta -Filter *.ymt.xml | Select-Object -First 1
$full = $ymtXml.Name -replace '\.ymt\.xml$',''

$doc = New-Object Xml.XmlDocument
$doc.Load($ymtXml.FullName)
$ymt = [CodeWalker.GameFiles.XmlMeta]::GetRSCData($doc)
[IO.File]::WriteAllBytes((Join-Path $Out "$full.ymt"),$ymt)

foreach ($file in Get-ChildItem $Meta -Filter *.ytd.xml) {
	$doc = New-Object Xml.XmlDocument
	$doc.Load($file.FullName)
	$bytes = [CodeWalker.GameFiles.XmlMeta]::GetYtdData($doc,$Textures)
	$name = $file.Name -replace '\.ytd\.xml$',''
	[IO.File]::WriteAllBytes((Join-Path $Out "$full^$name.ytd"),$bytes)
	$ytd = New-Object CodeWalker.GameFiles.YtdFile
	$ytd.Load($bytes)
	foreach ($t in $ytd.TextureDict.Textures.data_items) { "ytd $($t.Name) $($t.Width)x$($t.Height) mips $($t.Levels) $($t.Format)" }
}

$drawableName = (Get-ChildItem $Meta -Filter *_diff_*.ytd.xml | Select-Object -First 1).Name -replace '_diff_.*$',''
Copy-Item $Ydd (Join-Path $Out "$full^${drawableName}_000_u.ydd") -Force

$copy = [byte[]]$ymt.Clone()
$entry = [CodeWalker.GameFiles.RpfFile]::CreateResourceFileEntry([ref]$copy,0)
$check = New-Object CodeWalker.GameFiles.YmtFile
$check.Load([CodeWalker.GameFiles.ResourceBuilder]::Decompress($copy),$entry)
$fileName = ""
[CodeWalker.GameFiles.MetaXml]::GetXml($check,[ref]$fileName)
"(dlcName returning as hash_XXXXXXXX is expected)"
