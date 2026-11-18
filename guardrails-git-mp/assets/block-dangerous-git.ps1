# Hook universal (Antigravity + Claude Code) em PowerShell para bloquear comandos git destrutivos no Windows
$ErrorActionPreference = 'SilentlyContinue'
$raw = [Console]::In.ReadToEnd()
if ([string]::IsNullOrWhiteSpace($raw)) { exit 0 }

try { $payload = $raw | ConvertFrom-Json } catch { exit 0 }

$isAgy = ($null -ne $payload.toolCall)
$cmd = if ($isAgy) { [string]$payload.toolCall.args.CommandLine } else { [string]$payload.tool_input.command }

$patterns = @(
    'git\s+push',
    'git\s+reset\s+--hard',
    'git\s+clean\s+-fd',
    'git\s+clean\s+-f',
    'git\s+branch\s+-D',
    'git\s+checkout\s+\.',
    'git\s+restore\s+\.',
    'push\s+--force',
    'reset\s+--hard'
)

foreach ($p in $patterns) {
    if ($cmd -match $p) {
        $msg = "BLOCKED: '$cmd' matches dangerous pattern '$p'. The user has prevented you from doing this."
        if ($isAgy) {
            @{ decision = 'deny'; reason = $msg } | ConvertTo-Json -Compress
            exit 0
        } else {
            [Console]::Error.WriteLine($msg)
            exit 2
        }
    }
}

if ($isAgy) {
    Write-Output '{"decision":"allow"}'
}
exit 0
