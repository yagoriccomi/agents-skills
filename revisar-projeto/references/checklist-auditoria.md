# Checklist de auditoria

Consulta para a skill `revisar-projeto`. Leia a seção da frente que está auditando. Ajuste os caminhos dos comandos (`src/`, `app/`, `api/`) à estrutura do projeto e restrinja-os ao escopo pedido.

## Inventário (repositório inteiro)

```bash
ls -la                      # raiz: manifestos, Dockerfile, .env, CI
cat package.json 2>/dev/null; cat requirements.txt 2>/dev/null; cat go.mod 2>/dev/null
cat pom.xml 2>/dev/null;     cat composer.json 2>/dev/null

find . -type f -not -path '*/node_modules/*' -not -path '*/.git/*' \
  -not -path '*/dist/*' -not -path '*/build/*' | head -300
```

Leitura integral: autenticação e autorização, acesso a dados (queries e ORM), configuração (`.env`, `config/*`, `settings`), `Dockerfile` e compose, CI/CD, controllers e rotas expostos.

## Arquitetura e código

- Comunicação entre front-end ou mobile, backend e banco: quem fala com quem, e onde o dado sensível nasce, trafega e fica.
- Camadas misturadas: regra de negócio no controller, SQL fora do repositório, HTTP dentro do domínio.
- Função com mais de uma responsabilidade; classe que instancia a própria dependência concreta.
- Complexidade ciclomática alta: muitos `if/else` e laços aninhados.
- Tipagem fraca (`any`, retorno sem tipo) nas fronteiras.
- Duplicação, código morto, número e texto mágicos, nome que não revela intenção.
- Erros lógicos: off-by-one, nulo ou indefinido não tratado, `await` ausente, condição invertida, recurso não fechado, exceção engolida.
- Estado em memória do servidor que impede escalar; API sem versionamento.

## OWASP Top 10

| Categoria | O que procurar |
|---|---|
| Injeção (SQL, comando) | concatenação de texto em query; falta de query parametrizada ou ORM |
| XSS | entrada renderizada sem escape, `innerHTML`, `dangerouslySetInnerHTML`, `v-html` |
| CSRF | mutação autenticada por cookie de sessão sem token anti-CSRF |
| Autenticação e JWT | segredo fraco ou fixo, sem expiração, `alg:none`, sessão insegura, senha sem hash forte |
| Segredos expostos | chave, token ou senha no código ou versionados |
| Controle de acesso | falta de checagem de permissão, IDOR, credencial com privilégio demais |
| Configuração insegura | CORS `*`, sem CSP ou HSTS, debug ligado, stack trace na resposta |
| Sem limite | login e escrita sem rate limiting; upload e JSON sem limite de tamanho |
| Dependências vulneráveis | biblioteca desatualizada com CVE conhecido |

Dependências: em auditoria do repositório inteiro, um scan, uma vez (`npm audit --omit=dev`, `pip-audit` ou `osv-scanner -r .`). Em escopo menor, não rode. Para análise de CVE a fundo, a skill é `seguranca-projeto`.

## As cinco causas de vazamento

Quando vulnerável, o achado é Risco Crítico.

### V1 — Banco sem RLS (Row Level Security)

Supabase, Firebase e equivalentes vêm com RLS ou regras desativados por padrão. A chave pública vive no front-end; sem policy por linha, qualquer usuário lê a tabela inteira.

Procure tabelas sem `enable row level security`, policies `using (true)`, regras Firestore `allow read, write: if true` (ou liberadas por data) e uso de `service_role` ou Admin SDK fora do servidor, que ignora o RLS.

```bash
grep -rn "enable row level security\|create policy" supabase/ migrations/
grep -rn "allow read\|allow write\|if true" firestore.rules storage.rules
grep -rn "SERVICE_ROLE\|serviceAccount\|admin.initializeApp" src/ app/ pages/
```

Como corrigir: RLS ligado em toda tabela com dado de usuário (`alter table X enable row level security` e `force`), policy por dono (`using (auth.uid() = user_id)`), padrão negado no Firestore, `service_role` só no servidor. Validação: autenticar como usuário comum e tentar ler a linha de outro.

### V2 — Autorização decidida no front-end

O navegador decide quem é administrador. O atacante troca `role: "user"` por `"admin"` no `localStorage`, no estado ou no corpo da requisição.

```bash
grep -rn "localStorage.getItem\|sessionStorage.getItem" src/ | grep -i "role\|admin\|perm\|plan"
grep -rn "isAdmin\|user.role ===\|hasPermission" src/components/ src/pages/ app/
grep -rn "req.body.role\|req.headers\['x-user\|req.query.userId" src/ api/
```

Como corrigir: autorização no servidor, com papel lido de claim assinada no token verificado (ou consultado no banco por `user.id`), nunca de campo enviado pelo cliente. Middleware de autenticação e de papel em toda rota que muta estado; no front, `isAdmin` só esconde botão.

### V3 — IDOR

A rota busca o registro pelo ID recebido sem checar se pertence ao usuário autenticado. Com ID sequencial, o atacante percorre `/api/invoices/1`, `/2`, `/3`.

```bash
grep -rn "findUnique\|findById\|findOne\|WHERE id =" src/ api/ | grep -v "userId\|owner\|tenant"
grep -rn "req.params.id\|params.id\|pathParameters" src/ api/
```

Como corrigir: o dono entra na cláusula de filtro, não em um `if` posterior (`findFirst({ where: { id, userId: req.user.id } })`), e a resposta é `404`, não `403`. Mesma regra para `update`, `delete`, download e URL assinada. UUID no lugar de ID sequencial ajuda, mas não substitui a checagem de posse.

### V4 — Segredo no código

Chave de API ou credencial no código-fonte, no bundle do front-end ou no binário mobile. O que chega ao cliente é público.

```bash
grep -rniE "sk_live|sk_test|AKIA[0-9A-Z]{16}|AIza[0-9A-Za-z_-]{35}|xoxb-|ghp_|-----BEGIN (RSA |EC )?PRIVATE KEY" . --exclude-dir=node_modules
grep -rniE "(api[_-]?key|secret|password|token)\s*[:=]\s*['\"][^'\"]{8,}" src/ app/ --exclude-dir=node_modules
git log -p --all -S "sk_live" | head -50      # histórico: só em auditoria do repositório inteiro, uma vez
```

Como corrigir, nesta ordem: rotacionar a chave (apagar do código não revoga); mover para variável de ambiente e cofre do provedor; `.env` no `.gitignore` e `.env.example` só com nomes e placeholders; limpar o histórico (`git filter-repo` ou BFG); ligar secret scanning (`gitleaks`) no CI. Segredo que precisa ser secreto não existe no cliente: use endpoint intermediário no backend.

### V5 — Input sem tratamento (XSS)

Dado do usuário salvo e renderizado sem validação nem sanitização; o script injetado executa no navegador de outros usuários ou do administrador.

```bash
grep -rn "innerHTML\|outerHTML\|dangerouslySetInnerHTML\|v-html\|document.write\|eval(" src/ app/
grep -rn "bypassSecurityTrust\|trustAsHtml\|render_template_string" src/ templates/
grep -rnF -e "|safe" -e "{{{" src/ templates/   # Jinja/Handlebars renderizando sem escape
```

Como corrigir, em três camadas: validação de schema na entrada, no servidor (zod, joi, pydantic); escape na saída pelo framework, com DOMPurify só quando HTML rico for requisito real; CSP sem `unsafe-inline` e cookie `HttpOnly; Secure; SameSite`. A mesma entrada sem tratamento alimenta SQL Injection: parametrize toda query.

## LGPD (Lei 13.709/2018)

Rastreie o dado pessoal: CPF, RG, e-mail, telefone, cartão, dados de saúde.

- **Log:** CPF, cartão, senha e token nunca em claro. Procure `console.log`, `logger.*` e `print` com objeto de usuário inteiro.
- **Criptografia:** campos sensíveis cifrados em repouso; HTTPS em todo o tráfego.
- **Minimização e base legal:** coleta além do necessário para a finalidade.
- **Exclusão e portabilidade:** existe rota ou processo para apagar e exportar os dados do titular? A ausência é, por si só, Risco Crítico.
- **Consentimento e retenção:** dado guardado sem prazo ou sem finalidade declarada.

Cada achado de dado pessoal entra em Risco Crítico, com a brecha legal nomeada.

## Performance e infraestrutura

- N+1: query dentro de laço.
- Listagem sem paginação.
- Coluna de `WHERE`, `JOIN` ou `ORDER BY` sem índice; consulta frequente e cara sem cache.
- Trabalho pesado síncrono que deveria ir para fila.
- Conexão de banco aberta por requisição, sem pool.
- `Dockerfile` sem multi-stage, com imagem pesada ou rodando como root.
- Segredo no compose ou configuração fixa no código em vez de variável de ambiente.
- Falta de health check.

Aponte pelo código, sem medir. Medição e otimização são da skill `otimizar-performance-projeto`.

## Conferência de cobertura

Antes de escrever o relatório, marque cada área do escopo como lida (com o caminho), não encontrada ou não lida:

- Autenticação e autorização
- Rotas e controllers expostos
- Acesso a dados (queries e ORM)
- Configuração, `.env` e segredos
- `Dockerfile` e compose
- CI/CD
- Pontos de log com possível dado pessoal
- Regras do banco (RLS, Firestore)

Área que existe no escopo e não foi lida: leia antes de concluir. O que ficou sem acesso aparece no Resumo Executivo como "não auditado".

Sobre "não se aplica": se o projeto usa Supabase ou Firebase, V1 se aplica; se tem front-end com papéis, V2 se aplica; se expõe rota por ID, V3 se aplica.
