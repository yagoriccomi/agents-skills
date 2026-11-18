# Embute imagens de evidência visual abaixo da última linha usada de abas de evidência. Idempotente (apaga EVID_* antes).
# Mapa JSON: [ { "prefixo": "R1 ", "titulo": "...", "imagens": ["C:\\...png", ...] } ]
# Backup em BAK\; recusa com "~$".
param([Parameter(Mandatory)] [string]$Planilha, [Parameter(Mandatory)] [string]$Mapa)
$ErrorActionPreference = "Stop"; trap { "ERRO linha " + $_.InvocationInfo.ScriptLineNumber + " :: " + $_.Exception.Message; break }
$arq = (Resolve-Path -LiteralPath $Planilha).Path; $dir = Split-Path $arq; $nomeArq = Split-Path $arq -Leaf
if (Test-Path -LiteralPath (Join-Path $dir ('~$' + $nomeArq))) { throw "A planilha está aberta no Excel — feche antes de editar." }
$itens = Get-Content -LiteralPath $Mapa -Raw -Encoding UTF8 | ConvertFrom-Json
New-Item -ItemType Directory -Force -Path (Join-Path $dir 'BAK') | Out-Null
$bak = Join-Path $dir ("BAK\{0}_{1}.bak{2}" -f [IO.Path]::GetFileNameWithoutExtension($nomeArq), (Get-Date -Format 'yyyyMMdd_HHmmss'), [IO.Path]::GetExtension($nomeArq))
Copy-Item -LiteralPath $arq -Destination $bak; "backup: $bak"
$xl = New-Object -ComObject Excel.Application
$xl.Visible = $false; $xl.DisplayAlerts = $false; $xl.AutomationSecurity = 3; $xl.ScreenUpdating = $false; $xl.EnableEvents = $false
for ($t = 0; $t -lt 60; $t++) { try { if ($xl.Ready) { break } } catch {}; Start-Sleep -Milliseconds 500 }; Start-Sleep -Seconds 4
function Tenta([scriptblock]$b) { for ($i = 0; $i -lt 25; $i++) { try { & $b; return } catch { Start-Sleep -Seconds 3 } }; & $b }
$wb = $null; $ok = $false
try {
  $null = $xl.Workbooks.Open($arq)
  for ($k = 0; $k -lt 120; $k++) { try { $wb = $xl.Workbooks.Item($nomeArq); if ($wb.Worksheets.Count -gt 0) { break } } catch {}; Start-Sleep -Milliseconds 500 }
  Start-Sleep -Seconds 3
  foreach ($it in $itens) {
    $aba = $null; foreach ($s in $wb.Worksheets) { if ($s.Name.StartsWith($it.prefixo)) { $aba = $s } }
    if (-not $aba) { "SEM ABA para '" + $it.prefixo + "'"; continue }
    Tenta { $script:antigas = @(); foreach ($sh in $aba.Shapes) { if ($sh.Name -like 'EVID_*') { $script:antigas += $sh.Name } } }
    foreach ($n in $antigas) { Tenta { $aba.Shapes.Item($n).Delete() } }
    Tenta { $script:ult = $aba.UsedRange.Row + $aba.UsedRange.Rows.Count - 1 }
    # se já houve título de evidência visual numa rodada anterior, reaproveita a linha dele
    $linhaTit = $ult + 2
    for ($r = 1; $r -le $ult; $r++) { $v = ''; try { $v = [string]$aba.Cells.Item($r, 1).Value2 } catch {}; if ($v.StartsWith('EVIDÊNCIA VISUAL')) { $linhaTit = $r; break } }
    Tenta { $c = $aba.Cells.Item($linhaTit, 1); $c.Value2 = $it.titulo; $c.Font.Bold = $true; $c.Font.Size = 12; $c.Font.Color = 0x6B3618 }
    Tenta { $script:larg = $aba.Range("A1:H1").Width }
    Tenta { $script:top = $aba.Cells.Item($linhaTit + 1, 1).Top }
    $i = 0
    foreach ($img in $it.imagens) {
      $i++
      Tenta { $script:p = $aba.Shapes.AddPicture($img, 0, -1, 2, $script:top, -1, -1) }
      Tenta { $p.LockAspectRatio = -1; $p.Width = [Math]::Min($larg - 4, 760); $p.Name = "EVID_$i"; $p.Placement = 2 }
      $script:top = $p.Top + $p.Height + 14
    }
    "[" + $aba.Name + "] " + $it.imagens.Count + " imagem(ns) na linha " + ($linhaTit + 1)
  }
  $ok = $true
} finally {
  if ($wb) { if ($ok) { for ($t = 0; $t -lt 30; $t++) { try { $wb.Save(); break } catch { Start-Sleep -Seconds 3 } } }; for ($t = 0; $t -lt 10; $t++) { try { $wb.Close($false); break } catch { Start-Sleep -Seconds 2 } } }
  try { $xl.Quit() } catch {}; try { [void][Runtime.InteropServices.Marshal]::ReleaseComObject($xl) } catch {}
}
