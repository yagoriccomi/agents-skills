---
name: discover-routes
description: Lista as rotas de um app TanStack Start (rotas por arquivo em src/routes) e marca quais são protegidas pelo layout _app
category: discovery
---

# Skill: Descobrir rotas (TanStack Start)

Gera `DIR/rotas.json` (`DIR` = `~/.cache/qa-v9/<projeto>/<feature>/`, fora do projeto). Serve para uma coisa: saber onde cada história pode acontecer e quais páginas exigem login. Não é o que decide o que testar; quem decide é a spec.

## Entradas

- `project_root`: raiz do projeto.
- `out_dir`: `DIR` (fora do projeto).

## Passos

### 1. Ler a lista pronta, se existir

`src/routeTree.gen.ts` é gerado pelo plugin do TanStack Router e traz todas as rotas com o caminho final (`fullPaths`/`FileRoutesByFullPath`). Se existir, é a fonte. Se estiver velho ou faltar, rode `npm run build` ou deixe o `npm run dev` rodando um instante (o plugin regera).

### 2. Cruzar com os arquivos

`find src/routes -type f`. Para cada arquivo, aplique as regras de `system_files/TanStackStartPatterns.md`:

- ignore `__root.tsx`, `routeTree.gen.ts` e tudo com prefixo `-`;
- `api/**` e arquivos que só declaram handlers HTTP (sem `component`) são **rotas de servidor**: guarde em `api`, fora da lista de páginas;
- arquivo dentro de `_app/` (ou com `_app` no começo do nome) é **protegido**: herda o guard do `_app.tsx`;
- `$param` é dinâmico: anote o parâmetro e, se a spec ou o banco de teste der um valor, um exemplo.

### 3. Confirmar o guard

Abra `src/routes/_app.tsx` (e qualquer `beforeLoad` solto) e registre o que ele faz: para onde redireciona, se carrega o `redirect` na URL. Rota fora de `_app/` que mexe em dado da pessoa sem `beforeLoad` é suspeita: anote em `observacoes`, não como defeito (quem julga é a verificação no navegador).

### 4. Menu

Se existir uma lista única do menu (no template, `mainNav` em `src/components/app-sidebar.tsx`), leia: ela mostra por onde a pessoa chega a cada página sem digitar a URL.

## Saída (`rotas.json`)

```json
{
  "gerado_em": "2026-11-15T12:00:00-03:00",
  "fonte": "src/routeTree.gen.ts + src/routes/",
  "paginas": [
    { "caminho": "/login", "arquivo": "src/routes/login.tsx", "protegida": false },
    { "caminho": "/app/clientes", "arquivo": "src/routes/_app/app/clientes.tsx", "protegida": true, "menu": "Clientes" },
    { "caminho": "/blog/$slug", "arquivo": "src/routes/blog/$slug.tsx", "protegida": false, "dinamica": ["slug"] }
  ],
  "api": [
    { "caminho": "/api/avatar", "arquivo": "src/routes/api/avatar.ts", "metodos": ["POST"] }
  ],
  "guard": { "arquivo": "src/routes/_app.tsx", "redireciona_para": "/login", "guarda_destino": true },
  "observacoes": []
}
```

## Relato ao usuário

Uma linha: `N páginas (M protegidas), K rotas de API. Guard em src/routes/_app.tsx.`
