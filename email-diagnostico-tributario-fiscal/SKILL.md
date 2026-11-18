---
name: email-diagnostico-tributario-fiscal
description: Redige o e-mail de Diego ao parceiro que indicou o cliente. Gera rascunho a partir do diagnóstico concluído e confere o Sumário definitivo antes de preparar a versão de encaminhamento em Markdown e HTML. Usar para redigir, revisar ou fechar o e-mail do diagnóstico e seus anexos.
---

# E-mail de diagnóstico ao parceiro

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

Usar `assets/modelo-email.md`, padrão RJF. Manter assunto, saudação, cinco seções numeradas e encerramento na ordem do modelo. Preencher exclusivamente com dados do diagnóstico do destinatário. Usar A/C com nome do parceiro, Prezados, e abertura com empresa, conclusão e documentos disponíveis.

Manter as tabelas de descrição da empresa, capacidade de monetização e distribuição das oportunidades. Descrever **todas** as oportunidades aprovadas por linha ou grupo apresentado, sua origem, valor e condição relevante. Relatar separadamente **todos** os riscos e as consequências documentadas na terceira seção. Respeitar classificação, escopo e percentuais. Apurar percentuais sobre o total identificado no cabeçalho da tabela. Em rascunho com divergência, distinguir o subtotal dos componentes anteriormente aprovados do total definitivo ainda em revisão. Identificar o pendente à parte na nota interna por ID, linha, valor, motivo e documento faltante.

Usar os indicadores disponíveis na fonte e identificar se são projeções, fluxos mensais, saldos ou valores já utilizados. Na seção 1, registrar o regime tributário e os períodos confirmados pelos documentos do cliente, distinguindo o regime da empresa do regime das contribuições. Informar lacunas a Diego. Na seção 4, solicitar os documentos pendentes e indicar a finalidade de cada pedido. Conferir o conteúdo e a quantidade de documentos nas relações que serão anexadas. Distinguir tese e oportunidade administrativa. Na seção 5, orientar o parceiro a apresentar o Sumário à empresa e solicitar a seleção das oportunidades, o preenchimento do campo de autorização do modelo e a devolução do Termo assinado. Vincular o início dos trabalhos aos itens autorizados e às pendências aplicáveis. Incluir pendência operacional no corpo quando útil ao destinatário; manter divergências de conferência e o contato faltante na nota a Diego. Preservar a voz de Diego, sem mencionar Evox ou presumir responsabilidades.

Manter as cinco seções mesmo sem oportunidades ou antes da liberação. Identificar as lacunas pertinentes em cada seção. Preservar exatamente o encerramento do modelo. Salvar o texto em Markdown e gerar o HTML correspondente com tabelas no corpo por `scripts/md_para_html.py`. Fazer backup antes de sobrescrever. Entregar os dois arquivos e mostrar assunto e corpo completos para revisão de Diego. O envio cabe a Diego.

## Regras do Diego (11/11/2026)
- Entregar só o `.html` (ele copia e cola); apagar o `.md` intermediário.
- Sempre mencionar o prazo prescricional de 60 meses ao citar o período analisado.
- Não listar limitações internas do diagnóstico (ex.: C175 sem item) na seção de documentos pendentes.
- O diagnóstico não é só de PIS/COFINS: o assunto e o texto usam "Diagnóstico Tributário"; tributos analisados sem oportunidade (ex.: IRPJ/CSLL) são citados como analisados, sem oportunidades.
- Tratar sempre a forma de monetização do crédito administrativo: cruzar o crédito líquido (oportunidades administrativas menos correções) com os DARF pagos do papel 101 (aba do tributo, "Pago em DARF" menos "já pedido") para dizer se há pagamentos para o pedido de restituição; informar quanto tem pagamento na própria competência, quanto vira saldo credor, o prazo de 5 anos do pagamento e a dependência da DCTF retificada.
