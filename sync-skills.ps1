#Requires -Version 5.1
<#
.SYNOPSIS
    sync-skills.ps1 - Gerenciador oficial de estado da suite de skills
    (Claude Code + Antigravity + Codex + OpenClaude + app Desktop).

.DESCRIPTION
    Fonte da verdade (Master): a pasta onde este script reside (T:\Skills do Claude).
    Faz PUSH unidirecional (espelho exato) de cada skill do Master para 5 destinos:
        CLI         : %USERPROFILE%\.claude\skills
        Antigravity : %USERPROFILE%\.gemini\config\skills  (funciona com Gemini e Claude no Antigravity)
        Codex       : %USERPROFILE%\.agents\skills         (so se existir %USERPROFILE%\.codex)
        OpenClaude  : %USERPROFILE%\.openclaude\skills     (so se existir %USERPROFILE%\.openclaude)
        Desktop     : %APPDATA%\Claude\local-agent-mode-sessions\skills-plugin\<sessao>\<guid>\skills
                      (auto-detectado: escolhe a pasta de sessao que mais casa com o Master)

    Codex: as skills em .agents\skills podem ter sido adaptadas pelo proprio Codex. Por isso
    uma skill que JA existe la so e sobrescrita quando o Master traz agents\openai.yaml
    (marca de skill multiplataforma). Sem a marca, a copia do Codex e preservada. Skill que
    ainda nao existe no Codex e copiada normalmente. Use -ForceCodex para espelhar tudo.

    Skills que sairam do Master sao removidas de todos os destinos, Codex inclusive. Vale
    para as que constavam no manifest da ultima execucao e para os nomes listados em
    skills-removidas.txt (renomeadas ou aposentadas; cobre maquinas que nunca rodaram o
    sync com o nome antigo no manifest).

    Antes de copiar, roda validar-skills.ps1 e aborta se ele apontar erro de estrutura.

    Tambem instala/atualiza os 3 presets de subagentes da skill executar-projeto (leve, medio, alto):
        Claude CLI  : %USERPROFILE%\.claude\agents\{leve,medio,alto}.agent.md
        Antigravity : %USERPROFILE%\.gemini\config\agents\{leve,medio,alto}.md
        OpenClaude  : %USERPROFILE%\.openclaude\agents\{leve,medio,alto}.agent.md
        Codex       : %USERPROFILE%\.codex\agents\{leve,medio,alto}.agent.toml

    Texto em ASCII puro de proposito (evita problemas de encoding ao rodar no PowerShell).

.PARAMETER DesktopSkillsPath
    Forca o caminho da pasta de skills do desktop (pula o auto-detect).

.PARAMETER ForceDesktopCopy
    Copia para o Desktop tambem as skills que estao fora do manifest.json do app.

.PARAMETER ForceCodex
    Espelha no Codex tambem as skills sem agents\openai.yaml (sobrescreve adaptacoes do Codex).

.PARAMETER SkipValidation
    Nao roda o validar-skills.ps1 antes do sync.

.PARAMETER SkipMatt
    Nao roda o atualizar-matt-skills.ps1 (plugin, copia e traducao das skills do Matt Pocock).

.PARAMETER WhatIf
    Simula: nao copia e nao apaga; so mostra o que faria.
#>
[CmdletBinding()]
param(
    [string]$DesktopSkillsPath = '',
    [switch]$ForceDesktopCopy,
    [switch]$ForceCodex,
    [switch]$SkipValidation,
    [switch]$SkipMatt,
    [switch]$WhatIf
)

Set-StrictMode -Version Latest

function Write-Head([string]$t) {
    Write-Output ''
    Write-Output ('=' * 74)
    Write-Output "  $t"
    Write-Output ('=' * 74)
}
function Write-Ok  ([string]$t) { Write-Output "  [ OK ]  $t" }
function Write-Bad ([string]$t) { Write-Output "  [FALHA] $t" }
function Write-Warn([string]$t) { Write-Output "  [AVISO] $t" }
function Write-Dim ([string]$t) { Write-Output "  $t" }

$Master        = $PSScriptRoot
if ([string]::IsNullOrEmpty($Master)) { $Master = Split-Path -Parent $MyInvocation.MyCommand.Definition }
$CliPath       = Join-Path $env:USERPROFILE '.claude\skills'
$AgyPath       = Join-Path $env:USERPROFILE '.gemini\config\skills'
$CliAgentsPath = Join-Path $env:USERPROFILE '.claude\agents'
$AgyAgentsPath = Join-Path $env:USERPROFILE '.gemini\config\agents'
$CdxHome       = Join-Path $env:USERPROFILE '.codex'
$CdxPath       = Join-Path $env:USERPROFILE '.agents\skills'
$CdxAgentsPath = Join-Path $CdxHome 'agents'
$OclHome       = Join-Path $env:USERPROFILE '.openclaude'
$OclPath       = Join-Path $OclHome 'skills'
$OclAgentsPath = Join-Path $OclHome 'agents'
$HasCodex      = Test-Path -LiteralPath $CdxHome
$HasOpenClaude = Test-Path -LiteralPath $OclHome

function Copy-AgentPresets([string]$label, [string]$srcDir, [string]$filter, [string]$dstDir) {
    if (-not (Test-Path -LiteralPath $srcDir)) { Write-Warn "subagentes ${label}: origem ausente ($srcDir)"; return }
    if (-not $WhatIf -and -not (Test-Path -LiteralPath $dstDir)) {
        New-Item -ItemType Directory -Force -Path $dstDir | Out-Null
    }
    foreach ($f in @(Get-ChildItem -LiteralPath $srcDir -Filter $filter -File)) {
        $dst = Join-Path $dstDir $f.Name
        if ($WhatIf) { Write-Dim "(WhatIf) copiaria subagente $label $($f.Name) -> $dst" }
        else { Copy-Item -LiteralPath $f.FullName -Destination $dst -Force; Write-Ok "subagente ${label}: $($f.Name)" }
    }
}
$ManifestPath  = Join-Path $Master '.sync-skills.manifest.json'
$RetiredPath   = Join-Path $Master 'skills-removidas.txt'
$ValidatorPath = Join-Path $Master 'validar-skills.ps1'

function Get-SkillNames([string]$root) {
    if ([string]::IsNullOrEmpty($root) -or -not (Test-Path -LiteralPath $root)) { return @() }
    @(Get-ChildItem -LiteralPath $root -Directory -Force -ErrorAction SilentlyContinue |
        Where-Object { Test-Path -LiteralPath (Join-Path $_.FullName 'SKILL.md') } |
        Select-Object -ExpandProperty Name | Sort-Object)
}

function Resolve-DesktopSkills([string[]]$masterSkills) {
    if (-not [string]::IsNullOrEmpty($DesktopSkillsPath)) { return $DesktopSkillsPath }
    $base = Join-Path $env:APPDATA 'Claude\local-agent-mode-sessions\skills-plugin'
    if (-not (Test-Path -LiteralPath $base)) { return $null }
    $cands = @(Get-ChildItem -LiteralPath $base -Directory -Recurse -Force -ErrorAction SilentlyContinue |
        Where-Object { $_.Name -eq 'skills' })
    if ($cands.Count -eq 0) { return $null }
    $scored = foreach ($c in $cands) {
        $score = 0
        foreach ($m in $masterSkills) { if (Test-Path -LiteralPath (Join-Path $c.FullName $m)) { $score++ } }
        [pscustomobject]@{ Path = $c.FullName; Score = $score; Mtime = $c.LastWriteTime }
    }
    (@($scored) | Sort-Object -Property @{Expression = 'Score'; Descending = $true},
                                        @{Expression = 'Mtime'; Descending = $true} |
        Select-Object -First 1).Path
}

function Get-DesktopManifestNames([string]$skillsPath) {
    if ([string]::IsNullOrEmpty($skillsPath)) { return $null }
    $mf = Join-Path (Split-Path -Parent $skillsPath) 'manifest.json'
    if (-not (Test-Path -LiteralPath $mf)) { return $null }
    try {
        $j = Get-Content -LiteralPath $mf -Raw -ErrorAction Stop | ConvertFrom-Json
        return @($j.skills | Select-Object -ExpandProperty name)
    } catch { return $null }
}

function Invoke-MirrorSkill([string]$name, [string]$destRoot) {
    $src = Join-Path $Master $name
    $dst = Join-Path $destRoot $name
    if ($WhatIf) { Write-Dim "(WhatIf) espelharia '$name' -> $dst"; return $true }
    $null = & robocopy $src $dst /MIR /XD __pycache__ /NJH /NJS /NDL /NFL /NP /R:1 /W:1
    return ($LASTEXITCODE -lt 8)
}

function Remove-MirrorSkill([string]$name, [string]$destRoot) {
    $dst = Join-Path $destRoot $name
    if (-not (Test-Path -LiteralPath $dst)) { return $true }
    if ($WhatIf) { Write-Dim "(WhatIf) removeria '$name' em $dst"; return $true }
    Remove-Item -LiteralPath $dst -Recurse -Force -ErrorAction Stop
    return (-not (Test-Path -LiteralPath $dst))
}

try {
    Write-Head "SYNC SKILLS (Claude + Antigravity + Codex + OpenClaude)  |  Master: $Master"

    $masterSkills = Get-SkillNames $Master
    if ($masterSkills.Count -eq 0) { Write-Bad 'Nenhuma skill (subpasta com SKILL.md) no Master. Abortando.'; exit 1 }
    Write-Dim ("Skills no Master: {0}" -f $masterSkills.Count)
    Write-Dim ($masterSkills -join ', ')

    if ($SkipValidation) { Write-Warn 'Validacao pulada (-SkipValidation).' }
    elseif (-not (Test-Path -LiteralPath $ValidatorPath)) { Write-Warn 'validar-skills.ps1 ausente: sync segue sem validacao.' }
    else {
        Write-Head 'VALIDACAO  estrutura das skills do Master'
        & powershell -NoProfile -ExecutionPolicy Bypass -File $ValidatorPath -Root $Master
        if ($LASTEXITCODE -ne 0) { Write-Bad 'Corrija os erros acima ou use -SkipValidation. Nada foi copiado.'; exit 1 }
    }

    $prev = @()
    if (Test-Path -LiteralPath $ManifestPath) {
        try { $prev = @((Get-Content -LiteralPath $ManifestPath -Raw -ErrorAction Stop | ConvertFrom-Json).skills) }
        catch { $prev = @() }
    }
    $retired = @()
    if (Test-Path -LiteralPath $RetiredPath) {
        $retired = @(Get-Content -LiteralPath $RetiredPath | ForEach-Object { $_.Trim() } |
            Where-Object { $_ -and -not $_.StartsWith('#') })
    }
    $stale = @(@($prev) + $retired | Where-Object { $masterSkills -notcontains $_ } | Sort-Object -Unique)
    if ($stale.Count -gt 0) { Write-Warn ("Skills que sairam do Master e serao removidas dos destinos: {0}" -f ($stale -join ', ')) }

    $deskPath     = Resolve-DesktopSkills $masterSkills
    $deskManifest = Get-DesktopManifestNames $deskPath
    if ($null -ne $deskManifest) {
        $foraDoManifesto = @($masterSkills | Where-Object { $deskManifest -notcontains $_ })
        if ($foraDoManifesto.Count -gt 0) {
            Write-Warn ("Desktop: {0} de {1} skills do Master NAO constam no manifest.json do app." -f $foraDoManifesto.Count, $masterSkills.Count)
            Write-Dim  "Elas nao sao carregadas pelo app e sao apagadas na proxima reconciliacao."
            Write-Dim  "Use -ForceDesktopCopy para copiar assim mesmo (a copia nao sobrevive)."
        }
    }

    $targets = @(
        [pscustomobject]@{ Name = 'CLI';         Path = $CliPath;  AutoCreate = $true  },
        [pscustomobject]@{ Name = 'Antigravity'; Path = $AgyPath;  AutoCreate = $true  }
    )
    if ($HasCodex)      { $targets += [pscustomobject]@{ Name = 'Codex';      Path = $CdxPath; AutoCreate = $true } }
    else                { Write-Dim 'Codex nao instalado nesta maquina (sem .codex): destino ignorado.' }
    if ($HasOpenClaude) { $targets += [pscustomobject]@{ Name = 'OpenClaude'; Path = $OclPath; AutoCreate = $true } }
    else                { Write-Dim 'OpenClaude nao instalado nesta maquina (sem .openclaude): destino ignorado.' }
    $targets += [pscustomobject]@{ Name = 'Desktop'; Path = $deskPath; AutoCreate = $false }

    foreach ($t in $targets) {
        Write-Head "PUSH  Master -> $($t.Name)"
        if ([string]::IsNullOrEmpty($t.Path)) {
            Write-Bad "$($t.Name): caminho nao resolvido (pasta nao encontrada). Pulando este destino."
            continue
        }
        if (-not (Test-Path -LiteralPath $t.Path)) {
            if ($t.AutoCreate) {
                if (-not $WhatIf) { New-Item -ItemType Directory -Force -Path $t.Path -ErrorAction Stop | Out-Null }
                Write-Warn "$($t.Name) nao existia; criado: $($t.Path)"
            } else {
                Write-Bad "$($t.Name): pasta nao existe ($($t.Path)). Pulando."
                continue
            }
        }
        Write-Dim "Destino: $($t.Path)"

        foreach ($s in $masterSkills) {
            if ($t.Name -eq 'Desktop' -and $null -ne $deskManifest -and $deskManifest -notcontains $s) {
                if (-not $ForceDesktopCopy) { Write-Warn "pulada (fora do manifest do app): $s"; continue }
                Write-Warn "copiando fora do manifest (sera apagada pelo app): $s"
            }
            if ($t.Name -eq 'Codex' -and -not $ForceCodex -and
                (Test-Path -LiteralPath (Join-Path $t.Path "$s\SKILL.md")) -and
                -not (Test-Path -LiteralPath (Join-Path $Master "$s\agents\openai.yaml"))) {
                Write-Warn "preservada (adaptacao do Codex; Master sem agents\openai.yaml): $s"
                continue
            }
            if (Invoke-MirrorSkill $s $t.Path) { Write-Ok "espelhada: $s" }
            else { Write-Bad "falha ao espelhar: $s" }
        }
        foreach ($s in $stale) {
            if (-not (Test-Path -LiteralPath (Join-Path $t.Path $s))) { continue }
            if (Remove-MirrorSkill $s $t.Path) { Write-Warn "removida (saiu do Master): $s" }
            else { Write-Bad "falha ao remover: $s" }
        }
    }

    # Sincronizar subagentes (leve, medio, alto) para cada plataforma instalada
    Write-Head 'PUSH  Subagentes (leve, medio, alto) -> Claude CLI + Antigravity + OpenClaude + Codex'
    $claudeAgentsSrc = Join-Path $Master 'executar-projeto\assets\agentes'
    $agyAgentsSrc    = Join-Path $Master 'executar-projeto\assets\agentes\antigravity'
    $cdxAgentsSrc    = Join-Path $Master 'executar-projeto\assets\agentes\codex'
    Copy-AgentPresets 'Claude'      $claudeAgentsSrc '*.agent.md' $CliAgentsPath
    Copy-AgentPresets 'Antigravity' $agyAgentsSrc    '*.md'       $AgyAgentsPath
    if ($HasOpenClaude) { Copy-AgentPresets 'OpenClaude' $claudeAgentsSrc '*.agent.md'   $OclAgentsPath }
    if ($HasCodex)      { Copy-AgentPresets 'Codex'      $cdxAgentsSrc    '*.agent.toml' $CdxAgentsPath }

    if (-not $WhatIf) {
        $stamp = (Get-Date).ToString('yyyy-MM-dd HH:mm:ss')
        $json = [pscustomobject]@{ updated = $stamp; skills = $masterSkills } | ConvertTo-Json
        [IO.File]::WriteAllText($ManifestPath, $json, (New-Object System.Text.UTF8Encoding($false)))
    }

    # Skills do Matt Pocock: nao moram na Master. Plugin (Claude Code, Codex), copia
    # (Antigravity, OpenClaude) e traducao das descriptions ficam em atualizar-matt-skills.ps1.
    $MattPath = Join-Path $Master 'atualizar-matt-skills.ps1'
    if ($SkipMatt) { Write-Warn 'Skills do Matt Pocock puladas (-SkipMatt).' }
    elseif (-not (Test-Path -LiteralPath $MattPath)) { Write-Warn 'atualizar-matt-skills.ps1 ausente: skills do Matt nao conferidas.' }
    else {
        $mattArgs = @('-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', $MattPath)
        if ($WhatIf) { $mattArgs += '-WhatIf' }
        & powershell @mattArgs
        if ($LASTEXITCODE -ne 0) { Write-Warn 'atualizar-matt-skills.ps1 terminou com falha; veja as linhas acima.' }
    }

    # ------------------------- presence check --------------------------------
    Write-Head 'PRESENCE CHECK (verificacao fisica em cada diretorio)'
    $dirs = @(
        [pscustomobject]@{ Name = 'Master';   Path = $Master   },
        [pscustomobject]@{ Name = 'CLI';      Path = $CliPath  },
        [pscustomobject]@{ Name = 'Antigrav'; Path = $AgyPath  }
    )
    if ($HasCodex)      { $dirs += [pscustomobject]@{ Name = 'Codex';    Path = $CdxPath } }
    if ($HasOpenClaude) { $dirs += [pscustomobject]@{ Name = 'OpenCl';   Path = $OclPath } }
    $dirs += [pscustomobject]@{ Name = 'Desktop'; Path = $deskPath }
    $cab = ("  {0,-32}" -f 'skill')
    foreach ($d in $dirs) { $cab += ("{0,-10}" -f $d.Name) }
    Write-Output $cab
    Write-Output ('  ' + ('-' * (30 + 10 * $dirs.Count)))

    $allOk        = $true
    $volateis     = 0
    $ausentesDesk = 0
    foreach ($s in $masterSkills) {
        $linha = ("  {0,-32}" -f $s)
        foreach ($d in $dirs) {
            $present = $false
            if (-not [string]::IsNullOrEmpty($d.Path)) {
                $present = Test-Path -LiteralPath (Join-Path $d.Path "$s\SKILL.md")
            }
            if ($d.Name -eq 'Desktop') {
                if ($null -eq $deskManifest) {
                    $txt = if ($present) { 'OK?' } else { 'FALTA' }
                } elseif ($present -and $deskManifest -contains $s) {
                    $txt = 'OK'
                } elseif ($present) {
                    $txt = 'VOLATIL'; $volateis++
                } else {
                    $txt = 'AUSENTE'; $ausentesDesk++
                }
            } else {
                if (-not $present) { $allOk = $false }
                $txt = if ($present) { 'OK' } else { 'FALTA' }
            }
            $linha += ("{0,-10}" -f $txt)
        }
        Write-Output $linha
    }

    # ------------------------- resultado final -------------------------------
    Write-Head 'RESULTADO FINAL'
    Write-Dim ("Master      : {0}" -f $Master)
    Write-Dim ("Claude CLI  : {0}" -f $CliPath)
    Write-Dim ("Antigravity : {0}" -f $AgyPath)
    Write-Dim ("Codex       : {0}" -f $(if ($HasCodex) { $CdxPath } else { '<nao instalado>' }))
    Write-Dim ("OpenClaude  : {0}" -f $(if ($HasOpenClaude) { $OclPath } else { '<nao instalado>' }))
    Write-Dim ("Desktop     : {0}" -f $(if ([string]::IsNullOrEmpty($deskPath)) { '<nao encontrado>' } else { $deskPath }))
    Write-Output ''
    if ($allOk) {
        Write-Ok ("Master e todos os destinos instalados consistentes: {0} skills conferidas em disco." -f $masterSkills.Count)
    } else {
        Write-Bad 'Ha itens marcados como FALTA acima em algum destino. Corrija antes de seguir.'
    }
    if ($volateis -gt 0 -or $ausentesDesk -gt 0) {
        Write-Output ''
        Write-Output '  DESKTOP (app Claude) - por que nao existe sync por copia de arquivo:'
        Write-Dim '  A pasta de skills do app e gerenciada pelo proprio app via manifest.json na nuvem.'
        Write-Dim ("  Fora do manifest do app: {0}   |   copiadas porem volateis: {1}" -f $ausentesDesk, $volateis)
    }
    Write-Output ''
    if ($allOk) { exit 0 } else { exit 1 }
}
catch {
    Write-Bad ("Erro inesperado: {0}" -f $_.Exception.Message)
    if ($_.ScriptStackTrace) { Write-Dim $_.ScriptStackTrace }
    exit 1
}
