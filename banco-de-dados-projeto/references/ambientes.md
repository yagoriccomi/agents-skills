# Ambientes de banco: do local à produção

Consulte ao criar o banco local do zero ou ao promover o banco para a nuvem.

## Local

1. `docker-compose.yml` com o SGBD do projeto (Postgres, MySQL etc.), volume persistente e credenciais lidas de variável de ambiente.
2. `.env.example` com os nomes das chaves (`DATABASE_URL`, `DB_USER`, `DB_PASSWORD`) e placeholders. `.env` no `.gitignore`.
3. Subir e preparar:
   - `docker compose up -d`
   - aplicar as migrations com a ferramenta do projeto
   - rodar os seeds das tabelas de domínio
4. A aplicação conecta por `DATABASE_URL`, com pool de conexões.

## Produção em tier gratuito

Só quando o usuário pedir deploy. Ele executa os passos que criam conta e recurso; você entrega o roteiro.

1. Criar o banco em Supabase, Neon ou similar, com o mesmo SGBD e a mesma versão maior do local.
2. Guardar a connection string como variável de ambiente no serviço de hospedagem. Nunca no código nem no Git.
3. Criar um usuário da aplicação com o menor privilégio que funciona; o usuário dono fica só para migrations.
4. Aplicar as mesmas migrations do local, na mesma ordem, sem ajuste manual. Só execute contra produção com pedido explícito.
5. Rodar os seeds das tabelas de domínio. Nunca seed de dado de teste.
6. Exigir TLS na conexão (`sslmode=require` ou equivalente).

## Paridade e backup

- Mesmo SGBD e mesma versão maior nos dois ambientes; diferença só em variável de ambiente.
- Toda mudança chega à produção por migration, nunca pelo painel do provedor.
- Backup agendado, com restauração testada. Antes de migration que remove ou transforma dado em produção, confirme que existe backup recente.
