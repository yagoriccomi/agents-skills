param([Parameter(Mandatory)] [string]$Plano)
$ErrorActionPreference='Stop'
. (Join-Path $PSScriptRoot '../../scripts/pivot_memoria.ps1')
# Excel ocupado rejeita a chamada (0x80010001) ou, na leitura de propriedade, devolve $null em silêncio: o erro seguinte (método/propriedade de nulo) também é repetido.
function Tenta([scriptblock]$bloco){
  for($tentativa=0;$tentativa -lt 240;$tentativa++){
    try{return & $bloco}catch{if("$_" -match '0x8001010A|0x80010001|rejeitada|ocupad|null-valued|valor nulo|cannot be found on this object'){Start-Sleep -Milliseconds 500}else{throw}}
  };throw 'Excel ocupado: tentativa encerrada sem publicar'
}
# 2.2.13 (454): o COM repete sozinho toda chamada que o Excel ocupado rejeita (não só as envoltas em Tenta)
. (Join-Path $PSScriptRoot 'filtro_com.ps1'); $null=Registrar-FiltroCOM
function Espera($excel,$nome){
  for($tentativa=0;$tentativa -lt 240;$tentativa++){
    try{$pasta=$excel.Workbooks.Item($nome);if($pasta.Worksheets.Count -gt 0){return $pasta}}catch{}
    Start-Sleep -Milliseconds 300
  };throw "Excel não abriu: $nome"
}
# Nomes das abas lidos um a um, com repetição. A enumeração por pipeline (Worksheets | ForEach-Object Name) devolve $null em silêncio quando o Excel
# rejeita a chamada (RPC_E_CALL_REJECTED): a lista saía com nomes vazios e a aba copiada chegava ao chamador como $null.
function NomesAbas($pasta){
  for($t=0;$t -lt 240;$t++){
    $n=[int](Tenta {$pasta.Worksheets.Count});$nomes=@();$lido=$true
    for($i=1;$i -le $n;$i++){
      $aba=Tenta {$pasta.Worksheets.Item($i)}
      $nome=if($null -ne $aba){[string](Tenta {$aba.Name})}else{''}
      if([string]::IsNullOrEmpty($nome)){$lido=$false;break}
      $nomes+=$nome
    }
    if($lido -and $nomes.Count -eq $n){return ,$nomes}
    Start-Sleep -Milliseconds 250
  }
  throw 'O Excel não devolveu os nomes das abas da pasta de destino'
}
function AbaCopiada($pasta,$existentes){
  for($i=0;$i -lt 100;$i++){
    $novas=@((NomesAbas $pasta) | Where-Object { $_ -notin $existentes })
    if($novas.Count -eq 1){
      $aba=Tenta {$pasta.Worksheets.Item([string]$novas[0])}
      if($null -ne $aba){return $aba}
    }
    Start-Sleep -Milliseconds 100
  }
  throw 'O Excel não disponibilizou a nova aba de evidência na pasta de destino'
}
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
function Link($aba,[string]$celula,[string]$alvo,[string]$texto){
  $cel=$aba.Range($celula);if($cel.Hyperlinks.Count){$null=$cel.Hyperlinks.Delete()}
  $null=$aba.Hyperlinks.Add($cel,'',$alvo,'Ver evidência',$texto)
  $cel.WrapText=$true
}
function EnderecoAba([string]$nome){return "'"+$nome.Replace("'","''")+"'"}
function Vinculos($pasta){$links=$pasta.LinkSources(1);if($null -ne $links){return @($links)};return @()}
function SemSegmentacao($pasta,[string]$aba){
  for($i=$pasta.SlicerCaches.Count;$i -ge 1;$i--){
    $sc=$pasta.SlicerCaches.Item($i);$ligado=$false;$tabelas=@()
    for($j=1;$j -le $sc.PivotTables.Count;$j++){$pt=$sc.PivotTables.Item($j);if($pt.Parent.Name -eq $aba){$ligado=$true;$tabelas+=$pt}}
    if($ligado){
      # Dinâmica copiada chega sem os registros do cache ("salvo sem os dados subjacentes") quando já há outra evidência na pasta, e a
      # exclusão da segmentação falha. Com a origem aberta, atualizar antes o cache das tabelas ligadas a ela torna a exclusão possível.
      foreach($pt in $tabelas){try{$null=$pt.PivotCache().Refresh()}catch{}}
      $null=$sc.Delete()
    }
  }
}
$m=Get-Content -Raw -Encoding utf8 -LiteralPath $Plano | ConvertFrom-Json
foreach($arquivo in $m.modelo,$m.destino,$m.candidato){Fechado $arquivo}
$hashModelo=Hash $m.modelo;$hashDestino=Hash $m.destino
if(-not $hashModelo){throw 'Modelo não encontrado'}
if(Test-Path -LiteralPath $m.candidato){throw 'Candidato já existe'}
Copy-Item -LiteralPath $m.modelo -Destination $m.candidato -Force
$xl=$null;$wb=$null;$abertos=@{};$conferencia=@();$termoConferencia=@();$ok=$false
try{
  $xl=New-Object -ComObject Excel.Application
  foreach($prop in 'Visible','DisplayAlerts','EnableEvents','AskToUpdateLinks'){Tenta{$xl.$prop=$false}|Out-Null}
  Tenta{$xl.AutomationSecurity=3}|Out-Null
  Tenta{$null=$xl.Workbooks.Open($m.candidato,0)}|Out-Null;$wb=Espera $xl (Split-Path $m.candidato -Leaf)
  $sum=$wb.Worksheets.Item([string]$m.sumario.aba)
  if($m.abas_pool){
    # Excel pode inserir uma cópia antes da última aba oculta.
    $ultima=$wb.Sheets.Item($wb.Sheets.Count)
    $visibilidade=$ultima.Visible
    $ultima.Visible=-1
    $ponto=0
  }
  function AbrirOrigem([string]$arquivo){
    if(-not $abertos.ContainsKey($arquivo)){
      # Workbooks.Item usa só o nome: origens homônimas seriam ambíguas.
      if(@($abertos.Keys | Where-Object {(Split-Path $_ -Leaf) -eq (Split-Path $arquivo -Leaf)}).Count){throw 'Origens com o mesmo nome em pastas diferentes'}
      Tenta{$null=$xl.Workbooks.Open($arquivo,0,$true)}|Out-Null
      $abertos[$arquivo]=Espera $xl (Split-Path $arquivo -Leaf)
    };return $abertos[$arquivo]
  }
  # 2.3.14 (caso de referência): memória de cálculo do motor copiada com as fórmulas (aba autocontida); C6 recalculado tem de
  # dar o valor do registro (antes a evidência repetia o valor da IA)
  function CopiarMemoria([string]$arquivo,[string]$nome,$valor,[string]$rotulo,[string]$idPonto){
    $src=AbrirOrigem $arquivo
    if($m.abas_pool){$existentes=NomesAbas $wb}
    Tenta{$null=$src.Worksheets.Item('Memoria').Copy([Type]::Missing,$wb.Worksheets.Item($wb.Worksheets.Count))}|Out-Null
    if($m.abas_pool){$mw=AbaCopiada $wb $existentes}else{$mw=$xl.ActiveSheet}
    if($null -eq $mw){throw "${rotulo}: aba da memória copiada não localizada"}
    Tenta{$mw.Name=$nome}|Out-Null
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
  foreach($nome in $m.abas_remover){$null=$wb.Worksheets.Item([string]$nome).Delete()}
  foreach($grupo in $m.linhas){foreach($a in $grupo.componentes){
    $aliases=@{};$ev=$a.evidencia;$origem=AbrirOrigem ([string]$ev.arquivo)
    if($ev.tipo -eq 'documental'){
      if(-not $ev.faixa_origem){throw "$($a.id): evidência documental exige faixa_origem"}
      if($origem.Worksheets.Item([string]$ev.aba_origem).PivotTables().Count){throw "$($a.id): aba com dinâmica exige evidência do tipo consulta"}
      $ws=$wb.Worksheets.Add([Type]::Missing,$wb.Worksheets.Item($wb.Worksheets.Count));$ws.Name=[string]$a.aba
      $null=$origem.Worksheets.Item([string]$ev.aba_origem).Range([string]$ev.faixa_origem).Copy($ws.Range('A3'))
    }else{
      if($m.abas_pool){$existentes=NomesAbas $wb}
      Tenta{$null=$origem.Worksheets.Item([string]$ev.aba_origem).Copy([Type]::Missing,$wb.Worksheets.Item($wb.Worksheets.Count))}|Out-Null
      # After da última aba pode inserir antes de uma veryHidden; usar ActiveSheet.
      if($m.abas_pool){$ws=AbaCopiada $wb $existentes}else{$ws=$xl.ActiveSheet}
      if($null -eq $ws){throw "$($a.id): aba de evidência copiada não localizada"}
      Tenta{$ws.Name=[string]$a.aba}|Out-Null
      if($ws.PivotTables().Count -lt 1){throw "$($a.id): origem sem dinâmica; não fabricar outra"}
      $pivots=@();for($n=1;$n -le $ws.PivotTables().Count;$n++){$pivots+= $ws.PivotTables($n)}
      foreach($pt in $pivots){
        for($n=1;$n -le $pt.CalculatedFields().Count;$n++){$cf=$pt.CalculatedFields().Item($n);if([string]$cf.Name -in $a.colunas){throw "Colisão entre coluna da base e campo calculado: $($cf.Name)"}}
      }
      SemSegmentacao $wb $ws.Name
      $baseOrigem=AbrirOrigem ([string]$a.base)
      if($m.abas_pool){$existentes=NomesAbas $wb}
      Tenta{$null=$baseOrigem.Worksheets.Item(1).Copy($ws)}|Out-Null
      if($m.abas_pool){$bs=AbaCopiada $wb $existentes}else{$bs=$xl.ActiveSheet}
      if($null -eq $bs){throw "$($a.id): aba de base copiada não localizada"}
      Tenta{$bs.Name=[string]$a.base_aba}|Out-Null
      $tb=Tenta{$bs.ListObjects.Add(1,$bs.Range('A1').CurrentRegion,[Type]::Missing,1)};Tenta{$tb.Name=[string]$a.tabela}|Out-Null
      Tenta{$null=$wb.Activate()}|Out-Null;Tenta{$null=$bs.Activate()}|Out-Null
      $fonte=(EnderecoAba $bs.Name)+'!'+(Tenta{$tb.Range.Address($true,$true,-4150)})
      $pc=Tenta{$wb.PivotCaches().Create(1,$fonte)};$primeira=$null
      foreach($pt in $pivots){
        if($null -eq $primeira){Tenta{$null=$pt.ChangePivotCache($pc)}|Out-Null;$primeira=$pt}else{Tenta{$pt.CacheIndex=$primeira.CacheIndex}|Out-Null}
        foreach($campo in $ev.liberar){Tenta{$null=$pt.PivotFields([string]$campo).ClearAllFilters()}|Out-Null}
        $aliases=@{}
        foreach($medida in $ev.medidas){
          $encontrada=$null
          for($k=1;$k -le $pt.DataFields().Count;$k++){
            $existente=$pt.DataFields($k)
            if(($existente.SourceName -eq $medida.campo -or $existente.SourceName -in $medida.equivalentes) -and $existente.Function -eq -4157){
              $encontrada=$existente
              break
            }
          }
          if(-not $encontrada){
            $encontrada=Tenta{$pt.AddDataField($pt.PivotFields([string]$medida.campo),[string]$medida.titulo,-4157)}
          }
          $aliases[$medida.chave]=[string]$encontrada.Name
        }
        Tenta{$null=$pt.RefreshTable()}|Out-Null
        Ordenar-Evidencia $pt
      }
      Tenta{$bs.Visible=0}|Out-Null
    }
    foreach($faixa in $ev.limpar){Tenta{$null=$ws.Range([string]$faixa).ClearContents()}|Out-Null}
    if($ev.formulas){foreach($formula in $ev.formulas.PSObject.Properties){$expr=[string]$formula.Value
      foreach($chave in $aliases.Keys){$expr=$expr.Replace('{'+$chave+'}', $aliases[$chave].Replace('"','""'))}
      Tenta{$ws.Range($formula.Name).Formula=$expr}|Out-Null}}
    if($ev.titulo){Tenta{$ws.Range('A2').Value2=[string]$ev.titulo}|Out-Null}
    $retorno='A1'
    if($m.abas_pool){$ponto++;$retorno='F'+($ponto+5)}
    Link $ws 'A1' ((EnderecoAba $m.sumario.aba)+'!'+$retorno) 'Voltar ao Sumário'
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
  if($m.abas_pool -and $m.faixa_preliminar){
    # Faixa PRELIMINAR na linha 4 da grade (vazia no modelo do Pool): cobertura incompleta e estimadas fora do total confirmado.
    $fx=$sum.Range('A4');$fx.Value2=[string]$m.faixa_preliminar;$fx.Font.Bold=$true;$fx.Font.Color=192
  }
  if($m.abas_pool -and $m.frentes_fora -and @($m.frentes_fora).Count){
    # Frentes sem linha na grade do Pool (sem item no Catálogo, sem valor defensável ou sem evidência montada) ganham aba visível ao fim:
    # nenhuma frente do diagnóstico fica sem destino. A grade e as listas de seleção do Pool não mudam.
    $ff=Tenta {$wb.Worksheets.Add([Type]::Missing,$wb.Worksheets.Item($wb.Worksheets.Count))}
    Tenta{$ff.Name=[string]$m.nome_frentes_fora}|Out-Null
    $cab='ID','Tipo','Frente','Valor estimado R$ (fora do total confirmado)','Situação','Classificação','Via de monetização','Por que não está na grade','O que falta','Fundamentação técnica'
    for($c=0;$c -lt $cab.Count;$c++){$ff.Cells.Item(4,$c+1).Value2=$cab[$c]}
    $r=5
    foreach($f in @($m.frentes_fora)){
      $ff.Cells.Item($r,1).Value2=[string]$f.id;$ff.Cells.Item($r,2).Value2=[string]$f.tipo;$ff.Cells.Item($r,3).Value2=[string]$f.titulo
      if($null -ne $f.valor){$ff.Cells.Item($r,4).Value2=[double]$f.valor}else{$ff.Cells.Item($r,4).Value2='a apurar'}
      $ff.Cells.Item($r,5).Value2=[string]$f.situacao;$ff.Cells.Item($r,6).Value2=[string]$f.classificacao;$ff.Cells.Item($r,7).Value2=[string]$f.via
      $ff.Cells.Item($r,8).Value2=[string]$f.motivo;$ff.Cells.Item($r,9).Value2=[string]$f.falta;$ff.Cells.Item($r,10).Value2=[string]$f.fundamentacao
      if($m.exige_memoria -and $null -ne $f.valor -and -not $f.memoria){throw "Frente fora da grade $($f.id): valor sem memória de cálculo"}
      if($f.memoria){
        $mw=CopiarMemoria ([string]$f.memoria) ([string]$f.memoria_aba) $f.valor "Memória $($f.id)" $f.id
        Link $ff ("C$r") ((EnderecoAba $mw.Name)+'!A1') ([string]$f.titulo)
        Link $mw 'A5' ((EnderecoAba $ff.Name)+"!A$r") 'Voltar às frentes fora da grade'
      }
      $r++
    }
    $ff.Range('A2').Value2=[string]$m.nota_frentes_fora
    if($m.faixa_preliminar){$ff.Range('A3').Value2=[string]$m.faixa_preliminar;$ff.Range('A3').Font.Bold=$true;$ff.Range('A3').Font.Color=192}
    $ff.Range('A4:J4').Font.Bold=$true;$ff.Range('A4:J4').Interior.Color=7884319;$ff.Range('A4:J4').Font.Color=16777215
    $ff.Range("D5:D$($r-1)").NumberFormat='#,##0.00'
    $ff.Range("A4:J$($r-1)").WrapText=$true;$ff.Range("A4:J$($r-1)").VerticalAlignment=-4160
    foreach($par in @(@('A',8),@('B',13),@('C',42),@('D',20),@('E',44),@('F',16),@('G',30),@('H',44),@('I',44),@('J',60))){$ff.Columns.Item($par[0]).ColumnWidth=$par[1]}
    Link $ff 'A1' ((EnderecoAba $m.sumario.aba)+'!A1') 'Voltar à grade do Pool'
    $ff.Range('A1').Interior.Color=7884319;$ff.Range('A1').Font.Color=16777215
  }
  if($m.abas_pool -and $m.fundamentacao -and @($m.fundamentacao).Count){
    # P1-28 (caso de referência): a grade e as frentes fora dela falam com o empresário; a fundamentação técnica inteira de cada
    # item fica nesta aba, ao fim. A grade e as listas de seleção do Pool não mudam.
    $ft=Tenta {$wb.Worksheets.Add([Type]::Missing,$wb.Worksheets.Item($wb.Worksheets.Count))}
    Tenta{$ft.Name='Fundamentação técnica'}|Out-Null
    $ft.Range('A2').Value2='Fundamentação técnica de cada item (dispositivos, premissas, cálculo e via). O texto ao empresário está na grade e nas frentes fora da grade.'
    $cab='ID','Tipo','Item','Fundamentação técnica'
    for($c=0;$c -lt $cab.Count;$c++){$ft.Cells.Item(4,$c+1).Value2=$cab[$c]}
    $r=5
    foreach($x in @($m.fundamentacao)){
      $ft.Cells.Item($r,1).Value2=[string]$x.id;$ft.Cells.Item($r,2).Value2=[string]$x.tipo;$ft.Cells.Item($r,3).Value2=[string]$x.titulo
      $ft.Cells.Item($r,4).Value2=[string]$x.texto;$r++
    }
    $ft.Range('A4:D4').Font.Bold=$true;$ft.Range('A4:D4').Interior.Color=7884319;$ft.Range('A4:D4').Font.Color=16777215
    $ft.Range("A4:D$($r-1)").WrapText=$true;$ft.Range("A4:D$($r-1)").VerticalAlignment=-4160
    foreach($par in @(@('A',8),@('B',13),@('C',42),@('D',110))){$ft.Columns.Item($par[0]).ColumnWidth=$par[1]}
    Link $ft 'A1' ((EnderecoAba $m.sumario.aba)+'!A1') 'Voltar à grade do Pool'
    $ft.Range('A1').Interior.Color=7884319;$ft.Range('A1').Font.Color=16777215
  }
  if($m.abas_pool){
    $ultima.Visible=$visibilidade
    for($i=0;$i -lt $m.linhas.Count;$i++){
      $l=$m.linhas[$i];$a=$l.componentes[0];$n=$i+6
      $linha=$sum.Range("A${n}:J${n}")
      $ev=$wb.Worksheets.Item([string]$a.aba)
      $null=$wb.Names.Add(('Linha_'+$a.id),'='+(EnderecoAba $sum.Name)+'!'+$linha.Address())
      $null=$wb.Names.Add(('Achado_'+$a.id),'='+(EnderecoAba $ev.Name)+'!'+$ev.Range([string]$a.evidencia.celula_valor).Address())
      foreach($par in @(@(2,'item'),@(4,'tipo'),@(5,'esfera'),@(6,'situacao'),@(9,'grau'),@(10,'recomendacao'))){
        $cel=$linha.Cells.Item(1,$par[0]);$cel.Value2=[string]$l.($par[1])
      }
      $linha.Cells.Item(1,8).Value2=[double]$l.valor
      $cel=$linha.Cells.Item(1,6)
      # O Excel aplica seu estilo de hiperlink. Guardar e repor o formato da célula.
      $formato=$ev.Cells.Item($ev.UsedRange.Row+$ev.UsedRange.Rows.Count+1,1)
      $null=$cel.Copy();$null=$formato.PasteSpecial(-4122)
      if($cel.Hyperlinks.Count){$cel.Hyperlinks.Delete()}
      $null=$sum.Hyperlinks.Add($cel,'',((EnderecoAba $ev.Name)+'!A1'),'Ver evidência',[string]$l.situacao)
      $null=$formato.Copy();$null=$cel.PasteSpecial(-4122);$null=$formato.Clear()
      $null=$linha.EntireRow.AutoFit()
    }
  }
  # O modelo conserva fórmulas de escopo, base legal e percentuais.
  foreach($cfg in $m.sumario.tabelas){
    $lo=$sum.ListObjects.Item([string]$cfg.nome);$linhas=@($m.linhas | Where-Object tipo -eq $cfg.tipo)
    if($linhas.Count -lt 1){throw 'Bloco vazio: usar modelo sem essa tabela; não criar linha fictícia'}
    while($lo.ListRows.Count -lt $linhas.Count){$null=$lo.ListRows.Add()}
    while($lo.ListRows.Count -gt $linhas.Count){$null=$lo.ListRows.Item($lo.ListRows.Count).Delete()}
    for($i=0;$i -lt $linhas.Count;$i++){
      $l=$linhas[$i];$linha=$lo.DataBodyRange.Rows.Item($i+1)
      if($cfg.colunas.numero -and $null -ne $l.numero_exibido){$linha.Cells.Item(1,[int]$cfg.colunas.numero).Value2=[double]$l.numero_exibido}
      $a=$l.componentes[0]
      $null=$wb.Names.Add(('Achado_'+$a.id),'='+(EnderecoAba $a.aba)+'!'+$wb.Worksheets.Item([string]$a.aba).Range([string]$a.evidencia.celula_valor).Address())
      $null=$wb.Names.Add(('Linha_'+$a.id),'='+(EnderecoAba $sum.Name)+'!'+$linha.Address())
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
        if($l.tipo -eq 'Oportunidade' -and $l.grau -eq 'Alto'){$termo.Range(($cfg.coluna_autorizacao+$r)).Value2='Não'}
        elseif($l.autorizacao_termo){$termo.Range(($cfg.coluna_autorizacao+$r)).Value2=[string]$l.autorizacao_termo}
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
        $valorTermo=$termo.Range(($cfg.coluna_valor+$r)).Value2
        if($autorizado -eq 'Sim'){Igual $valorTermo $l.valor 'Registro x Termo';$totalTermo += [double]$l.valor}
        elseif($valorTermo -and [double]$valorTermo -ne 0){throw 'Termo soma item não autorizado'}
      }
      Igual $termo.Range(($cfg.coluna_valor+$fim)).Value2 ([math]::Round($totalTermo,2)) 'Total Termo'
      $termoConferencia+=[pscustomobject]@{tipo=$cfg.tipo;linhas=$linhas.Count;total_autorizado=$totalTermo;ok=$true}
    }
  }
  # Fontes copiadas podem trazer nomes definidos e vínculos para a pasta de origem.
  foreach($link in (Vinculos $wb)){try{$null=$wb.ChangeLink($link,$wb.FullName,1)}catch{}}
  foreach($link in (Vinculos $wb)){$null=$wb.BreakLink($link,1)}
  foreach($nome in @($wb.Names)){if([string]$nome.RefersTo -match '\['){$null=$nome.Delete()}}
  if(@(Vinculos $wb).Count){throw 'Vínculo externo remanescente'}
  foreach($aba in $m.abas_muito_ocultas){$wb.Worksheets.Item([string]$aba).Visible=2}
  foreach($ws in @($wb.Worksheets)){if($ws.Visible -eq -1){$null=$ws.Activate();$xl.ActiveWindow.ScrollRow=1;$xl.ActiveWindow.ScrollColumn=1}}
  $null=$sum.Activate();$xl.CalculateFull()
  . (Join-Path $PSScriptRoot 'formatar_sumario.ps1')
  if(-not $m.abas_pool){Formatar-SumarioExecutivo $sum}
  foreach($ws in @($wb.Worksheets)){if($m.abas_pool -and $ws.ProtectContents){continue};try{$erros=$ws.UsedRange.SpecialCells(-4123,16);if($erros.Count){throw "Erro de fórmula em $($ws.Name)"}}catch{if("$_" -notmatch '0x800A03EC|Nenhuma célula|No cells'){throw}}}
  if((Hash $m.modelo) -ne $hashModelo){throw 'Modelo mudou durante a montagem'}
  $wb.Save();$ok=$true
}finally{
  foreach($origem in $abertos.Values){try{$null=$origem.Close($false)}catch{}}
  if($wb){try{$null=$wb.Close($false)}catch{}}
  if($xl){try{$null=$xl.Quit()}catch{}}
}
if(-not $ok){throw 'Montagem não concluída'}
. (Join-Path $PSScriptRoot 'conferir_detalhe.ps1')
function Conferir-Dinamicas($a,$ws){
  $base=$wb.Worksheets.Item([string]$a.base_aba)
  $tb=$base.ListObjects.Item([string]$a.tabela)
  if($base.Visible -ne 0 -or $tb.ListRows.Count -ne $a.linhas_origem.Count){throw 'Base interna divergente'}
  if($ws.PivotTables().Count -lt 1){throw 'Dinâmica ausente'}
  for($n=1;$n -le $ws.PivotTables().Count;$n++){
    Tenta{$null=$ws.Activate()}|Out-Null
    $pt=Tenta{$ws.PivotTables().Item($n)}
    Tenta{$null=$pt.RefreshTable()}|Out-Null
    # AllItemsVisible pode depender da aba ativa. A prova é o detalhe do total.
    $dados=Tenta{$pt.DataBodyRange}
    if($m.abas_pool){
      $campo=Tenta{$pt.DataFields(1)}
      $cel=Tenta{$pt.GetPivotData($campo.Name)}
    }else{$cel=$dados.Cells.Item($dados.Rows.Count,$dados.Columns.Count)}
    Tenta{[void][System.__ComObject].InvokeMember('ShowDetail',[Reflection.BindingFlags]::SetProperty,$null,$cel,@($true))}|Out-Null
    $det=Tenta{$xl.ActiveSheet}
    if((Tenta{$det.Name}) -eq $ws.Name -or (Tenta{$det.ListObjects.Item(1).ListRows.Count}) -lt 1){throw 'Detalhamento indisponível'}
    if($a.evidencia.liberar){
      Conferir-DetalheRecortado $tb $det.ListObjects.Item(1)
    }
    Tenta{$null=$det.Delete()}|Out-Null
  }
}
# Reabrir o candidato salvo e provar navegação, valores e detalhe no próprio Excel.
$xl=New-Object -ComObject Excel.Application
$wb=$null
try{
  foreach($prop in 'Visible','DisplayAlerts','EnableEvents','AskToUpdateLinks'){Tenta{$xl.$prop=$false}|Out-Null}
  Tenta{$xl.AutomationSecurity=3}|Out-Null
  Tenta{$null=$xl.Workbooks.Open($m.candidato,0,$true)}|Out-Null
  $wb=Espera $xl (Split-Path $m.candidato -Leaf)
  if(@(Vinculos $wb).Count){throw 'Vínculo externo após reabrir'}
  $sum=$wb.Worksheets.Item([string]$m.sumario.aba)
  if($m.abas_pool){
    foreach($l in $m.linhas){
      $a=$l.componentes[0]
      $ws=$wb.Worksheets.Item([string]$a.aba)
      if($a.evidencia.tipo -eq 'consulta'){Conferir-Dinamicas $a $ws}
      Igual $ws.Range([string]$a.evidencia.celula_valor).Value2 $a.valor "Evidência reaberta $($a.id)"
    }
  }
  foreach($cfg in $m.sumario.tabelas){
    $lo=$sum.ListObjects.Item([string]$cfg.nome)
    $linhas=@($m.linhas|Where-Object tipo -eq $cfg.tipo)
    if($lo.ListRows.Count -ne $linhas.Count){throw 'Quantidade de linhas divergente'}
    for($i=0;$i -lt $linhas.Count;$i++){
      $l=$linhas[$i];$a=$l.componentes[0];$ws=$wb.Worksheets.Item([string]$a.aba)
      $linha=$lo.DataBodyRange.Rows.Item($i+1)
      $linkIda=$linha.Cells.Item(1,[int]$cfg.colunas.situacao).Hyperlinks.Item(1).SubAddress
      if($linkIda -ne ((EnderecoAba $a.aba)+'!A1') -or $ws.Range('A1').Hyperlinks.Item(1).SubAddress -ne ((EnderecoAba $sum.Name)+'!A1')){throw 'Navegação inválida'}
      if($a.evidencia.tipo -eq 'consulta'){Conferir-Dinamicas $a $ws}
      $xl.Calculate()
      Igual $ws.Range([string]$a.evidencia.celula_valor).Value2 $a.valor "Resultado reaberto $($a.id)"
      Igual $linha.Cells.Item(1,[int]$cfg.colunas.valor).Value2 $a.valor 'Sumário reaberto'
    }
    Igual $lo.TotalsRowRange.Cells.Item(1,[int]$cfg.colunas.valor).Value2 $m.totais.($cfg.tipo) 'Total reaberto'
  }
}finally{
  # Fechar e sair com repetição e sem substituir o erro original: uma rejeição aqui deixava o Excel aberto e escondia a causa.
  try{if($wb){Tenta{$wb.Close($false)}|Out-Null}}catch{}
  try{Tenta{$xl.Quit()}|Out-Null}catch{}
}
@{totais=$m.totais;componentes=$conferencia;termo=$termoConferencia;falhas=0;reaberto=$true} | ConvertTo-Json -Depth 10 | Set-Content -LiteralPath $m.conferencia -Encoding utf8
