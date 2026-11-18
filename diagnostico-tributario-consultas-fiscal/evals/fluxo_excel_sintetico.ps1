# Integração opt-in com Excel instalado. Só dados artificiais, em pasta temporária.
param([string]$Python=(Join-Path $env:LOCALAPPDATA 'Python\pythoncore-3.14-64\python.exe'))
$ErrorActionPreference='Stop'
$scripts=Join-Path (Split-Path $PSScriptRoot) 'scripts'
$temp=Join-Path $env:TEMP ('skill_fluxo_'+[guid]::NewGuid().ToString('N'))
$null=New-Item -ItemType Directory -Path $temp
function Espera($xl,$nome){for($k=0;$k -lt 120;$k++){try{$w=$xl.Workbooks.Item($nome);if($w.Worksheets.Count -gt 0){return $w}}catch{};Start-Sleep -Milliseconds 300};throw 'Excel não abriu fixture'}
$xl=New-Object -ComObject Excel.Application;$wb=$null
try{
 $xl.Visible=$false;$xl.DisplayAlerts=$false;$xl.EnableEvents=$false
 $wb=$xl.Workbooks.Add();$base=$wb.Worksheets.Item(1);$base.Name='Base'
 $base.Range('A1:C1').Value2=[object[]]@('Periodo','Base','Grupo')
 $base.Range('A2:C2').Value2=[object[]]@('2021-10-01',900,'A')
 $base.Range('A3:C3').Value2=[object[]]@('2021-11-01',100,'A')
 $base.Range('A4:C4').Value2=[object[]]@('2025-01-01',200,'X')
 $base.Range('A5:C5').Value2=[object[]]@('2025-02-01',300,'B')
 $base.Range('A6:C6').Value2=[object[]]@('2026-12-01',700,'A')
 $ana=$wb.Worksheets.Add();$ana.Name='Analise';$null=$wb.Activate()
 $cache=$wb.PivotCaches().Create(1,"'Base'!R1C1:R6C3");$pt=$cache.CreatePivotTable($ana.Range('A6'),'TesteSintetico')
 $pt.PivotFields('Grupo').Orientation=1;$null=$pt.AddDataField($pt.PivotFields('Base'),'Soma de Base',-4157)
 $null=$pt.CalculatedFields().Add('BC PIS e COFINS','=Base*2')
 $ana.Range('E3').Formula='=GETPIVOTDATA("Soma de Base",$A$6)*5%'
 $wb.SaveAs((Join-Path $temp 'consulta.xlsx'),51);$wb.Close($false);$wb=$null
 $wb=$xl.Workbooks.Add();$s=$wb.Worksheets.Item(1);$s.Name='Resumo'
 $s.Range('A3:H3').Value2=[object[]]@('#','Item','Escopo','Situacao','Valor','Percentual','Grau','Base Legal')
 $s.Range('A4:H5').ClearContents();$lo=$s.ListObjects.Add(1,$s.Range('A3:H5'),[Type]::Missing,1);$lo.Name='TabOportunidades';$lo.ShowTotals=$true
 $lo.ListColumns.Item(5).TotalsCalculation=1;$lo.ListColumns.Item(1).DataBodyRange.Formula='=ROW()-3'
 $s.Range('A10:H10').Value2=[object[]]@('#','Item','Escopo','Situacao','Valor','Percentual','Grau','Base Legal')
 $lr=$s.ListObjects.Add(1,$s.Range('A10:H12'),[Type]::Missing,1);$lr.Name='TabRiscos';$lr.ShowTotals=$true;$lr.ListColumns.Item(5).TotalsCalculation=1
 $t=$wb.Worksheets.Add();$t.Name='Termo';$t.Range('D5').Value2='Oportunidade'
 foreach($r in 6..7){$t.Range("D$r").Formula='=IFERROR(INDEX(TabOportunidades[Item],ROW()-5),"")';$t.Range("G$r").Value2='Sim';$t.Range("H$r").Formula='=IF(G'+$r+'="Sim",IFERROR(INDEX(TabOportunidades[Valor],ROW()-5),0),0)'}
 $t.Range('C8').Value2='TOTAL';$t.Range('H8').Formula='=SUM(H6:H7)'
 $t.Range('D12').Value2='Risco';foreach($r in 13..14){$t.Range("D$r").Formula='=IFERROR(INDEX(TabRiscos[Item],ROW()-12),"")';$t.Range("G$r").Value2='Sim';$t.Range("H$r").Formula='=IF(G'+$r+'="Sim",IFERROR(INDEX(TabRiscos[Valor],ROW()-12),0),0)'}
 $t.Range('C15').Value2='TOTAL';$t.Range('H15').Formula='=SUM(H13:H14)'
 $h=$wb.Worksheets.Add([Type]::Missing,$wb.Worksheets.Item($wb.Worksheets.Count));$h.Name='Interno';$h.Visible=2
 $wb.SaveAs((Join-Path $temp 'modelo.xlsx'),51);$wb.Close($false);$wb=$null
}finally{if($wb){$wb.Close($false)};$xl.Quit()}
$recortes=@'
def levantar(ctx):
    df=ctx.consulta('Q')
    for id,grupo,tipo in [('O1','A','Oportunidade'),('O2','B','Oportunidade'),('O3','X','Oportunidade'),('R1','X','Risco')]:
        ctx.registrar(id=id,tipo=tipo,consulta='Q',linhas=df[df.Grupo==grupo],
            filtros={'Grupo':grupo},exclusoes=[],calculo={'descricao':'Teste de base x 5%', 'base_coluna':'Base','aliquota_pis':.01,'aliquota_cofins':.04},
            evidencia={'tipo':'consulta','aba_origem':'Analise','aba_destino':'Ev '+id,'celula_valor':'E3'},
            decisao='aprovado',bloco_m={'status':'conferido','fonte':'bloco_m.md'})
'@
$recortes | Set-Content -LiteralPath (Join-Path $temp 'recortes.py') -Encoding utf8
'Sem ajustes na fixture sintética' | Set-Content -LiteralPath (Join-Path $temp 'bloco_m.md') -Encoding utf8
$spec=@{
 versao=1;data_analise='2026-11-09';raiz_cliente='.';saida='analise';recortes='recortes.py';modelo='modelo.xlsx';destino='resultado.xlsx'
 consultas=@{Q=@{arquivo='consulta.xlsx';aba_base='Base';coluna_periodo='Periodo'}}
 linhas=@(@{componentes=@('O1','O2');aba='Op1. Grupo';item='Item sintético';grau='Baixo';situacao='Dois recortes sintéticos';autorizacao_termo='Sim'},@{componentes=@('O3');aba='Ev O3';item='Tese sintética';grau='Alto';situacao='Fora da autorização administrativa'},@{componentes=@('R1');aba='Ev R1';item='Risco sintético';grau='Alto';situacao='Risco positivo'})
 sumario=@{aba='Resumo';tabelas=@(@{tipo='Oportunidade';nome='TabOportunidades';colunas=@{item=2;situacao=4;valor=5;grau=7;base_legal=8}},@{tipo='Risco';nome='TabRiscos';colunas=@{item=2;situacao=4;valor=5;grau=7;base_legal=8}})}
 termo=@{aba='Termo';blocos=@(@{tipo='Oportunidade';coluna_cabecalho='D';texto_cabecalho='Oportunidade';coluna_total='C';texto_total='TOTAL';coluna_autorizacao='G';coluna_valor='H'},@{tipo='Risco';coluna_cabecalho='D';texto_cabecalho='Risco';coluna_total='C';texto_total='TOTAL';coluna_autorizacao='G';coluna_valor='H'})}
 abas_muito_ocultas=@('Interno')
}
$arqSpec=Join-Path $temp 'especificacao.json';$spec | ConvertTo-Json -Depth 12 | Set-Content -LiteralPath $arqSpec -Encoding utf8
& $Python -I (Join-Path $scripts 'levantamento.py') $arqSpec
if($LASTEXITCODE){throw 'Etapa A falhou'}
& (Join-Path $scripts 'montar.ps1') -Especificacao $arqSpec -Python $Python -Publicar
$conf=Get-Content -Raw -LiteralPath (Join-Path $temp 'analise\conferencia.json') | ConvertFrom-Json
if(-not $conf.publicado -or $conf.totais.Oportunidade -ne 30 -or $conf.totais.Risco -ne 10 -or $conf.falhas -ne 0){throw 'Conferência não fechou'}
if(($conf.termo | Where-Object tipo -eq 'Oportunidade').total_autorizado -ne 20){throw 'Tese judicial entrou na autorização administrativa'}
$hash=(Get-FileHash -LiteralPath (Join-Path $temp 'resultado.xlsx')).Hash
# A mesma coluna que um campo calculado deve ser recusada antes de salvar/publicar.
$recortes.Replace('linhas=df[df.Grupo==grupo]','linhas=df[df.Grupo==grupo].assign(**{"BC PIS e COFINS":0})') | Set-Content -LiteralPath (Join-Path $temp 'recortes.py') -Encoding utf8
& $Python -I (Join-Path $scripts 'levantamento.py') $arqSpec
if($LASTEXITCODE){throw 'Fixture de colisão falhou na etapa A'}
$recusou=$false
try{& (Join-Path $scripts 'montar.ps1') -Especificacao $arqSpec -Python $Python -Publicar}catch{if("$_" -match 'Colisão'){$recusou=$true}else{throw}}
if(-not $recusou -or (Get-FileHash -LiteralPath (Join-Path $temp 'resultado.xlsx')).Hash -ne $hash){throw 'Colisão não preservou o oficial'}
"PASSOU: duas evidências internas, agrupamento, Termo, corte, duplo clique e colisão; fixture: $temp"
