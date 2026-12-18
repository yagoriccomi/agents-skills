#Requires -Version 5.1
<#
.SYNOPSIS
    atualizar-matt-skills.ps1 - Instala/atualiza as skills do Matt Pocock e traduz
    so a 'description' de cada uma para pt-BR.

.DESCRIPTION
    As skills do Matt (https://github.com/mattpocock/skills) NAO moram mais na Master.
    Este script cuida delas em tres passos:

      1. PLUGIN  : Claude Code e Codex instalam o plugin 'mattpocock-skills', que se
                   atualiza sozinho.
      2. COPIA   : Antigravity e OpenClaude nao tem plugin com auto-update. O script
                   mantem um clone do repositorio em %LOCALAPPDATA%\matt-skills\repo e
                   espelha (robocopy /MIR) cada skill listada no plugin.json para a
                   pasta de skills dessas duas plataformas. Excecao: se o settings.json
                   do OpenClaude ja ativa o plugin, as copias do OpenClaude sao apagadas
                   (o plugin e a copia juntos duplicavam cada skill).
      3. TRADUCAO: troca a linha 'description:' do frontmatter pelo texto pt-BR de
                   matt-skills.descricoes.pt-BR.json. 'name' e instrucoes ficam em ingles.

    A atualizacao automatica do plugin traz as descricoes em ingles de volta: rode este
    script de novo (o sync-skills.ps1 ja o chama no fim). E idempotente.

    Skill sem traducao no JSON fica em ingles e sai num aviso. Description em bloco
    YAML (> ou |) nao e alterada.

    Texto em ASCII puro de proposito (evita problemas de encoding no PowerShell 5.1).
    Os textos com acento ficam no JSON, lido como UTF-8.

.PARAMETER SkipInstall
    Nao instala nem atualiza o plugin no Claude Code e no Codex.

.PARAMETER SkipCopy
    Nao baixa o repositorio nem renova as copias do Antigravity e do OpenClaude.

.PARAMETER WhatIf
    Simula: nao instala, nao copia e nao grava; so mostra o que faria.
#>
[CmdletBinding()]
param(
    [switch]$SkipInstall,
    [switch]$SkipCopy,
    [switch]$WhatIf
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

function Write-Head([string]$t) { Write-Output ''; Write-Output "== $t" }
function Write-Ok  ([string]$t) { Write-Output "  [ OK ]  $t" }
function Write-Bad ([string]$t) { Write-Output "  [FALHA] $t" }
function Write-Warn([string]$t) { Write-Output "  [AVISO] $t" }
function Write-Dim ([string]$t) { Write-Output "  $t" }

$Master = $PSScriptRoot
if ([string]::IsNullOrEmpty($Master)) { $Master = Split-Path -Parent $MyInvocation.MyCommand.Definition }

$RepoUrl     = 'https://github.com/mattpocock/skills.git'
$PluginName  = 'mattpocock-skills'
$MapPath     = Join-Path $Master 'matt-skills.descricoes.pt-BR.json'
$RepoDir     = Join-Path $env:LOCALAPPDATA 'matt-skills\repo'
$ClaudeCache = Join-Path $env:USERPROFILE '.claude\plugins\cache'
$CodexHome   = Join-Path $env:USERPROFILE '.codex'
$AgyPath     = Join-Path $env:USERPROFILE '.gemini\config\skills'
$OclHome     = Join-Path $env:USERPROFILE '.openclaude'
$OclPath     = Join-Path $OclHome 'skills'
$OclSettings = Join-Path $OclHome 'settings.json'
$utf8        = New-Object System.Text.UTF8Encoding($false)
$failed      = $false

function Test-Cmd([string]$name) { return ($null -ne (Get-Command $name -ErrorAction SilentlyContinue)) }

# Roda um executavel sem deixar o stderr dele virar erro terminante.
function Invoke-Native([string]$exe, [string[]]$argv) {
    $old = $ErrorActionPreference
    $ErrorActionPreference = 'Continue'
    try { $out = & $exe @argv 2>&1 | ForEach-Object { "$_" } } finally { $ErrorActionPreference = $old }
    return [pscustomobject]@{ Code = $LASTEXITCODE; Text = (@($out) -join "`n") }
}

# ------------------------------ 1. plugin ------------------------------------
function Install-ClaudePlugin {
    if (-not (Test-Cmd 'claude')) { Write-Dim 'Claude Code nao encontrado no PATH: pulado.'; return }
    $list = Invoke-Native 'claude' @('plugin', 'list')
    if ($list.Text -match [regex]::Escape($PluginName)) {
        if ($WhatIf) { Write-Dim '(WhatIf) atualizaria o plugin no Claude Code'; return }
        $id = [regex]::Match($list.Text, [regex]::Escape($PluginName) + '@[\w.-]+').Value
        $r = Invoke-Native 'claude' @('plugin', 'update', $id)
        if ($r.Code -eq 0) { Write-Ok "Claude Code: $id conferido/atualizado" }
        else { Write-Warn "Claude Code: update de $id devolveu codigo $($r.Code) (o plugin segue instalado)" }
        return
    }
    if ($WhatIf) { Write-Dim '(WhatIf) instalaria o plugin no Claude Code'; return }
    $r = Invoke-Native 'claude' @('plugin', 'install', "$PluginName@claude-plugins-official")
    if ($r.Code -ne 0) {
        $null = Invoke-Native 'claude' @('plugin', 'marketplace', 'add', 'mattpocock/skills')
        $r = Invoke-Native 'claude' @('plugin', 'install', "$PluginName@mattpocock")
    }
    if ($r.Code -eq 0) { Write-Ok 'Claude Code: plugin instalado (abra uma sessao nova)' }
    else { Write-Bad "Claude Code: nao instalou. $($r.Text)"; $script:failed = $true }
}

function Install-CodexPlugin {
    if (-not (Test-Path -LiteralPath $CodexHome)) { Write-Dim 'Codex nao instalado (sem .codex): pulado.'; return }
    if (-not (Test-Cmd 'codex')) { Write-Warn 'Codex: pasta .codex existe, mas o comando codex nao esta no PATH: pulado.'; return }
    if ($WhatIf) { Write-Dim '(WhatIf) instalaria/atualizaria o plugin no Codex'; return }
    $mk = Invoke-Native 'codex' @('plugin', 'marketplace', 'list')
    if ($mk.Text -notmatch 'mattpocock') { $null = Invoke-Native 'codex' @('plugin', 'marketplace', 'add', 'mattpocock/skills') }
    else { $null = Invoke-Native 'codex' @('plugin', 'marketplace', 'upgrade') }
    $r = Invoke-Native 'codex' @('plugin', 'add', "$PluginName@mattpocock")
    if ($r.Code -eq 0) { Write-Ok 'Codex: plugin instalado/conferido' }
    else { Write-Warn "Codex: 'plugin add' devolveu codigo $($r.Code). $($r.Text)" }
}

# ------------------------------ 2. copia -------------------------------------
function Update-Repo {
    if (-not (Test-Cmd 'git')) { Write-Bad 'git nao encontrado: sem copia para Antigravity/OpenClaude.'; $script:failed = $true; return $false }
    if ($WhatIf) { Write-Dim "(WhatIf) baixaria $RepoUrl em $RepoDir"; return (Test-Path -LiteralPath $RepoDir) }
    if (Test-Path -LiteralPath (Join-Path $RepoDir '.git')) {
        $r = Invoke-Native 'git' @('-C', $RepoDir, 'pull', '--ff-only', '--quiet')
        if ($r.Code -ne 0) { Write-Warn "git pull falhou (sem internet?). Usando a copia que ja existe. $($r.Text)" }
    } else {
        New-Item -ItemType Directory -Force -Path (Split-Path -Parent $RepoDir) | Out-Null
        $r = Invoke-Native 'git' @('clone', '--depth', '1', '--quiet', $RepoUrl, $RepoDir)
        if ($r.Code -ne 0) { Write-Bad "git clone falhou. $($r.Text)"; $script:failed = $true; return $false }
    }
    return $true
}

function Get-PluginSkillDirs {
    $pj = Join-Path $RepoDir '.claude-plugin\plugin.json'
    if (-not (Test-Path -LiteralPath $pj)) { return @() }
    $json = [IO.File]::ReadAllText($pj, $utf8) | ConvertFrom-Json
    return @($json.skills | ForEach-Object { Join-Path $RepoDir (($_ -replace '^\./', '') -replace '/', '\') } |
        Where-Object { Test-Path -LiteralPath (Join-Path $_ 'SKILL.md') })
}

function Copy-ToPlatform([string]$label, [string]$destRoot, [string[]]$skillDirs) {
    if (-not (Test-Path -LiteralPath $destRoot)) { Write-Dim "${label}: pasta de skills nao existe: pulado."; return }
    $n = 0
    foreach ($src in $skillDirs) {
        $name = Split-Path -Leaf $src
        if (Test-Path -LiteralPath (Join-Path $Master "$name\SKILL.md")) {
            Write-Warn "${label}: '$name' existe na Master com o mesmo nome; copia do Matt pulada."
            continue
        }
        if ($WhatIf) { $n++; continue }
        $null = & robocopy $src (Join-Path $destRoot $name) /MIR /NJH /NJS /NDL /NFL /NP /R:1 /W:1
        if ($LASTEXITCODE -lt 8) { $n++ } else { Write-Bad "${label}: falha ao copiar $name"; $script:failed = $true }
    }
    Write-Ok ("{0}: {1} skills do Matt espelhadas em {2}" -f $label, $n, $destRoot)
}

function Test-OclPlugin {
    if (-not (Test-Path -LiteralPath $OclSettings)) { return $false }
    return ([IO.File]::ReadAllText($OclSettings, $utf8) -match ('"' + [regex]::Escape($PluginName) + '@[\w.-]+"\s*:\s*true'))
}

# Plugin ativo no OpenClaude: a copia solta repetiria cada skill na lista.
function Remove-Copies([string]$label, [string]$destRoot, [string[]]$skillDirs) {
    $n = 0
    foreach ($src in $skillDirs) {
        $name = Split-Path -Leaf $src
        if (Test-Path -LiteralPath (Join-Path $Master "$name\SKILL.md")) { continue }
        $dst = Join-Path $destRoot $name
        if (-not (Test-Path -LiteralPath $dst)) { continue }
        if (-not $WhatIf) { Remove-Item -LiteralPath $dst -Recurse -Force }
        $n++
    }
    Write-Ok ("{0}: plugin ativo, sem copia; {1} copias antigas apagadas" -f $label, $n)
}

# ------------------------------ 3. traducao ----------------------------------
function ConvertTo-YamlString([string]$s) {
    return '"' + ($s -replace '\\', '\\' -replace '"', '\"') + '"'
}

# Devolve: 'traduzida', 'igual', 'sem-traducao', 'bloco' ou 'sem-frontmatter'.
function Set-Description([string]$file, [hashtable]$map) {
    $text = [IO.File]::ReadAllText($file, $utf8)
    $m = [regex]::Match($text, '(?s)\A(---\r?\n)(.*?)(\r?\n---)')
    if (-not $m.Success) { return 'sem-frontmatter' }
    $front = $m.Groups[2].Value
    $n = [regex]::Match($front, '(?m)^name:[ \t]*(.*?)[ \t]*\r?$')
    if (-not $n.Success) { return 'sem-frontmatter' }
    $name = $n.Groups[1].Value.Trim('"', "'")
    if (-not $map.ContainsKey($name)) { return 'sem-traducao' }
    $d = [regex]::Match($front, '(?m)^description:[ \t]*(.*?)[ \t]*(\r?)$')
    if (-not $d.Success) { return 'sem-frontmatter' }
    if ($d.Groups[1].Value -match '^[>|][+-]?$') { return 'bloco' }
    $newLine = 'description: ' + (ConvertTo-YamlString $map[$name])
    if ($d.Value.TrimEnd("`r") -ceq $newLine) { return 'igual' }
    if ($WhatIf) { return 'traduzida' }
    $newFront = $front.Substring(0, $d.Index) + $newLine + $d.Groups[2].Value + $front.Substring($d.Index + $d.Length)
    $newText = $m.Groups[1].Value + $newFront + $text.Substring($m.Groups[3].Index)
    [IO.File]::WriteAllText($file, $newText, $utf8)
    return 'traduzida'
}

function Get-Targets([string[]]$skillNames) {
    $files = New-Object System.Collections.Generic.List[string]
    # Plugin do Claude Code e do Codex: qualquer SKILL.md sob uma pasta 'mattpocock*'.
    # Clones git dos marketplaces ficam de fora: suja-los trava a atualizacao automatica.
    foreach ($root in @($ClaudeCache, (Join-Path $CodexHome 'plugins'), (Join-Path $OclHome 'plugins\cache'))) {
        if (-not (Test-Path -LiteralPath $root)) { continue }
        Get-ChildItem -LiteralPath $root -Recurse -Force -File -Filter 'SKILL.md' -ErrorAction SilentlyContinue |
            Where-Object { $_.FullName -match 'mattpocock' -and $_.FullName -notmatch '\\(marketplaces|\.marketplace-plugin-source-staging|\.git)\\' } |
            ForEach-Object { $files.Add($_.FullName) }
    }
    # Copias do Antigravity e do OpenClaude: so as pastas com nome de skill do plugin.
    foreach ($root in @($AgyPath, $OclPath)) {
        if (-not (Test-Path -LiteralPath $root)) { continue }
        foreach ($s in $skillNames) {
            if (Test-Path -LiteralPath (Join-Path $Master "$s\SKILL.md")) { continue }
            $f = Join-Path $root "$s\SKILL.md"
            if (Test-Path -LiteralPath $f) { $files.Add($f) }
        }
    }
    return @($files | Sort-Object -Unique)
}

# ------------------------------ execucao -------------------------------------
try {
    Write-Head "SKILLS DO MATT POCOCK  |  Master: $Master"

    if (-not (Test-Path -LiteralPath $MapPath)) { Write-Bad "Faltou $MapPath"; exit 1 }
    $map = @{}
    $obj = [IO.File]::ReadAllText($MapPath, $utf8) | ConvertFrom-Json
    foreach ($p in $obj.PSObject.Properties) { $map[$p.Name] = [string]$p.Value }
    Write-Dim ("Traducoes disponiveis: {0}" -f $map.Count)

    Write-Head '1. PLUGIN (Claude Code e Codex, com atualizacao automatica)'
    if ($SkipInstall) { Write-Dim 'Pulado (-SkipInstall).' }
    else { Install-ClaudePlugin; Install-CodexPlugin }

    Write-Head '2. COPIA (Antigravity e OpenClaude, renovada a cada execucao)'
    $skillDirs = @()
    if ($SkipCopy) { Write-Dim 'Pulado (-SkipCopy).' }
    elseif (Update-Repo) {
        $skillDirs = @(Get-PluginSkillDirs)
        if ($skillDirs.Count -eq 0) { Write-Warn 'plugin.json do repositorio nao listou skills; nada copiado.' }
        else {
            Copy-ToPlatform 'Antigravity' $AgyPath $skillDirs
            if (Test-OclPlugin) { Remove-Copies 'OpenClaude' $OclPath $skillDirs }
            elseif (Test-Path -LiteralPath $OclHome) { Copy-ToPlatform 'OpenClaude' $OclPath $skillDirs }
            else { Write-Dim 'OpenClaude nao instalado (sem .openclaude): pulado.' }
        }
    }

    Write-Head '3. TRADUCAO (so a description; name e instrucoes ficam em ingles)'
    $names = @($map.Keys)
    $count = @{ 'traduzida' = 0; 'igual' = 0; 'sem-traducao' = 0; 'bloco' = 0; 'sem-frontmatter' = 0 }
    $semTraducao = New-Object System.Collections.Generic.List[string]
    $targets = @(Get-Targets $names)
    foreach ($f in $targets) {
        $r = Set-Description $f $map
        $count[$r]++
        if ($r -eq 'sem-traducao') { $semTraducao.Add((Split-Path -Leaf (Split-Path -Parent $f))) }
        elseif ($r -eq 'bloco') { Write-Warn "description em bloco YAML, nao alterada: $f" }
    }
    Write-Ok ("{0} arquivos: {1} traduzidos agora, {2} ja estavam em pt-BR" -f $targets.Count, $count['traduzida'], $count['igual'])
    $faltam = @($semTraducao | Sort-Object -Unique)
    if ($faltam.Count -gt 0) {
        Write-Warn ("Sem traducao no JSON (ficam em ingles): {0}" -f ($faltam -join ', '))
        Write-Dim  'Para traduzir, acrescente o nome e o texto em matt-skills.descricoes.pt-BR.json.'
    }
    if ($targets.Count -eq 0) { Write-Warn 'Nenhuma skill do Matt encontrada nesta maquina.' }

    Write-Output ''
    if ($failed) { exit 1 } else { exit 0 }
}
catch {
    Write-Bad ("Erro inesperado: {0}" -f $_.Exception.Message)
    if ($_.ScriptStackTrace) { Write-Dim $_.ScriptStackTrace }
    exit 1
}
