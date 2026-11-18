# Créditos — protocolo obrigatório

Toda ação que dispara consulta ao órgão (`Atualizar` numa linha, `Atualizar em lote`,
`Atualizar DAS por PA`) gasta crédito do plano. **Nunca dispare sem autorização explícita do
usuário nesta conversa.** A sequência é sempre esta:

**1. Orce antes de tocar em qualquer botão.**

```js
MC.orcamento(r => r['Situação'] !== 'Regular')
```

devolve, por exemplo:

```json
{ "consultas": 24, "saldoAtual": 97, "saldoEstimadoDepois": 73,
  "alvos": ["SOLLO'JOGHURT LTDA", "KONA INDUSTRIA E COMERCIO LTDA", "..."] }
```

**2. Informe e peça o "pode".** Diga o número, o saldo e o que sobra — nesta ordem, sem enterrar
a informação no meio de um parágrafo:

> Vou atualizar **24 empresas** em Certidões RFB/PGFN (as irregulares).
> Saldo atual: **97 créditos** → estimado depois: **73**.
> Posso disparar?

Liste as empresas se forem poucas (até ~10); acima disso, mostre as primeiras e o total. **Sem
resposta afirmativa, não execute** — apresente o orçamento e pare por aí.

**3. Execute só depois do aceite**, e reconfira:

```js
MC.creditos()   // releia o saldo DEPOIS de terminar
```

**4. Reporte o consumo real** — quantas consultas foram disparadas, saldo antes, saldo depois.

**Ressalva honesta:** o portal não publica a tabela de custo por consulta. `saldoEstimadoDepois`
assume **1 crédito por consulta**. Diga isso ao usuário como estimativa, e use a releitura do
passo 3 para informar o custo real — se a razão não for 1:1, avise na hora e corrija a estimativa
nas próximas vezes.

**Se `MC.creditos()` devolver `null`**, não invente número: diga que não conseguiu ler o saldo,
informe só a quantidade de consultas, e pergunte se pode seguir assim.
