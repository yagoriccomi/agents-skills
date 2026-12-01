<#
.SYNOPSIS
  Leva as skills da pasta Master da rede para outras maquinas por SSH.

.DESCRIPTION
  As maquinas remotas nao enxergam a Master pela sessao SSH. Entao este script copia a
  Master (sem a pasta backup) para ~/skills-master em cada host e roda de la o proprio
  sync-skills.ps1, que trata a pasta onde esta como Master.

  Sem -Apply ele so compara (compare-skills.ps1) e nao altera as skills de ninguem.

.EXAMPLE
  .\deploy-skills.ps1 -Hosts beatriz,diego,fabio
  .\deploy-skills.ps1 -Hosts beatriz,diego,fabio -Apply
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory)][string[]]$Hosts,
    [string]$Master = '\\truenas.local\Tools\Skills do Claude',
    [switch]$Apply,
    # Hosts onde a skill local com arquivo mais novo que o da Master e preservada (sync-keep-newer.ps1).
    [string[]]$KeepNewerOn = @(),
    # Pastas da raiz da Master que nao viajam (ex.: skill com caminho longo demais para o scp).
    [string[]]$Exclude = @(),
    # host=pasta: o SSH entra por uma conta (administrador) e as skills vao para o perfil de outra,
    # a que usa os apps. Ex.: -ProfileOn 'janaina=C:\Users\maquina4'
    [string[]]$ProfileOn = @()
)

$RemoteDir  = 'skills-master'
$SshOptions = @('-o', 'BatchMode=yes', '-o', 'ConnectTimeout=8')
$Hosts = $Hosts | ForEach-Object { $_ -split ',' } | ForEach-Object { $_.Trim() } | Where-Object { $_ }

if (-not (Test-Path -LiteralPath $Master)) { throw "Master inacessivel: $Master" }

# Copia local sem a pasta backup: e o que vai, num .tar, por scp.
$stage = Join-Path $env:TEMP $RemoteDir
if (Test-Path $stage) {
    # Remove-Item falha em caminho com mais de 260 caracteres; o robocopy /MIR de uma pasta vazia nao.
    $empty = Join-Path $env:TEMP 'skills-master-vazio'
    $null = New-Item -ItemType Directory -Force $empty
    $null = & robocopy $empty $stage /MIR /NJH /NJS /NDL /NFL /NP /R:1 /W:1
    Remove-Item $stage, $empty -Recurse -Force
}
# Pastas da raiz que nao sao skill (registros e backups) e as pedidas em -Exclude ficam de fora.
$Exclude = $Exclude | ForEach-Object { $_ -split ',' } | ForEach-Object { $_.Trim() } | Where-Object { $_ }
$skipRoot = @('answers', 'questions', 'handoff') + $Exclude | ForEach-Object { Join-Path $Master $_ }
$skipRoot += Get-ChildItem -LiteralPath $Master -Directory -Filter 'BAK_*' | ForEach-Object { $_.FullName }
$null = & robocopy $Master $stage /E /XD backup __pycache__ .git _docs @skipRoot /XF *.bak *.pdf /NJH /NJS /NDL /NFL /NP /R:1 /W:1
if ($LASTEXITCODE -ge 8) { throw "robocopy falhou ($LASTEXITCODE)." }
Copy-Item (Join-Path $PSScriptRoot 'compare-skills.ps1'), (Join-Path $PSScriptRoot 'sync-keep-newer.ps1') $stage

# O scp nao preserva datas: a data do arquivo mais novo de cada skill viaja neste JSON.
$KeepNewerOn = $KeepNewerOn | ForEach-Object { $_ -split ',' } | ForEach-Object { $_.Trim() } | Where-Object { $_ }
$masterTimes = [ordered]@{}
foreach ($skill in Get-ChildItem -LiteralPath $stage -Directory) {
    $newest = (Get-ChildItem -LiteralPath $skill.FullName -Recurse -File | Measure-Object LastWriteTimeUtc -Maximum).Maximum
    if ($newest) { $masterTimes[$skill.Name] = $newest.ToString('o') }
}
[IO.File]::WriteAllText((Join-Path $stage 'master-mtimes.json'), ($masterTimes | ConvertTo-Json))

# Um arquivo so por scp: o scp -r falha no host quando o caminho passa de 260 caracteres; o tar nao.
$tarball = Join-Path $env:TEMP "$RemoteDir.tar"
$stageFiles = @(& cmd /c dir /s /b /a-d "\\?\$stage").Count
& "$env:SystemRoot\System32\tar.exe" -cf $tarball -C $stage .
if ($LASTEXITCODE -ne 0) { throw "tar falhou ($LASTEXITCODE)." }

function Invoke-RemotePs([string]$Target, [string]$Body) {
    $encoded = [Convert]::ToBase64String([Text.Encoding]::Unicode.GetBytes('$ProgressPreference="SilentlyContinue"; ' + $Body))
    & ssh @SshOptions $Target "powershell -NoProfile -ExecutionPolicy Bypass -EncodedCommand $encoded" | Out-Host
    return $LASTEXITCODE
}

$results = foreach ($target in $Hosts) {
    Write-Host "`n########## $target ##########" -ForegroundColor Cyan

    # Limpa a copia antiga pelo robocopy (o Remove-Item falha em caminho longo) e recria a pasta vazia.
    $clean = "`$d = Join-Path `$env:USERPROFILE '$RemoteDir'; `$e = `$d + '-vazio'; `$null = New-Item -ItemType Directory -Force `$d, `$e; `$null = & robocopy `$e `$d /MIR /NJH /NJS /NDL /NFL /NP /R:1 /W:1; Remove-Item `$e -Force; exit 0"
    if ((Invoke-RemotePs $target $clean) -ne 0) {
        [pscustomobject]@{ Host = $target; Resultado = 'FALHA: sem conexao SSH' }; continue
    }
    & scp @SshOptions -q $tarball "${target}:$RemoteDir.tar"
    if ($LASTEXITCODE -ne 0) { [pscustomobject]@{ Host = $target; Resultado = 'FALHA: scp' }; continue }
    $extract = "`$d = Join-Path `$env:USERPROFILE '$RemoteDir'; `$t = `$d + '.tar'; & `"`$env:SystemRoot\System32\tar.exe`" -xf `$t -C `$d; `$code = `$LASTEXITCODE; Remove-Item `$t -Force; `$n = @(& cmd /c dir /s /b /a-d `"\\?\`$d`").Count; if (`$code -ne 0 -or `$n -ne $stageFiles) { Write-Host `"tar: codigo `$code, `$n de $stageFiles arquivos`"; exit 1 }; exit 0"
    if ((Invoke-RemotePs $target $extract) -ne 0) { [pscustomobject]@{ Host = $target; Resultado = 'FALHA: tar no host' }; continue }

    $syncScript = if ($KeepNewerOn -contains $target) { 'sync-keep-newer.ps1' } else { 'sync-skills.ps1' }
    # A copia da Master fica no perfil de quem entrou por SSH; o destino pode ser o perfil de outra conta.
    $prefix = "`$m = Join-Path `$env:USERPROFILE '$RemoteDir'; "
    $other = $ProfileOn | ForEach-Object { $_ -split ',' } | Where-Object { $_ -like "$target=*" } | Select-Object -First 1
    if ($other) {
        $prof = ($other -split '=', 2)[1].Trim()
        $prefix += "if (-not (Test-Path -LiteralPath '$prof')) { Write-Host 'perfil nao existe: $prof'; exit 1 }; " +
                   "`$env:USERPROFILE = '$prof'; `$env:HOME = '$prof'; `$env:APPDATA = '$prof\AppData\Roaming'; `$env:LOCALAPPDATA = '$prof\AppData\Local'; " +
                   "`$env:PATH = '$prof\.local\bin;$prof\AppData\Roaming\npm;' + `$env:PATH; "
    }
    $body = if ($Apply) {
        if ($syncScript -eq 'sync-keep-newer.ps1') { $prefix + "& (Join-Path `$m '$syncScript') -MasterCopy `$m" }
        else { $prefix + "& (Join-Path `$m '$syncScript')" }
    } else { $prefix + "& (Join-Path `$m 'compare-skills.ps1') -Master `$m" }
    $exit = Invoke-RemotePs $target $body
    $label = if ($Apply) { 'sincronizado' } else { 'comparado (nada alterado)' }
    [pscustomobject]@{ Host = $target; Resultado = $(if ($exit -eq 0) { $label } else { "FALHA: saiu com $exit" }) }
}

Write-Host "`n########## Resumo ##########" -ForegroundColor Cyan
$results | Format-Table -AutoSize
if ($results.Resultado -match '^FALHA') { exit 1 }
