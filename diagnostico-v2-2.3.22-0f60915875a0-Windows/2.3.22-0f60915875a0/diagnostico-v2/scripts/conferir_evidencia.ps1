# Prova que o arquivo vai ao cliente sem depender das consultas: copia para fora da pasta, procura vínculos externos no pacote
# e, em cada dinâmica visível, testa a fonte, a atualização (total igual) e o duplo clique. Não altera o arquivo original.
#
# Uso: pwsh -File conferir_evidencia.ps1 -Arquivo "<...>.xlsm|xlsx"
param([Parameter(Mandatory)] [string]$Arquivo, [string]$Raiz = '')
$ErrorActionPreference = 'Stop'
function Tenta([scriptblock]$__bloco){ for($__t=0;$__t -lt 600;$__t++){ try{ return & $__bloco }catch{ if("$_" -match '0x8001010A|0x80010001|rejeitada|ocupad'){Start-Sleep -Milliseconds 500}else{throw} } }; throw 'timeout do Excel' }
function Detalha($celula){ [void][System.__ComObject].InvokeMember('ShowDetail',[Reflection.BindingFlags]::SetProperty,$null,$celula,@($true)) }
function CelulaTotal($pivot){ $ad=[string](Tenta{$pivot.DataBodyRange.Address($false,$false)}); $m=[regex]::Match($ad,'^([A-Z]+)[0-9]+:[A-Z]+([0-9]+)$'); $m.Groups[1].Value+$m.Groups[2].Value }

$dest=Join-Path $env:TEMP ("conferir_evidencia_"+[guid]::NewGuid().ToString('N')); New-Item -ItemType Directory -Path $dest | Out-Null
$cp=Join-Path $dest ('teste_cliente'+[IO.Path]::GetExtension($Arquivo)); Copy-Item -LiteralPath $Arquivo -Destination $cp
$falhas=0

# 1. vínculos externos no pacote
Add-Type -AssemblyName System.IO.Compression.FileSystem
$z=[IO.Compression.ZipFile]::OpenRead($cp)
foreach($en in $z.Entries){
  if($en.FullName -match 'externalLink|connections\.xml'){ "VÍNCULO: "+$en.FullName; $falhas++ }
  if($en.FullName -match '\.rels$'){
    $sr=New-Object IO.StreamReader($en.Open()); $t=$sr.ReadToEnd(); $sr.Close()
    foreach($mt in [regex]::Matches($t,'<Relationship\b[^>]*TargetMode="External"[^>]*>')){ "ALVO EXTERNO em "+$en.FullName+": "+([regex]::Match($mt.Value,'Target="([^"]+)"').Groups[1].Value); $falhas++ }
  }
}
# 1b. identificação de cobertura (Diego, 16/11/2026): arquivo com cobertura incompleta/não verificada precisa trazer a faixa PRELIMINAR / NÃO VALIDADO
$estadoCob=$null;$temFaixa=$false
foreach($en in $z.Entries){
  if($en.FullName -eq 'xl/workbook.xml'){ $sr=New-Object IO.StreamReader($en.Open()); $t=$sr.ReadToEnd(); $sr.Close()
    $mt=[regex]::Match($t,'Cobertura_Estado"[^>]*>([^<]*)<'); if($mt.Success){ $estadoCob=[regex]::Match($mt.Groups[1].Value,'cobertura_[a-z_]+').Value } }
  if($en.FullName -eq 'xl/sharedStrings.xml'){ $sr=New-Object IO.StreamReader($en.Open()); $t=$sr.ReadToEnd(); $sr.Close(); if($t -match 'PRELIMINAR — NÃO VALIDADO'){ $temFaixa=$true } }
}
if(-not $estadoCob){ "COBERTURA: arquivo sem identificação de cobertura (montagem anterior ao controle); não é falha, mas não vale como cobertura completa" }
elseif($estadoCob -ne 'cobertura_completa'){
  if($temFaixa){ "COBERTURA: $estadoCob; faixa PRELIMINAR — NÃO VALIDADO presente" } else { "COBERTURA: $estadoCob SEM a faixa PRELIMINAR — NÃO VALIDADO no arquivo"; $falhas++ }
} else { "COBERTURA: cobertura_completa (não equivale a validação técnica nem a decisão comercial)" }
$z.Dispose()

# 2. dinâmicas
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
. (Join-Path $PSScriptRoot 'excel_propriedade.ps1')   # registro de propriedade opt-in (só com EXCELCTL_RAIZ e EXCELCTL_TAREFA_ID)
$ctx=Novo-ExcelPropriedade 'conferir_evidencia.ps1';$xl=$ctx.Excel;$propExcel=$ctx.Prop;$fimExcel=$null   # reserva → cria → registra (opt-in)
$meuExcel=ExcelDaInstancia $xl;if(-not $meuExcel){"[AVISO] Excel desta conferência não identificado pela janela: se ele não fechar sozinho, não será encerrado à força."}
foreach($__p in @('Visible','DisplayAlerts','EnableEvents','AskToUpdateLinks')){ Tenta{$xl.$__p=$false}|Out-Null }; Tenta{$xl.AutomationSecurity=3}|Out-Null
$wb=$null; $nome=Split-Path $cp -Leaf
try{
  Tenta{ $null=$xl.Workbooks.Open($cp,0) }|Out-Null
  for($k=0;$k -lt 600;$k++){ try{ $wb=$xl.Workbooks.Item($nome); if($wb.Worksheets.Count -gt 0){break} }catch{}; Start-Sleep -Milliseconds 500 }
  Mudar-EstadoExcel $propExcel 'EM_USO'
  Tenta{$xl.CalculateFull()}|Out-Null
  foreach($sh in @(Tenta{$wb.Worksheets})){
    if($sh.Visible -ne -1){continue}
    # 2.3.14 (caso de referência): evidência de achado com valor é memória com fórmula autocontida; valor digitado reprova
    $nmSh=[string](Tenta{$sh.Name})
    if($nmSh -like 'Ev_*' -or $nmSh -like 'Mem *'){
      $c6=Tenta{$sh.Range('C6')}; $v6=Tenta{$c6.Value2}
      if($v6 -is [double]){
        $f6=[string](Tenta{$c6.Formula})
        $erroMem=(-not [bool](Tenta{$c6.HasFormula})) -or ($f6 -match '!')
        if($erroMem){$falhas++}
        "$(if($erroMem){'FALHA'}else{'ok'}) | $nmSh | memória de cálculo: C6 $(if($erroMem){'sem fórmula autocontida (valor digitado)'}else{$f6+' = '+$v6})"
      }
    }
    $c=[int](Tenta{$sh.PivotTables().Count})
    if($c -eq 0){ continue }
    foreach($n in 1..$c){
      $pt=Tenta{$sh.PivotTables($n)}; $nm=[string](Tenta{$pt.Name}); $fonte=[string](Tenta{$pt.SourceData})
      $a1=[double](Tenta{$sh.Range((CelulaTotal $pt)).Value2})
      Tenta{$pt.RefreshTable()}|Out-Null
      $cel=Tenta{$sh.Range((CelulaTotal $pt))}; $a2=[double](Tenta{$cel.Value2})
      Detalha $cel; $d=Tenta{$xl.ActiveSheet}; $lin=[int](Tenta{$d.ListObjects.Item(1).ListRows.Count})
      $erro=($fonte -match '\[') -or ([math]::Abs($a1-$a2) -gt 0.01) -or ($lin -lt 1)
      if($erro){$falhas++}
      "$(if($erro){'FALHA'}else{'ok'}) | $($sh.Name) | $nm | fonte $fonte | total $a1 -> $a2 | duplo clique: $lin linhas"
      Tenta{$d.Delete()}|Out-Null; Tenta{$sh.Activate()}|Out-Null
    }
  }
}catch{ "ERRO: "+$_.Exception.Message; $falhas++ }
finally{
  if($propExcel){
    try{ if($wb){ Tenta{$wb.Close($false)}|Out-Null } }catch{}
    $fimExcel=Encerrar-InstanciaExcel $xl $propExcel 'conferir_evidencia.ps1'
  }else{
    try{ if($wb){ Tenta{$wb.Close($false)}|Out-Null } }catch{}; try{ Tenta{$xl.Quit()}|Out-Null }catch{}
    Start-Sleep 2; EncerrarExcel $meuExcel
  }
  Remove-Item -LiteralPath $dest -Recurse -Force -ErrorAction SilentlyContinue
}
if(-not (Encerramento-Aceito $fimExcel)){ "FALHA ENCERRAMENTO: o Excel desta conferência (PID $($propExcel.Id)) não encerrou ($fimExcel); registro mantido para o controlador."; $falhas++ }
# 3. ISS (Tema 118): sem registro rastreável da avaliação, não há "0 falha(s)".
if(-not $Raiz){ $d=[IO.Path]::GetDirectoryName($Arquivo); while($d -and -not (Test-Path -LiteralPath (Join-Path $d 'especificacao.json'))){ $pai=[IO.Path]::GetDirectoryName($d); if(-not $pai -or $pai -eq $d){$d=$null;break}; $d=$pai }; $Raiz=$d }
if($Raiz){
  $pyIss=Join-Path $PSScriptRoot 'validar_iss.py'
  $py=(Get-Command python -ErrorAction SilentlyContinue).Source; if(-not $py){$py="$env:LOCALAPPDATA\Python\pythoncore-3.14-64\python.exe"}
  $env:PYTHONIOENCODING='utf-8'
  foreach($l in @(& $py -I $pyIss $Raiz 2>&1)){ "$l"; if("$l" -like 'FALHA *'){ $falhas++ } }
}else{ "FALHA ISS: pasta do cliente (especificacao.json) não localizada: não foi possível conferir a avaliação do ISS."; $falhas++ }
"RESULTADO: $falhas falha(s)"

if($falhas -gt 0){ throw "Conferência reprovada: $falhas falha(s)" }
