# TanStack Start num Cloudflare Worker: o que o /qa precisa saber

O alvo do /qa é um app TanStack Start (React 19 + TanStack Router) rodando num Cloudflare Worker. Este arquivo é só o que muda a forma de testar. Se o `AGENTS.md` do projeto disser outra coisa, o `AGENTS.md` vence.

## Rotas por arquivo (`src/routes/`)

| Arquivo | URL | Observação |
|---|---|---|
| `index.tsx` | `/` | |
| `login.tsx` | `/login` | |
| `blog/index.tsx`, `blog/$slug.tsx` | `/blog`, `/blog/<slug>` | `$param` é segmento dinâmico |
| `a.b.tsx` | `/a/b` | o ponto no nome do arquivo vira barra |
| `_app.tsx` | (não aparece) | rota de layout sem caminho: o `_` não entra na URL. É onde fica o guard da área logada |
| `_app/app/clientes.tsx` | `/app/clientes` | herda o guard do `_app.tsx` |
| `__root.tsx` | (raiz) | cabeçalho, rodapé, `Toaster`; não é página |
| `api/auth/$.ts`, `api/avatar.ts` | `/api/auth/*`, `/api/avatar` | rota de servidor (handler), não é página |
| `-pasta/` ou `-arquivo.tsx` | (ignorado) | prefixo `-` é de apoio, não vira rota |
| `(grupo)/x.tsx` | `/x` | pasta entre parênteses só agrupa |
| `routeTree.gen.ts` | | gerado; a fonte mais segura da lista de rotas (veja `discover-routes`) |

## Onde mora a permissão

Não procure `middleware.ts` nem `getServerSideProps`: não existem.

- **Guard de página:** `beforeLoad` da rota de layout (`_app.tsx`) com `ensureQueryData(sessionQuery)` e `redirect({ to: '/login', search: { redirect } })`. Quem não está logado vai para `/login?redirect=<caminho>`, e volta para o caminho depois do login.
- **Dado por pessoa:** server functions (`createServerFn`, em `src/lib/*-fns.ts`) conferem a sessão e usam o `userId` no `where`. É aqui que se confirma "ninguém de outra conta vê meus clientes".
- **Papéis:** o template não tem papéis (admin, editor). Todo mundo logado é "a pessoa logada". Papel da spec que o código não distingue vira a mesma permissão: registre como "sem distinção no código", não como defeito.
- **Rotas de API que mudam estado** chamam `isCrossSiteRequest(request)` e checam a sessão.

## O que o navegador vê

- **SSR primeiro, hidratação depois.** O HTML chega pronto e o React assume os campos depois. Um `fill` feito cedo demais some. Antes de agir num campo ou botão, espere o React anexar as props (`__reactProps*` no elemento). Em dev a primeira hidratação é lenta, porque o Vite compila sob demanda; dê até 45 s na primeira página.
- **Navegação de cliente.** Link interno não recarrega a página. Por isso "continua salvo depois de recarregar" exige `page.reload()` de verdade, não clicar em outro link e voltar.
- **Dado vem de server function,** com TanStack Query por baixo. Depois de salvar, a lista é invalidada e relida. O defeito clássico é "salvou, mas a lista não recarregou e a tela diz que deu certo".
- **Toasts** (`sonner`) somem sozinhos em poucos segundos: capture a tela logo depois da ação, não no fim.
- **Diálogos:** o foco vai para dentro e `Escape` fecha. Fechar enquanto salva é ignorado de propósito.
- **Cookie de sessão** (`better-auth.session_token`) e cache da sessão em cookie (`better-auth.session_data`, 60 s). Revogar sessão só vale em outro aparelho depois de até 60 s.

## Login do template (código por e-mail)

1. Em `/login`, campo com placeholder `voce@exemplo.com`, botão "Continuar com e-mail".
2. Aparece o campo com placeholder `000000`.
3. No `vite dev`, sem provedor de e-mail, o código sai no log do servidor: `[auth] código de login para <email>: <6 dígitos>`.
4. Digita o código e clica "Entrar".

Os textos acima são os do template. Se o projeto mudou, leia `src/components/auth/` e o `e2e/helpers.ts` dele (`loginWithCode`) e use o que estiver lá. Detalhes de como ler o log e dos limites: `PlaywrightNavegador.md`.

Limites do template: **5 pedidos de código por minuto por IP**; o código vale 10 minutos e tem 3 tentativas; a sessão vale 7 dias.

## O que não existe aqui (não procure)

`next.config.js`, `app/` e `pages/`, `middleware.ts`, `next/link`, `getServerSideProps`, rotas de API em `pages/api`, `NEXT_PUBLIC_*`, `dangerouslySetInnerHTML` como fonte principal de XSS. O que o React escapa por padrão continua escapado.

## Dados de teste

- E-mail: `qa-<persona>-<timestamp>@exemplo.test`. Nunca um e-mail de gente de verdade.
- Nomes e textos de teste começam com `[QA]`, para achar e apagar depois.
- Limpe o que criou no fim (apagando pela própria tela, ou encerrando a conta de teste se a spec tiver essa história). Dado de outra pessoa nunca se toca.
