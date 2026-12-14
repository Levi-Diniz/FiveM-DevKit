# Extract game files through CodeWalker.Core with a valid RSC7 header (Windows PowerShell 5.1).
# -Keys are wildcards over RPF paths. -Xml also writes <name>.xml for ymt/meta.
# Example: cw_extract.ps1 -GtaPath X:\GTAV -CodeWalker X:\CodeWalker -Out gta -Keys '*streamedpeds_mp.rpf\mp_m_freemode_01\jbib_000_u.ydd'
param(
	[Parameter(Mandatory)][string]$GtaPath,
	[Parameter(Mandatory)][string]$CodeWalker,
	[Parameter(Mandatory)][string]$Out,
	[Parameter(Mandatory)][string[]]$Keys,
	[switch]$Xml,
	[switch]$ListOnly
)
[Reflection.Assembly]::LoadFrom((Join-Path $CodeWalker "CodeWalker.Core.dll")) | Out-Null
[CodeWalker.GameFiles.GTA5Keys]::LoadFromPath($GtaPath,$null)
$rpf = New-Object CodeWalker.GameFiles.RpfManager
$rpf.Init($GtaPath,[Action[string]]{ param($s) },[Action[string]]{ param($e) },$false,$false)
New-Item -ItemType Directory -Force $Out | Out-Null
$full = (Resolve-Path $Out).Path
foreach ($pattern in $Keys) {
	foreach ($key in ($rpf.EntryDict.Keys | Where-Object { $_ -like $pattern })) {
		if ($ListOnly) { $key; continue }
		$entry = $rpf.EntryDict[$key]
		$data = $entry.File.ExtractFile($entry)
		$bytes = $data
		if ($entry -is [CodeWalker.GameFiles.RpfResourceFileEntry]) {
			$bytes = [CodeWalker.GameFiles.ResourceBuilder]::AddResourceHeader($entry,[CodeWalker.GameFiles.ResourceBuilder]::Compress($data))
		}
		[IO.File]::WriteAllBytes((Join-Path $full $entry.Name),$bytes)
		if ($Xml) {
			$name = ""
			[IO.File]::WriteAllText((Join-Path $full ($entry.Name + ".xml")),[CodeWalker.GameFiles.MetaXml]::GetXml($entry,$data,[ref]$name,""))
		}
		"OK " + $entry.Name
	}
}
