# Checklist por plataforma, bibliotecas e scans

Consulta para a skill `seguranca-projeto`. Leia a seção da plataforma que o escopo tem. Em auditoria do repositório inteiro, percorra todas as que existem no projeto.

## Web

- CSP sem `unsafe-inline` e sem `unsafe-eval`; HSTS; `X-Content-Type-Options`; `frame-ancestors` restrito.
- CORS restrito a domínios confiáveis. `*` com credenciais é brecha.
- Cookie de sessão `HttpOnly; Secure; SameSite`.
- Token anti-CSRF em toda mutação autenticada por cookie.
- Saída escapada pelo framework; HTML rico só sanitizado.
- Nenhum segredo no bundle (variável pública do build é pública).

## API

- Toda rota que lê dado de usuário ou muta estado passa por autenticação e por checagem de permissão no servidor.
- JWT: assinatura verificada, algoritmo forte fixado no servidor, sem `alg:none`, expiração curta, segredo forte fora do código.
- Rate limiting em login, recuperação de senha e escrita; bloqueio progressivo contra força bruta.
- Limite de tamanho de payload e de upload; validação de schema na entrada.
- Erro sem stack trace nem detalhe interno na resposta.
- Posse do registro na cláusula de filtro de toda busca por ID.

## Mobile

- Nenhuma chave secreta no binário; chamada sensível passa por endpoint do backend.
- Ofuscação ligada no build de release (ProGuard ou R8 no Android; ferramenta equivalente no iOS).
- Pinning de certificado nas chamadas à API própria.
- Banco local (SQLite, Realm) e arquivos com dado sensível criptografados em repouso; token em armazenamento seguro do sistema (Keychain, Keystore), não em preferências em texto claro.
- Log de release sem token nem dado pessoal.

## Banco de dados

- Query parametrizada ou ORM; nenhuma concatenação de entrada em SQL.
- RLS ou regra equivalente em toda tabela acessada pelo cliente.
- Credencial da aplicação com o menor privilégio necessário; nada de superusuário.
- Senha com hash lento e salt (bcrypt ou Argon2); nunca MD5, SHA simples ou cifra reversível.
- Dado sensível (documento, cartão, saúde) criptografado em repouso.
- Backup protegido e fora de acesso público.

## Infraestrutura e pipeline

- HTTPS em todo o tráfego, inclusive o interno.
- Segredo em variável de ambiente ou cofre; `.env` no `.gitignore`; nada de segredo em `docker-compose.yml`, `Dockerfile` ou manifesto de CI.
- Contêiner sem usuário root e com imagem base atualizada.
- Debug desligado em produção.
- Log sem senha, token ou dado pessoal em claro.

## Bibliotecas de blindagem

| Necessidade | Opções |
|---|---|
| Headers de segurança | `helmet` (Node), `django-csp` e `SecurityMiddleware` (Django), `secure` (Python) |
| Rate limiting | `express-rate-limit`, `@fastify/rate-limit`, `slowapi` (FastAPI), `django-ratelimit` |
| Validação de schema | `zod`, `joi`, `pydantic` |
| Sanitização de HTML | `DOMPurify`, `bleach` |
| Hash de senha | `argon2`, `bcrypt` |
| Ofuscação mobile | ProGuard, R8 |

Use o que o projeto já tem antes de sugerir biblioteca nova.

## Scan de dependências (CVE)

Rode uma vez por auditoria, o comando da stack do projeto. Sem a ferramenta instalada, diga isso no relatório em vez de instalar por conta própria.

| Stack | Comando |
|---|---|
| Node | `npm audit --omit=dev` (ou `pnpm audit --prod`, `yarn npm audit`) |
| Python | `pip-audit` |
| Go | `govulncheck ./...` |
| Rust | `cargo audit` |
| Ruby | `bundle audit check --update` |
| Qualquer lockfile | `osv-scanner -r .` |
| Imagem e sistema de arquivos | `trivy fs .` |

Relate CVE crítico e alto com pacote, versão instalada e versão corrigida. Atualização de versão maior é decisão do usuário.

## Scan de segredos

```bash
gitleaks detect --source . --redact
```

Cobre o código e o histórico do Git em uma execução.

## Proteção contínua

Sugira, sem configurar por conta própria: auditoria de dependências (Dependabot, Snyk ou `osv-scanner`) e secret scanning (`gitleaks`) como etapa do pipeline, bloqueando o build em CVE crítico ou segredo detectado. A configuração da esteira é da skill `configurar-ci-cd-projeto`.
