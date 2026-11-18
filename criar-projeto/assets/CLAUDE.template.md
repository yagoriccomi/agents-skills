# Diretrizes do Projeto (CLAUDE.md)

> Documento vivo de regras do projeto. Atualize quando uma decisão virar regra.

## 🎯 Objetivo e Escopo
<!-- Descrição técnica do que o software faz, focada em regras de negócio e nos
     limites do sistema. Deixe explícito o que está FORA do escopo (YAGNI). -->

## 🚀 Stack Tecnológica e Ferramentas
* **Frontend/Mobile:** <!-- Ex: React, Vite, React Native, TypeScript -->
* **Backend:** <!-- Ex: Node.js, Fastify/Express -->
* **Banco de Dados/BaaS:** <!-- Ex: PostgreSQL, Supabase -->
* **Infraestrutura/DevOps:** <!-- Ex: Docker, Docker Compose -->

## 🏗️ Arquitetura e Padrões
* **Design Pattern Principal:** <!-- Ex: Arquitetura em Camadas ou Clean Architecture -->
* **Regras Estritas:**
  - Tipagem forte OBRIGATÓRIA — nada de `any` implícito.
  - Early returns para reduzir aninhamento.
  - Injeção de dependências em serviços; proibido instanciar serviço dentro de classe.
  - Funções com responsabilidade única; máximo de 3–4 parâmetros (agrupe em objeto/interface acima disso).
  - DRY e KISS: sem duplicação de regra de negócio, sem solução mais complexa que o necessário.
  - Sem magic numbers/strings — use constantes ou enums nomeados.
  - Comentar o "porquê", nunca o "o quê".
  - Nomenclatura descritiva (idioma definido para o projeto: <!-- PT-BR / EN -->).
  - Linter + formatter (ESLint + Prettier) como gate.
  - Zero segredos no código ou no Git; config sensível só via variável de ambiente.

## 📂 Estrutura de Diretórios
<!-- Árvore de pastas com explicação do papel de cada camada. O domínio (regras
     de negócio) fica isolado de frameworks e do banco. -->
```
<!-- cole aqui a árvore de diretórios -->
```

## 🔐 Diretrizes de Segurança Mínimas
<!-- Aplicáveis se houver entrada de usuário ou API. -->
- Sanitização e validação de todo input do cliente.
- Parameterized queries / ORM — nunca concatenar SQL.
- Hashing de senha com bcrypt/Argon2.
- Rate limiting e CORS restrito em endpoints públicos.
- PII mascarada nos logs.

## 🐳 Ambiente Local (Docker)
<!-- Serviços acessórios sobem via docker-compose.yml; credenciais só por.env. -->
* **Serviços do compose:** <!-- Ex: db (PostgreSQL), cache (Redis), queue (RabbitMQ) -->
* **Subir / parar / reiniciar:**
  - Windows: `scripts\dev.bat start` | `stop` | `restart`
  - Linux/Mac: `./scripts/dev.sh start` | `stop` | `restart`
* **Healthchecks:** o app só deve depender de serviços já "healthy".

## 🔄 Protocolo de Atualização do README.md (CRÍTICO)
O arquivo `README.md` é a documentação pública deste projeto. **Sempre que ocorrer
uma das mudanças abaixo durante o desenvolvimento, o `README.md` DEVE ser atualizado
no mesmo ciclo de trabalho:**
1. Adição de novas variáveis de ambiente (`.env`).
2. Mudança nos comandos de instalação ou execução.
3. Adição de integração de terceiros essencial.
4. Finalização de um módulo principal.

> Falha em manter o README sincronizado é tratada como bug de documentação.
