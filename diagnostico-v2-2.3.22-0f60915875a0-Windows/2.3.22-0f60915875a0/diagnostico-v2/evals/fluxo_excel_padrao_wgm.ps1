# Padrão WGM no Excel (ticket 07; -SemDinamica: ticket 08, dois achados sem dinâmica, mensal e coluna única): monta pelo montar.ps1 uma planilha pequena com um achado com dinâmica e devolve o caminho
# do resultado. Quem confere é o teste (evals/test_v2322_padrao_wgm_excel.py). Só dados artificiais, em pasta temporária.
param([string]$Python=(Join-Path $env:LOCALAPPDATA 'Python\pythoncore-3.14-64\python.exe'),[string]$Scripts=(Join-Path (Split-Path $PSScriptRoot) 'scripts'),[switch]$SemDinamica,[switch]$CompetenciaTexto,[switch]$FalhaMarcacao)
$ErrorActionPreference='Stop'
$scripts=$Scripts
$temp=Join-Path $env:TEMP ('skill_wgm_'+[guid]::NewGuid().ToString('N'))
$null=New-Item -ItemType Directory -Path $temp
. (Join-Path $scripts 'excel_propriedade.ps1')
$ctx=Novo-ExcelPropriedade 'fluxo_excel_padrao_wgm.ps1';$xl=$ctx.Excel;$propExcel=$ctx.Prop;$wb=$null;$fimExcel=$null
try{
 Mudar-EstadoExcel $propExcel 'EM_USO'
 $xl.Visible=$false;$xl.DisplayAlerts=$false;$xl.EnableEvents=$false
 $wb=$xl.Workbooks.Add();$base=$wb.Worksheets.Item(1);$base.Name='Base'
 $base.Range('A1:C1').Value2=[object[]]@('Periodo','Base','Grupo')
 $base.Range('A2:C2').Value2=[object[]]@('2025-01-01',100,'A')
 $base.Range('A3:C3').Value2=[object[]]@('2025-02-01',300,'A')
 if($CompetenciaTexto){$base.Range('A2').Value2="'01/2025";$base.Range('A3').Value2="'2025-02"}   # competência gravada como TEXTO
 if($SemDinamica){
  $wb.SaveAs((Join-Path $temp 'consulta.xlsx'),51)
  $base.Range('A1:C1').Value2=[object[]]@('Ref','Base','Grupo');$base.Range('A2').Value2='2025-03-01';$base.Range('B2').Value2=700
  $null=$base.Rows(3).Delete();$wb.SaveAs((Join-Path $temp 'consulta2.xlsx'),51);$wb.Close($false);$wb=$null
 }else{
 $ana=$wb.Worksheets.Add();$ana.Name='Analise';$null=$wb.Activate()
 $pt=$wb.PivotCaches().Create(1,"'Base'!R1C1:R3C3").CreatePivotTable($ana.Range('A6'),'TesteWgm')
 $pt.PivotFields('Grupo').Orientation=1;$null=$pt.AddDataField($pt.PivotFields('Base'),'Soma de Base',-4157)
 $ana.Range('E3').Formula='=GETPIVOTDATA("Soma de Base",$A$6)*5%'
 $wb.SaveAs((Join-Path $temp 'consulta.xlsx'),51);$wb.Close($false);$wb=$null
 }
 $wb=$xl.Workbooks.Add();$s=$wb.Worksheets.Item(1);$s.Name='Resumo'
 $s.Range('A3:H3').Value2=[object[]]@('#','Item','Escopo','Situacao','Valor','Percentual','Grau','Base Legal')
 $lo=$s.ListObjects.Add(1,$s.Range('A3:H5'),[Type]::Missing,1);$lo.Name='TabOportunidades';$lo.ShowTotals=$true;$lo.ListColumns.Item(5).TotalsCalculation=1
 $s.Range('A10:H10').Value2=[object[]]@('#','Item','Escopo','Situacao','Valor','Percentual','Grau','Base Legal')
 $lr=$s.ListObjects.Add(1,$s.Range('A10:H12'),[Type]::Missing,1);$lr.Name='TabRiscos';$lr.ShowTotals=$true;$lr.ListColumns.Item(5).TotalsCalculation=1
 $t=$wb.Worksheets.Add();$t.Name='Termo de autorização';$t.Range('D5').Value2='Oportunidade'
 foreach($r in 6..7){$t.Range("D$r").Formula='=IFERROR(INDEX(TabOportunidades[Item],ROW()-5),"")';$t.Range("G$r").Value2='Sim';$t.Range("H$r").Formula='=IF(G'+$r+'="Sim",IFERROR(INDEX(TabOportunidades[Valor],ROW()-5),0),0)'}
 $t.Range('C8').Value2='TOTAL';$t.Range('H8').Formula='=SUM(H6:H7)'
 $t.Range('D12').Value2='Risco';foreach($r in 13..14){$t.Range("D$r").Formula='=IFERROR(INDEX(TabRiscos[Item],ROW()-12),"")';$t.Range("G$r").Value2='Sim';$t.Range("H$r").Formula='=IF(G'+$r+'="Sim",IFERROR(INDEX(TabRiscos[Valor],ROW()-12),0),0)'}
 $t.Range('C15').Value2='TOTAL';$t.Range('H15').Formula='=SUM(H13:H14)'
 $wb.SaveAs((Join-Path $temp 'modelo.xlsx'),51);$wb.Close($false);$wb=$null
}finally{
 if($wb){try{$wb.Close($false)}catch{}}
 if($propExcel){$fimExcel=Encerrar-InstanciaExcel $xl $propExcel 'fluxo_excel_padrao_wgm.ps1'}else{$xl.Quit()}
}
if(-not (Encerramento-Aceito $fimExcel)){throw "FALHA_ENCERRAMENTO: Excel das fixtures não encerrou ($fimExcel)."}
@'
def levantar(ctx):
    df=ctx.consulta('Q')
    ctx.registrar(id='O1',tipo='Oportunidade',consulta='Q',linhas=df[df.Grupo=='A'],
        filtros={'Grupo':'A'},exclusoes=[],calculo={'descricao':'Base x 5%','base_coluna':'Base','aliquota_pis':.01,'aliquota_cofins':.04},
        evidencia={'tipo':'consulta','aba_origem':'Analise','aba_destino':'01. Tema','celula_valor':'E3'},
        decisao='aprovado',bloco_m={'status':'conferido','fonte':'bloco_m.md'})
'@ | Set-Content -LiteralPath (Join-Path $temp 'recortes.py') -Encoding utf8
if($SemDinamica){
@'
def levantar(ctx):
    for id,q,aba in (('O1','Q','01. Mensal'),('O2','Q2','02. Periodo')):
        df=ctx.consulta(q)
        ctx.registrar(id=id,tipo='Oportunidade',consulta=q,linhas=df[df.Grupo=='A'],
            filtros={'Grupo':'A'},exclusoes=[],calculo={'descricao':'Base x 5%','base_coluna':'Base','aliquota_pis':.01,'aliquota_cofins':.04},
            evidencia={'tipo':'documental','origem':'base_do_achado','aba_destino':aba},
            decisao='aprovado',bloco_m={'status':'conferido','fonte':'bloco_m.md'})
'@ | Set-Content -LiteralPath (Join-Path $temp 'recortes.py') -Encoding utf8
}
'Sem ajustes' | Set-Content -LiteralPath (Join-Path $temp 'bloco_m.md') -Encoding utf8
$spec=@{
 versao=1;data_analise='2026-12-09';raiz_cliente='.';saida='analise';recortes='recortes.py';modelo='modelo.xlsx';destino='resultado.xlsx'
 consultas=@{Q=@{arquivo='consulta.xlsx';aba_base='Base';coluna_periodo='Periodo'}}
 linhas=@(@{componentes=@('O1');aba='01. Tema';item='Item sintético';grau='Baixo';situacao='Recorte sintético';autorizacao_termo='Sim';decisao_autorizacao=@{por='eval sintético';data='2026-12-09';referencia='fixture'}})
 sumario=@{aba='Resumo';tabelas=@(@{tipo='Oportunidade';nome='TabOportunidades';colunas=@{item=2;situacao=4;valor=5;grau=7;base_legal=8}},@{tipo='Risco';nome='TabRiscos';colunas=@{item=2;situacao=4;valor=5;grau=7;base_legal=8}})}
 termo=@{aba='Termo de autorização';blocos=@(@{tipo='Oportunidade';coluna_cabecalho='D';texto_cabecalho='Oportunidade';coluna_total='C';texto_total='TOTAL';coluna_autorizacao='G';coluna_valor='H'},@{tipo='Risco';coluna_cabecalho='D';texto_cabecalho='Risco';coluna_total='C';texto_total='TOTAL';coluna_autorizacao='G';coluna_valor='H'})}
}
if($SemDinamica){
 $spec.consultas.Q2=@{arquivo='consulta2.xlsx';aba_base='Base';coluna_periodo='Ref'}
 $spec.linhas=@(foreach($p in @(@('O1','01. Mensal'),@('O2','02. Periodo'))){@{componentes=@($p[0]);aba=$p[1];item='Item '+$p[0];grau='Baixo';situacao='Recorte sintético';autorizacao_termo='Sim';decisao_autorizacao=@{por='eval sintético';data='2026-12-09';referencia='fixture'}}})
}
$arqSpec=Join-Path $temp 'especificacao.json';$spec | ConvertTo-Json -Depth 12 | Set-Content -LiteralPath $arqSpec -Encoding utf8
& $Python -I (Join-Path $scripts 'levantamento.py') $arqSpec
if($LASTEXITCODE){throw 'Etapa A falhou'}
# Avaliação do ISS sintética (sem EFD): a conferência da montagem a exige.
@'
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
'@ | Set-Content -LiteralPath (Join-Path $temp 'iss.py') -Encoding utf8
& $Python -I (Join-Path $temp 'iss.py') $scripts $temp
if($LASTEXITCODE){throw 'Fixture do ISS falhou'}
if($FalhaMarcacao){
 if([IO.Path]::GetFullPath($scripts) -notlike "$env:TEMP\wgm07_*\scripts"){throw 'Somente na cópia temporária'}
 @'
print('PADRÃO WGM: 0 de 1 aba(s) de evidência no padrão', flush=True)
raise SystemExit(17)
'@ | Set-Content -LiteralPath (Join-Path $scripts 'conferir_padrao_wgm.py') -Encoding utf8
}
& (Join-Path $scripts 'montar.ps1') -Especificacao $arqSpec -Python $Python
$rel=Get-ChildItem $temp -Recurse -Filter '*.json' | Where-Object {(Get-Content $_.FullName -Raw) -match '"padrao_wgm"'} | Select-Object -First 1
$r=Get-Content $rel.FullName -Raw | ConvertFrom-Json
if($FalhaMarcacao -and $r.padrao_wgm -notmatch 'FALHA'){throw "Marcação falhou mas relatório diz: $($r.padrao_wgm)"}
Copy-Item -LiteralPath $r.candidato -Destination (Join-Path $temp 'resultado.xlsx')
"RESULTADO=$(Join-Path $temp 'resultado.xlsx')"
