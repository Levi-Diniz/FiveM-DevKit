# Binary .ycd -> .ycd.xml through CodeWalker.Core, to compare with the source using verify_crawl.py (Windows PowerShell 5.1).
# Example: roundtrip.ps1 -CodeWalker X:\CodeWalker -File export\my_anim_v1.ycd -Out export\roundtrip\my_anim_v1.ycd.xml
param(
	[Parameter(Mandatory)][string]$CodeWalker,
	[Parameter(Mandatory)][string]$File,
	[Parameter(Mandatory)][string]$Out
)
$ErrorActionPreference = "Stop"
[Reflection.Assembly]::LoadFrom((Join-Path $CodeWalker "CodeWalker.Core.dll")) | Out-Null
$paths = $ExecutionContext.SessionState.Path
$File = $paths.GetUnresolvedProviderPathFromPSPath($File)
$Out = $paths.GetUnresolvedProviderPathFromPSPath($Out)
[IO.Directory]::CreateDirectory((Split-Path $Out)) | Out-Null

$bytes = [IO.File]::ReadAllBytes($File)
$entry = [CodeWalker.GameFiles.RpfFile]::CreateResourceFileEntry([ref]$bytes,0)
$ycd = New-Object CodeWalker.GameFiles.YcdFile
$ycd.Load([CodeWalker.GameFiles.ResourceBuilder]::Decompress($bytes),$entry)
$name = ""
$xml = [CodeWalker.GameFiles.MetaXml]::GetXml($ycd,[ref]$name)
[IO.File]::WriteAllText($Out,$xml)
"xml chars: $($xml.Length)"
