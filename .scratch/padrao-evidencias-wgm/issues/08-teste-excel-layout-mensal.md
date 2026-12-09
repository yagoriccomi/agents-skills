# 08: Teste no Excel: aba mensal

**What to build:** um teste que monta no Excel uma planilha de exemplo com dois achados sem dinâmica, um com competência mensal e outro sem. Depois roda o conferidor. Passa só com N de N. Os valores do quadro, depois de calculados no Excel, batem com o valor do achado.

**Blocked by:** 04, 05, 06

**Status:** done

- [x] Quadro mensal e quadro de coluna única montados no Excel
- [x] Soma do quadro igual ao valor do achado (tolerância de 1 centavo)
- [x] Passa com N de N no conferidor

## Comments

- Teste: `evals/test_v2322_padrao_wgm_excel_mensal.py` (fluxo do 07 com `-SemDinamica`: O1 mensal, O2 coluna única "Período").
- Correção em `scripts/montar.ps1`: com 2+ linhas na grade, a fórmula `=ROUND('aba'!F3,2)` escrita na coluna Valor da tabela
  virava coluna calculada e o Excel a propagava para as outras linhas (todas apontavam para a última aba; total 35 contra 55).
  O autopreenchimento de fórmulas em tabelas (`AutoFillFormulasInLists`) fica desligado só durante essa escrita.
- Fixture: o Termo de exemplo passou a ter 2 linhas de oportunidade; com 1 linha, a inserção abaixo da última ficava fora de `SUM(H6:H6)`
  (limitação do modelo sintético, não da montagem).
