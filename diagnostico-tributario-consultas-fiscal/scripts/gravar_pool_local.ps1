# Grava um lote de achados na planilha do POOL ("Projeto NNN - ... - Planilha de Cálculo das
# Oportunidades e Riscos.xlsx") pelo Excel aberto por COM.
#
# POR QUE ASSIM: a aba "Oportunidades e Riscos" tem listas suspensas e PROCV para o Catálogo que o
# app do pool relê no upload; o openpyxl perde validações e estilos. Mesmas travas do
# gravar_sumario.ps1: recusa com o arquivo aberto ("~$") e faz backup em BAK\ antes.
#
# Lote (JSON, UTF-8):
#   evs:    [{"nome": "O1 - Revenda"}] — abas de evidência copiadas do xlsx temporário (substituem a de
#           mesmo nome), sempre depois das abas do modelo, que não podem mudar de nome;
#   linhas: [{"item": <rótulo exato do Catálogo, "PC-035 — ...">, "tipo": "Oportunidade"|"Risco",
#            "esfera": "Administrativo"|"Judicial", "sit": <Situação Identificada>, "valor": <número>,
#            "risco": "Baixo"|"Médio"|"Alto", "rec": <Recomendação>, "ev": <nome da aba>}]
#           — atualiza a linha do mesmo item (coluna B), senão usa a primeira linha vazia (6 a 55).
#   periodo: opcional, texto para "Período de Apuração" (B3), ex. "10/2021 a 08/2026".
#
# Uso:
#   pwsh -File scripts/diagnostico/gravar_pool.ps1 -Planilha "<...>\Projeto 401 - ....xlsx" -Lote lote.json -Evidencias ev.xlsx
param(
  [Parameter(Mandatory)] [string]$Planilha,
  [Parameter(Mandatory)] [string]$Lote,
  [string]$Evidencias
)
$ErrorActionPreference = "Stop"; trap { "ERRO linha " + $_.InvocationInfo.ScriptLineNumber + ": " + $_.InvocationInfo.Line.Trim() + " :: " + $_.Exception.Message; break }

$arq = (Resolve-Path -LiteralPath $Planilha).Path
$dir = Split-Path $arq
$nomeArq = Split-Path $arq -Leaf
$L = Get-Content -Raw -Encoding utf8 -LiteralPath $Lote | ConvertFrom-Json
if (Test-Path -LiteralPath (Join-Path $dir ('~$' + $nomeArq))) { throw "A planilha está aberta no Excel — feche antes de gravar." }
if (@($L.evs).Count -gt 0 -and -not $Evidencias) { throw "O lote tem abas de evidência: informe -Evidencias <xlsx temporário>." }

New-Item -ItemType Directory -Force -Path (Join-Path $dir 'BAK') | Out-Null
$bak = Join-Path $dir ("BAK\{0}_{1}.bak{2}" -f [IO.Path]::GetFileNameWithoutExtension($nomeArq), (Get-Date -Format 'yyyyMMdd_HHmmss'), [IO.Path]::GetExtension($nomeArq))
Copy-Item -LiteralPath $arq -Destination $bak
"backup: $bak"

$xl = New-Object -ComObject Excel.Application
$xl.Visible = $false; $xl.DisplayAlerts = $false; $xl.AutomationSecurity = 3; $xl.ScreenUpdating = $false; $xl.EnableEvents = $false
$wb = $null; $ok = $false
try {
  $null = $xl.Workbooks.Open($arq)
  for ($k = 0; $k -lt 120; $k++) { try { $wb = $xl.Workbooks.Item($nomeArq); if ($wb.Worksheets.Count -gt 0) { break } } catch {}; Start-Sleep -Milliseconds 500 }
  $ws = $wb.Worksheets.Item('Oportunidades e Riscos')
  if ($L.periodo) { $ws.Range('B3').Value2 = [string]$L.periodo }

  if (@($L.evs).Count -gt 0) {
    $evx = (Resolve-Path -LiteralPath $Evidencias).Path
    $nomeEv = Split-Path $evx -Leaf
    $null = $xl.Workbooks.Open($evx)
    for ($k = 0; $k -lt 60; $k++) { try { $src = $xl.Workbooks.Item($nomeEv); if ($src.Worksheets.Count -gt 0) { break } } catch {}; Start-Sleep -Milliseconds 500 }
    foreach ($e in $L.evs) {
      foreach ($s in @($wb.Worksheets)) { if ($s.Name -eq [string]$e.nome) { $s.Delete() } }
      $src.Worksheets.Item([string]$e.nome).Copy([Type]::Missing, $wb.Worksheets.Item($wb.Worksheets.Count))
      # a faixa "Voltar" do módulo de evidência aponta para o Sumário; aqui volta para a aba do pool
      $nova = $wb.Worksheets.Item([string]$e.nome)
      $nova.Range('A3').Hyperlinks.Delete()
      $null = $nova.Hyperlinks.Add($nova.Range('A3'), '', "'Oportunidades e Riscos'!A1", 'Voltar', '← Voltar a Oportunidades e Riscos')
      "$($e.nome): copiada"
    }
    $src.Close($false)
  }

  foreach ($Ln in @($L.linhas)) {
    if (-not $Ln) { continue }
    $r = $null
    # cópia local (Projeto 404): casa pelo item E pela aba de evidência do hiperlink da coluna F, para o mesmo
    # item do Catálogo poder ocupar mais de uma linha (R1 e R4 são PC-142)
    for ($i = 6; $i -le 55; $i++) {
      if ([string]$ws.Cells.Item($i, 2).Value2 -ne [string]$Ln.item) { continue }
      $hl = $ws.Cells.Item($i, 6).Hyperlinks
      if (-not $Ln.ev -or ($hl.Count -gt 0 -and $hl.Item(1).SubAddress -eq "'$($Ln.ev)'!A1")) { $r = $i; break }
    }
    if (-not $r) { for ($i = 6; $i -le 55; $i++) { if ([string]::IsNullOrWhiteSpace([string]$ws.Cells.Item($i, 2).Value2)) { $r = $i; break } } }
    if (-not $r) { throw "Sem linha livre entre 6 e 55." }
    $ws.Cells.Item($r, 2).Value2 = [string]$Ln.item
    $ws.Cells.Item($r, 4).Value2 = [string]$Ln.tipo
    $ws.Cells.Item($r, 5).Value2 = [string]$Ln.esfera
    $ws.Cells.Item($r, 6).Value2 = [string]$Ln.sit
    $ws.Cells.Item($r, 8).Value2 = [double]$Ln.valor
    $ws.Cells.Item($r, 9).Value2 = [string]$Ln.risco
    $ws.Cells.Item($r, 10).Value2 = [string]$Ln.rec
    $ws.Cells.Item($r, 6).Hyperlinks.Delete()
    if ($Ln.ev) { $null = $ws.Hyperlinks.Add($ws.Cells.Item($r, 6), '', "'$($Ln.ev)'!A1", 'Ver evidência', [string]$Ln.sit) }
    "linha $r | $($Ln.tipo) | $($Ln.item) | escopo " + $ws.Cells.Item($r, 3).Text
  }
  $ws.Activate()
  $ok = $true
} finally {
  if ($wb) { if ($ok) { $wb.Save() }; $wb.Close($false) }
  $xl.Quit(); [void][Runtime.InteropServices.Marshal]::ReleaseComObject($xl)
}
