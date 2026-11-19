<#
.SYNOPSIS
  Instala a stack de eficiencia do Claude Code (context-mode + caveman) nesta maquina.

.DESCRIPTION
  Idempotente: pode rodar quantas vezes quiser. Faz, em ordem:
    1. Confere git, Claude Code e Node (context-mode exige Node >= 24.15.0).
    2. Atualiza o Node via winget se estiver abaixo do minimo (mantendo a major 24).
    3. Adiciona os marketplaces e instala os plugins em escopo de usuario.
    4. Mescla a permissao do MCP do context-mode em ~/.claude/settings.json (com backup).
    5. Roda o doctor do context-mode numa sessao headless.

  claude-mem fica de fora de proposito: telemetria ligada por padrao, daemon HTTP,
  captura de toda chamada de ferramenta e consumo extra da assinatura.

.EXAMPLE
  powershell -ExecutionPolicy Bypass -File .\setup-stack.ps1
  powershell -ExecutionPolicy Bypass -File .\setup-stack.ps1 -SkipCaveman -SkipDoctor
#>
[CmdletBinding()]
param(
    [switch]$SkipCaveman,
    [switch]$SkipNodeUpgrade,
    [switch]$SkipDoctor,
    # Atualiza plugins ja instalados para a ultima versao antes de seguir o fluxo normal.
    [switch]$Update
)

$ErrorActionPreference = 'Stop'

$MinNodeVersion   = [version]'24.15.0'
$NodeWingetId     = 'OpenJS.NodeJS.LTS'
$NodePinnedTarget = '24.22.1'
$ContextModePermission = 'mcp__plugin_context-mode_context-mode__*'

$Plugins = @(
    @{ Repo = 'mksglu/context-mode';   Id = 'context-mode@context-mode' }
)
if (-not $SkipCaveman) {
    $Plugins += @{ Repo = 'JuliusBrussee/caveman'; Id = 'caveman@caveman' }
}

function Write-Step([string]$Message) { Write-Host "`n==> $Message" -ForegroundColor Cyan }

function Assert-Command([string]$Name, [string]$Hint) {
    if (-not (Get-Command $Name -ErrorAction SilentlyContinue)) {
        throw "'$Name' nao encontrado no PATH. $Hint"
    }
}

function Get-NodeVersion {
    $node = Get-Command node -ErrorAction SilentlyContinue
    if (-not $node) { return $null }
    return [version]((& node --version).TrimStart('v'))
}

function Update-SessionPath {
    $env:Path = [Environment]::GetEnvironmentVariable('Path', 'Machine') + ';' +
                [Environment]::GetEnvironmentVariable('Path', 'User')
}

# --- 1. Pre-requisitos -------------------------------------------------------
Write-Step 'Conferindo pre-requisitos'
Assert-Command 'git'    'Instale o Git for Windows (o context-mode usa o Git Bash).'
$HasClaude = [bool](Get-Command claude -ErrorAction SilentlyContinue)
if (-not $HasClaude) {
    # Sem CLI no PATH, o Claude Code ainda pode existir embutido na extensao do VS Code ou no
    # app desktop. Os dois usam o mesmo ~/.claude, entao o binario embutido instala os plugins.
    $bundledClaude = @(
        (Join-Path $env:USERPROFILE '.vscode\extensions\anthropic.claude-code-*\resources\native-binary\claude.exe'),
        (Join-Path $env:APPDATA 'Claude\claude-code\*\*\claude.exe')
    ) | ForEach-Object { Get-Item $_ -ErrorAction SilentlyContinue } |
        Sort-Object LastWriteTime -Descending | Select-Object -First 1
    if ($bundledClaude) {
        Set-Alias -Name claude -Value $bundledClaude.FullName -Scope Script
        $HasClaude = $true
        Write-Host "Claude Code embutido: $($bundledClaude.FullName)"
    }
}
if ($HasClaude) { Write-Host "Claude Code: $(& claude --version)" }
else { Write-Host 'Claude Code: ausente - pulando a parte dele, seguindo com os outros agentes.' -ForegroundColor Yellow }

# --- 2. Node -----------------------------------------------------------------
$nodeVersion = Get-NodeVersion
if ($nodeVersion -and $nodeVersion -ge $MinNodeVersion) {
    Write-Host "Node: v$nodeVersion (ok)"
}
elseif ($SkipNodeUpgrade) {
    throw "Node v$nodeVersion abaixo do minimo v$MinNodeVersion e -SkipNodeUpgrade foi passado."
}
else {
    Write-Step "Node ausente ou abaixo de v$MinNodeVersion - instalando v$NodePinnedTarget via winget"
    Assert-Command 'winget' "Atualize o Node manualmente para >= v$MinNodeVersion (https://nodejs.org)."
    $wingetAction = if ($nodeVersion) { 'upgrade' } else { 'install' }
    & winget $wingetAction --id $NodeWingetId --version $NodePinnedTarget --silent `
        --accept-source-agreements --accept-package-agreements
    if ($LASTEXITCODE -ne 0) { throw "winget falhou (exit $LASTEXITCODE)." }
    Update-SessionPath
    $nodeVersion = Get-NodeVersion
    if (-not $nodeVersion -or $nodeVersion -lt $MinNodeVersion) {
        throw "Node continua abaixo do minimo apos o winget (v$nodeVersion). Abra um novo terminal e rode de novo."
    }
    Write-Host "Node: v$nodeVersion (atualizado)"
}

# --- 3. Plugins --------------------------------------------------------------
if ($Update) {
    Write-Step 'Atualizando plugins ja instalados'
    foreach ($plugin in $Plugins) {
        $marketplace = ($plugin.Id -split '@')[1]
        if ($HasClaude) {
            & claude plugin marketplace update $marketplace
            & claude plugin update $plugin.Id
        }
        if (Get-Command openclaude -ErrorAction SilentlyContinue) {
            & openclaude plugin marketplace update $marketplace
            & openclaude plugin update $plugin.Id
        }
    }
    if (Get-Command codex -ErrorAction SilentlyContinue) { & codex plugin marketplace upgrade context-mode }
    # O servidor MCP do Codex e do Antigravity vem do pacote npm global.
    if (Get-Command npm -ErrorAction SilentlyContinue) { & npm i -g context-mode@latest }
}

foreach ($plugin in $(if ($HasClaude) { $Plugins } else { @() })) {
    Write-Step "Instalando $($plugin.Id)"
    & claude plugin marketplace add $plugin.Repo
    # "ja existe" devolve erro; a instalacao abaixo e quem decide se deu certo.
    & claude plugin install $plugin.Id
    if ($LASTEXITCODE -ne 0) { throw "Falha ao instalar $($plugin.Id)." }
}

# Fonte do caveman para os outros agentes: o clone do Claude Code, ou um clone proprio sem ele.
$CavemanRoot = Join-Path $env:USERPROFILE '.claude\plugins\marketplaces\caveman'
if (-not $SkipCaveman -and -not (Test-Path (Join-Path $CavemanRoot 'installer\install.js'))) {
    $CavemanRoot = Join-Path $env:LOCALAPPDATA 'setup-stack\caveman'
    if (-not (Test-Path (Join-Path $CavemanRoot 'installer\install.js'))) {
        Write-Step 'Clonando o caveman (sem Claude Code nesta maquina)'
        & git clone --depth 1 https://github.com/JuliusBrussee/caveman.git $CavemanRoot
        if ($LASTEXITCODE -ne 0) { throw 'Falha ao clonar o caveman.' }
    }
}

# --- 3b. Outros agentes (so os que existirem na maquina) --------------------
function Test-Agent([string]$Name) { [bool](Get-Command $Name -ErrorAction SilentlyContinue) }
function Backup-Once([string]$Path) {
    $backup = "$Path.bak-setup-stack"
    if ((Test-Path $Path) -and -not (Test-Path $backup)) { Copy-Item $Path $backup }
}
$agentFailures = @()

if (Test-Agent 'openclaude') {
    Write-Step 'OpenClaude: mesmos plugins do Claude Code'
    Backup-Once (Join-Path $env:USERPROFILE '.openclaude\settings.json')
    $installedPlugins = (& openclaude plugin list) -join "`n"
    foreach ($plugin in $Plugins) {
        if ($installedPlugins -match [regex]::Escape($plugin.Id)) { Write-Host "$($plugin.Id) ja instalado."; continue }
        & openclaude plugin marketplace add $plugin.Repo
        & openclaude plugin install $plugin.Id
        if ($LASTEXITCODE -ne 0) { $agentFailures += "openclaude: $($plugin.Id)" }
    }
}

if (Test-Agent 'codex') {
    Write-Step 'Codex: context-mode (plugin + hook file)'
    Backup-Once (Join-Path $env:USERPROFILE '.codex\hooks.json')
    Backup-Once (Join-Path $env:USERPROFILE '.codex\config.toml')
    & codex plugin marketplace add mksglu/context-mode
    & codex plugin add context-mode@context-mode
    if ($LASTEXITCODE -ne 0) { $agentFailures += 'codex: plugin context-mode' }
    # O hook file do Codex e escrito pelo CLI global do context-mode, nao pelo plugin.
    & npm i -g context-mode
    & context-mode setup --agents codex --yes
    if ($LASTEXITCODE -ne 0) { $agentFailures += 'codex: context-mode setup' }

    if (-not $SkipCaveman) {
        Write-Step 'Codex: caveman (skills + hook SessionStart)'
        # Usa o instalador do clone que o Claude Code ja baixou, em vez de "npx github:...".
        $cavemanInstaller = Join-Path $CavemanRoot 'installer\install.js'
        if (Test-Path $cavemanInstaller) {
            & node $cavemanInstaller --only codex --non-interactive --no-color
            if ($LASTEXITCODE -ne 0) { $agentFailures += 'codex: caveman' }
        }
        else { $agentFailures += 'codex: caveman (clone do marketplace nao encontrado)' }

        # O hook do caveman so roda depois de aprovado em /hooks; a regra no AGENTS.md
        # global garante a ativacao mesmo sem essa aprovacao.
        $ruleScript = @'
const fs = require('fs');
const [target, source] = process.argv.slice(2);
const BEGIN = '<!-- caveman:begin (setup-stack) -->', END = '<!-- caveman:end -->';
const current = fs.existsSync(target) ? fs.readFileSync(target, 'utf8') : '';
if (current.includes(BEGIN)) { console.log('Regra do caveman ja esta no AGENTS.md.'); process.exit(0); }
if (!fs.existsSync(source)) { console.error('Regra do caveman nao encontrada: ' + source); process.exit(1); }
if (current) fs.copyFileSync(target, target + '.bak-setup-stack');
const block = BEGIN + '\n' + fs.readFileSync(source, 'utf8').trim() + '\n' + END + '\n';
fs.writeFileSync(target, (current ? current.replace(/\s*$/, '\n\n') : '') + block, 'utf8');
console.log('Regra do caveman gravada no AGENTS.md.');
'@
        $ruleFile = Join-Path $env:TEMP 'setup-stack-codex-rule.cjs'
        [IO.File]::WriteAllText($ruleFile, $ruleScript)
        & node $ruleFile (Join-Path $env:USERPROFILE '.codex\AGENTS.md') `
            (Join-Path $CavemanRoot 'src\rules\caveman-activate.md')
        if ($LASTEXITCODE -ne 0) { $agentFailures += 'codex: regra do caveman no AGENTS.md' }
        Remove-Item $ruleFile -Force
    }
    # Regra global de uso das skills: as skills da Master sao neutras de plataforma, e este
    # bloco diz ao Codex como le-las (ferramentas dele, sem a ferramenta Skill do Claude).
    Write-Step 'Codex: regra de uso das skills no AGENTS.md'
    $skillsRuleScript = @'
const fs = require('fs');
const target = process.argv[2];
const BEGIN = '<!-- uso-das-skills:begin (setup-stack) -->', END = '<!-- uso-das-skills:end -->';
const TEXT = "## Uso das skills\n\nAs instru\u00e7\u00f5es do usu\u00e1rio prevalecem sobre as conven\u00e7\u00f5es de qualquer skill. Aplique somente as etapas pertinentes ao pedido e respeite autoriza\u00e7\u00f5es j\u00e1 dadas, inclusive limites de somente leitura ou gest\u00e3o de Jira. Carregar uma skill n\u00e3o autoriza implementar c\u00f3digo, publicar mensagens, mudar infraestrutura ou executar integra\u00e7\u00f5es adicionais.\n\nUse as ferramentas dispon\u00edveis na sess\u00e3o: `rg` para buscas, `rg --files` para invent\u00e1rio e `apply_patch` ou edi\u00e7\u00e3o de arquivos para altera\u00e7\u00f5es. Refer\u00eancias relativas partem da pasta da skill. Ao citar outra skill, leia o `SKILL.md` dela; n\u00e3o h\u00e1 uma ferramenta gen\u00e9rica `Skill` obrigat\u00f3ria. No Windows, use PowerShell ou um Bash dispon\u00edvel explicitamente, sem misturar sintaxes. Apresente decis\u00f5es e evid\u00eancias de forma concisa.";
const current = fs.existsSync(target) ? fs.readFileSync(target, 'utf8') : '';
if (current.includes(BEGIN) || /^## Uso das skills\s*$/m.test(current)) { console.log('Regra de uso das skills ja esta no AGENTS.md.'); process.exit(0); }
if (current && !fs.existsSync(target + '.bak-setup-stack')) fs.copyFileSync(target, target + '.bak-setup-stack');
const block = BEGIN + '\n' + TEXT + '\n' + END + '\n';
fs.writeFileSync(target, (current ? current.replace(/\s*$/, '\n\n') : '') + block, 'utf8');
console.log('Regra de uso das skills gravada no AGENTS.md.');
'@
    $skillsRuleFile = Join-Path $env:TEMP 'setup-stack-codex-skills-rule.cjs'
    [IO.File]::WriteAllText($skillsRuleFile, $skillsRuleScript)
    & node $skillsRuleFile (Join-Path $env:USERPROFILE '.codex\AGENTS.md')
    if ($LASTEXITCODE -ne 0) { $agentFailures += 'codex: regra de uso das skills no AGENTS.md' }
    Remove-Item $skillsRuleFile -Force
    Write-Host 'Codex: na primeira sessao, rode /hooks e confie nos hooks novos.' -ForegroundColor Yellow
}

# Antigravity: so caveman. O context-mode 2.x lista o Antigravity como host nao suportado.
if (-not $SkipCaveman) {
    $cavemanInstaller = Join-Path $CavemanRoot 'installer\install.js'
    $antigravityTargets = @()
    # Antigravity 2.0 le skills de ~/.gemini/config/skills; o CLI (agy) recebe um plugin proprio.
    if (Test-Path (Join-Path $env:USERPROFILE '.gemini\config\skills')) { $antigravityTargets += 'antigravity-2' }
    if (Test-Agent 'agy') { $antigravityTargets += 'antigravity-cli' }
    foreach ($target in $antigravityTargets) {
        Write-Step "Antigravity: caveman ($target)"
        if (-not (Test-Path $cavemanInstaller)) { $agentFailures += "${target}: clone do caveman nao encontrado"; continue }
        & node $cavemanInstaller --only $target --non-interactive --no-color
        if ($LASTEXITCODE -ne 0) { $agentFailures += "${target}: caveman" }
    }
}

# Antigravity 2.0 nao tem hooks: a carga automatica vem do mcp_config.json (context-mode,
# so as tools, sem interceptacao) e de uma regra global em ~/.gemini/GEMINI.md (caveman).
$antigravityConfigDir = Join-Path $env:USERPROFILE '.gemini\config'
if (Test-Path $antigravityConfigDir) {
    Write-Step 'Antigravity 2.0: carga automatica (MCP do context-mode + regra do caveman)'
    $npmRoot = (& npm root -g).Trim()
    $contextModeServer = Join-Path $npmRoot 'context-mode\server.mjs'
    if (-not (Test-Path $contextModeServer)) { & npm i -g context-mode }
    $cavemanRule = Join-Path $CavemanRoot 'src\rules\caveman-activate.md'
    $autoloadScript = @'
const fs = require('fs');
const [mcpFile, server, rulesFile, ruleSource, withCaveman] = process.argv.slice(2);
const raw = fs.existsSync(mcpFile) ? fs.readFileSync(mcpFile, 'utf8').trim() : '';
const mcp = raw ? JSON.parse(raw) : {};
mcp.mcpServers = mcp.mcpServers || {};
if (!mcp.mcpServers['context-mode']) {
  if (raw) fs.copyFileSync(mcpFile, mcpFile + '.bak-setup-stack');
  mcp.mcpServers['context-mode'] = { command: process.execPath, args: [server] };
  fs.writeFileSync(mcpFile, JSON.stringify(mcp, null, 2) + '\n', 'utf8');
  console.log('context-mode adicionado ao mcp_config.json.');
} else console.log('context-mode ja esta no mcp_config.json.');
if (withCaveman === '1') {
  const BEGIN = '<!-- caveman:begin (setup-stack) -->', END = '<!-- caveman:end -->';
  const current = fs.existsSync(rulesFile) ? fs.readFileSync(rulesFile, 'utf8') : '';
  if (current.includes(BEGIN)) console.log('Regra do caveman ja esta no GEMINI.md.');
  else if (!fs.existsSync(ruleSource)) { console.error('Regra do caveman nao encontrada: ' + ruleSource); process.exit(1); }
  else {
    if (current) fs.copyFileSync(rulesFile, rulesFile + '.bak-setup-stack');
    const block = BEGIN + '\n' + fs.readFileSync(ruleSource, 'utf8').trim() + '\n' + END + '\n';
    fs.writeFileSync(rulesFile, (current ? current.replace(/\s*$/, '\n\n') : '') + block, 'utf8');
    console.log('Regra do caveman gravada no GEMINI.md.');
  }
}
'@
    $autoloadFile = Join-Path $env:TEMP 'setup-stack-antigravity.cjs'
    [IO.File]::WriteAllText($autoloadFile, $autoloadScript)
    $withCaveman = if ($SkipCaveman) { '0' } else { '1' }
    & node $autoloadFile (Join-Path $antigravityConfigDir 'mcp_config.json') $contextModeServer `
        (Join-Path $env:USERPROFILE '.gemini\GEMINI.md') $cavemanRule $withCaveman
    if ($LASTEXITCODE -ne 0) { $agentFailures += 'antigravity-2: carga automatica' }
    Remove-Item $autoloadFile -Force
}

# --- 4. settings.json --------------------------------------------------------
if ($HasClaude) {
Write-Step 'Mesclando permissao do context-mode em ~/.claude/settings.json'
$settingsPath = Join-Path $env:USERPROFILE '.claude\settings.json'
# A mescla roda no Node: o ConvertTo-Json do PowerShell 5.1 corrompe acentos e reformata o arquivo.
$mergeScript = @'
const fs = require('fs');
const [file, permission] = process.argv.slice(2);
const settings = fs.existsSync(file) ? JSON.parse(fs.readFileSync(file, 'utf8')) : {};
settings.permissions = settings.permissions || {};
const allow = settings.permissions.allow = settings.permissions.allow || [];
if (allow.includes(permission)) { console.log('Permissao ja presente - nada a fazer.'); process.exit(0); }
if (fs.existsSync(file)) fs.copyFileSync(file, file + '.bak-setup-stack');
allow.push(permission);
fs.writeFileSync(file, JSON.stringify(settings, null, 2) + '\n', 'utf8');
console.log('Permissao adicionada (backup em settings.json.bak-setup-stack).');
'@
$mergeFile = Join-Path $env:TEMP 'setup-stack-merge.cjs'
[IO.File]::WriteAllText($mergeFile, $mergeScript)
& node $mergeFile $settingsPath $ContextModePermission
$mergeExit = $LASTEXITCODE
Remove-Item $mergeFile -Force
if ($mergeExit -ne 0) { throw 'Falha ao mesclar o settings.json.' }

# --- 5. Validacao ------------------------------------------------------------
Write-Step 'Plugins instalados'
& claude plugin list | Select-String -Context 0,3 'context-mode@|caveman@'

if (-not $SkipDoctor) {
    Write-Step 'Rodando o doctor do context-mode (sessao headless, gasta alguns tokens)'
    & claude -p 'Chame a tool ctx_doctor do context-mode e devolva a saida dela na integra, sem comentarios.' --model haiku
}
}

if ($agentFailures) {
    Write-Host "`nFalhas nos outros agentes:" -ForegroundColor Red
    $agentFailures | ForEach-Object { Write-Host "  - $_" -ForegroundColor Red }
    exit 2
}
Write-Host "`nPronto. Abra sessoes NOVAS dos agentes para os hooks carregarem." -ForegroundColor Green
