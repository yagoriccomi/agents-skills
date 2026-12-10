---
name: revisar-projeto
description: "Auditoria geral de código: Clean Code e SOLID, bugs, segurança básica (OWASP, segredos, autenticação), LGPD e performance/infra, com relatório REVIEW.md por gravidade (Crítico, Alto, Médio, Baixo e Plano de Ação). ACIONAR sempre que o usuário disser: revisar projeto, auditar projeto, auditar código, auditoria de código, auditoria de segurança, revisão de código, code review completo, revisar repositório, analisar vulnerabilidades, caçar bugs, checar segurança, checar LGPD, compliance LGPD, OWASP, revisar arquitetura, gerar REVIEW.md, security review, analisar este projeto, revisar minha base de código, achar falhas e brechas, /revisar-projeto."
---

# Revisar Projeto

Audite o código que foi pedido e entregue um relatório por gravidade, com evidência e correção proposta em cada achado. Esta skill é a auditoria geral: qualidade, bugs, segurança básica, LGPD e performance. Quando o pedido é só segurança, ou pede profundidade (pentest, CVE, mobile, criptografia), use `seguranca-projeto` (`../seguranca-projeto/SKILL.md`). Quando o pedido é conferir um diff contra a spec ou contra os padrões documentados do repositório, use `code-review` (plugin mattpocock-skills).

## Regras

1. **O escopo é o que foi pedido.** Um módulo, um diff, um PR ou arquivos colados: audite isso e o que ele usa diretamente. Repositório inteiro só quando o pedido é esse ("revisar o projeto", "auditar o repositório"). Diga o escopo na primeira linha do relatório.
2. **Não invente achado.** Cada item aponta para `arquivo:linha` ou módulo que você leu. O que não foi lido é "não auditado", nunca aprovado.
3. **Gravidade técnica e legal.** `console.log(user.cpf)` é trivial tecnicamente e crítico pela LGPD. Pese as duas dimensões antes de classificar.
4. **Audite, não conserte.** O produto é o relatório com o "como corrigir". Aplique correção só se o usuário pedir.
5. **Etapa cara roda uma vez.** Scan de dependências, busca no histórico do Git e suíte de testes: uma execução por auditoria, e só quando o escopo precisa. Em diff ou PR, não rode.
6. **Sem pergunta que o código responde.** Stack, banco e estrutura você lê. Decisão que é do usuário vai em um lote único, pela skill `perguntas-simples`.

## O que auditar

Percorra as cinco frentes dentro do escopo. A profundidade segue o risco: autenticação, acesso a dados e configuração merecem leitura integral; o resto, leitura dirigida pelos padrões de busca.

| Frente | O que procurar | Gravidade típica |
|---|---|---|
| **Segurança básica** | As cinco causas de vazamento (banco sem RLS, autorização no front-end, IDOR, segredo no código, input sem tratamento) e o OWASP Top 10: injeção, XSS, CSRF, JWT ou sessão frágil, controle de acesso, CORS aberto, falta de rate limiting | Crítico |
| **LGPD** | Dado pessoal em log, sem criptografia em repouso ou em trânsito, coleta além do necessário, retenção sem prazo, falta de fluxo de exclusão e portabilidade do titular | Crítico |
| **Bugs e arquitetura** | Erro lógico (off-by-one, nulo, `await` ausente, condição invertida, recurso não fechado), função com muitas responsabilidades, camadas misturadas, acoplamento a implementação concreta, tipagem fraca | Alto |
| **Performance e infra** | N+1, listagem sem paginação, falta de índice ou cache, trabalho pesado síncrono, Dockerfile pesado, configuração e segredo fora de variável de ambiente | Médio |
| **Clean Code** | Nome que não revela intenção, duplicação, código morto, número mágico, aninhamento profundo | Baixo |

Os padrões de busca, a tabela OWASP, os itens de LGPD e o "como corrigir" resumido de cada causa de vazamento estão em [`references/checklist-auditoria.md`](references/checklist-auditoria.md). Leia a seção da frente que você está auditando; em auditoria do repositório inteiro, o arquivo todo.

[`references/100-melhores-praticas.md`](references/100-melhores-praticas.md) é consulta: abra quando tiver dúvida para classificar um achado ou para nomear a prática violada. Não é leitura inicial, e o relatório não precisa citar número de prática.

## Como receber o projeto

| Entrada | Conduta |
|---|---|
| Diretório ou repositório | Faça o inventário (manifestos, árvore sem `node_modules`, `.git`, `dist`, `build`) e audite por camada: autenticação, dados, rotas, infra. |
| Módulo, diff ou PR | Leia o que mudou e os arquivos que ele chama. Não varra o resto. |
| Arquivos colados | Audite o que veio e liste no relatório o que ficou de fora. |
| Só estrutura ou descrição | Audite arquitetura e stack; peça, em um lote, os arquivos críticos (autenticação, acesso a dados, configuração). |

## Fluxo

1. **Delimitar.** Identifique a entrada e o escopo. Leia o arquivo de regras do projeto (`CLAUDE.md`, `AGENTS.md` ou `GEMINI.md`), se existir.
2. **Mapear.** Stack, pontos de entrada e caminho do dado sensível: onde nasce, por onde trafega e onde fica guardado. Só dentro do escopo.
3. **Auditar** as cinco frentes. Em base grande, uma camada por vez; registre os achados conforme lê, para não reler.
4. **Conferir a cobertura** antes de escrever: autenticação e autorização, rotas expostas, acesso a dados, configuração e segredos, Dockerfile e CI, pontos de log, regras do banco. Área vital do escopo que existe e não foi lida: leia. O que ficou sem acesso entra como "não auditado".
5. **Escrever o relatório** no formato abaixo.

## Relatório

Use a estrutura de [`references/template-review.md`](references/template-review.md), nesta ordem:

1. **Resumo Executivo**: escopo auditado, stack, nível de risco e o que não foi auditado.
2. **Top 5 Causas de Vazamento**: tabela com veredicto por causa (vulnerável, protegido, não se aplica com motivo, não auditado) e evidência.
3. **Risco Crítico** (segurança e LGPD): problema, onde está, como corrigir.
4. **Risco Alto** (bugs e arquitetura): problema, onde está, como refatorar, com exemplo de código.
5. **Risco Médio** (performance e infra): problema, impacto, solução.
6. **Risco Baixo** (Clean Code e dívida técnica): melhoria e recomendação.
7. **Plano de Ação Imediato**: 3 a 5 correções em ordem de execução, crítico antes de cosmético.

Regras de preenchimento:

- Achados da maior para a menor gravidade, cada um com `arquivo:linha`.
- Cada causa marcada como vulnerável na tabela gera um item em Risco Crítico.
- Em escopo parcial, a causa que o escopo não alcança fica como "não auditado (fora do escopo)". "Não se aplica" exige motivo; sem evidência, é "não auditado".
- Seção sem achado recebe `* Nenhum achado nesta categoria.`
- Problema visto fora do escopo vai em uma linha no Resumo Executivo.

Auditoria de repositório ou de módulo: salve em `REVIEW.md` na raiz do projeto e mostre o resumo no chat. Diff, PR ou código colado: entregue no chat com a mesma estrutura, sem as seções vazias; grave arquivo só se pedirem.

`assets/exemplo/projeto-exemplo/` é um projeto vulnerável de propósito e `assets/exemplo/REVIEW.exemplo.md` é o relatório esperado para ele. Abra só para calibrar o nível de detalhe ou para testar a skill. O exemplo cita números de prática; isso não é mais exigido.

## Não faça

- Varrer o repositório inteiro quando o pedido foi um módulo, um diff ou um PR.
- Afirmar algo sobre arquivo que não leu, ou marcar como protegido por falta de evidência.
- Corrigir código sem pedido.
- Inventar achado para preencher seção.
- Rodar scan de dependências ou suíte de testes mais de uma vez, ou em revisão de diff.
- Reproduzir no relatório segredo ou dado pessoal real encontrado; aponte o local e mascare o valor.
