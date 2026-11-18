# Chamadas da `MC` (`assets/mc-lib.js`)

Disponíveis depois de injetar a biblioteca (Passo 2 do `SKILL.md`).

| Chamada | O que faz |
|---|---|
| `MC.dump()` | tabela inteira como JSON, uma chave por coluna, `_i` = índice da linha |
| `MC.find('texto')` | filtra o dump por qualquer texto (CNPJ, razão social, situação) |
| `MC.acts(i)` | nomes das ações disponíveis na linha `i` |
| `MC.act(i,'Atualizar')` | clica a ação pelo nome (ou por índice: `MC.act(i,0)`) |
| `MC.ver(i)` | abre o documento da linha, espera o modal, devolve o **teor** e fecha |
| `MC.verVarias([0,6,9])` | faz isso em série; leia `window.MCOUT` depois (~8 s por item) |
| `MC.filtro('Irregulares')` / `MC.filtros()` | aplica / lista o filtro rápido da tela |
| `MC.check(r=>r['Situação']==='Irregular')` / `MC.desmarcar()` | marca / desmarca em massa |
| `MC.bar('Atualizar em lote')` / `MC.barList()` | clica / lista os botões da barra |
| `MC.creditos()` | saldo de créditos lido do header (`null` se não conseguir ler) |
| `MC.orcamento(pred)` | quantas consultas a ação vai disparar, saldo atual, saldo estimado depois e a lista de alvos |
| `MC.total()`, `MC.empresa()`, `MC.n()` | total de itens, empresa da tela, linhas carregadas |
