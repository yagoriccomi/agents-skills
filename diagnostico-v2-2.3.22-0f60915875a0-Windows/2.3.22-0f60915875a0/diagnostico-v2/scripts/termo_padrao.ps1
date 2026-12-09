# Termo de Autorização no padrão SK: a célula das empresas autorizadas cita só o texto padrão e nenhuma linha sai
# com "Autorizado? = Sim" (a autorização expressa é do cliente). Edita por Excel COM, preservando as macros.
# Grava só se precisar trocar o texto. Saída: uma linha JSON com o que foi conferido.
#
# Uso: pwsh -File termo_padrao.ps1 -Arquivo "<Sumário.xlsm>" -Aba "Termo de Autorização" -Texto "ESCRITORIO_01 — CNPJ ..." -ColunasAutorizacao "G"
param([Parameter(Mandatory)][string]$Arquivo,[Parameter(Mandatory)][string]$Aba,[Parameter(Mandatory)][string]$Texto,[string]$ColunasAutorizacao='G')
$ErrorActionPreference='Stop'
[Console]::OutputEncoding=[Text.Encoding]::UTF8
function Tenta([scriptblock]$b){ for($t=0;$t -lt 240;$t++){ try{ return & $b }catch{ if("$_" -match '0x8001010A|0x80010001|rejeitada|ocupad'){Start-Sleep -Milliseconds 500}else{throw} } }; throw 'timeout do Excel' }
if(-not ('Termo.Win32' -as [type])){Add-Type -Namespace Termo -Name Win32 -MemberDefinition '[DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr hWnd, out uint lpdwProcessId);'}
$xl=New-Object -ComObject Excel.Application
$pidXl=[uint32]0; try{ [void][Termo.Win32]::GetWindowThreadProcessId([IntPtr][int64]$xl.Hwnd,[ref]$pidXl) }catch{}
$inicio=$null; if($pidXl){ try{ $inicio=(Get-Process -Id ([int]$pidXl)).StartTime }catch{} }
foreach($p in 'Visible','DisplayAlerts','EnableEvents','AskToUpdateLinks'){ Tenta{$xl.$p=$false}|Out-Null }; Tenta{$xl.AutomationSecurity=3}|Out-Null
$wb=$null; $nome=Split-Path $Arquivo -Leaf
$trocadas=@(); $sim=0; $textoOk=$false; $parceiro=0
try{
  Tenta{ $null=$xl.Workbooks.Open($Arquivo,0) }|Out-Null
  for($k=0;$k -lt 400;$k++){ try{ $wb=$xl.Workbooks.Item($nome); if($wb.Worksheets.Count -gt 0){break} }catch{}; Start-Sleep -Milliseconds 300 }
  $ws=$wb.Worksheets.Item($Aba)
  # Sem Tenta aqui: devolver Range ou matriz por scriptblock faz o PowerShell enumerar célula a célula.
  $ur=$ws.UsedRange; $l0=[int]$ur.Row; $c0=[int]$ur.Column; $nl=[int]$ur.Rows.Count; $nc=[int]$ur.Columns.Count
  $v=$ur.Value2
  for($i=1;$i -le $nl;$i++){ for($j=1;$j -le $nc;$j++){
    $t=if($nl -eq 1 -and $nc -eq 1){[string]$v}else{[string]$v[$i,$j]}
    if(-not $t){continue}
    $alvo=($t -match '\[PARCEIRO\]') -or ($t -match '^\s*ESCRITORIO_01' -and $t -ne $Texto)
    if($alvo){
      $cel=$ws.Cells.Item($l0+$i-1,$c0+$j-1)
      Tenta{$cel.Value2=[string]$Texto}|Out-Null
      $trocadas+=[string]$cel.Address($false,$false); $t=$Texto
    }
    if($t -eq $Texto){$textoOk=$true}
    if($t -match '\[PARCEIRO\]'){$parceiro++}
  }}
  foreach($col in ($ColunasAutorizacao -split ',')){ foreach($r in 1..300){ if([string]$ws.Range("$col$r").Value2 -ceq 'Sim'){$sim++} } }
  if($trocadas.Count){ Tenta{$wb.Save()}|Out-Null }
}finally{
  try{ if($wb){ Tenta{$wb.Close($false)}|Out-Null } }catch{}; try{ Tenta{$xl.Quit()}|Out-Null }catch{}
  Start-Sleep 2
  if($pidXl -and $inicio){ $p=Get-Process -Id ([int]$pidXl) -ErrorAction SilentlyContinue; if($p -and $p.ProcessName -eq 'EXCEL' -and $p.StartTime -eq $inicio){ Stop-Process -Id ([int]$pidXl) -Force -ErrorAction SilentlyContinue } }
}
[ordered]@{texto_ok=($textoOk -and $parceiro -eq 0);celulas_trocadas=$trocadas;autorizados_sim=$sim;texto=$Texto} | ConvertTo-Json -Compress
