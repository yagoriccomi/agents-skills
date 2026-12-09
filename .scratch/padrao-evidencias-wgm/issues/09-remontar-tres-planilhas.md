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
