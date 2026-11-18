<#
.SYNOPSIS
  Driver da frota: roda a mesma coisa em varios PCs Windows por SSH, em paralelo.

.DESCRIPTION
  status : inventario de cada host (usuario, runtimes, plugins, contagem de skills). Nao altera nada.
  run    : executa um comando PowerShell (-Command) em cada host.
  script : copia um .ps1 local (-Path) para o host, executa com -ScriptArgs e apaga a copia.

  Hosts sao aliases de ~/.ssh/config com chave (BatchMode: nunca pede senha). Sem -Hosts,
  usa todos os de hosts.txt. Um host que falha nao interrompe os demais. Sai com 1 se algum falhou.

.EXAMPLE
  .\frota.ps1 status
  .\frota.ps1 run -Hosts diego -Command 'node --version'
  .\frota.ps1 script -Path C:\tmp\ajuste.ps1 -ScriptArgs '-Force'
#>
[CmdletBinding()]
param(
    [Parameter(Position = 0)][ValidateSet('status', 'run', 'script')][string]$Action = 'status',
    [string[]]$Hosts,
    [string]$Command,
    [string]$Path,
    [string[]]$ScriptArgs = @(),
    [int]$TimeoutSec = 900
)

$SshOptions = @('-o', 'BatchMode=yes', '-o', 'ConnectTimeout=8')
$HostsFile  = Join-Path $PSScriptRoot 'hosts.txt'

$StatusBody = @'
"usuario: " + (whoami)
foreach ($c in 'node','git','claude','openclaude','codex','agy') {
    if (Get-Command $c -ErrorAction SilentlyContinue) { "${c}: " + (& $c --version 2>$null | Select-Object -First 1) }
    else { "${c}: fora do PATH" }
}
$installed = Join-Path $HOME '.claude\plugins\installed_plugins.json'
if (Test-Path $installed) {
    $json = Get-Content $installed -Raw | ConvertFrom-Json
    foreach ($p in $json.plugins.PSObject.Properties) { "plugin $($p.Name): " + $p.Value[0].version }
}
foreach ($d in '.claude\skills','.gemini\config\skills','.agents\skills','.openclaude\skills') {
    $full = Join-Path $HOME $d
    if (Test-Path $full) { "skills ${d}: " + @(Get-ChildItem $full -Directory).Count }
}
'@

if (-not $Hosts) { $Hosts = Get-Content $HostsFile | Where-Object { $_ -and $_ -notmatch '^\s*#' } }
# Via "powershell -File" a lista chega como texto unico; normaliza para um item por host.
$Hosts      = $Hosts      | ForEach-Object { $_ -split ',' } | ForEach-Object { $_.Trim() } | Where-Object { $_ }
$ScriptArgs = $ScriptArgs | ForEach-Object { $_ -split ',' } | ForEach-Object { $_.Trim() } | Where-Object { $_ }

switch ($Action) {
    'status' { $body = $StatusBody }
    'run'    { if (-not $Command) { throw 'run exige -Command.' }; $body = $Command }
    'script' {
        if (-not $Path -or -not (Test-Path -LiteralPath $Path)) { throw "script exige -Path existente: $Path" }
        $Path = (Resolve-Path -LiteralPath $Path).Path
        $remoteName = 'frota-' + [IO.Path]::GetFileName($Path)
        $body = "try { & (Join-Path `$HOME '$remoteName') $($ScriptArgs -join ' '); `$code = `$LASTEXITCODE } finally { Remove-Item (Join-Path `$HOME '$remoteName') -Force }; exit `$code"
    }
}
# EncodedCommand: impede cmd, ssh e o PowerShell remoto de reinterpretar aspas e cifroes.
$encoded = [Convert]::ToBase64String([Text.Encoding]::Unicode.GetBytes('$ProgressPreference="SilentlyContinue"; ' + $body))
$remote  = "powershell -NoProfile -ExecutionPolicy Bypass -EncodedCommand $encoded"

$jobs = foreach ($target in $Hosts) {
    Start-Job -Name $target -ArgumentList $target, $SshOptions, $remote, $Path, $remoteName -ScriptBlock {
        param($target, $sshOptions, $remote, $path, $remoteName)
        if ($path) {
            $copy = & scp @sshOptions -q $path "${target}:$remoteName" 2>&1
            if ($LASTEXITCODE -ne 0) { return [pscustomobject]@{ Exit = "scp $LASTEXITCODE"; Output = ($copy | Out-String) } }
        }
        $output = & ssh @sshOptions $target $remote 2>&1
        [pscustomobject]@{ Exit = $LASTEXITCODE; Output = ($output | Out-String) }
    }
}

$null = $jobs | Wait-Job -Timeout $TimeoutSec
$results = foreach ($job in $jobs) {
    Write-Host "`n########## $($job.Name) ##########" -ForegroundColor Cyan
    if ($job.State -eq 'Running') {
        Stop-Job $job
        Write-Host "(sem resposta em $TimeoutSec s)"
        [pscustomobject]@{ Host = $job.Name; Resultado = 'FALHA: timeout' }
    } else {
        $r = Receive-Job $job
        Write-Host $r.Output.TrimEnd()
        [pscustomobject]@{ Host = $job.Name; Resultado = $(if ($r.Exit -eq 0) { 'OK' } else { "FALHA: saiu com $($r.Exit)" }) }
    }
    Remove-Job $job -Force
}

Write-Host "`n########## Resumo ##########" -ForegroundColor Cyan
$results | Format-Table -AutoSize
if ($results.Resultado -match '^FALHA') { exit 1 }
