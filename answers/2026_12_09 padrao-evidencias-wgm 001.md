# Decisões — padrao-evidencias-wgm — 2026-12-09

**Contexto:** As planilhas finais de evidências geradas pela skill `diagnostico-v2` (MILHOGOLD 449, MUSTANG 410, MADEIREIRA 451) saíram fora do padrão obrigatório, que é a planilha do WGM feita à mão pelo contador (`P:\4. Compensando - pool\COMERCIAL WGM INDUSTRIA DE RACAO ANIMAL LTDA - 204\Projeto xx-26 - COMERCIAL WGM - ... - 16_02_2026.xlsx`). As abas fora do padrão não vieram de nenhum script da skill; foram improvisadas. As perguntas definem o padrão e a forma de corrigir.
**Modo:** levantar

| # | Peso | Pergunta | Decisão | Consequência |
|---|---|---|---|---|
| 1 | Bloqueante | Qual é a primeira aba, a que lista todas as oportunidades? | A — grade do pool (`Oportunidades e Riscos`, com Catálogo), com as abas de evidência no padrão WGM | Termo, painel e e-mail continuam lendo a mesma grade; só as abas de evidência mudam. |
| 2 | Bloqueante | Como as abas de evidência se chamam? | A — `01. Energia` para oportunidade e `R01. …` para risco | Nome segue o WGM; o risco continua reconhecível pelo nome da aba. Numeração sem salto. |
| 3 | Bloqueante | O que fazer com achado cuja consulta de origem não tem tabela dinâmica (CIAP, saldo negativo, IRRF)? | A — tabela mensal em colunas, como `01. Saldo Credor` do WGM | Todo achado ganha aba, em dois layouts fixos: com dinâmica e mensal. |
| 4 | Importante | O que a skill faz quando não consegue montar uma aba no padrão? | C — entrega com a aba marcada "fora do padrão" | A entrega não trava; o conferidor sinaliza em vez de bloquear. A aba marcada precisa ser corrigida à mão ou remontada. |
| 5 | Importante | Os blocos de texto da aba (Fonte, Cálculo, Verificação) continuam? | C — vão para uma aba separada de notas | A aba de evidência fica só com números e dinâmicas; a planilha ganha uma aba de notas. |
| 6 | Detalhe | Células mescladas nas abas de evidência são permitidas? | A — proibidas | Abas iguais ao modelo; o conferidor acusa qualquer mesclagem. |
| 7 | Bloqueante | Em qual pasta a correção é feita? | B — direto na pasta empacotada `diagnostico-v2-2.3.22-0f60915875a0-Windows\2.3.22-0f60915875a0\diagnostico-v2` | Depois de validada, essa versão substitui a atual (`T:\Skills do Claude\diagnostico-v2`). Até lá a atual não é alterada. |
| 8 | Importante | Por onde começar? | C — conferidor e montador juntos, com entrega única | Resolve tudo de uma vez; não há resultado parcial antes do fim. |
| 9 | Importante | Quais planilhas refazer para testar? | A — as três: MADEIREIRA 451, MUSTANG 410 e MILHOGOLD 449 | Três planilhas novas ao lado das atuais; nada é sobrescrito. |

**Confirmações** (decisões antigas que continuam valendo): nenhuma

**Premissas** (já ditas pelo usuário antes da rodada, não perguntadas):
- Só os dados do cliente variam; células, tabelas e cálculos ficam iguais ao WGM.
- Sempre usar tabelas dinâmicas, com o mini resumo (dinâmica resumida e cálculo logo abaixo) à esquerda e a dinâmica de detalhe à direita.
- Oportunidade que o cliente não tem: a aba sai e as demais são renumeradas.
- Parte do trabalho é feita por `T:\Script para Processar NCM\Processar NCM - Cliente.bat`, antes da skill analisar.

**Ainda em aberto** (dependiam de algo fora desta sessão): nenhuma
