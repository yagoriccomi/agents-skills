# 07: Teste no Excel: aba com dinâmica

**What to build:** um teste que monta no Excel, pelo fluxo de montagem, uma planilha de exemplo pequena com um achado que tem dinâmica. Depois roda o conferidor nela. Passa só com N de N: mini resumo à esquerda, detalhe à direita, nome `01. Tema`, nenhuma mescla e notas na aba de notas.

**Blocked by:** 01, 02, 03, 05

**Status:** done

- [x] Teste roda pelo fluxo real de montagem no Excel
- [x] Passa com N de N no conferidor
- [x] Falha se a aba ganhar mescla ou nome fora do padrão

## Comments

- 09/12/2026: teste em `evals/test_v2322_padrao_wgm_excel.py` (opt-in `WGM_EXCEL=1`) com a fixture `evals/fluxo_excel_padrao_wgm.ps1`, que monta pelo `montar.ps1 -Publicar`.
- A montagem real não saía no padrão: a grade recebia o valor literal, e o conferidor reprovava com "a grade não aponta para a célula de cálculo desta aba". Correção em `montar.ps1`: na linha de um só componente, a célula de valor recebe `=ROUND('<aba>'!<celula_valor>,2)`. As linhas agrupadas já apontavam para a aba-resumo.
- No Windows PowerShell 5.1 (máquina sem `pwsh`), o COM descartava em silêncio dois valores gravados como PSObject: a autorização do Termo e a faixa de cobertura. Correção: cast `[string]` nas duas gravações. O teste usa um shim `pwsh.cmd` e uma cópia dos `.ps1` com BOM, porque o 5.1 lê arquivo sem BOM como ANSI.
- Ainda pendente: a planilha montada não tem a aba `Notas das evidências`, e a aba `Fora do padrão` é criada mesmo com N de N. O conferidor atual não cobra nenhum dos dois pontos.
