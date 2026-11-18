# Padrão de evidência do Diego: aba só com a dinâmica, sobre base oculta dentro do próprio arquivo, com link de volta ao Sumário.
#
# O arquivo tem de estar na pasta `2. Diagnóstico`: a extração abre as consultas pelo vínculo relativo das dinâmicas.
# Recusa com o arquivo aberto (~$), faz backup em BAK\ e só salva se não houver erro.
#
# Uso: pwsh -File evidencia_base_interna.ps1 -Arquivo "<...>.xlsm|xlsx" -Mapa mapa.json [-CorteAntes 2021-11-01]
#            [-AbaSumario "Sumário Executivo"] [-ColSituacao E] [-ColValor F]
# Mapa (uma entrada por base; aba com duas consultas leva duas entradas):
#   [{"aba":"Op1. Revenda", "dinamicas":["865 Revenda NCM","865 Revenda Fornecedor"], "base":"Base Op1", "tabela":"BaseOp1",
#     "origem_aba":"Op1",            // opcional: aba oculta de detalhamento já existente; sem ela, extrai pelo total da 1ª dinâmica
#     "coluna_periodo":"dt_ini",     // opcional: por padrão procura dt_ini ou Período
#     "linha_sumario":12,            // opcional: refaz o link da Situação Identificada e grava o valor abaixo na coluna de valor
#     "valor":"E7"}]                 // células somadas com + (ex.: "O6+AF6")
param(
  [Parameter(Mandatory)] [string]$Arquivo,
  [Parameter(Mandatory)] [string]$Mapa,
  [string]$CorteAntes = '',
  [string]$AbaSumario = 'Sumário Executivo',
  [string]$ColSituacao = 'E',
  [string]$ColValor = 'F'
)
$ErrorActionPreference = 'Stop'
# Tenta: repete enquanto o Excel está ocupado. Atenção: devolver um Range por aqui desenrola as células; leia .Address dentro do bloco.
function Tenta([scriptblock]$__bloco){ for($__t=0;$__t -lt 600;$__t++){ try{ return & $__bloco }catch{ if("$_" -match '0x8001010A|0x80010001|rejeitada|ocupad'){Start-Sleep -Milliseconds 500}else{throw} } }; throw 'timeout do Excel' }
function Detalha($celula){ [void][System.__ComObject].InvokeMember('ShowDetail',[Reflection.BindingFlags]::SetProperty,$null,$celula,@($true)) }
function CelulaTotal($pivot){ $ad=[string](Tenta{$pivot.DataBodyRange.Address($false,$false)}); $m=[regex]::Match($ad,'^([A-Z]+)[0-9]+:[A-Z]+([0-9]+)$'); $m.Groups[1].Value+$m.Groups[2].Value }

$arq=(Resolve-Path -LiteralPath $Arquivo).Path; $dir=Split-Path $arq; $nomeArq=Split-Path $arq -Leaf
if(Test-Path -LiteralPath (Join-Path $dir ('~$'+$nomeArq))){ throw 'O arquivo está aberto no Excel: feche antes de gravar.' }
$entradas=Get-Content -Raw -Encoding utf8 -LiteralPath $Mapa | ConvertFrom-Json
New-Item -ItemType Directory -Force -Path (Join-Path $dir 'BAK') | Out-Null
$bak=Join-Path $dir ("BAK\{0}_{1}.bak{2}" -f [IO.Path]::GetFileNameWithoutExtension($nomeArq),(Get-Date -Format 'yyyyMMdd_HHmmss'),[IO.Path]::GetExtension($nomeArq))
Copy-Item -LiteralPath $arq -Destination $bak; "backup: $bak"
$serial=if($CorteAntes){ ([datetime]$CorteAntes).ToOADate() }else{ 0 }

# PID da instância COM pela janela dela (Hwnd). Nunca por lista de processos: a diferença "antes/depois" pega também o Excel de outra sessão aberto no mesmo instante.
if(-not ('Montar.Win32' -as [type])){Add-Type -Namespace Montar -Name Win32 -MemberDefinition '[DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr hWnd, out uint lpdwProcessId);'}
function ExcelDaInstancia($excel){
  try{
    $p=[uint32]0;$h=[IntPtr][int64]$excel.Hwnd
    if($h -eq [IntPtr]::Zero -or [Montar.Win32]::GetWindowThreadProcessId($h,[ref]$p) -eq 0 -or $p -eq 0){return $null}
    $proc=Get-Process -Id ([int]$p) -ErrorAction Stop
    if($proc.ProcessName -ne 'EXCEL'){return $null}
    return [pscustomobject]@{Id=[int]$p;Inicio=$proc.StartTime}
  }catch{return $null}
}
# Só encerra o processo comprovadamente desta instância: mesmo PID e mesma hora de início (o sistema pode reusar o PID).
function EncerrarExcel($alvo){
  if(-not $alvo){return}
  $proc=Get-Process -Id $alvo.Id -ErrorAction SilentlyContinue
  if($proc -and $proc.ProcessName -eq 'EXCEL' -and $proc.StartTime -eq $alvo.Inicio){Stop-Process -Id $alvo.Id -Force -ErrorAction SilentlyContinue}
}
$xl=New-Object -ComObject Excel.Application
$meuExcel=ExcelDaInstancia $xl;if(-not $meuExcel){"[AVISO] Excel desta montagem de evidência não identificado pela janela: se ele não fechar sozinho, não será encerrado à força."}
foreach($__p in @('Visible','DisplayAlerts','EnableEvents','AskToUpdateLinks')){ Tenta{$xl.$__p=$false}|Out-Null }; Tenta{$xl.AutomationSecurity=3}|Out-Null
$wb=$null
try{
  Tenta{ $null=$xl.Workbooks.Open($arq,0) }|Out-Null
  for($k=0;$k -lt 600;$k++){ try{ $wb=$xl.Workbooks.Item($nomeArq); if($wb.Worksheets.Count -gt 0){break} }catch{}; Start-Sleep -Milliseconds 500 }
  Tenta{$xl.ScreenUpdating=$false}|Out-Null

  foreach($e in $entradas){
    $ws=Tenta{$wb.Worksheets.Item([string]$e.aba)}
    $pt0=Tenta{$ws.PivotTables([string]$e.dinamicas[0])}
    # 1. base: aba já existente ou extraída pelo total
    if($e.origem_aba){ $sh=Tenta{$wb.Worksheets.Item([string]$e.origem_aba)} }
    else{
      Tenta{$pt0.RefreshTable()}|Out-Null
      $cel=Tenta{$ws.Range((CelulaTotal $pt0))}; Detalha $cel; $sh=Tenta{$xl.ActiveSheet}
    }
    if((Tenta{$sh.Name}) -ne [string]$e.base){ Tenta{$sh.Name=[string]$e.base}|Out-Null }
    $lo=Tenta{$sh.ListObjects.Item(1)}; Tenta{$lo.Name=[string]$e.tabela}|Out-Null
    # 2. corte pela competência: ordena e apaga o bloco inicial de uma vez
    $fora=0
    if($serial){
      $cabs=@(Tenta{$lo.HeaderRowRange.Value2})
      $cn=if($e.coluna_periodo){[string]$e.coluna_periodo}else{ $cabs | Where-Object { $_ -in 'dt_ini','Período' } | Select-Object -First 1 }
      if(-not $cn){ throw "$($e.base): informe coluna_periodo" }
      $vals=@(Tenta{$lo.ListColumns.Item($cn).DataBodyRange.Value2})
      foreach($v in $vals){ if($v -is [double] -and $v -lt $serial){$fora++} elseif($v -is [string] -and [datetime]::TryParse($v,[ref]([datetime]::MinValue)) -and ([datetime]$v) -lt [datetime]$CorteAntes){$fora++} }
      if($fora -gt 0){
        Tenta{$lo.Sort.SortFields.Clear()}|Out-Null
        Tenta{ $null=$lo.Sort.SortFields.Add($lo.ListColumns.Item($cn).Range,0,1) }|Out-Null
        Tenta{$lo.Sort.Header=1}|Out-Null; Tenta{$lo.Sort.Apply()}|Out-Null
        $ad=[string](Tenta{$lo.DataBodyRange.Address($false,$false)}); $m=[regex]::Match($ad,'^([A-Z]+)([0-9]+):([A-Z]+)([0-9]+)$')
        $ini=[int]$m.Groups[2].Value; $fim=$ini+$fora-1
        Tenta{ $null=$sh.Range("$($m.Groups[1].Value)$ini`:$($m.Groups[3].Value)$fim").Delete(-4162) }|Out-Null
      }
    }
    "$($e.base): tabela $($e.tabela) | antes do corte: $fora linha(s) removida(s) | agora "+(Tenta{$lo.ListRows.Count})
    # 3. segmentações ligadas às dinâmicas: guarda a posição, apaga e recria depois da troca
    $seg=@()
    foreach($i in 1..[int](Tenta{$wb.SlicerCaches.Count + 0})){
      if($i -lt 1){break}
      try{ $sc=Tenta{$wb.SlicerCaches.Item($i)} }catch{ continue }
      $liga=$false; foreach($n in 1..[int](Tenta{$sc.PivotTables.Count + 0})){ if($n -ge 1 -and (Tenta{$sc.PivotTables.Item($n).Name}) -in $e.dinamicas -and (Tenta{$sc.PivotTables.Item($n).Parent.Name}) -eq [string]$e.aba){ $liga=$true } }
      if($liga){ $sl=Tenta{$sc.Slicers.Item(1)}; $seg+=,@([string](Tenta{$sc.SourceName}),[double](Tenta{$sl.Top}),[double](Tenta{$sl.Left}),[double](Tenta{$sl.Width}),[double](Tenta{$sl.Height})); Tenta{$sc.Delete()}|Out-Null }
    }
    # 4. fonte interna: 1ª dinâmica com cache novo, as demais no mesmo cache
    Tenta{$wb.Activate()}|Out-Null
    $pc=Tenta{$wb.PivotCaches().Create(1,[string]$e.tabela)}
    $primeiro=$null
    foreach($nomeDin in $e.dinamicas){
      $pt=Tenta{$ws.PivotTables([string]$nomeDin)}
      if($null -eq $primeiro){ Tenta{$pt.ChangePivotCache($pc)}|Out-Null; $primeiro=$pt } else { Tenta{$pt.CacheIndex=$primeiro.CacheIndex}|Out-Null }
      "  $($e.aba) / $nomeDin -> "+(Tenta{$pt.SourceData})
      # 5. link de volta na linha 1, acima de cada bloco, com contraste
      $col=([regex]::Match([string](Tenta{$pt.TableRange1.Address($false,$false)}),'^[A-Z]+')).Value
      $end=$col+'1'; $celL=Tenta{$ws.Range($end)}
      $livre=-not [string](Tenta{$celL.Text})
      if(-not $livre -and [string](Tenta{$celL.Hyperlinks.Count}) -eq '0'){ Tenta{$celL.ClearContents()}|Out-Null; $livre=$true; "  aviso: texto da célula $end substituído pelo link" }
      if($livre){
        $null=Tenta{$ws.Hyperlinks.Add($celL,'',"'$AbaSumario'!A1",'Voltar ao Sumário','Voltar ao Sumário')}
        $fundo=[long](Tenta{$celL.Interior.Color}); $padrao=[long](Tenta{$celL.Interior.Pattern})
        $luz=0.299*($fundo -band 255)+0.587*(($fundo -shr 8) -band 255)+0.114*(($fundo -shr 16) -band 255)
        $corF=if(($padrao -ne -4142) -and ($luz -lt 128)){16777215}else{6299648}
        Tenta{$celL.Font.Color=[double]$corF}|Out-Null; Tenta{$celL.Font.Bold=$true}|Out-Null; Tenta{$celL.Font.Underline=2}|Out-Null; Tenta{$celL.WrapText=$false}|Out-Null
      }
    }
    foreach($g in $seg){
      try{ $sc2=Tenta{$wb.SlicerCaches.Add2($primeiro,[string]$g[0])}; $null=Tenta{$sc2.Slicers.Add($ws,[Type]::Missing,[string]$g[0]+' '+[string]$e.tabela,[string]$g[0],[double]$g[1],[double]$g[2],[double]$g[3],[double]$g[4])}; "  segmentação recriada: $($g[0])" }
      catch{ "  segmentação NÃO recriada: $($g[0]) :: "+$_.Exception.Message }
    }
    Tenta{$sh.Visible=0}|Out-Null
    Tenta{$ws.Activate()}|Out-Null
  }
  Tenta{$xl.Calculate()}|Out-Null

  # 6. Sumário: valor da aba e link na Situação Identificada (Hyperlinks.Add tira a quebra de texto: devolve o formato)
  $s=$null; foreach($e in $entradas){ if($e.linha_sumario){ if(-not $s){ $s=Tenta{$wb.Worksheets.Item($AbaSumario)} }
    $lin=[int]$e.linha_sumario; $w2=Tenta{$wb.Worksheets.Item([string]$e.aba)}
    $val=0.0; foreach($a in ([string]$e.valor).Split('+')){ $val+=[double](Tenta{$w2.Range($a).Value2}) }; $val=[math]::Round($val,2)
    Tenta{$s.Range("$ColValor$lin").Value2=[double]$val}|Out-Null
    $d=Tenta{$s.Range("$ColSituacao$lin")}; $txt=[string](Tenta{$d.Value2}); $fn=[string](Tenta{$d.Font.Name}); $ft=[double](Tenta{$d.Font.Size})
    Tenta{$d.Hyperlinks.Delete()}|Out-Null
    $null=Tenta{$s.Hyperlinks.Add($d,'',"'$($e.aba)'!A1",'Ver evidência',$txt)}
    Tenta{$d.WrapText=$true}|Out-Null; Tenta{$d.VerticalAlignment=-4108}|Out-Null; Tenta{$d.Font.Name=[string]$fn}|Out-Null; Tenta{$d.Font.Size=[double]$ft}|Out-Null
    "Sumário L$lin = $val -> $($e.aba)"
  } }

  # 7. toda aba visível abre no início
  foreach($sh in @(Tenta{$wb.Worksheets})){ if($sh.Visible -eq -1){ Tenta{$sh.Activate()}|Out-Null; try{ Tenta{$xl.ActiveWindow.ScrollColumn=1}|Out-Null; Tenta{$xl.ActiveWindow.ScrollRow=1}|Out-Null; $null=Tenta{$sh.Range('A1').Select()} }catch{} } }
  if($s){ Tenta{$s.Activate()}|Out-Null }
  Tenta{$wb.Save()}|Out-Null; 'salvo'
}catch{ 'ERRO, nada foi salvo: '+$_.Exception.Message+' @ linha '+$_.InvocationInfo.ScriptLineNumber+' :: '+$_.InvocationInfo.Line.Trim() }
finally{
  try{ if($wb){ Tenta{$wb.Close($false)}|Out-Null } }catch{}; try{ Tenta{$xl.Quit()}|Out-Null }catch{}
  Start-Sleep 2; EncerrarExcel $meuExcel
}
