# Regrava textos fixos do modelo do Sumário que citam números de um cartão (ex.: "soma 13 competências"),
# com o texto já refeito pelos valores da carteira revisada. Excel COM, célula a célula, preservando macros.
#
# Uso: pwsh -File sumario_textos.ps1 -Arquivo "<Sumário.xlsm>" -Json "<textos.json>"
#      textos.json = [{"aba": "Sumário Executivo", "celula": "C28", "contem": "trecho que identifica a célula", "texto": "novo texto"}]
# "contem" é obrigatório: se a célula não tiver o trecho (modelo mudou), o script falha em vez de escrever no lugar errado.
param([Parameter(Mandatory)][string]$Arquivo,[Parameter(Mandatory)][string]$Json)
$ErrorActionPreference='Stop'
[Console]::OutputEncoding=[Text.Encoding]::UTF8
function Tenta([scriptblock]$b){ for($t=0;$t -lt 240;$t++){ try{ return & $b }catch{ if("$_" -match '0x8001010A|0x80010001|rejeitada|ocupad'){Start-Sleep -Milliseconds 500}else{throw} } }; throw 'timeout do Excel' }
$itens=@(Get-Content -LiteralPath $Json -Raw -Encoding UTF8 | ConvertFrom-Json)
if(-not ('Textos.Win32' -as [type])){Add-Type -Namespace Textos -Name Win32 -MemberDefinition '[DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr hWnd, out uint lpdwProcessId);'}
$xl=New-Object -ComObject Excel.Application
$pidXl=[uint32]0; try{ [void][Textos.Win32]::GetWindowThreadProcessId([IntPtr][int64]$xl.Hwnd,[ref]$pidXl) }catch{}
$inicio=$null; if($pidXl){ try{ $inicio=(Get-Process -Id ([int]$pidXl)).StartTime }catch{} }
foreach($p in 'Visible','DisplayAlerts','EnableEvents','AskToUpdateLinks'){ Tenta{$xl.$p=$false}|Out-Null }; Tenta{$xl.AutomationSecurity=3}|Out-Null
$wb=$null; $nome=Split-Path $Arquivo -Leaf; $feitos=@()
try{
  Tenta{ $null=$xl.Workbooks.Open($Arquivo,0) }|Out-Null
  for($k=0;$k -lt 400;$k++){ try{ $wb=$xl.Workbooks.Item($nome); if($wb.Worksheets.Count -gt 0){break} }catch{}; Start-Sleep -Milliseconds 300 }
  foreach($i in $itens){
    $ws=$wb.Worksheets.Item([string]$i.aba); $cel=$ws.Range([string]$i.celula); $atual=[string]$cel.Value2
    if(-not $i.contem -or $atual -notlike ('*'+[string]$i.contem+'*')){ throw "Texto do modelo não confere em $($i.aba)!$($i.celula): esperado conter '$($i.contem)'" }
    Tenta{$cel.Value2=[string]$i.texto}|Out-Null
    $feitos+="$($i.aba)!$($i.celula)"
  }
  if($feitos.Count){ Tenta{$wb.Save()}|Out-Null }
}finally{
  try{ if($wb){ Tenta{$wb.Close($false)}|Out-Null } }catch{}; try{ Tenta{$xl.Quit()}|Out-Null }catch{}
  Start-Sleep 2
  if($pidXl -and $inicio){ $p=Get-Process -Id ([int]$pidXl) -ErrorAction SilentlyContinue; if($p -and $p.ProcessName -eq 'EXCEL' -and $p.StartTime -eq $inicio){ Stop-Process -Id ([int]$pidXl) -Force -ErrorAction SilentlyContinue } }
}
[ordered]@{celulas=$feitos} | ConvertTo-Json -Compress
