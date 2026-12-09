# Etapas B/C: usa registro + layout do cliente; não lê recortes nem recalcula tributos.
# Modelo é uma cópia preservada do modelo do cliente, sem as evidências a gerar.
param(
  [Parameter(Mandatory,ParameterSetName='Legado')] [string]$Especificacao,
  [Parameter(Mandatory,ParameterSetName='Pacote')] [string]$Plano,
  [string]$Python = (Join-Path $env:LOCALAPPDATA 'Python\pythoncore-3.14-64\python.exe'),
  [Parameter(ParameterSetName='Legado')] [switch]$Publicar
)
$ErrorActionPreference='Stop'
. (Join-Path $PSScriptRoot 'pivot_memoria.ps1')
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
# Registro de propriedade da instância (opt-in: só age com EXCELCTL_RAIZ e EXCELCTL_TAREFA_ID; sem elas tudo abaixo se comporta como sempre).
. (Join-Path $PSScriptRoot 'excel_propriedade.ps1')
function Tenta([scriptblock]$bloco){
  for($tentativa=0;$tentativa -lt 240;$tentativa++){
    try{return & $bloco}catch{if("$_" -match '0x8001010A|0x80010001|rejeitada|ocupad'){Start-Sleep -Milliseconds 500}else{throw}}
  };throw 'Excel ocupado: tentativa encerrada sem publicar'
}
# 2.2.13 (454): o COM repete sozinho toda chamada que o Excel ocupado rejeita (não só as envoltas em Tenta)
. (Join-Path $PSScriptRoot 'filtro_com.ps1'); $null=Registrar-FiltroCOM
function Espera($excel,$nome){
  # Consulta grande (dezenas de milhares de linhas com dinâmicas) leva mais de 72 s para abrir: espera até 6 minutos.
  for($tentativa=0;$tentativa -lt 1200;$tentativa++){
    try{$pasta=$excel.Workbooks.Item($nome);if($pasta.Worksheets.Count -gt 0){return $pasta}}catch{}
    Start-Sleep -Milliseconds 300
  };throw "Excel não abriu: $nome"
}
# Depois de copiar uma aba grande o Excel segue ocupado e rejeita a próxima chamada (RPC_E_CALL_REJECTED): espera ficar pronto.
function Pronto($excel){for($t=0;$t -lt 600;$t++){try{if($excel.Ready){return}}catch{};Start-Sleep -Milliseconds 300}}
function Fechado([string]$arquivo){if(Test-Path -LiteralPath (Join-Path (Split-Path $arquivo) ('~$'+(Split-Path $arquivo -Leaf)))){throw "Arquivo aberto no Excel: $arquivo"}}
function Hash([string]$arquivo){if(Test-Path -LiteralPath $arquivo){return (Get-FileHash -LiteralPath $arquivo -Algorithm SHA256).Hash};return ''}
# Centavos com escala explícita: o double vira decimal pelos 15 dígitos significativos (como o Excel e o PowerShell 5.1) e arredonda em 2 casas, meio para longe do zero.
# No PowerShell 7 o [decimal] de um double sai com 28 casas (10,10 vira 10,0999999999999996447) e a comparação direta recusava quase todo valor com centavos.
function Centavos($v){
  if($v -is [double] -or $v -is [single]){$v=[decimal]::Parse(([double]$v).ToString('G15',[Globalization.CultureInfo]::InvariantCulture),[Globalization.NumberStyles]::Float,[Globalization.CultureInfo]::InvariantCulture)}
  return [math]::Round([decimal]$v,2,[MidpointRounding]::AwayFromZero)
}
function IgualMemoria($real,$previsto,[string]$rotulo){
  if($null -eq $real -or -not ($real -is [double] -or $real -is [decimal] -or $real -is [int])){throw "$rotulo sem valor numérico"}
  if([math]::Abs((Centavos $real) - (Centavos $previsto)) -gt 0.01){throw "$rotulo : $real != $previsto"}
}
function Igual($real,$previsto,[string]$rotulo){
  if($null -eq $real -or -not ($real -is [double] -or $real -is [decimal] -or $real -is [int])){throw "$rotulo sem valor numérico"}
  if((Centavos $real) -ne (Centavos $previsto)){throw "$rotulo : $real != $previsto"}
}
# Termo: a autorização é a DECISÃO COMERCIAL registrada no layout (decisao_comercial.autorizado ou autorizacao_termo).
# Sem decisão expressa = 'Não' (não autorizado até decisão; não é rejeição definitiva). Nunca herdada do modelo nem derivada do grau.
# Correção da skill ativa (16/11/2026) incorporada sem mudar o comportamento: decisão inválida e 'Sim' em grau Alto/tese judicial REPROVAM a montagem
# (antes o Alto virava 'Não' em silêncio), e a conferência compara o arquivo com a decisão registrada, não com ele mesmo.
# Gate de cobertura (mantido): 'Sim' só com decisao_autorizacao {por, data, referencia}; montagem_spec.py já valida, aqui é a defesa em profundidade.
function DecisaoTermo($l){
  $d=$(if($l.decisao_comercial -and $l.decisao_comercial.autorizado){[string]$l.decisao_comercial.autorizado}elseif($l.autorizacao_termo){[string]$l.autorizacao_termo}else{'Não'})
  if($d -cnotin 'Sim','Não'){throw "Termo: decisão inválida '$d' para o item '$($l.item)'"}
  if($d -eq 'Sim' -and $l.tipo -eq 'Oportunidade' -and ($l.grau -eq 'Alto' -or $l.grau -eq 'Muito alto' -or $l.impedida -or [string]$l.situacao -match '^\s*Tese judicial')){throw "Termo: item '$($l.item)' (grau Alto/tese judicial; inclusive Muito alto e hipótese impedida) não pode constar como autorizado no Termo administrativo"}
  if($d -eq 'Sim'){foreach($c in 'por','data','referencia'){if(-not $l.decisao_autorizacao -or -not [string]$l.decisao_autorizacao.$c){throw "Termo: item '$($l.item)' consta 'Sim' sem decisao_autorizacao.$c (decisão expressa registrada)"}}}
  return $d
}
function Link($aba,[string]$celula,[string]$alvo,[string]$texto){
  $cel=$aba.Range($celula);if($cel.Hyperlinks.Count){$null=$cel.Hyperlinks.Delete()}
  $null=$aba.Hyperlinks.Add($cel,'',$alvo,'Ver evidência',$texto)
  $cel.WrapText=$true
}
function EnderecoAba([string]$nome){return "'"+$nome.Replace("'","''")+"'"}
function Vinculos($pasta){$links=$pasta.LinkSources(1);if($null -ne $links){return @($links)};return @()}
function SemSegmentacao($pasta,[string]$aba){
  for($i=$pasta.SlicerCaches.Count;$i -ge 1;$i--){
    $sc=$pasta.SlicerCaches.Item($i);$ligado=$false
    for($j=1;$j -le $sc.PivotTables.Count;$j++){if($sc.PivotTables.Item($j).Parent.Name -eq $aba){$ligado=$true}}
    if($ligado){$null=$sc.Delete()}
  }
}
# Linha do tempo ou segmentação ligada a várias dinâmicas da aba impede trocar o cache ("Não é possível alterar a fonte de
# dados de uma Tabela Dinâmica conectada a controles de filtro..."): é o caso das abas da 017 do BAT (25/11/2026). As
# dinâmicas desta aba são desligadas do controle antes da troca; os controles saem depois, como antes (RemoverControles).
function DesligarControles($pasta,[string]$aba){
  $nomes=@()
  for($i=$pasta.SlicerCaches.Count;$i -ge 1;$i--){
    $sc=$pasta.SlicerCaches.Item($i);$daAba=@()
    for($j=$sc.PivotTables.Count;$j -ge 1;$j--){$pt=$sc.PivotTables.Item($j);if($pt.Parent.Name -eq $aba){$daAba+=$pt}}
    if($daAba.Count){$nomes+=[string]$sc.Name;foreach($pt in $daAba){$null=$sc.PivotTables.RemovePivotTable($pt)}}
  }
  return ,$nomes
}
function RemoverControles($pasta,[string[]]$nomes){
  foreach($n in $nomes){try{$null=$pasta.SlicerCaches.Item($n).Delete()}catch{Write-Warning "[AVISO] controle de filtro '$n' não removido da evidência: $_"}}
}
if($Plano){
  $out=Split-Path ([IO.Path]::GetFullPath($Plano))
  $m=Get-Content -Raw -Encoding utf8 -LiteralPath $Plano | ConvertFrom-Json
}else{
  if(-not (Test-Path -LiteralPath $Python)){throw "Python indisponível: $Python"}
  & $Python -I (Join-Path $PSScriptRoot 'montagem_spec.py') $Especificacao
  if($LASTEXITCODE -ne 0){throw 'Registro/layout inválido: nenhuma pasta foi alterada'}
  $spec=Get-Content -Raw -Encoding utf8 -LiteralPath $Especificacao | ConvertFrom-Json
  $raiz=[IO.Path]::GetFullPath((Join-Path (Split-Path ([IO.Path]::GetFullPath($Especificacao))) $spec.raiz_cliente))
  $out=Join-Path $raiz $spec.saida
  $m=Get-Content -Raw -Encoding utf8 -LiteralPath (Join-Path $out 'montagem.json') | ConvertFrom-Json
}
foreach($arquivo in $m.modelo,$m.destino,$m.candidato){Fechado $arquivo}
$hashModelo=Hash $m.modelo;$hashDestino=Hash $m.destino
if(-not $hashModelo){throw 'Modelo não encontrado'}
if(Test-Path -LiteralPath $m.candidato){
  $backup=Join-Path $out ('BAK\candidato_'+(Get-Date -Format 'yyyyMMdd_HHmmss_fffffff')+[IO.Path]::GetExtension($m.candidato))
  $null=New-Item -ItemType Directory -Path (Split-Path $backup) -Force;Copy-Item -LiteralPath $m.candidato -Destination $backup
}
Copy-Item -LiteralPath $m.modelo -Destination $m.candidato -Force
$xl=$null;$wb=$null;$propExcel=$null;$fimExcel=$null;$abertos=@{};$conferencia=@();$termoConferencia=@();$ok=$false
$tempFontes=Join-Path ([IO.Path]::GetTempPath()) ('montar_'+[guid]::NewGuid().ToString('N').Substring(0,8));$nFonte=0
try{
  $ctx=Novo-ExcelPropriedade 'montar.ps1';$xl=$ctx.Excel;$propExcel=$ctx.Prop   # reserva → cria → registra (opt-in); falha de registro fecha a instância e aborta
  $meuExcel=ExcelDaInstancia $xl;if(-not $meuExcel){Write-Warning '[AVISO] Excel desta montagem não identificado pela janela: se ele não fechar sozinho, não será encerrado à força.'}
  foreach($prop in 'Visible','DisplayAlerts','EnableEvents','AskToUpdateLinks'){Tenta{$xl.$prop=$false}|Out-Null}
  Tenta{$xl.AutomationSecurity=3}|Out-Null
  Tenta{$null=$xl.Workbooks.Open($m.candidato,0)}|Out-Null;$wb=Espera $xl (Split-Path $m.candidato -Leaf);Mudar-EstadoExcel $propExcel 'EM_USO'
  # Cálculo manual (só com pasta aberta) durante a montagem: criar tabela/dinâmica de dezenas de milhares de linhas recalcula e o Excel rejeita as chamadas seguintes.
  # Volta ao automático antes do CalculateFull e do Save, para o arquivo entregue não abrir em manual.
  Tenta{$xl.Calculation=-4135}|Out-Null;Tenta{$xl.ScreenUpdating=$false}|Out-Null
  $sum=$wb.Worksheets.Item([string]$m.sumario.aba)
  function AbrirOrigem([string]$arquivo){
    if(-not $abertos.ContainsKey($arquivo)){
      # Workbooks.Item usa só o nome: origens homônimas seriam ambíguas.
      if(@($abertos.Keys | Where-Object {(Split-Path $_ -Leaf) -eq (Split-Path $arquivo -Leaf)}).Count){throw 'Origens com o mesmo nome em pastas diferentes'}
      $abrir=$arquivo
      # O Excel não abre caminho com mais de ~218 caracteres (pasta de cliente longa + pacote versionado): copia para um caminho curto.
      if($arquivo.Length -ge 200){
        $null=New-Item -ItemType Directory -Path $tempFontes -Force;$script:nFonte++
        $abrir=Join-Path $tempFontes ('f'+$script:nFonte+[IO.Path]::GetExtension($arquivo));Copy-Item -LiteralPath $arquivo -Destination $abrir -Force
      }
      Tenta{$null=$xl.Workbooks.Open($abrir,0,$true)}|Out-Null
      $abertos[$arquivo]=Espera $xl (Split-Path $abrir -Leaf)
    };return $abertos[$arquivo]
  }
  # 2.3.14 (caso de referência): a evidência de achado com valor é a cópia da aba Memoria da memória de cálculo do motor, com as
  # fórmulas preservadas (a aba é autocontida). C6 é fórmula sobre as linhas e, depois do cálculo, tem de dar o valor
  # do registro: o Igual deixa de comparar o valor com ele mesmo.
  function CopiarMemoria([string]$arquivo,[string]$nome,$valor,[string]$rotulo,[string]$idPonto){
    $src=AbrirOrigem $arquivo
    $null=$src.Worksheets.Item('Memoria').Copy([Type]::Missing,$wb.Worksheets.Item($wb.Worksheets.Count));Pronto $xl
    $mw=$xl.ActiveSheet;$mw.Name=$nome
    if(-not $mw.Range('C6').HasFormula){throw "${rotulo}: a memória não tem fórmula em C6 (valor digitado)"}
    Tenta{$xl.Calculate()}|Out-Null
    # 2.3.16 (caso de referência): a memória é conferida no motor com tolerância de 1 centavo (CENT); a soma em ponto flutuante
    # do Excel pode cair 1 centavo diferente no limite de ,005. A mesma regra aqui (antes: exato e o 98 esgotava)
    IgualMemoria $mw.Range('C6').Value2 $valor $rotulo
    # 2.3.16 (caso de referência, D6): a memória do pacote guarda o caminho interno da fonte (rastreio do 96 e do 98); na
    # cópia que vai ao cliente, só o texto das células troca o caminho por uma referência neutra (as fórmulas da
    # memória são autocontidas e não citam caminho; o valor em C6 já foi conferido acima)
    foreach($par in @(@('2. Diagnóstico/_Análise das consultas/_base/sped/','SPED/'),@('2. Diagnóstico\_Análise das consultas\_base\sped','SPED'),
                      @('2. Diagnóstico/_Análise das consultas/_base/','base da análise/'),@('2. Diagnóstico\_Análise das consultas\_base','base da análise'),
                      @('2. Diagnóstico/_Análise das consultas/',''),@('2. Diagnóstico\_Análise das consultas',''),
                      @('.scratch/diagnostico/saidas/','papéis da análise/'),@('.scratch\diagnostico\saidas','papéis da análise'),
                      @('AP_t','AP_'))){
      Tenta{$null=$mw.UsedRange.Replace($par[0],$par[1],2,1,$false)}|Out-Null
    }
    IgualMemoria $mw.Range('C6').Value2 $valor $rotulo
    Adicionar-PivotMemoria $wb $mw
    if ($m.confrontos_pf -and $m.confrontos_pf.$idPonto) {
      Adicionar-ConfrontoCredito $mw $m.confrontos_pf.$idPonto
    }
    return $mw
  }
  # 2.3.14: cabeçalho com o dado do acervo (CNAE, período, faturamento, capacidade) ou a causa de não haver
  # só na célula do modelo SK que já traz o mesmo rótulo (outro modelo não tem cabeçalho nessas células)
  if($m.cabecalho){foreach($c in $m.cabecalho.PSObject.Properties){
    $cel=$sum.Range([string]$c.Name);$novo=[string]$c.Value;$atual=[string]$cel.Value2
    # rótulo = o que vem antes dos dois-pontos ("Período", "Atividade (CNAE)", "Capacidade de monetização do cliente")
    $rotulo=($novo -split ':',2)[0];if($rotulo.Length -gt 40){$rotulo=$rotulo.Substring(0,12)}
    if($rotulo.Length -ge 6 -and $atual.StartsWith($rotulo.Substring(0,[Math]::Min(12,$rotulo.Length)))){$cel.Value2=$novo}
  }}
  # Padrão visual da evidência documental (Diego, 15/11/2026): título, cabeçalho azul, datas mm/aaaa, valores 0,00, larguras, bordas,
  # valor do achado em destaque, cor da aba e painel congelado. Os blocos Fonte/Cálculo/Verificação saem na aba de notas.
  function FormatarDocumentalInterno($ws,$ev,$a){
    $fx=[regex]::Match([string]$ev.faixa_origem,'^([A-Z]+)(\d+):([A-Z]+)(\d+)$');if(-not $fx.Success){throw "$($a.id): faixa_origem inválida"}
    function NumCol([string]$s){$n=0;foreach($ch in $s.ToCharArray()){$n=$n*26+([int]$ch-64)};$n}
    $ultCol=(NumCol $fx.Groups[3].Value)-(NumCol $fx.Groups[1].Value)+1
    $ult=3+([int]$fx.Groups[4].Value-[int]$fx.Groups[2].Value)
    $ws.Cells.Font.Name='Calibri';$ws.Cells.Font.Size=10
    $tit=$(if($ev.titulo){[string]$ev.titulo}else{[string]$a.id+' — '+[string]$a.tema});$ws.Range('A2').Value2=$tit
    $ws.Range('A2').Font.Bold=$true;$ws.Range('A2').Font.Size=14;$ws.Range($ws.Cells.Item(2,1),$ws.Cells.Item(2,$ultCol)).Interior.Color=16512495
    $cab=$ws.Range($ws.Cells.Item(3,1),$ws.Cells.Item(3,$ultCol))
    $cab.Interior.Color=7884319;$cab.Font.Color=16777215;$cab.Font.Bold=$true;$cab.WrapText=$true;$cab.HorizontalAlignment=-4108;$cab.VerticalAlignment=-4108
    $corpo=$ws.Range($ws.Cells.Item(4,1),$ws.Cells.Item($ult,$ultCol))
    $corpo.Borders.LineStyle=1;$corpo.Borders.Color=12566463;$cab.Borders.LineStyle=1;$cab.Borders.Color=12566463
    for($c=1;$c -le $ultCol;$c++){
      $h=[string]$ws.Cells.Item(3,$c).Value2;$col=$ws.Range($ws.Cells.Item(4,$c),$ws.Cells.Item($ult,$c));$amostra=$ws.Cells.Item(4,$c)
      if($h -match '^Per' -or [string]$amostra.NumberFormat -match 'y|a{2,}'){ $ano=[string]$xl.International(19);$col.NumberFormatLocal=('mm/'+($ano*4));$col.HorizontalAlignment=-4108;$null=$ws.Columns.Item($c).ColumnWidth=11 }
      elseif($amostra.Value2 -is [double] -and $h -notmatch '^Ano'){ $col.NumberFormatLocal=('#'+[string]$xl.International(4)+'##0'+[string]$xl.International(3)+'00');$col.HorizontalAlignment=-4152;$null=$ws.Columns.Item($c).ColumnWidth=16 }
      elseif($amostra.Value2 -is [double]){ $col.NumberFormat='0';$col.HorizontalAlignment=-4108;$null=$ws.Columns.Item($c).ColumnWidth=9 }
      else{ $col.WrapText=$true;$col.VerticalAlignment=-4160;$null=$ws.Columns.Item($c).ColumnWidth=[math]::Min(55,[math]::Max(16,[math]::Round(($ws.Range($ws.Cells.Item(3,$c),$ws.Cells.Item($ult,$c)).Value2 | ForEach-Object {([string]$_).Length} | Measure-Object -Maximum).Maximum*0.9))) }
    }
    $ws.Range($ws.Cells.Item(4,1),$ws.Cells.Item($ult,$ultCol)).VerticalAlignment=-4160
    $null=$ws.Rows.Item(3).RowHeight=32;$null=$ws.Range("4:$ult").EntireRow.AutoFit()
    # Padrão WGM (09/12/2026): a aba de evidência fica só com números, sem célula mesclada; os blocos de texto
    # vão para a aba `Notas das evidências`, gravada depois do laço das evidências.
    foreach($par in @(@('Fonte',$ev.fonte),@('Cálculo',$ev.calculo),@('Verificação',$ev.verificacao))){
      if($par[1]){ $script:notasEvidencias+=,@([string]$a.aba,[string]$par[0],([string[]]@($par[1]) -join [Environment]::NewLine)) }
    }
    try{$ws.Tab.Color=$(if([string]$a.tipo -eq 'Oportunidade'){5287936}else{192})}catch{}
    try{$null=$ws.Activate();$w=$xl.ActiveWindow;$w.DisplayGridlines=$false;$w.Zoom=90;$w.FreezePanes=$false;$w.SplitColumn=0;$w.SplitRow=3;$w.FreezePanes=$true}catch{}
    try{$ws.PageSetup.Orientation=2;$ws.PageSetup.Zoom=$false;$ws.PageSetup.FitToPagesWide=1;$ws.PageSetup.FitToPagesTall=$false}catch{}
  }
  function EstilizarValorInterno($ws,$ev){
    $cv=$ws.Range([string]$ev.celula_valor);$rot=$cv.Offset(0,-1)
    $rot.Font.Bold=$true;$rot.HorizontalAlignment=-4152;$cv.Font.Bold=$true;$cv.NumberFormatLocal=('"R$" #'+[string]$xl.International(4)+'##0'+[string]$xl.International(3)+'00');$cv.Interior.Color=10092543
    $cv.Borders.LineStyle=1;$rot.Borders.LineStyle=1;$null=$ws.Columns.Item($cv.Column).ColumnWidth=18;$null=$ws.Columns.Item($rot.Column).ColumnWidth=22
    # Padrão WGM: quadro mensal (montagem_spec._quadro_mensal) na linha 6 (competências) e 7 (valor do mês)
    if(@('Competência','Período') -contains [string]$ws.Cells.Item(6,$rot.Column).Value2){  # ticket 06: coluna única
      $q=$ws.Range($ws.Cells.Item(6,$rot.Column),$ws.Cells.Item(7,$rot.Column)).CurrentRegion
      $q.Rows.Item(1).NumberFormat='mmm-yy';$q.Rows.Item(1).Font.Bold=$true;$q.Rows.Item(1).Interior.Color=7884319;$q.Rows.Item(1).Font.Color=16777215
      $q.Rows.Item(2).NumberFormatLocal=('#'+[string]$xl.International(4)+'##0'+[string]$xl.International(3)+'00');$q.Borders.LineStyle=1
    }
  }
  function ComRepeticao([scriptblock]$bloco){
    for($i=1;$i -le 40;$i++){ try{ & $bloco; return }catch{ if($i -eq 40){throw}; Start-Sleep -Milliseconds 600 } }
  }
  function FormatarDocumental($ws,$ev,$a){ ComRepeticao { FormatarDocumentalInterno $ws $ev $a } }
  function EstilizarValor($ws,$ev){ ComRepeticao { EstilizarValorInterno $ws $ev } }
  $script:notasEvidencias=@()
  foreach($nome in $m.abas_remover){$null=$wb.Worksheets.Item([string]$nome).Delete()}
  foreach($grupo in $m.linhas){foreach($a in $grupo.componentes){
    $ev=$a.evidencia;$origem=AbrirOrigem ([string]$ev.arquivo)
    if($ev.tipo -eq 'documental'){
      if(-not $ev.faixa_origem){throw "$($a.id): evidência documental exige faixa_origem"}
      if($origem.Worksheets.Item([string]$ev.aba_origem).PivotTables().Count){throw "$($a.id): aba com dinâmica exige evidência do tipo consulta"}
      $ws=$wb.Worksheets.Add([Type]::Missing,$wb.Worksheets.Item($wb.Worksheets.Count));$ws.Name=[string]$a.aba
      $null=$origem.Worksheets.Item([string]$ev.aba_origem).Range([string]$ev.faixa_origem).Copy($ws.Range('A3'))
      FormatarDocumental $ws $ev $a
    }else{
      $null=$origem.Worksheets.Item([string]$ev.aba_origem).Copy([Type]::Missing,$wb.Worksheets.Item($wb.Worksheets.Count));Pronto $xl
      # After da última aba pode inserir antes de uma veryHidden; usar ActiveSheet.
      $ws=$xl.ActiveSheet;$ws.Name=[string]$a.aba
      if($ws.PivotTables().Count -lt 1){throw "$($a.id): origem sem dinâmica; não fabricar outra"}
      $controles=Tenta{DesligarControles $wb $ws.Name}
      $pivots=@();for($n=1;$n -le $ws.PivotTables().Count;$n++){$pivots+= $ws.PivotTables($n)}
      foreach($pt in $pivots){
        for($n=1;$n -le $pt.CalculatedFields().Count;$n++){$cf=$pt.CalculatedFields().Item($n);if([string]$cf.Name -in $a.colunas){throw "Colisão entre coluna da base e campo calculado: $($cf.Name)"}}
      }
      $baseOrigem=AbrirOrigem ([string]$a.base)
      $null=$baseOrigem.Worksheets.Item(1).Copy($ws);Pronto $xl
      # A cópia entra logo antes da aba de evidência: não depende de ActiveSheet (que às vezes não era a base e quebrava o ListObjects.Add).
      $bs=Tenta{$wb.Worksheets.Item([int]$ws.Index-1)};$bs.Name=[string]$a.base_aba
      $tb=$null;for($tent=1;$tent -le 12 -and -not $tb;$tent++){ try{ Pronto $xl;$tb=$bs.ListObjects.Add(1,$bs.Range('A1').CurrentRegion,[Type]::Missing,1) }catch{ if($tent -eq 12){throw};Start-Sleep -Milliseconds 700 } }
      Tenta{$tb.Name=[string]$a.tabela}|Out-Null
      $null=$wb.Activate();$null=$bs.Activate()
      $fonte=(EnderecoAba $bs.Name)+'!'+$tb.Range.Address($true,$true,-4150)
      $pc=$wb.PivotCaches().Create(1,$fonte);$primeira=$null
      foreach($pt in $pivots){
        if($null -eq $primeira){Tenta{$null=$pt.ChangePivotCache($pc)};$primeira=$pt}else{Tenta{$pt.CacheIndex=$primeira.CacheIndex}|Out-Null}
        foreach($campo in $ev.liberar){Tenta{$null=$pt.PivotFields([string]$campo).ClearAllFilters()}|Out-Null}
        Tenta{$null=$pt.RefreshTable()}|Out-Null
      }
      # Segmentação só sai depois de a dinâmica trocar o cache: com o cache original salvo sem dados, o Delete falha.
      SemSegmentacao $wb $ws.Name
      RemoverControles $wb $controles
      $bs.Visible=0
    }
    foreach($faixa in $ev.limpar){$null=$ws.Range([string]$faixa).ClearContents()}
    if($ev.formulas){foreach($formula in $ev.formulas.PSObject.Properties){$ws.Range($formula.Name).Formula=[string]$formula.Value}}
    if($ev.titulo -and $ev.tipo -ne 'documental'){$ws.Range('A2').Value2=[string]$ev.titulo}
    if($ev.tipo -eq 'documental'){EstilizarValor $ws $ev}
    Link $ws 'A1' ((EnderecoAba $m.sumario.aba)+'!A1') 'Voltar ao Sumário'
    $ws.Range('A1').Interior.Color=7884319;$ws.Range('A1').Font.Color=16777215
    Tenta{$xl.Calculate()}|Out-Null
    Igual $ws.Range([string]$ev.celula_valor).Value2 $a.valor "Evidência $($a.id)"
    $conferencia+=[pscustomobject]@{id=$a.id;aba=$a.aba;registro=[double]$a.valor;evidencia=[double]$ws.Range([string]$ev.celula_valor).Value2;ok=$true}
    if($a.memoria_pasta){
      $mw=CopiarMemoria ([string]$a.memoria_pasta) ([string]$a.memoria_aba) $a.valor "Memória $($a.id)" $a.id
      Link $mw 'A5' ((EnderecoAba $a.aba)+'!A1') 'Voltar à evidência'
      Link $ws 'C1' ((EnderecoAba $mw.Name)+'!A1') 'Memória de cálculo'
    }
  }}
  if($script:notasEvidencias.Count){
    $nt=$wb.Worksheets.Add([Type]::Missing,$wb.Worksheets.Item($wb.Worksheets.Count));$nt.Name='Notas das evidências'
    $nt.Range('A1:C1').Value2=[object[]]@('Aba','Bloco','Texto');$nt.Range('A1:C1').Font.Bold=$true
    $r=2;foreach($n in $script:notasEvidencias){
      Link $nt "A$r" ((EnderecoAba $n[0])+'!A1') $n[0];$nt.Range("B$r").Value2=$n[1];$nt.Range("C$r").Value2=$n[2];$r++
    }
    $nt.Range('A:A').ColumnWidth=34;$nt.Range('B:B').ColumnWidth=14;$nt.Range('C:C').ColumnWidth=120
    $nt.Range("A2:C$r").WrapText=$true;$nt.Range("A2:C$r").VerticalAlignment=-4160
  }
  # Uma linha agrupada soma os componentes arredondados em centavos, sem fundir bases/dinâmicas.
  foreach($grupo in $m.linhas){if(@($grupo.componentes).Count -gt 1){
    $ws=$wb.Worksheets.Add([Type]::Missing,$wb.Worksheets.Item($wb.Worksheets.Count));$ws.Name=[string]$grupo.aba
    Link $ws 'A1' ((EnderecoAba $m.sumario.aba)+'!A1') 'Voltar ao Sumário'
    $ws.Range('A3').Value2=[string]$grupo.item;$ws.Range('A5').Value2='Evidência';$ws.Range('D5').Value2='Valor (R$)'
    $r=6;foreach($a in $grupo.componentes){
      Link $ws "A$r" ((EnderecoAba $a.aba)+'!A1') ([string]$a.aba)
      $ws.Range("D$r").Formula='=ROUND('+(EnderecoAba $a.aba)+'!'+$a.evidencia.celula_valor+',2)';$r++
    }
    $ws.Range("A$r").Value2='Total';$ws.Range("D$r").Formula="=SUM(D6:D$($r-1))";$ws.Range("A${r}:D$r").Font.Bold=$true
    $ws.Range('A:A').ColumnWidth=55;$ws.Range('B:C').ColumnWidth=3;$ws.Range('D:D').ColumnWidth=20
    $ws.Range("D6:D$r").NumberFormatLocal='#'+[string]$xl.International(4)+'##0'+[string]$xl.International(3)+'00'
    $ws.Range('A3').WrapText=$true;$ws.Rows.Item(3).RowHeight=60
    $ws.PageSetup.PrintArea="A1:D$r";$ws.PageSetup.Zoom=$false;$ws.PageSetup.FitToPagesWide=1;$ws.PageSetup.FitToPagesTall=1
    $xl.Calculate();Igual $ws.Range("D$r").Value2 $grupo.valor "Grupo $($grupo.aba)"
  }}
  # O modelo conserva fórmulas de escopo, base legal e percentuais.
  foreach($cfg in $m.sumario.tabelas){
    $lo=$sum.ListObjects.Item([string]$cfg.nome);$linhas=@($m.linhas | Where-Object tipo -eq $cfg.tipo)
    if($linhas.Count -lt 1){
      # 2.3.9 (112): sem linhas deste tipo, a tabela guarda UMA linha neutra. Apagar todas deixa a tabela sem corpo, e
      # fórmula do modelo sobre TabX[#Data] (G19 do SK: SUBTOTAL(109,INDEX(TabRiscos[#Data],0,6))) vira #REF!.
      if($lo.ListRows.Count -lt 1){$null=$lo.ListRows.Add()}
      while($lo.ListRows.Count -gt 1){$null=$lo.ListRows.Item($lo.ListRows.Count).Delete()}
      foreach($c in @($lo.DataBodyRange.Rows.Item(1).Cells)){if(-not $c.HasFormula){$c.Value2=$null}}
      $lo.DataBodyRange.Rows.Item(1).Cells.Item(1,[int]$cfg.colunas.item).Value2=[string]$(if($m.sem_itens -and $m.sem_itens.($cfg.tipo)){$m.sem_itens.($cfg.tipo)}else{'Sem itens desta categoria na grade (ver a relação dos itens fora da grade)'})
      $lo.DataBodyRange.Rows.Item(1).Cells.Item(1,[int]$cfg.colunas.valor).Value2=0.0
      $lo.TotalsRowRange.Cells.Item(1,[int]$cfg.colunas.valor).Value2=0.0
      continue
    }
    while($lo.ListRows.Count -lt $linhas.Count){$null=$lo.ListRows.Add()}
    while($lo.ListRows.Count -gt $linhas.Count){$null=$lo.ListRows.Item($lo.ListRows.Count).Delete()}
    for($i=0;$i -lt $linhas.Count;$i++){
      $l=$linhas[$i];$linha=$lo.DataBodyRange.Rows.Item($i+1)
      $linha.Cells.Item(1,[int]$cfg.colunas.item).Value2=[string]$l.item
      $linha.Cells.Item(1,[int]$cfg.colunas.valor).Value2=[double]$l.valor
      # Ticket 08: fórmula numa coluna de tabela vira coluna calculada e o Excel a propaga; com 2+ linhas a última
      # sobrescrevia as anteriores. O autopreenchimento fica desligado só nesta escrita.
      # Padrão WGM (09/12/2026): a grade aponta para a célula de cálculo da evidência (linha de um componente).
      # Linha agrupada: aponta para o Total da aba do grupo (D6 + número de componentes).
      $alvo=$(if(@($l.componentes).Count -eq 1){[string]@($l.componentes)[0].evidencia.celula_valor}else{'D'+(6+@($l.componentes).Count)})
      $auto=$xl.AutoCorrect.AutoFillFormulasInLists;$xl.AutoCorrect.AutoFillFormulasInLists=$false;try{$linha.Cells.Item(1,[int]$cfg.colunas.valor).Formula='=ROUND('+(EnderecoAba $l.aba)+'!'+$alvo+',2)'}finally{$xl.AutoCorrect.AutoFillFormulasInLists=$auto}
      # 18/11/2026: ao cliente vai a classificação da carteira (Pacificado / Não pacificado) quando ela existe; senão, o grau do layout, como antes.
      $linha.Cells.Item(1,[int]$cfg.colunas.grau).Value2=[string]$(if($l.classificacao){$l.classificacao}else{$l.grau})
      $cel=$linha.Cells.Item(1,[int]$cfg.colunas.situacao);$fonte=$cel.Font.Name;$tamanho=$cel.Font.Size
      Link $sum ($cel.Address($false,$false)) ((EnderecoAba $l.aba)+'!A1') ([string]$l.situacao)
      $cel.Font.Name=$fonte;$cel.Font.Size=$tamanho;$cel.Font.Color=0;$cel.Font.Underline=-4142
      # Base legal de linhas agrupadas deve incluir todos os tratamentos; expressão vem do cliente.
      if($l.formula_base_legal){$linha.Cells.Item(1,[int]$cfg.colunas.base_legal).Formula=[string]$l.formula_base_legal}
      $linha.EntireRow.AutoFit();Igual $linha.Cells.Item(1,[int]$cfg.colunas.valor).Value2 $l.valor 'Registro x Sumário'
    }
    # 18/11/2026 e 29/11/2026: linha estimada ou tese não pacificada aparece marcada na coluna de classificação
    # ("fora do total") e fica FORA do total confirmado.
    if(@($linhas | Where-Object {$_.estimada -or $_.nao_pacificada}).Count){
      $faixaClasse=$lo.ListColumns.Item([int]$cfg.colunas.grau).DataBodyRange.Address($true,$true)
      $faixaValor=$lo.ListColumns.Item([int]$cfg.colunas.valor).DataBodyRange.Address($true,$true)
      $lo.TotalsRowRange.Cells.Item(1,[int]$cfg.colunas.valor).Formula='=SUMIF('+$faixaClasse+',"<>*fora do total*",'+$faixaValor+')'
    }
    $xl.Calculate()
    Igual $lo.TotalsRowRange.Cells.Item(1,[int]$cfg.colunas.valor).Value2 $m.totais.($cfg.tipo) 'Total Sumário'
    # 2.3.9 (112: 5 estimadas e nenhuma confirmada): a coluna de participação divide pelo total confirmado da tabela;
    # com total zero, o percentual não existe e fica em branco (só a fórmula que divide pelo [#Totals]; outro erro segue
    # reprovando na varredura final)
    if([double]$lo.TotalsRowRange.Cells.Item(1,[int]$cfg.colunas.valor).Value2 -eq 0){
      foreach($c in @($lo.DataBodyRange.Cells)){
        if($c.HasFormula -and ($c.Formula -match '\[\[#Totals\]' -or $c.Formula -match '\[#Totals\]')){$c.Value2=''}
      }
      $xl.Calculate()
    }
  }
  # Regra de 16/11/2026: oportunidade com indício concreto vai ao Sumário mesmo sem XML/documento,
  # em quadro próprio abaixo das tabelas, FORA do total confirmado e fora do Termo.
  $pendConf=@()
  $pend=@($m.pendentes_validacao | Where-Object {$_})
  if($pend.Count){
    $qp=$m.quadro_pendentes
    $alvo=$(if($qp.aba){$wb.Worksheets.Item([string]$qp.aba)}else{$sum})
    $ur=$alvo.UsedRange;$ini=$ur.Row+$ur.Rows.Count+2
    $alvo.Cells.Item($ini,2).Value2=[string]$qp.titulo
    $alvo.Cells.Item($ini,2).Font.Bold=$true;$alvo.Cells.Item($ini,2).Font.Size=12
    $alvo.Cells.Item($ini+1,2).Value2='Valores estimados ou a apurar, sujeitos à validação técnica e documental. Não integram o total confirmado nem o Termo de Autorização.'
    $alvo.Cells.Item($ini+1,2).Font.Italic=$true
    # padrão executivo (29/11/2026): situação identificada e recomendação no lugar da premissa técnica (que fica na aba
    # Fundamentação técnica e na memória); item antigo sem texto executivo mantém a premissa e a pendência
    $cab=@('Nº','Oportunidade','Situação','Período','Valor estimado / faixa (R$)','Risco','Situação identificada','Recomendação','Documentos a enviar','Sobreposição / efeito','Referência')
    $r0=$ini+2
    for($c=0;$c -lt $cab.Count;$c++){$alvo.Cells.Item($r0,$c+2).Value2=$cab[$c]}
    $hdr=$alvo.Range($alvo.Cells.Item($r0,2),$alvo.Cells.Item($r0,$cab.Count+1))
    $hdr.Interior.Color=7884319;$hdr.Font.Color=16777215;$hdr.Font.Bold=$true;$hdr.WrapText=$true
    $n=0;$rr=$r0;$grupoAtual=''
    foreach($p in $pend){
      # 2.3.14 (caso de referência): um quadro por classificação (estimadas pacificadas, condicionadas, não pacificadas, a apurar,
      # riscos, impedidas), cada um com o seu título
      if([string]$p.grupo -and [string]$p.grupo -ne $grupoAtual){
        $grupoAtual=[string]$p.grupo;$rr++
        $tg=$alvo.Cells.Item($rr,2);$tg.Value2=[string]$(if($m.titulos_grupos){$m.titulos_grupos.($grupoAtual)}else{$grupoAtual})
        $tg.Font.Bold=$true;$tg.Interior.Color=15921906
      }
      $n++;$rr++;$r=$rr
      $vals=@(("P"+$n),[string]$p.titulo,[string]$p.rotulo_classe,[string]$p.periodo,[string]$p.valor_texto,[string]$p.grau,[string]$(if($p.situacao_exec){$p.situacao_exec}else{$p.premissa}),[string]$(if($p.recomendacao_exec){$p.recomendacao_exec}else{$p.pendencia}),[string]$p.documentos,(([string]$p.sobreposicao+' '+[string]$p.efeito).Trim()),[string]$p.referencia)
      for($c=0;$c -lt $vals.Count;$c++){$cel=$alvo.Cells.Item($r,$c+2);$cel.NumberFormat='@';$cel.Value2=$vals[$c]}
      if([string]$alvo.Cells.Item($r,6).Value2 -ne [string]$p.valor_texto){throw "Quadro de pendentes: valor divergente em $($p.id)"}
      if($null -ne $p.valor -and -not $p.memoria){throw "Quadro de pendentes: $($p.id) tem valor e não tem memória de cálculo"}
      if($p.memoria){
        $nomeEv=('Ev_'+[string]$p.id);if($nomeEv.Length -gt 31){$nomeEv=$nomeEv.Substring(0,31)}
        $evp=CopiarMemoria ([string]$p.memoria) $nomeEv $p.valor "Evidência pendente $($p.id)" $p.id
        $evp.Range('A2').Value2=([string]$p.rotulo_classe+' · '+[string]$p.periodo)
        $evp.Range('A6').Value2=$(if([string]$p.classe -eq 'impedida'){'Valor teórico da hipótese juridicamente impedida (fórmula sobre as linhas; fora de qualquer total)'}else{'Valor estimado (fórmula sobre as linhas da memória; fora do total confirmado)'})
        $null=$evp.Hyperlinks.Add($evp.Range('A5'),'',(EnderecoAba $alvo.Name)+'!B'+$r,'','Voltar ao Sumário')
        $null=$alvo.Hyperlinks.Add($alvo.Cells.Item($r,3),'',(EnderecoAba $nomeEv)+'!A1','',[string]$p.titulo)
      }elseif($p.base_recortada){
        # Sem valor (a apurar): a evidência mostra as linhas do indício, sem número.
        $nomeEv=('Ev_'+[string]$p.id);if($nomeEv.Length -gt 31){$nomeEv=$nomeEv.Substring(0,31)}
        $evp=$wb.Worksheets.Add();$evp.Name=$nomeEv
        $evp.Range('A1').Value2=[string]$p.titulo;$evp.Range('A1').Font.Bold=$true;$evp.Range('A1').Font.Size=16
        $evp.Range('A2').Value2=([string]$p.rotulo_classe+' · '+[string]$p.periodo)
        $evp.Range('A3').Value2=[string]$p.premissa
        $evp.Range('A4').Value2=[string]$p.pendencia
        $baseEv=AbrirOrigem ([string]$p.base_recortada)
        try{
          $origEv=$baseEv.Worksheets.Item('Base').UsedRange
          $null=$origEv.Copy($evp.Range('A8'))
          $hdrEv=$evp.Range('A8').Resize(1,$origEv.Columns.Count);$hdrEv.Font.Bold=$true;$hdrEv.Interior.Color=7884319;$hdrEv.Font.Color=16777215
          $evp.UsedRange.Columns.ColumnWidth=23;$evp.UsedRange.WrapText=$true
          $evp.Rows.Item('1:4').RowHeight=38
          $evp.Range('A6').Value2=$(if([string]$p.classe -eq 'impedida'){'Valor teórico da hipótese juridicamente impedida (fora de qualquer total; não é crédito disponível)'}else{'Valor estimado selecionado (fora do total confirmado)'})
          if($null -ne $p.valor){$evp.Range('C6').Value2=[double]$p.valor;Igual $evp.Range('C6').Value2 $p.valor "Evidência pendente $($p.id)"}
          else{$evp.Range('C6').Value2='A apurar'}
          $null=$evp.Hyperlinks.Add($evp.Range('A5'),'',(EnderecoAba $alvo.Name)+'!B'+$r,'','Voltar ao Sumário')
          $null=$alvo.Hyperlinks.Add($alvo.Cells.Item($r,3),'',(EnderecoAba $nomeEv)+'!A1','',[string]$p.titulo)
        }finally{ }
      }
      if($nomeEv -and [string]$p.classe -ne 'impedida' -and [string]$p.tipo -eq 'Oportunidade'){
        # R25 (regra do Diego, 29/11/2026): toda estimada traz, rotulados, os cinco blocos; a pendência documental
        # excepcional traz o motivo de não haver estimativa
        $ev5=$wb.Worksheets.Item($nomeEv)
        $blocos=@(@('Valor estimado',$(if($null -ne $p.valor){[string]$p.valor_texto}else{'Sem estimativa possível (pendência documental excepcional; não é oportunidade)'})),
                  @('Memória de cálculo',$(if($p.memoria){'Nesta aba: fórmulas sobre as linhas, a partir da linha 8'}else{'Linhas do indício nesta aba, a partir da linha 8'})),
                  @($(if([string]$p.classe -eq 'a_apurar'){'Por que não há estimativa'}else{'Por que ainda não está confirmada'}),[string]$p.motivo),
                  @('Documentos específicos',[string]$p.documentos),
                  @('O que faremos ao receber os documentos',[string]$p.apos_receber))
        for($k=0;$k -lt $blocos.Count;$k++){
          if(-not ([string]$blocos[$k][1]).Trim()){throw "Evidência $($p.id): bloco '$($blocos[$k][0])' vazio (R25)"}
          $ev5.Cells.Item($k+1,5).Value2=[string]$blocos[$k][0];$ev5.Cells.Item($k+1,5).Font.Bold=$true
          $ev5.Cells.Item($k+1,6).Value2=[string]$blocos[$k][1];$ev5.Cells.Item($k+1,6).WrapText=$true
        }
        # padrão executivo (29/11/2026): situação identificada e recomendação, os mesmos textos do Painel Final e do e-mail
        if([string]$p.situacao_exec){
          $ev5.Cells.Item(6,5).Value2='Situação identificada';$ev5.Cells.Item(6,5).Font.Bold=$true
          $ev5.Cells.Item(6,6).Value2=[string]$p.situacao_exec;$ev5.Cells.Item(6,6).WrapText=$true
          $ev5.Cells.Item(7,5).Value2='Recomendação';$ev5.Cells.Item(7,5).Font.Bold=$true
          $ev5.Cells.Item(7,6).Value2=[string]$p.recomendacao_exec;$ev5.Cells.Item(7,6).WrapText=$true
        }
        $ev5.Columns.Item(5).ColumnWidth=30;$ev5.Columns.Item(6).ColumnWidth=80
      }
      $nomeEv=$null
      $pendConf+=[pscustomobject]@{id=$p.id;classe=$p.classe;valor=$p.valor;linha=$r}
    }
    $tab=$alvo.Range($alvo.Cells.Item($r0,2),$alvo.Cells.Item($rr,$cab.Count+1))
    $tab.Borders.LineStyle=1;$tab.Borders.Color=12566463;$tab.VerticalAlignment=-4160
    $alvo.Range($alvo.Cells.Item($r0+1,2),$alvo.Cells.Item($rr,$cab.Count+1)).WrapText=$true
    $rt=$rr+1
    $alvo.Cells.Item($rt,2).Value2='Total das oportunidades confirmadas (aprovadas e pacificadas; não inclui estimadas nem teses não pacificadas)'
    $alvo.Cells.Item($rt,2).Font.Bold=$true
    $alvo.Cells.Item($rt,6).Value2=[double]$m.totais.Oportunidade;$alvo.Cells.Item($rt,6).NumberFormatLocal='#'+[string]$xl.International(4)+'##0'+[string]$xl.International(3)+'00'
    Igual $alvo.Cells.Item($rt,6).Value2 $m.totais.Oportunidade 'Total confirmado no quadro de pendentes'
    if($m.totais_nao_pacificado -and [double]$m.totais_nao_pacificado.Oportunidade -ne 0){
      # 29/11/2026: a tese não pacificada aprovada tem subtotal próprio, nunca somado ao confirmado
      $rt++;$alvo.Cells.Item($rt,2).Value2='Teses não pacificadas aprovadas (via judicial; subtotal próprio, fora do total confirmado)'
      $alvo.Cells.Item($rt,2).Font.Bold=$true
      $alvo.Cells.Item($rt,6).Value2=[double]$m.totais_nao_pacificado.Oportunidade;$alvo.Cells.Item($rt,6).NumberFormatLocal='#'+[string]$xl.International(4)+'##0'+[string]$xl.International(3)+'00'
    }
    try{ if([string]$alvo.PageSetup.PrintArea){$alvo.PageSetup.PrintArea=$alvo.Range($alvo.Range([string]$alvo.PageSetup.PrintArea).Cells.Item(1,1),$alvo.Cells.Item($rt,$cab.Count+1)).Address()} }catch{}
  }
  if($m.termo){
    $termo=$wb.Worksheets.Item([string]$m.termo.aba)
    # Localizar pelo texto, de baixo para cima; números fixos não sobrevivem à inserção de linhas.
    $blocos=@();foreach($cfg in $m.termo.blocos){
      $cab=0;foreach($r in 1..300){if([string]$termo.Range(($cfg.coluna_cabecalho+$r)).Value2 -eq [string]$cfg.texto_cabecalho){$cab=$r;break}}
      if(-not $cab){throw "Termo sem cabeçalho $($cfg.texto_cabecalho)"};$blocos+=[pscustomobject]@{cab=$cab;cfg=$cfg}
    }
    foreach($b in ($blocos | Sort-Object cab -Descending)){
      $cfg=$b.cfg;$cab=$b.cab;$fim=0
      foreach($r in ($cab+1)..300){if([string]$termo.Range(($cfg.coluna_total+$r)).Value2 -like ($cfg.texto_total+'*')){$fim=$r;break}}
      if(-not $fim){throw 'Total do Termo não encontrado'}
      $linhas=@($m.linhas | Where-Object tipo -eq $cfg.tipo | Where-Object {-not $_.estimada});$atual=$fim-$cab-1
      while($atual -gt $linhas.Count){$null=$termo.Rows.Item($cab+$atual).Delete();$atual--}
      while($atual -lt $linhas.Count){$null=$termo.Rows.Item($cab+$atual).Copy();$null=$termo.Rows.Item($cab+$atual+1).Insert(-4121);$atual++}
      # Sem itens autorizáveis, a soma do modelo não pode referenciar a linha removida.
      if($linhas.Count -eq 0){$termo.Range(($cfg.coluna_valor+($cab+1))).Formula='=0'}
      for($i=0;$i -lt $linhas.Count;$i++){
        $l=$linhas[$i];$r=$cab+$i+1
        # Nenhuma linha nasce autorizada: 'Não' é o padrão provisório (sem decisão expressa registrada; não é rejeição).
        $termo.Range(($cfg.coluna_autorizacao+$r)).Value2=[string](DecisaoTermo $l)
        $termo.Rows.Item($r).AutoFit()
      }
    }
    $xl.Calculate()
  }
  if($m.termo){
    foreach($cfg in $m.termo.blocos){
      $cab=0;$fim=0
      foreach($r in 1..300){if([string]$termo.Range(($cfg.coluna_cabecalho+$r)).Value2 -eq [string]$cfg.texto_cabecalho){$cab=$r;break}}
      foreach($r in ($cab+1)..300){if([string]$termo.Range(($cfg.coluna_total+$r)).Value2 -like ($cfg.texto_total+'*')){$fim=$r;break}}
      $linhas=@($m.linhas | Where-Object tipo -eq $cfg.tipo | Where-Object {-not $_.estimada})
      if($fim-$cab-1 -ne $linhas.Count){throw 'Termo com quantidade de linhas diferente do registro'}
      $totalTermo=0.0
      for($i=0;$i -lt $linhas.Count;$i++){
        $r=$cab+$i+1;$l=$linhas[$i];$autorizado=[string]$termo.Range(($cfg.coluna_autorizacao+$r)).Value2
        $valorTermo=$termo.Range(($cfg.coluna_valor+$r)).Value2
        # A conferência compara o arquivo com a decisão REGISTRADA (não com ele mesmo).
        $registrada=DecisaoTermo $l
        if($autorizado -ne $registrada){throw "Termo: autorização do item '$($l.item)' é '$autorizado' no arquivo e '$registrada' na decisão registrada"}
        if($autorizado -eq 'Sim'){Igual $valorTermo $l.valor 'Registro x Termo';$totalTermo += [double]$l.valor}
        elseif($valorTermo -and [double]$valorTermo -ne 0){throw 'Termo soma item não autorizado'}
      }
      Igual $termo.Range(($cfg.coluna_valor+$fim)).Value2 ([math]::Round($totalTermo,2)) 'Total Termo'
      # Valores do Termo são estimativas: o total precisa estar rotulado como estimado, nunca como crédito confirmado.
      $rotulo=[string]$termo.Range(($cfg.coluna_total+$fim)).Value2
      $rotuloEstimado=($rotulo -match 'ESTIMAD')
      if(-not $rotuloEstimado){Write-Warning "Termo: total '$rotulo' não está rotulado como estimado"}
      $decisoes=@($linhas | ForEach-Object {[pscustomobject]@{item=$_.item;grau=$_.grau;autorizado=(DecisaoTermo $_)}})
      $termoConferencia+=[pscustomobject]@{tipo=$cfg.tipo;linhas=$linhas.Count;total_autorizado=$totalTermo;rotulo_estimado=$rotuloEstimado;decisoes=$decisoes;ok=$true}
    }
  }
  # Fontes copiadas podem trazer nomes definidos e vínculos para a pasta de origem.
  foreach($link in (Vinculos $wb)){try{$null=$wb.ChangeLink($link,$wb.FullName,1)}catch{}}
  foreach($link in (Vinculos $wb)){$null=$wb.BreakLink($link,1)}
  foreach($nome in @($wb.Names)){if([string]$nome.RefersTo -match '\['){$null=$nome.Delete()}}
  if(@(Vinculos $wb).Count){throw 'Vínculo externo remanescente'}
  # Faixa de cobertura (Diego, 16/11/2026): sem cobertura completa, o Sumário e o Termo saem identificados como PRELIMINAR / NÃO VALIDADO
  # dentro do próprio arquivo. Qualquer falha aqui reprova a montagem: nada é salvo sem a identificação. A linha reservada (Sumário B8:I8,
  # Termo B2:I2) precisa estar vazia; se o modelo mudar, a montagem para em vez de sobrescrever conteúdo.
  $estadoCob=if($m.cobertura -and $m.cobertura.estado){[string]$m.cobertura.estado}else{'cobertura_nao_verificada'}
  $null=$wb.Names.Add('Cobertura_Estado','="'+$estadoCob+'"')
  if($estadoCob -ne 'cobertura_completa'){
    $faixa=if($m.cobertura){[string]$m.cobertura.faixa}else{''}
    if(-not $faixa.Trim()){throw 'Cobertura incompleta sem texto de faixa'}
    $alvosFaixa=@(,@($sum,8))
    if($m.termo -and $m.termo.aba){$alvosFaixa+=,@($wb.Worksheets.Item([string]$m.termo.aba),2)}
    foreach($af in $alvosFaixa){
      $wsF=$af[0];$linhaF=[int]$af[1];$rg=$wsF.Range("B${linhaF}:I${linhaF}")
      if($wsF.Application.WorksheetFunction.CountA($rg) -ne 0 -or [bool]$rg.MergeCells -or $rg.MergeCells -eq $null){throw "Linha $linhaF de $($wsF.Name) reservada à faixa de cobertura não está livre"}
      $rg.Merge();$rg.Value2=[string]$faixa
      $rg.Interior.Color=192;$rg.Font.Color=16777215;$rg.Font.Bold=$true;$rg.Font.Size=11
      $rg.WrapText=$true;$rg.HorizontalAlignment=-4108;$rg.VerticalAlignment=-4108
      $wsF.Rows.Item($linhaF).RowHeight=36
      $wsF.Tab.Color=192
      if([string]$wsF.Range("B${linhaF}").Value2 -ne $faixa){throw "Faixa de cobertura não gravada em $($wsF.Name)"}
      # cabeçalho esquerdo: o central do Termo já tem texto próprio e não pode ser sobrescrito
      Tenta{$wsF.PageSetup.LeftHeader='&B&KC00000PRELIMINAR — NÃO VALIDADO'}|Out-Null
    }
  }
  foreach($aba in $m.abas_muito_ocultas){$wb.Worksheets.Item([string]$aba).Visible=2}
  foreach($ws in @($wb.Worksheets)){if($ws.Visible -eq -1){$null=$ws.Activate();$xl.ActiveWindow.ScrollRow=1;$xl.ActiveWindow.ScrollColumn=1}}
  Tenta{$xl.Calculation=-4105}|Out-Null;Tenta{$xl.ScreenUpdating=$true}|Out-Null
  $null=$sum.Activate();$xl.CalculateFull()
  # 2.3.9: a mensagem diz quais células e fórmulas quebraram (na 112 só dizia a aba e o diagnóstico exigiu abrir o Excel)
  foreach($ws in @($wb.Worksheets)){try{$erros=$ws.UsedRange.SpecialCells(-4123,16);if($erros.Count){$lista=@(@($erros.Cells)|Select-Object -First 5|ForEach-Object{"$($_.Address($false,$false))=$($_.Text) [$($_.Formula)]"}) -join '; ';throw "Erro de fórmula em $($ws.Name): $lista"}}catch{if("$_" -notmatch '0x800A03EC|Nenhuma célula|No cells'){throw}}}
  if((Hash $m.modelo) -ne $hashModelo){throw 'Modelo mudou durante a montagem'}
  $wb.Save();$ok=$true
}finally{
  foreach($origem in $abertos.Values){try{$null=$origem.Close($false)}catch{}}
  if($wb){try{$null=$wb.Close($false)}catch{}}
  if($propExcel){
    # Instância registrada: fecha pastas, Quit, libera COM, verifica que o PID sumiu e só força com a prova de propriedade, como último recurso.
    $fimExcel=Encerrar-InstanciaExcel $xl $propExcel 'montar.ps1'
  }else{
    if($xl){try{$null=$xl.Quit()}catch{}}
    # Quit rejeitado deixa o Excel órfão segurando o candidato (~$candidato) e quebra a tentativa seguinte: encerra o processo desta montagem.
    if($meuExcel){Start-Sleep -Seconds 2;EncerrarExcel $meuExcel}
  }
  if(Test-Path -LiteralPath $tempFontes){try{Remove-Item -LiteralPath $tempFontes -Recurse -Force}catch{}}
}
if(-not (Encerramento-Aceito $fimExcel)){throw "FALHA_ENCERRAMENTO: o Excel desta montagem (PID $($propExcel.Id)) não encerrou ($fimExcel); registro mantido para o controlador."}
if(-not $ok){throw 'Montagem não concluída'}
# A conferência abre outro Excel logo após a montagem: até 3 tentativas com espera, e o log sempre é gravado (antes só se passasse).
$prova=@()
for($tent=1;$tent -le 3;$tent++){
  Start-Sleep -Seconds ($tent*4)
  # Processo separado e limpo: rodar dentro do processo da montagem reprovava com 1 falha o mesmo arquivo que passa isolado.
  try{ $prova=@(& pwsh -NoProfile -File (Join-Path $PSScriptRoot 'conferir_evidencia.ps1') -Arquivo $m.candidato -Raiz $(if($m.raiz_cliente){[string]$m.raiz_cliente}else{[IO.Path]::GetDirectoryName([string]$m.especificacao)}) 2>&1 | ForEach-Object {"$_"}) }catch{ $prova=@($prova)+@("TENTATIVA $tent REPROVADA: $_") }
  $prova | Set-Content -LiteralPath (Join-Path $out 'conferir_evidencia.log') -Encoding utf8
  if(($prova -join "`n") -match 'RESULTADO: 0 falha\(s\)'){break}
}
if(($prova -join "`n") -notmatch 'RESULTADO: 0 falha\(s\)'){throw 'Evidência não passou na conferência (ver conferir_evidencia.log)'}
# Padrão WGM (09/12/2026): aba fora do padrão não bloqueia; fica laranja e listada em `Fora do padrão`.
# Python do parâmetro -Python, isolado (-I); stderr ou falha do conferidor não abortam a montagem: vão ao log.
$encPy=[Console]::OutputEncoding;[Console]::OutputEncoding=[Text.Encoding]::UTF8   # saída UTF-8 (-X utf8), sem cp850
$falhaPadrao=$null
try{ $padrao=@(& $Python -I -X utf8 (Join-Path $PSScriptRoot 'conferir_padrao_wgm.py') $m.candidato --marcar 2>&1 | ForEach-Object {"$_"})
  if($LASTEXITCODE -ne 0){$falhaPadrao="saida=$LASTEXITCODE"} }catch{ $falhaPadrao="$_" }finally{[Console]::OutputEncoding=$encPy}
if($falhaPadrao){$padrao=@($padrao)+@("FALHA: $falhaPadrao")}
$placar=@($padrao -like 'PADRÃO WGM:*') -join ''
$padrao | Set-Content -LiteralPath (Join-Path $out 'conferir_padrao_wgm.log') -Encoding utf8
$rel=[ordered]@{totais=$m.totais;componentes=$conferencia;termo=$termoConferencia;pendentes_validacao=$pendConf;falhas=0;publicado=$false;candidato=$m.candidato
  padrao_wgm=$(if($falhaPadrao){"FALHA na conferência/marcação WGM ($falhaPadrao); $placar; ver conferir_padrao_wgm.log"}elseif($placar){$placar}else{'FALHA: ver conferir_padrao_wgm.log'})}
if($Publicar){
  Fechado $m.destino
  if((Hash $m.destino) -ne $hashDestino){throw 'Destino mudou durante a montagem: oficial preservado'}
  if($hashDestino){
    $dirBackup=Join-Path (Split-Path $m.destino) 'BAK';$null=New-Item -ItemType Directory -Path $dirBackup -Force
    $bak=Join-Path $dirBackup ([IO.Path]::GetFileNameWithoutExtension($m.destino)+'_'+(Get-Date -Format 'yyyyMMdd_HHmmss_fffffff')+[IO.Path]::GetExtension($m.destino))
    Copy-Item -LiteralPath $m.destino -Destination $bak;$rel.backup=$bak
  }
  Copy-Item -LiteralPath $m.candidato -Destination $m.destino -Force;$rel.publicado=$true
}
$rel | ConvertTo-Json -Depth 12 | Set-Content -LiteralPath $m.conferencia -Encoding utf8
$rel | ConvertTo-Json -Depth 6
