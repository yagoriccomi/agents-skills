---
name: docs-meta
description: Integre, consulte, projete e revise soluções com a WhatsApp Business Platform oficial da Meta. Use para WhatsApp Cloud API, Graph API, Business Management API, mensagens, mídia, templates, webhooks, Embedded Signup, Flows, grupos, chamadas, catálogos, pagamentos, Marketing Messages API, analytics, limites, preços, permissões, políticas, enforcement e migração. Antes de afirmar uma rota, campo, versão, limite, preço, política ou disponibilidade, consulte a referência oficial viva e o contrato versionado correspondente.
---

# Meta WhatsApp Cloud API

Skill para a WhatsApp Business Platform hospedada pela Meta. Abrange a Cloud API de mensagens e os recursos relacionados documentados pela Meta, sem confundir isso com WhatsApp Web, bibliotecas não oficiais, On-Premises API ou apenas anúncios Click-to-WhatsApp.

## Fonte de verdade

1. Use `references/catalogo-oficial.md` para descobrir a página certa e `references/rotas.md`/`contracts/routes.json` para localizar rotas.
2. Leia o snapshot local correspondente em `references/snapshots/` quando ele existir.
3. O texto integral de todas as páginas está em `references/paginas/`, uma por arquivo, com a URL de origem na primeira linha. Ache a página em `references/paginas/indice.txt` (arquivo, título e URL; busque por palavra com `grep -i`) e leia o arquivo. A data e a contagem da coleta estão em `references/paginas/coletado-em.txt`; `sem-conteudo.txt` lista os endereços do mapa que não devolvem página (caminhos antigos).
4. Se houver Firecrawl, revalide a página viva com `scripts/obter-doc.sh <URL>` antes de afirmar um detalhe que pode ter mudado; `scripts/espelhar-paginas.sh` refaz o espelho inteiro. Sem Firecrawl ou sem rede, valem as páginas guardadas: diga a data da coleta ao responder. Nunca responda de memória o que está numa página.
5. Para referências REST, prefira a página `v*.md` e o `v*.openapi.yaml` que ela própria aponta. A versão Graph padrão desta skill é `v26.0` (lançada em 29/07/2026); os contratos v25 locais continuam sendo a fonte primária até a Meta publicar os OpenAPI v26 (hoje `v26.0.openapi.yaml` retorna HTTP 500 e as páginas de referência WhatsApp só oferecem v23/v24/v25; o changelog do Graph v26 não traz mudança de Cloud API). O arquivo `contracts/business-messaging-api_v23.0.yaml` é mantido como inventário amplo do repositório oficial `facebook/openapi`, não como padrão de execução.
6. Em conflito, a documentação versionada mais recente e os termos/políticas atuais da Meta prevalecem. Registre a URL, versão e data de consulta.

## Roteamento rápido

| Necessidade | Leia primeiro |
| --- | --- |
| Primeira integração, IDs e token | `references/arquitetura-e-autenticacao.md` |
| Mensagens, mídia e templates | `references/mensagens-e-templates.md` |
| Receber mensagens e status | `references/webhooks.md` e `references/snapshots/` de Webhooks |
| Rotas REST de contratos e rotas recentes sem OpenAPI | `references/rotas.md`, `references/rotas-documentadas-sem-openapi.md` e `contracts/business-messaging-api_v23.0.yaml` |
| Flows, Embedded Signup ou In-App Signup | `references/flows-e-embedded-signup.md` e `references/changelog-e-delta-2026-10-21.md` |
| Grupos, chamadas, catálogo, pagamentos (Pix), Conversation Routing, novo modelo de contas ou números de telefone | `references/recursos-avancados.md` |
| Preços, limites, qualidade e throughput | `references/observabilidade-limites-e-precos.md` |
| Políticas, opt-in e enforcement | `references/politicas-e-compliance.md` |
| Repositórios e exemplos oficiais | `references/repositorios-oficiais.md` |
| Mudanças recentes, beta e migrações | `references/changelog-e-delta-2026-10-21.md` (13/07 a 20/10/2026), `references/changelog-e-delta-2026-07-13.md` (histórico anterior), snapshot de `changelog` e `scripts/consultar-changelog.sh` |
| Versão Graph, expiração e contratos v26/v25 | `references/versoes.md` |

## Fluxo de integração

1. Classifique o cenário: desenvolvedor direto, Tech Provider, Solution Partner, coexistência ou apenas uso próprio.
2. Identifique `Business Portfolio`, WABA/WAAC quando aplicável, `PHONE_NUMBER_ID`, Messaging Account, destinatário e versão do Graph API. Não trate telefone, WABA e phone number ID como equivalentes.
3. Defina o token adequado: User token apenas para teste inicial; System User token para integração própria; Business Integration System User token para clientes onboarded via Embedded Signup.
4. Confirme permissões, acesso de ativos e App Review antes de testar um cliente externo.
5. Configure o webhook com GET de verificação, POST assinado e assinatura dos campos necessários. Valide `X-Hub-Signature-256` sobre o corpo bruto antes de interpretar JSON.
6. Envie primeiro uma mensagem de template aprovada. Depois, só envie mensagens não-template enquanto a janela de atendimento ao cliente estiver aberta. `Direct Send` é uma exceção em beta aberto para utilidade/autenticação: confirme elegibilidade, limites e regras vivas antes de usá-lo.
7. Persista IDs, estado e eventos de forma idempotente. Responda rapidamente ao webhook e processe o trabalho pesado em fila.
8. Verifique status, erros, qualidade, limite, preço e changelog antes de declarar a integração pronta.

## Guardrails obrigatórios

- Nunca exponha, registre ou cole access tokens, app secret, client secret, verify token ou payloads pessoais reais. Use placeholders redigidos.
- Não copie exemplos com credenciais reais; substitua por `<ACCESS_TOKEN>`, `<APP_SECRET>` e `<VERIFY_TOKEN>`.
- Não invente campos, rotas, versões ou limites a partir de SDKs comunitários. SDK arquivado ou wrapper não oficial é apenas material auxiliar.
- Não trate HTTP 200 como sucesso sem examinar o JSON; erro Graph `200` é diferente de status HTTP 200.
- Não envie marketing sem base legal/opt-in e sem respeitar políticas, qualidade, categorias e preferências do usuário.
- Não implemente In-App Signup como canal de opt-in no Brasil: a disponibilidade atual da Meta o exclui. Revalide país e `policy.tos` na página viva antes de criar qualquer signup.
- Para mensagens ou chamadas com mais de uma Messaging Account no mesmo número, envie `messaging_account_id`; não inicie código novo com o alias depreciado `paid_messaging_account_id`.
- Não coloque tokens em query string quando a referência aceitar `Authorization: Bearer`; nunca use logs de requisição que capturem o header.
- Operações destrutivas ou de alto impacto — apagar mídia/template, remover número, desregistrar número, alterar billing, excluir grupo ou migrar ativo — exigem confirmação do usuário e checagem da referência atual.

## Atualização e validação

```bash
scripts/atualizar-catalogo.sh
scripts/atualizar-catalogo.sh --full
scripts/validar-cobertura.sh
scripts/obter-doc.sh "https://developers.facebook.com/documentation/business-messaging/whatsapp/changelog"
```

`atualizar-catalogo.sh` atualiza o mapa oficial, os contratos (tenta v26.0 por recurso e cai para v25.0 quando a Meta não publica o v26), o OpenAPI amplo do repositório Meta e snapshots primários de forma transacional. Com `--full`, raspa todas as URLs descobertas no mapa. `scripts/gerar-contratos.py` regenera `routes.json`, `rotas.md` e `coverage.json`. Se o mapa, o OpenAPI ou os snapshots vierem incompletos, o acervo anterior deve ser preservado.

## Escopo e lacunas honestas

O catálogo local atual registra as páginas encontradas pelo mapa oficial, contratos v25 fornecidos nas referências e o OpenAPI amplo disponível no repositório `facebook/openapi`. A Meta publica capacidades em páginas separadas, com versões e disponibilidade condicionais; por isso “todas as rotas” significa “todas as rotas presentes nos contratos locais + índice vivo de referências”, não uma promessa de imutabilidade. Para qualquer resposta de produção, siga a página viva, o changelog e os termos da Meta.
