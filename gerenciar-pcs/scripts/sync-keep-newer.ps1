<#
.SYNOPSIS
  Roda o sync-skills.ps1 da copia local da Master, preservando as skills desta maquina
  que tem arquivo mais recente que a versao da Master. Roda na maquina remota.

.DESCRIPTION
  Le master-mtimes.json (data do arquivo mais novo de cada skill na Master, gerado na
  origem porque o scp nao preserva datas). Guarda cada par destino+skill mais recente,
  roda o sync e devolve os guardados por cima.
#>
param([string]$MasterCopy = (Join-Path $env:USERPROFILE 'skills-master'))

$ProgressPreference = 'SilentlyContinue'
$ToleranceSeconds = 2
$Destinations = '.claude\skills', '.gemini\config\skills', '.agents\skills', '.openclaude\skills'
$KeepRoot = Join-Path $env:USERPROFILE 'skills-keep'

function Get-NewestWrite([string]$Dir) {
    (Get-ChildItem -LiteralPath $Dir -Recurse -File | Where-Object { $_.FullName -notmatch '\\__pycache__\\' } |
        Measure-Object LastWriteTimeUtc -Maximum).Maximum
}

$masterTimes = Get-Content (Join-Path $MasterCopy 'master-mtimes.json') -Raw | ConvertFrom-Json
if (Test-Path $KeepRoot) { Remove-Item $KeepRoot -Recurse -Force }

$kept = @()
foreach ($dest in $Destinations) {
    foreach ($entry in $masterTimes.PSObject.Properties) {
        $dir = Join-Path (Join-Path $env:USERPROFILE $dest) $entry.Name
        if (-not (Test-Path -LiteralPath $dir)) { continue }
        $masterTime = [datetime]::Parse($entry.Value).ToUniversalTime()
        if ((Get-NewestWrite $dir) -le $masterTime.AddSeconds($ToleranceSeconds)) { continue }
        $backup = Join-Path (Join-Path $KeepRoot ($dest -replace '[\\.]', '_')) $entry.Name
        $null = & robocopy $dir $backup /MIR /NJH /NJS /NDL /NFL /NP /R:1 /W:1
        $kept += [pscustomobject]@{ Dir = $dir; Backup = $backup; Label = "$dest\$($entry.Name)" }
    }
}
"Preservando $($kept.Count) skills mais recentes que a Master."

& (Join-Path $MasterCopy 'sync-skills.ps1')

foreach ($item in $kept) {
    $null = & robocopy $item.Backup $item.Dir /MIR /NJH /NJS /NDL /NFL /NP /R:1 /W:1
    "preservada: $($item.Label)"
}
Remove-Item $KeepRoot -Recurse -Force
