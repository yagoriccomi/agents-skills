---
name: email-diagnostico-tributario
description: Redige o e-mail de Diego ao parceiro que indicou o cliente. Gera rascunho a partir do diagnóstico concluído e confere o Sumário definitivo antes de preparar a versão de encaminhamento em Markdown e HTML. Usar para redigir, revisar ou fechar o e-mail do diagnóstico e seus anexos.
---

# E-mail de diagnóstico ao parceiro

No Painel Final prevalece o [e-mail executivo](../references/qualidade-comercial.md#e-mail-executivo). O botão gera uma revisão interna sem envio. A seleção do Sumário compõe os totais, respeitadas exclusões expressas. Somente “Detalhar no e-mail” inclui uma explicação individual. As orientações de redação ponto a ponto abaixo se aplicam apenas à leitura dos rascunhos legados. Usar o acervo sem pesquisa processual automática.

Diego revisa e encaminha a mensagem. Usar o diagnóstico salvo para qualificar cada achado e a apresentação liberada para decidir quais itens, valores e anexos comunicar. Trabalhar em leitura nos resultados existentes.

## 1. Rascunho com o diagnóstico concluído

- Na versão escolhida, verificar o estado concluído em `diagnostico.json`. Ler identificação, escopo, período, achados, status e totais por categoria em `achados.json`. Distinguir período analisado, data da análise e competências de um achado. Quando existir hash do registro, conferir a correspondência.
- Ler nome e contato do parceiro na configuração do cliente ou na indicação expressa de Diego. Se faltar nome, usar `A/C [nome do parceiro]` no rascunho. Se faltar nome ou contato, apontar exatamente o que falta na nota a Diego, fora do texto copiável.
- Preparar oportunidades e riscos em separado, mantendo potencial, classificação, condicionantes e status técnico. Aprovação para apresentação permite comunicar a estimativa. Só descrever crédito como disponível para compensação quando o diagnóstico sustentar expressamente essa condição. Não presumir autorização, homologação, via de monetização ou prazo.
- Salvar como rascunho para revisão. Antes da liberação, omitir menções a anexos e usar apenas resultados sustentados pelo diagnóstico. Se a origem, o período ou o valor estiverem incompletos, registrar a dúvida a Diego; identificar o campo que aguarda confirmação sem inventar dados.

## 2. Conferência do definitivo

1. Identificar a tentativa de apresentação e o arquivo exato a que se refere a liberação de Diego. Verificar estado, origem, versão e integridade pelos identificadores, caminhos e hashes disponíveis. “Concluída” no processo de montagem indica sucesso técnico. A liberação para entrega precisa corresponder àquele arquivo. Excel de teste ou parcial permanece rascunho mesmo que a montagem tenha passado.
2. Comparar cliente (razão social e CNPJ quando disponível) e período nos registros da entrega, no diagnóstico e no Sumário. Se o modelo não exibir versão ou período, usar o vínculo documentado entre arquivo liberado e pacote de origem. Nome parecido ou coincidência do total são insuficientes.
3. Conciliar as linhas efetivamente apresentadas por ID estável ou mapa de componentes, com título, categoria, classificação e valor. Conferir oportunidades e riscos ao centavo, cada categoria com seu próprio total. Grupos entram uma vez. Explicar internamente qualquer diferença de escopo pelos IDs e decisões aprovadas. Pendentes e cancelados ficam fora dos totais aprovados. Na comunicação definitiva usar apenas o escopo efetivamente liberado.
4. Conferir a existência e a versão de cada arquivo final que Diego vai encaminhar. Citar esses arquivos pelos nomes de entrega. Se o Termo ou as evidências forem abas do Sumário, descrevê-los como parte dele quando relevante. Só mencionar Termo separado se o arquivo correspondente estiver disponível e liberado.
5. Outra versão, apresentação parcial ou de teste, falta de liberação, divergência não explicada ou anexo previsto ausente mantêm o estado **rascunho**. Informar a Diego o motivo e a providência específica. Evitar levar o bloqueio interno ao parceiro.

## Modelo oficial de redação e entrega

Usar `assets/modelo-email.md`, padrão CLIENTE_037. Manter assunto, saudação, a **Conclusão do diagnóstico**, cinco seções numeradas e encerramento na ordem do modelo. Preencher exclusivamente com dados do diagnóstico do destinatário. Usar A/C com nome do parceiro, Prezados, e abertura com empresa, conclusão e documentos disponíveis.

## Regra do Diego (29/11/2026, P1-28) — cada item em 30 segundos, técnica à parte
- O e-mail fala com o empresário. Cada oportunidade ou risco se entende em cerca de 30 segundos: o que identificamos, por que é oportunidade ou risco, o impacto financeiro, como recuperar ou regularizar, o que precisamos fazer, e as pendências e prazos.
- O bloco "Cada item em 30 segundos" sai do `conclusao_email.py`, no fim da conclusão. Ele é montado do texto que a frente escreveu em `apresentacao.cliente`, com o impacto, as pendências e os prazos tirados do registro e da carteira. Cole sem editar.
- A fundamentação técnica inteira (dispositivos, premissas, cálculo, via) vai numa seção própria no fim do e-mail, "Fundamentação técnica", gerada por `python -I scripts/conclusao_email.py "<versão>" --fundamentacao`. Cole sem editar.
- Não repita dispositivo legal, registro do SPED, código ou id no corpo dirigido ao empresário.
- `conferir_comunicacao.py` reprova a falta dos dois blocos e o item sem o texto gerado.

## Regra do Diego (28/11/2026, 2.3.14) — o e-mail abre pela conclusão
- **Logo depois da abertura, antes da seção 1, vem a "Conclusão do diagnóstico"**, gerada por `python -I scripts/conclusao_email.py "<versão>"` (o mesmo bloco abre a saída de `scripts/estimadas_email.py "<versão>"`). Colar sem editar. Quatro grupos, nesta ordem, cada item com valor, o que falta e prazo:
  1. **Pode ser executado já:** confirmada, pacificada, realização direta, sem documento pendente e sem retificação prévia.
  2. **Depende de retificação (EFD, ECF, DCTFWeb):** confirmada cuja via é `deducao_escrituracao`, `saldo_escritural` ou `retificacao_dcomp`, ou cuja condição (ou o "como") cita retificação; diz qual declaração.
  3. **Depende de documentação:** estimada ou a apurar (ou confirmada) com documento pendente; diz qual documento e o passo seguinte.
  4. **Exige decisão judicial:** não pacificada, via `acao_judicial` ou hipótese impedida; diz a data para ajuizar.
  - A precedência é judicial → documentação → retificação → executável. Item sem dado para classificar vai a "Itens sem dados para classificar", com a causa; não se chuta grupo.
- **Riscos à parte**, cada um com valor e efeito da sobreposição, e a exposição líquida da totalização do motor (não recalculada).
- **Valores e prazos saem da carteira e dos achados, nunca de texto livre.** Com o campo `memoria` do achado, vale `memoria.liquido` e o `memoria.aproveitado` é dito como fora do líquido; pacote sem `memoria` usa o valor da carteira. Prazo é a `prescricao.data_limite` (e o prazo de uso, quando a perspectiva está demonstrada). Estimativas não se somam por grupo; a sobreposição é dita na linha.
- **Proibido:** "monetização a verificar" (ou "a verificar") em item com perspectiva demonstrada; "prazo não demonstrado" em item com data limite; relação genérica em que todo item aparece "a verificar". Sem perspectiva demonstrada, dizer a via pelo nome e o que falta demonstrar.
- **Conferência:** `conferir_comunicacao.py` (rodado por `md_para_html.py --pacote`) reprova `CONCLUSAO-AUSENTE`, `CONCLUSAO-FORA-DA-ABERTURA`, `CONCLUSAO-GRUPO-AUSENTE`, `CONCLUSAO-ORDEM`, `CONCLUSAO-OMITE`, `CONCLUSAO-GRUPO-ERRADO`, `CONCLUSAO-SEM-RISCOS`, `MONETIZACAO-A-VERIFICAR-DEMONSTRADA`, `PRAZO-NAO-DEMONSTRADO-COM-DATA` e `TABELA-GENERICA-A-VERIFICAR` no e-mail ao parceiro (modelo com "**1. Descrição da empresa**").

Manter as tabelas de descrição da empresa, capacidade de monetização e distribuição das oportunidades. Descrever **todas** as oportunidades aprovadas por linha ou grupo apresentado, sua origem, valor e condição relevante. Relatar separadamente **todos** os riscos e as consequências documentadas na terceira seção. Respeitar classificação, escopo e percentuais. Apurar percentuais sobre o total identificado no cabeçalho da tabela. Em rascunho com divergência, distinguir o subtotal dos componentes anteriormente aprovados do total definitivo ainda em revisão. Identificar o pendente à parte na nota interna por ID, linha, valor, motivo e documento faltante.

Usar os indicadores disponíveis na fonte e identificar se são projeções, fluxos mensais, saldos ou valores já utilizados. Na seção 1, registrar o regime tributário e os períodos confirmados pelos documentos do cliente, distinguindo o regime da empresa do regime das contribuições. Informar lacunas a Diego. Na seção 4, solicitar os documentos pendentes e indicar a finalidade de cada pedido. Conferir o conteúdo e a quantidade de documentos nas relações que serão anexadas. Distinguir tese e oportunidade administrativa. Na seção 5, orientar o parceiro a apresentar o Sumário à empresa e solicitar a seleção das oportunidades, o preenchimento do campo de autorização do modelo e a devolução do Termo assinado. Vincular o início dos trabalhos aos itens autorizados e às pendências aplicáveis. Incluir pendência operacional no corpo quando útil ao destinatário; manter divergências de conferência e o contato faltante na nota a Diego. Preservar a voz de Diego, sem mencionar Evox ou presumir responsabilidades. Ao descrever uma tese, deixá-la fora do Termo.

Manter as cinco seções mesmo sem oportunidades ou antes da liberação. Identificar as lacunas pertinentes em cada seção. Preservar exatamente o encerramento do modelo. Salvar o texto em Markdown e gerar o HTML correspondente com tabelas no corpo por `scripts/md_para_html.py`. Fazer backup antes de sobrescrever. Entregar os dois arquivos (ver "Formatos de saída") e mostrar assunto e corpo completos para revisão de Diego. O envio cabe a Diego.

## Formatos de saída (contrato único; substitui as regras de 11/11 sobre apagar o `.md`)
- **Dois arquivos, sempre que o e-mail é previsto:** `E-mail Diagnóstico <CLIENTE>.html` (final; Diego copia e cola no e-mail) e `E-mail Diagnóstico <CLIENTE>.md` (texto-fonte editável, de onde o HTML é gerado). Os dois ficam direto em `2. Diagnóstico` do cliente, nunca em subpasta de análise.
- **Nenhum dos dois é apagado.** Antes de sobrescrever qualquer um, a versão anterior vai para `BAK`. Editar o texto é editar o `.md` e gerar o HTML de novo.
- Se Diego pedir expressamente só um formato, entregar esse e dizer qual não foi gerado.
- Antes de entregar, conferir que o `.html` e o `.md` têm o mesmo assunto, as mesmas tabelas e os mesmos valores.
- **O HTML final só sai com a conferência:** `python -I scripts/md_para_html.py "<E-mail.md>" --pacote "<versão do diagnóstico>" [--termo "<candidato>" --montagem "<montagem.json>"]` (roda `conferir_comunicacao.py`: estimada nunca como crédito confirmado, sem subtotal conjunto de estimativas, faixa de cobertura, Termo). Sem `--pacote`, só `--rascunho`, que marca o HTML como "RASCUNHO NÃO CONFERIDO — não enviar". Cobertura incompleta: assunto com "[PRELIMINAR — NÃO VALIDADO]" e faixa antes da seção 1. O `.md` continua sendo mantido.

## Regras do Diego (18/11/2026) — carteira, classificação e capacidade de monetização
- **Fonte dos textos e valores:** `carteira.json` e `carteira.md` da versão do diagnóstico (skill `diagnostico-tributario-consultas`, `scripts/carteira.py`). Toda oportunidade com valor aparece no e-mail, na ordem de prioridade da carteira.
- **Seis respostas por oportunidade,** em texto corrido e fácil: o que encontramos; quanto representa (e o que ficou fora do valor); por que existe o direito; como comprovamos; como se recupera e até quando; o que falta. O parceiro precisa conseguir explicar ao cliente sem abrir a planilha: explique cada documento citado como prova.
- **Classificação:** só "Pacificado" ou "Não pacificado". Não usar risco baixo, médio ou alto para oportunidade. A tabela de distribuição da seção 3 abre o total por essas duas classes; item não pacificado traz o prazo da ação.
- **Forma de monetizar por bloco:** para cada oportunidade, a via (abater na escrituração, compensar, restituir, retificar compensação em análise, ação judicial), o que precisa ser feito antes (retificações), a condição de que depende e o grupo de débito que absorve o crédito.
- **Capacidade de monetização (seção 2):** débitos federais declarados na DCTFWeb por grupo (Previdenciário; PIS e COFINS; IRRF e retenções na fonte; IRRF sobre JCP; IRPJ e CSLL), com total e média mensal, e a tabela líquida depois das deduções do próprio mês, com o quanto é quitado por DARF e por compensação. Gerar com `python -I scripts/capacidade_monetizacao.py "<pasta do cliente>"` (lê `1. Documentos/Dados/debitos_quitacao.json`; por padrão, os meses do ano mais recente). A capacidade real é a líquida; nunca apresentar só o bruto.
- **Teses judiciais:** para cada uma, a linha do quadro de teses do `carteira.md` (tese, processo localizado, situação, potencial, caminho de monetização, próxima ação). Sem ação localizada, dizer que a pesquisa não prova inexistência e o que ela não cobriu; pesquisa inconclusiva aparece como pendente.
- **Conferência final:** `python -I <skill diagnostico>/scripts/conferir_entrega.py "<versão>" --email "<E-mail.html>"` reprova e-mail que omite oportunidade, usa jargão interno ou classifica por risco.

## Regras do Diego (16/11/2026) — oportunidades estimadas
- Toda oportunidade registrada como `estimada` ou `a_apurar` em `achados.json` entra no e-mail, mesmo sem XML ou documento, logo após as aprovadas na seção 3, com o rótulo "estimada — pendente de validação" ou "identificada — valor a apurar". Gerar com `python -I scripts/estimadas_email.py "<versão>"` e colar os blocos nas seções 3 e 4.
- O total e a distribuição percentual da seção 3 usam só o total confirmado. Estimativas aparecem uma a uma. Itens que podem ser o mesmo crédito (fretes × DRE, IRRF × saldo negativo) são apresentados com essa ressalva e nunca somados.

## Reconciliação e prazos (2.3.9, a partir da caso de referência)
- **Nada some em silêncio.** O e-mail traz, pelo título, todo achado não cancelado do pacote final:
  - oportunidades aprovadas, estimadas e a apurar;
  - riscos, em bloco próprio, nunca numa tabela de oportunidades;
  - hipóteses juridicamente impedidas, segregadas, com valor teórico, fora de qualquer total.
- **Totais.** O bloco de totais usa a mesma totalização da carteira, do PF e da entrega: bruto, cada ajuste de sobreposição (com o título dos itens) e líquido.
- **Gere, não escreva.** Os blocos saem de `python -I scripts/estimadas_email.py "<versão>"`, incluindo totais, riscos, impedidas e "## Prazos em até 90 dias". Cole sem editar valores, títulos ou datas.
- **Conferência.** A conferência (`conferir_entrega.reconciliar_email`) reprova título ausente (`EMAIL-OMITE`) e líquido ausente (`EMAIL-TOTAL`).
- **Prazos só do pacote final.** A agenda sai só da carteira do pacote final: item com valor, data limite em até 90 dias da análise e a medida do próprio item.
  - Nunca reaproveite agenda de e-mail, entrega ou resumo anterior.
  - Competência ou trimestre sem item com valor é "prazo sem objeto" e reprova o 98.
  - A conferência vale para o e-mail e para o `saidas/98/resumo.md`.
- **Ao cliente vai o título do achado ou o Rótulo do Catálogo**, nunca chave interna com sublinhado.
- Para cada estimativa: o que encontramos, quanto pode representar (valor ou faixa), o efeito esperado (se for aumento de saldo escritural, dizer expressamente) e o que falta.
- Na seção 4, pedir por nota, período ou documento, dizendo o que será conferido em cada um (no CIAP: base e destaque no XML; destinação e baixa no controle do ativo; apropriação anterior na escrituração/E111).
- Estimativas ficam fora do Termo de Autorização até a confirmação técnica.

## Regras do Diego (15/11/2026)
- A seção 1 descreve a **atividade** (CNAE, tomadores principais, modelo da receita) e traz os **cenários do setor analisados** (alíquota zero, crédito presumido, regime cumulativo etc.), inclusive os que não se aplicam, com a base legal curta. Ler `contexto.md` em `2. Diagnóstico\_Análise das consultas` e `references/atividade.md` da skill `diagnostico-tributario-consultas`. Um cenário que gera risco (ex.: alíquota zero aplicada sem lastro) vai à seção de riscos, não só à descrição.

## Regras do Diego (11/11/2026)
- Local e formatos de saída: ver "Formatos de saída" acima. A regra de 11/11 de apagar o `.md` foi substituída em 16/11/2026 por manter os dois arquivos; o HTML continua sendo o que Diego copia e cola.
- Sempre mencionar o prazo prescricional de 60 meses ao citar o período analisado.
- Não listar limitações internas do diagnóstico (ex.: C175 sem item) na seção de documentos pendentes.
- O diagnóstico não é só de PIS/COFINS: o assunto e o texto usam "Diagnóstico Tributário"; tributos analisados sem oportunidade (ex.: IRPJ/CSLL) são citados como analisados, sem oportunidades.
- Tratar sempre a forma de monetização do crédito administrativo: cruzar o crédito líquido (oportunidades administrativas menos correções) com os DARF pagos do papel 101 (aba do tributo, "Pago em DARF" menos "já pedido") para dizer se há pagamentos para o pedido de restituição; informar quanto tem pagamento na própria competência, quanto vira saldo credor, o prazo de 5 anos do pagamento e a dependência da DCTF retificada.

## Regra do Diego (19/11/2026) — valor identificado × monetização
- Diferenciar sempre **valor identificado**, **valor com via de monetização demonstrada** e **prazo estimado de realização** (colunas geradas por `scripts/estimadas_email.py` a partir da carteira). Na seção 2, usar a média de débitos só para a parcela cuja absorção está demonstrada, informando a janela dos últimos 6 meses e a defasagem. Sem perspectiva demonstrada, dizer a via da carteira pelo nome e o que falta demonstrar; o prazo é a data limite da carteira (substituído em 28/11/2026: "prazo não demonstrado" só quando o item não tem data limite).
- Oportunidade registrada sem perspectiva de uso ("registrar e seguir") aparece na seção 3 com o motivo e a condição de retomada, não entra em soma apresentada como monetizável e não gera pedido na seção 4.


A estratégia de monetização é consolidada por tributo, a partir de estrategia_tributos.py e da seleção independente do canal e-mail. Não repetir via/prazo por item. Separar valor identificado, crédito tecnicamente confirmado, destinos alocados e contexto histórico. Documento específico pode deixar condicionada somente a parcela que depende dele. Não escrever conclusão favorável sem prova; não apresentar dados de exemplo como fatos.
