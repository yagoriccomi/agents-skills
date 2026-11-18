<#
.SYNOPSIS
    Consolida e instala certificados digitais dos clientes do Pool Tributario.

.DESCRIPTION
    1. Varre P:\1. Diagnostico Tributario - [pool] recursivamente em busca de .pfx/.p12/.cer/.crt
    2. Cria P:\7. Certifcados Digitais (prefixado com nome do cliente)
    3. Copia vencidos para P:\7. Certifcados Digitais\Inativos
    4. Instala ativos no repositorio Cert:\CurrentUser\My
       - Tenta sem senha primeiro
       - Tenta senhas do parametro -Senhas
       - Pede interativamente se ainda nao abrir (exceto em -SoConsultar)

.PARAMETER Senhas
    Senhas conhecidas no formato "NomeArq=senha,NomeArq2=senha2"
    Exemplo: "EMPRESA-X=abc123,CLIENTE-Y=senha456"

.PARAMETER SoConsultar
    Apenas lista, sem copiar nem instalar.

.EXAMPLE
    .\driver.ps1
    .\driver.ps1 -SoConsultar
    .\driver.ps1 -Senhas "EMPRESA-ATIVA2-SA=senha123"
    .\driver.ps1 -Senhas "EMP1=abc,EMP2=xyz"
#>
[CmdletBinding()]
param(
    [string]$SourceDir = "",
    [string]$DestDir   = "P:\7. Certifcados Digitais",
    [string]$Senhas    = "",
    [switch]$SoConsultar
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$INATIVOS  = Join-Path $DestDir "Inativos"
$CERT_EXTS = @(".pfx", ".p12", ".cer", ".crt", ".pem", ".p7b")
$STORE     = "Cert:\CurrentUser\My"
$NOW       = Get-Date

# Parse Senhas string -> hashtable
$SenhasMap = @{}
if ($Senhas) {
    $Senhas -split ',' | ForEach-Object {
        $parts = $_ -split '=', 2
        if ($parts.Count -eq 2) { $SenhasMap[$parts[0].Trim()] = $parts[1].Trim() }
    }
}

# Resolve pasta fonte
$candidates = @(
    $SourceDir,
    "P:\1. Diagnostico Tributario - [pool]",
    "P:\1. Diagnostico Tributário - [pool]"
) | Where-Object { $_ -ne "" }

$resolvedSource = $null
foreach ($c in $candidates) {
    try { if ([System.IO.Directory]::Exists($c)) { $resolvedSource = $c; break } } catch {}
}
if (-not $resolvedSource) {
    Write-Error "Pasta fonte nao encontrada. Caminhos tentados: $($candidates -join ' | ')"
    exit 1
}

function Escrever { param([string]$msg, [string]$cor = "Cyan") Write-Host $msg -ForegroundColor $cor }
function OK       { param([string]$msg) Write-Host "  [OK]  $msg" -ForegroundColor Green }
function AVISO    { param([string]$msg) Write-Host "  [--]  $msg" -ForegroundColor Yellow }
function ERRO     { param([string]$msg) Write-Host "  [!!]  $msg" -ForegroundColor Red }

function Ler-Expiry {
    param([string]$Caminho, [string]$Senha = "")
    try {
        $ext = [System.IO.Path]::GetExtension($Caminho).ToLower()
        if ($ext -in @(".pfx", ".p12")) {
            $coll = New-Object System.Security.Cryptography.X509Certificates.X509Certificate2Collection
            $flags = [System.Security.Cryptography.X509Certificates.X509KeyStorageFlags]::DefaultKeySet
            $coll.Import($Caminho, $Senha, $flags)
            $sorted = @($coll | Sort-Object NotAfter)
            if ($sorted.Count -gt 0) { return $sorted[0].NotAfter }
        } else {
            $cert = New-Object System.Security.Cryptography.X509Certificates.X509Certificate2($Caminho)
            return $cert.NotAfter
        }
    } catch { }
    return $null
}

function Resolver-Senha {
    param([string]$Caminho, [hashtable]$Mapa, [bool]$Interativo)
    $baseName = [System.IO.Path]::GetFileNameWithoutExtension($Caminho)
    $ext      = [System.IO.Path]::GetExtension($Caminho).ToLower()
    if ($ext -notin @(".pfx", ".p12")) { return "" }

    # 1. Sem senha
    if ($null -ne (Ler-Expiry -Caminho $Caminho -Senha "")) { return "" }

    # 2. Mapa de senhas
    foreach ($chave in $Mapa.Keys) {
        if ($baseName -match [regex]::Escape($chave)) {
            $pwd = $Mapa[$chave]
            if ($null -ne (Ler-Expiry -Caminho $Caminho -Senha $pwd)) {
                AVISO "Senha encontrada via -Senhas para: $baseName"
                return $pwd
            }
        }
    }

    # 3. Interativo (apenas modo instalacao)
    if ($Interativo) {
        AVISO "Certificado protegido: $([System.IO.Path]::GetFileName($Caminho))"
        $digitado = Read-Host "  -> Digite a senha (Enter para pular)"
        if ($null -ne (Ler-Expiry -Caminho $Caminho -Senha $digitado)) { return $digitado }
        ERRO "Senha incorreta - arquivo sera ignorado."
    } else {
        AVISO "Certificado protegido por senha (use -Senhas ou rode sem -SoConsultar): $baseName"
    }
    return $null
}

function Instalar-Cert {
    param([string]$Caminho, [string]$Senha)
    $ext = [System.IO.Path]::GetExtension($Caminho).ToLower()
    try {
        if ($ext -in @(".pfx", ".p12")) {
            $flags = [System.Security.Cryptography.X509Certificates.X509KeyStorageFlags]::PersistKeySet -bor
                     [System.Security.Cryptography.X509Certificates.X509KeyStorageFlags]::UserKeySet
            $coll = New-Object System.Security.Cryptography.X509Certificates.X509Certificate2Collection
            $coll.Import($Caminho, $Senha, $flags)
            $store = New-Object System.Security.Cryptography.X509Certificates.X509Store("My", "CurrentUser")
            $store.Open("ReadWrite")
            $store.AddRange($coll)
            $store.Close()
            return $true
        } elseif ($ext -in @(".cer", ".crt")) {
            Import-Certificate -FilePath $Caminho -CertStoreLocation $STORE | Out-Null
            return $true
        }
    } catch {
        ERRO "Falha ao instalar: $_"
    }
    return $false
}

# ── INICIO ────────────────────────────────────────────────────────────────────
Escrever "`n=== INSTALAR CERTIFICADOS DIGITAIS ===" "White"
Escrever "Fonte  : $resolvedSource"
Escrever "Destino: $DestDir"
Escrever "Data   : $NOW`n"

Escrever "Varrendo: $resolvedSource"
$arquivos = @([System.IO.Directory]::GetFiles($resolvedSource, "*.*", [System.IO.SearchOption]::AllDirectories) |
    Where-Object { [System.IO.Path]::GetExtension($_).ToLower() -in $CERT_EXTS })

if ($arquivos.Count -eq 0) {
    AVISO "Nenhum certificado encontrado ($($CERT_EXTS -join ', '))."
    exit 0
}
OK "Encontrados: $($arquivos.Count) arquivo(s)"

if (-not $SoConsultar) {
    New-Item -ItemType Directory -Force -Path $DestDir  | Out-Null
    New-Item -ItemType Directory -Force -Path $INATIVOS | Out-Null
    OK "Pasta criada: $DestDir"
    OK "Pasta criada: $INATIVOS"
}

$resultados = [System.Collections.Generic.List[object]]::new()

foreach ($arquivo in $arquivos) {
    $nome        = [System.IO.Path]::GetFileName($arquivo)
    $relativo    = $arquivo.Substring($resolvedSource.Length).TrimStart('\')
    $cliente     = ($relativo -split '\\')[0]
    $clienteSafe = $cliente -replace '[<>:"/\\|?*]', '_'
    $nomeDestino = "${clienteSafe}__${nome}"

    Write-Host ""
    Escrever "  Arquivo: $nome"
    Escrever "  Cliente: $cliente" "DarkCyan"

    $interativo = -not $SoConsultar.IsPresent
    $senha = Resolver-Senha -Caminho $arquivo -Mapa $SenhasMap -Interativo $interativo

    $expiry = $null
    if ($null -ne $senha) { $expiry = Ler-Expiry -Caminho $arquivo -Senha $senha }

    $vencido   = ($null -ne $expiry) -and ($expiry -lt $NOW)
    $expiryStr = if ($null -ne $expiry) { $expiry.ToString("dd/MM/yyyy") } else { "desconhecida" }
    $status    = if ($null -eq $expiry) { "ERRO" } elseif ($vencido) { "VENCIDO" } else { "ATIVO" }

    $statusCor = switch ($status) { "ATIVO" { "Green" } "VENCIDO" { "Red" } default { "Yellow" } }
    Escrever "  Vence  : $expiryStr | Status: $status" $statusCor

    $resultado = [PSCustomObject]@{
        Cliente    = $cliente
        Arquivo    = $nome
        Vencimento = $expiryStr
        Status     = $status
        Instalado  = $false
    }

    if (-not $SoConsultar) {
        $pasta   = if ($vencido) { $INATIVOS } else { $DestDir }
        $destino = Join-Path $pasta $nomeDestino
        Copy-Item -LiteralPath $arquivo -Destination $destino -Force
        OK "Copiado -> $destino"

        if (-not $vencido -and $status -ne "ERRO" -and $null -ne $senha) {
            $ok = Instalar-Cert -Caminho $arquivo -Senha $senha
            $resultado.Instalado = $ok
            if ($ok) { OK "Instalado em: $STORE" }
        }
    }

    $resultados.Add($resultado)
}

Write-Host ""
Escrever "=== RESUMO ===" "White"
$ativos   = @($resultados | Where-Object { $_.Status -eq "ATIVO" })
$vencidos = @($resultados | Where-Object { $_.Status -eq "VENCIDO" })
$erros    = @($resultados | Where-Object { $_.Status -eq "ERRO" })

Write-Host "  Ativos   : $($ativos.Count)"   -ForegroundColor Green
Write-Host "  Vencidos : $($vencidos.Count)" -ForegroundColor Red
Write-Host "  Erros    : $($erros.Count)"    -ForegroundColor Yellow

if (-not $SoConsultar) {
    $instalados = @($resultados | Where-Object { $_.Instalado -eq $true })
    Write-Host "  Instalados: $($instalados.Count)" -ForegroundColor Cyan
}

Write-Host ""
$resultados | Format-Table Cliente, Arquivo, Vencimento, Status, Instalado -AutoSize