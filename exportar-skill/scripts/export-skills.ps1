<#
  exportar-skill / export-skills.ps1
  Exporta (copia ou espelha) as skills PESSOAIS desta maquina para a pasta Master da
  rede. Cada skill e uma subpasta que contem SKILL.md.

  Quando -Source nao e informado, o script consolida as origens locais automaticas:
  Claude Code (~/.claude/skills), Antigravity (~/.gemini/config/skills) e OpenClaude
  (~/.openclaude/skills, se ~/.openclaude existir). Se uma skill existir em mais de
  uma com conteudo diferente, prevalece a modificada mais recentemente; ao exportar,
  as outras origens automaticas desta maquina sao alinhadas com a versao exportada.

  O Codex (~/.agents/skills) NAO entra na origem automatica nem no alinhamento: ele
  guarda versoes adaptadas. Para exportar de la, passe -Source explicitamente.
  Pastas __pycache__ sao ignoradas na comparacao e na copia.

  Uso:
    -List                    Lista as skills da(s) origem(ns) em JSON e sai.
    -Diff                    Compara origem x destino e classifica cada skill em
                             NOVA / ATUALIZADA / IGUAL (JSON). Nao copia nada.
    -Skills nome1,nome2      Skills a exportar. 'all' = todas.
                             Omitir ou 'pendentes' = so as NOVAS + ATUALIZADAS.
    -Source  <caminho>       Origem explicita. Default: auto (Claude + Antigravity + OpenClaude).
    -Destination <caminho>   Destino. Default: Master da rede (ou T:\Skills do Claude).
    -Additive                Atualiza sem apagar (/E). Default = espelho exato (/MIR).
#>
[CmdletBinding()]
param(
    [switch]$List,
    [switch]$Diff,
    [string[]]$Skills,
    [string]$Source = '',
    [string]$Destination = '',
    [switch]$Additive
)

$ErrorActionPreference = 'Stop'

$ClaudeRoot = Join-Path $env:USERPROFILE '.claude\skills'
$AgyRoot    = Join-Path $env:USERPROFILE '.gemini\config\skills'
$OclRoot    = Join-Path $env:USERPROFILE '.openclaude\skills'
$LocalRoots = @($ClaudeRoot, $AgyRoot)
if (Test-Path -LiteralPath (Join-Path $env:USERPROFILE '.openclaude')) { $LocalRoots += $OclRoot }

if ([string]::IsNullOrEmpty($Destination)) {
    if (Test-Path -LiteralPath '\\truenas.local\Tools\Skills do Claude') {
        $Destination = '\\truenas.local\Tools\Skills do Claude'
    } elseif (Test-Path -LiteralPath 'T:\Skills do Claude') {
        $Destination = 'T:\Skills do Claude'
    } else {
        $Destination = '\\truenas.local\Tools\Skills do Claude'
    }
}

function Get-SkillFolders {
    param([string]$Root)
    if ([string]::IsNullOrEmpty($Root) -or -not (Test-Path -LiteralPath $Root)) { return @() }
    Get-ChildItem -LiteralPath $Root -Directory -Force -ErrorAction SilentlyContinue | Where-Object {
        Test-Path -LiteralPath (Join-Path $_.FullName 'SKILL.md')
    } | Sort-Object Name
}

function Get-SkillFingerprint {
    param([string]$Path)
    $len = $Path.Length
    $parts = Get-ChildItem -LiteralPath $Path -Recurse -File -Force |
        Where-Object { $_.FullName -notlike '*\__pycache__\*' } |
        ForEach-Object { $_.FullName.Substring($len).ToLowerInvariant() + '|' + (Get-FileHash -LiteralPath $_.FullName -Algorithm SHA256).Hash } |
        Sort-Object
    return ($parts -join "`n")
}

function Get-SkillStats {
    param([string]$Path)
    $files = @(Get-ChildItem -LiteralPath $Path -Recurse -File -Force -ErrorAction SilentlyContinue)
    $sum = ($files | Measure-Object -Property Length -Sum).Sum
    if (-not $sum) { $sum = 0 }
    $latest = ($files | Sort-Object LastWriteTime -Descending | Select-Object -First 1).LastWriteTime
    if (-not $latest) { $latest = (Get-Item -LiteralPath $Path).LastWriteTime }
    return [pscustomobject]@{ count = $files.Count; kb = [math]::Round($sum / 1KB, 1); latest = $latest }
}

function Get-UnifiedSourceSkills {
    if (-not [string]::IsNullOrEmpty($Source)) {
        return @(Get-SkillFolders -Root $Source)
    }
    $map = @{}
    foreach ($root in $LocalRoots) {
        foreach ($d in @(Get-SkillFolders -Root $root)) {
            if (-not $map.ContainsKey($d.Name)) { $map[$d.Name] = $d; continue }
            $existing = $map[$d.Name]
            if ((Get-SkillFingerprint -Path $existing.FullName) -ne (Get-SkillFingerprint -Path $d.FullName)) {
                if ((Get-SkillStats -Path $d.FullName).latest -gt (Get-SkillStats -Path $existing.FullName).latest) {
                    $map[$d.Name] = $d
                }
            }
        }
    }
    return @($map.Values | Sort-Object Name)
}

$sourceLabel = if (-not [string]::IsNullOrEmpty($Source)) { $Source } else { $LocalRoots -join ' + ' }

# ---------- MODO LISTAGEM ----------
if ($List) {
    $items = @()
    foreach ($d in (Get-UnifiedSourceSkills)) {
        $st = Get-SkillStats -Path $d.FullName
        $items += [pscustomobject]@{
            name     = $d.Name
            source   = $d.FullName
            files    = $st.count
            sizeKB   = $st.kb
            modified = $st.latest.ToString('yyyy-MM-dd HH:mm')
        }
    }
    ConvertTo-Json -InputObject @($items) -Depth 3
    exit 0
}

# ---------- MODO DIFF ----------
if ($Diff) {
    if (-not [string]::IsNullOrEmpty($Source) -and -not (Test-Path -LiteralPath $Source)) {
        ConvertTo-Json -InputObject @{ erro = "origem nao encontrada: $Source" } -Depth 3
        exit 1
    }
    if ([string]::IsNullOrEmpty($Source) -and -not ($LocalRoots | Where-Object { Test-Path -LiteralPath $_ })) {
        ConvertTo-Json -InputObject @{ erro = "nenhuma pasta de origem encontrada ($($LocalRoots -join ' / '))" } -Depth 3
        exit 1
    }
    $destOk = Test-Path -LiteralPath $Destination
    $items = @()
    $srcSkills = @(Get-UnifiedSourceSkills)
    foreach ($d in $srcSkills) {
        $dst = Join-Path $Destination $d.Name
        if (-not $destOk -or -not (Test-Path -LiteralPath $dst)) {
            $status = 'NOVA'
        } elseif ((Get-SkillFingerprint -Path $d.FullName) -ne (Get-SkillFingerprint -Path $dst)) {
            $status = 'ATUALIZADA'
        } else {
            $status = 'IGUAL'
        }
        $st = Get-SkillStats -Path $d.FullName
        $items += [pscustomobject]@{
            name     = $d.Name
            status   = $status
            files    = $st.count
            sizeKB   = $st.kb
            modified = $st.latest.ToString('yyyy-MM-dd HH:mm')
        }
    }
    $soNoDestino = @()
    if ($destOk) {
        $origNames = @($srcSkills | Select-Object -ExpandProperty Name)
        $soNoDestino = @((Get-SkillFolders -Root $Destination).Name | Where-Object { $origNames -notcontains $_ })
    }
    ConvertTo-Json -Depth 4 -InputObject ([pscustomobject]@{
        origem      = $sourceLabel
        destino     = $Destination
        destinoOk   = $destOk
        novas       = @($items | Where-Object { $_.status -eq 'NOVA' }).Count
        atualizadas = @($items | Where-Object { $_.status -eq 'ATUALIZADA' }).Count
        iguais      = @($items | Where-Object { $_.status -eq 'IGUAL' }).Count
        soNoDestino = @($soNoDestino)
        skills      = @($items)
    })
    exit 0
}

# ---------- MODO EXPORTACAO ----------
if (-not [string]::IsNullOrEmpty($Source) -and -not (Test-Path -LiteralPath $Source)) {
    Write-Host "ERRO: pasta de origem nao encontrada: $Source"
    exit 1
}

$available = @(Get-UnifiedSourceSkills)
if ($available.Count -eq 0) {
    Write-Host "Nenhuma skill (subpasta com SKILL.md) encontrada na origem: $sourceLabel"
    exit 0
}

$wantAll       = ($Skills -contains 'all') -or ($Skills -contains '*')
$wantPendentes = (-not $Skills) -or ($Skills -contains 'pendentes')
if ($wantAll) {
    $selected = $available
} elseif ($wantPendentes) {
    $selected = @()
    foreach ($d in $available) {
        $dst = Join-Path $Destination $d.Name
        if (-not (Test-Path -LiteralPath $dst)) { $selected += $d }
        elseif ((Get-SkillFingerprint -Path $d.FullName) -ne (Get-SkillFingerprint -Path $dst)) { $selected += $d }
    }
} else {
    $selected = @()
    foreach ($name in $Skills) {
        $hit = $available | Where-Object { $_.Name -ieq $name }
        if ($hit) { $selected += $hit }
        else { Write-Host "[AVISO] skill nao encontrada na origem, ignorada: $name" }
    }
}
$selected = @($selected)
if ($selected.Count -eq 0) {
    Write-Host "Nada a exportar: o destino ja esta em dia."
    exit 0
}

if (-not (Test-Path -LiteralPath $Destination)) {
    New-Item -ItemType Directory -Force -Path $Destination | Out-Null
}
$destRoot = (Resolve-Path -LiteralPath $Destination).ProviderPath

if (-not [string]::IsNullOrEmpty($Source)) {
    $srcRoot = (Resolve-Path -LiteralPath $Source).ProviderPath
    if ($srcRoot.TrimEnd('\') -ieq $destRoot.TrimEnd('\')) {
        Write-Host "ERRO: origem e destino sao a mesma pasta ($destRoot)."
        Write-Host "Rode com outro -Destination - a ideia e TIRAR as skills locais e leva-las ao Master, nao espelhar sobre elas."
        exit 1
    }
}

if ($Additive) { $mode = 'atualizar (sem apagar)' } else { $mode = 'espelho exato (/MIR, apaga obsoletos no destino)' }
Write-Host "============================================================"
Write-Host "  Exportar Skills (pastas locais -> Master)"
Write-Host "============================================================"
Write-Host "  Origem : $sourceLabel"
Write-Host "  Destino: $destRoot"
Write-Host "  Modo   : $mode"
Write-Host "  Skills : $($selected.Count)"
Write-Host "============================================================"

$ok = 0
$fail = 0
foreach ($skill in $selected) {
    $name = $skill.Name
    $src  = $skill.FullName
    $dst  = Join-Path $destRoot $name
    if (Test-Path -LiteralPath $dst) { $tag = 'ATUAL' } else { $tag = 'NOVA ' }

    $roboArgs = @($src, $dst)
    if ($Additive) { $roboArgs += '/E' } else { $roboArgs += '/MIR' }
    $roboArgs += @('/XD','__pycache__','/NFL','/NDL','/NJH','/NJS','/NP','/R:2','/W:2')

    robocopy.exe @roboArgs | Out-Null
    $rc = $LASTEXITCODE
    if ($rc -lt 8) {
        # Em modo unificado (sem -Source), mantem as origens automaticas desta maquina alinhadas (Codex fica de fora)
        if ([string]::IsNullOrEmpty($Source)) {
            foreach ($localRoot in $LocalRoots) {
                $localDst = Join-Path $localRoot $name
                if ($localDst.TrimEnd('\') -ine $src.TrimEnd('\')) {
                    if (-not (Test-Path -LiteralPath $localRoot)) { New-Item -ItemType Directory -Force -Path $localRoot | Out-Null }
                    robocopy.exe $src $localDst /MIR /XD __pycache__ /NFL /NDL /NJH /NJS /NP /R:1 /W:1 | Out-Null
                }
            }
        }
        Write-Host "  [$tag] $name  -> OK"
        $ok++
    } else {
        Write-Host "  [$tag] $name  -> ERRO (robocopy codigo $rc)"
        $fail++
    }
}

Write-Host "============================================================"
Write-Host "Concluido: $ok exportada(s), $fail com erro."
Write-Host "============================================================"
if ($fail -gt 0) { exit 1 } else { exit 0 }
