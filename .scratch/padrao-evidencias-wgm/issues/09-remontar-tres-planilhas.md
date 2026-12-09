# 09: Remontar CLIENTE_908 451, CLIENTE_907 410 e CLIENTE_906 449

**What to build:** remontar as três planilhas finais com a versão nova, ao lado das atuais e sem sobrescrever nada. Depois rodar o conferidor em cada uma e no WGM. Abas que ainda saírem laranja precisam ter o motivo explicado.

**Blocked by:** 07, 08

**Status:** ready-for-human

Pastas dos clientes, em `P:\1. Diagnostico Tributário - pool\`:
- `CLIENTE_908 - 451`
- `CLIENTE_907 - 410`
- `CLIENTE_906 - 449`

Ler em `P:` já estourou o tempo. Copiar o necessário para uma pasta local, montar lá e depois gravar a planilha nova ao lado da atual em `P:`, sem sobrescrever nada.

- [ ] Três planilhas novas geradas ao lado das atuais
- [ ] WGM continua 9 de 9
- [ ] Cada planilha dá N de N ou tem as abas laranja explicadas

## Comments

- 09/12/2026: nenhuma planilha nova gerada. Nada foi escrito em `P:`. As três falham por dado do cliente, não por defeito do código, então a montagem não foi forçada.
- WGM (`Projeto xx-26 - CLIENTE_909 - ... - 16_02_2026.xlsx`, cópia local): `PADRÃO WGM: 9 de 9`. Critério cumprido.
- CLIENTE_908 451: pacote `_AC/diagnosticos/20261124T131509Z-f6c0258fd14a` copiado para `%TEMP%\wgm09\451` e montado com os scripts da worktree (`layout_auto.montar` + `sumario/scripts/apresentar.py`). `layout_auto.montar` recusa: "Achado aprovado sem linha na grade: A1, A11, A4, C1 (Sem item correspondente no Catálogo do Pool); B1, B2 (Evidência própria desta frente ainda não registrada no recorte)". Nenhum dos 33 achados tem `evidencia` no registro. A rodada nova do cliente (`.scratch/diagnostico`, 09/12) está pausada pelo supervisor e não fechou pacote. Planilha atual: `PADRÃO WGM: 0 de 3`.
- CLIENTE_907 410: sem pacote de diagnóstico (`_AC` ausente); `_controle_fluxo/achados.json` tem 0 achados. Não há registro de onde montar. A planilha atual (`Projeto 410 - Evidências e memórias.xlsx`) dá `PADRÃO WGM: 0 de 32`.
- CLIENTE_906 449: sem pacote de diagnóstico; `_controle_fluxo/achados.json` tem 5 achados, todos `pendente` e sem evidência. Planilha atual: `PADRÃO WGM: 0 de 40`.
- Para fechar: concluir o diagnóstico de cada cliente com a skill (pacote com revisão independente, evidência registrada e Rótulo do Catálogo nos aprovados) e montar de novo. Ou decidir que uma planilha feita à mão é a fonte, o que pede outro caminho, porque o montador não lê uma planilha pronta.
- 09/12/2026 (retomada, caminho "Revisão expressa"): nenhuma planilha nova gerada; nada escrito em `P:`. Cópias em `%TEMP%\wgm09b\410` e `%TEMP%\wgm09b\449`, `gerar_entrega.py` da worktree.
- CLIENTE_907 410 (`...\Revisão expressa - 2026-11-29\Revisão comercial - 2026-12-08\carteira.json`): `gerar_entrega.py` recusa com "carteira.json sem identificação do pacote" (saída 1). A carteira não tem `pipeline` nem `versao_diagnostico`; foi gerada por `PF-tributos-20261125.9`, não pelo diagnóstico v2. `_controle_fluxo` só tem `carteira_ultima_geracao.json` e o lock, sem `decisoes_carteira.json` nem `evidencias_wgm.json`. A `Conferência da entrega.json` registra a entrega legada (23 itens, 110 parcelas, sem planilha de evidências). Placar da planilha atual (`2. Diagnóstico\Projeto 410 - Evidências e memórias.xlsx`): `PADRÃO WGM: 0 de 32`.
- CLIENTE_906 449 (`CLIENTE_906 - 449\Revisão expressa - 29-11-2026\2. Diagnóstico\_Análise das consultas\carteira.json`, pacote `Execucoes PF\diagnosticos\20261127T110407Z-908cd14f0ab0`): recusa com "Sem evidências WGM validadas. A geração legada está bloqueada." (saída 1). Não existe `evidencias_wgm.json` no pacote nem em `_controle_fluxo`; o pacote tem 30 achados, 27 `pendente` e 3 `aprovado`. Evidências atuais são avulsas em `2. Diagnóstico\Evidências da revisão\` (CSVs e xlsx soltos). Placar anterior: `PADRÃO WGM: 0 de 40`.
- Para fechar 410/449: rodar `fechar.py` na skill v2 para materializar `evidencias_wgm.json` (pede revisão independente concluída); a 410 também precisa de um pacote v2. Não foi forçado.
- CLIENTE_908 451: pendente por decisão do usuário (terminar o diagnóstico).
- 09/12/2026 (fechamento pela v2, supervisor consertado): causa da pausa anterior: o worker herdava da sessão-mãe OpenClaude o perfil de provedor (`CLAUDE_CODE_USE_OPENAI`, `ANTHROPIC_DEFAULT_*_MODEL=cc/...`), o CLI nativo pedia um modelo inexistente (404) e morria em 1 s. `registrar_worker` estourava `NoSuchProcess`, a escrita do prompt dava `OSError 22`, e cada volta queimava um despacho. Consertos: `215385c` (isola o ambiente e tolera worker morto) e `a296a3b` (o aceite não reprova como desatualizada a resposta a um ADR reescrito pelo próprio ticket; o 05 reprovava em laço). Operação: o supervisor roda sem `OPENAI_*` e com o venv no PATH, porque o worker chama `python` e precisa de `openpyxl`. Foi reconciliada uma reserva órfã em `orcamento.json` (backup em `%TEMP%\orcamento449.bak.json`).
- CLIENTE_906 449: tickets 04 a 07 `done`; o 07 abriu as frentes 10 a 24. O supervisor parou em `[PAUSA 6]` no teto de 6.000.000 tokens; cerca de metade do gasto veio do defeito. Sem `fechar.py` e sem planilha nova; o placar segue `PADRÃO WGM: 0 de 40` (planilha antiga). A pergunta sobre o novo teto está em `questions/2026_12_09 padrao-evidencias-wgm 001.md`.
- CLIENTE_907 410: não iniciado (precisa de um pacote v2 novo); aguarda a mesma pergunta (#2). Placar `PADRÃO WGM: 0 de 32`.
