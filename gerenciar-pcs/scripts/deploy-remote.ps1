<#
.SYNOPSIS
  Roda o setup-stack.ps1 em outras maquinas Windows por SSH, a partir desta.

.DESCRIPTION
  Para cada host: testa a conexao, copia o setup-stack.ps1 para a pasta do usuario
  remoto e executa. Um host que falha nao interrompe os demais; o resumo sai no fim.
  Usa os aliases de ~/.ssh/config e autenticacao por chave (BatchMode: nunca pede senha).

  O usuario SSH precisa ser a mesma conta Windows que usa o Claude Code na maquina,
  porque plugins e settings.json sao por usuario.

.EXAMPLE
  .\deploy-remote.ps1 -Hosts beatriz, diego
  .\deploy-remote.ps1 -Hosts diego -SetupArgs '-SkipNodeUpgrade', '-SkipDoctor'
  .\deploy-remote.ps1 -Hosts beatriz -CheckOnly
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory)][string[]]$Hosts,
    [string[]]$SetupArgs = @(),
    [switch]$CheckOnly
)

$SetupScript = Join-Path $PSScriptRoot 'setup-stack.ps1'
$RemoteName  = 'setup-stack.ps1'
$SshOptions  = @('-o', 'BatchMode=yes', '-o', 'ConnectTimeout=8')

# Via "powershell -File" a lista chega como texto ("a," "b"); normaliza para um host por item.
$Hosts = $Hosts | ForEach-Object { $_ -split ',' } | ForEach-Object { $_.Trim() } | Where-Object { $_ }
$SetupArgs = $SetupArgs | ForEach-Object { $_ -split ',' } | ForEach-Object { $_.Trim() } | Where-Object { $_ }

if (-not (Test-Path $SetupScript)) { throw "Nao achei $SetupScript." }

function Invoke-Remote([string]$Target, [string]$Command) {
    # Out-Host: sem isso a saida do ssh viraria parte do valor de retorno da funcao.
    & ssh @SshOptions $Target $Command | Out-Host
    return $LASTEXITCODE
}

$results = foreach ($target in $Hosts) {
    Write-Host "`n########## $target ##########" -ForegroundColor Cyan

    # Pre-checagem: mostra quem somos la e o que ja existe, sem alterar nada.
    # EncodedCommand: evita que cmd, PowerShell remoto e ssh reinterpretem aspas e cifroes.
    $probeBody = '$ProgressPreference = "SilentlyContinue"; whoami; foreach ($c in "git","node","claude","winget") { if (Get-Command $c -ErrorAction SilentlyContinue) { "${c}: " + (& $c --version | Select-Object -First 1) } else { "${c}: AUSENTE" } }'
    $probe = 'powershell -NoProfile -EncodedCommand ' + [Convert]::ToBase64String([Text.Encoding]::Unicode.GetBytes($probeBody))
    if ((Invoke-Remote $target $probe) -ne 0) {
        [pscustomobject]@{ Host = $target; Resultado = 'FALHA: sem conexao SSH por chave' }
        continue
    }
    if ($CheckOnly) {
        [pscustomobject]@{ Host = $target; Resultado = 'checado (nada instalado)' }
        continue
    }

    & scp @SshOptions $SetupScript "${target}:$RemoteName"
    if ($LASTEXITCODE -ne 0) {
        [pscustomobject]@{ Host = $target; Resultado = 'FALHA: scp' }
        continue
    }

    $run = "powershell -NoProfile -ExecutionPolicy Bypass -File $RemoteName $($SetupArgs -join ' ')"
    $exit = Invoke-Remote $target $run
    $status = if ($exit -eq 0) { 'OK' } else { "FALHA: setup saiu com $exit" }
    [pscustomobject]@{ Host = $target; Resultado = $status }
}

Write-Host "`n########## Resumo ##########" -ForegroundColor Cyan
$results | Format-Table -AutoSize
if ($results.Resultado -match '^FALHA') { exit 1 }
