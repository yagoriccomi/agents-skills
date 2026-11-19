# Etapas B/C: usa registro + layout do cliente; não lê recortes nem recalcula tributos.
# Modelo é uma cópia preservada do modelo do cliente, sem as evidências a gerar.
param(
  [Parameter(Mandatory,ParameterSetName='Legado')] [string]$Especificacao,
  [Parameter(Mandatory,ParameterSetName='Pacote')] [string]$Plano,
  [string]$Python = (Join-Path $env:LOCALAPPDATA 'Python\pythoncore-3.14-64\python.exe'),
  [Parameter(ParameterSetName='Legado')] [switch]$Publicar
)
$ErrorActionPreference='Stop'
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
function Tenta([scriptblock]$bloco){
  for($tentativa=0;$tentativa -lt 240;$tentativa++){
    try{return & $bloco}catch{if("$_" -match '0x8001010A|0x80010001|rejeitada|ocupad'){Start-Sleep -Milliseconds 500}else{throw}}
  };throw 'Excel ocupado: tentativa encerrada sem publicar'
}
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
# Termo: a autorização é a DECISÃO COMERCIAL registrada no layout (decisao_comercial.autorizado ou autorizacao_termo).
# Sem decisão expressa = 'Não' (não autorizado até decisão; não é rejeição definitiva). Nunca herdada do modelo nem derivada do grau.
function DecisaoTermo($l){
  $d=$(if($l.decisao_comercial -and $l.decisao_comercial.autorizado){[string]$l.decisao_comercial.autorizado}elseif($l.autorizacao_termo){[string]$l.autorizacao_termo}else{'Não'})
  if($d -cnotin 'Sim','Não'){throw "Termo: decisão inválida '$d' para o item '$($l.item)'"}
  if($d -eq 'Sim' -and $l.tipo -eq 'Oportunidade' -and ($l.grau -eq 'Alto' -or [string]$l.situacao -match '^\s*Tese judicial')){throw "Termo: item '$($l.item)' (grau Alto/tese judicial) não pode constar como autorizado no Termo administrativo"}
  return $d
}
function Igual($real,$previsto,[string]$rotulo){
  if($null -eq $real -or -not ($real -is [double] -or $real -is [decimal] -or $real -is [int])){throw "$rotulo sem valor numérico"}
  if((Centavos $real) -ne (Centavos $previsto)){throw "$rotulo : $real != $previsto"}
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
$xl=$null;$wb=$null;$abertos=@{};$conferencia=@();$termoConferencia=@();$ok=$false
$tempFontes=Join-Path ([IO.Path]::GetTempPath()) ('montar_'+[guid]::NewGuid().ToString('N').Substring(0,8));$nFonte=0
try{
  $xl=New-Object -ComObject Excel.Application
  $meuExcel=ExcelDaInstancia $xl;if(-not $meuExcel){Write-Warning '[AVISO] Excel desta montagem não identificado pela janela: se ele não fechar sozinho, não será encerrado à força.'}
  foreach($prop in 'Visible','DisplayAlerts','EnableEvents','AskToUpdateLinks'){Tenta{$xl.$prop=$false}|Out-Null}
  Tenta{$xl.AutomationSecurity=3}|Out-Null
  Tenta{$null=$xl.Workbooks.Open($m.candidato,0)}|Out-Null;$wb=Espera $xl (Split-Path $m.candidato -Leaf)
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
  # Padrão visual da evidência documental (Diego, 15/11/2026): título, cabeçalho azul, datas mm/aaaa, valores 0,00, larguras, bordas,
  # blocos Fonte/Cálculo/Verificação abaixo da tabela, valor do achado em destaque, cor da aba e painel congelado.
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
    $r=$ult+2
    foreach($par in @(@('Fonte',$ev.fonte),@('Cálculo',$ev.calculo),@('Verificação',$ev.verificacao))){
      if($par[1]){
        $ws.Cells.Item($r,1).Value2=[string]$par[0];$ws.Cells.Item($r,1).Font.Bold=$true;$ws.Cells.Item($r,1).VerticalAlignment=-4160
        $faixa=$ws.Range($ws.Cells.Item($r,2),$ws.Cells.Item($r,$ultCol));$faixa.Merge();$ws.Cells.Item($r,2).Value2=([string[]]@($par[1]) -join [Environment]::NewLine)
        $faixa.WrapText=$true;$faixa.VerticalAlignment=-4160
        $linhas=[math]::Max(1,[math]::Ceiling(([string]$par[1]).Length/ [math]::Max(40,$ultCol*14)));$null=$ws.Rows.Item($r).RowHeight=15*$linhas+4;$r++
      }
    }
    try{$ws.Tab.Color=$(if([string]$a.tipo -eq 'Oportunidade'){5287936}else{192})}catch{}
    try{$null=$ws.Activate();$w=$xl.ActiveWindow;$w.DisplayGridlines=$false;$w.Zoom=90;$w.FreezePanes=$false;$w.SplitColumn=0;$w.SplitRow=3;$w.FreezePanes=$true}catch{}
    try{$ws.PageSetup.Orientation=2;$ws.PageSetup.Zoom=$false;$ws.PageSetup.FitToPagesWide=1;$ws.PageSetup.FitToPagesTall=$false}catch{}
  }
  function EstilizarValorInterno($ws,$ev){
    $cv=$ws.Range([string]$ev.celula_valor);$rot=$cv.Offset(0,-1)
    $rot.Font.Bold=$true;$rot.HorizontalAlignment=-4152;$cv.Font.Bold=$true;$cv.NumberFormatLocal=('"R$" #'+[string]$xl.International(4)+'##0'+[string]$xl.International(3)+'00');$cv.Interior.Color=10092543
    $cv.Borders.LineStyle=1;$rot.Borders.LineStyle=1;$null=$ws.Columns.Item($cv.Column).ColumnWidth=18;$null=$ws.Columns.Item($rot.Column).ColumnWidth=22
  }
  function ComRepeticao([scriptblock]$bloco){
    for($i=1;$i -le 40;$i++){ try{ & $bloco; return }catch{ if($i -eq 40){throw}; Start-Sleep -Milliseconds 600 } }
  }
  function FormatarDocumental($ws,$ev,$a){ ComRepeticao { FormatarDocumentalInterno $ws $ev $a } }
  function EstilizarValor($ws,$ev){ ComRepeticao { EstilizarValorInterno $ws $ev } }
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
  }}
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
    $ws.Range('A3:D3').Merge();$ws.Range('A3').WrapText=$true;$ws.Rows.Item(3).RowHeight=60
    $ws.PageSetup.PrintArea="A1:D$r";$ws.PageSetup.Zoom=$false;$ws.PageSetup.FitToPagesWide=1;$ws.PageSetup.FitToPagesTall=1
    $xl.Calculate();Igual $ws.Range("D$r").Value2 $grupo.valor "Grupo $($grupo.aba)"
  }}
  # O modelo conserva fórmulas de escopo, base legal e percentuais.
  foreach($cfg in $m.sumario.tabelas){
    $lo=$sum.ListObjects.Item([string]$cfg.nome);$linhas=@($m.linhas | Where-Object tipo -eq $cfg.tipo)
    if($linhas.Count -lt 1){throw 'Bloco vazio: usar modelo sem essa tabela; não criar linha fictícia'}
    while($lo.ListRows.Count -lt $linhas.Count){$null=$lo.ListRows.Add()}
    while($lo.ListRows.Count -gt $linhas.Count){$null=$lo.ListRows.Item($lo.ListRows.Count).Delete()}
    for($i=0;$i -lt $linhas.Count;$i++){
      $l=$linhas[$i];$linha=$lo.DataBodyRange.Rows.Item($i+1)
      $linha.Cells.Item(1,[int]$cfg.colunas.item).Value2=[string]$l.item
      $linha.Cells.Item(1,[int]$cfg.colunas.valor).Value2=[double]$l.valor
      $linha.Cells.Item(1,[int]$cfg.colunas.grau).Value2=[string]$l.grau
      $cel=$linha.Cells.Item(1,[int]$cfg.colunas.situacao);$fonte=$cel.Font.Name;$tamanho=$cel.Font.Size
      Link $sum ($cel.Address($false,$false)) ((EnderecoAba $l.aba)+'!A1') ([string]$l.situacao)
      $cel.Font.Name=$fonte;$cel.Font.Size=$tamanho;$cel.Font.Color=0;$cel.Font.Underline=-4142
      # Base legal de linhas agrupadas deve incluir todos os tratamentos; expressão vem do cliente.
      if($l.formula_base_legal){$linha.Cells.Item(1,[int]$cfg.colunas.base_legal).Formula=[string]$l.formula_base_legal}
      $linha.EntireRow.AutoFit();Igual $linha.Cells.Item(1,[int]$cfg.colunas.valor).Value2 $l.valor 'Registro x Sumário'
    }
    $xl.Calculate()
    Igual $lo.TotalsRowRange.Cells.Item(1,[int]$cfg.colunas.valor).Value2 $m.totais.($cfg.tipo) 'Total Sumário'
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
    $cab=@('Nº','Oportunidade','Situação','Período','Valor estimado / faixa (R$)','Risco','Principal premissa','Pendência de validação','Documentos a enviar','Sobreposição / efeito','Referência')
    $r0=$ini+2
    for($c=0;$c -lt $cab.Count;$c++){$alvo.Cells.Item($r0,$c+2).Value2=$cab[$c]}
    $hdr=$alvo.Range($alvo.Cells.Item($r0,2),$alvo.Cells.Item($r0,$cab.Count+1))
    $hdr.Interior.Color=7884319;$hdr.Font.Color=16777215;$hdr.Font.Bold=$true;$hdr.WrapText=$true
    $n=0
    foreach($p in $pend){
      $n++;$r=$r0+$n
      $vals=@(("P"+$n),[string]$p.titulo,[string]$p.rotulo_classe,[string]$p.periodo,[string]$p.valor_texto,[string]$p.grau,[string]$p.premissa,[string]$p.pendencia,[string]$p.documentos,(([string]$p.sobreposicao+' '+[string]$p.efeito).Trim()),[string]$p.referencia)
      for($c=0;$c -lt $vals.Count;$c++){$cel=$alvo.Cells.Item($r,$c+2);$cel.NumberFormat='@';$cel.Value2=$vals[$c]}
      if([string]$alvo.Cells.Item($r,6).Value2 -ne [string]$p.valor_texto){throw "Quadro de pendentes: valor divergente em $($p.id)"}
      $pendConf+=[pscustomobject]@{id=$p.id;classe=$p.classe;valor=$p.valor;linha=$r}
    }
    $tab=$alvo.Range($alvo.Cells.Item($r0,2),$alvo.Cells.Item($r0+$n,$cab.Count+1))
    $tab.Borders.LineStyle=1;$tab.Borders.Color=12566463;$tab.VerticalAlignment=-4160
    $alvo.Range($alvo.Cells.Item($r0+1,2),$alvo.Cells.Item($r0+$n,$cab.Count+1)).WrapText=$true
    $rt=$r0+$n+1
    $alvo.Cells.Item($rt,2).Value2='Total confirmado (não inclui o quadro acima)'
    $alvo.Cells.Item($rt,2).Font.Bold=$true
    $alvo.Cells.Item($rt,6).Value2=[double]$m.totais.Oportunidade;$alvo.Cells.Item($rt,6).NumberFormatLocal='#'+[string]$xl.International(4)+'##0'+[string]$xl.International(3)+'00'
    Igual $alvo.Cells.Item($rt,6).Value2 $m.totais.Oportunidade 'Total confirmado no quadro de pendentes'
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
      $linhas=@($m.linhas | Where-Object tipo -eq $cfg.tipo);$atual=$fim-$cab-1
      while($atual -gt $linhas.Count){$null=$termo.Rows.Item($cab+$atual).Delete();$atual--}
      while($atual -lt $linhas.Count){$null=$termo.Rows.Item($cab+$atual).Copy();$null=$termo.Rows.Item($cab+$atual+1).Insert(-4121);$atual++}
      for($i=0;$i -lt $linhas.Count;$i++){
        $l=$linhas[$i];$r=$cab+$i+1
        $termo.Range(($cfg.coluna_autorizacao+$r)).Value2=(DecisaoTermo $l)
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
      $linhas=@($m.linhas | Where-Object tipo -eq $cfg.tipo)
      if($fim-$cab-1 -ne $linhas.Count){throw 'Termo com quantidade de linhas diferente do registro'}
      $totalTermo=0.0
      for($i=0;$i -lt $linhas.Count;$i++){
        $r=$cab+$i+1;$l=$linhas[$i];$autorizado=[string]$termo.Range(($cfg.coluna_autorizacao+$r)).Value2
        # A conferência compara o arquivo com a decisão REGISTRADA (não com ele mesmo).
        $registrada=DecisaoTermo $l
        if($autorizado -ne $registrada){throw "Termo: autorização do item '$($l.item)' é '$autorizado' no arquivo e '$registrada' na decisão registrada"}
        $valorTermo=$termo.Range(($cfg.coluna_valor+$r)).Value2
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
  foreach($aba in $m.abas_muito_ocultas){$wb.Worksheets.Item([string]$aba).Visible=2}
  foreach($ws in @($wb.Worksheets)){if($ws.Visible -eq -1){$null=$ws.Activate();$xl.ActiveWindow.ScrollRow=1;$xl.ActiveWindow.ScrollColumn=1}}
  Tenta{$xl.Calculation=-4105}|Out-Null;Tenta{$xl.ScreenUpdating=$true}|Out-Null
  $null=$sum.Activate();$xl.CalculateFull()
  foreach($ws in @($wb.Worksheets)){try{$erros=$ws.UsedRange.SpecialCells(-4123,16);if($erros.Count){throw "Erro de fórmula em $($ws.Name)"}}catch{if("$_" -notmatch '0x800A03EC|Nenhuma célula|No cells'){throw}}}
  if((Hash $m.modelo) -ne $hashModelo){throw 'Modelo mudou durante a montagem'}
  $wb.Save();$ok=$true
}finally{
  foreach($origem in $abertos.Values){try{$null=$origem.Close($false)}catch{}}
  if($wb){try{$null=$wb.Close($false)}catch{}}
  if($xl){try{$null=$xl.Quit()}catch{}}
  # Quit rejeitado deixa o Excel órfão segurando o candidato (~$candidato) e quebra a tentativa seguinte: encerra o processo desta montagem.
  if($meuExcel){Start-Sleep -Seconds 2;EncerrarExcel $meuExcel}
  if(Test-Path -LiteralPath $tempFontes){try{Remove-Item -LiteralPath $tempFontes -Recurse -Force}catch{}}
}
if(-not $ok){throw 'Montagem não concluída'}
# A conferência abre outro Excel logo após a montagem: até 3 tentativas com espera, e o log sempre é gravado (antes só se passasse).
$prova=@()
for($tent=1;$tent -le 3;$tent++){
  Start-Sleep -Seconds ($tent*4)
  # Processo separado e limpo: rodar dentro do processo da montagem reprovava com 1 falha o mesmo arquivo que passa isolado.
  try{ $prova=@(& pwsh -NoProfile -File (Join-Path $PSScriptRoot 'conferir_evidencia.ps1') -Arquivo $m.candidato -Raiz ([IO.Path]::GetDirectoryName([string]$m.especificacao)) 2>&1 | ForEach-Object {"$_"}) }catch{ $prova=@($prova)+@("TENTATIVA $tent REPROVADA: $_") }
  $prova | Set-Content -LiteralPath (Join-Path $out 'conferir_evidencia.log') -Encoding utf8
  if(($prova -join "`n") -match 'RESULTADO: 0 falha\(s\)'){break}
}
if(($prova -join "`n") -notmatch 'RESULTADO: 0 falha\(s\)'){throw 'Evidência não passou na conferência (ver conferir_evidencia.log)'}
$rel=[ordered]@{totais=$m.totais;componentes=$conferencia;termo=$termoConferencia;pendentes_validacao=$pendConf;falhas=0;publicado=$false;candidato=$m.candidato}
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
