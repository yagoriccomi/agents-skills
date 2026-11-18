# Receitas operacionais

Sequências prontas. Todas pressupõem o `MC` já injetado na tela indicada
(reinjete depois de cada `navigate` (armadilha 13)).

---

## 1. Levantamento geral de certidões (todas as 45 empresas)

```
navigate → /cnd-federal/visualizar   (depois /cnd-fgts, /cnd-trabalhista, /cnd-estadual)
```

```js
JSON.stringify(MC.dump().map(r=>({
  empresa: r['Razão social'], cnpj: r['CNPJ/CPF'], situacao: r['Situação'],
  validade: r['Data da validade'], consulta: r['Consultado em']
})))
```

Cruzamento que o portal não faz — juntar as quatro esferas por CNPJ e apontar quem está irregular
em mais de uma. Rode as quatro telas, guarde cada resultado e consolide você mesmo.

**Vencimento:** `Data da validade` vem `dd/mm/aaaa` e vazia (`-`) quando não houve emissão.
Para "vence nos próximos 30 dias", converta em JS antes de comparar:

```js
JSON.stringify(MC.dump().filter(r=>{
  const d=r['Data da validade']; if(!d||d==='-')return false;
  const [dd,mm,aa]=d.split('/'); const v=new Date(+aa,+mm-1,+dd);
  const lim=new Date(); lim.setDate(lim.getDate()+30);
  return v<=lim;
}).map(r=>r['Razão social']+' | '+r['Data da validade']))
```

---

## 2. Motivo real de cada irregularidade

A coluna `Situação` diz só "Irregular". O motivo está no teor do documento (armadilha 2)(armadilha 3).

```js
MC.dump().filter(r=>r['Situação']==='Irregular').map(r=>r._i)   // ex.: 24 índices
```

```js
MC.verVarias([0,6,9])          // ~8 s por item
```

espere e leia:

```js
JSON.stringify(window.MCOUT.map(x=>typeof x==='string'?x:{i:x.i,teor:x.teor.slice(0,300)}))
```

Atalho barato: o `title` do ícone de situação fiscal já traz o diagnóstico curto, sem abrir modal:

```js
JSON.stringify(MC.dump().map(r=>({emp:r['Razão social'], diag:MC.acts(r._i).find(a=>/situação fiscal/i.test(a))})))
```

---

## 3. Triagem da Caixa Postal e-CAC

Panorama de quem tem mensagem não lida:

```
navigate → /caixa-postal/visualizar
```

```js
JSON.stringify(MC.dump().map(r=>({emp:r['Razão social'], status:r['Lidos/Não lidos'], consulta:r['Consultado em']})))
```

Depois, empresa a empresa (id sequencial na URL):

```
navigate → /caixa-postal/5/mensagens
```

```js
JSON.stringify({empresa:MC.empresa(), msgs:MC.dump().map(r=>({
  lida:r['Lida'], relevante:r['Relevante'], remetente:r['Remetente'],
  assunto:r['Assunto'], envio:r['Data de envio']
}))})
```

`Lida` vem como `[check]` (lida) ou `[xmark]` (não lida) (armadilha 6).

**Varrer só o que interessa**, sem abrir empresa por empresa: use o filtro na própria URL
(valores completos em `mapa-sistema.md`).

```
/caixa-postal/{id}/mensagens?filtroRapido=TermoIntimacaoNaoLida
/caixa-postal/{id}/mensagens?filtroRapido=MalhaFiscal
/caixa-postal/{id}/mensagens?filtroRapido=TermoExclusao
/caixa-postal/{id}/mensagens?filtroRapido=EProcessoNaoLida
```

Para varrer todas as empresas, itere o `id` de 1 até o número de empresas, lendo `MC.empresa()` e
`MC.total()` em cada uma. Id sem mensagens devolve `Total de 0 itens` (armadilha 16). O cabeçalho com o nome da
empresa é intermitente quando se filtra pela URL: se `MC.empresa()` vier vazio, entre uma vez sem
filtro para capturar o nome (armadilha 15).

> **Atenção fiscal:** abrir uma mensagem não lida no e-CAC pode caracterizar ciência e iniciar
> contagem de prazo. Para triagem, use a **lista** (assunto, remetente, datas) — que já basta para
> priorizar — e só abra o teor quando o usuário pedir aquela mensagem.

---

## 4. Atualizar certidões / situação fiscal em lote (CONSOME CRÉDITO — exige autorização)

**Passo 1 — orçar e pedir o "pode".** Nunca clique antes disso.

```js
MC.orcamento(r => r['Situação'] !== 'Regular')
// { consultas: 24, saldoAtual: 97, saldoEstimadoDepois: 73, alvos: [...] }
```

Apresente ao usuário o número de consultas, o saldo atual e o saldo estimado depois, e **espere a
resposta**. Uma linha só também conta: `MC.act(3,'Atualizar')` é 1 consulta e também precisa de
aceite — nesse caso basta informar de qual empresa é e o saldo.

**Passo 2 — executar, depois do aceite.**

Uma linha:

```js
MC.act(3,'Atualizar')
```

Seleção + botão de lote (só em Situação Fiscal e DCTFWeb):

```
navigate → /situacao-fiscal/visualizar
```

```js
MC.check(r => r['Situação'] !== 'Regular')   // devolve quantas marcou — confira com o orçamento
MC.bar('Atualizar em lote')
```

`MC.check()` só marca; para limpar a seleção use `MC.desmarcar()`.

**Passo 3 — reconferir e reportar.**

```js
MC.creditos()   // saldo depois
```

Informe: consultas disparadas, saldo antes, saldo depois, consumo real. Se o consumo não bater com
a estimativa de 1 crédito por consulta, diga isso explicitamente.

---

## 5. Parcelamentos consolidados

Seis telas com o mesmo formato:

```
/parcelamento/das/visualizar?filtroRapido=EmParcelamento
/parcelamento/pertsn/visualizar?filtroRapido=EmParcelamento
/parcelamento/relpsn/visualizar?filtroRapido=EmParcelamento
/parcelamento/rfb/visualizar?filtroRapido=EmParcelamento
/parcelamento/nao-previdenciario/visualizar?filtroRapido=EmParcelamentoAguardando
/parcelamento/simplificado-previdenciario/visualizar?filtroRapido=Ativos
```

Em cada uma: injete o `MC`, rode `MC.dump()`, guarde. No fim, agrupe por CNPJ e mostre quantas
modalidades cada empresa tem em aberto — cruzamento que o portal não oferece.

---

## 6. DCTFWeb, DAS e comprovantes

```
/declaracao-dctf-web/visualizar     débito apurado e saldo a pagar por período
/das/visualizar                     PA, faturamento informado, valor do DAS, DAS em atraso
/comprovante-pagamento/visualizar   DARF / DAS / DAE / DJE por mês base
```

Padrão idêntico: `MC.dump()`. `Baixar todos DAS` e `Baixar todos os Comprovantes` **não** trazem
arquivo para o disco (armadilha 7).

`Atualizar em lote` (DCTFWeb) e `Atualizar DAS por PA` **consomem crédito**: orce com
`MC.orcamento(...)` e peça autorização antes, como na receita 4.

---

## 7. Enviar documento ao cliente (só quando o usuário pedir)

```js
MC.acts(i)                    // confirme o rótulo exato
MC.act(i,'Enviar por e-mail')
MC.act(i,'WhatsApp')
```

Isso sai do escritório e vai para o cliente: execute quando o pedido estiver na conversa, e diga
depois exatamente para quem foi.

---

## 8. Varredura multi-tela (padrão geral)

```
para cada tela da lista:
  navigate → rota
  esperar 7-9 s                      (armadilha 11)
  injetar mc-lib.js                  (armadilha 13)
  (opcional) MC.filtro('...') + esperar 2 s   (armadilha 17)
  MC.dump() → guardar
consolidar por CNPJ e responder no chat
```

Se uma tela vier vazia, cheque se é vazia mesmo ou se a sessão caiu para `/login` (armadilha 9).
