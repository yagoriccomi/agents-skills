---
name: seguranca-projeto
description: "Auditoria de segurança aprofundada (Web, Mobile, APIs, Banco de Dados): vazamento de dados, autenticação e autorização, criptografia, injeções, segredos expostos e CVEs de dependências, com a correção de cada brecha. ACIONAR sempre que o usuário disser: pentest, check de segurança, devsecops, auditar cve, blindar app, proteger dados, segurança robusta."
---

# Segurança do Projeto

Audite a fundo a segurança do que foi pedido: pense como atacante, prove cada brecha com evidência e entregue a correção. Esta skill é a auditoria aprofundada, feita sob pedido. A revisão geral de código, com segurança básica, é da `revisar-projeto`.

## Regras

1. **O escopo é o que foi pedido.** Um módulo, um diff, um PR ou uma rota: audite isso e o que ele usa diretamente (middleware de autenticação, consulta ao banco, configuração). Repositório inteiro só quando o pedido é esse ("pentest do projeto", "check de segurança completo").
2. **Todo achado tem evidência.** `arquivo:linha`, tabela, dependência ou configuração real. O que não foi lido é "não auditado", nunca "seguro".
3. **Ferramenta pesada roda uma vez.** Scan de dependências, de segredos e de histórico do Git: uma execução por auditoria, e só quando o escopo inclui o que ela verifica. Reaproveite o resultado; não repita após cada correção.
4. **Nunca exponha segredo nem dado pessoal real.** Na saída e nos arquivos, use placeholder. Valor real fica em variável de ambiente, e `.env` fica fora do Git.
5. **Corrija dentro do escopo, relate o resto.** Pedido de correção ("blindar", "proteger", "corrigir"): aplique as correções do escopo. Pedido de diagnóstico ("pentest", "check", "auditar"): entregue o relatório com a correção proposta em código. Brecha fora do escopo vai para o relatório, não para o código.
6. **Ação irreversível pede confirmação.** Rotacionar chave, reescrever histórico do Git, `push --force`, alterar policy ou regra em banco real.

## As cinco causas de vazamento

Cinco falhas respondem pela maior parte dos vazamentos reais. Verifique as que o escopo alcança; em auditoria do repositório inteiro, as cinco.

| # | Causa | Sinal no código |
|---|---|---|
| V1 | Banco sem RLS ou com regras abertas (Supabase, Firebase) | tabela sem `enable row level security`, policy `using (true)`, `allow read, write: if true`, `service_role` fora do servidor |
| V2 | Autorização decidida no front-end | papel lido de `localStorage`, do body ou de header cru; rota que muta estado sem checagem no servidor |
| V3 | IDOR | busca, alteração ou download por ID sem o dono na cláusula de filtro |
| V4 | Segredo no código, no bundle, no binário ou no histórico do Git | chave ou senha literal; `.env` versionado |
| V5 | Input sem tratamento (XSS) | `innerHTML`, `dangerouslySetInnerHTML`, `v-html`, template sem escape, entrada sem validação de schema no servidor |

Cada causa verificada recebe veredicto: vulnerável, protegido, não se aplica (com motivo) ou não auditado. Os comandos de busca e o código de correção de cada uma estão em [`references/top5-vazamentos.md`](references/top5-vazamentos.md); leia quando for verificar ou corrigir uma delas.

## Por plataforma

Adapte a auditoria à superfície que o escopo tem.

- **Web:** CSP e HSTS, CORS restrito a domínios confiáveis, cookie `HttpOnly; Secure; SameSite`, defesa contra XSS e CSRF.
- **API:** token verificado no servidor (JWT com algoritmo forte, expiração curta, sem `alg:none`), rate limiting em login e escrita, limite de payload, validação de schema.
- **Mobile:** nenhum segredo no binário, ofuscação, pinning de certificado, banco local criptografado em repouso.
- **Banco:** query parametrizada ou ORM, credencial com menor privilégio, senha com hash lento e salt (bcrypt ou Argon2), dado sensível criptografado em repouso.
- **Infra:** HTTPS em todo o tráfego, configuração em variável de ambiente, debug e stack trace desligados em produção.

O checklist completo por plataforma, as bibliotecas de blindagem e os comandos de scan por stack estão em [`references/checklist-plataformas.md`](references/checklist-plataformas.md); leia quando a auditoria for do repositório inteiro, quando o escopo incluir dependências ou quando precisar indicar biblioteca para a correção.

## Fluxo

1. **Delimitar.** Diga em uma linha o escopo e a plataforma. Se o pedido não der o escopo e o repositório for grande, pergunte uma vez, junto com qualquer outra decisão que seja do usuário, pela skill `perguntas-simples`.
2. **Reconhecer.** Leia o código do escopo e o que ele usa: autenticação e autorização, entrada do usuário, acesso a dados, segredos e configuração. Busque os padrões perigosos por texto antes de ler arquivo inteiro.
3. **Verificar.** As cinco causas que o escopo alcança, depois os itens da plataforma. Para cada brecha, registre a evidência e como um atacante a exploraria.
4. **Dependências e segredos**, se o escopo incluir: um scan de CVE da stack (ex.: `npm audit --omit=dev`, `pip-audit`, `osv-scanner -r .`) e um de segredos (`gitleaks detect --source . --redact`). Uma vez cada.
5. **Corrigir ou propor**, da maior para a menor gravidade: primeiro o que dá acesso imediato ao atacante (segredo vazado, injeção, senha sem hash, tabela aberta), depois o endurecimento. Segredo exposto: rotacionar vem antes de apagar do código, porque apagar não revoga.
6. **Validar a correção** só no ponto corrigido: os testes do módulo alterado, ou a tentativa de acesso indevido que antes funcionava.
7. **Relatar** no formato abaixo.

## Relatório

Entregue no chat. Grave em arquivo só se o usuário pedir.

```markdown
## Relatório de Segurança

**Escopo:** [o que foi auditado] · **Não auditado:** [o que ficou de fora e por quê]

### Causas de vazamento
| # | Causa | Veredicto | Evidência |
|---|-------|-----------|-----------|
| V1 | Banco sem RLS / regras abertas | [veredicto] | [tabela ou arquivo:linha] |

### Crítico (acesso imediato do atacante)
- **[Brecha]:** [explicação e como seria explorada]
  **Onde:** [arquivo:linha, dependência ou configuração]
  **Correção:** [aplicada ou proposta, com o código]

### Alto e médio (endurecimento)
- ...

### Fora do escopo
- [brecha vista de passagem, não corrigida]

### Próximos passos
1. [correção mais urgente]
```

Seção sem achado recebe "Nenhum achado". Na tabela entram só as causas verificadas.

## Não faça

- Auditar o repositório inteiro quando o pedido foi um módulo, um diff ou um PR.
- Rodar scan de dependências ou de segredos mais de uma vez na mesma auditoria.
- Declarar seguro o que não foi lido.
- Imprimir chave, token, senha ou dado pessoal real.
- Apagar um segredo do código e dar o caso por resolvido sem rotacionar a chave.
- Entregar só o diagnóstico, sem a correção em código.
- Reescrever histórico do Git, rotacionar chave ou mexer em banco real sem confirmação.
