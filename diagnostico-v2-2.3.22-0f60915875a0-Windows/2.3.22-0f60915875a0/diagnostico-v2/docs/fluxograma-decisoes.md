# Fluxograma de decisões e conclusões — diagnostico-v2

Numeração hierárquica: `N` = etapa, `N.M` = decisão da etapa, `N.M.K` = solução ou conclusão. Fontes: `SKILL.md`,
`references/tickets.md`, `references/orquestracao.md`, `references/fluxo.md`.

```mermaid
flowchart TD
    S0([0 · Pasta do cliente]) --> D0{0.1 · Tracker existe?}
    D0 -- não --> D0a{0.1.1 · Painel Final já concluído?}
    D0a -- sim --> P0a[0.1.1.1 · Atualização incremental do PF<br/>pula o fluxo de tickets]
    D0a -- não --> P0b[0.1.1.2 · tickets.py iniciar<br/>v1 sem tracker: juntar guarda em _antes_dos_tickets]
    D0 -- sim --> P0c[0.1.2 · Retomada: supervisor recusa duplicata<br/>claimed órfão passa pelo aceite]
    P0b --> V0
    P0c --> D0c{0.1.2.1 · Ticket aguardando-diego?}
    D0c -- sim --> P0d[0.1.2.1.1 · Mostra a pergunta antes de tudo]
    D0c -- não --> V0
    P0d --> V0

    V0[0.2 · Versão fixada em versao.json] --> D0v{0.2.1 · Mudar versão no meio?}
    D0v -- não --> E1
    D0v -- sim --> P0v[0.2.1.1 · --migrar-versao motivo<br/>evento + ADR + decisoes.md; aceite reabre só o que caiu]
    P0v --> E1

    E1[1 · Setup · ticket 01<br/>setup-matt-pocock-skills] --> E2
    E2[2 · Preparação · 02 a 05] --> D2a{2.1 · Manifesto do BAT}
    D2a -- apta --> P2a[2.1.1 · Reaproveita o BAT, sem F1]
    D2a -- nao_apta --> P2b[2.1.2 · Roda F1 com os motivos]
    D2a -- ausente ou vencido --> P2c[2.1.3 · Preparação anterior + limitação registrada<br/>pendências viram indícios BAT_*]
    P2a & P2b & P2c --> D2b{2.2 · Consultas 098/100/101 faltam?}
    D2b -- sim --> P2d[2.2.1 · Roda a Central sem perguntar]
    D2b -- não --> D2c
    P2d --> D2c{2.3 · Portões · 05}
    D2c --> P2e[2.3.1 · Regime: cruza 0110, ECF, M200/M600, DCTF<br/>divergência é achado]
    D2c --> P2f[2.3.2 · Virada de regime: F150 e estoque de abertura]
    D2c --> P2g[2.3.3 · Situação Fiscal: certidão, DAU, parcelamento, Cadin]
    P2e & P2f & P2g --> E3

    E3[3 · Plano · 06 · to-spec<br/>universo vindo dos arquivos, um dono por item] --> E4
    E4[4 · Tickets · 07 · to-tickets<br/>gera frentes 10 a 79] --> E5

    E5[5 · Investigação · frentes 10-79, 80, 81] --> D5a{5.1 · Triagem de monetização}
    D5a -- aprofundar --> P5a[5.1.1 · Investigação longa / subagente / pedido ao cliente]
    D5a -- checagem pontual --> P5b[5.1.2 · Verificação mais barata primeiro]
    D5a -- registrar e seguir --> P5c[5.1.3 · Fica na carteira, frente para]
    P5a & P5b --> D5b{5.2 · Achado tem valor?}
    D5b -- sim --> D5c{5.2.1 · Memória de cálculo reconstrói?}
    D5c -- não --> P5d[5.2.1.1 · Reprovado: sem valor no total]
    D5c -- sim --> D5d{5.2.2 · Pago a maior / indébito?}
    D5d -- sim --> D5e{5.2.2.1 · Checagem 5b: PER/DCOMP, busca, absorções, duplicidade}
    D5e -- incompleta --> P5e[5.2.2.1.1 · Vai para A conferir, fora do total]
    D5e -- completa --> D5f
    D5d -- não --> D5f{5.2.3 · Valor até R$ 3.000?}
    D5f -- sim, comum --> P5f[5.2.3.1 · Imaterial: não vira linha]
    D5f -- sim, impedido ou tese obrigatória --> P5g[5.2.3.2 · Registra mesmo imaterial<br/>impedido fica fora dos totais]
    D5f -- não --> D5g{5.2.4 · Natureza}
    D5g -- pacificado --> P5h[5.2.4.1 · Oportunidade no subtotal executável]
    D5g -- não pacificado --> P5i[5.2.4.2 · Tese, grau Alto, fora do subtotal administrativo]
    D5g -- risco --> P5j[5.2.4.3 · Risco com estimativa e condição de validação]
    D5b -- não --> D5h{5.3 · Falta documento do cliente?}
    D5h -- sim --> P5k[5.3.1 · apresentacao.documentos: documento + conferir<br/>estimada: apos_receber; vai ao 95]
    D5h -- não --> P5l[5.3.2 · Conclusão sem valor registrada]
    P5h & P5i & P5j & P5g & P5k & P5l & P5f & P5c & P5d & P5e --> D5i

    D5i{5.4 · Lacuna ou dúvida} -- técnica --> P5m[5.4.1 · Decide pela fonte primária, grava ADR do cliente]
    D5i -- fato --> P5n[5.4.2 · Busca: é trabalho, não pergunta]
    D5i -- comercial / regra compartilhada / ação externa --> P5o[5.4.3 · aguardando-diego, uma pergunta, outros seguem]
    D5i -- nenhuma --> D5j
    P5m & P5n & P5o --> D5j{5.5 · Achado fora do escopo?}
    D5j -- antes do 90 --> P5p[5.5.1 · Novo ticket de frente, Blocked by 07]
    D5j -- depois do 90 --> P5q[5.5.2 · Vai à revisão 92 como omissão]
    D5j -- não --> A5
    P5p & P5q --> A5

    A5{5.6 · tickets.py aceite NN} -- reprovado --> P5r[5.6.1 · Lista do que falta volta ao worker<br/>até o teto de tentativas]
    P5r --> D5k{5.6.1.1 · Teto atingido?}
    D5k -- não --> E5
    D5k -- sim --> P5s[5.6.1.1.1 · PAUSA: decisão do usuário, sem contornar]
    A5 -- verde --> P5t[5.6.2 · status done; dependentes que caem são REABERTOS]
    P5t --> D5l{5.7 · Falha durante a frente?}
    D5l -- erro da skill --> P5u[5.7.1 · melhorias.md com o comando; frente segue com limitação]
    D5l -- passageira --> P5v[5.7.2 · Repete uma vez]
    D5l -- não --> E6
    P5u & P5v --> E6

    E6[6 · Fechamento · 90 a 97] --> P6a[6.1 · 90 Registrar: junta as saídas]
    P6a --> D6a{6.2 · 91 Fechar: algum ticket abaixo de 90 sem done?}
    D6a -- sim --> P6b[6.2.1 · fechar.py recusa]
    D6a -- não --> P6c[6.3 · 92 Revisão independente · code-review]
    P6c --> P6d[6.4 · 93 Correção única nas saídas apontadas<br/>prova de novo o aceite de todos]
    P6d --> P6e[6.5 · 94 Fechar final]
    P6e --> P6f[6.6 · 95 Pedido de documentos · to-questionnaire]
    P6e --> P6g[6.7 · 96 Conferência e Painel PF]
    P6f & P6g --> P6h[6.8 · 97 Retro]
    P6h --> D6b{6.9 · tickets.py situacao = 0?}
    D6b -- não --> E5
    D6b -- sim --> E7

    E7[7 · Painel PF aberto] --> D7a{7.1 · Item aprovado no painel?}
    D7a -- não --> P7a[7.1.1 · Botão gerar recusa]
    D7a -- sim --> P7b[7.2 · 98 sob pedido: planilha Pool, evidências, Sumário, e-mail]
    P7b --> D7b{7.3 · Planilha passa no conferidor WGM?}
    D7b -- não --> P7c[7.3.1 · Corrige pela rota oficial; nada vai ao P:]
    D7b -- sim --> F([7.3.2 · Entrega ao lado da atual, sem sobrescrever])
```
