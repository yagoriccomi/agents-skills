# Autenticação

O template já traz o login pronto, com Better Auth. Esta etapa não monta o login de novo nem sugere extras. **O login é o do template, e só muda se o usuário pedir** ("quero entrar com Google", "precisa de duas etapas"). A etapa registra na spec quem vê o quê e prova no fim que o login funciona com uma pessoa de verdade e que uma conta não vê a outra.

## O que o template já faz

Leia a seção "Auth" e "Encerramento de conta" do `AGENTS.md` do template antes de decidir. Em resumo:

- Login principal por código de 6 dígitos no e-mail. Sem senha, o "esqueci a senha" não existe: o próprio código é a recuperação.
- Google e GitHub opcionais: entram só quando o par de chaves existe. Login com senha vem desligado; ligado, exige verificação de e-mail.
- Limite de requisições nos POST de `/api/auth/*` (menos sair e consultar a sessão), sessão guardada no cookie por 60 segundos, páginas protegidas pelo layout `_app`, mensagens de erro que não revelam se o e-mail tem conta.
- Encerramento de conta em duas fases, com prazo, e trilha de auditoria.
- Cada pessoa vê só os próprios dados: as consultas filtram pelo `userId` da sessão.

## Precedência

O que o template decidiu, registrado no `AGENTS.md`, vence as skills do Better Auth, que são genéricas e escritas para quem monta do zero. A sessão no cookie, o código por e-mail e o encerramento em duas fases são escolhas deliberadas: não "corrija" nenhuma porque uma skill recomenda outra coisa. Depois de registrada, a decisão da spec também vence as skills. Quem achar que está errada para e aponta, em vez de mudar.

## As skills

Copiadas do repositório oficial `better-auth/skills`:

| Skill | Quando |
|---|---|
| [best-practices](catalogo/better-auth/best-practices/SKILL.md) | Todo ticket que mexe na configuração do login: provedor, plugin, campo novo no usuário, e-mail de conta. |
| [security](catalogo/better-auth-security/security/SKILL.md) | Junto da best-practices, quando o ticket mexe em sessão, cookie, provedor ou cria endpoint público. E no fim, na etapa de segurança. |
| [organization](catalogo/better-auth/organization/SKILL.md) | Equipe na mesma conta, convites, papéis. |
| [twoFactor](catalogo/better-auth/twoFactor/SKILL.md) | Verificação em duas etapas. |
| [emailAndPassword](catalogo/better-auth/emailAndPassword/SKILL.md) | Só se o produto ligar o login com senha. |
| [create-auth](catalogo/better-auth/create-auth/SKILL.md) | Não se aplica: o template já tem o login. Fica para o caso raro de refazer a autenticação. |

Ticket que não toca o login não lê nenhuma delas.

## No grilling

O acesso não faz perguntas próprias. Ele usa duas fontes:

- **A resposta de "quem usa"** da [arquitetura](arquitetura.md). Equipe trabalhando nos mesmos dados não é extra de login: muda quem vê o quê, e exige o plugin de organizações, que o template não tem.
- **O que o pedido disser explicitamente** sobre login: Google, senha, duas etapas, convite, telefone. Só isso entra como mudança. Não sugira nenhum desses.

## Na spec: a seção "Acesso"

1. **Quem entra e como:** cadastro aberto ou só para e-mails permitidos (ou por convite), os métodos de entrada (código por e-mail, Google, senha) e o que muda em relação ao template.
2. **Quem vê o quê:** cada pessoa só os próprios dados, ou a equipe compartilha; com papéis, o que cada papel pode ver e fazer.
3. **A jornada de acesso,** como critérios de aceite que dá para conferir: primeiro acesso de uma pessoa sem conta preparada, entrar, sair, sessão expirada e encerrar conta. Com convite, equipe ou duas etapas, entram também aceitar convite, trocar papel, remover membro e entrar com o segundo fator.
4. **A skill de cada decisão nova:** equipe aponta `organization`, duas etapas aponta `twoFactor`, senha aponta `emailAndPassword`; sempre junto da `best-practices` e da `security`.

**O cadastro é sempre pergunta do grilling, com o risco dito em termos do produto:** "no plano gratuito, com cadastro aberto, qualquer pessoa cria uma conta e consegue deixar o sistema fora do ar até o dia seguinte, esgotando a cota de leitura do banco; limite por minuto não resolve. Fica aberto (e aí plano pago) ou só para os e-mails que você liberar?". Nas provas de 16/11/2026, deixar isso para a revisão de segurança custou três rodadas de correção e reconferência, até a decisão de produto que resolvia. Sem usuário, a recomendada é: plano gratuito → cadastro só para e-mails permitidos (lista em segredo, nunca no `wrangler.jsonc`, que o deploy sobrescreve); plano pago → aberto, com o limite por usuário do template. O template traz os dois modos prontos: o despacho do ticket 01 diz para pôr `appConfig.accessMode` em `allowlist` e gravar o segredo `ACCESS_ALLOWLIST` no `.dev.vars` (e na publicação, com `wrangler secret put`); os e2e e o validador entram com `qa-*@exemplo.test`, liberado só no servidor de desenvolvimento do Playwright.

O padrão é a seção curta: itens 1 e 2 dizendo "segue o template: código por e-mail, cadastro conforme a resposta acima, cada pessoa vê só os próprios dados", a jornada do item 3, que vale sempre, e no item 4 "nenhuma decisão nova; segue o template". Toda tabela nova leva o `userId` da pessoa e toda consulta, edição e exclusão filtra por ele.

**Cadastro restrito muda o texto da tela.** A tela de login responde igual para quem tem e para quem não tem acesso, de propósito, e por isso o texto é condicional: "Se este e-mail tiver acesso, enviamos um código de 6 dígitos". Continua sem revelar quem tem acesso, e é critério de aceite da jornada. Com o texto afirmativo do template ("Enviamos um código"), numa prova o dono testou três e-mails sem acesso, viu a mesma tela e concluiu que a restrição não funcionava; foram duas rodadas de investigação para confirmar que estava tudo certo.

## Nos tickets

O ticket que implementa uma decisão de acesso leva a linha da spec e os critérios da jornada que lhe cabem. O implementador lê as skills indicadas antes de escrever. Mudou plugin ou campo do Better Auth: ajusta `src/db/auth-schema.ts` e roda `npm run db:generate`, como manda o `AGENTS.md`.

## No fim

Ticket F2 do [fechamento](fechamento.md), na worktree dele, com portas próprias.


- **A jornada de acesso roda no navegador,** do começo ao fim, com uma conta criada na hora pela própria tela, nunca com uma conta preparada à mão. No localhost, o código de login sai no log do servidor.
- **Sessão expirada:** a sessão fica guardada no cookie por 60 segundos. Para testar, apague a sessão no banco local e também o cookie `better-auth.session_data`; só apagar no banco parece bug e não é.
- **Isolamento:** com duas contas, tente ler, editar e apagar pela URL e pelas chamadas do servidor (trocando o id pelo da outra conta) cada coisa que o produto guarda, e criar um registro mandando o id da outra pessoa. Tem que falhar. Cubra a edição de cada coisa nova: a tela de exemplo do template não tem edição, e é onde mais se esquece o filtro. Dois avisos para não errar o teste: a foto de perfil (`/api/avatar/<id>`) é pública de propósito; o limite de login do template é desligado só no servidor de desenvolvimento que o Playwright sobe (`VITE_E2E_SEM_LIMITE=1`); no `npm run dev` comum ele vale (5 por minuto, por IP e por e-mail), e o falhar-aberto é só quando o binding não existe. Por isso o teste local não prova esse limite.
- **Etapa de segurança:** a Security Checklist da `security` audita a configuração final. O que o template já cobre fica marcado como coberto; o que o produto acrescentou é conferido item por item. Esta conferência faz parte da etapa de [segurança](seguranca.md).
