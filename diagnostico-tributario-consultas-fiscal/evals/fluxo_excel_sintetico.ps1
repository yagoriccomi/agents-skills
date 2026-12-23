# Integração opt-in com Excel instalado. Só dados artificiais, em pasta temporária.
param([string]$Python=(Join-Path $env:LOCALAPPDATA 'Python\pythoncore-3.14-64\python.exe'))
$ErrorActionPreference='Stop'
$scripts=Join-Path (Split-Path $PSScriptRoot) 'scripts'
$temp=Join-Path $env:TEMP ('skill_fluxo_'+[guid]::NewGuid().ToString('N'))
$null=New-Item -ItemType Directory -Path $temp
function Espera($xl,$nome){for($k=0;$k -lt 120;$k++){try{$w=$xl.Workbooks.Item($nome);if($w.Worksheets.Count -gt 0){return $w}}catch{};Start-Sleep -Milliseconds 300};throw 'Excel não abriu fixture'}
. (Join-Path $scripts 'excel_propriedade.ps1')   # registro de propriedade opt-in (só com EXCELCTL_RAIZ e EXCELCTL_TAREFA_ID)
$ctx=Novo-ExcelPropriedade 'fluxo_excel_sintetico.ps1';$xl=$ctx.Excel;$propExcel=$ctx.Prop;$wb=$null;$fimExcel=$null   # reserva → cria → registra (opt-in)
try{
 Mudar-EstadoExcel $propExcel 'EM_USO'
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
}finally{
 if($wb){try{$wb.Close($false)}catch{}}
 if($propExcel){$fimExcel=Encerrar-InstanciaExcel $xl $propExcel 'fluxo_excel_sintetico.ps1'}else{$xl.Quit()}
}
if(-not (Encerramento-Aceito $fimExcel)){throw "FALHA_ENCERRAMENTO: o Excel das fixtures (PID $($propExcel.Id)) não encerrou ($fimExcel)."}
$recortes=@'
def levantar(ctx):
    df=ctx.consulta('Q')
    for id,grupo,tipo in [('O1','A','Oportunidade'),('O2','B','Oportunidade'),('O3','X','Oportunidade'),('R1','X','Risco')]:
        ctx.registrar(id=id,tipo=tipo,consulta='Q',linhas=df[df.Grupo==grupo],
            filtros={'Grupo':grupo},exclusoes=[],calculo={'descricao':'Teste de base x 5%', 'base_coluna':'Base','aliquota_pis':.01,'aliquota_cofins':.04},
            evidencia={'tipo':'consulta','aba_origem':'Analise','aba_destino':'Ev '+id,'celula_valor':'E3'},
            decisao='aprovado',bloco_m={'status':'conferido','fonte':'bloco_m.md'})
    # Cenário da estimada na tabela principal (18/11/2026): pendente, com valor, evidência própria, fora do total e do Termo.
    ctx.registrar(id='E1',tipo='Oportunidade',consulta='Q',linhas=df[df.Grupo=='B'],
        filtros={'Grupo':'B'},exclusoes=[],calculo={'descricao':'Estimativa sintética: base x 5%','base_coluna':'Base','aliquota_pis':.01,'aliquota_cofins':.04},
        evidencia={'tipo':'consulta','aba_origem':'Analise','aba_destino':'Ev E1','celula_valor':'E3'},
        decisao='pendente',bloco_m={'status':'conferido','fonte':'bloco_m.md'},
        apresentacao={'classe':'estimada','titulo':'Estimada sintética','periodo':'2025','grau':'Médio','premissa':'Premissa sintética',
                      'pendencia':'Confirmar o fato sintético','documentos':[{'documento':'Documento sintético','conferir':'valor'}],'papel_trabalho':'PT sintético'})
'@
$recortes | Set-Content -LiteralPath (Join-Path $temp 'recortes.py') -Encoding utf8
'Sem ajustes na fixture sintética' | Set-Content -LiteralPath (Join-Path $temp 'bloco_m.md') -Encoding utf8
$spec=@{
 versao=1;data_analise='2026-11-09';raiz_cliente='.';saida='analise';recortes='recortes.py';modelo='modelo.xlsx';destino='resultado.xlsx'
 consultas=@{Q=@{arquivo='consulta.xlsx';aba_base='Base';coluna_periodo='Periodo'}}
 linhas=@(@{componentes=@('O1','O2');aba='Op1. Grupo';item='Item sintético';grau='Baixo';situacao='Dois recortes sintéticos';autorizacao_termo='Sim';decisao_autorizacao=@{por='eval sintético';data='2026-11-16';referencia='fixture do eval'}},@{componentes=@('E1');aba='Ev E1';item='Estimada sintética';grau='Médio';situacao='Estimada na tabela principal'},@{componentes=@('O3');aba='Ev O3';item='Tese sintética';grau='Alto';situacao='Fora da autorização administrativa'},@{componentes=@('R1');aba='Ev R1';item='Risco sintético';grau='Alto';situacao='Risco positivo'})
 sumario=@{aba='Resumo';tabelas=@(@{tipo='Oportunidade';nome='TabOportunidades';colunas=@{item=2;situacao=4;valor=5;grau=7;base_legal=8}},@{tipo='Risco';nome='TabRiscos';colunas=@{item=2;situacao=4;valor=5;grau=7;base_legal=8}})}
 termo=@{aba='Termo';blocos=@(@{tipo='Oportunidade';coluna_cabecalho='D';texto_cabecalho='Oportunidade';coluna_total='C';texto_total='TOTAL';coluna_autorizacao='G';coluna_valor='H'},@{tipo='Risco';coluna_cabecalho='D';texto_cabecalho='Risco';coluna_total='C';texto_total='TOTAL';coluna_autorizacao='G';coluna_valor='H'})}
 abas_muito_ocultas=@('Interno')
}
$arqSpec=Join-Path $temp 'especificacao.json';$spec | ConvertTo-Json -Depth 12 | Set-Content -LiteralPath $arqSpec -Encoding utf8
& $Python -I (Join-Path $scripts 'levantamento.py') $arqSpec
if($LASTEXITCODE){throw 'Etapa A falhou'}
# D2 (F0, 16/11/2026): desde 15/11 a conferência exige a avaliação do ISS por competência (validar_iss.py).
# 1) Sem a avaliação, a montagem TEM de reprovar com ISS-OMITIDA e não pode publicar o oficial.
$reprovou=$false
try{& (Join-Path $scripts 'montar.ps1') -Especificacao $arqSpec -Python $Python -Publicar}catch{$reprovou=$true}
$logConf=@(Get-ChildItem -LiteralPath $temp -Recurse -File -Filter 'conferir_evidencia.log')
if(-not $reprovou -or -not $logConf -or -not ($logConf | Select-String -SimpleMatch 'ISS-OMITIDA' -Quiet)){throw 'Sem avaliação do ISS a conferência deveria reprovar com ISS-OMITIDA'}
$logConf | Remove-Item
if(Test-Path -LiteralPath (Join-Path $temp 'resultado.xlsx')){throw 'Conferência reprovada publicou o oficial'}
# 2) Com a avaliação sintética (pasta sem EFD: inaplicabilidade fundamentada), segue o roteiro original inteiro.
$gravarIss=@'
import json, sys
from pathlib import Path
sys.path.insert(0, sys.argv[1])
from iss_base import caminho_avaliacao, efd_validas, impressao_digital
raiz = Path(sys.argv[2])
dados = {"entradas_hash": impressao_digital(efd_validas(raiz)), "periodos": [],
         "inaplicabilidade": "SINTÉTICO: fixture sem receita de serviços e sem EFD-Contribuições.",
         "receita_servicos": {"detectada": False},
         "totais": {"periodos": 0, "periodos_apurados": 0, "periodos_pendentes": 0, "apurado_total": 0.0},
         "cenarios": {"piso_iss_informado": 0.0, "previa": 0.0, "teto_aliquota_maxima_5pct": 0.0}}
destino = caminho_avaliacao(raiz)
destino.parent.mkdir(parents=True, exist_ok=True)
destino.write_text(json.dumps(dados, ensure_ascii=False, indent=2), encoding="utf-8")
'@
$arqIss=Join-Path $temp 'gravar_iss_sintetico.py';$gravarIss | Set-Content -LiteralPath $arqIss -Encoding utf8
& $Python -I $arqIss $scripts $temp
if($LASTEXITCODE){throw 'Fixture do ISS falhou'}
$falhasIss=& $Python -I (Join-Path $scripts 'validar_iss.py') $temp
if($LASTEXITCODE){throw ('Fixture do ISS não passou no validar_iss: '+($falhasIss -join ' | '))}
& (Join-Path $scripts 'montar.ps1') -Especificacao $arqSpec -Python $Python -Publicar
$conf=Get-Content -Raw -LiteralPath (Join-Path $temp 'analise\conferencia.json') | ConvertFrom-Json
if(-not $conf.publicado -or $conf.totais.Oportunidade -ne 30 -or $conf.totais.Risco -ne 10 -or $conf.falhas -ne 0){throw 'Conferência não fechou'}
if(($conf.termo | Where-Object tipo -eq 'Oportunidade').total_autorizado -ne 20){throw 'Tese judicial entrou na autorização administrativa'}
if(($conf.termo | Where-Object tipo -eq 'Risco').total_autorizado -ne 0){throw 'Linha sem decisão expressa de autorização veio autorizada (padrão deve ser Não)'}
# Estimada na tabela principal: valor, evidência própria, fora do total confirmado e sem autorização no Termo (lido do OOXML, sem Excel).
$verifica=@'
import sys, openpyxl
wb = openpyxl.load_workbook(sys.argv[1], data_only=True)
erros = []
ws = wb['Resumo']
linhas = [r for r in ws.iter_rows(min_row=4, max_row=9, values_only=True) if isinstance(r[0], (int, float)) and r[1]]     # só linhas numeradas: a faixa PRELIMINAR também tem texto na coluna B
est = [r for r in linhas if r[1] == 'Estimada sintética']
if linhas and linhas[-1][1] != 'Estimada sintética': erros.append('a estimada deveria ser a última linha da tabela')
if len(est) != 1: erros.append('linha estimada ausente da tabela principal')
else:
    if abs(float(est[0][4]) - 15.0) > 0.005: erros.append('valor da estimada %s != 15' % est[0][4])
    if 'estimada' not in str(est[0][6]).lower(): erros.append('classificação sem a marca de estimada: %r' % est[0][6])
total = [r for r in ws.iter_rows(min_row=4, max_row=12, values_only=True) if str(r[0] or '').lower().startswith('total')]
if not total or abs(float(total[0][4]) - 30.0) > 0.005: erros.append('total da tabela deveria ser o confirmado (30): %r' % (total and total[0][4]))
if 'Ev E1' not in wb.sheetnames: erros.append('aba de evidência própria da estimada ausente')
t = wb['Termo']
itens = [str(c.value) for c in t['D'][5:11] if c.value and str(c.value) not in ('Oportunidade', 'Risco')]
if itens != ['Item sintético', 'Tese sintética']: erros.append('itens do Termo: %r' % itens)
if abs(float(t['H8'].value or 0) - 20.0) > 0.005: erros.append('total do Termo %r != 20' % t['H8'].value)
print('; '.join(erros) if erros else 'OK')
sys.exit(1 if erros else 0)
'@
$arqVer=Join-Path $temp 'verifica_estimada.py';$verifica | Set-Content -LiteralPath $arqVer -Encoding utf8
$saidaVer=& $Python -I $arqVer (Join-Path $temp 'resultado.xlsx')
if($LASTEXITCODE){throw ('Estimada na tabela principal: '+($saidaVer -join ' | '))}
$hash=(Get-FileHash -LiteralPath (Join-Path $temp 'resultado.xlsx')).Hash
# A mesma coluna que um campo calculado deve ser recusada antes de salvar/publicar.
$recortes.Replace('linhas=df[df.Grupo==grupo]','linhas=df[df.Grupo==grupo].assign(**{"BC PIS e COFINS":0})') | Set-Content -LiteralPath (Join-Path $temp 'recortes.py') -Encoding utf8
& $Python -I (Join-Path $scripts 'levantamento.py') $arqSpec
if($LASTEXITCODE){throw 'Fixture de colisão falhou na etapa A'}
$recusou=$false
try{& (Join-Path $scripts 'montar.ps1') -Especificacao $arqSpec -Python $Python -Publicar}catch{if("$_" -match 'Colisão'){$recusou=$true}else{throw}}
if(-not $recusou -or (Get-FileHash -LiteralPath (Join-Path $temp 'resultado.xlsx')).Hash -ne $hash){throw 'Colisão não preservou o oficial'}
"PASSOU: ISS omitido reprova sem publicar; duas evidências internas, agrupamento, Termo, estimada na tabela principal, corte, duplo clique e colisão; fixture: $temp"
