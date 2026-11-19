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

(Acrescente aqui um bloco por atividade nova que o Diego analisar: comércio de bebidas, posto, indústria, supermercado etc., com o que aplica, o que não aplica e a fonte.)

## Regra de comunicação
O que foi analisado entra no e-mail e no Sumário, **inclusive o que não se aplica** (ex.: "crédito presumido do art. 2º-A: não se aplica ao transporte municipal urbano"), com a base legal curta. O Diego quer ver todos os cenários cobertos, não só os que renderam valor.
