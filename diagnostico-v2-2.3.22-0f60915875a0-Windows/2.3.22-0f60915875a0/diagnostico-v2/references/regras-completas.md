<!-- GERADO por npm run skill:diagnostico a partir de docs/analise-tributaria-consultas.md. Não edite aqui. -->

# Análise tributária das consultas — regras

Processo construído com o Diego no piloto de 31/10–01/11/2026: cada consulta que o `.bat` do
Sistema MA gera na pasta do cliente (`2. Diagnóstico`) é analisada, cada achado é classificado
como **OPORTUNIDADE**, **RISCO** ou **A CONFERIR**, e o que o Diego aprova vai para o Sumário
Executivo do cliente com uma aba de evidência. A ordem, o que se olha e a regra de cada etapa
vêm do Diego; nada aqui é inferido. Este arquivo guarda só a **regra**; os números do piloto
ficam na pasta do cliente (`2. Diagnóstico\_Piloto análise das consultas\`), fora do Git.

## Princípios (valem para todas as etapas)

- **Fontes, nesta ordem:** pasta do cliente no servidor (`1. Documentos`, `2. Diagnóstico`) e a
  pasta da empresa na Central (`output/<CNPJ - Nome>`) — há clientes que nunca rodaram pela
  Central e têm tudo baixado só na pasta do cliente. Inventariar as duas antes de começar; só
  pedir coleta (abrir a porta do navegador na Central) para o que faltar nas duas.
- **Tudo fica salvo na pasta do cliente.** A pasta da Central é temporária: cálculos, evidências,
  scripts, pendências e a cópia do painel vão para `2. Diagnóstico` do cliente.

- **Nunca falso positivo em valor a recuperar.** Na dúvida, "a conferir" — não oportunidade.
- **Classificar e apontar; a conclusão é humana.** Propor as linhas ao Diego antes de gravar.
- **Na dúvida, pesquisar:** norma, código de ajuste, vigência, tese ou alíquota que não esteja
  clara → usar a skill `search` antes de concluir; citar as fontes na evidência.
- **Sem SELIC** nos valores do diagnóstico; a SELIC entra só no pedido (PER/DCOMP, restituição).
- **"A conferir"** vai para o painel e para as pendências; o Sumário recebe só oportunidade e
  risco aprovados.
- **Segunda verificação:** toda oportunidade procura o mesmo documento/item em outro registro
  ou natureza, para não gerar duplicidade; a ligação fica registrada na evidência.
- **Não somar achados que se sobrepõem** (ex.: indébito de um mês cuja sobra vem da exclusão do
  ICMS já feita × oportunidade de exclusão do ICMS do mesmo mês).
- **Conferir o pagamento real, não só a declaração:** uma "sobra" na ECF/EFD só é oportunidade
  depois de cruzar com DCTF/DCTFWeb e DARF (caso real: compensação de prejuízo "a menor" na ECF
  era, no DARF, compensação acima da trava — virou risco).
- **EFD-Contribuições não entregue ou zerada:** as notas do período não entram em nenhuma análise
  de crédito; entra como PENDÊNCIA com evidência da ausência. Oportunidades do mês são citadas na
  evidência da pendência, sem somar.
- **PIS/COFINS apurado × pago:** comparar o "a recolher" (M200/M600: apurado menos a retenção do
  F600) com o DARF, nunca a contribuição bruta (CLIENTE_040, 02/11/2026: o "apurado e não
  pago" de R$ 357 mil era a própria retenção). Em mês sem EFD, descontar a retenção pelo informe
  de rendimentos (papel 098) menos o F600 já escriturado.
- **Valor de risco sempre positivo** na coluna de valor da planilha (Diego, 02/11/2026); o tipo
  (Oportunidade/Risco) já dá o sentido.
- **Oportunidade e risco do mesmo mês são linhas separadas:** retenção não aproveitada = oportunidade;
  débito apurado na ECF e não declarado em DCTF, não pago e não parcelado = risco (a Receita não
  cobra porque não houve confissão). Sem abater um no outro.
- **Consulta que não veio não é "falta de consulta"** (Diego, 02/11/2026): pedir ao Diego para
  gerar no MA e esperar. Não montar substituto (cruzamento próprio dos SPEDs) nem buscar em outra
  fonte. Caso CLIENTE_011: o cruzamento provisório no lugar da 017 casava o item pelo número e contou
  como "sem crédito" itens já creditados — O1 caiu de R$ 6,6 mil para R$ 3,8 mil com a 017.
- **Prazo de 5 anos:** cortar a competência que já passou de 5 anos na data da análise, tanto para
  oportunidade (crédito extemporâneo) quanto para risco (decadência). Rever o corte quando a análise
  atravessa o mês (em 02/11/2026, 10/2021 saiu).
- **Valor imaterial sai** (Diego, 02/11/2026): achado de **até R$ 3.000,00** (crédito, tributo ou multa,
  sem SELIC), ou cujo custo de retificação passa do ganho, é encerrado no Pendências como "imaterial",
  sem linha nem "a conferir".
- **Item que o cliente não revende** escriturado com CFOP de revenda (flores num posto, por exemplo)
  é uso e consumo: fora da revenda sem crédito.

- **Regras confirmadas pelo Diego em 02/11/2026** (vindas dos postos e da CLIENTE_029): prazo de 5 anos também
  para risco; multa da EFD-Contribuições pelo art. 12, II, da Lei 8.218/1991; alcance da LC 224 pelo DGT;
  frete na compra de monofásico sem crédito em nenhuma via; ICMS/MG do leite (crédito ordinário, item
  ICM-143, Médio quando a base é consulta de terceiro); monetização do saldo credor de MG pelo art. 28 do
  Anexo III; IPI na indústria de alimentos (suspensão do art. 29 da Lei 10.637/2002; 071 só vira
  oportunidade depois da checagem com a 072); e-mail com lista própria de riscos quando pesam mais;
  painel padrão; inventário da saída da ST como orientação, sem linha.

## Revisão independente — só quando o Diego pedir

Não é etapa padrão (Diego, 02/11/2026): só nos clientes que ele indicar, os de mais operação. Nesses,
um revisor "auditor da Receita" refaz o trabalho só com os SPEDs do ReceitaNetBX e devolve parecer +
divergências, tratadas com o Diego; as divergências servem para refinar estas regras.

## Antes de iniciar — alinhar os períodos (Diego, 01/11/2026)

Comparar as competências da EFD ICMS-IPI com as da EFD-Contribuições (ReceitaNetBX). Competência
que só tem EFD ICMS — tipicamente o último mês, cuja EFD-Contribuições ainda não venceu — sai de
**todas as consultas de cruzamento** (017/865, 015/870, 013/025, 901/904, ICMS-ST, compras SN…):
sem a EFD-Contribuições, tudo do mês aparece como "não escriturado" e vira oportunidade falsa. O
período de análise é a interseção das duas séries; registrar no painel qual mês ficou de fora.

## Portões

| Portão | Consulta | Regra |
|--------|----------|-------|
| Regime PIS/COFINS | 003 (0110) | Crédito só nas competências não-cumulativas ("3 - Não-cumulativo e Cumulativo" conta como não-cumulativo). Transição cumulativo/Simples → não-cumulativo: crédito presumido do estoque de abertura (F150). Basta o período que o `.bat` trouxe. **O 0110 pode estar errado** (entregue zerado ou com o regime velho): conferir pela forma de tributação da ECF (Lucro Real = não cumulativo desde 01/01) e pelos códigos da DCTF (8109/2172 = cumulativo; 6912/5856 = não cumulativo). Caso: CLIENTE_040, 01/2024 com 0110 cumulativo e DCTF não cumulativa. |
| Perfil | 004/005 | Sem valor: faturamento médio, % de saída não tributada, saldo credor. |
| Atividade | Situação Fiscal, cabeçalho das consultas, 011 | CNAE e tomadores antes de qualquer consulta (`atividade.md`). Cenários setoriais (alíquota zero, crédito presumido) entram como "aplica / não aplica" no Sumário e no e-mail. |
| Forma de tributação IRPJ/CSLL | 071 (ECF 0010) | Lucro Real trimestral/anual define prejuízo, JCP, subvenção, saldo negativo. |
| Situação fiscal | RSF (Central) | Processos (multa isolada), débitos exigíveis, parcelamentos, inscrições, histórico do Simples. |

## PIS/COFINS — entradas (créditos)

**010 — mapa dos créditos.**
1. Fechamento: base da "Visão Geral" (Soma de Vlr Base Cálculo Cofins) = "Base de Cálculo dos
   Créditos do Período" da 004/005; ajustar o filtro até bater. Aceita até 0,5% da base ou
   R$ 100; acima disso, parar e investigar antes de seguir.
2. Cada registro tem consulta própria do que não foi aproveitado: C100 → 017/865; C500 → 012;
   D100 → 015. A 010 não gera valor; mapeia.
3. Separar períodos **individualizados** (C100/C170) dos **consolidados** (C190/C195): o
   cruzamento chave a chave (017) só funciona no individualizado.

**010 — crédito indevido pela regra fiscal** (coluna "Regras Fiscais" da Master de NCM, CST 50–56):
- **70 monofásico:** crédito só em natureza insumo (02); revenda (01)/devolução (12) → RISCO.
- **73 alíquota zero:** crédito só se o fornecedor estava no Simples na data da compra (001);
  fora do Simples → RISCO. Firme sem opção registrada; Condicionado com opção fora da data.
- **75 ST:** crédito indevido, junto com os monofásicos.
- Regra composta/"AMBIGUO": ler o item e reclassificar. Regra vazia: atualizar na Master ([RF]
  do Processar NCM) ou na lista de exceções do cliente. Na dúvida se é 70, tabela 4.3.10 do SPED.
- Produto que a empresa não revende (combustível, autopeças, pneus) declarado como revenda:
  insumo da frota própria, **crédito bom**; em empresa comercial, citar na evidência o risco da
  Súmula CARF 234 (comércio sem insumo).
- Bebidas frias (2202.10.00, 2202.91.00, 2202.99.00, 2203.00.00, exceto lácteas) = **70**:
  crédito tomado vira linha própria de tese (risco Alto), fora do crédito indevido.

**010 — ICMS na base do crédito.** Até 04/2023 o ICMS podia compor a base; se a empresa tirou
antes, ICMS × 9,25% é oportunidade. A partir de 05/2023 (Lei 14.592/2023), ICMS não excluído da
base → RISCO (conferir antes ajuste de redução M110/M510): individualizado item a item (Firme);
consolidado pelo ICMS da 074 rateado (Condicionado). Tirar o que já está em outros riscos.

**015 — fretes (870).** Cada linha → OPORTUNIDADE; base = valor − ICMS a partir de 05/2023;
segunda verificação na 010. Pelo prestador:
- transportadora no regime normal: crédito ordinário, 9,25%;
- transportador autônomo pessoa física ou transportadora do Simples Nacional: crédito presumido de
  75% das alíquotas = **6,9375%** (PIS 1,2375% + COFINS 5,70%) sobre o valor pago pelo serviço —
  não sobre os 20% da base do INSS (art. 3º, §§ 19 e 20, da Lei 10.833/2003, redação da Lei
  14.440/2022). Para comércio e indústria vale a partir da promulgação (22/12/2022); antes, só
  para empresa de transporte de cargas; 09–11/2022 validar caso a caso.
- Pedágio, reembolso, retenções e ICMS do CT-e: conferir à parte; não presumir que integram a base.
- **Exceção — frete na compra de bem monofásico** (combustível, autopeça, medicamento): não gera
  crédito em nenhuma via; sem distinção que reabra a tese, registrar como hipótese juridicamente impedida com o valor
  teórico (Diego, 25/11/2026). O frete por conta do comprador é custo de aquisição (art. 13 do DL
  1.598/1977) e cai no Tema 1.093 do STJ; a 1ª Seção unificou as Turmas no EREsp 1.691.475/RJ (DJe
  04/03/2024, paradigma REsp 1.632.310/RS, de combustíveis). CARF favorável (3401-012.023/025 de 2023,
  CSRF 9303-011.551) é de distribuidora e não vincula. Crédito já tomado sobre esse frete → RISCO Alto.
  Para confirmar sem CT-e: modalidade do frete (C100 IND_FRT) das compras — distribuidora com 1
  (por conta do destinatário) e lubrificante com 0 (por conta do emitente).

**014 + 082 — imobilizado.** 014 mostra compra de imobilizado e se houve crédito. Diferença entre
o crédito (F120/F130) e a depreciação contábil (082) **não é risco**.

**082 × 010 × 012 — energia.** Só oportunidade se a energia aparece na 012 (documento) sem
crédito (notas só na EFD ICMS-IPI, no período não cumulativo: base = valor − ICMS destacado, × 9,25%); só na ECF, a conta pode não estar em nome da empresa → não entra. Comparar só o período
em comum.

**013 — serviços (025).** Mesmo critério da 017 para A100/A170; sem CPF; insumo em atividade
comercial = risco Alto (Súmula CARF 234).

**082 × 010 × 085 — aluguel.** Concilie DRE, razão e F100 com contrato, beneficiários, quinhões e pagamentos.
Só teste crédito sobre a parcela de PJ locadora em nome próprio. Imobiliária ou guia 3208 isolada não define o locador.
Aplique a [regra de IRRF e crédito por beneficiário](conciliacao-evidencias.md#irrf-sobre-aluguel-de-imóvel-pago-por-pj).

**F150 — estoque de abertura.** H005 de 31/12 da transição, sem a parte sem direito a crédito,
× 3,65% em 12 parcelas. Sem F150 na transição → oportunidade. Com F150, conferir sempre com o
H005: diferença acima de 5% → "a conferir".

**Bloco F × razão.** Todo crédito em F100/F120/F130 confere conta e item no razão (085) para
achar crédito sem lastro. Depreciação lançada no próprio controle não é risco; lançamento com a
própria empresa como participante, sim.

**017 — revenda e insumos (865).**
- Segunda verificação = coluna `situacao`: "Somente EFD-ICMS/IPI" não foi lançada na EFD-
  Contribuições (não procurar duplicidade por descrição); só sai "Informado EFD-Contribuições
  C/ Crédito".
- Só o período individualizado da 010 (consolidado ou zerado gera falso positivo).
- Pessoa física: em regra não gera crédito (art. 3º, § 3º, e § 2º, I, das Leis 10.637/2002 e
  10.833/2003) — mercadoria, matéria-prima, serviço de autônomo, mão de obra e aluguel de PF não
  entram. Exceções: frete de transportador autônomo (crédito presumido, ver 015) e aquisição de
  produtor rural PF por agroindústria (crédito presumido do art. 8º da Lei 10.925/2004 — conforme
  produto, NCM e atividade; nunca automático). Documento (RPA, nota avulsa, nota de produtor) não
  cria o crédito sozinho.
- Graus: revenda e devolução = Baixo; insumo em atividade comercial = Alto.
- **REPORTO (tese):** item 73 de fornecedor fora do Simples, sem crédito, revenda/insumo →
  oportunidade risco Alto (art. 17 da Lei 11.033/2004), em aba "5. REPORTO" dentro da 017.

## PIS/COFINS — créditos pela DRE × EFD (consulta 096 "Análise DRE x Créditos")

Busca despesa com direito a crédito que não foi creditada, partindo da contabilidade. Montagem
(modelo CLIENTE_040, 02/11/2026; aba "0. Roteiro" do próprio arquivo tem as 11 etapas):
- **Fontes:** DRE por trimestre (ECF K355/K356, consulta 082), créditos da EFD-Contribuições (010/037,
  só CST com direito a crédito, CFOP que credita, sem registro duplicado e sem PF), ajustes
  (M110/M510/M220/M620, base = ajuste ÷ alíquota do ajuste), M500 e o **razão da ECD (085)**.
- **Fluxo:** (0) período = interseção da DRE com a EFD e regime pela ECF/DCTF → (1) classificar as
  contas da DRE → (2) risco → (3) natureza do crédito → (4) base apropriada → (5) ajustes → (6)
  comparativo por grupo de natureza × ano (potencial DRE − EFD − ajustes = gap; crédito = gap ×
  9,25%, ou 6,94% na subcontratação de transporte; gap só positivo por ano, ano decaído fora) →
  (7) confronto por família (DRE × 037 × ajustes × razão) → (8) razão → (9) consignar só o material
  → (10) amarrações.
- **O gap é um teto.** Oportunidade é a parcela que o razão confirma. Gap negativo (EFD acima da
  DRE) não é "reclassificação" por definição: material e recorrente = indício de crédito indevido
  (CLIENTE_040: F100 de serviços de terceiros com base de R$ 30,4 mi contra R$ 10,1 mi na DRE).
- **Amarrações antes da análise** (tolerância R$ 1.000): DRE × razão sem encerramento por ano; M500 ×
  037 × ajustes; 037 × apuração mês a mês. Se não fechar, o gap pode ser só fonte incompleta.

**Classificação das contas da DRE: SIM, NÃO ou DEPENDENTE (Diego, 02/11/2026).**
- O dicionário de palavras-chave (aba "Dicionário", regras em ordem, exclusões primeiro) é só uma
  **sugestão inicial**. Antes de usar o resultado, **revisar e completar o dicionário com base na
  empresa que está sendo analisada**: CNAE e atividade real, setor, regime e o que o cliente
  contabiliza em cada conta. A sugestão não substitui essa revisão.
- Três valores, não dois: **SIM** (crédito previsto), **NÃO** (sem crédito) e **DEPENDENTE** (o direito
  depende da atividade da empresa, do fornecedor ou de prova). Conta que o dicionário não casa
  (nome sem acento, abreviação, "sem regra") é revisada à mão, nunca fica de fora em silêncio.
- Exemplos de DEPENDENTE: vale-transporte, vale-refeição/alimentação, refeições e uniforme (só
  geram crédito para quem presta serviço de limpeza, conservação e **manutenção** — art. 3º, X, das
  Leis 10.637/2002 e 10.833/2003; empregados que atuem diretamente nessa atividade; conferir a
  SC Cosit aplicável); seguros (frota/carga × administrativos); aluguel (locador PJ, NFS-e);
  depreciação (bem usado na atividade); manutenção e serviços de terceiros genéricos (abrir por
  fornecedor); pedágio e combustível (frota própria).
- Normalizar acento e caixa no casamento de palavra-chave ("PEDAGIO" × "PEDÁGIO").
- **DEPENDENTE de enquadramento** (ex.: vale-refeição/transporte no art. 3º, X): vira oportunidade
  de grau **Baixo** com a condição escrita — "se a empresa se enquadra, o crédito é bom; se não,
  deixa de ser oportunidade" — e pedido de confirmação à empresa (atividade e empregados que atuam
  diretamente nela). O valor é o teto. Só vale o gasto por vale: refeição paga direto em restaurante
  ou por cartão fica fora.
- **Antes de incluir crédito que costuma ser tomado por nota** (combustível, mercadoria, insumo,
  energia): verificar se a empresa já lançou a nota na EFD-Contribuições — C100/C170, os
  consolidados e o F100 — na consulta 010 e na 865 (e conferir o período que a 865 cobre). Se já está
  lá, não é oportunidade (duplicidade). Aluguel e depreciação não têm nota escriturada à parte: a
  verificação é só confirmar que não há natureza 05/06/09 nem F120/F130.
- **Seguro** só gera crédito quando é de frota ou carga ligado à atividade; seguro administrativo
  não. Despesa imaterial (uniforme etc.) não vira linha, e o que está fora do período só entra na
  evidência se for material.

**Evidência de cada oportunidade da 096 (Diego, 02/11/2026).** Cada oportunidade levantada vira
uma linha da planilha com aba de evidência montada **pelo razão contábil (085 — ECD I200/I250,
partidas completas)**: movimento líquido (débito − crédito, sem lançamentos de encerramento) por
conta, mês e fornecedor/histórico, e **tem de bater com o valor da 096** (diferença = 0; se não
bater, o critério de encerramento ou o período está errado — não seguir). O aluguel exige locador
PJ e NFS-e; parte relacionada (participante igual a sócio/grupo) vai para "a conferir".

**Período fora da análise = observação na planilha.** O que a 096 não cobre (ano sem K355 como 2023,
1T de entrada no não cumulativo, ano ainda sem entrega da ECF como 2026) vai como observação na
linha e no painel, com o valor potencial quando o razão permitir estimar; não entra no valor.

**Pontos que a montagem original deixou a corrigir (CLIENTE_040):** regime lido só do 0110;
setor "Indústria" para CNAE de serviço; primeiro trimestre do não cumulativo fora do período; conta
de pedágio sem regra; rótulo "aluguéis de imóveis" para aluguel de máquinas; amarração A de 2024
com diferença de R$ 15.000 (VERIFICAR).

## PIS/COFINS — saídas (débitos) e teses

**011 — saídas.** CST 01 em item 70/73/75 (bebidas frias como 70) ou CFOP que não é receita
(comodato) tributado → OPORTUNIDADE, Baixo. CST 04/06/07 em item 50 → RISCO (tributação a
menor), Alto. C175 sem item/NCM: não analisar; informar valor e % nas Recomendações.
Conferir sempre a dinâmica "Vendas por CFOP" (CST 01): CFOP que não é receita (ativo 5551, comodato
5908, bonificação 5910, devolução de compra 5202/6202) e **se o item combina com o CFOP** —
mercadoria emitida como ativo (5551) continua receita tributável (e vira risco de ICMS, sem destaque).
Devolução de compra não é receita (CST 49) e pede estorno do crédito (redução na nota de compra ou
ajuste M110/M510): escriturada com CST 01 e sem estorno, o débito faz o papel do estorno — sem indébito.

**Redução linear de benefícios (LC 224/2025), a partir de 04/2026.** A alíquota zero passa a
pagar 10% da alíquota padrão (PIS 0,165% + COFINS 0,76%), escriturado no M220/M620 código 11
(NT 012/2026). **Se a empresa já faz o ajuste no M220/M620, não é risco** e não se reconcilia a base item a
item com o ajuste (Diego, 08/11/2026). Risco só no mês sem o ajuste. **Só alcança o benefício listado no Demonstrativo de Gastos Tributários da LOA 2026**
e os regimes do art. 4º, § 2º (crédito presumido de PIS/COFINS, alíquota zero e redução dos arts. 1º e
2º da Lei 10.925/2004) — Perguntas e Respostas RFB V3, perguntas 4, 5, 20 e 27. **Ficam fora:**
revenda de combustível (MP 2.158-35, art. 42) e de bebidas frias (Lei 13.097) e autopeças (Lei
10.485), que não estão no DGT 2026, e as alíquotas ad rem (art. 4º, § 8º). **Entram**, por exemplo,
água mineral 2201.10 (Lei 12.715, art. 76). **Exceção:** produtos da Cesta Básica Nacional (Anexo I
da LC 214/2025) — ex.: peixes do item 20 (03.02/03.03/03.04, exceto salmonídeos, atuns, bacalhau,
hadoque, saithe) não sofrem a redução → ajuste sobre eles é recolhimento indevido (OPORTUNIDADE).
Ajuste ausente em produto alcançado → RISCO. Separar a receita CST 06 por NCM no 011. Pesquisa de
02/11/2026: `C:\Users\Diego\pesquisas\pesquisa-lc224-reducao-beneficios-postos-2026-11-02.md`.

**Receita omitida na EFD-Contribuições (posto de combustível, 02/11/2026).** Comparar as vendas
5656/6656 da EFD ICMS (C190) com a EFD-Contribuições (C170, C175, C181/C185 e M400). Diferença
recorrente = venda de combustível fora da EFD-Contribuições: sem tributo (alíquota zero na revenda),
mas é RISCO de multa, grau Médio, item PC-161. A multa é a do **art. 12, II, da Lei 8.218/1991**
(IN RFB 1.252/2012, art. 10, na redação da IN RFB 1.876/2019): 5% da operação omitida, **limitada a 1%
da receita bruta do mês**; metade se cumprida antes de procedimento de ofício. **Não usar** a de 3% do
art. 57 da MP 2.158-35 (erro corrigido na CLIENTE_011: R$ 413 mil → R$ 171,7 mil). Receita bruta do mês =
vendas da EFD ICMS (bate com a ECF). Script de referência: `scripts\multa_art12.py` nas pastas da
CLIENTE_011 e da CLIENTE_010.

**Teses (sem SELIC).**
- ICMS próprio (Tema 69) — 901/904/909; conferir antes ajuste M220/M620; no consolidado, ICMS da
  074 rateado pela parte tributada. Exclusão de ICMS de saídas não tributadas → RISCO.
  **Teste do desconto antes de calcular (Diego, 02/11/2026).** Na 909, se o "Vlr Desconto" é igual ao ICMS
  rateado mês a mês (razão ≈ 1,00), a empresa já excluiu o ICMS lançando-o como desconto na NF: a base
  (operacional − desconto) já está sem ele e a "Diferença Base" da consulta é falso positivo (três empresas
  tinham o padrão; duas chegaram a ser gravadas com centenas de milhares de reais de Tema 69). Só vira
  oportunidade o período em que a empresa **deixou de excluir** (desconto bem abaixo do ICMS); resíduo
  imaterial não vira linha. Script: `skills/diagnostico-tributario-consultas/scripts/tema69_desconto.py`.
  Quando há oportunidade, calcular em **todo o período**, sem separar competência paga em DARF da quitada
  em DCOMP; a nuance (compensação devolve crédito, não dinheiro) vai na Recomendação. A tese da 024
  usa a base já sem ICMS, sem fator de sobreposição.
- ICMS-ST (Tema 1125), vendas 5405/6403 CST 01: **antes**, verificar mês a mês se a empresa já
  excluiu (VL_DESC ≈ alíquota × item no C170 sem desconto na EFD ICMS; ajuste M220/M620; base
  menor sem explicação). Mês já excluído fica fora. Sem XML: **prévia** = vendas × alíquota
  interna **da UF do cliente** (conferida no módulo da skill de ICMS) × 9,25%, risco Médio,
  relação das chaves 1403/2403 para pedir XML. Com XML, o cálculo passa a ser o ST
  destacado/retido item a item. Exclusão feita como
  desconto fictício ou acima do ST real → RISCO.
  **Desconto alto não tira o mês por padrão** (Diego, 02/11/2026): medir o desconto linha a linha
  (023/022). Só sai a linha cujo desconto (ou base menor que o item) é a alíquota interna (RS: 17%;
  17,5% em 2021), porque aí o ST já foi excluído. Desconto que não é a alíquota interna é comercial:
  a linha entra (CLIENTE_011 +R$ 3,4 mil; CLIENTE_901 +R$ 1,4 mil, com 03/2023 fora por 16,98%).
- PIS/COFINS na própria base (680/024) — tese, Alto.
- **Serviço: exclusão do ISS da base (Tema 118/STF, RE 592.616; Catálogo PIS-FED-044).** STF julgou em 21/10/2026, por 6 x 5, a favor do contribuinte, mesma ratio do Tema 69; modulação ainda em discussão (confirmar tese, acórdão e modulação no portal do STF antes de dar grau). Empresa de serviço (ISS) **sempre** passa por este passo, sem consulta própria no MA: `scripts/iss_base.py` (registro por competência em `iss_avaliacao.json`, validado por `scripts/validar_iss.py`). Cálculo: ISS das notas em CST com PIS/COFINS (A100 `VL_ISS`, EFD-Contribuições, última transmissão do mês, rateado por item pelo A170) × 3,65% (cumulativo) ou 9,25% (não cumulativo). A alíquota implícita sai de `VL_ISS ÷ valor` por tomador; onde o `VL_ISS` vier vazio (nota sem o campo), usar a alíquota do mesmo município nos outros anos e a conta de ISS da DRE (082, conta "(-) ISS S/FATURAMENTO") como conferência da ordem de grandeza. Apresentar piso (só ISS informado), prévia e teto (alíquota máxima de 5% sobre toda a base). Não somar com a tese da própria base (024) sem conferir a sobreposição. Receita em alíquota zero (CST 06) não entra.

## IRPJ/CSLL

- **Retenções × aproveitamento (030 + ECF Y570/N630/N670):** IRRF e CSLL retidos e não deduzidos
  → OPORTUNIDADE; nos códigos conjuntos só a parcela de IR/CSLL (6147: IR 1,2% e CSLL 1% de
  5,85%; 6190: IR 4,8% e CSLL 1% de 9,45%; 5952: CSLL 1% de 4,65%). Em trimestre com prejuízo,
  vira saldo negativo (PER/DCOMP).
- **Prejuízo fiscal (ECF M410/M500, N500/N650):** compensação acima de 30% do lucro → RISCO;
  conferir o valor **pago** (DARF) e **declarado** (DCTF/DCTFWeb), não só a ECF. Compensação só
  na DCTF e não na ECF: retificar a ECF, sem valor.
- **Subvenção para investimento (2021 a 2023):** só se calcula a prévia quando os **três**
  critérios estão presentes (Diego, 01/11/2026); faltando um, fecha como não aplicável:
  1. **saldo no PL** em conta de lucros ou reserva de lucros disponível (L100/ECD);
  2. **IRPJ pago em DARF e ICMS pago** nos períodos da oportunidade (2021 a 2023);
  3. **benefício de ICMS:** crédito presumido (E111/C197), redução de base de cálculo (C190
     VL_RED_BC) ou saídas isentas (CST 40/30 nas saídas).
- **JCP (apropriação espontânea dos períodos passados no período corrente):** condições — sócios
  **pessoas físicas** e a empresa **apurando IRPJ e CSLL a pagar no período corrente (2026)**.
  Cálculo: PL do início de cada trimestre × TJLP ÷ 4 (desde 2024, base da Lei 14.789/2023 sem
  lucros acumulados, menos prejuízos acumulados); limite de 50% do lucro do período ou dos lucros
  acumulados + reservas. Comparar com o **IRRF de 17,5%** do sócio: só vale com alíquota marginal
  perto de **34%** (IRPJ 15% + adicional 10% + CSLL 9%), ou seja, lucro acima de R$ 60 mil por
  trimestre no período corrente. Com 24% (sem adicional) a economia é baixa demais — não vale.
  Olhar primeiro o IRPJ/CSLL apurado no ano corrente (DCTFWeb por código); se for baixo, fechar. Sem viabilidade: registrar na aba "IRPJ-CSLL - Analisados", sem
  linha no Sumário.
- **PAT:** dedução exige inscrição e fornecimento pelas modalidades do Decreto 10.854/2021;
  compra avulsa em supermercado/restaurante não é PAT. Teto 4% do IRPJ.
- **Ajuste de exercícios anteriores (ECD I250 em conta de PL):** abrir a contrapartida. Ajuste de
  estoque contra PL, com estoque contábil muito abaixo do Bloco H (H005), é custo de período
  anterior inflado sem tributação → RISCO (estimativa sobre o valor que a própria empresa
  ajustou). Comparar sempre estoque contábil (I155) × inventário H005 de matriz e filiais.
- **Teses do memorando IRPJ/CSLL:** JCP extemporâneo; multa isolada (precisa de processos no
  RSF); Selic na restituição/compensação (só de onde houve PER/DCOMP); PCLD na Parte B.

## Análises padrão da Central (pasta `1. Documentos\Análises`)

- **Débitos × quitação (papel 101):** usar a aba Ações. "Débito sem quitação e fora do SIEF" em
  massa = composição de parcelamento não coletada (rodar a coleta de parcelamentos) — não é
  risco. Linhas da mesma operação (DARF a maior e o mesmo valor compensado no mês seguinte)
  contam uma vez. DCTF acima da EFD sem DARF: provavelmente parcelado a maior → oportunidade de
  revisão do parcelamento.
- **PER/DCOMP — saldo por crédito (papel 100):** saldo livre, prescrição, consumo acima do crédito.
- DCOMP com crédito acima da sobra pela EFD → RISCO (sem lastro). EFD retificada com PER/DCOMP sem
  retificar a DCTFWeb → RISCO de não homologação (correção barata: retificar a DCTFWeb).

## Monetização

Pagamentos líquidos (sem parcelas de parcelamento e sem DARF já usado em DCOMP) × oportunidades
administrativas; débito declarado sem DARF (compensação de ofício); ressarcimento só com saldo
credor/saída não tributada que o sustente.

## Evidência e Sumário

- Por padrão, o diagnóstico encerra ao salvar o pacote versionado com cobertura, pendências e resumo textual. A montagem requer um pedido explícito e mantém estado por tentativa.
- Fluxo atual da evidência: levantamento → `achados.json` → cópia da aba da consulta
  com base oculta recortada → Sumário/Termo a partir do registro aprovado. Motores
  genéricos na skill; especificação/recortes na pasta de cada cliente. Valor vem das
  linhas da consulta menos exclusões documentadas: sem linha de ajuste; diferença
  sem causa fica pendente e fora do total. Exigir registro = evidência = Sumário.
- O padrão atual está em `skills/diagnostico-tributario-consultas/references/planilha.md`
  e o contrato em `references/fluxo-registro.md`. Não criar dinâmica substituta nem
  reiniciar análise por alteração de layout. Os módulos citados abaixo são legados.
- Uma aba por linha: `O<n> - <tema>` / `R<n> - <tema>`; modelo em `src/diagnostico_evidencia.py`.
- Link "Abrir a consulta de origem": `consulta_origem` = número do pool da consulta de onde os
  números da aba saíram, e `montar(..., pasta=<2. Diagnóstico>)`. Nunca escolher pelo nome
  parecido ou pelo tributo: número de cruzamento próprio dos SPEDs (ex.: 865 vazia) não tem
  consulta → sem link. O módulo recusa e avisa quando a consulta não está citada em "De onde
  veio", é de outro tributo, veio vazia, falta ou está duplicada (CLIENTE_011, 02/11/2026: revenda
  de PIS/COFINS apontava para a 036 de ICMS).
- Situação Identificada: um parágrafo executivo curto, sem detalhe de documento (base do
  PowerPoint); o detalhe fica na evidência.
- Gravação só pelo Excel/COM (`scripts/diagnostico/gravar_sumario.ps1`): recusa com o Sumário
  aberto, backup em `BAK\`, item novo no catálogo Achados quando não existir.
- Numeração O/R contínua no Sumário inteiro, misturando tributos.
- Entregável: cliente SK = `Sumário Executivo - <RAZÃO>.xlsm`; cliente do **POOL** tem outro nome
  de entregável (`NNN - EMPRESA - Nome`, padrão do NAS) — conferir o modelo antes de gravar.
- **Painel HTML por cliente** (Artifact Dashboard), atualizado a cada consulta: é o parecer com a
  evidência completa do que foi analisado e levantado, inclusive o que não gerou achado. A lista de consultas
  ignora as pastas `BAK` e `_Análise das consultas` (cópias duplicariam os totais). Blocos: totais,
  linhas gravadas na planilha, timeline por consulta e faixa do 003; dados também em
  `_Análise das consultas\painel\`. Modelo: painéis da CLIENTE_011, CLIENTE_901, CLIENTE_035 e CLIENTE_010.
- **E-mail do diagnóstico** pela skill `email-diagnostico-tributario` (`.md` + `.html`), sem linha
  "A/C" (só se o Diego indicar o destinatário). O leitor não acompanhou a análise e tem as
  evidências: citar as abas O/R. Quando os riscos pesam mais que as oportunidades, eles ganham lista
  própria e o item de monetização diz o efeito líquido da retificação.

## Posto de combustível — teses encerradas (02/11/2026)

- Crédito do diesel na LC 192/2022: STJ Tema 1.339 (11/06/2026) negou ao varejista — registrar como hipótese
  juridicamente impedida (área separada do PF, valor teórico; Diego, 25/11/2026), salvo distinção que reabra a tese.
- Frete na compra do combustível: vedado (ver 015). Lubrificante 2710.19.3x não é monofásico (crédito
  na revenda é bom); filtros 8421.23.00/8421.31.00 são monofásicos, 8421.29.90/8421.99 não.
- ARLA 32 (3102.10) com CST 50: tributação normal, crédito correto.
- Bebidas frias e combustível fora da LC 224 (ver acima). Venda de combustível fora da
  EFD-Contribuições: risco de multa do art. 12, II, da Lei 8.218/1991 (ver acima).
- Saída da ST de perfumaria, higiene e cosméticos no RS em 01/01/2027 (Livro V, art. 59): orientar
  o inventário de 31/12/2026 com MOT_INV 02; lista de NCM na skill de ICMS (`RS-fim-st.yaml`).

## ICMS

Feito pela skill nacional `levantamento-credito-icms-brasil`, com o módulo da UF do cliente. O
037 (EFD × XML) só serve com os XMLs importados no MA.

**MG — crédito do leite (laticínio; CLIENTE_029, 02/11/2026).** O crédito do ICMS do leite recebido pelo
industrializador (arts. 296, 319 e 321 da Parte 1 do Anexo VIII do RICMS/2023; antigo art. 488 do
Anexo IX) é **crédito ordinário**, não presumido (SUTRI, CC 089/2026, caso Laticínios Dahir): não entra
na trava do art. 46 nem na Res. SEF 5.957/2025. Conferir:
- NF-e de transferência do fornecedor (C190 CFOP 1601) × E111 MG029999 mês a mês: nota sem crédito
  lançado → OPORTUNIDADE Baixo (crédito extemporâneo).
- Estorno no fim do trimestre (E111 "outros débitos" que zera o E110) sem crédito presumido na apuração
  → OPORTUNIDADE Médio (base é consulta de terceiro, inepta: fazer consulta própria antes). Item ICM-143.
- Compra de leite que continua e transferência que para (troca de fornecedor) → a conferir; o crédito
  depende de o fornecedor emitir a 1601.

**MG — monetização do saldo credor.** DCA-ICMS (Anexo III, arts. 4º a 6º) só vale na proporção das
vendas internas com diferimento ou carga de 7% (Divisão 10); com vendas quase todas interestaduais,
alcança pouco. Para crédito de entradas de produtor rural ou fabricante mineiro, preferir o **art. 28 do
Anexo III** (até 2032, regime especial, sem DCA nem limite de 20%; CC 82/2018): pagamento a fabricante
mineiro de caminhão, trator, máquina ou equipamento novos.

## IPI

- **Portão:** alíquota da TIPI do produto vendido. "NT" → sem crédito nenhum; alíquota zero ou isento →
  crédito mantido e saldo ressarcível (art. 11 da Lei 9.779/1999).
- **071 (sem XML)** é estimativa para decidir se vale pedir os XML: teto = base × alíquota da TIPI, só
  insumo (CFOP de industrialização), fornecedor fora do Simples. **Com os XML (072), fazer a dupla
  checagem item a item** pelo CST do fornecedor. Na indústria de alimentos (Capítulos 2 a 23 da TIPI) a
  compra de MP/PI/ME sai, em regra, com suspensão (CST 55, art. 29 da Lei 10.637/2002): sem crédito.
- **073 (atacadista, art. 227 do RIPI, 50%):** só fornecedor não contribuinte e fora do Simples; com CNAE
  de indústria, confirmar a atividade real (equiparado → devia destacar o IPI).

## Transporte rodoviário de passageiros — alíquota zero e crédito presumido (Diego, 15/11/2026)

- **Municipal urbano:** ISS (item 16.01 da LC 116/2003), sem ICMS; PIS/COFINS cumulativo (art. 10, XII, Lei 10.833/2003): sem crédito.
- **Alíquota zero (Lei 12.860/2013, art. 1º; CST 06):** só transporte público coletivo regular (aberto ao público, contínuo, horários fixos) **com tarifa paga pelo usuário**. Fretamento, escolar, serviço privativo, locação com motorista e transporte contratado e pago pelo ente público sem tarifa do usuário ficam fora (SC SRRF04/DISIT 4050/2024, vinculada à SC Cosit 288/2017; SC SRRF07/DISIT 7011/2021). Receita em CST 06 paga por prefeitura = **risco** de 3,65% (sem SELIC) até os contratos mostrarem a tarifa do usuário; receita em CST 01 de linha regular com tarifa = oportunidade (restituição, 5 anos).
- **Crédito presumido (art. 2º-A da Lei 14.592/2023, Lei 14.789/2023 art. 19):** só intermunicipal regular (exceto metropolitano) e interestadual, 2024–2026, alíquotas reduzidas em 33,33% (2024) e 50% (2025–2026), F700 código 99; fretamento fora (SC Cosit 50/2026); revogado em 01/01/2027 (LC 214/2025, art. 542). Municipal urbano não tem.
- **IRPJ/CSLL com tomador ente público:** retenção alta (1708, 6256); conferir duplicidade do informe e ECF com base zerada antes de propor saldo negativo (`armadilhas.md`).
