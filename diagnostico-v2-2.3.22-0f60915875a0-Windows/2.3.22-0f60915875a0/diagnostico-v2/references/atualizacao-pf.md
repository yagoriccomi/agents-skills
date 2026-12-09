# Atualização de uma carteira existente

Este procedimento vale para empresas antigas e novas. A versão da skill não substitui a prova por apontamento.
A publicação exige conciliação financeira vinculada às fontes e ao pacote. Se estiver ausente ou vencida, sinalize a atualização material. Aplicar atualizações persiste a conciliação sem reabrir o diagnóstico. A homologação da metodologia não autoriza publicação nem gravação no RADAR.

## Arquivos da empresa

Aplique a uma empresa por vez. Abra pelo painel publicado com `--atualizar`. Na retomada pelo supervisor,
registre a migração com `--migrar-versao` também quando mudar somente o hash da publicação.
A rotina `arquivos_producao.organizar` transfere somente saídas conhecidas da skill para
`2. Diagnóstico/_Análise das consultas`. Mantenha ali bases, investigações, memórias, conciliações,
auditorias, tickets, logs, métricas, aprovações, controles, fontes WGM e certificados.
Referências antigas são resolvidas na leitura. Não edite documentos assinados nem mova modelos,
originais, consultas ou controles do BAT. Em conflito, interrompa e preserve ambas as origens.

A seleção comercial reutiliza as evidências persistidas, sem IA. Gere em área temporária interna.
Após o controle de qualidade, mantenha a revisão em `Execucoes PF/apresentacoes` dentro da análise.
No SK, use o nome comercial do Sumário conforme o modelo e o importador. No Pool, siga o [modelo original do Pool](../sumario/LEIA.md#modelo-de-importação-do-pool-tributário), com o nome e a extensão exatos do arquivo do projeto. O e-mail, quando solicitado, segue o nome comercial da empresa. Preserve a distinção entre preenchimento interno e entrega certificada.
Confira nomes, diretório e hashes finais no certificado. Se falhar, preserve a última entrega válida.

## Liberação da produção

1. Resolva uma única pasta pelo cliente da sessão, diretório e identificação do pacote. Se houver ambiguidade,
   peça só o identificador necessário. Não escolha pelo arquivo mais recente entre empresas.
2. Use a junção local de diagnostico-v2 do ambiente nativo. Confirme que Claude e Codex resolvem para a mesma
   publicação, incluindo versão, commit e hash no publicacao.json. Não execute o gerador do snapshot antigo,
   atalho congelado ou código do cliente. Feche apenas o painel ocioso daquela empresa se estiver desatualizado.
3. Carteira concluída ou aguardando decisão: execute internamente, a partir da skill vigente,
   `python -I -X utf8 painel/painel-carteira.py --pasta "<2. Diagnóstico>" --atualizar`.
   O painel verifica a publicação, atualiza a carteira localmente e mostra os impedimentos.
   Para painel vigente já aberto, use Aplicar atualizações. Não marque como pronto sem prova do pacote.
   Se faltar carteira ou houver tickets indispensáveis pendentes, informe a fronteira. Retome apenas no escopo
   autorizado com o supervisor nativo e orçamento existente. Não use o painel para migrar tickets.
4. A cobre apresentação, classificação, grupos, ordem, numeração, formatos e evidências. B cobre conciliação
   e cálculo. Execute ambas com Python e dados disponíveis. C exige juízo só sobre os IDs e dependências sem
   prova suficiente. Não despache automaticamente. Preserve aceites, decisões e exclusões. Reaproveite o
   demonstrativo WGM do pacote quando validado. Se ausente, conserve a referência técnica em cada impedimento
   WGM após confrontar base, memória, fórmula e carteira. O fechamento e a atualização materializam
   os confrontos sustentados no modelo oficial. O recorte analítico deve trazer medidas independentes
   de apuração original e revista e a diferença tributária, além de período, operação e documento aplicáveis.
   Quando a consulta não trouxer esses campos nativamente, registre na investigação as colunas
   "Apuração original", "Apuração revista" e "Diferença tributária" na mesma unidade.
   Não derive uma apuração do valor esperado do cartão. Identifique a origem e preserve a memória.
   O Excel apenas projeta a demonstração. Pendências de implementação ficam na recomendação.
   Uma conferência técnica parcial fica restrita à análise, sem índice de liberação. O vínculo não substitui a pasta técnica WGM
   conferida nem autoriza congelar uma apresentação antiga sem o confronto. Não reconstrua em lote.
   Recupere o grupo de riscos somente quando o livro conferido e o mapa de origens coincidirem com
   o pacote e com os IDs das linhas. IOF permanece identificado no ponto e integra Outros na grade.
   Para oportunidades com rótulo de contribuição herdado, confronte família e título do achado.
   Não conclua pacificação a partir do grau de risco nem classifique guias mistas como PIS/COFINS.
   Para presunção documentada em P200/P400, distinguir o ajuste de base do uso de prejuízo. Para adição
   específica M350 com registro na Parte B, conciliar a conta e a reversão em lacs, os trimestres e os
   pagamentos na conciliação outro, com justificativa e base_sha256. Manter o controle integral quando
   houver prejuízo, base negativa ou operação mista.
5. Após seleção, use as evidências conferidas da publicação. No SK, exija o modelo de oito colunas. No Pool,
   preserve a grade de dez colunas, as abas originais e o nome do modelo do projeto. Nos dois canais,
   preserve a ordem de oportunidades e riscos, a prova por ponto e a comunicação de recuperação e regularização. Confirme os arquivos e o certificado em
   `_revisao/certificado.json`. Confira os hashes antes de reutilizar. Uma prévia RADAR não libera gravação.
   Não envie e-mail, transmita declarações ou trate homologação de software como aprovação tributária.

## Abertura e aplicação

1. Para uma entrega concluída, abra somente a empresa solicitada no painel da publicação canônica vigente.
   Use o painel/painel-carteira.py dessa skill com --pasta apontando para a pasta 2. Diagnóstico e --skill para a skill vigente.
   Um atalho antigo pode apontar para uma cópia congelada. Ao aplicar pela publicação instalada, o painel guarda
   uma cópia do atalho padrão e vincula a abertura seguinte à junção canônica. Preserve atalhos personalizados.
2. Leia a versão de origem, o pacote, a data da aplicação e as pendências no cabeçalho. A abertura é de consulta.
   Use **Aplicar atualizações** apenas na empresa selecionada. O painel reavalia as regras cujas entradas mudaram,
   mantém as demais e guarda a carteira anterior em revisoes_incrementais, identificada pelo hash.
3. Trate só o recorte indicado e suas dependências. Confira a fonte, a memória, o aproveitamento anterior,
   a conclusão e a recomendação. Use as rotinas originais e os arquivos já existentes.
   Uma memória antiga sem prova da nova regra não atesta o recálculo. Para julgamento, registre no julgamento.json
   em carteira por ID a conciliacao com tipo, fontes e resultados de [conciliação](conciliacao-evidencias.md).
   Em um cartão com duas regras, acrescente a segunda prova em `conciliacoes[id_da_regra]`, com tipo e campos próprios.
   Use `enquadramento_comercial` com grupo, fonte (SHA-256 do livro) e motivo para diferença de grupo.
   Na divergência de valor, registre `ajuste_comercial` na origem responsável com anterior, revisto, fonte e motivo.
   Exija decisão vinculada ao ajuste. Um descarte só fica fora da apresentação com provas arquivadas íntegras.
   Para IRPJ e CSLL no mesmo cartão, indique ambos em `tributos` e o uso anterior por tributo em `uso_anterior`.
   Confronte os pagamentos com a apuração e os encargos por código, trimestre e tributo.
   Para recálculo, vincule base_sha256 à base efetiva. Para mudança de valor, forneça situação, recomendação
   e valores_por_parcela se houver mais de uma parcela. Atualize o pacote vinculado pelo processo autorizado de revisão.
   Quando as provas faltarem, indique a lacuna e conserve o valor anterior, sem inferir zero ou pacificação.

Para retenção previdenciária ou IRRF vinculado ao IRPJ, registrar em `julgamento.json` a
`classificacao_financeira` por origem, com grupo, tributo, natureza, fundamento e SHA-256 da base aceita.
Preservar a classificação original na trilha. A retenção a deduzir não prova saldo negativo, restituição
ou disponibilidade. Conservar a guia com PA marcador de janeiro de 1980 e excluí-la da absorção e dos usos.
Um saldo analítico sem correspondência na situação fiscal não comprova exigibilidade.

Ao encontrar reinício da cadeia 1100/1500, confrontar saldo declarado, créditos e descontos acumulados
por tributo. Exigir mapa de usos, reservas, pedidos e compensações antes de projetar o desembolso.
No M350, distinguir adição vinculada a uma conta da Parte B de utilização de prejuízo ou base negativa.
Conferir ECD, pagamento e eventual reversão da adição. Na presença de prejuízo, manter o recálculo do estoque.
Para legado, conferir cada diferença contra medidas independentes na base assinada. Preservar as duas
provas de cada descarte. A conciliação técnica por si só não autoriza a certificação do livro WGM.
4. Reaplique para conferir somente as pendências que mudaram. O painel exige nova decisão para o cartão cujo valor
   ou conclusão mudou. Descartes, canais e histórico dos demais continuam válidos. Gere somente após a liberação
   dos controles de atualização, cobertura e aprovação comercial. Uma entrega anterior não demonstra conformidade atual.
5. Um inventário autorizado é somente leitura. Nunca aplique atualizações em lote. Não reinicie o diagnóstico, BAT, conversão, auditorias ou tickets.
   A atualização em Python não despacha IA. Se uma análise autorizada exigir julgamento, preserve a assinatura
   nativa, orçamento, reservas e concorrência. Não troque de fornecedor.

## Cada melhoria passa a valer também para o acervo

- Na mesma alteração do componente, registre em [melhorias_pf.json](melhorias_pf.json) a regra anterior e a nova,
  componente, famílias, critério, ação, materialidade e revisão crescente. Use família específica ou critério
  verificável. Um código sem tratamento deve impedir a atualização. Não use exceções por empresa.
- Implemente a condição de aplicação, entradas assinadas, efeito e respectiva prova em scripts/atualizacao_pf.py
  e nas rotinas existentes. Inclua dependências explícitas e sobreposições. Reutilize a fórmula da memória conferida.
  Em teses, informe tese_consolidacao e recortes_consolidados com chaves disjuntas quando a competência não bastar.
  Não agrupe saldos alternativos ou tributos diferentes. Uma base ou memória trocada invalida o recibo correspondente.
- Comece em em_validacao. Valide uma cópia isolada de carteira antiga, uma entrada nova, reaplicação sem mudanças,
  mudança material, caso sem prova e controle negativo. O modo ensaio=True fica bloqueado permanentemente para entrega.
  O painel normal nunca ativa regras em avaliação. Só após aprovação mude o estado para homologada, incremente a revisão
  e teste o mesmo recorte novamente. Não altere versões fixadas ou comprovantes de aceite para dispensar a validação.
- A montagem SK e Pool usa o mesmo confronto para crédito escritural conciliado. Os filtros da dinâmica não
  substituem o valor da carteira. Confirme a soma, o detalhe nativo e o contrato de importação antes de promover.
  Quando não houver comparação demonstrável, deixe a evidência pendente até haver prova adequada ao tipo do ponto.
