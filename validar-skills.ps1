#Requires -Version 5.1
<#
.SYNOPSIS
    validar-skills.ps1 - Confere a estrutura de cada skill da Master antes do sync.

.DESCRIPTION
    Skill = subpasta da Master com SKILL.md. Para cada uma:
        ERRO  : arquivo gravado com outra caixa (skill.md), frontmatter ausente,
                'name' ausente ou diferente da pasta, 'description' ausente,
                ponteiro do SKILL.md (references/, assets/)
                para arquivo que nao existe.
        AVISO : SKILL.md acima do teto de tamanho, agents\openai.yaml ausente.

    Sai com 1 quando ha erro e 0 quando nao ha. Avisos nao mudam o codigo de saida.
    O sync-skills.ps1 roda este script no inicio e aborta em caso de erro.

    Texto em ASCII puro de proposito (evita problemas de encoding no PowerShell 5.1).

.PARAMETER Root
    Pasta Master. Padrao: a pasta onde este script esta.

.PARAMETER MaxBytes
    Teto de tamanho do SKILL.md para o aviso. Padrao: 8192.

.PARAMETER Quiet
    Mostra so erros e o resumo (omite os avisos).
#>
[CmdletBinding()]
param(
    [string]$Root = '',
    [int]$MaxBytes = 8192,
    [switch]$Quiet
)

Set-StrictMode -Version Latest

if ([string]::IsNullOrEmpty($Root)) { $Root = $PSScriptRoot }
if ([string]::IsNullOrEmpty($Root)) { $Root = Split-Path -Parent $MyInvocation.MyCommand.Definition }

$utf8     = New-Object System.Text.UTF8Encoding($false)
$errors   = New-Object System.Collections.Generic.List[string]
$warnings = New-Object System.Collections.Generic.List[string]
$count    = 0

# Ponteiro: caminho relativo entre crases para references/ ou assets/ da propria skill.
# scripts/ fica de fora: costuma citar script do projeto do usuario, nao da skill.
$pointerRx = [regex]'`((?:references|assets)/[^`\s]+)`'

foreach ($dir in @(Get-ChildItem -LiteralPath $Root -Directory -Force | Sort-Object Name)) {
    if ($dir.Name.StartsWith('.') -or $dir.Name -in 'backup', '_docs') { continue }
    $file = @(Get-ChildItem -LiteralPath $dir.FullName -File -Force | Where-Object { $_.Name -ieq 'SKILL.md' })
    if ($file.Count -eq 0) { continue }
    $count++
    $skill = $dir.Name

    if ($file[0].Name -cne 'SKILL.md') { $errors.Add("${skill}: arquivo '$($file[0].Name)' deve se chamar SKILL.md (maiusculas)") }

    $text = [IO.File]::ReadAllText($file[0].FullName, $utf8)
    $m = [regex]::Match($text, '(?s)\A---\r?\n(.*?)\r?\n---\s*(?:\r?\n|\z)')
    if (-not $m.Success) {
        $errors.Add("${skill}: SKILL.md sem frontmatter (bloco --- no topo)")
    } else {
        $front = $m.Groups[1].Value
        $n = [regex]::Match($front, '(?m)^name:[ \t]*(.*?)[ \t]*\r?$')
        if (-not $n.Success -or $n.Groups[1].Value -eq '') {
            $errors.Add("${skill}: frontmatter sem 'name'")
        } else {
            $name = $n.Groups[1].Value.Trim('"', "'")
            if ($name -cne $skill) { $errors.Add("${skill}: name '$name' diferente do nome da pasta") }
        }
        $d = [regex]::Match($front, '(?m)^description:[ \t]*(.*?)[ \t]*\r?$')
        $hasText = $d.Success -and ($d.Groups[1].Value.Trim('"', "'", '>', '|', '-', ' ') -ne '')
        # description em bloco (> ou |): o texto vem nas linhas indentadas seguintes.
        $hasBlock = $d.Success -and [regex]::IsMatch($front, '(?m)^description:[ \t]*[>|][+-]?[ \t]*\r?\n[ \t]+\S')
        if (-not ($hasText -or $hasBlock)) { $errors.Add("${skill}: frontmatter sem 'description'") }
    }

    $seen = @{}
    foreach ($p in $pointerRx.Matches($text)) {
        $rel = $p.Groups[1].Value
        # Modelos e padroes nao sao caminhos reais: <nome>, {x}, *.md, [tema], ...
        if ($rel -match '[<>{}\[\]\*\$\|]' -or $rel -match '\.\.\.') { continue }
        $rel = ($rel -split '#')[0].TrimEnd('.', ',', ';', ':', ')')
        if ($rel -eq '' -or $seen.ContainsKey($rel)) { continue }
        $seen[$rel] = $true
        $target = Join-Path $dir.FullName ($rel -replace '/', '\')
        if (-not (Test-Path -LiteralPath $target)) { $errors.Add("${skill}: SKILL.md aponta para '$rel', que nao existe") }
    }

    if ($file[0].Length -gt $MaxBytes) {
        $warnings.Add(("{0}: SKILL.md com {1:N1} KB (teto {2:N0} KB); mova o detalhe para references/" -f $skill, ($file[0].Length / 1KB), ($MaxBytes / 1KB)))
    }
    if (-not (Test-Path -LiteralPath (Join-Path $dir.FullName 'agents\openai.yaml'))) {
        $warnings.Add("${skill}: sem agents\openai.yaml (o Codex preserva a copia dele em vez de atualizar)")
    }
}

if (-not $Quiet) { foreach ($w in $warnings) { Write-Output "  [AVISO] $w" } }
foreach ($e in $errors) { Write-Output "  [ERRO]  $e" }
Write-Output ("  Validacao: {0} skills, {1} erro(s), {2} aviso(s)." -f $count, $errors.Count, $warnings.Count)

if ($errors.Count -gt 0) { exit 1 }
exit 0
