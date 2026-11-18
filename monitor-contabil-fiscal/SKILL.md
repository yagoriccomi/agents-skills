---
name: monitor-contabil-fiscal
description: >
  Opera o portal Monitor Contábil (https://app.monitorcontabil.com.br) pelo navegador do usuário
  para rotinas em lote que o sistema não automatiza: varrer as 45 empresas, extrair listas inteiras
  (Situação Fiscal, CNDs, FGTS, DCTFWeb, DAS, Parcelamentos), ler o teor de documentos, triar a
  Caixa Postal e-CAC e disparar consultas em lote. ACIONAR quando o usuário disser: monitor
  contábil, app.monitorcontabil, certidões das empresas, CND vencida, situação fiscal das empresas,
  caixa postal e-CAC, termo de intimação, malha fiscal, parcelamentos das empresas, DAS do Simples,
  DCTFWeb, atualizar certidões em lote, pendências fiscais dos clientes.
---

# Monitor Contábil — operação em lote pelo Chrome

O usuário descreve uma tarefa em
linguagem natural ("levanta todas as CNDs vencidas", "quais empresas têm termo de intimação em
aberto", "atualiza a situação fiscal de todo mundo") e você a executa dentro do portal, do começo
ao fim, e devolve o resultado **no chat**.

O portal é uma SPA Vue + Bootstrap. Você o dirige por **`assets/mc-lib.js`** — uma biblioteca que
você cola dentro da página com `javascript_tool` e que dá `MC.dump()`, `MC.act()`, `MC.ver()`,
`MC.filtro()`, `MC.check()`. **Não** se dirige esse portal por cliques em coordenadas: a escala do
screenshot muda entre chamadas e a tela rola sozinha.

## Regras

1. **Opere pela `MC`, não por DOM cru nem por coordenada.** A biblioteca já trata os
   comportamentos que fazem a leitura sair errada (modal sem `.show`, modais empilhados, coluna
   deslocada, ícones sem texto, lista vazia). `references/armadilhas.md` traz sintoma, causa e
   correção de 20 comportamentos verificados: abra-o quando algo fugir do esperado, não antes.
2. **Extração é sempre pelo DOM, nunca por download.** `Exportar excel` e `Baixar todas as...`
   exibem "sucesso" mas **o arquivo nunca chega ao disco** na aba automatizada — verificado no
   histórico do Chrome. O que vale é `MC.dump()`.
3. **Entregue no chat.** O usuário quer o resultado na conversa. Só gere arquivo (.xlsx/.csv/.md)
   se ele pedir, e no formato que ele pedir.
4. **Autonomia total, com duas paradas obrigatórias.** Navegar, extrair, filtrar, marcar,
   cruzar e relatar: execute sem perguntar nada. Pare e **peça autorização** em dois casos:
   - **A ação consome crédito** (`Atualizar`, `Atualizar em lote`, `Atualizar DAS por PA`,
     `Atualizar a Situação Fiscal`). Rode `MC.orcamento(...)` **antes**, diga quantas consultas
     serão disparadas, o saldo atual e o saldo estimado depois, e espere o "pode". Protocolo
     completo na seção **Créditos**, mais abaixo — ele não é opcional.
   - **A ação envia documento a cliente** (e-mail/WhatsApp): só quando o pedido estiver na
     conversa, nunca por iniciativa própria.
5. **Login: automático quando houver uma credencial salva; pergunta obrigatória quando houver
   mais de uma.** Se o gerenciador de senhas do Chrome já preencheu os campos, entre sozinho — sem
   fricção. Mas **nunca escolha entre perfis**: administrador e usuário padrão enxergam portais
   diferentes. Havendo mais de uma conta salva (ou qualquer dúvida sobre qual usar),
   pergunte. Você nunca digita, lê ou guarda senha. Protocolo no **Passo 1**.
6. **Reinjete a biblioteca depois de cada navegação.** `navigate` ou F5 zera a `window.MC`.
7. **PARE antes do primeiro clique: pergunte em qual máquina executar.** Esta conta tem o
   Claude in Chrome instalado em **vários PCs**, e os que estiverem online aparecem juntos na
   mesma lista, com nomes genéricos (`Browser 1`, `Browser 2`) que **não** dizem de que máquina
   são. Rodar no PC errado significa operar o portal com outro usuário logado, outro escopo de
   empresas e mexer no ambiente de outra pessoa. A confirmação é **sempre** — inclusive
   quando só um navegador aparece na lista, porque os outros podem estar apenas offline naquele
   instante. Procedimento completo no **Passo 0**, que vem antes de qualquer `navigate`.

## Passo 0 — confirmar a máquina (obrigatório, antes de qualquer navegação)

Nada de Chrome acontece antes disto. Nem `navigate`, nem `tabs_create`, nem screenshot.

Leia `references/escolha-da-maquina.md` antes de conectar ao Chrome, em todo uso e a cada troca de
máquina: é o procedimento completo, com o texto exato da pergunta.

## Passo 1 — entrar

```
navigate → https://app.monitorcontabil.com.br/cnd-federal/visualizar
```

Se a sessão estiver viva, a tabela carrega: siga para o passo 2. Se cair em `/login`, vale o
protocolo abaixo.

Leia `references/login.md` quando cair em `/login`, antes de tocar em qualquer campo.

## Passo 2 — injetar o driver

Leia `assets/mc-lib.js` e cole **todo** o conteúdo em:

```
javascript_tool { action:'javascript_exec', tabId:<id>, text:<conteúdo do arquivo> }
```

Retorna `MC pronto | linhas=45 | total=45`. A partir daí:

Leia `references/driver-mc.md` quando precisar da assinatura ou do retorno de uma chamada da `MC`.

Rotas, colunas e ações de cada tela: **`references/mapa-sistema.md`**.
Receitas prontas por tipo de tarefa: **`references/receitas.md`**.

Leia o mapa quando precisar de rota, coluna, ação, botão de barra ou valor de filtro de uma tela.
Leia as receitas quando a tarefa for recorrente: certidões, Caixa Postal, atualização em lote,
parcelamentos, DCTFWeb/DAS, envio ao cliente, varredura multi-tela.

## Passo 3 — executar a tarefa

Traduza o pedido do usuário para o par (tela, operação) usando o mapa, rode, e **releia sempre
`MC.dump()` depois de qualquer filtro** (o SPA leva ~2 s para trocar os dados).

Exemplo verificado ponta a ponta — motivo de cada CND irregular:

```js
MC.dump().filter(r=>r['Situação']==='Irregular').map(r=>r._i)   // → 24 índices
MC.verVarias([0,6,9])                                            // aguarde ~24 s
window.MCOUT                                                     // teor de cada certidão
```

## Passo 4 — entregar

Resuma no chat: número de empresas afetadas, o recorte pedido, e a tabela. Se algo ficou de fora
(consulta que falhou, empresa sem certificado), **diga explicitamente quais e por quê**.

## Créditos — protocolo obrigatório

Leia `references/creditos.md` antes de qualquer ação que consome crédito (lista na regra 4): traz
a sequência orçar, pedir o "pode", executar e reportar.

## Quando algo fugir do esperado

Leia `references/armadilhas.md` quando aparecer erro, retorno vazio ou leitura que não bate com a
tela. Comece pela seção final, "Sintomas mais comuns"; se não estiver lá, veja os itens 1 a 20.
