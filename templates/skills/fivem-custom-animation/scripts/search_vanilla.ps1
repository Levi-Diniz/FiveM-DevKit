# List the game's animation dictionaries whose file name matches a regex (Windows PowerShell 5.1). Scans every RPF: takes a while.
# Example: search_vanilla.ps1 -CodeWalker X:\CodeWalker -GtaPath X:\GTAV -Pattern "crawl|injur|writhe|wounded"
param(
	[Parameter(Mandatory)][string]$CodeWalker,
	[Parameter(Mandatory)][string]$GtaPath,
	[Parameter(Mandatory)][string]$Pattern
)
$ErrorActionPreference = "Stop"
[Reflection.Assembly]::LoadFrom((Join-Path $CodeWalker "CodeWalker.Core.dll")) | Out-Null
[CodeWalker.GameFiles.GTA5Keys]::LoadFromPath($GtaPath,$null)
$manager = New-Object CodeWalker.GameFiles.RpfManager
$manager.Init($GtaPath,[Action[string]]{ param($s) },[Action[string]]{ param($s) },$false,$false)
$seen = @{}
foreach ($rpf in $manager.AllRpfs) {
	foreach ($entry in $rpf.AllEntries) {
		if ($entry.Name -like "*.ycd" -and $entry.Name -match $Pattern -and -not $seen.ContainsKey($entry.Name)) {
			$seen[$entry.Name] = 1
			"$($entry.Name) | $($entry.Path)"
		}
	}
}
"found: $($seen.Count)"
