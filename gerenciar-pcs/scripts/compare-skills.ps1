<#
.SYNOPSIS
  Compara as skills de uma copia da Master com as pastas de skills desta maquina. Nao altera nada.
  Roda na maquina remota, chamado pelo deploy-skills.ps1.
#>
param([Parameter(Mandatory)][string]$Master)

$ProgressPreference = 'SilentlyContinue'

function Get-SkillFingerprint([string]$Dir) {
    if (-not (Test-Path -LiteralPath $Dir)) { return $null }
    $entries = Get-ChildItem -LiteralPath $Dir -Recurse -File |
        Where-Object { $_.FullName -notmatch '\\__pycache__\\' } |
        ForEach-Object { $_.FullName.Substring($Dir.Length).ToLower() + ':' + (Get-FileHash -LiteralPath $_.FullName -Algorithm MD5).Hash }
    return (($entries | Sort-Object) -join '|')
}

# Mesmos destinos do sync-skills.ps1.
$targets = @(
    @{ Name = 'Claude Code'; Path = '.claude\skills';        Requires = '.claude' },
    @{ Name = 'Antigravity'; Path = '.gemini\config\skills'; Requires = '.gemini\config' },
    @{ Name = 'Codex';       Path = '.agents\skills';        Requires = '.codex' },
    @{ Name = 'OpenClaude';  Path = '.openclaude\skills';    Requires = '.openclaude' }
)

$masterSkills = Get-ChildItem -LiteralPath $Master -Directory | Where-Object { $_.Name -notin 'backup', '_docs', '.git' }
$masterPrints = @{}
foreach ($skill in $masterSkills) { $masterPrints[$skill.Name] = Get-SkillFingerprint $skill.FullName }

foreach ($target in $targets) {
    if (-not (Test-Path (Join-Path $env:USERPROFILE $target.Requires))) { "[$($target.Name)] app ausente - sync pula"; continue }
    $dest = Join-Path $env:USERPROFILE $target.Path
    $new = @(); $changed = @(); $same = 0
    foreach ($skill in $masterSkills) {
        $local = Get-SkillFingerprint (Join-Path $dest $skill.Name)
        if ($null -eq $local) { $new += $skill.Name }
        elseif ($local -ne $masterPrints[$skill.Name]) { $changed += $skill.Name }
        else { $same++ }
    }
    $localOnly = @(Get-ChildItem -LiteralPath $dest -Directory -Name -ErrorAction SilentlyContinue | Where-Object { $masterPrints.Keys -notcontains $_ }).Count
    "[$($target.Name)] novas=$($new.Count) diferentes=$($changed.Count) iguais=$same so-locais=$localOnly"
    if ($new)     { "   NOVAS: " + ($new -join ', ') }
    if ($changed) { "   DIFERENTES: " + ($changed -join ', ') }
}
