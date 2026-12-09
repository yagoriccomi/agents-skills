# Fluxo por empresa — detalhe de cada etapa

## 1. Inventário (duas fontes, nesta ordem)

1. **Pasta do cliente** (`P:\1. Diagnostico Tributário - pool\<NOME> - <NNN>`): `1. Documentos\ReceitaBX` (SPEDs), `1. Documentos\E-CAC` (DCTF, DCTF Web, Pagamentos, PERDCOMP, Informe de Rendimento, Situação Fiscal, e-processo, Cadin), `2. Diagnóstico` (consultas do MA, `ICMS e IPI`, `IRPJ e CSLL`, `consultas vazias`, `BAK`).
2. **Central** (`%LOCALAPPDATA%\CeCAC\clientes\<CNPJ> - <Nome>\output`). O nome da pasta **não pode terminar em ponto** ("LTDA." vira "LTDA", porque o Win32 corta o ponto e quebra os scripts de Python). Há clientes que nunca rodaram pela Central; nesse caso tudo vem da pasta do cliente.

Pontos a registrar no inventário: meses de EFD ICMS-IPI × EFD-Contribuições (a competência que só tem uma das duas sai das consultas de cruzamento); ECD/ECF por ano; arquivos com nome fora do padrão (`(1)`); SPEDs em subpastas; consultas ausentes × vazias × brutas; planilha do projeto (vazia?); cadastro da empresa na Central (id, porta, `pasta_cliente`).

Consultas padrão do pool: 003, 004/005, 010, 011, 012, 013, 014, 015, 017, 021 (909), 024 (680), 031, 073 (IPI 005), 079, 081 (IPI 071), 082, 085, 098/100/101 (Central), e em `ICMS e IPI` 006, 009, 034–058; em `IRPJ e CSLL` 007/008, 030, 067, 068, 071, 074. A 092 foi dispensada pelo Diego. Consulta vazia não falta: ela diz que o dado não existe (019/020 vazias confirmam que o Tema 69 está todo no C180/C185).

## 2. Central (autorizada permanentemente pelo Diego em 15/11/2026: rode sem perguntar quando 098/100/101 faltarem)

- Copiar o E-CAC para `output\` (`DCTF`, `DCTF Web`, `Informe de Rendimento`, `PERDCOMP`, `Pagamentos`, `Situacao Fiscal`).
- `dctf_dec_exportar.js` (DCTF `.dec` → JSON), `perdcomp:saldo` (papel 100, lê DARF dos comprovantes), `debitos:quitacao` (101), `retencoes:fonte` (098), todos com `EMPRESA_CNPJ` e `CLIENTE_PASTA`.
- O localizador de SPEDs da Central desce só 3 níveis e não reconhece `(1)` no nome: com ReceitaBX em subpastas (Escrituração, Escrituração Fiscal Digital, Escrituração Contábil Digital), monte uma pasta temporária com todos os SPEDs e rode a 101 e a 098 com `CLIENTE_PASTA` apontando para ela; depois copie os papéis para `2. Diagnóstico` com o nome do pool. O informe em UTF-8 faz a 098 falhar ("sem Informe"): converta a cópia da Central para latin-1.
- A API da Central exige a sessão da página para alterar dados (o PATCH de `pasta_cliente` recusa); peça ao Diego para cadastrar a pasta no botão da tela.

## 3. Portões

- **Regime (003).** Faixas por mês. "3 - Não-cumulativo e Cumulativo" conta como não cumulativo. O 0110 pode estar errado: conferir com a forma de tributação da ECF e com os códigos da DCTF (8109/2172 = cumulativo; 6912/5856 = não cumulativo).
- **Virada de regime.** Cumulativo → não cumulativo: crédito presumido do estoque de abertura (F150) e, a partir do mês da virada, as frentes de crédito. Lucro Presumido → Lucro Real: IRPJ 0220 e CSLL 6012 na Situação Fiscal.
- **Forma de tributação (071).** Presumido = sem prejuízo, JCP, PAT, subvenção. Real = abre tudo.
- **Regime: cruze quatro fontes por trimestre** (0110/003, ECF 0010/071, apuração das EFD-Contribuições M200/M600 e códigos da DCTF/DCTFWeb) e registre a decisão em `contexto.md`. Divergência entre elas (ex.: 0110 "ambos" sem receita não cumulativa; ECF "3 – Presumido/Real" no mesmo ano) é achado, não detalhe: a forma de tributação é irretratável no ano-calendário.
- **Situação Fiscal.** Certidão (validade), parcelamentos e valor suspenso, inscrições em DAU (3623-CLT é multa trabalhista), processos em manifestação de inconformidade (DCOMP não homologada), Cadin.

## 4. Teses de saída

- **Tema 69** (909): rode `scripts/tema69_desconto.py`. Se o desconto da NF é o ICMS rateado, a exclusão já foi feita; só entra o período em que a empresa **deixou de excluir**. Resíduo imaterial não vira linha.
- **024 (PIS/COFINS na própria base):** tese judicial não pacificada (Tema 1.067), grau Alto (PC-055), natureza `nao_pacificado`, fora do subtotal administrativo executável. **Selic (ADR 0001, `docs/adr/0001-selic-na-024.md`, decisão definitiva do Diego, 29/11/2026):** só sobre o indébito de pagamento efetivo (DARF), do marco legal; a mera recomposição de crédito escritural não leva Selic; a parcela extinta por PER/DCOMP preserva o tratamento do crédito de origem, sem outra atualização; o pagamento posterior absorvido pelo saldo recomposto é indébito com a Selic dele. `scripts/consulta_024.py` (roda no `preparar.py`) segrega, por tributo e competência: principal, Selic, indébito de pagamento (com a repercussão), recomposição escritural, DCOMP pela natureza da origem, parcelado, redução de débito não pago e a identificar. Valor da linha = `calculo.valor_principal` + `calculo.selic`, com a segregação em `calculo.segregacao_024`. O "Total a Recuperar" da Metodologia 01 não é reproduzido (fica como `valor_atualizado_pool`, só referência). Exceção só com fundamentação jurídica específica em `calculo.selic_excecao.fundamento`. Calcula sobre a base já sem ICMS quando a empresa exclui pelo desconto: não aplicar fator de sobreposição.
- **ICMS-ST (Tema 1.125):** antes de calcular, verificar se o ST já saiu da base (desconto, M220/M620, base menor que item − desconto na proporção do ST). Sem XML, o valor é prévia (Médio) e **o fluxo inclui gerar a relação das NF-e de compra a pedir ao cliente**: `python scripts/xml_compras_st.py "<cliente>"` (CFOP 1403/2403 por padrão; EFD ICMS-IPI, última transmissão do mês; tira as notas cujo XML já está em `1. Documentos\Xml`; grava em `2. Diagnóstico`, com aba por fornecedor para pedir em etapas). O ICMS-ST não vem da EFD (campo dos itens zerado): só do XML. Citar o arquivo no Pendências.
- **ISS na base (Tema 118/STF) — obrigatório:** `python scripts/iss_base.py "<pasta>"`. Última EFD-Contribuições de cada competência, A100 de saída e todos os A170; ISS informado (`VL_ISS`) vale; nota de CST misto recebe rateio proporcional (valor ESTIMADO, critério exposto); `VL_ISS` vazio vira pendência com prévia pela alíquota implícita do tomador; PIS e COFINS separados pelas alíquotas efetivas do item; efeito adicional à O1/024 = ISS × alíq. × (1 − alíq.). DRE 082 só confere (alíquota efetiva redonda = provisão, não prova). Reconcilia o parser com a linha A100 da 011 (F550 e F100 não têm nota). Resultado por competência em `iss_avaliacao.json`; `validar_iss.py` barra o diagnóstico sem ele.
- **011:** CST × regra fiscal, CFOP × item (ativo 5551 só se o item é de fato ativo), bonificação/doação, LC 224 (só o que está no DGT 2026).

## 5. Fase não cumulativa

Energia (012/015: notas só na EFD ICMS-IPI, base sem o ICMS, 9,25%), insumos (017), fretes (015), imobilizado (014), estoque de abertura (`scripts/estoque_abertura.py`: estoque contábil × 3,65% como prévia Médio; H005 zerada e F150 ausente confirmam). **Só o estado `OPORTUNIDADE_PREVIA` impresso na última linha gera oportunidade.** Série da 003 que já começa em regime 1 ou 3 (`SEM_PROVA_DE_VIRADA`), virada para o regime 3 (`PENDENTE_VALIDACAO_TRIBUTARIA`) e virada fora de janeiro sem estoque na data (`ESTOQUE_NA_DATA_NAO_LOCALIZADO`) ficam como pendência visível, sem valor no total; o estoque é o do dia anterior à virada, nunca o de 31/12 do mesmo ano por padrão. Base de crédito de 2026: conferir que o ICMS das entradas já foi excluído (item − ICMS ≈ base).

## 5b. Checagem obrigatória antes de qualquer "pago a maior", "indébito" ou saldo (Diego, 15/11/2026)

Oportunidade de pagamento a maior só vale depois de provar que **não foi pedida**:
1. **Cobertura do PER/DCOMP.** O inventário imprime o intervalo das transmissões coletadas. DARF arrecadado **depois da última transmissão coletada** é "não verificável": peça o Meu PER/DCOMP atualizado ao Diego e rode a 100 de novo. Não escreva "não há PER" quando o DARF é mais novo que a coleta.
2. **Busca direta.** Procure o número do DARF, a data de arrecadação e o valor nos PDFs de PER/DCOMP (crédito "Pagamento Indevido ou a Maior"), no `Mapeamento PerDcomps.xlsx` e na aba "Créditos pleiteados" da 100.
3. **Outras absorções.** DCTFWeb do período (créditos vinculados/compensações), débitos exigíveis na Situação Fiscal e DCOMPs que já consumiram o crédito (100, "Consumo por crédito": se o consumido passa do excesso, é risco, não oportunidade).
4. **Duplicidade.** Dois DARF para o mesmo tributo/PA (ex.: DARF da DCTFWeb e DARFs por tributo): confirme que o segundo não paga outro débito.
Sem 1 a 4 concluídos, a linha vai para "a conferir" (Pendências), nunca para o total de oportunidades.

## 6. IPI, IRPJ/CSLL, 100/101, ICMS

- **IPI (009):** saldo credor de IPI no último mês, líquido do que já foi escriturado em PER/DCOMP (ajuste 101), é oportunidade Baixo (IPI-006). 073: crédito de 50% do art. 227, só matéria-prima, fornecedor fora do Simples e sem CNAE de indústria; vem **depois** de processar a 073 no MA. 081 bruta: peça o processamento.
- **IRPJ/CSLL:** IRRF de aplicação não deduzido só é oportunidade se a receita financeira da ECF é compatível com o IRRF do informe (senão a conferir). ECF × DCTF × DARF: `scripts/ecf_dctf_darf.py`; DCTF declarando ~1/5 da ECF aparece em várias empresas e vira risco Alto (IRC-103).
- **101:** "débito exigível no SIEF" só vale contra a Situação Fiscal; parcelamento sem composição coletada explica quase tudo; "DARF pago a maior" de 12 é provavelmente o 13º (DCTFWeb Anual não coletada).
- **ICMS:** `scripts/icms_entradas_previa.py` calcula a prévia da 036 pela taxa histórica da própria empresa (teto 3,95% para Simples) e traz o regime do fornecedor das consultas 073/081 (a 001 só tem a própria empresa). CIAP: 040/055/056; sem G125/G130 e sem XML, só estimativa.

## 6a. Triagem de monetização (19/11/2026)

Antes de aprofundar qualquer frente: `carteira.<id>.perspectiva` (com os últimos 6 meses completos por tributo e via) + `python -I scripts/monetizacao.py triagem "<especificacao.json>"` (método em `investigacao.md`). Só o que sair "aprofundar" recebe investigação longa, subagente ou pedido ao cliente; "checagem pontual" começa pela verificação mais barata (apuração mensal × guias pagas antes de pedir XML); "registrar e seguir" fica na carteira e a frente para.

## 6b. Camada 2: investigação por famílias (18/11/2026)

As etapas 4 a 6 leem o que as consultas mostram. Antes de propor, percorra a matriz de famílias
(`scripts/familias.py propor`), que cobre o que nenhuma consulta mostra. Ordem que rende mais:

1. **Retenções sofridas** (`scripts/retencoes_efd.py "<pasta>"` para PIS/COFINS; 098 e informes para IRRF; Reinf e
   DCTFWeb para os 11%). Retido maior que deduzido, ou retenção em mês sem débito, é indício forte.
2. **Pago × declarado × compensado** (papéis 100 e 101 da Central): duplicidade, pagamento a maior, saldo de crédito
   reconhecido sem uso, pedido parado. Sempre com a checagem 5b.
3. **Saldos contábeis** de tributos a recuperar na ECD, por ano: de onde vêm e por que não foram usados.
4. **Efeitos em IRPJ/CSLL**: Selic de créditos tributada, exclusões não feitas, deduções e incentivos. Confira antes se o
   saldo negativo do ano ainda está em análise.
5. **Folha**, quando houver: rubricas, RAT/FAP por estabelecimento, regime, recolhimentos.
6. **Teses e benefícios do setor**: pesquisa com fonte e data; própria base e ISS só nos meses com tributo devido.
7. **Economia futura**: o que não se recupera do passado e vale daqui para frente, por ano, fora do total.

Cada hipótese segue o ciclo de `investigacao.md` até a via de recuperação. O resultado vai para `familias` e `carteira`
na especificação.

## 7–10. Proposta, gravação e fechamento

Veja `planilha.md` e `entrega-executiva.md`. A proposta tem: tabela das linhas (número, tema, valor, Pacificado ou Não pacificado, como se recupera e até quando), as dúvidas por linha, a lista "a conferir" e o que depende do Diego. O resumo final lista o gravado, o que fica em aberto e o que falta coletar. A revisão de fechamento (uma rodada, `revisao-independente.md`) é padrão; a auditoria completa dos SPEDs só quando o Diego pedir, e não se lista como pendente.
