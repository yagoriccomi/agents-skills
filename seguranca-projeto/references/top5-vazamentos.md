# As cinco causas de vazamento: como achar e como corrigir

Consulta para a skill `seguranca-projeto`. Leia a seção da causa que você vai verificar ou corrigir. Ajuste os caminhos dos comandos (`src/`, `app/`, `api/`) à estrutura do projeto e ao escopo pedido.

## V1 — Banco sem RLS (Row Level Security)

**Risco.** Supabase, Firebase e plataformas equivalentes costumam vir com RLS ou regras de permissão desativados por padrão. A chave pública (`anon`, SDK do cliente) vive no front-end e é visível a qualquer um. Sem policy por linha, qualquer usuário autenticado, às vezes até anônimo, lê a tabela inteira.

**Como achar.** Tabelas sem `enable row level security`, policies com `using (true)`, regras Firestore do tipo `allow read, write: if true` (ou liberadas por data), e uso da `service_role` ou do Admin SDK fora do servidor: essa chave ignora o RLS.

```bash
grep -rn "enable row level security\|create policy" supabase/ migrations/
grep -rn "allow read\|allow write\|if true" firestore.rules storage.rules
grep -rn "SERVICE_ROLE\|serviceAccount\|admin.initializeApp" src/ app/ pages/
```

**Como corrigir.** Ligue o RLS em toda tabela com dado de usuário e escreva policy por dono. Negar é o padrão; liberar é a exceção explícita.

```sql
-- Supabase / Postgres: RLS ligado e cada linha restrita ao seu dono
alter table public.pedidos enable row level security;
alter table public.pedidos force row level security;  -- vale inclusive para o owner da tabela

create policy "dono_le_o_proprio_pedido"
  on public.pedidos for select
  using (auth.uid() = user_id);

create policy "dono_escreve_o_proprio_pedido"
  on public.pedidos for insert
  with check (auth.uid() = user_id);

create policy "dono_atualiza_o_proprio_pedido"
  on public.pedidos for update
  using (auth.uid() = user_id) with check (auth.uid() = user_id);
```

```javascript
// Firestore: nada é público até que a regra prove o contrário
rules_version = '2';
service cloud.firestore {
  match /databases/{database}/documents {
    match /{document=**} { allow read, write: if false; }   // padrão: negado
    match /pedidos/{pedidoId} {
      allow read, update, delete: if request.auth != null
                                  && request.auth.uid == resource.data.userId;
      allow create: if request.auth != null
                    && request.auth.uid == request.resource.data.userId;
    }
  }
}
```

Valide de fora: autentique-se como usuário comum e tente ler a linha de outro. Se voltar dado, o RLS não está fechado. A `service_role` fica só no servidor.

## V2 — Autorização decidida no front-end

**Risco.** O navegador decide quem é administrador. O atacante abre o DevTools, troca `role: "user"` por `role: "admin"` no `localStorage`, no estado do app ou no corpo da requisição, e a tela de administrador abre. Tudo que roda no cliente é sugestão, não controle.

**Como achar.**

```bash
grep -rn "localStorage.getItem\|sessionStorage.getItem" src/ | grep -i "role\|admin\|perm\|plan"
grep -rn "isAdmin\|user.role ===\|hasPermission" src/components/ src/pages/ app/
grep -rn "req.body.role\|req.headers\['x-user\|req.query.userId" src/ api/
```

**Como corrigir.** A autorização mora no servidor, derivada de um token verificado, nunca de um campo enviado pelo cliente. No front, `isAdmin` serve só para esconder botão.

```typescript
// ERRADO: o navegador decide (o atacante edita o localStorage e vira admin)
if (localStorage.getItem('role') === 'admin') {
  await api.delete(`/users/${id}`);
}

// CERTO: o servidor decide; papel lido do JWT verificado, não do body ou de header cru
// middleware/requireRole.ts
export const requireRole = (...roles: string[]) => (req, res, next) => {
  const user = req.user;                 // preenchido por authenticate() após verificar a assinatura
  if (!user) return res.status(401).json({ error: 'Unauthorized' });
  if (!roles.includes(user.role)) return res.status(403).json({ error: 'Forbidden' });
  next();
};

router.delete('/users/:id', authenticate, requireRole('admin'), deleteUser);
```

O papel vem de claim assinada no token (ou de consulta ao banco por `user.id`), com algoritmo forte e expiração curta. Toda rota que muta estado passa por `authenticate` e pela checagem de papel, inclusive as "internas".

## V3 — IDOR (Insecure Direct Object Reference)

**Risco.** A rota busca o registro pelo ID recebido sem checar se ele pertence ao usuário autenticado. Com ID sequencial, o atacante percorre `/api/invoices/1`, `/2`, `/3` e baixa a base inteira, autenticado como ele mesmo.

**Como achar.** Toda consulta por ID vindo de `req.params` ou `req.query` que não filtre pelo dono.

```bash
grep -rn "findUnique\|findById\|findOne\|get(id)\|WHERE id =" src/ api/ | grep -v "userId\|owner\|tenant"
grep -rn "req.params.id\|params.id\|pathParameters" src/ api/
```

**Como corrigir.** O dono entra na cláusula de filtro, não em um `if` depois da busca. Responda `404`, não `403`: `403` confirma que o registro existe.

```typescript
// ERRADO: basta trocar o número na URL
const invoice = await db.invoice.findUnique({ where: { id: req.params.id } });
return res.json(invoice);

// CERTO: dono na query; o registro alheio não existe para este usuário
const invoice = await db.invoice.findFirst({
  where: { id: req.params.id, userId: req.user.id },   // ou tenantId, em multiempresa
});
if (!invoice) return res.status(404).json({ error: 'Not found' });
return res.json(invoice);
```

Aplique a mesma regra a `update`, `delete`, download de arquivo e URL assinada. Trocar ID sequencial por UUID ou ULID dificulta a enumeração, mas não substitui a checagem de posse. Em Postgres, o RLS de V1 fecha a mesma brecha na camada do banco.

## V4 — Segredo no código

**Risco.** Chaves de API e credenciais (gateway de pagamento, e-mail, storage, `service_role`) dentro do código-fonte viram públicas quando o repositório é publicado; bots varrem repositórios novos em minutos. Vale também para chave embutida em binário mobile ou em bundle de front-end: o que chega ao cliente é público.

**Como achar.** Varra o código e, uma vez, o histórico do Git.

```bash
grep -rniE "sk_live|sk_test|AKIA[0-9A-Z]{16}|AIza[0-9A-Za-z_-]{35}|xoxb-|ghp_|-----BEGIN (RSA |EC )?PRIVATE KEY" . --exclude-dir=node_modules
grep -rniE "(api[_-]?key|secret|password|token)\s*[:=]\s*['\"][^'\"]{8,}" src/ app/ --exclude-dir=node_modules
git log -p --all -S "sk_live" | head -50        # o segredo continua no histórico
gitleaks detect --source . --redact             # alternativa: código e histórico em uma execução
```

**Como corrigir, nesta ordem.**

1. Rotacione a chave. Apagar do código não revoga nada: quem já copiou continua com acesso. Peça confirmação antes.
2. Mova para variável de ambiente, injetada pelo cofre do provedor (Vercel, Render, AWS Secrets Manager, GitHub Secrets).
3. Garanta `.env` no `.gitignore` e publique `.env.example` só com nomes e placeholders.
4. Limpe o histórico (`git filter-repo` ou BFG). O push forçado é combinado com a equipe e confirmado pelo usuário.
5. Ligue secret scanning no CI para travar a próxima tentativa.

```bash
# .gitignore
.env
.env.*
!.env.example

# .env.example  (nomes e placeholders, nunca valores reais)
STRIPE_SECRET_KEY=sk_live_xxxxxxxxxxxxxxxxxxxxx
SUPABASE_SERVICE_ROLE_KEY=xxxxxxxxxxxxxxxxxxxxx
DATABASE_URL=postgresql://user:senha@host:5432/db

# secret scanning no pipeline
gitleaks detect --source . --redact --exit-code 1
```

Em mobile e front-end, chave que precisa ser secreta não pode existir no cliente: crie um endpoint no backend que guarda o segredo e faz a chamada.

## V5 — Input sem tratamento (XSS)

**Risco.** Dado do usuário salvo e renderizado sem validação nem sanitização. O atacante injeta `<script>` em um campo qualquer (nome, comentário, ticket) e o código executa no navegador de outros usuários, ou do administrador que abre o painel: sessão roubada, ações em nome da vítima, dados exfiltrados.

**Como achar.**

```bash
grep -rn "innerHTML\|outerHTML\|dangerouslySetInnerHTML\|v-html\|document.write\|eval(" src/ app/
grep -rn "bypassSecurityTrust\|trustAsHtml\|render_template_string" src/ templates/
grep -rnF -e "|safe" -e "{{{" src/ templates/   # Jinja/Handlebars renderizando sem escape
```

**Como corrigir, em três camadas.**

```typescript
// 1) Validação de schema na entrada, no servidor (lista do que é aceito, não do que é proibido)
import { z } from 'zod';
const ComentarioSchema = z.object({
  autor: z.string().trim().min(1).max(80),
  texto: z.string().trim().min(1).max(2000),
});
const dados = ComentarioSchema.parse(req.body);   // rejeita o que não bate no formato

// 2) Escape na saída: deixe o framework escapar; sanitize só quando HTML rico for requisito real
import DOMPurify from 'isomorphic-dompurify';
const seguro = DOMPurify.sanitize(dados.texto, { ALLOWED_TAGS: ['b', 'i', 'em', 'strong', 'a'] });
```

```javascript
// 3) CSP e cookie protegido: mesmo que um XSS passe, ele não executa nem rouba a sessão
app.use(helmet({
  contentSecurityPolicy: {
    directives: {
      defaultSrc: ["'self'"],
      scriptSrc: ["'self'"],            // sem 'unsafe-inline' e sem 'unsafe-eval'
      objectSrc: ["'none'"],
      frameAncestors: ["'none'"],
    },
  },
}));
res.cookie('session', token, { httpOnly: true, secure: true, sameSite: 'strict' });
```

Validação feita só no front é conveniência de interface; a barreira real é a do servidor. A mesma entrada sem tratamento alimenta SQL Injection e injeção de comando: parametrize toda query.
