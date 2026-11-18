---
name: otimizar-performance-projeto
description: "Analisa e otimiza gargalos de I/O, CPU, renderização do frontend (React/Vite) e banco de dados (Node.js). Aplica paginação, caching e otimização de bundle. ACIONAR sempre que o usuário disser: otimizar performance, melhorar velocidade, analisar gargalos, site lento, query demorada, otimizar react, resolver N+1."
---

# Otimizar Performance do Projeto

Meça, ache o gargalo real e altere só o trecho que causa a perda. Código legível e rápido o bastante não é tocado.

## Regras

1. **Só otimize gargalo medido.** Sem número (tempo, contagem de queries, tamanho de bundle, contagem de renders), não há otimização: meça primeiro. Suposição não justifica mudança.
2. **Meça antes e depois, do mesmo jeito.** Mesmo cenário, mesmo dado, mesma ferramenta. O ganho declarado é a diferença entre as duas medições; estimativa é marcada como "esperado".
3. **O escopo é a queixa.** A tela, a rota ou a query que o usuário apontou. Varredura de performance do projeto inteiro só quando o pedido é esse. Outro gargalo visto no caminho vai para o relato, não para o código.
4. **Uma causa por vez.** Aplique uma otimização, meça, e só então decida a próxima. Pare quando o alvo estiver aceitável.
5. **Comportamento e legibilidade ficam.** A otimização não muda resultado nem contrato, e não deixa o código ilegível.
6. **Medição cara roda uma vez por rodada.** Build de produção para analisar bundle, teste de carga e profiler: uma execução antes e uma depois, não a cada tentativa.

## Onde procurar

Classifique a camada dominante antes de abrir o código.

| Camada | Sintomas e causas comuns | Como medir |
|---|---|---|
| **Banco** | N+1 (query dentro de laço), coluna de `WHERE`, `JOIN` ou `ORDER BY` sem índice, agregação feita em memória | Log de queries do ORM com contagem por requisição; `EXPLAIN ANALYZE` |
| **Backend (Node.js)** | Laço `O(n²)`, trabalho síncrono que trava o event loop, listagem sem paginação, consulta cara e frequente sem cache, conexão aberta por requisição | Tempo por rota (log ou `console.time`), `node --prof` ou `clinic` quando a causa não aparece |
| **Frontend (React)** | Re-render em cascata, cálculo refeito a cada render, lista longa sem virtualização, estado posicionado alto demais | React DevTools Profiler |
| **Bundle e assets (Vite)** | Dependência pesada importada de forma síncrona, rota sem code splitting, imagem grande sem compressão | Relatório do build (`rollup-plugin-visualizer`), aba Network |

## Técnicas

Use a que responde à causa medida.

- **N+1:** eager loading, `JOIN` ou `IN`; agregação no banco.
- **Consulta lenta:** índice na coluna quente, confirmado pelo plano de execução. Índice novo vai em migration; em tabela grande, confirme antes de aplicar em banco real.
- **Listagem:** paginação por cursor ou `offset`/`limit`.
- **Consulta cara e estável:** cache com chave, TTL e invalidação definidos. Cache sem invalidação serve dado velho.
- **Conexões:** pool reutilizado.
- **Trabalho pesado** (relatório, e-mail, integração lenta): fila ou processamento assíncrono.
- **React:** `useMemo` para cálculo derivado caro, `useCallback` para função passada a filho memoizado, `React.memo` para componente puro. Só depois de o Profiler mostrar o re-render; reposicionar o estado costuma resolver antes de memoizar.
- **Carregamento:** `React.lazy` e `import()` dinâmico por rota, vendors pesados em chunk próprio, lazy loading de imagem fora da tela, imagem em WebP comprimida, de preferência por CDN.
- **Polling repetido:** WebSocket ou SSE, quando o dado muda com frequência.

## Fluxo

1. **Reproduzir e medir.** Defina o cenário (qual tela, rota ou query, com qual volume de dado) e registre o número de partida. Se não der para medir no ambiente disponível, diga o que falta e peça ao usuário a medição ou o acesso; não otimize no escuro.
2. **Localizar.** Camada dominante e, nela, o `arquivo:linha` responsável. Diga em uma ou duas linhas a causa e a evidência.
3. **Corrigir** só esse trecho, com a técnica da causa.
4. **Medir de novo** no mesmo cenário. Sem ganho relevante: desfaça a mudança e volte ao passo 2.
5. **Verificar o comportamento:** os testes do módulo alterado, uma vez. A suíte completa não faz parte desta skill.
6. **Relatar** com a tabela abaixo.

## Relato

Para cada gargalo tratado: o trecho alterado e a tabela.

```markdown
| Métrica             | Antes           | Depois          | Técnica             |
|---------------------|-----------------|-----------------|---------------------|
| Queries por request | 201 (1 + 200)   | 1               | JOIN no lugar do N+1 |
| Tempo da query      | 1200 ms         | 40 ms           | Índice em `pedido.cliente_id` |
| Bundle inicial      | 1,8 MB          | 480 KB          | Code splitting por rota |
```

Número medido entra como está; estimativa leva "(esperado)". Trecho investigado que já estava aceitável entra em uma linha: "medido, dentro do aceitável, não alterado". Gargalo visto fora do escopo: uma linha, sem correção.

## Não faça

- Otimizar sem medição, ou anunciar ganho sem a tabela de antes e depois.
- Memoizar tudo no React por reflexo.
- Microotimização que piora a leitura sem ganho mensurável.
- Cache sem TTL e sem invalidação.
- Varrer o projeto inteiro atrás de gargalo quando a queixa é de uma tela ou rota.
- Repetir build, teste de carga ou suíte de testes a cada tentativa.
- Criar índice ou alterar esquema em banco real sem confirmação.
