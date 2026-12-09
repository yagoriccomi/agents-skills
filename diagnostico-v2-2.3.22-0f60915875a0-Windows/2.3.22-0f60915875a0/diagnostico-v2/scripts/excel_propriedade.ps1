# Propriedade das instâncias Excel criadas por ESTES scripts: reserva, registro verificável, ciclo de vida explícito e encerramento seguro. OPCIONAL e reversível.
# Só age com as variáveis do controlador de Excel (ferramentas/controlador_excel): EXCELCTL_RAIZ e EXCELCTL_TAREFA_ID. Sem elas, as funções abaixo
# não gravam nada e o script se comporta como sempre.
#
# Ciclo de vida de cada instância (excelctl/classificacao.py é quem o lê):
#   CRIANDO → REGISTRADA → EM_USO → ENCERRANDO → ENCERRADA
#   CRIANDO     reserva gravada ANTES de criar o Excel (reservas\<token>.json). O monitor chama de INDETERMINADA, não de terceiro, a instância
#               vista entre a criação e o registro; só a prova posterior (registro/trilha) a torna própria.
#   REGISTRADA  PID provado pela janela (Hwnd) da instância que ESTE script criou; instancias\<pid>.json (formato de excelctl/registro.py).
#   EM_USO      depois de configurar a instância e abrir o primeiro arquivo.
#   ENCERRANDO  gravado ANTES de fechar pastas/Quit; o registro só sai depois de o processo sumir.
#   ENCERRADA   evento 'encerramento' na trilha (resultado + anomalias); o registro é removido.
# Trilha permanente (só acréscimo): <raiz>\propriedade.jsonl.
#
# Uso (dot-source):  . (Join-Path $PSScriptRoot 'excel_propriedade.ps1')
#   $ctx=Novo-ExcelPropriedade 'montar.ps1';$xl=$ctx.Excel;$propExcel=$ctx.Prop     # em vez de New-Object -ComObject Excel.Application
#   Mudar-EstadoExcel $propExcel 'EM_USO'                                              # depois do primeiro arquivo aberto
#   $fim=Encerrar-InstanciaExcel $xl $propExcel 'montar.ps1'                          # no finally
if(-not ('ExcelProp.Win32' -as [type])){Add-Type -Namespace ExcelProp -Name Win32 -MemberDefinition '[DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr hWnd, out uint lpdwProcessId);'}

$script:CicloExcel=@{CRIANDO=@('REGISTRADA');REGISTRADA=@('EM_USO','ENCERRANDO');EM_USO=@('ENCERRANDO');ENCERRANDO=@('ENCERRADA');ENCERRADA=@()}
function Propriedade-Ativa { return [bool]($env:EXCELCTL_RAIZ -and $env:EXCELCTL_TAREFA_ID) }
function Agora-Ft { return [DateTime]::UtcNow.ToFileTimeUtc() }

# No Windows o Move-Item falha ("acesso negado") enquanto o controlador está lendo o arquivo: repete antes de desistir.
function Gravar-AtomicoProp([string]$caminho,[string]$texto){
  $null=New-Item -ItemType Directory -Force -Path (Split-Path $caminho)
  $tmp="$caminho.$([guid]::NewGuid().ToString('N').Substring(0,6)).tmp"
  [IO.File]::WriteAllText($tmp,$texto,(New-Object Text.UTF8Encoding($false)))
  for($i=0;$i -lt 100;$i++){
    try{ Move-Item -LiteralPath $tmp -Destination $caminho -Force -ErrorAction Stop;return }catch{ Start-Sleep -Milliseconds 20 }
  }
  Remove-Item -LiteralPath $tmp -ErrorAction SilentlyContinue
  throw "não foi possível substituir $caminho (arquivo em uso)"
}
function Anexar-TrilhaProp($objeto){
  $linha=($objeto|ConvertTo-Json -Compress -Depth 5)
  $null=New-Item -ItemType Directory -Force -Path $env:EXCELCTL_RAIZ
  for($i=0;$i -lt 100;$i++){
    try{ [IO.File]::AppendAllText((Join-Path $env:EXCELCTL_RAIZ 'propriedade.jsonl'),$linha+"`n",(New-Object Text.UTF8Encoding($false)));return }catch{ Start-Sleep -Milliseconds 20 }
  }
  throw 'não foi possível anexar à trilha de propriedade'
}
# PID da instância pela janela dela. $null se não puder provar (janela sem processo, processo que não é EXCEL).
function PidDaInstanciaProp($excel){
  try{
    $p=[uint32]0;$h=[IntPtr][int64]$excel.Hwnd
    if($h -eq [IntPtr]::Zero -or [ExcelProp.Win32]::GetWindowThreadProcessId($h,[ref]$p) -eq 0 -or $p -eq 0){return $null}
    $proc=Get-Process -Id ([int]$p) -ErrorAction Stop
    if($proc.ProcessName -ne 'EXCEL'){return $null}
    return [pscustomobject]@{Id=[int]$p;Inicio=$proc.StartTime;InicioFt=$proc.StartTime.ToFileTimeUtc()}
  }catch{return $null}
}
function ProcessoVivoProp($prop){
  $proc=Get-Process -Id $prop.Id -ErrorAction SilentlyContinue
  return [bool]($proc -and $proc.ProcessName -eq 'EXCEL' -and $proc.StartTime.ToFileTimeUtc() -eq $prop.InicioFt)
}

# Reserva: declara, ANTES de criar, que esta tarefa vai criar uma instância (estado CRIANDO). Devolve o token ($null se o opt-in está desligado).
function Reservar-InstanciaExcel([string]$origem){
  if(-not (Propriedade-Ativa)){return $null}
  $token=[guid]::NewGuid().ToString('N').Substring(0,12)
  $res=[ordered]@{token=$token;tarefa_id=$env:EXCELCTL_TAREFA_ID;dono_pid=$(if($env:EXCELCTL_WORKER_PID){[int]$env:EXCELCTL_WORKER_PID}else{$null});origem=$origem;criada_em=(Get-Date -Format 'o');criada_ft=(Agora-Ft);estado='CRIANDO'}
  Gravar-AtomicoProp (Join-Path (Join-Path $env:EXCELCTL_RAIZ 'reservas') "$token.json") ($res|ConvertTo-Json)
  Anexar-TrilhaProp ([ordered]@{evento='reservada';tarefa_id=$env:EXCELCTL_TAREFA_ID;token=$token;origem=$origem;em=(Get-Date -Format 'o')})
  return [pscustomobject]@{Token=$token;Reserva=$res}
}
function Atualizar-Reserva($reserva,[string]$estado,$prop){
  if(-not $reserva){return}
  $reserva.Reserva.estado=$estado
  if($prop){$reserva.Reserva.pid=$prop.Id;$reserva.Reserva.inicio_ft=$prop.InicioFt}
  Gravar-AtomicoProp (Join-Path (Join-Path $env:EXCELCTL_RAIZ 'reservas') "$($reserva.Token).json") ($reserva.Reserva|ConvertTo-Json)
}

# Registra a instância que ESTE script acabou de criar (estado REGISTRADA). Sem as variáveis EXCELCTL_*: devolve $null.
# Com elas e sem prova do PID/gravação: lança FALHA_REGISTRO_PROPRIEDADE (o chamador fecha o objeto que criou, sem forçar nada).
function Registrar-InstanciaExcel($excel,[string]$origem,$reserva=$null){
  if(-not (Propriedade-Ativa)){return $null}
  $prop=PidDaInstanciaProp $excel
  if(-not $prop){
    Anexar-TrilhaProp ([ordered]@{evento='FALHA_REGISTRO_PROPRIEDADE';tarefa_id=$env:EXCELCTL_TAREFA_ID;token=$reserva.Token;origem=$origem;em=(Get-Date -Format 'o')})
    Atualizar-Reserva $reserva 'FALHOU' $null
    throw 'FALHA_REGISTRO_PROPRIEDADE: não foi possível provar o PID da instância pela janela; ela não será reivindicada nem encerrada à força.'
  }
  $reg=[ordered]@{pid=$prop.Id;inicio_ft=$prop.InicioFt;imagem='EXCEL.EXE';tarefa_id=$env:EXCELCTL_TAREFA_ID;empresa=$env:EXCELCTL_EMPRESA
    dono_pid=$(if($env:EXCELCTL_WORKER_PID){[int]$env:EXCELCTL_WORKER_PID}else{$null});dono_inicio_ft=$null;criado_em=(Get-Date -Format 'o');origem=$origem
    estado='REGISTRADA';token=$reserva.Token}
  $prop|Add-Member -NotePropertyName Reg -NotePropertyValue $reg
  $prop|Add-Member -NotePropertyName Estado -NotePropertyValue 'REGISTRADA'
  $prop|Add-Member -NotePropertyName Reserva -NotePropertyValue $reserva
  try{ Gravar-AtomicoProp (Join-Path (Join-Path $env:EXCELCTL_RAIZ 'instancias') "$($prop.Id).json") ($reg|ConvertTo-Json) }
  catch{
    Anexar-TrilhaProp ([ordered]@{evento='FALHA_REGISTRO_PROPRIEDADE';pid=$prop.Id;tarefa_id=$env:EXCELCTL_TAREFA_ID;token=$reserva.Token;origem=$origem;erro="$_";em=(Get-Date -Format 'o')})
    Atualizar-Reserva $reserva 'FALHOU' $prop
    throw "FALHA_REGISTRO_PROPRIEDADE: não foi possível gravar o registro: $_"
  }
  Anexar-TrilhaProp ([ordered]@{evento='registrada';pid=$prop.Id;inicio_ft=$prop.InicioFt;tarefa_id=$env:EXCELCTL_TAREFA_ID;token=$reserva.Token;origem=$origem;em=(Get-Date -Format 'o')})
  Atualizar-Reserva $reserva 'REGISTRADA' $prop
  return $prop
}

# Cria o Excel DESTE script já com reserva e registro. Opt-in desligado: cria como sempre ($Prop = $null).
# Falha de registro: fecha (Quit, sem força) o objeto que acabou de criar e relança; nada é reivindicado.
function Novo-ExcelPropriedade([string]$origem){
  $reserva=Reservar-InstanciaExcel $origem
  try{ $excel=New-Object -ComObject Excel.Application }
  catch{ Atualizar-Reserva $reserva 'FALHOU' $null;throw }
  if(-not $reserva){return [pscustomobject]@{Excel=$excel;Prop=$null}}
  try{ $prop=Registrar-InstanciaExcel $excel $origem $reserva }
  catch{ try{$null=$excel.Quit()}catch{};try{[void][Runtime.InteropServices.Marshal]::FinalReleaseComObject($excel)}catch{};throw }
  return [pscustomobject]@{Excel=$excel;Prop=$prop}
}

# Troca o estado respeitando o ciclo (só para frente). Regrava o registro e anexa à trilha. $prop nulo (opt-in desligado): nada.
function Mudar-EstadoExcel($prop,[string]$estado){
  if(-not $prop){return}
  if($script:CicloExcel[$prop.Estado] -notcontains $estado){throw "ESTADO_INVALIDO: $($prop.Estado) → $estado não é uma transição do ciclo."}
  $prop.Estado=$estado
  if($estado -eq 'ENCERRADA'){return}               # ENCERRADA é o evento 'encerramento' da trilha; o registro sai junto
  $prop.Reg.estado=$estado
  Gravar-AtomicoProp (Join-Path (Join-Path $env:EXCELCTL_RAIZ 'instancias') "$($prop.Id).json") ($prop.Reg|ConvertTo-Json)
  $ev=@{EM_USO='em_uso';ENCERRANDO='encerrando'}[$estado]
  if($ev){Anexar-TrilhaProp ([ordered]@{evento=$ev;pid=$prop.Id;inicio_ft=$prop.InicioFt;tarefa_id=$env:EXCELCTL_TAREFA_ID;token=$prop.Reg.token;em=(Get-Date -Format 'o')})}
}

# Ciclo de liberação COM: solta, de dentro para fora, TODAS as referências COM que o script chamador ainda segura em variáveis (pastas, abas,
# intervalos, tabelas, dinâmicas...), inclusive dentro de arrays e hashtables, e zera as variáveis. Não toca o objeto $excel (o Application é
# solto por último, depois do Quit). Sem isso o Excel não sai ao Quit(): cada referência viva mantém o processo. Devolve quantas soltou.
# $escopo: escopo do chamador relativo a esta função (2 quando chamada por Encerrar-InstanciaExcel; 1 quando chamada direto pelo script).
function Liberar-ObjetosCom($excel,[int]$escopo=2){
  # Identidade por ponteiro IUnknown: comparar RCWs já soltos com [object]::ReferenceEquals lança "COM object that has been separated from its RCW".
  $feitos=New-Object 'System.Collections.Generic.HashSet[int64]'
  # .psobject.BaseObject (não .BaseObject): em objeto COM o ponto resolve no IDispatch do próprio objeto e devolve $null.
  $excelPtr=[int64]0
  $baseExcel=$(if($excel -is [psobject]){$excel.psobject.BaseObject}else{$excel})
  if($null -ne $baseExcel -and [Runtime.InteropServices.Marshal]::IsComObject($baseExcel)){
    try{$p=[Runtime.InteropServices.Marshal]::GetIUnknownForObject($baseExcel);[void][Runtime.InteropServices.Marshal]::Release($p);$excelPtr=[int64]$p}catch{}
  }
  $soltar={
    param($o)
    if($null -eq $o){return}
    if($o -is [psobject]){$o=$o.psobject.BaseObject}
    if($null -eq $o -or -not [Runtime.InteropServices.Marshal]::IsComObject($o)){return}
    try{$p=[Runtime.InteropServices.Marshal]::GetIUnknownForObject($o);[void][Runtime.InteropServices.Marshal]::Release($p)}catch{return}   # já solto por outra variável
    if($excelPtr -ne 0 -and [int64]$p -eq $excelPtr){return}
    if(-not $feitos.Add([int64]$p)){return}
    try{[void][Runtime.InteropServices.Marshal]::FinalReleaseComObject($o);$script:__nCom++}catch{}
  }
  $script:__nCom=0;$script:__nomesCom=New-Object System.Collections.ArrayList
  foreach($v in @(Get-Variable -Scope $escopo -ErrorAction SilentlyContinue)){
    if($v.Name -in '_','PSItem','args','input','this','null','true','false','PID','PWD','Error','Matches','MyInvocation','PSCmdlet','PSBoundParameters','excel','feitos','soltar'){continue}
    $val=$v.Value
    if($val -is [psobject] -and $val -isnot [string]){$val=$val.psobject.BaseObject}
    if($null -eq $val){continue}
    $achou=$false
    if([Runtime.InteropServices.Marshal]::IsComObject($val)){& $soltar $val;$achou=$true}
    # 18/11/2026 (homologação com Excel real): só mexe em array ou hashtable que CONTENHA objeto COM. Antes, qualquer array ou hashtable do escopo
    # era esvaziado e a variável zerada ($resultado do chamador, listas de nomes, $PSVersionTable...), e o adaptador saía com código 1.
    elseif($val -is [System.Collections.IDictionary] -or $val -is [System.Array]){
      $itens=New-Object System.Collections.ArrayList      # foreach direto: o pipeline desenrolaria uma coleção COM (Files, Sheets...) item a item
      if($val -is [System.Collections.IDictionary]){foreach($x in $val.Values){[void]$itens.Add($x)}}else{foreach($x in $val){[void]$itens.Add($x)}}
      $temCom=$false
      # IsComObject no próprio item primeiro: .psobject.BaseObject de uma coleção COM (Files, Sheets) devolve um array dos itens, não o objeto COM.
      foreach($x in $itens){if($null -eq $x){continue};if([Runtime.InteropServices.Marshal]::IsComObject($x)){$temCom=$true;break};if($x -is [psobject]){$b=$x.psobject.BaseObject;if($null -ne $b -and [Runtime.InteropServices.Marshal]::IsComObject($b)){$temCom=$true;break}}}
      if($temCom){foreach($x in $itens){& $soltar $x};$achou=$true;if($val -is [System.Collections.IDictionary]){try{$val.Clear()}catch{}}}
    }
    if($achou){[void]$script:__nomesCom.Add($v.Name);try{Set-Variable -Name $v.Name -Scope $escopo -Value $null -ErrorAction Stop}catch{}}
  }
  return $script:__nCom
}

# Encerra a instância registrada, em ordem: ENCERRANDO (registro) → fecha as pastas → solta as referências COM do chamador → Quit() → solta o
# Application → GC → ESPERA o processo sair → só se não saiu e a prova ainda vale (mesmo PID e mesma hora de início) força por PID, como ÚLTIMO
# recurso e como ANOMALIA (o Quit não bastou: há referência COM viva). Devolve:
#   'encerrada' | 'forcada_por_pid_com_prova' | 'FALHA_ENCERRAMENTO' | 'NAO_ENCERRADA_PROVA_PERDIDA'
# e registra resultado, anomalias e quantas referências foram soltas na trilha. O registro só sai quando o processo sai.
function Encerrar-InstanciaExcel($excel,$prop,[string]$origem,[int]$esperaSegundos=8){
  if(-not $prop){return $null}
  $falhas=@();$anomalias=@();$liberados=0;$nomesCom=@()
  try{ Mudar-EstadoExcel $prop 'ENCERRANDO' }catch{$falhas+="estado: $_"}
  try{ if($excel){ foreach($pasta in @($excel.Workbooks)){ try{$null=$pasta.Close($false)}catch{$falhas+="fechar pasta: $_"} } } }catch{$falhas+="listar pastas: $_"}
  try{ $liberados=[int](Liberar-ObjetosCom $excel 2);$nomesCom=@($script:__nomesCom|Select-Object -First 80) }catch{$falhas+="liberar COM: $_"}
  try{ if($excel){$null=$excel.Quit()} }catch{$falhas+="Quit: $_"}
  try{ if($excel){[void][Runtime.InteropServices.Marshal]::FinalReleaseComObject($excel)} }catch{}
  [GC]::Collect();[GC]::WaitForPendingFinalizers();[GC]::Collect()
  for($i=0;$i -lt ($esperaSegundos*4) -and (ProcessoVivoProp $prop);$i++){Start-Sleep -Milliseconds 250}
  $resultado='encerrada'
  if(ProcessoVivoProp $prop){
    # Último recurso. ProcessoVivoProp já exige o mesmo PID E a mesma hora de início: o PID reaproveitado por outro processo não passa.
    $anomalias+='encerramento_forcado'
    try{ Stop-Process -Id $prop.Id -Force -ErrorAction Stop;Start-Sleep -Milliseconds 500 }catch{$falhas+="forçar: $_"}
    $resultado=$(if(-not (Get-Process -Id $prop.Id -ErrorAction SilentlyContinue)){'forcada_por_pid_com_prova'}else{'FALHA_ENCERRAMENTO'})
  }elseif(Get-Process -Id $prop.Id -ErrorAction SilentlyContinue){
    $resultado='NAO_ENCERRADA_PROVA_PERDIDA'      # há um processo com este PID, mas não é a instância registrada: não se toca
    $anomalias+='pid_reaproveitado'
  }
  # O registro sai quando a instância registrada não existe mais (ou o PID já é de outro processo); em FALHA_ENCERRAMENTO fica para o controlador.
  if($resultado -ne 'FALHA_ENCERRAMENTO'){
    Remove-Item -LiteralPath (Join-Path (Join-Path $env:EXCELCTL_RAIZ 'instancias') "$($prop.Id).json") -ErrorAction SilentlyContinue
    try{ Mudar-EstadoExcel $prop 'ENCERRADA' }catch{$falhas+="estado: $_"}
  }
  Anexar-TrilhaProp ([ordered]@{evento='encerramento';resultado=$resultado;pid=$prop.Id;inicio_ft=$prop.InicioFt;tarefa_id=$env:EXCELCTL_TAREFA_ID;token=$prop.Reg.token;origem=$origem;com_liberados=$liberados;com_variaveis=$nomesCom;anomalias=$anomalias;falhas=$falhas;em=(Get-Date -Format 'o')})
  if($resultado -notin 'encerrada','forcada_por_pid_com_prova'){Write-Warning "[AVISO] Excel próprio (PID $($prop.Id)) $resultado. Registro mantido para o controlador."}
  return $resultado
}
# Sem registro (opt-in desligado) não há o que avaliar: aceito. [string] converte $null em '', por isso o teste de vazio.
function Encerramento-Aceito([string]$resultado){return [string]::IsNullOrEmpty($resultado) -or ($resultado -in 'encerrada','forcada_por_pid_com_prova')}
