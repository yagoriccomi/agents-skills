# Leitura da atividade (passo 0, antes de analisar qualquer consulta)

O contexto da atividade decide quais cenários de crédito, alíquota zero, crédito presumido e risco existem. Sem ele, o número da consulta engana (ex.: uma "oportunidade" de crédito num regime cumulativo, ou uma alíquota zero que a Receita nega).

## O que registrar (em `_Análise das consultas\contexto.md`, na pasta do cliente)

1. **Atividade e CNAE** (cadastro da Situação Fiscal, cabeçalho das consultas, ECF 0010): principal e secundários.
2. **Quem paga**: principais tomadores das saídas (011/A100: prefeituras, indústria, varejo, consumidor final), por CST e por item. Quem paga e como (tarifa do usuário, repasse do ente público, contrato por km/mês) muda o enquadramento.
3. **Modelo da receita**: linha regular, escolar, fretamento, locação com motorista, venda de mercadoria, serviço, ativo etc. Notas com descrição genérica ("TRANSPORTES") pedem o contrato.
4. **Regime por mês** (003) e forma de tributação (071); filiais e UFs.
5. **Cenários setoriais** abaixo (cada um: aplica, não aplica ou depende de documento; sempre dizer por quê).

## Cenários setoriais já mapeados

### Transporte rodoviário de passageiros (CNAE 4921-3/01, 4922-1/0x, 4929-9/0x)
- **PIS/COFINS cumulativo** (art. 10, XII, Lei 10.833/2003): sem crédito; as frentes de crédito (insumos, frete, energia, ativo) só existem em meses não cumulativos. Análise "DRE x créditos" (096) não vira oportunidade em mês cumulativo.
- **Alíquota zero** (Lei 12.860/2013, art. 1º; CST 06): transporte público coletivo regular (municipal e intermunicipal de caráter urbano contíguo/metropolitano), aberto ao público, contínuo, em horários fixos, **com tarifa paga pelo usuário**. Fora: transporte escolar, fretamento, serviço privativo, locação com motorista e transporte contratado e pago pelo ente público sem tarifa do usuário (SC SRRF04/DISIT 4050/2024, vinculada à SC Cosit 288/2017; SC SRRF07/DISIT 7011/2021; SC Cosit 273/2024 e 19/2018). Cruze o CST 06 e o CST 01 por tomador e objeto do contrato: CST 06 sem lastro no contrato é **risco** (3,65% sobre a receita, sem SELIC); CST 01 em linha regular com tarifa do usuário é **oportunidade** (restituição, 5 anos).
- **Crédito presumido** (art. 2º-A da Lei 14.592/2023, com a Lei 14.789/2023, art. 19): receita de transporte rodoviário **regular intermunicipal (exceto metropolitano) e interestadual**; 01/01/2024 a 31/12/2026; alíquotas (3,65% cumulativo) reduzidas em 33,33% em 2024 e 50% em 2025–2026; fretamento fora (SC Cosit 50/2026); escritura-se no F700 (código 99, INF_COMP). Revogado pela LC 214/2025 em 01/01/2027 (art. 542). **Municipal urbano não tem** esse crédito: dizer isso no diagnóstico em vez de omitir.
- **IRPJ/CSLL**: tomador ente público retém IR (códigos 1708, 6256 etc.) em volume alto. Cruzar informe (098) × ECF (Y570) × PER/DCOMP: IR retido e não deduzido vira saldo negativo; atenção a duplicidade no informe (mesmo valor em 1708 e 6256 para a mesma fonte).
- **ICMS**: transporte municipal não tem saída tributada; sem frente de ICMS/CIAP sem fator.
- **IPI**: n/a. **Estoque de abertura (F150)**: só com virada real para não cumulativo (receita não cumulativa); regime "ambos" no 0110 sem receita não cumulativa não vale.

### Transporte rodoviário de cargas (CNAE 4930-2/0x) — aprendido em 24/11/2026, hipóteses a verificar em cada cliente
- **Combustível consumido na prestação**: o diesel (NCM 2710.19.2x) entra com CFOP de compra comum (1101/2101/1556/2556), não só 1653/2653. Decidir pela NCM e pelo destino de consumo, com o CFOP só como alerta (o BAT, etapa 4, ainda decide pelo CFOP: ver `docs/reengenharia/CORRECOES_BAT.md` no repositório da reengenharia). ICMS: aplicar o módulo da UF da skill `levantamento-credito-icms-brasil` (no RS, proporção de uso pelas prestações próprias **mais** subcontratação e crédito só do litro comprado no RS; litro de fora exige controle de frota). PIS/COFINS não cumulativo: combustível é insumo do serviço.
- **Coerência operacional** (rotina de investigação, não regra): gasto com combustível próximo da receita, ou frota sem motoristas em folha, indica receita omitida ou combustível fora da atividade: risco a apurar, não descarte.
- **Receita contábil × CT-e**: subcontratação e CT-e emitido por terceiro aparecem na ECD sem documento próprio na EFD; rodar a rotina `receita_contabil_fiscal` e conferir CFOP 6932/5932 (prestação iniciada em outra UF) e a dispensa de CT-e da UF.
- **Imobilizado**: veículo de carga escriturado só na ECD (sem F120/F130/G125) é crédito de PIS/COFINS sobre depreciação e de CIAP; rodar a rotina `imobilizado`.
- **Custos**: pedágio, pneus e mecânica na mesma conta exigem separação antes de valorar crédito sobre manutenção.

### Laticínio (CNAE 1051-1, 1052-0, 1053-8) — aprendido em 24/11/2026, hipóteses a verificar
- **Crédito presumido agroindustrial** (art. 8º da Lei 10.925/2004): só para quem produz mercadorias dos capítulos e códigos listados no caput (texto do Planalto). Produto fora da lista (ex.: doce de leite, NCM 1901.90.20, capítulo 19) não dá direito; presumido vinculado à receita desse produto é **risco**. Rateio pela receita efetiva (CST/CFOP de receita), não pelo 0111 sem conferência (o 0111 pode incluir operação que não é receita e revenda de insumo): rodar a rotina `rateio_0111`.
- **Leite in natura**: alíquota do presumido de 50% só com habilitação no Programa Mais Leite Saudável (arts. 9º-A e 9º-B da Lei 10.925/2004); sem habilitação, 20% (§3º, V). Pedir o ato de habilitação antes de concluir.
- **Industrialização por encomenda (CFOP 5124) com CST 06**: a revisão independente apontou que a alíquota zero dos queijos não alcançaria a receita de encomenda. **Conferir a fonte primária** (Lei 10.925/2004, art. 1º, e solução de consulta específica) antes de registrar como risco confirmado.
- **Frete de transportador pessoa física e lenha** no presumido: fundamento distinto do produto; separar na memória.
- **JCP**: confirmar a alíquota do IRRF vigente na data (a revisão citou alteração por lei complementar de 2025, ainda a conferir no texto) antes de calcular economia.

### Comércio varejista de madeira e chapas (CNAE 4744-0) — aprendido em 24/11/2026
- **Beneficiamento (corte, fita de borda)**: se for industrialização, o estabelecimento é contribuinte do IPI (RIPI, art. 4º) e muda o enquadramento de outras frentes; crédito sobre máquinas "de industrialização" e tratamento "varejista sem IPI" são **premissas excludentes**: escolha um enquadramento e aplique a todas as linhas, marcando `sobreposicao` até decidir.
- **DIFAL sobre máquinas e CIAP**: se o DIFAL é devido e pago, ele entra no CIAP; mostre o efeito líquido entre o risco e o crédito.
- **Fornecedor do Simples com CST (e não CSOSN)**: indica exclusão do sublimite ou cadastro errado; o crédito é o destaque do XML (vICMS/vCredICMSSN), não a taxa histórica.

(Acrescente aqui um bloco por atividade nova que o Diego analisar: comércio de bebidas, posto, indústria, supermercado etc., com o que aplica, o que não aplica e a fonte.)

## Regra de comunicação
O que foi analisado entra no e-mail e no Sumário, **inclusive o que não se aplica** (ex.: "crédito presumido do art. 2º-A: não se aplica ao transporte municipal urbano"), com a base legal curta. O Diego quer ver todos os cenários cobertos, não só os que renderam valor.
