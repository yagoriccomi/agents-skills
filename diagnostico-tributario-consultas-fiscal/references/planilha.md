# Planilha do pool, evidência e fechamento

## Planilha

`Projeto NNN - <NOME> - Gestão de Ativos e Passivos - Planilha de Cálculo das Oportunidades e Riscos - <data>.xlsx`, em `2. Diagnóstico`. Abas: "Oportunidades e Riscos" (linhas 6 a 55), "Catálogo", "Instruções", "Identificação". O Catálogo tem senha: não contorne; o item vem do rótulo exato (`"PC-020 — Exclusão do ICMS Próprio da base de cálculo"`). Sem item óbvio, mostre ao Diego as opções (prefixos IRC-, IRP-, PC-, ICM-, IPI-, CLIENTE_910-) antes de gravar; item sem catálogo vai em texto livre (`escopo` e `base` no lote).

Itens usados nos casos: PC-020 (Tema 69), PC-055 (própria base), PC-130 (estoque de abertura), PC-030 (energia), PC-161 (receita omitida), IPI-006 (saldo credor), IPI-003 (atacadista), ICM-007 (SP matéria-prima), ICM-006 (CIAP SP), IRP-003 (IRRF IRPJ), IRC-102 (retenções), IRC-103 (divergência ECF × DCTF).

Colunas gravadas: B item, D tipo (Oportunidade/Risco), E esfera (Administrativo/Judicial), F Situação Identificada (um parágrafo executivo curto, sem detalhe de documento, com hiperlink para a aba), H valor (positivo), I grau (Baixo/Médio/Alto), J Recomendação.

## Padrão da evidência — registro → consulta → Sumário (09/11/2026)

O diagnóstico termina ao salvar o pacote da etapa A com `diagnosticar.py`. A montagem de evidências e Sumário (B/C) ocorre em uma execução posterior explícita de `apresentar.py`, consumindo uma versão concluída. Recortes e layout ficam na pasta do cliente. Consulte [o contrato e os comandos](fluxo-registro.md).

### A. Levantamento e decisão

- Ler cada consulta uma vez por versão, com `read_only` e cache local pela origem,
  aba, tamanho e mtime. Aplicar o corte de cinco anos pela competência antes de somar.
- Valor = linhas da consulta no recorte, menos exclusões documentadas. Registrar
  origem, filtros, exclusões por linha, PIS/COFINS separados, aprovado, diferença,
  causa e status em `achados.json`, fonte única dos valores.
- **Proibido linha de ajuste para fechar número. Diferença sem causa = pendente,
  fora do total.** Confrontar o bloco M antes de aprovar; na 024, descontar o efeito
  de M220/M620 só nos meses em que a base da consulta ainda contém o ICMS.
- Aprovar antes de gravar. IDs de origem são estáveis; numeração, agrupamento e
  cancelamento pertencem à apresentação/decisão. Um agrupamento soma os componentes
  aprovados em centavos, preserva as evidências individuais e não duplica o total.

### B. Evidência

- **Copiar a aba da própria consulta**, com suas dinâmicas e cortes; trocar sua
  fonte por uma tabela em base oculta interna, contendo só o recorte do achado.
  Não criar dinâmica substituta sobre a base. O duplo clique deve abrir o detalhe.
- Link “Voltar ao Sumário” no topo; nomes legíveis e cálculo ao lado por
  GETPIVOTDATA, sem amarrar à linha do total. Explicação, fundamento e direção
  ficam no Sumário, sem roteiro de execução para o cliente.
- Se a origem realmente não tem dinâmica, usar quadro ilustrativo com fórmulas,
  registros literais ou recorte oficial do documento. Não usar essa alternativa
  para substituir uma dinâmica que existe na consulta.
- Não levar uma coluna da base com o mesmo nome de um campo calculado da dinâmica.
  Ativar o destino antes de criar o PivotCache; identificar a cópia pela ActiveSheet,
  sem presumir que está depois da última aba; limpar vínculos e nomes externos.

### C. Sumário, Termo e prova

- Gerar as linhas somente do registro aprovado: **registro = evidência = Sumário**
  ao centavo. Sem correção de valor à mão; mudar o recorte/decisão e remontar.
- Alterar layout, texto ou agrupamento não reinicia a análise nem a etapa A.
  Cancelados saem das linhas, abas e Termo; ficam no histórico interno. Renumerar
  e refazer links sem perder a identidade das evidências.
- Texto, catálogo e base legal devem cobrir todos os componentes de um grupo.
  Atualizar o Termo mantendo fórmulas e escolhas autorizadas; tese judicial fica
  fora da autorização administrativa.
- Recusar o entregável com `~$`; trabalhar em candidato, fazer backup em `BAK/`
  antes de substituir e conferir que o oficial não mudou durante a montagem.
- Entregar só com **0 falha** em `scripts/conferir_evidencia.ps1`: arquivo fora da
  pasta, sem vínculos externos, fonte interna, atualização e duplo clique válidos.
  Conferir também fórmulas, links, Termo e apresentação em Excel/PDF.
- Capacidade de monetização preenchida; Termo visível e apontando para este arquivo;
  catálogo e painel muito ocultos; estrutura desprotegida para permitir detalhe.

`evidencia_base_interna.ps1` permanece como manutenção de bases já existentes;
não substitui o fluxo A/B/C nem cria licença para reconstruir consultas.

## Modelo antigo de evidência (não usar em abas novas)

Módulo `src/diagnostico_evidencia.py` (`montar(ws, dict, pasta=<2. Diagnóstico>)`). Campos: `tipo`, `numero`, `titulo`, `subtitulo`, `valor`, `oque`, `encontramos`, `porque`, `fazer`, `calculo`, `fonte`, `arquivo_origem`, `tabprefixo` (com letra: `Ev_O1`), `resumo` (`titulo`, `cab`, `rows`, `somar`), `detalhes` (lista de tabelas com `somar`). `resumo` exige `somar` (lista vazia se não somar). O módulo avisa quando o link da consulta de origem não pode ser criado (consulta não citada em `fonte`, de outro tributo, vazia, ausente ou duplicada); o aviso não impede gravar.

Aba por linha: `O<n> - <tema curto>` / `R<n> - <tema curto>`. Numeração O/R **contínua** na ordem das linhas, misturando tributos. Modelo de lote: `scripts/modelo_lote.py`.

## Evidência visual e recomendação sem roteiro (Diego, 04/11/2026)

A planilha é entregue ao cliente (e ao contador dele) para aprovar o serviço. Duas regras:

1. **Imagem do documento oficial, embaixo da tabela, na mesma aba (nunca aba nova).** Desde 08/11/2026 vale para as abas sem dinâmica; a aba com dinâmica prova pelo duplo clique. A tabela de números continua (valida a soma); a imagem amarra o achado: recorte do PDF baixado do e-CAC (PER/DCOMP, DCTFWeb, DARF, informe) ou linhas literais do SPED/ECD/ECF, com os valores em vermelho e o acumulado à vista quando o ponto é de soma. Meta: validar a linha em ~10 minutos. Nada de número desenhado que não esteja no documento.
   - `scripts/prova_credito.py "<1. Documentos>" <valor do crédito> saida.png`: folha de um crédito de PER/DCOMP (tabela de acumulado + recorte oficial de cada DCOMP; funciona para ressarcimento, pagamento indevido e retenção Lei 9.711). Cancelados não somam.
   - `pwsh -File scripts/embutir_imagens.ps1 -Planilha "<xlsx>" -Mapa mapa.json`: embute as imagens abaixo da última linha da aba (mapa: `[{"prefixo": "R1 ", "titulo": "EVIDÊNCIA VISUAL — …", "imagens": ["C:\…png"]}]`). Idempotente, backup em `BAK\`, recusa `~$`.
   - O print da tela "Consulta Processamento" do e-CAC só o Diego tira (login gov.br dele); até lá, os PDFs oficiais mostram os mesmos números.
2. **Sem passo a passo.** Recomendação em uma frase de direção; o campo `fazer` do módulo de evidência (rótulo "O QUE FAZER" na aba) fica curto ou vazio. O detalhamento de execução vai para o Pendências.md e para o parecer interno, nunca para a planilha.

## Gravar

`pwsh -File scripts/gravar_pool_local.ps1 -Planilha "<xlsx>" -Lote lote.json -Evidencias ev.xlsx`. Lote: `{"evs": [{"nome": ...}], "linhas": [{"item", "tipo", "esfera", "sit", "valor", "risco", "rec", "ev"}], "periodo": opcional}`. Recusa se houver `~$` ao lado da planilha; faz backup em `BAK\`; atualiza a linha do mesmo item + aba, senão usa a primeira linha vazia. Para renumerar: restaurar o modelo vazio (backup mais antigo) e regravar tudo.

## Pendências.md

Cabeçalho com perfil e Situação Fiscal; seções **A conferir** (tabela: tema, valor, por que não virou linha, o que falta), **Consultas a gerar/processar no MA**, **Documentos que faltam**, **Verificações que fecharam sem achado**, **Sugestões de regra**, **Gravado na planilha**. Não liste a revisão independente como pendente.

## E-mail

Skill `email-diagnostico-tributario-fiscal`: modelo em 5 tópicos (empresa, capacidade de monetização, oportunidades administrativas × tese, forma de monetização, termo). Valores do e-mail = valores da planilha. Administrativa = risco Baixo/Médio de documento; tese = Alto/judicial (fica fora do Termo). Risco ganha parágrafo próprio. Média mensal de débitos federais = declarado na DCTFWeb nos meses de 2026 ÷ meses. Salvar `.md` na pasta `2. Diagnóstico`, gerar `.html` com `md_para_html.py` e enviar o HTML ao Diego (SendUserFile).
