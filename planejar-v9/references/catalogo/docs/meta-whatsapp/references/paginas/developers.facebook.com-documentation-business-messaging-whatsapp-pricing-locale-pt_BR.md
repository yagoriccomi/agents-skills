<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/?locale=pt_BR -->
Plataforma do WhatsApp Business

Esta página foi traduzida do inglês para outro idioma usando IA. O conteúdo traduzido por IA pode conter erros, omissões ou divergências de sentido. Como a tradução automática pode ser imprecisa ou pouco clara, consulte o
conteúdo original em inglês
desta página para validar as orientações corretas.

Isso foi útil?

# Preços na plataforma do WhatsApp Business

Updated: 30 de set de 2026

Copiar para LLM

[Ver como Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing.md)

Esta página abrange os preços da API de Nuvem e da API de Mensagens de Marketing para o WhatsApp, para as seguintes categorias de mensagens: marketing, utilidade, autenticação, serviço e Meta Business Agent.

Esta página reflete as atualizações de preços que entraram em vigor em 1º de outubro de 2026, conforme o fuso horário da conta de mensagens. Veja os detalhes completos dessas atualizações [abaixo](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/?locale=pt_BR#effective-october-1-2026).

## Como a Meta cobra pelas mensagens

Em vigor a partir de 1º de julho de 2025: a Meta cobra **por mensagem**, conforme os padrões do setor. A Meta cobra por categoria e mercado, e apenas por mensagens de empresas para usuários. A Meta **não** cobra pelas mensagens de usuários para empresas.

- As empresas só serão cobradas quando a mensagem for _entregue_. A Meta _não_ cobra pelas mensagens enviadas.
- As taxas para mensagens variam com base em dois fatores: a. a [categoria](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/?locale=pt_BR#message-categories) da mensagem ("categoria") e b. o [código telefônico do país](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/?locale=pt_BR#pricing-regions-on-the-rate-card-country-calling-codes) ("mercado") do número de telefone do destinatário no WhatsApp.

### Categorias de mensagem

Com a introdução do Meta Business Agent a partir de 1º de julho de 2026, a Meta terá cinco categorias de mensagens diferentes na Plataforma do WhatsApp Business. Uma mensagem de uma empresa para um usuário tem apenas uma das cinco categorias. Portanto, ela pode gerar apenas uma cobrança, conforme a categoria da mensagem.

#### Mensagens de modelo

_As empresas podem usar modelos de mensagem para alcançar os usuários_ – **Os modelos de mensagem** (`"type":"template"`) podem ser entregues a qualquer momento. As mensagens de modelo são categorizadas em 3 categorias, conforme mostrado a seguir. Consulte [categorização de modelos](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/template-categorization) para saber como os modelos de mensagens são categorizados.

1. **Marketing**: mensagens de modelo para objetivos promocionais
2. **Utilidade**: mensagens de modelo para objetivos informativos ou de transação
3. **Autenticação**: modelos de mensagem para objetivos de verificação de identidade.

#### Mensagens que não são de modelo

_As empresas só podem usar mensagens que não são de modelo para responder aos usuários_ – **As mensagens que não são de modelo** (`"type":"text"`, `"type":"image"` e assim por diante) só podem ser enviadas em uma [janela de atendimento ao cliente](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/?locale=pt_BR#customer-service-window-csw) aberta de 24 horas, que é aberta e redefinida a cada mensagem do usuário. Vale ressaltar que a empresa também pode usar modelos de mensagem para responder aos usuários. No entanto, mensagens que não sejam de modelo _não podem_ ser usadas para entrar em contato com os usuários.

1. **Serviço** – Qualquer mensagem que não seja um modelo _não_ fornecida pela plataforma do Meta Business Agent. Esses recursos podem ser alimentados por uma solução de IA de terceiros ou por pessoas (como representantes de atendimento ao cliente). Os tipos de mensagens (descritos em [Enviar mensagens](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/send-messages#message-types)) incluem mensagens de endereço, mensagens de áudio, mensagens interativas de solicitação de localização e muito mais.
2. **Meta Business Agent** – Qualquer mensagem sem modelo com tecnologia da Plataforma do Meta Business Agent.

### Cobranças por categoria de mensagem

#### Cobranças por mensagens de marketing, utilidade, autenticação e serviço

- _Cobrança por_: mensagem entregue.
- _Medidor_: por mensagem.
- _Taxa_: varia de acordo com o mercado, alinhada aos padrões do setor. As taxas por categoria também variam. Por isso, as taxas variam por mercado e categoria.
- _Custo por mensagem_:

  - Utilidade, autenticação e serviço: fixo, de acordo com as taxas publicadas.
  - Marketing: para a API de Nuvem, fixo, por taxas publicadas. Para a API de Mensagens de Marketing para o WhatsApp, pode variar por mensagem se as empresas optarem por usar o [recurso de preço máximo](https://developers.facebook.com/documentation/business-messaging/whatsapp/marketing-messages/pricing).
- _Níveis de volume_: somente para mensagens de autenticação e utilidade. Saiba mais sobre [níveis de volume](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/?locale=pt_BR#volume-tiers-for-utility-and-authentication-messages).
- _Frequência de atualizações_: por calendário de preços publicado.
- _Mensagens gratuitas_: Duas instâncias (todas as mensagens na janela de ponto de entrada gratuito; nível gratuito de mensagens de serviço mensais). Saiba mais sobre [quando a Meta não cobra](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/?locale=pt_BR#when-meta-does-not-charge).

#### Cobranças por mensagens do Meta Business Agent

- _Cobrança por_: mensagem entregue.
- _Medição_: por mensagem, com base em uma cobrança por token que abrange o processamento do agente de IA (consumo de token) e a entrega da mensagem. A Meta cobra apenas pelos tokens de entrada e saída e _não_ cobra por tokens de cache.
- _Taxa_: uma taxa global de US$ 2,00 por 1 milhão (M) de tokens. Uma mensagem normalmente consome entre 20.000 e 25.000 tokens, o que equivale a aproximadamente 4 a 5 centavos de dólar por mensagem.
- _Custo por mensagem_: varia de acordo com a complexidade. Respostas simples consomem menos tokens e custam menos; respostas complexas consomem mais tokens e custam mais.
- _Níveis de volume_: não se aplica.
- _Mensagens gratuitas_: não se aplica.

### Exemplo de preços

Veja a seguir um exemplo de interação entre uma empresa e um usuário. Começa com a empresa entrando em contato com um modelo de marketing, usando o Meta Business Agent para responder às perguntas do usuário, encaminhando para um representante de atendimento ao cliente e, por fim, enviando uma confirmação do pedido, tudo isso em até uma hora. Leve em consideração o seguinte:

- A Meta cobra por cada mensagem da empresa para o usuário. Como há 5 mensagens entregues, há 5 cobranças.
- Cada mensagem é cobrada apenas uma vez, conforme a categoria dela. As colunas de "categoria de mensagem" e "cobranças incorridas" sempre se alinham.
- Se a conversa tivesse começado com um usuário enviando mensagem para a empresa a partir de um anúncio de clique para o WhatsApp (ocorrendo, portanto, na [janela de ponto de entrada gratuito](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/?locale=pt_BR#free-entry-point-window-fep)), três das cinco mensagens _não_ seriam cobradas. O Meta Business Agent continua carregado.

|     |     |     |     |     |
| --- | --- | --- | --- | --- |
| **Conteúdo da mensagem** | **Remetente** | **Tipo de mensagem** | **Categoria da mensagem** | **Cobranças incorridas** |
| Lembrete de abandono de carrinho | Empresas |  | Marketing | Marketing |
| "Vocês têm isso em tamanho pequeno?" | Usuário | – | – | – |
| Resposta com tecnologia da Meta à pergunta do usuário | Empresas | Sem modelo | Meta Business Agent | Meta Business Agent |
| “Você tem isso em branco?” | Usuário | – | – | – |
| Resposta com tecnologia da Meta à pergunta do usuário | Empresas | Sem modelo | Meta Business Agent | Meta Business Agent |
| “Tudo pronto para finalizar a compra, mas meu cartão expirou.” | Usuário | – | – | – |
| _Meta Business Agent transfere para o representante de atendimento ao cliente_ | – |
| O representante do atendimento ao cliente responde à pergunta do usuário | Empresas | Sem modelo | Serviço | Serviço |
| Confirmação do pedido | Empresas |  | Utilidade | Utilidade |
|  |  |  | **Cobrança total** | **5 cobranças** |

### Mercados

A partir de 1º de outubro de 2026: a Meta terá 47 mercados na tabela de tarifas. 39 deles representam países nomeados (como Brasil, México e Índia), e 8 representam regiões (como Outros países da América Latina). Um mapeamento desses códigos com os códigos telefônicos dos países pode ser encontrado [abaixo](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/?locale=pt_BR#pricing-regions-on-the-rate-card-country-calling-codes). Se a empresa entrega uma mensagem a um usuário em um país que é...

- Nomeado na tabela de tarifas → A Meta cobra a tarifa desse mercado
- Em uma região "Outros" → a Meta cobra a taxa da região em todos os mercados

## Quanto a Meta cobra pelas mensagens

A Meta publica taxas para garantir a transparência em todas as 5 categorias e 47 mercados. Consulte nossas [tabelas de taxas e níveis de volume](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/?locale=pt_BR#rate-cards-and-volume-tiers).

### Tabelas de taxas e níveis de volume

As tabelas de taxas abaixo refletem as taxas e os níveis de volume atuais, que entrarão em vigor a partir de 1º de outubro de 2026, com base no fuso horário da sua conta de mensagens. As taxas também estão disponíveis no [site do WhatsApp Business⁠](https://l.facebook.com/l.php?u=https%3A%2F%2Fbusiness.whatsapp.com%2Fproducts%2Fplatform-pricing%23rates&h=AUCIDLSV0l9TZXXD0O00VLCouCm0oboPETP2QS5ox-P-IZjTwKiQZoSE-pjhEgHtYCiX8t5MOjRzbUSTMcCrGw10OFmrqWRa2Mxt7wS5KN5CHMrqVf45kJpS1dMTFuIZi-ldtWoWQHuY1Q).

| Moeda | Lançamento em 2026? | **Taxas de lista** (CSV) | **Níveis de volume para mensagens de autenticação e utilidade** (CSV) | **Listas de taxas e níveis de volume** (PDF) |
| --- | --- | --- | --- | --- |
| USD | Já disponível | [Taxas da lista em USD](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F829311379_1537421421402610_366484812346475911_n.csv%3F_nc_cat%3D111%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3Dco38A6m2bGgQ7kNvwEI5nwE%26_nc_oc%3DAdry1bVTXv471FjhcsYQ1vHzxEwE9s08-SvzVv665UcriEvRgDrnlsgF4qdYR_5dLos%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3D1460F9U3sx1_H4-kLOp8JQ%26_nc_ss%3D7b289%26oh%3D00_AQTVg4veWVUXfyPHR_hJh6TX4h1jRbB742lmMwIl-Wrz6Q%26oe%3D6B03D0C2&h=AUCIDLSV0l9TZXXD0O00VLCouCm0oboPETP2QS5ox-P-IZjTwKiQZoSE-pjhEgHtYCiX8t5MOjRzbUSTMcCrGw10OFmrqWRa2Mxt7wS5KN5CHMrqVf45kJpS1dMTFuIZi-ldtWoWQHuY1Q) | [Níveis de volume em USD](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-2.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F830197941_1665057081977768_2267409043178611359_n.csv%3F_nc_cat%3D108%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DxjGGRP21QFQQ7kNvwFjtiVK%26_nc_oc%3DAdoVFrl_EVNMpi34QrfHhtLt6Oobtdl8ir9a2YIMLjvBx_KGhBj_ZQzrF5CCvmApVCs%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-2.xx%26_nc_gid%3D1460F9U3sx1_H4-kLOp8JQ%26_nc_ss%3D7b289%26oh%3D00_AQSgv9HjvwG5etZ4Idl_ZzbWZWL8RzVEz4JAwSk3NFHrxA%26oe%3D6B03EA97&h=AUCIDLSV0l9TZXXD0O00VLCouCm0oboPETP2QS5ox-P-IZjTwKiQZoSE-pjhEgHtYCiX8t5MOjRzbUSTMcCrGw10OFmrqWRa2Mxt7wS5KN5CHMrqVf45kJpS1dMTFuIZi-ldtWoWQHuY1Q) | [Taxas e níveis de volume em USD](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-2.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F830454456_1096335989550117_8713722417447655185_n.pdf%3F_nc_cat%3D101%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3Dot0FRKTGrJUQ7kNvwF-Ns9w%26_nc_oc%3DAdoRg-Hwfc8hf6CtibKKA8MeI_OEgoYD06Ikt2RcrlsJllwxsafRz6YK2Tc_0Oxi7x0%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-2.xx%26_nc_gid%3D1460F9U3sx1_H4-kLOp8JQ%26_nc_ss%3D7b289%26oh%3D00_AQQGPk6P7qEHRn__yFNyegnxkDmWJ98XoWEs-J98edUwRg%26oe%3D6B03E72A&h=AUCIDLSV0l9TZXXD0O00VLCouCm0oboPETP2QS5ox-P-IZjTwKiQZoSE-pjhEgHtYCiX8t5MOjRzbUSTMcCrGw10OFmrqWRa2Mxt7wS5KN5CHMrqVf45kJpS1dMTFuIZi-ldtWoWQHuY1Q) |
| AED | 1º de abril de 2026 | [Taxas da lista em AED](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-2.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F829263173_1596473021329937_3163308178380957778_n.csv%3F_nc_cat%3D105%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DY5w8pU2zt4MQ7kNvwHEW0y9%26_nc_oc%3DAdo0RCsDmb0092q5tvy-BM5QNe4htJDTfAF1ektmeCbPf0CPjRpJPB4kQrPayyCtU90%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-2.xx%26_nc_gid%3D1460F9U3sx1_H4-kLOp8JQ%26_nc_ss%3D7b289%26oh%3D00_AQT13b1VsR_-giVxV0qTS8-wUtPcysvzsd5wXxzhIcEZFA%26oe%3D6B03C695&h=AUCIDLSV0l9TZXXD0O00VLCouCm0oboPETP2QS5ox-P-IZjTwKiQZoSE-pjhEgHtYCiX8t5MOjRzbUSTMcCrGw10OFmrqWRa2Mxt7wS5KN5CHMrqVf45kJpS1dMTFuIZi-ldtWoWQHuY1Q) | [Níveis de volume em AED](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-2.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F828552120_1496052882350873_5752346429778386477_n.csv%3F_nc_cat%3D103%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DB25HwlbQTIQQ7kNvwGe4ntc%26_nc_oc%3DAdo8toFG8lODgXgFC0BTJ9lXt9vyC90k9n8qUCP4zNvNqUA-XpP8GXPfHZZgdFytf58%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-2.xx%26_nc_gid%3D1460F9U3sx1_H4-kLOp8JQ%26_nc_ss%3D7b289%26oh%3D00_AQS-cSSQlW71FIhJmreu-l778Xm6kv36-EECJ8lLOk2MMw%26oe%3D6B03D093&h=AUCIDLSV0l9TZXXD0O00VLCouCm0oboPETP2QS5ox-P-IZjTwKiQZoSE-pjhEgHtYCiX8t5MOjRzbUSTMcCrGw10OFmrqWRa2Mxt7wS5KN5CHMrqVf45kJpS1dMTFuIZi-ldtWoWQHuY1Q) | [Taxas e níveis de volume em AED](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F830729421_2725714994597834_8393010439741345135_n.pdf%3F_nc_cat%3D103%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DahH-QgmSPmsQ7kNvwH4r546%26_nc_oc%3DAdotQ42HfPWvDpMfLiJh98QwJ2UXQd5R4BkmT6RqNnTf-Ou6bpu3yQcd6GhWF7yy6r4%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3D1460F9U3sx1_H4-kLOp8JQ%26_nc_ss%3D7b289%26oh%3D00_AQQ11Rbj1ckhFSbqkhFkRrk1LBsnG9cH3BtW3_rB3oH8Rw%26oe%3D6B03E8EF&h=AUCIDLSV0l9TZXXD0O00VLCouCm0oboPETP2QS5ox-P-IZjTwKiQZoSE-pjhEgHtYCiX8t5MOjRzbUSTMcCrGw10OFmrqWRa2Mxt7wS5KN5CHMrqVf45kJpS1dMTFuIZi-ldtWoWQHuY1Q) |
| ARS | 1º de abril de 2026 | [Taxas da lista em ARS](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F830160573_2006910680021339_978234198250865501_n.csv%3F_nc_cat%3D101%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3Dzl6JKzGWbdMQ7kNvwH55YPN%26_nc_oc%3DAdps7bGHhFC7LsGWyHGKpUf3i4rObyZsnWkbRyHCv_bWS8zfgtq2LWhr2SNPDc6JCbM%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3D1460F9U3sx1_H4-kLOp8JQ%26_nc_ss%3D7b289%26oh%3D00_AQRlHQ6X9s_gX7BA31Gim_0CmMXxqyLlP_TfaIU8NOscyw%26oe%3D6B03E42E&h=AUCIDLSV0l9TZXXD0O00VLCouCm0oboPETP2QS5ox-P-IZjTwKiQZoSE-pjhEgHtYCiX8t5MOjRzbUSTMcCrGw10OFmrqWRa2Mxt7wS5KN5CHMrqVf45kJpS1dMTFuIZi-ldtWoWQHuY1Q) | [Níveis de volume em ARS](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F829518156_1119622100720912_3458855226505096153_n.csv%3F_nc_cat%3D103%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DZfSAjfqOUPsQ7kNvwEGfAN7%26_nc_oc%3DAdpd7kjxPnVEYbhUi2Odq0bnPWjkznJUXFpa4oVGChaGL_FOnOIMtDyHX_iBcmP0FnI%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3D1460F9U3sx1_H4-kLOp8JQ%26_nc_ss%3D7b289%26oh%3D00_AQQVQJqpKmL9t07v-yQ_dudh-274kk3QoaEHw3wZVt2t_A%26oe%3D6B03D85D&h=AUCIDLSV0l9TZXXD0O00VLCouCm0oboPETP2QS5ox-P-IZjTwKiQZoSE-pjhEgHtYCiX8t5MOjRzbUSTMcCrGw10OFmrqWRa2Mxt7wS5KN5CHMrqVf45kJpS1dMTFuIZi-ldtWoWQHuY1Q) | [Taxas e níveis de volume em ARS](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-2.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F830454442_1450385510485805_7287215990627270236_n.pdf%3F_nc_cat%3D109%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DGCdKYPOUt3UQ7kNvwHTYMAV%26_nc_oc%3DAdqd2jH2Ss6ntvK4AtOXOR8hy0AVMPqbK9se3hQjKDmXtg2LYTnCd4_s-UBiK2gJdME%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-2.xx%26_nc_gid%3D1460F9U3sx1_H4-kLOp8JQ%26_nc_ss%3D7b289%26oh%3D00_AQRlw4aq6u4sPIXCsCqHMB9TCnyo_lr1Rf0gD_IHb9LurA%26oe%3D6B03DF8D&h=AUCIDLSV0l9TZXXD0O00VLCouCm0oboPETP2QS5ox-P-IZjTwKiQZoSE-pjhEgHtYCiX8t5MOjRzbUSTMcCrGw10OFmrqWRa2Mxt7wS5KN5CHMrqVf45kJpS1dMTFuIZi-ldtWoWQHuY1Q) |
| AUD | Já disponível | [Taxas da lista em AUD](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F829508093_1384896203813034_858505145095330958_n.csv%3F_nc_cat%3D109%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3D7TOef0La4iMQ7kNvwE1CwaE%26_nc_oc%3DAdocNDL1o6aAgBX87UmAfJDEqBeEJRZDrB4fkKFB5kkZGwX04zrh_i7Pi1Hxjs82fc0%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3D1460F9U3sx1_H4-kLOp8JQ%26_nc_ss%3D7b289%26oh%3D00_AQTyOBKrY7YdRlo5090Wat_cBQNW449oldKSfZORg5Sd7Q%26oe%3D6B03DDA0&h=AUCIDLSV0l9TZXXD0O00VLCouCm0oboPETP2QS5ox-P-IZjTwKiQZoSE-pjhEgHtYCiX8t5MOjRzbUSTMcCrGw10OFmrqWRa2Mxt7wS5KN5CHMrqVf45kJpS1dMTFuIZi-ldtWoWQHuY1Q) | [Níveis de volume em AUD](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F830650578_1419245610340245_212332511268909660_n.csv%3F_nc_cat%3D105%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DG0jCWHVTcgIQ7kNvwFcIYa9%26_nc_oc%3DAdoPBWpWf4c9xg2hKu_3B45MlTuJMEmj5bhB6EKbfvDE-dbJvjZ5dFe2lFTA9jYrpG0%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3D1460F9U3sx1_H4-kLOp8JQ%26_nc_ss%3D7b289%26oh%3D00_AQR9hsxFdJ5Y2YcQNrEcZSlU5mssYrEcV8NCpfX4yOGkiw%26oe%3D6B03D76A&h=AUCIDLSV0l9TZXXD0O00VLCouCm0oboPETP2QS5ox-P-IZjTwKiQZoSE-pjhEgHtYCiX8t5MOjRzbUSTMcCrGw10OFmrqWRa2Mxt7wS5KN5CHMrqVf45kJpS1dMTFuIZi-ldtWoWQHuY1Q) | [Taxas e níveis de volume em AUD](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F828712260_2025281694839995_1390899051075602251_n.pdf%3F_nc_cat%3D102%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DJnCOA9jDsgQQ7kNvwFbu9d-%26_nc_oc%3DAdoXZv6nbjU3IyYe1z7fBb9KI0U3JtjB0yzjIa5Eqw18G-MiJ9GPmoij1i4EOGN54VI%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3D1460F9U3sx1_H4-kLOp8JQ%26_nc_ss%3D7b289%26oh%3D00_AQQLWUGsWHuH5n-cqxwogJS1FqiZwbc_kOWp03qvHJHenQ%26oe%3D6B03EC8D&h=AUCIDLSV0l9TZXXD0O00VLCouCm0oboPETP2QS5ox-P-IZjTwKiQZoSE-pjhEgHtYCiX8t5MOjRzbUSTMcCrGw10OFmrqWRa2Mxt7wS5KN5CHMrqVf45kJpS1dMTFuIZi-ldtWoWQHuY1Q) |
| BRL | 1º de julho de 2026 | [Taxas de lista em BRL](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F829788045_1617107983472492_8786695655875075995_n.csv%3F_nc_cat%3D110%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DY6_-QbE7wwkQ7kNvwFSy5na%26_nc_oc%3DAdrd_AgNblfoVheGXLGL2OpOSzLiWVH-GG4_HTJr4ZzQQj_FHJyuLLWbP-MbrVenY8w%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3D1460F9U3sx1_H4-kLOp8JQ%26_nc_ss%3D7b289%26oh%3D00_AQRCKab_RbaN1s5xBFT_X8yCuXkNXDHj_okO-vwfAhfCRA%26oe%3D6B03E940&h=AUCIDLSV0l9TZXXD0O00VLCouCm0oboPETP2QS5ox-P-IZjTwKiQZoSE-pjhEgHtYCiX8t5MOjRzbUSTMcCrGw10OFmrqWRa2Mxt7wS5KN5CHMrqVf45kJpS1dMTFuIZi-ldtWoWQHuY1Q) | [Níveis de volume em BRL](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax7-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F829269450_2510706652768127_6060894304695032806_n.csv%3F_nc_cat%3D107%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3D_Y-b0nvCQ0oQ7kNvwEE0tf8%26_nc_oc%3DAdqFOmBfh0Tp_v6CbLOrTFkdL4LjI3CwLb26Jcgh0AYgL5nBmKjW1MhSVuas6evfCdQ%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax7-1.xx%26_nc_gid%3D1460F9U3sx1_H4-kLOp8JQ%26_nc_ss%3D7b289%26oh%3D00_AQQcPpYbTs7YxS79428N2aL0CMGHv1_GWP5eED4_kHVArA%26oe%3D6B03CC51&h=AUCIDLSV0l9TZXXD0O00VLCouCm0oboPETP2QS5ox-P-IZjTwKiQZoSE-pjhEgHtYCiX8t5MOjRzbUSTMcCrGw10OFmrqWRa2Mxt7wS5KN5CHMrqVf45kJpS1dMTFuIZi-ldtWoWQHuY1Q) | [Taxas e níveis de volume em BRL](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax7-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F830934598_2178334613028774_8273312350236532463_n.pdf%3F_nc_cat%3D109%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3D44zS21-XU9IQ7kNvwFXVk7y%26_nc_oc%3DAdpnBmkCIbjqH9bLtm2AKiGP4_FwCOsr0dPRwDs_B4Pwwiw7gY-myUwh7pWcyzmwJQ8%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax7-1.xx%26_nc_gid%3D1460F9U3sx1_H4-kLOp8JQ%26_nc_ss%3D7b289%26oh%3D00_AQTgP27sb7zEawxbB1DTLu8XfqJaK5ki4puC-2S4rS1TLA%26oe%3D6B03C91F&h=AUCIDLSV0l9TZXXD0O00VLCouCm0oboPETP2QS5ox-P-IZjTwKiQZoSE-pjhEgHtYCiX8t5MOjRzbUSTMcCrGw10OFmrqWRa2Mxt7wS5KN5CHMrqVf45kJpS1dMTFuIZi-ldtWoWQHuY1Q) |
| CLP | 1º de abril de 2026 | [Taxas da lista em CLP](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax7-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F829356757_4742038149410784_6145538776563438810_n.csv%3F_nc_cat%3D101%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DXTdJ9LTpBUQQ7kNvwEiOV2H%26_nc_oc%3DAdrecyvQ8QEeYN9Jhx85mzn3uji7f1ahqX_8tK-UKuQVOO_XfYV7WpOAZy8qUyOG5_w%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax7-1.xx%26_nc_gid%3D1460F9U3sx1_H4-kLOp8JQ%26_nc_ss%3D7b289%26oh%3D00_AQTKRpN5TMuoVEyNMNnVHXywAKQaDuK7kmXv9IbZlQQpqw%26oe%3D6B03DAF8&h=AUCIDLSV0l9TZXXD0O00VLCouCm0oboPETP2QS5ox-P-IZjTwKiQZoSE-pjhEgHtYCiX8t5MOjRzbUSTMcCrGw10OFmrqWRa2Mxt7wS5KN5CHMrqVf45kJpS1dMTFuIZi-ldtWoWQHuY1Q) | [Níveis de volume em CLP](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F829726017_937708729003310_4155270629725058776_n.csv%3F_nc_cat%3D100%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DQkCpZpnTP4UQ7kNvwFQhYGR%26_nc_oc%3DAdoVQClgOgHISSrqTTbLyhvMh3rNbSflc1OeNJAifL5HVwB_8TqHztMW0CWGRynsrTA%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3D1460F9U3sx1_H4-kLOp8JQ%26_nc_ss%3D7b289%26oh%3D00_AQRXQM4SKauI-IqLlHLqfD9Xh2kDVW24XnVO6mdaw5r3Fg%26oe%3D6B03BDB8&h=AUCIDLSV0l9TZXXD0O00VLCouCm0oboPETP2QS5ox-P-IZjTwKiQZoSE-pjhEgHtYCiX8t5MOjRzbUSTMcCrGw10OFmrqWRa2Mxt7wS5KN5CHMrqVf45kJpS1dMTFuIZi-ldtWoWQHuY1Q) | [Taxas e níveis de volume em CLP](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F830272133_1569591571040099_5849596946570095457_n.pdf%3F_nc_cat%3D108%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DYo_Wj3b_l50Q7kNvwH2CVbh%26_nc_oc%3DAdqbPb3_EwsxmPmWb4fBhi4yBY_boYXfw0yGWWghUnpjluhmgRZNv0usJL_iJgNnRJ0%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3D1460F9U3sx1_H4-kLOp8JQ%26_nc_ss%3D7b289%26oh%3D00_AQSkSrAa-a6tRwQpzq_0KrU0q-lRNI5KDkNwfH5SXHXUAw%26oe%3D6B03BA02&h=AUCIDLSV0l9TZXXD0O00VLCouCm0oboPETP2QS5ox-P-IZjTwKiQZoSE-pjhEgHtYCiX8t5MOjRzbUSTMcCrGw10OFmrqWRa2Mxt7wS5KN5CHMrqVf45kJpS1dMTFuIZi-ldtWoWQHuY1Q) |
| COP | 1º de abril de 2026 | [Taxas da lista em COP](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F829332287_1125232363219907_4843152321873857108_n.csv%3F_nc_cat%3D102%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DwrJX69yiUz0Q7kNvwEmokiF%26_nc_oc%3DAdoUUm-B_unlb8QrkprrFZPlt6kx1PLPhjLLM2It0Y6iBG3Z5fj10Va8IjPg91pOVow%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3D1460F9U3sx1_H4-kLOp8JQ%26_nc_ss%3D7b289%26oh%3D00_AQSkUp0tGMZwfDbnf0tk1BreEjXMJRYs-tFr7dh-TT8VdQ%26oe%3D6B03C321&h=AUCIDLSV0l9TZXXD0O00VLCouCm0oboPETP2QS5ox-P-IZjTwKiQZoSE-pjhEgHtYCiX8t5MOjRzbUSTMcCrGw10OFmrqWRa2Mxt7wS5KN5CHMrqVf45kJpS1dMTFuIZi-ldtWoWQHuY1Q) | [Níveis de volume em COP](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax7-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F829868149_1127672356467742_6035968734792085419_n.csv%3F_nc_cat%3D106%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DIrz2uj7JcBoQ7kNvwH6OePS%26_nc_oc%3DAdpll3NPJa5CSH27Hz0MLvDNgZYNnSCq1qkGQnzpsCp6UXXykoe6vpeaXDBF_YeVMKY%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax7-1.xx%26_nc_gid%3D1460F9U3sx1_H4-kLOp8JQ%26_nc_ss%3D7b289%26oh%3D00_AQRsR8iPTrrbUXfN3bvfB11MiVC75qYxZMJ-sQbrySdsng%26oe%3D6B03CEA5&h=AUCIDLSV0l9TZXXD0O00VLCouCm0oboPETP2QS5ox-P-IZjTwKiQZoSE-pjhEgHtYCiX8t5MOjRzbUSTMcCrGw10OFmrqWRa2Mxt7wS5KN5CHMrqVf45kJpS1dMTFuIZi-ldtWoWQHuY1Q) | [Taxas e níveis de volume em COP](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F830068295_2141009673116766_8956279878477999705_n.pdf%3F_nc_cat%3D103%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3Dk4epFo7W2vkQ7kNvwETCGlJ%26_nc_oc%3DAdrXUeIf4pOiXHzzlkmmGyzdQn2ujALsnE72XwFKLdwmuAPS6LSVVAWgJ4V6AlwNIQs%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3D1460F9U3sx1_H4-kLOp8JQ%26_nc_ss%3D7b289%26oh%3D00_AQRWdQU6eqjoAoWMC7qKL3tWHZPJxKEe8bPwBVDt9AQW_w%26oe%3D6B03C31A&h=AUCIDLSV0l9TZXXD0O00VLCouCm0oboPETP2QS5ox-P-IZjTwKiQZoSE-pjhEgHtYCiX8t5MOjRzbUSTMcCrGw10OFmrqWRa2Mxt7wS5KN5CHMrqVf45kJpS1dMTFuIZi-ldtWoWQHuY1Q) |
| EUR | Já disponível | [Taxas da lista em EUR](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax7-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F829226214_4450806648474572_6038241657831048401_n.csv%3F_nc_cat%3D108%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DUk9OtZXO5EMQ7kNvwGZfq_j%26_nc_oc%3DAdrGbAUGiZaAkQwtqz1gKcMprPmxiMHU5wOJPBcG5Pzme3Mddx8bbydvp-xlN72R4L8%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax7-1.xx%26_nc_gid%3D1460F9U3sx1_H4-kLOp8JQ%26_nc_ss%3D7b289%26oh%3D00_AQShQkHv_OYf7Z6VYEF_a3ts1MoNphAvedr4m8Z3_4lCCA%26oe%3D6B03E193&h=AUCIDLSV0l9TZXXD0O00VLCouCm0oboPETP2QS5ox-P-IZjTwKiQZoSE-pjhEgHtYCiX8t5MOjRzbUSTMcCrGw10OFmrqWRa2Mxt7wS5KN5CHMrqVf45kJpS1dMTFuIZi-ldtWoWQHuY1Q) | [Níveis de volume em EUR](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-2.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F829726000_1675503303940933_3335297419383211155_n.csv%3F_nc_cat%3D100%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DYR5jpZ6ywb0Q7kNvwHmU5Vg%26_nc_oc%3DAdoxGAtRPPtNonZu74F1w6B2Kp47kRfEDyME_6O5wI7R443B_6d4-l0Hteji3HpC11I%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-2.xx%26_nc_gid%3D1460F9U3sx1_H4-kLOp8JQ%26_nc_ss%3D7b289%26oh%3D00_AQQKFYhhrOVxYiSOzwfxVU8h-67H93nveVFT9DYNxOlBVg%26oe%3D6B03B549&h=AUCIDLSV0l9TZXXD0O00VLCouCm0oboPETP2QS5ox-P-IZjTwKiQZoSE-pjhEgHtYCiX8t5MOjRzbUSTMcCrGw10OFmrqWRa2Mxt7wS5KN5CHMrqVf45kJpS1dMTFuIZi-ldtWoWQHuY1Q) | [Taxas e níveis de volume em EUR](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F831376814_28528769823455562_6254748753759899754_n.pdf%3F_nc_cat%3D109%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DaVK6qr4JM2UQ7kNvwE0-JSq%26_nc_oc%3DAdow0065D3ugnAnrpdi-zuKZrz9QBjDUreQunD2pz-CM86HA_s_TT3l5mJytbDGCjbg%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3D1460F9U3sx1_H4-kLOp8JQ%26_nc_ss%3D7b289%26oh%3D00_AQQCzZAz0ZpXpnAdYT9Cw5Ptnd_p3DVF0wscRm6nl92D2g%26oe%3D6B03B98A&h=AUCIDLSV0l9TZXXD0O00VLCouCm0oboPETP2QS5ox-P-IZjTwKiQZoSE-pjhEgHtYCiX8t5MOjRzbUSTMcCrGw10OFmrqWRa2Mxt7wS5KN5CHMrqVf45kJpS1dMTFuIZi-ldtWoWQHuY1Q) |
| GBP | Já disponível | [Taxas de lista em GBP](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F829647835_1516228170522486_6413456748670319811_n.csv%3F_nc_cat%3D105%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DDRrGewC7WpUQ7kNvwHLt7la%26_nc_oc%3DAdqtjXhN_gwyTXQKVCLrPuNCbJ4PwpEXOrDceg0PD8ikGSxPg7xZz4kxzC1ukrlB8gM%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3D1460F9U3sx1_H4-kLOp8JQ%26_nc_ss%3D7b289%26oh%3D00_AQSFXGSOPrVsRL-CpXlqJ4Uf_e6NnttSVkwPF0-BmW6EDA%26oe%3D6B03D6B1&h=AUCIDLSV0l9TZXXD0O00VLCouCm0oboPETP2QS5ox-P-IZjTwKiQZoSE-pjhEgHtYCiX8t5MOjRzbUSTMcCrGw10OFmrqWRa2Mxt7wS5KN5CHMrqVf45kJpS1dMTFuIZi-ldtWoWQHuY1Q) | [Níveis de volume em GBP](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F829836927_2651395451986632_8887149557831194226_n.csv%3F_nc_cat%3D100%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3D4YUIhBxYg-AQ7kNvwHlqgJ8%26_nc_oc%3DAdowrKxSww4PaYKRbudmk86jXSjcMZ4ek7HUMiPq2JX8gq0-yxZBjEKfkVYp56SgxcE%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3D1460F9U3sx1_H4-kLOp8JQ%26_nc_ss%3D7b289%26oh%3D00_AQQTo8Y85wkdI0gMmE_s_ZQ58oukdsFFI0AaEW8ZFWBUeg%26oe%3D6B03CE49&h=AUCIDLSV0l9TZXXD0O00VLCouCm0oboPETP2QS5ox-P-IZjTwKiQZoSE-pjhEgHtYCiX8t5MOjRzbUSTMcCrGw10OFmrqWRa2Mxt7wS5KN5CHMrqVf45kJpS1dMTFuIZi-ldtWoWQHuY1Q) | [Taxas e níveis de volume em GBP](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-2.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F831208731_1702138875253343_7919864343817330378_n.pdf%3F_nc_cat%3D104%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DTTazJhJPFkQQ7kNvwGCCth1%26_nc_oc%3DAdqmSlsfHtBRyw9sRbfeBPW3POCB73r8-mEr_8OmBaHSQ_azOZQt8r5BbzAixu--780%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-2.xx%26_nc_gid%3D1460F9U3sx1_H4-kLOp8JQ%26_nc_ss%3D7b289%26oh%3D00_AQRXUASdkrD99yqkAPG4JomW1M1fX16WSsjxChO5ky9d_w%26oe%3D6B03D44C&h=AUCIDLSV0l9TZXXD0O00VLCouCm0oboPETP2QS5ox-P-IZjTwKiQZoSE-pjhEgHtYCiX8t5MOjRzbUSTMcCrGw10OFmrqWRa2Mxt7wS5KN5CHMrqVf45kJpS1dMTFuIZi-ldtWoWQHuY1Q) |
| IDR | Já disponível | [Taxas da lista em IDR](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-2.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F829332314_1480654523937471_8585335429658168484_n.csv%3F_nc_cat%3D107%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DJHnnYL64J84Q7kNvwFlCbJf%26_nc_oc%3DAdraBHkSzZ3YarjV9sfn7ylPfuU-doZwS_sVH6MPU0SZwD2fU9a6yIhrMyOzHwYbrdE%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-2.xx%26_nc_gid%3D1460F9U3sx1_H4-kLOp8JQ%26_nc_ss%3D7b289%26oh%3D00_AQRm23sSbe8_9bhq3lk-gKMxWzqry7bBV2_Nt8LmiRmKuw%26oe%3D6B03CFDE&h=AUCIDLSV0l9TZXXD0O00VLCouCm0oboPETP2QS5ox-P-IZjTwKiQZoSE-pjhEgHtYCiX8t5MOjRzbUSTMcCrGw10OFmrqWRa2Mxt7wS5KN5CHMrqVf45kJpS1dMTFuIZi-ldtWoWQHuY1Q) | [Níveis de volume em IDR](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-2.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F833198634_1822773442048161_6238224828055212818_n.csv%3F_nc_cat%3D105%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DF8zD12oyWyYQ7kNvwE0POMQ%26_nc_oc%3DAdr5Vj5ldbgEHHI_q79oafY5mkVMgcOaJ_iqFCor52F3qTB1hkgotr_q_8oTDcr7pLQ%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-2.xx%26_nc_gid%3D1460F9U3sx1_H4-kLOp8JQ%26_nc_ss%3D7b289%26oh%3D00_AQRv801l6fqoDLddlq2HEoTtGvMDIktjZmczLWpfWdTgxA%26oe%3D6B03D8AB&h=AUCIDLSV0l9TZXXD0O00VLCouCm0oboPETP2QS5ox-P-IZjTwKiQZoSE-pjhEgHtYCiX8t5MOjRzbUSTMcCrGw10OFmrqWRa2Mxt7wS5KN5CHMrqVf45kJpS1dMTFuIZi-ldtWoWQHuY1Q) | [Taxas e níveis de volume em IDR](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F829433127_1638274981279467_5226767467328989996_n.pdf%3F_nc_cat%3D104%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DtREe7MNMzLwQ7kNvwEZVDjK%26_nc_oc%3DAdomVWN2OYtiWIXwuAnPT3O77tVKaLTJKI_GAmKo5jgoenbTS18TrjRkCfxH_K3UQ_E%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3D1460F9U3sx1_H4-kLOp8JQ%26_nc_ss%3D7b289%26oh%3D00_AQQyFnzAdaovEhugSp_412VsQ-0zXadrWCT-KeZJe7ebMQ%26oe%3D6B03B739&h=AUCIDLSV0l9TZXXD0O00VLCouCm0oboPETP2QS5ox-P-IZjTwKiQZoSE-pjhEgHtYCiX8t5MOjRzbUSTMcCrGw10OFmrqWRa2Mxt7wS5KN5CHMrqVf45kJpS1dMTFuIZi-ldtWoWQHuY1Q) |
| INR | Já disponível | [Taxas da lista em INR](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F830985615_1819783359150737_3237041219299440415_n.csv%3F_nc_cat%3D110%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DvQXr9uwj4r4Q7kNvwFuP73f%26_nc_oc%3DAdocDmhCLdkyXnBGMAnzJU83Jf8daXodRTgCUj_gt-iDguGdYqDWg083EtWdnGQDC-o%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3D1460F9U3sx1_H4-kLOp8JQ%26_nc_ss%3D7b289%26oh%3D00_AQRq0_f9NoWXZS6DtU8k17id0s0WXZ-9iw70XmJL-m7i7w%26oe%3D6B03E900&h=AUCIDLSV0l9TZXXD0O00VLCouCm0oboPETP2QS5ox-P-IZjTwKiQZoSE-pjhEgHtYCiX8t5MOjRzbUSTMcCrGw10OFmrqWRa2Mxt7wS5KN5CHMrqVf45kJpS1dMTFuIZi-ldtWoWQHuY1Q) | [Níveis de volume em INR](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-2.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F828939221_1081733358177980_6811734651913870898_n.csv%3F_nc_cat%3D104%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DwobaCgtIBUEQ7kNvwHfGpmg%26_nc_oc%3DAdov962y8_3xHqeowOl3U9U0f6VhJ_i0_CwWUo2R_7CmFJqrMuYJf26VcALnKfZNDo4%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-2.xx%26_nc_gid%3D1460F9U3sx1_H4-kLOp8JQ%26_nc_ss%3D7b289%26oh%3D00_AQQNquBEiqfavq6mQM2so4F8rOF5kq2dRRCrvstHlzCLjg%26oe%3D6B03D428&h=AUCIDLSV0l9TZXXD0O00VLCouCm0oboPETP2QS5ox-P-IZjTwKiQZoSE-pjhEgHtYCiX8t5MOjRzbUSTMcCrGw10OFmrqWRa2Mxt7wS5KN5CHMrqVf45kJpS1dMTFuIZi-ldtWoWQHuY1Q) | [Taxas e níveis de volume em INR](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F830160569_4364654643849500_5602395147012590112_n.pdf%3F_nc_cat%3D100%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DXUn1LK4bnqcQ7kNvwHlq9wa%26_nc_oc%3DAdqlUyYWBEm1NfitQZTUaAJQGtDHb0gAMzL8YnX_CrtbbuZi4bWdcp9ThgYg8_ybkC0%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3D1460F9U3sx1_H4-kLOp8JQ%26_nc_ss%3D7b289%26oh%3D00_AQQYT4kGC-hyX3IiccauMq7wqZ4vVtJ0Iov3xX87UxwsjA%26oe%3D6B03DE7C&h=AUCIDLSV0l9TZXXD0O00VLCouCm0oboPETP2QS5ox-P-IZjTwKiQZoSE-pjhEgHtYCiX8t5MOjRzbUSTMcCrGw10OFmrqWRa2Mxt7wS5KN5CHMrqVf45kJpS1dMTFuIZi-ldtWoWQHuY1Q) |
| MXN | 1º de janeiro de 2026 | [Taxas da lista em MXN](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax7-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F830967389_4540205186195913_4590434858195177253_n.csv%3F_nc_cat%3D111%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3Dbp2zN4wdpnIQ7kNvwFKp0vY%26_nc_oc%3DAdqPfT78H9IFljpy7eunD4Ui7d8L8tTZvjicYgt5SWbSYOXSmMf15oQd0L4Gl1K54Tg%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax7-1.xx%26_nc_gid%3D1460F9U3sx1_H4-kLOp8JQ%26_nc_ss%3D7b289%26oh%3D00_AQQN4zTiEr0kW2WHtSfym-YKQ2xzhqf3xUdwC_1w9BOecw%26oe%3D6B03D803&h=AUCIDLSV0l9TZXXD0O00VLCouCm0oboPETP2QS5ox-P-IZjTwKiQZoSE-pjhEgHtYCiX8t5MOjRzbUSTMcCrGw10OFmrqWRa2Mxt7wS5KN5CHMrqVf45kJpS1dMTFuIZi-ldtWoWQHuY1Q) | [Níveis de volume em MXN](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F830612861_1083956194236636_9141273041878337366_n.csv%3F_nc_cat%3D106%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DWHyGpJhsNnsQ7kNvwHlE39t%26_nc_oc%3DAdqRK6gziayBzcJQzAuovf_aGXGAQo54lez-D5bsjt3eEESrfF2FeGWeBsyEBLMLO3g%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3D1460F9U3sx1_H4-kLOp8JQ%26_nc_ss%3D7b289%26oh%3D00_AQSgekVjU64bLz2U5KqRNqB4bpsd2D9z5lsYeHuKZ2Ut5Q%26oe%3D6B03B4F9&h=AUCIDLSV0l9TZXXD0O00VLCouCm0oboPETP2QS5ox-P-IZjTwKiQZoSE-pjhEgHtYCiX8t5MOjRzbUSTMcCrGw10OFmrqWRa2Mxt7wS5KN5CHMrqVf45kJpS1dMTFuIZi-ldtWoWQHuY1Q) | [Taxas e níveis de volume em MXN](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F832818264_1081835024637449_8937940046145017581_n.pdf%3F_nc_cat%3D111%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DWNTMcoye5akQ7kNvwFAyXwL%26_nc_oc%3DAdrWRdtxkU6X2EK3878fYXz_typg1CSijY4FtdqUrE__2h7jZyDRgtNguOFNFlQHCFg%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3D1460F9U3sx1_H4-kLOp8JQ%26_nc_ss%3D7b289%26oh%3D00_AQQGTcu3AEgnlfI-3lHJTA08FMEn1ozLfq40C6TH_uxeOA%26oe%3D6B03BC49&h=AUCIDLSV0l9TZXXD0O00VLCouCm0oboPETP2QS5ox-P-IZjTwKiQZoSE-pjhEgHtYCiX8t5MOjRzbUSTMcCrGw10OFmrqWRa2Mxt7wS5KN5CHMrqVf45kJpS1dMTFuIZi-ldtWoWQHuY1Q) |
| MYR | 1º de abril de 2026 | [Taxas da lista em MYR](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F829459472_4312562915554138_5347302863598306308_n.csv%3F_nc_cat%3D106%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DQIV9mmNe19oQ7kNvwFS2686%26_nc_oc%3DAdqygQkaR8Cby11CT8l1jEcjxQPk01M8f74GzCBsOclf6WigYfoaJvaWa1JN5Ra7CP8%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3D1460F9U3sx1_H4-kLOp8JQ%26_nc_ss%3D7b289%26oh%3D00_AQSTdzSRvtwy5An7ay3GNeQhkcugCkvEZbFy-rjcLij1Gw%26oe%3D6B03DA35&h=AUCIDLSV0l9TZXXD0O00VLCouCm0oboPETP2QS5ox-P-IZjTwKiQZoSE-pjhEgHtYCiX8t5MOjRzbUSTMcCrGw10OFmrqWRa2Mxt7wS5KN5CHMrqVf45kJpS1dMTFuIZi-ldtWoWQHuY1Q) | [Níveis de volume em MYR](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax7-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F829340310_1088117980276431_2241806724073920111_n.csv%3F_nc_cat%3D102%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3Duu1ciEkWNbAQ7kNvwGP1Xh9%26_nc_oc%3DAdolRojUG6QrrzjHoW9D_zxnDy5NlJStqWZ1X4eeXPtFfaqKJTVHUn3rjQnCnfz5QOE%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax7-1.xx%26_nc_gid%3D1460F9U3sx1_H4-kLOp8JQ%26_nc_ss%3D7b289%26oh%3D00_AQRLw1Mtvpmxb8W9D4gmnN_bdAs2d8sOgC1pzpKaoiPhrg%26oe%3D6B03EB46&h=AUCIDLSV0l9TZXXD0O00VLCouCm0oboPETP2QS5ox-P-IZjTwKiQZoSE-pjhEgHtYCiX8t5MOjRzbUSTMcCrGw10OFmrqWRa2Mxt7wS5KN5CHMrqVf45kJpS1dMTFuIZi-ldtWoWQHuY1Q) | [Taxas e níveis de volume em MYR](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F830695435_2936733966659954_20913827016043950_n.pdf%3F_nc_cat%3D109%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3D2Ur46qQwBQkQ7kNvwGmEqj3%26_nc_oc%3DAdpYfBQMG1vqOW_C9z_S6KhLvOdIFNP5Vwn0iOS4JbTltBS_4avKWUv1IcketBvvEr0%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3D1460F9U3sx1_H4-kLOp8JQ%26_nc_ss%3D7b289%26oh%3D00_AQR3ybXF1a3-wN0n35SY_JnzTn_iowvl6-3brNqRnpv5AQ%26oe%3D6B03C521&h=AUCIDLSV0l9TZXXD0O00VLCouCm0oboPETP2QS5ox-P-IZjTwKiQZoSE-pjhEgHtYCiX8t5MOjRzbUSTMcCrGw10OFmrqWRa2Mxt7wS5KN5CHMrqVf45kJpS1dMTFuIZi-ldtWoWQHuY1Q) |
| PEN | 1º de abril de 2026 | [Taxas da lista em PEN](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F831118726_1563455772189292_3875474049549378352_n.csv%3F_nc_cat%3D100%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DYWzQhyNpW0kQ7kNvwELNTwe%26_nc_oc%3DAdp9w-28ufhsfcrVRH3NEIFZALryY6KPcUBO1yxe5eyCcPtHv1GHb8nYR1oWZDaoJWk%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3D1460F9U3sx1_H4-kLOp8JQ%26_nc_ss%3D7b289%26oh%3D00_AQSO1AIwA2axYOLKznCAGmoVDDoaLpgh5bhUwhmLJ7iWQQ%26oe%3D6B03C1A3&h=AUCIDLSV0l9TZXXD0O00VLCouCm0oboPETP2QS5ox-P-IZjTwKiQZoSE-pjhEgHtYCiX8t5MOjRzbUSTMcCrGw10OFmrqWRa2Mxt7wS5KN5CHMrqVf45kJpS1dMTFuIZi-ldtWoWQHuY1Q) | [Níveis de volume em PEN](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax7-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F830160569_1639433087814083_8972753349680790804_n.csv%3F_nc_cat%3D105%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DoYlwA4XvbeUQ7kNvwFbw3HE%26_nc_oc%3DAdqUgPtZaftfZFEJSnzYyCEkGwN6v-Ofi4tK-SdY20TfWvZbOQieHvi26wGCuiD7P-0%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax7-1.xx%26_nc_gid%3D1460F9U3sx1_H4-kLOp8JQ%26_nc_ss%3D7b289%26oh%3D00_AQRysPFYFuC7jAalUsGaY8gXoMkH6Pe6m_CJOxgiK0duFQ%26oe%3D6B03BE43&h=AUCIDLSV0l9TZXXD0O00VLCouCm0oboPETP2QS5ox-P-IZjTwKiQZoSE-pjhEgHtYCiX8t5MOjRzbUSTMcCrGw10OFmrqWRa2Mxt7wS5KN5CHMrqVf45kJpS1dMTFuIZi-ldtWoWQHuY1Q) | [Taxas e níveis de volume em PEN](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F829672204_1002965762820395_8354597356625525706_n.pdf%3F_nc_cat%3D106%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3D0csgat3k_dAQ7kNvwEER_oC%26_nc_oc%3DAdpv0CN9f1CXxc_jXnAXae8UWO4eqM_Hm93GVjUu9ibzIk6tMz1hUzn7ZrHFKmeWgUo%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3D1460F9U3sx1_H4-kLOp8JQ%26_nc_ss%3D7b289%26oh%3D00_AQRyMSJf17BW0mjYPcr9Y0CbQclqd1L1KGFFGCqPilyL-A%26oe%3D6B03BFB2&h=AUCIDLSV0l9TZXXD0O00VLCouCm0oboPETP2QS5ox-P-IZjTwKiQZoSE-pjhEgHtYCiX8t5MOjRzbUSTMcCrGw10OFmrqWRa2Mxt7wS5KN5CHMrqVf45kJpS1dMTFuIZi-ldtWoWQHuY1Q) |
| SAR | 1º de abril de 2026 | [Taxas da lista em SAR](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F828598234_840337999135829_8964643964056011274_n.csv%3F_nc_cat%3D102%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3D9hzcDde7jQUQ7kNvwGlp9LM%26_nc_oc%3DAdovzLLEHec_VT5D4leq_AjvIVvCm-skPvD4FXPJgf4U33N98FdZBIa_wxTKjezyVdA%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3D1460F9U3sx1_H4-kLOp8JQ%26_nc_ss%3D7b289%26oh%3D00_AQSDimWUszarSMwx9Lyp2Qa89eoXsPzWylZ4ZYqieeWs6A%26oe%3D6B03E3BA&h=AUCIDLSV0l9TZXXD0O00VLCouCm0oboPETP2QS5ox-P-IZjTwKiQZoSE-pjhEgHtYCiX8t5MOjRzbUSTMcCrGw10OFmrqWRa2Mxt7wS5KN5CHMrqVf45kJpS1dMTFuIZi-ldtWoWQHuY1Q) | [Níveis de volume em SAR](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F829658471_1101547609037868_7830325607858264015_n.csv%3F_nc_cat%3D108%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DxuwZAoWTIGAQ7kNvwHHdSGj%26_nc_oc%3DAdqOQm18593a_9O-ScOpe2LwGtSkVxAkqs4gkaPrPWR-18GDXil8cXjSaDZ58Um4XLo%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3D1460F9U3sx1_H4-kLOp8JQ%26_nc_ss%3D7b289%26oh%3D00_AQSanCdEATQASPz5PEZM_JRlFVGm2-_7rj0iZPKTzzS9Zg%26oe%3D6B03E385&h=AUCIDLSV0l9TZXXD0O00VLCouCm0oboPETP2QS5ox-P-IZjTwKiQZoSE-pjhEgHtYCiX8t5MOjRzbUSTMcCrGw10OFmrqWRa2Mxt7wS5KN5CHMrqVf45kJpS1dMTFuIZi-ldtWoWQHuY1Q) | [Taxas e níveis de volume em SAR](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-2.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F828895980_2323618741809185_6433162604758980479_n.pdf%3F_nc_cat%3D110%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3D9zo5NdQlJ_IQ7kNvwHxwImQ%26_nc_oc%3DAdrB6f8Fg9UjAg-DV1IgwdfG3bGoKzKd3VGO5aLc3nu3BSXDo3q42Gdoox0mm-dw48c%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-2.xx%26_nc_gid%3D1460F9U3sx1_H4-kLOp8JQ%26_nc_ss%3D7b289%26oh%3D00_AQRVHZ5tWEH4akmGnOrNlr35N3Yud-LejoTkRK2Nx6_jVg%26oe%3D6B03D08B&h=AUCIDLSV0l9TZXXD0O00VLCouCm0oboPETP2QS5ox-P-IZjTwKiQZoSE-pjhEgHtYCiX8t5MOjRzbUSTMcCrGw10OFmrqWRa2Mxt7wS5KN5CHMrqVf45kJpS1dMTFuIZi-ldtWoWQHuY1Q) |
| SGD | 1º de abril de 2026 | [Taxas da lista em SGD](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-2.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F828895985_4476907829250752_8363911455886907179_n.csv%3F_nc_cat%3D109%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3D3eHyFAIB-c8Q7kNvwGn_BNd%26_nc_oc%3DAdqUmXSY1JnJtOkzxhZ8rw6OgcmsKpRMTn5wzXxEwVtLFEeJYxYDjHpeNdBwmqNZrkw%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-2.xx%26_nc_gid%3D1460F9U3sx1_H4-kLOp8JQ%26_nc_ss%3D7b289%26oh%3D00_AQSNa3D-3dkVxc8PNDCsdtGaVyCwo6lYQHXF89X9eGChWw%26oe%3D6B03EA6A&h=AUCIDLSV0l9TZXXD0O00VLCouCm0oboPETP2QS5ox-P-IZjTwKiQZoSE-pjhEgHtYCiX8t5MOjRzbUSTMcCrGw10OFmrqWRa2Mxt7wS5KN5CHMrqVf45kJpS1dMTFuIZi-ldtWoWQHuY1Q) | [Níveis de volume em SGD](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-2.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F829973266_3144291539235468_700898932936568124_n.csv%3F_nc_cat%3D107%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DpGU7paL38JgQ7kNvwFS-PA3%26_nc_oc%3DAdpYmp_fUXaJEXvgugiVjkPiL-uIxXvFQ7sefXasz9IYdXI4mI29kUaXeZbafedI7Rg%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-2.xx%26_nc_gid%3D1460F9U3sx1_H4-kLOp8JQ%26_nc_ss%3D7b289%26oh%3D00_AQTQykNk2uk-5NyAmaDVn9z966zrdl1VF7W7Jw6GwATzYg%26oe%3D6B03D7EA&h=AUCIDLSV0l9TZXXD0O00VLCouCm0oboPETP2QS5ox-P-IZjTwKiQZoSE-pjhEgHtYCiX8t5MOjRzbUSTMcCrGw10OFmrqWRa2Mxt7wS5KN5CHMrqVf45kJpS1dMTFuIZi-ldtWoWQHuY1Q) | [Taxas e níveis de volume em SGD](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F829874382_1675077471012271_2126054047823455600_n.pdf%3F_nc_cat%3D101%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3Dq6yk7HJLaTUQ7kNvwG8bFti%26_nc_oc%3DAdo6-GvZjdNWgaYoHMKqT6niDv0f8kBQdFiON52cj-4tau25aSlyjyAGEd-wdpdflI4%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3D1460F9U3sx1_H4-kLOp8JQ%26_nc_ss%3D7b289%26oh%3D00_AQQeWmYE3gT0-kyDZCoNU14Fc4wz988_cacSnElXgsQ2sA%26oe%3D6B03C1C8&h=AUCIDLSV0l9TZXXD0O00VLCouCm0oboPETP2QS5ox-P-IZjTwKiQZoSE-pjhEgHtYCiX8t5MOjRzbUSTMcCrGw10OFmrqWRa2Mxt7wS5KN5CHMrqVf45kJpS1dMTFuIZi-ldtWoWQHuY1Q) |

### Moedas

A partir de 1º de julho de 2026: a Meta tem 16 moedas habilitadas na Plataforma do WhatsApp Business, após ter introduzido mais 10 moedas em 2026, conforme descrito na tabela acima. A seleção de moeda faz parte do processo de criação da conta de mensagens. Depois de selecionada, uma moeda não pode ser alterada. As empresas podem usar nossas [APIs de Migração de Moeda](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/change-billing-currency) para escolher outra moeda com mais facilidade.

### Comparação entre o Meta Business Agent e as mensagens de serviço

Veja a seguir uma comparação lado a lado do custo esperado para enviar 10 mil mensagens com tecnologia de IA em resposta a usuários no Brasil por meio de modelos de IA de alta complexidade em relação ao Meta Business Agent. As estimativas para soluções de IA de terceiros são baseadas em informações e referências disponíveis publicamente.

| Categoria da mensagem | Serviço | Meta Business Agent |
| --- | --- | --- |
| **Desempenho do agente de IA** | Maior complexidade | Maior complexidade |
| **Custo do agente de IA** | **~9 ¢** por mensagem<br>(estimativa de custo de terceiros) | **~4-5 ¢** por mensagem<br>US$ 2,00/1 milhão de tokens<br>x ~25 mil tokens<br>(estimativa) |
| **Entrega de mensagens** 1 | **US$ 0,68** por mensagem1 |
| **Total** | **~9 a 10 ¢** por mensagem | **~4-5 ¢** por mensagem |
| **Total para 10 mil mensagens** | **~ $968** | **~ $400 - $500** |
| 1 Com base na [taxa atual](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/?locale=pt_BR#rate-cards-and-volume-tiers) da Meta para mensagens de utilidade e autenticação para usuários no Brasil. |

Além disso, o preço por mensagem do Meta Business Agent pode variar de acordo com a complexidade, em conformidade com as normas do setor. A tabela a seguir mostra exemplos de interações com tecnologia do Meta Business Agent e os respectivos custos estimados.

|     |     |     |     |     |
| --- | --- | --- | --- | --- |
| **Tipo de interação** | **Exemplo de mensagem do usuário** | **\# mensagens para o usuário na interação** | **Tokens consumidos** | **Est. Custo do Meta Business Agent** |
| _Consulta simples_ | "A que horas vocês abrem?" | 4 | ~80 mil → ~20 mil/mensagem | ~ 16-20 ¢ |
| _Interação complexa_ | "Não consigo passar da etapa 3 desta montagem. Você pode me ajudar?" | 10 | ~250 mil → ~25 mil/mensagem | ~ 40 - 50 ¢ |

## Quando a Meta pode atualizar os preços

### Calendário de preços

A partir de setembro de 2025, a Meta publicará um calendário de preços para fornecer orientações claras e futuras e permitir que as empresas se planejem e se preparem melhor para atualizações de preços:

- A Meta atualizará os preços apenas no 1º dia de cada trimestre, ou seja, até quatro vezes por ano: 1º de janeiro, 1º de abril, 1º de julho e/ou 1º de outubro.
- A Meta fornecerá um aviso prévio mais adequado ao esforço necessário para implementar diferentes tipos de atualizações de preços, conforme descrito abaixo:

|     |     |     |
| --- | --- | --- |
| **Tipo de atualização de preços** | **Exemplos** | **Aviso prévio mínimo** |
| **Atualização da tabela de tarifas** | Atualização da taxa para determinada categoria ou mercado<br>Atualização dos níveis de volume para determinado mercado ou categoria (apenas utilidade e autenticação)<br>Migrar um mercado de uma [região de preços](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/?locale=pt_BR#pricing-regions-on-the-rate-card-country-calling-codes) (por exemplo, "Outro") para outra OU torná-lo independente na tabela de tarifas | 1 mês |
| **Complemento do modelo de precificação** | 1º de julho de 2025: lançamento dos novos [limites de volume](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/?locale=pt_BR#volume-tiers-for-utility-and-authentication-messages) para mensagens de utilidade e autenticação | 3 meses |
| **Alteração no modelo de precificação** | 1º de julho de 2025: atualização do nosso modelo de precificação, de cobrança por conversa para cobrança por mensagem | 6 meses |

## Quando a Meta _não_ cobra

Há dois casos em que a Meta _não_ cobra por uma mensagem que a empresa envia a um usuário do WhatsApp:

- _Na_ [janela de ponto de entrada gratuito](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/?locale=pt_BR#free-entry-point-window-fep) – Nessa janela, a Meta _não_ cobra por mensagens de marketing, utilidade, autenticação ou serviço. As mensagens do Meta Business Agent continuam sendo cobradas.
- _Nas_ [primeiras 1.000 mensagens de serviço de cada mês](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/?locale=pt_BR#free-tier-of-monthly-service-messages) – Para cada número de telefone comercial, a Meta fornece 1.000 mensagens de serviço gratuitas por mês. Esse limite não acumula dados não utilizados, sendo redefinido a cada mês. Portanto, a Meta só cobra a partir da 1.001ª mensagem de serviço para cada número de telefone comercial.

Além disso, como observado acima, a Meta não cobra pelas mensagens de um usuário do WhatsApp para uma empresa.

## Como a Meta fornece valor por meio da definição de preços

### Janela com ponto de entrada gratuito (FEP, pelas iniciais em inglês)

Se um usuário do WhatsApp enviar uma mensagem para você por meio de um anúncio de clique para o WhatsApp (CTWA, pelas iniciais em inglês) usando um dispositivo com nosso app Android ou iOS (apps para desktop e web não são compatíveis):

1. Uma [janela de atendimento ao cliente](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/send-messages#customer-service-windows) será aberta.
2. Se você responder à mensagem do cliente dentro da [janela de atendimento](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/?locale=pt_BR#customer-service-window-csw) com uma mensagem de marketing, utilidade, autenticação ou serviço:

   - Essa mensagem _não_ é cobrada e abre uma janela de ponto de entrada gratuito ("FEP") a partir do momento em que você respondeu.
   - O período pode ficar aberto por até 7 dias.
   - Enquanto estiver aberta, a Meta _não_ cobrará por mensagens de marketing, utilidade, autenticação ou serviço. A Meta continuará cobrando pelas mensagens do Meta Business Agent na janela FEP.

No exemplo abaixo, todas as mensagens da empresa para o usuário são _não_ cobradas porque abriram ou estavam na janela FEP.

|     |     |     |     |     |
| --- | --- | --- | --- | --- |
| **Conteúdo da mensagem** | **Remetente** | **Tipo de mensagem** | **Categoria da mensagem** | **Cobranças incorridas** |
| Mensagens de usuários de um anúncio CTWA:<br>“Você tem isso em branco?” | Usuário | – | – | – |
| [Mensagem de carrossel de mídia interativa](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/interactive-media-carousel-messages/) para mostrar as cores disponíveis do produto | Empresas |  | Marketing | _Sem cobrança_<br>_Abre janela de FEP_ |
| "Vocês têm isso no tamanho pequeno?" | Usuário | – | – | – |
| O representante do atendimento ao cliente responde à pergunta do usuário | Empresas | Sem modelo | Serviço | _Nenhuma cobrança_ na janela FEP aberta |
| Confirmação do pedido | Empresas |  | Utilidade | _Não há cobrança na janela FEP aberta_ |
|  |  |  | **Cobrança total** | **0 cobranças** |

#### Janelas de ponto de entrada gratuito com várias contas de mensagens

Assim como as janelas de atendimento ao cliente, uma janela de ponto de entrada gratuito é rastreada para o par de usuários comerciais e do WhatsApp, não para uma conta de mensagens individual. Quando várias contas de mensagens enviam usando o mesmo número de telefone comercial, elas compartilham a mesma janela de FEP:

- Qualquer conta de mensagens que envia usando esse número de telefone poderá enviar mensagens gratuitas enquanto a janela de FEP estiver aberta.
- A conta de mensagens que financiou o anúncio de clique para o WhatsApp não tem uso exclusivo da janela.
- Caso uma conta de mensagens diferente responda ao usuário do WhatsApp, e não aquela que financiou o anúncio, as mensagens ainda serão gratuitas enquanto a janela estiver aberta.

### Nível gratuito de mensagens de serviço mensais

Isso se aplica apenas a mensagens de serviço, a partir da meia-noite no fuso horário da conta de mensagens em 1º de outubro de 2026.

A Meta retomou a cobrança pelas mensagens de serviço, oferecendo a cada número de telefone comercial um nível gratuito de mil mensagens desse tipo por mês.

- Cada número de telefone comercial tem um nível gratuito de mil mensagens de serviço entregues por mês. A Meta cobra a partir da 1.001ª mensagem de serviço por mês, após o nível gratuito ser usado.
- As mensagens de serviço não utilizadas no nível gratuito não são transferidas para o mês seguinte. O limite de conversas gratuitas é restaurado a cada mês para todos os números de telefone comerciais. Por exemplo, 1.000 conversas em outubro sem acumulação; 1.000 para novembro sem acumulação). Essa redefinição acontece à meia-noite, de acordo com o fuso horário da conta de mensagens.
- Caso as empresas não tenham uma forma de pagamento para as contas de mensagens, a Meta enviará mensagens de serviço dentro do nível gratuito. No entanto, elas _não_ serão entregues depois que o nível gratuito for usado. Para garantir a continuidade das mensagens de serviço a partir de 1º de outubro de 2026, verifique se você tem uma forma de pagamento na [Central de Cobrança⁠](https://business.facebook.com/latest/billing_hub/).

Quando a Meta começar a cobrar (após a milésima mensagem de serviço no mês), o tipo de preço (`<PRICING_TYPE>`) no objeto de preço dos webhooks de status [de mensagens](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/messages/status) com categoria de preço (`<PRICING_CATEGORY>`) de serviço mudará de `free_customer_service` para `regular`, conforme descrito abaixo:

| Quais mensagens de serviço | Até 30 de setembro 30, 2026 | A partir de 1º de outubro de 2026 |
| --- | --- | --- |
| `type` | Carregado | `type` | Carregado |
| --- | --- | --- | --- |
| Mensagens de serviço no nível gratuito por número de telefone comercial | `free_customer_service` | **Não** | `free_customer_service` | **Não** |
| Mensagens de serviço após o uso do nível gratuito por número de telefone comercial | `free_customer_service` | **Não** | `regular` | **Sim** |

**Mensagem de serviço no nível mensal gratuito** – Para uma mensagem de serviço entregue enquanto o número de telefone comercial está no nível gratuito:

```
"pricing": {
  "billable": false,
  "pricing_model": "PMP",
  "type": "free_customer_service",
  "category": "service"
}
```

**Mensagem de serviço que é cobrada** – Para uma mensagem de serviço entregue _após_ o nível gratuito do número de telefone comercial ter sido usado:

```
"pricing": {
  "billable": true,
  "pricing_model": "PMP",
  "type": "regular",
  "category": "service"
}
```

### Níveis de volume para mensagens de autenticação e utilidade

Os níveis de volume se aplicam somente a mensagens de autenticação e utilidade.

As empresas podem obter taxas de autenticação e utilidade mais baixas com base no número de mensagens enviadas em um mês, por mercado e categoria.

#### Acúmulo de níveis

- As mensagens são agregadas no nível do portfólio empresarial, abrangendo todas as contas de mensagens pertencentes ao portfólio: para definir quais níveis podem ser aplicados em determinado mês para cada combinação de mercado e categoria, a Meta agrega mensagens são somadas entre todas as contas de mensagens do portfólio empresarial, conforme o par mercado-categoria (por exemplo, Brasil-autenticação, Brasil-utilidade, Índia-autenticação e assim por diante).
- Apenas as mensagens cobradas contam para a definição dos níveis. Por isso, as mensagens de autenticação ou utilidade enviadas na janela de ponto de entrada gratuito _não_ são contabilizadas no volume.
- Os níveis de volume serão determinados exclusivamente pela Meta: todos os dados de insights são aproximados devido a pequenas variações no processamento das informações. Não se deve depositar confiança excessiva nos dados de insights.

#### Como funcionam os níveis de volume

- Os níveis são específicos por mercado e categoria: os níveis de volume seguem nossas tabelas de tarifas e variam conforme o mercado (por exemplo, Brasil ou Outros países da América Latina) e a categoria (utilidade, autenticação).
- As taxas são específicas para cada nível: quando uma empresa envia mensagens suficientes em um determinado par mercado-categoria para atingir o próximo nível, ela ganha acesso à taxa do nível seguinte, aplicada às mensagens do nível em questão. Essa taxa se aplica a todas as contas de mensagens.
- Os níveis são redefinidos todo mês: no início de cada novo mês (meia-noite no fuso horário da conta de mensagens), a contagem de mensagens é zerada, e as empresas começam a acumular mensagens para aquele mês.

#### Exemplos de nível de volume

A tabela abaixo é apenas ilustrativa e destaca a dinâmica dos níveis de volume. Consulte nossas [tabelas de tarifas](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/?locale=pt_BR#rate-cards-and-volume-tiers) para conferir os valores cobrados.

|     |     |     |     |     |
| --- | --- | --- | --- | --- |
| **Índia x mensagens de autenticação** (mercado específico x categoria de mensagem) |
| **Mensagens por mês** | **O que a Meta cobra** (ilustrativo) | **Como funciona** |
| **De** | **Para** | **Taxa** | **vs. Taxa da lista** |
| 0 | A | Taxa da lista | 0% | As primeiras mensagens A são cobradas por taxa de lista |
| A + 1 | B | Taxa do nível 1 | – 5% | Apenas as mensagens de A+1 a B são cobradas pela taxa de nível 1. |
| B + 1 | C | Taxa do nível 2 | – 10% | Apenas as mensagens de B+1 a C são cobradas pela taxa de nível 2. |
| C + 1 | ∞ | Taxa do nível 3 | – 15% | Apenas as mensagens C+1 posteriores são cobradas pela taxa de nível 3. |

Veja abaixo vários exemplos para destacar como os níveis funcionam e o que será cobrado em determinado mês para uma combinação específica de mercado e categoria. Os exemplos referem-se à tabela ilustrativa exibida acima:

- _Exemplo 1 – uma empresa que envia um total de mensagens de autenticação B em um mês para a Índia será cobrada da seguinte forma:_
  - Taxa da lista para as primeiras mensagens A
  - Taxa do nível 1 para as mensagens de A+1 até B
  - Cálculo total para o mês = taxa por nível 𝗑 mensagens em cada nível
- _Exemplo 2 – uma empresa que começa a ser cobrada pelas nossas taxas internacionais de autenticação no 15º dia do mês:_
  - Dias 1 a 14 do mês: os níveis de volume são aplicados à taxa de autenticação.
  - Do dia 15 em diante do mês: os níveis de volume passam a ser aplicados à taxa internacional de autenticação, com as mensagens continuando a acumular no mesmo mês. Por exemplo, se uma empresa já tiver alcançado o nível 2, ela será cobrada pela taxa internacional de autenticação correspondente a esse nível.

- _Exemplo 3: uma empresa com 3 contas de mensagens que enviam mensagens de autenticação para a Índia. Para a conta de mensagens A, ainda é 31 de julho, de acordo com o fuso horário local. Nas contas de mensagens B e C, já é 1º de agosto, conforme o fuso horário local. No mês de julho, a empresa já está sendo cobrada pela taxa do nível 1._
  - O portfólio empresarial estará acumulando mensagens para os níveis tanto de julho (por meio da conta de mensagens A) quanto de agosto (por meio das contas de mensagens B e C) durante um determinado período.
  - A empresa poderá atingir o próximo nível em julho, por meio da conta de mensagens A. Se isso acontecer, as mensagens da conta de mensagens A serão cobradas conforme a taxa do nível 2 no que resta de julho.
- _Exemplo 4: uma empresa possui três contas de mensagens integradas em dois parceiros. O provedor 1 envia as primeiras mensagens B em um determinado mês, e o provedor 2 começa a enviar mensagens quando a empresa já está no 3º nível. A empresa não envia mensagens suficientes naquele mês para atingir o próximo nível. O que a Meta cobra de cada fornecedor:_
  - Provedor 1: taxa da lista para as primeiras mensagens A, depois, taxa do nível 1 para as mensagens de A+1 até B e taxa do nível 2 para as mensagens de B+1 até C
  - Provedor 2: taxa do nível 2 aplicada a todas as mensagens enviadas por ele

#### Webhooks sobre níveis

A partir de 1º de outubro de 2025, um webhook [`account_update`](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/account_update) com `event` definido como `VOLUME_BASED_PRICING_TIER_UPDATE` será disparado quando sua conta de mensagens atingir um novo nível de volume, em qualquer mercado, em um determinado mês. Isso complementa nosso endpoint [`pricing_analytics`](https://developers.facebook.com/documentation/business-messaging/whatsapp/analytics#pricing-analytics), que continuará fornecendo o progresso do nivelamento ao longo do mês e informações sobre o nível para mensagens entregues.

Exemplo de webhook:

```
{
  "object": "whatsapp_business_account",
  "entry": [\
    {\
      "id": "102290129340398",\
      "time": 1743451903,\
      "changes": [\
        {\
          "value": {\
            "volume_tier_info": {\
              "tier_update_time": 1743451903,\
              "pricing_category": "UTILITY",\
              "tier": "25000001:50000000",\
              "effective_month": "2025-11",\
              "region": "India"\
            },\
            "event": "VOLUME_BASED_PRICING_TIER_UPDATE"\
          },\
          "field": "account_update"\
        }\
      ]\
    }\
  ]
}
```

- `tier_update_time` indica quando a conta de mensagens alcançou um nível de volume maior (registro de data e hora Unix).
- `pricing_category` indica a categoria de modelo (`UTILITY` ou `AUTHENTICATION`) à qual a taxa do seu novo nível de volume se aplica.
- `tier` informa os limites mínimo e máximo do novo nível de volume.
- `effective_month` indica o mês em que a tarifa do seu novo nível de volume entra em vigor.
- `region` indica o país ou a região dos usuários do WhatsApp onde se aplica a tarifa do seu novo nível de volume.

É possível que vários webhooks [`account_update`](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/account_update) sejam acionados para descrever o mesmo evento de mudança de nível. Nesses casos, use o webhook com o menor registro de data e hora `tier_update_time` Unix como o webhook oficial.

#### Análises de nível

Confira [informações sobre os níveis de volume](https://developers.facebook.com/documentation/business-messaging/whatsapp/analytics#volume-tier-information) por meio [da análise de preços](https://developers.facebook.com/documentation/business-messaging/whatsapp/analytics#pricing-analytics).

## Outros tipos de mecânica de preços

### Janela de atendimento ao cliente (CSW, pelas iniciais em inglês)

Quando você recebe uma mensagem ou uma [ligação](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/pricing#how-calling-changes-the-24-hour-customer-service-window) de um usuário do WhatsApp, uma _janela de atendimento de 24 horas_ é aberta. Se o usuário entrar em contato com você novamente antes que esse tempo acabar, o temporizador será redefinido para 24 horas. As empresas só podem enviar mensagens que não sejam de modelo aos usuários quando essa janela estiver aberta. Se não estiver, as empresas poderão enviar somente mensagens de modelo para alcançar os usuários.

Lembre-se: você só pode enviar mensagens a usuários do WhatsApp que tiverem aceitado receber mensagens suas. Saiba mais sobre as [janelas de atendimento ao cliente](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/send-messages#customer-service-windows).

### Tarifas de autenticação internacionais

Mercados específicos estão sujeitos a uma taxa internacional de autenticação. Nossas [tabelas de tarifas](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/?locale=pt_BR#rate-cards-and-volume-tiers) refletem essas taxas, para os mercados onde elas se aplicam. Consulte [Taxas internacionais de autenticação](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/authentication-international-rates) para saber mais sobre essas taxas e entender se elas se aplicam à sua empresa.

### Regiões de preços na tabela de tarifas (códigos de chamada de países)

As cobranças por categoria de mensagem variam de acordo com o código telefônico do país do número de telefone do destinatário no WhatsApp ("mercado"). A tabela abaixo mostra como a Meta associa códigos de ligação de países e códigos de país ISO 3166 Alpha-2 a países ou regiões. Os países não listados abaixo são categorizados como "Outro".

- **Independente nas tabelas de tarifas**– 39 mercados

  - Argentina (AR): 54
  - Bangladesh (BD): 880
  - Brasil (BR): 55
  - Chile (CL): 56
  - Colômbia (CO): 57
  - Egito (EG): 20
  - França (FR): 33
  - Alemanha (DE): 49
  - Hong Kong (HK): 852
  - Hungria (HU): 36
  - Índia (IN): 91
  - Indonésia (ID): 62
  - Israel (IL): 972
  - Iraque (IQ): 964
  - Itália (IT): 39
  - Cazaquistão (KZ): 7
  - Kuwait (KW): 965
  - Malásia (MY): 60
  - México (MX): 52
  - Marrocos (MA): 212
  - Nepal (NP): 977
  - Países Baixos (NL): 31
  - Nigéria (NG): 234
  - Omã (OM): 968
  - Paquistão (PK): 92
  - Peru (PE): 51
  - Polônia (PL): 48
  - Catar (QA): 974
  - Romênia (RO): 40
  - Rússia (RU): 7
  - Arábia Saudita (SA): 966
  - Singapura (SG): 65
  - Sri Lanka (LK): 94
  - África do Sul (ZA): 27
  - Espanha (ES): 34
  - Turquia (TR): 90
  - Ucrânia (UA): 380
  - Emirados Árabes Unidos (AE): 971
  - Reino Unido (GB): 44
- **Cobrança com base em taxas regionais**– 8 regiões de preços

  - **América do Norte – 2 mercados**
    - Canadá (CA): 1
    - Estados Unidos (EUA) – 1
  - **Outros países da África – 40 mercados**
    - Argélia (DZ): 213
    - Angola (AO): 244
    - Benin (BJ): 229
    - Botsuana (BW): 267
    - Burkina Faso (BF): 226
    - Burundi (BI): 257
    - Camarões (CM): 237
    - Chade (TD): 235
    - República do Congo (CG): 242
    - Eritreia (ER): 291
    - Etiópia (ET): 251
    - Gabão (GA): 241
    - Gâmbia (GM): 220
    - Gana (GH): 233
    - Guiné-Bissau (GW): 245
    - Costa do Marfim (CI): 225
    - Quênia (KE): 254
    - Lesoto (LS): 266
    - Libéria (LR): 231
    - Líbia (LY): 218
    - Madagascar (MG): 261
    - Malaui (MW): 265
    - Mali (ML): 223
    - Mauritânia (MR): 222
    - Moçambique (MZ): 258
    - Namíbia (NA): 264
    - Níger (NE): 227
    - Ruanda (RW): 250
    - Senegal (SN): 221
    - Serra Leoa (SL): 232
    - Somália (SO): 252
    - Sudão do Sul (SS): 211
    - Sudão (SD): 249
    - Suazilândia (SZ): 268
    - Tanzânia (TZ): 255
    - Togo (TG): 228
    - Tunísia (TN): 216
    - Uganda (UG): 256
    - Zâmbia (ZM): 260
    - Zimbábue (ZW): 263
  - **Outros países da Ásia Pacífico – 16 mercados**
    - Afeganistão (AF): 93
    - Austrália (AU): 61
    - Camboja (KH): 855
    - China (CN): 86
    - Japão (JP): 81
    - Laos (LA): 856
    - Mongólia (MN): 976
    - Nova Zelândia (NZ): 64
    - Papua-Nova Guiné (PG): 675
    - Filipinas (PH): 63
    - Taiwan (TW): 886
    - Tadjiquistão (TJ): 992
    - Tailândia (TH): 66
    - Turcomenistão (TM): 993
    - Uzbequistão (UZ): 998
    - Vietnã (VN): 84
  - **Outros países da Europa Central e Leste Europeu – 16 mercados**
    - Albânia (AL): 355
    - Armênia (AM): 374
    - Azerbaijão (AZ): 994
    - Bielorrússia (BY): 375
    - Bulgária (BG): 359
    - Croácia (HR): 385
    - República Tcheca (CZ): 420
    - Geórgia (GE): 995
    - Grécia (GR): 30
    - Letônia (LV): 371
    - Lituânia (LT): 370
    - Moldávia (MD): 373
    - Macedônia do Norte (MK): 389
    - Sérvia (RS): 381
    - Eslováquia (SK): 421
    - Eslovênia (SI): 386
  - **Outros países da Europa Ocidental – 9 mercados**
    - Áustria (AT): 43
    - Bélgica (BE): 32
    - Dinamarca (DK): 45
    - Finlândia (FI): 358
    - Irlanda (IE): 353
    - Noruega (NO): 47
    - Portugal (PT): 351
    - Suécia (SE): 46
    - Suíça (CH): 41
  - **Outros países da América Latina – 15 mercados**
    - Bolívia (BO): 591
    - Costa Rica (CR): 506
    - República Dominicana (DO): 1 (809, 829, 849)
    - Equador (EC): 593
    - El Salvador (SV): 503
    - Guatemala (GT) – 502
    - Haiti (HT): 509
    - Honduras (HN): 504
    - Jamaica (JM): 1 (658, 876)
    - Nicarágua (NI): 505
    - Panamá (PA): 507
    - Paraguai (PY): 595
    - Porto Rico (PR): 1 (787, 939)
    - Uruguai (UY): 598
    - Venezuela (VE): 58
  - **Outros países do Oriente Médio – 4 mercados**
    - Bahrein (BH): 973
    - Jordânia (JO): 962
    - Líbano (LB): 961
    - Iêmen (YE): 967
  - **Outro – Todos os outros mercados**

## Atualizações anteriores de preços e taxas

### Contínua

Esta seção descreve as atualizações contínuas de preços ou cobranças da Plataforma do WhatsApp Business.

#### Localização da cobrança para o Brasil

Para o Brasil, a implementação gradual começou conforme o planejado em 1º de julho de 2026. A partir de 16 de julho de 2026, todos os Provedores de soluções qualificados e empresas diretamente integradas poderão criar novas contas de mensagens em BRL.

- A partir de 1º de julho de 2026, às 9h PT: somente provedores de soluções e empresas integradas diretamente com país de venda no Brasil na [Central de Cobrança⁠](https://business.facebook.com/billing_hub/legal_entities) (clientes qualificados) poderão criar novas contas de mensagens em BRL (reais brasileiros). Saiba mais sobre a [localização de cobranças para o Brasil⁠](https://www.facebook.com/business/help/4344414845795884).
- As taxas por mensagem em BRL são publicadas nas nossas [tabelas de tarifas e níveis de volume](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/?locale=pt_BR#rate-cards-and-volume-tiers). As cobranças de qualquer conta de mensagens em BRL serão faturadas em BRL pela entidade local da Meta no Brasil, o Facebook Brasil.
- Lembramos que os clientes qualificados precisam migrar todas as contas de mensagens do portfólio empresarial para BRL **até 30 de junho de 2027** para evitar interrupções, já que a partir de 1º de julho de 2027, a Meta não entregará mais mensagens de contas que não sejam de BRL de clientes qualificados. Para tornar esse processo de migração mais fácil e rápido, use a [API de Migração de Moeda](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/change-billing-currency), que está disponível a partir de 1º de junho de 2026.

#### Localização de cobrança para a Índia

- A localização de cobrança foi lançada em 1º de janeiro de 2026 para provedores de soluções e empresas diretamente integradas com país de venda na Índia na [Central de Cobrança⁠](https://business.facebook.com/billing_hub/legal_entities) (clientes qualificados). Saiba mais sobre [localização de cobrança para a Índia⁠](https://www.facebook.com/business/help/2301408543603167).
- Os clientes qualificados devem garantir que todas as contas de mensagens no portfólio empresarial sejam migradas para INR **até 31 de dezembro de 2026** para evitar interrupções, já que a partir de 1º de janeiro de 2027 a Meta não entregará mais mensagens de contas que não sejam de INR de clientes qualificados. Para tornar esse processo de migração mais fácil e rápido, use a [API de Migração de Moeda](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/change-billing-currency), que está disponível a partir de 1º de junho de 2026.

### Atualizações anteriores

Esta seção descreve as atualizações anteriores de preços ou cobranças da Plataforma do WhatsApp Business nos últimos 12 meses.

#### Em vigor a partir de 1º de outubro de 2026

##### 1\. Cobrar por mensagens que eram gratuitas anteriormente

Para empresas integradas diretamente ou Provedores de Soluções que não tiverem uma forma de pagamento registrada até 30 de setembro de 2026, a Meta deixará de entregar mensagens de serviço a partir de 1º de outubro de 2026, quando a cobrança será realizada. Para evitar interrupções nas mensagens de serviço, [adicione uma forma de pagamento⁠](https://business.facebook.com/latest/billing_hub/payment_methods/) às suas contas de mensagens até 30 de setembro de 2026.

A Meta retomou a cobrança por mensagem para mensagens que antes eram gratuitas:

- Mensagens de serviço, que se tornaram gratuitas em 1º de novembro de 2024. Veja acima [como a Meta cobra por essas mensagens](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/?locale=pt_BR#charges-by-message-category). Além disso, a Meta lançou um [nível mensal gratuito](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/?locale=pt_BR#free-tier-of-monthly-service-messages) de mensagens de serviço por número de telefone comercial.
- Mensagens de utilidade enviadas em resposta aos usuários (ou seja, em uma [janela de atendimento ao cliente](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/?locale=pt_BR#customer-service-window-csw) aberta), que se tornaram gratuitas a partir de 1º de julho de 2025. Veja acima [como a Meta cobra por essas mensagens](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/?locale=pt_BR#charges-by-message-category). Para mensagens com uma categoria de preço (`<PRICING_CATEGORY>`) de utilidade que são enviadas em uma [janela de atendimento ao cliente](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/?locale=pt_BR#customer-service-window-csw) aberta, o tipo de preço (`<PRICING_TYPE>`) no objeto de preço de webhooks de mensagens [de status](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/messages/status) mudou de `free_customer_service` para `regular` em 1º de outubro de 2026.

##### 2\. 15 de outubro de 2021: atualizações da tabela de tarifas de 2026

A Meta atualizou 40 tarifas, conforme resumido e na tabela abaixo:

- _Mercados movidos de suas respectivas regiões "Outros" para serem nomeados na tabela de tarifas_– 9 mercados.

  - Em todas as categorias de mensagens – Até 30 de setembro de 2026, as mensagens para usuários nesses mercados eram cobradas pelas respectivas taxas regionais (por exemplo, Outros países do Oriente Médio para Kuwait). Esses mercados foram retirados da precificação da taxa regional para serem nomeados nas tabelas de tarifas, com taxas específicas do mercado.
  - Para mensagens de utilidade e autenticação – Os níveis de volume para esses mercados se tornaram específicos do mercado. Por exemplo, as mensagens que as empresas enviam a/ para usuários no Kuwait não contam mais para os níveis de volume do "Outro Oriente Médio" e passam a/ contar para os níveis de volume do Kuwait.

| Elemento de preços | Até 18 de setembro de 2024, as 30, 2026 | A partir de 1º de outubro de 2026 |
| --- | --- | --- |
| Taxa cobrada | Taxa da respectiva região de preços "Outros" | Taxa de mercado independente |
| Acréscimo para níveis de volume | Em direção aos níveis de volume da respectiva região de preços de "Outros" | Em direção aos níveis de volume específicos do mercado independente |
| Exemplo | A taxa do "Resto da África" era cobrada no Marrocos.<br>As mensagens para usuários no Marrocos contribuíram para os níveis de volume do "Resto da África". | A taxa do Marrocos é cobrada<br>As mensagens para usuários no Marrocos contam para os níveis de volume do país |

- _Marketing_: 7 mercados, com 7 aumentos e 0 reduções.
- _Utilidade, autenticação_: 12 mercados, com 8 aumentos e 4 reduções.
- _Autenticação internacional_: 9 mercados com novas taxas (consulte a seção 3 abaixo).

| Data de vigência | Mercado | Categoria | Alteração na taxa | Observação |
| --- | --- | --- | --- | --- |
| 1º de outubro de 2026 | Bangladesh | Utilidade<br>Autenticação | Diminuição | Mudança da região "Outros países da Ásia-Pacífico" |
| Autenticação internacional | Novidade |
| 1º de outubro de 2026 | Iraque | Utilidade<br>Autenticação | Diminuição | Mudou-se da região "Outros países do Oriente Médio" |
| Autenticação internacional | Novidade |
| 1º de outubro de 2026 | Cazaquistão | Utilidade<br>Autenticação | Aumentar | Mudou da região "Outro" |
| Autenticação internacional | Novidade |
| 1º de outubro de 2026 | Kuwait | Marketing | Aumentar | Mudou-se da região "Outros países do Oriente Médio" |
| Utilidade<br>Autenticação | Aumentar |
| Autenticação internacional | Novidade |
| 1º de outubro de 2026 | México | Marketing | Aumentar | – |
| 1º de outubro de 2026 | Marrocos | Marketing<br>Utilidade<br>Autenticação | Aumentar | Mudou da região "Outros países da África" |
| Autenticação internacional | Novidade |
| 1º de outubro de 2026 | Nepal | Utilidade<br>Autenticação | Diminuição | Mudança da região "Outros países da Ásia-Pacífico" |
| Autenticação internacional | Novidade |
| 1º de outubro de 2026 | Omã | Utilidade<br>Autenticação | Aumentar | Mudou-se da região "Outros países do Oriente Médio" |
| Autenticação internacional | Novidade |
| 1º de outubro de 2026 | Paquistão | Utilidade<br>Autenticação | Aumentar | – |
| 1º de outubro de 2026 | Peru | Utilidade<br>Autenticação | Aumentar | – |
| 1º de outubro de 2026 | Outros países da Ásia-Pacífico | Marketing | Aumentar | – |
| 1º de outubro de 2026 | Outros países do Oriente Médio | Marketing | Aumentar | – |
| 1º de outubro de 2026 | Arábia Saudita | Marketing | Aumentar | – |
| 1º de outubro de 2026 | África do Sul | Utilidade<br>Autenticação | Aumentar | – |
| 1º de outubro de 2026 | Sri Lanka | Utilidade<br>Autenticação | Diminuição | Mudança da região "Outros países da Ásia-Pacífico" |
| Autenticação internacional | Novidade |
| 1º de outubro de 2026 | Ucrânia | Utilidade<br>Autenticação | Aumentar | Mudou-se da região "Outros países da Europa Central e Leste Europeu" |
| Autenticação internacional | Novidade |
| 1º de outubro de 2026 | Emirados Árabes Unidos | Marketing | Aumentar | – |

##### Depois de receber essas informações, poderemos analisar isso para você. Novas tarifas de autenticação internacional em 9 mercados

Esses valores são superiores às taxas de utilidade e autenticação nesses mercados, estando alinhados aos padrões do setor. Isso significa:

- A Meta continua determinando a elegibilidade para as taxas internacionais de autenticação da mesma forma. Saiba mais sobre a [qualificação para a taxa internacional de autenticação](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/authentication-international-rates#eligibility).

  - _A partir de 1º de setembro de 2026_ – A Meta determina a qualificação com base em mensagens de autenticação entregues em 18 mercados (não 9) com taxas internacionais de autenticação, incluindo os 9 mercados adicionais com uma nova taxa internacional de autenticação a partir de 1º de outubro de 2026.
  - _1º de outubro de 2026_: a empresa poderá ser cobrada pelas taxas internacionais de autenticação em até 9 mercados ou começar a ser cobrada pelas taxas internacionais de autenticação, conforme a tabela abaixo.

| A partir de 30 de agosto de 2026 | A partir de 19 de setembro de 2024, as 1, 2026 | A partir de 1º de outubro de 2026 |
| --- | --- | --- |
| **Qualificado para taxas de autenticação internacional.**<br>Assim, taxas de autenticação internacional cobradas em até 9 mercados 1 | Sem alteração; a qualificação atual se aplica a novos mercados com taxas de autenticação internacional | Cobrança de taxas internacionais de autenticação em até 9 mercados adicionais, totalizando até 18 mercados |
| **A conta ainda não se qualifica para as taxas de autenticação internacional.**<br>Assim, não são cobradas taxas de autenticação internacional em nenhum mercado | Pode se qualificar para taxas internacionais de autenticação, por mensagens em 18 mercados, e não 92 | Cobrança de taxas internacionais de autenticação em até 18 mercados |

1 De acordo com o [ponto comercial principal](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/authentication-international-rates#primary-business-location), as empresas podem continuar a ser cobradas pela taxa de autenticação em um destes 18 mercados

2 A Meta continua oferecendo um [aviso de qualificação](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/authentication-international-rates#eligibility-email) de 30 dias a todos os administradores de contas de mensagens qualificadas antes do início da cobrança das taxas internacionais de autenticação. Assim, as empresas terão tempo para definir o ponto comercial principal.

#### Em vigor a partir de 1º de julho de 2026

A Meta atualizou as 16 taxas, conforme resumido na tabela abaixo:

- _Os mercados foram retirados da respectiva região "Outros" para serem nomeados na tabela de tarifas_– 6 mercados.

  - Em todas as categorias de mensagens – Até 30 de junho de 2026, as mensagens para usuários nesses mercados eram cobradas pelas respectivas taxas regionais (por exemplo, Outros países da Europa Central e Oriental para a Polônia). Esses mercados foram retirados da precificação da taxa regional para serem nomeados nas tabelas de tarifas, com taxas específicas do mercado.
  - Para mensagens de utilidade e autenticação – Os níveis de volume para esses mercados se tornaram específicos do mercado. Por exemplo, as mensagens que as empresas enviam a usuários na Polônia a/ não contam mais para os níveis de volume do restante da Europa Central e Oriental, mas b/ contam para os níveis de volume da Polônia.

| Elemento de preços | Até 15 de junho 30, 2026 | A partir de 1º de julho de 2023, as 1, 2026 |
| --- | --- | --- |
| Taxa cobrada | Taxa da respectiva região de preços "Outros" | Taxa de mercado independente |
| Acréscimo para níveis de volume | Em direção aos níveis de volume da respectiva região de preços de "Outros" | Em direção aos níveis de volume específicos do mercado independente |
| Exemplo | A tarifa de "Outros países da Ásia-Pacífico" era cobrada de Singapura.<br>As mensagens para usuários em Singapura contribuíram para os níveis de volume do "Resto da Ásia-Pacífico". | A taxa de Singapura é cobrada<br>As mensagens para usuários em Singapura contam para os níveis de volume de Singapura. |

- _Marketing_: 4 mercados, com 3 aumentos e 1 redução.
- _Utilidade, autenticação_: 6 mercados, com 5 aumentos e 1 redução.
- _Autenticação internacional_: não há alterações.

| Data de vigência | Mercado | Categoria | Alteração na taxa | Observação |
| --- | --- | --- | --- | --- |
| 1º de julho de 2026 | Hong Kong | Utilidade<br>Autenticação | Mais alto | Mudança da região "Outros países da Ásia-Pacífico" |
| 1º de julho de 2026 | Hungria | Utilidade<br>Autenticação | Mais alto | Mudou-se da região "Outros países da Europa Central e Leste Europeu" |
| 1º de julho de 2026 | Itália | Marketing | Mais alto | – |
| 1º de julho de 2026 | Polônia | Marketing<br>Utilidade<br>Autenticação | Mais baixo | Mudou-se da região "Outros países da Europa Central e Leste Europeu" |
| 1º de julho de 2026 | Catar | Utilidade<br>Autenticação | Mais alto | Mudou-se da região "Outros países do Oriente Médio" |
| 1º de julho de 2026 | Romênia | Utilidade<br>Autenticação | Mais alto | Mudou-se da região "Outros países da Europa Central e Leste Europeu" |
| 1º de julho de 2026 | Cingapura | Utilidade<br>Autenticação | Mais alto | Mudança da região "Outros países da Ásia-Pacífico" |
| 1º de julho de 2026 | Espanha | Marketing | Mais alto | – |
| 1º de julho de 2026 | Reino Unido | Marketing | Mais alto | – |

#### Em vigor a partir de 1º de abril de 2026

A Meta atualizou as seis taxas, conforme resumido na tabela abaixo:

- _Marketing_: 1 mercado, com 1 aumento.
- _Utilidade, autenticação_: 2 mercados, com 1 aumento e 1 redução.
- _Autenticação internacional_: 1 mercado, com 1 aumento.

| Data de vigência | Mercado | Categoria | Alteração na taxa |
| --- | --- | --- | --- |
| 1º de abril de 2026 | Índia | Autenticação internacional | Mais alto |
| 1º de abril de 2026 | Paquistão | Utilidade<br>Autenticação | Mais alto |
| 1º de abril de 2026 | Arábia Saudita | Marketing | Mais alto |
| 1º de abril de 2026 | Turquia | Utilidade<br>Autenticação | Mais baixo |

#### Em vigor a partir de 1º de janeiro de 2026

A Meta atualizou as cinco taxas, conforme resumido na tabela abaixo:

- _Marketing_: 3 mercados, com 1 aumento e 2 reduções.
- _Utilidade, autenticação_: 1 mercado, com 0 aumentos e 1 redução.
- _Autenticação internacional_: não há alterações.

| Data de vigência | Mercado | Categoria | Alteração na taxa |
| --- | --- | --- | --- |
| 1º de janeiro de 2026 | Egito | Marketing | Mais baixo |
| 1º de janeiro de 2026 | França | Marketing | Mais baixo |
| 1º de janeiro de 2026 | Índia | Marketing | Mais alto |
| 1º de janeiro de 2026 | América do Norte | Utilidade<br>Autenticação | Mais baixo |

#### Em vigor a partir de 1º de outubro de 2025

Em setembro de 2025, junto com o anúncio das atualizações da tabela de tarifas de 1º de outubro de 2025, a Meta publicou o [calendário de preços](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/?locale=pt_BR#pricing-calendar), que será usado a partir dessa data.

A Meta atualizou as 13 taxas, conforme resumido e na tabela abaixo:

- _Marketing_: 2 mercados, com 1 aumento e 1 redução.
- _Utilidade, autenticação_: 4 mercados, com 1 aumento e 3 reduções.
- _Autenticação internacional_: sem alterações.
- _Mudamos mercados para uma "Outros" diferente_: 1 mercado

| Data de vigência | Mercado | Categoria | Alteração na taxa | Observação |
| --- | --- | --- | --- | --- |
| 1º de outubro de 2025 | Argentina | Utilidade<br>Autenticação | Mais baixo | – |
| 1º de outubro de 2025 | Colômbia | Utilidade<br>Autenticação | Mais alto | – |
| 1º de outubro de 2025 | Egito | Utilidade<br>Autenticação | Mais baixo | – |
| 1º de outubro de 2025 | México | Marketing | Mais baixo | – |
| 1º de outubro de 2025 | Arábia Saudita | Utilidade<br>Autenticação | Mais baixo | – |
| 1º de outubro de 2025 | Emirados Árabes Unidos | Marketing | Mais alto | – |
| 1º de outubro de 2025 | Zimbábue | Todos | – | Mudamos a região de "Outro" para "Outros países da África" 1 |

1 Portanto, as mensagens entregues a usuários do WhatsApp com o código de país +263 (Zimbábue) serão cobradas com base nas taxas da região "Outros países da África".

#### Em vigor a partir de 1º de julho de 2025 ou antes

- A partir de 1º de julho de 2025: as taxas de mensagens de utilidade e autenticação em diversos mercados serão reduzidas para garantir que nossos preços estejam alinhados com os de canais alternativos para esses casos de uso. As taxas de conversas de marketing se transformaram em taxas de mensagens de marketing.
- A partir de 1º de abril de 2025: redução das [taxas de conversas internacionais de autenticação](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/authentication-international-rates) no Egito, na Nigéria, no Paquistão e na África do Sul.
- A partir de 1º de fevereiro de 2025: reduzimos as [taxas de conversas de autenticação](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/?locale=pt_BR#what-meta-charges-for-messages) para Egito, Malásia, Nigéria, Paquistão, Arábia Saudita, África do Sul e Emirados Árabes Unidos.
- A partir de 1º de novembro de 2024: as [conversas de serviço](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/conversation-based-pricing#service-conversations) agora são gratuitas para todas as empresas.
- A partir de 1º de outubro de 2024: atualizamos as [taxas de conversas de marketing](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/?locale=pt_BR#what-meta-charges-for-messages) para Índia, Arábia Saudita, Emirados Árabes Unidos e Reino Unido.
- A partir de 1º de agosto de 2024: reduzimos as [taxas de conversas de utilidade](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/?locale=pt_BR#what-meta-charges-for-messages).

## Outros tópicos sobre preços

### Marketing – Novo recurso de preço máximo na API de Mensagens de Marketing para o WhatsApp

A partir de 2026, as empresas integradas à API de Mensagens de Marketing para o WhatsApp poderão definir um [preço máximo](https://developers.facebook.com/documentation/business-messaging/whatsapp/marketing-messages/pricing) por entrega de mensagem de marketing. Quando um preço máximo for definido, a Meta cobrará esse valor ou um valor menor pela entrega.

### Serviço – Política de preços para Provedores de IA que usam a Plataforma do WhatsApp Business

Veja a [política de preços para provedores de IA](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/ai-providers), que entrará em vigor a partir de 16 de fevereiro de 2026 e será atualizada em 12 de maio de 2026. As atualizações de preços para mensagens de serviço que entrarão em vigor em 1º de outubro de 2026 não se aplicam a Provedores de IA. Consulte a [política de preços para Provedores de IA](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/ai-providers) para saber como a Meta cobra por mensagens de serviço.

### Serviço – Política de preços para organizações governamentais e sem fins lucrativos qualificadas que usam a Plataforma do WhatsApp Business

A partir de 1º de outubro de 2026: as mensagens de serviço permanecerão gratuitas além do nível mensal gratuito apenas para organizações governamentais e sem fins lucrativos qualificadas que usam a Plataforma do WhatsApp Business. Esta política de preços entrará em vigor em 31 de dezembro de 2027.

A Meta continua apoiando organizações governamentais e sem fins lucrativos, e essa política permite que a Meta permita que organizações governamentais e sem fins lucrativos qualificadas mantenham uma presença sempre ativa no WhatsApp, para responder e interagir com os usuários do WhatsApp.

Estas são algumas das organizações qualificadas:

- Departamentos e agências governamentais; organizações intergovernamentais
- Organizações sem fins lucrativos da comunidade, incluindo as de saúde pública, resposta a crises, ajuda a desastres e engajamento cívico não partidário

Para as organizações que a Meta identificou como qualificadas, essa política entrará em vigor em 1º de outubro de 2026, às 24h, conforme o fuso horário da conta de mensagens.

#### Verificar sua qualificação

Há duas maneiras para provedores de soluções e empresas entenderem a elegibilidade para essa política:

- A partir de 12 de outubro de 2026, por meio de webhooks. Inclua o novo campo `subtype` para criar uma visualização das contas de mensagens qualificadas.
- A partir de 23 de outubro de 2026, pelo campo `service_pricing_policy`. Essa opção é mais escalável: você pode consultar qualquer uma ou todas as contas de mensagens que gerencia, e a Meta confirmará as que são qualificadas.

**Novo `subtype` campo em webhooks**

Os webhooks de [mensagens](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/messages/status) de status incluem um novo campo `subtype` no objeto de preços. As mensagens de serviço que são gratuitas porque a organização está qualificada para esta política têm `subtype` definida como `paid_exempt`.

Exemplo de objeto de preços em um [webhook de mensagens de status](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/messages/status), para uma mensagem de serviço de uma organização governamental ou sem fins lucrativos qualificada:

```
{
  "pricing": {
    "billable": false,
    "pricing_model": "PMP",
    "category": "service",
    "type": "free_customer_service",
    "subtype": "paid_exempt"
  }
}
```

- `type` é `free_customer_service` ou `free_group_customer_service` para mensagens de grupo.
- `subtype` é `paid_exempt` quando a mensagem de serviço é gratuita porque a organização se qualifica para essa política.

**Novo `service_pricing_policy` campo em contas**

Para verificar se uma conta de mensagens é qualificada:

```
GET /<WHATSAPP_BUSINESS_ACCOUNT_ID>?fields=id,name,service_pricing_policy
```

Obtenha o valor das contas de mensagens que seu portfólio empresarial possui ou gerencia em nome dos clientes:

```
GET /<BUSINESS_PORTFOLIO_ID>/owned_whatsapp_business_accounts?fields=id,name,service_pricing_policy
GET /<BUSINESS_PORTFOLIO_ID>/client_whatsapp_business_accounts?fields=id,name,service_pricing_policy
```

Com base nos resultados, você pode identificar as contas de mensagens qualificadas:

- **Qualificado** se `service_pricing_policy` for `PAID_EXEMPT`. As mensagens de serviço dessa conta de mensagens são gratuitas de acordo com a política.
- **Não qualificado** se `service_pricing_policy` for `REGULAR`. Essas contas de mensagens seriam cobradas de acordo com as [taxas publicadas](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing#what-meta-charges-for-messages) para mensagens de serviço a partir de 1º de outubro de 2026 e ainda teriam acesso ao [nível mensal gratuito de mensagens de serviço](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing#free-tier-of-monthly-service-messages).

#### Solicitar análise de qualificação

A Meta também está criando uma forma para provedores de soluções e empresas solicitarem uma análise da sua qualificação para essa política e fornecerá uma atualização assim que estiver disponível.

### Ligações – Preços da API de Ligações Comerciais do WhatsApp

A API de Ligações Comerciais do WhatsApp tem preços diferentes. Veja nosso [documento de preços da API de Ligações](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/pricing) para saber mais.

### Preços baseados em conversa

[Os preços baseados em conversa](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/conversation-based-pricing) estão obsoletos. Ele foi substituído pelo modelo de preços por mensagem em 1º de julho de 2025.

## Análise

Use o campo [`pricing_analytics`](https://developers.facebook.com/documentation/business-messaging/whatsapp/analytics#pricing-analytics) para gerar detalhamentos de preços por mensagem e informações sobre níveis para mensagens entregues.

## Webhooks de preços

As mensagens faturáveis ​​têm `type` definido como `regular` no objeto de preços dos webhooks [messages](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/messages/status) de status:

```
"pricing": {
  "billable": true,
  "pricing_model": "PMP",
  "type": "regular",
  "category": "<PRICING_CATEGORY>"
}
```

A `<PRICING_CATEGORY>` indica qual taxa foi aplicada (por exemplo, marketing). Consulte a referência do webhook de mensagens de status para ver uma lista de valores possíveis.

No momento, não incluímos informações sobre níveis em nenhum webhook. Use o campo [`pricing_analytics`](https://developers.facebook.com/documentation/business-messaging/whatsapp/analytics#pricing-analytics) para gerar informações sobre os níveis de mensagens entregues.

## Cobrança

As cobranças e ações relacionadas são gerenciadas pelo Meta Business Suite. Para mais informações, consulte [Sobre a cobrança da sua conta do WhatsApp Business⁠](https://www.facebook.com/business/help/2225184664363779).

### Atribuição de cobrança com várias contas de mensagens

Quando várias contas de mensagens enviam usando o mesmo número de telefone comercial, as cobranças são atribuídas à conta de mensagens específica que enviou cada mensagem. A `messaging_account_id` (passada na chamada de API de envio de mensagem ou resolvida a partir do token do seu app) determina qual conta de mensagens será cobrada por uma determinada entrega de mensagem de modelo.

- Cada conta de mensagens mantém o próprio relacionamento de cobrança, forma de pagamento e limites de gastos, independentemente de quantas outras contas de mensagens enviam usando o mesmo número de telefone.
- Os níveis de volume são calculados no nível do portfólio empresarial em todas as contas de mensagens que pertencem ao portfólio, e não por número de telefone.
- Os provedores de soluções serão cobrados somente pelas mensagens enviadas por meio da própria conta de mensagens. As mensagens enviadas por outros parceiros no mesmo número de telefone não aparecem na fatura.

Você achou esta página útil?

![Ícone de polegar para cima](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Ícone de polegar para baixo](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *