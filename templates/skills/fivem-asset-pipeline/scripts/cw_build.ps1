# XML -> binary for an addon ped component, assembling a FiveM stream folder, then load-back checks.
# Prints file sizes; warns above 1.5 MB of texture data per variant (diffuse + normal + spec DDS)
# and above 16 MiB in memory per file (FiveM convention).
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

$drawableFile = Get-Item -LiteralPath (Join-Path $Out "$full^${drawableName}_000_u.ydd")
$dictionaries = Get-ChildItem $Out -Filter "$full^${drawableName}_diff_000_*.ytd"
foreach ($file in @($drawableFile) + @($dictionaries)) {
	$data = [IO.File]::ReadAllBytes($file.FullName)
	$resource = [CodeWalker.GameFiles.RpfFile]::CreateResourceFileEntry([ref]$data,0)
	$memory = [long]$resource.SystemSize + [long]$resource.GraphicsSize
	"size {0}  disk {1:N2} MB  memory {2:N2} MiB" -f $file.Name, ($file.Length / 1e6), ($memory / 1MB)
	if ($memory -gt 16MB) { Write-Warning "$($file.Name) is above 16 MiB in memory" }
}
# DDS data (file minus its 128-byte header) is what the texture really weighs; the compressed size on disk hides it
$shared = 0
foreach ($map in "normal", "spec") { $shared += (Get-Item (Join-Path $Textures "${drawableName}_${map}_000.dds")).Length - 128 }
foreach ($file in Get-ChildItem $Textures -Filter "${drawableName}_diff_000_*.dds") {
	$total = ($file.Length - 128 + $shared) / 1e6
	"variant {0}  textures {1:N2} MB" -f $file.BaseName, $total
	if ($total -gt 1.5) { Write-Warning "$($file.BaseName): textures above the 1.5 MB per variant budget" }
}

$copy = [byte[]]$ymt.Clone()
$entry = [CodeWalker.GameFiles.RpfFile]::CreateResourceFileEntry([ref]$copy,0)
$check = New-Object CodeWalker.GameFiles.YmtFile
$check.Load([CodeWalker.GameFiles.ResourceBuilder]::Decompress($copy),$entry)
$fileName = ""
[CodeWalker.GameFiles.MetaXml]::GetXml($check,[ref]$fileName)
"(dlcName returning as hash_XXXXXXXX is expected)"
