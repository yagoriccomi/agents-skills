# Políticas, opt-in e enforcement

Atualizado em 21/10/2026 (páginas lidas: policy-enforcement, policy-enforcement-violations, getting-opt-in, pricing/ai-providers; sem mudança de texto nas políticas desde 13/07 que eu tenha identificado, só itens abaixo marcados).

Fontes primárias: [Policy Enforcement](https://developers.facebook.com/documentation/business-messaging/whatsapp/policy-enforcement), [Policy Violations](https://developers.facebook.com/documentation/business-messaging/whatsapp/policy-enforcement-violations), [Getting Opt-in](https://developers.facebook.com/documentation/business-messaging/whatsapp/getting-opt-in), [WhatsApp Business Messaging Policy](https://www.whatsapp.com/legal/business-policy/), [Commerce Policy](https://www.whatsapp.com/legal/commerce-policy/) e [Business Terms](https://www.whatsapp.com/legal/business-terms).

## Regras operacionais

- Obtenha opt-in claro para mensagens e respeite a finalidade declarada, preferências e opt-out.
- Não envie spam, conteúdo enganoso, pressão indevida ou mensagens para listas sem base de relacionamento.
- Verifique a Commerce Policy para categorias restritas; não inferir que uma categoria permitida em Ads também é permitida na WhatsApp Business Platform.
- Monitore qualidade, bloqueios, reclamações, template status e `account_update`/`account_alerts`.
- Mantenha prova de origem do opt-in, finalidade, data, versão do texto e mecanismo de revogação.

## Opt-in (getting-opt-in, lida em 21/10/2026)

Opt-in pode ser geral (não específico do WhatsApp) desde a atualização de nov/2024 da política, se cumprir a lei local. Exigências: declarar claramente que a pessoa aceita receber comunicação, nomear o negócio e cumprir a lei aplicável. Métodos aceitos como exemplo: SMS, site, telefone (IVR), presencial/papel. Recomenda opt-in por categoria e opt-out claro. Sistemas aplicam rate limit a negócios com qualidade baixa por tempo prolongado. Usuário também pode parar de receber marketing de um negócio ([user preferences](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/marketing-templates#user-preferences-for-marketing-messages)).

## Enforcement

Violações repetidas geram aviso e depois restrições crescentes (página policy-enforcement): bloqueio de 1 ou 3 dias para templates marketing/utility/authentication e para adicionar números; bloqueio de 5, 7 ou 30 dias para qualquer mensagem; lock por tempo indeterminado (só sai por apelação); desativação permanente. Violação grave (exploração infantil, golpes, terrorismo, drogas ilegais) gera offboarding imediato. Apelação em Business Support Home (decisão em geral em 24 a 48 h, `Unchanged` ou `Reversed`); nem toda violação de spam pode ser apelada. Casos graves podem gerar offboarding imediato. Feedback negativo excessivo também pode limitar ou remover o negócio.

Não prometa desbloqueio, prazo ou aprovação. Direcione a revisão para Business Support Home e registre a decisão. Em integração multi-cliente, exponha alertas de enforcement ao cliente e pause automações de marketing quando a conta estiver restrita.

## Categorias de risco

O snapshot de violações (lido em 21/10/2026) enumera categorias como `ADULT`, `ALCOHOL`, `ANIMALS`, `BODY_PARTS_FLUIDS`, `DATING`, `DIGITAL_SERVICES_PRODUCTS`, `DRUGS`, `GAMBLING`, `HEALTHCARE`, `ILLEGAL_PRODUCTS`, `MISLEADING`, `OVERTLY_SEXUALIZED_POSITIONING`, `REAL_FAKE_CURRENCY`, `SCAM`, `SUPPLEMENTS`, `THIRD_PARTY_INFRINGEMENTS`, `TOBACCO`, `UNAUTHORIZED_MEDIA`, `WEAPONS`. A lista e os exemplos mudam; sempre abra a política viva antes de aprovar um caso.

## Política de IA e preço (desde 15/01/2026)

Os [Termos](https://www.whatsapp.com/legal/business-solution-terms/) atualizados em 15/01/2026 restringem "AI Providers" (LLMs, assistentes de IA de uso geral) a oferecer assistentes gerais só onde Meta é legalmente obrigada a permitir; nesses mercados há regra própria de preço para service messages. Detalhes, mercados e datas (incluindo Türkiye desde 15/10/2026): ver `observabilidade-limites-e-precos.md` e [pricing/ai-providers](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/ai-providers). Bots de atendimento de uma empresa sobre seu próprio negócio não são o alvo dessa regra; confirme sempre no texto vivo dos Termos.

## Pacing e qualidade

Mensagens do Direct Send e templates estão sujeitas a pacing de portfolio; resultados (retida, entregue depois, descartada) vêm só por webhooks de status ([supported-features-and-limits](https://developers.facebook.com/documentation/business-messaging/whatsapp/direct-send/supported-features-and-limits#message-pacing), desde 10/2026).
