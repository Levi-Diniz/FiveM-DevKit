# Extract one animation dictionary of the game as <Name>.ycd.xml and list its clips (Windows PowerShell 5.1).
# A clip may play several animations: graft.py --anim expects the hash of the one printed with "torso True".
# Example: extract_ycd.ps1 -CodeWalker X:\CodeWalker -GtaPath X:\GTAV -Name "anim@heists@box_carry@" -Out vanilla
param(
	[Parameter(Mandatory)][string]$CodeWalker,
	[Parameter(Mandatory)][string]$GtaPath,
	[Parameter(Mandatory)][string]$Name,
	[Parameter(Mandatory)][string]$Out
)
$ErrorActionPreference = "Stop"
[Reflection.Assembly]::LoadFrom((Join-Path $CodeWalker "CodeWalker.Core.dll")) | Out-Null
$Out = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($Out)
[IO.Directory]::CreateDirectory($Out) | Out-Null
[CodeWalker.GameFiles.GTA5Keys]::LoadFromPath($GtaPath,$null)
$manager = New-Object CodeWalker.GameFiles.RpfManager
$manager.Init($GtaPath,[Action[string]]{ param($s) },[Action[string]]{ param($s) },$false,$false)
foreach ($rpf in $manager.AllRpfs) {
	foreach ($entry in $rpf.AllEntries) {
		if ($entry.Name -ne "$Name.ycd") { continue }
		$ycd = New-Object CodeWalker.GameFiles.YcdFile
		$ycd.Load($rpf.ExtractFile($entry),$entry)
		$fileName = ""
		$xml = [CodeWalker.GameFiles.MetaXml]::GetXml($ycd,[ref]$fileName)
		[IO.File]::WriteAllText((Join-Path $Out "$Name.ycd.xml"),$xml)
		"ok $($entry.Path)"
		$doc = [xml]$xml
		foreach ($clip in $doc.SelectNodes("/ClipDictionary/Clips/Item")) {
			"clip $($clip.Hash)"
			foreach ($hash in $clip.SelectNodes(".//AnimationHash")) {
				$anim = $doc.SelectSingleNode("/ClipDictionary/Animations/Item[Hash='$($hash.InnerText)']")
				$spine = $anim.SelectNodes("BoneIds/Item[BoneId/@value='24818' and Track/@value='1']").Count -gt 0
				"  anim $($hash.InnerText) frames $($anim.FrameCount.value) torso $spine"
			}
		}
		exit 0
	}
}
"not found: $Name"
exit 1
