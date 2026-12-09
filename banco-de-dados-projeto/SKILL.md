---
name: banco-de-dados-projeto
description: "Gerencia modelagem, migrations e sincronização de dados. Combate dados hardcoded, audita integridade relacional e proteção LGPD, e configura o fluxo de banco local para produção (tiers gratuitos). ACIONAR sempre que o usuário disser: criar tabela, gerenciar banco, migrar dados, evitar hardcode, estruturar banco, conectar banco, arrumar chaves, auditar LGPD."
---

# Banco de Dados do Projeto

Modele, migre e saneie a camada de dados no escopo pedido: esquema íntegro, mudança versionada e reversível, dado de negócio fora do código, dado pessoal protegido.

## Regras

1. **As regras do projeto vencem esta skill.** SGBD, ORM, numeração de migration e gates de migration vêm do código existente e do arquivo de regras do projeto (`CLAUDE.md`, `AGENTS.md` ou `GEMINI.md`). Não troque a ferramenta de migration em uso.
2. **Toda mudança de esquema é uma migration versionada.** Nunca altere o banco à mão, nem edite migration que já foi aplicada em outro ambiente: crie uma nova.
3. **Aditiva primeiro.** Crie coluna, tabela ou índice novo, migre o dado, troque o código; a remoção ou renomeação do antigo vai em migration posterior, depois que nada mais o usa.
4. **Reversível.** Cada migration tem o caminho de volta (`down` ou script de reversão). Se a reversão perde dado, diga isso e peça confirmação antes de aplicar.
5. **Produção só com pedido explícito.** Aplique no banco local. Em produção ou em qualquer banco compartilhado, entregue o comando e o roteiro; só execute se o usuário pedir, e confirme antes de qualquer `DROP`, `TRUNCATE`, `DELETE` sem filtro ou restauração.
6. **Segredo e dado pessoal não aparecem.** Connection string só em variável de ambiente (`DATABASE_URL`), `.env` no `.gitignore`, `.env.example` com nomes e placeholders. Nunca imprima CPF, senha ou registro real na saída.
7. **Migração de dados se confere por contagem.** Antes e depois de migrar ou sincronizar dados, compare a contagem de linhas e uma soma de controle por tabela. Diferença sem explicação interrompe o trabalho.

## Escopo

Faça o que foi pedido: uma tabela, uma migration, uma correção de chave. Auditoria do esquema inteiro, varredura de hardcode no repositório ou auditoria LGPD completa só quando o pedido for esse. Problema fora do escopo (chave órfã, dado pessoal em claro, lista chumbada) entra no relato, não no código.

## Modelagem

- **Chave primária** explícita em toda tabela: identity/serial para chave interna, UUID quando o identificador é exposto ou gerado fora do banco.
- **Chave estrangeira** declarada no banco, com `ON DELETE` e `ON UPDATE` escolhidos de propósito, e índice na coluna da chave. Integridade não fica só na aplicação.
- **Índice** nas colunas usadas em `WHERE`, `JOIN` e `ORDER BY` das consultas reais. Não crie índice sem consulta que o use.
- **Normalize**; desnormalize só com motivo de leitura medido e escrito na migration.
- **Transação** em operação que precisa valer inteira ou não valer.
- **Consulta parametrizada** ou via ORM, nunca SQL montado por concatenação.
- **Pool de conexões**, não uma conexão por requisição.

## Anti-hardcode

Lista, enum solto, dicionário ou parâmetro de negócio cravado no código (status, tipos, categorias, papéis, tabela de preço, alíquota) vira tabela de domínio referenciada por chave estrangeira, com seed versionado.

- Verifique os valores usados pela tabela que você está criando ou alterando; não varra o projeto atrás de outros casos sem pedido.
- Constante técnica que não muda por regra de negócio (timeout, nome de fila) fica em configuração, não em tabela.
- Se o sistema guarda dado de negócio em código ou arquivo e não tem banco, avise e proponha a migração antes de seguir.

## LGPD

Aplique aos campos que a tarefa toca:

- Dado pessoal (CPF, e-mail, telefone, endereço, cartão, saúde): guarde só o necessário para a finalidade.
- Senha com hash forte (Argon2 ou bcrypt), nunca em claro.
- Dado sensível com criptografia em repouso quando o risco pede; conexão com o banco sempre com TLS.
- Dado pessoal mascarado em log e fora de mensagem de erro.
- Credencial da aplicação com o menor privilégio que funciona, sem superusuário.
- Preveja exclusão ou anonimização do titular: `ON DELETE` coerente e nenhuma cópia esquecida em tabela auxiliar.

## Ambientes

Banco local primeiro, em contêiner, configurado por variável de ambiente; produção só quando o usuário pedir deploy, com as mesmas migrations. Leia [`references/ambientes.md`](references/ambientes.md) quando for criar o banco local do zero ou promover para a nuvem.

## Verificação proporcional

| Momento | O que roda |
|---|---|
| Ao escrever a migration | Aplicar no banco local, reverter e aplicar de novo. |
| Mudança em consulta ou repositório | Só os testes do módulo alterado. |
| Antes de entregar branch com migration | Os gates de migration do arquivo de regras do projeto, uma vez por branch. |
| Prova cara (recriar o banco do zero, aplicar todas as migrations, restaurar backup) | Uma vez por branch com migration, no fechamento. |

Não repita prova que já passou sobre o mesmo commit. Branch sem migration não roda gate de migration.

## Fluxo

1. **Ler o terreno.** Arquivo de regras do projeto, migrations existentes, modelos e configuração de conexão ligados ao pedido.
2. **Decidir.** Em poucas linhas: tabelas e chaves afetadas, dado pessoal envolvido, se a mudança é aditiva e como se reverte. Decisão que é do usuário (perda de dado, política de exclusão, escolha de provedor) vai em um lote único de perguntas, pela skill `perguntas-simples`.
3. **Escrever** a migration, o seed e o ajuste de modelo na convenção do projeto.
4. **Verificar** conforme a tabela acima.
5. **Relatar.** Arquivos tocados, chaves criadas, dado pessoal e como ficou protegido, o que saiu do código para tabela, comando de reversão, nomes das variáveis de ambiente a preencher e os achados fora do escopo.

## Não faça

- Remover ou renomear coluna na mesma migration que cria a substituta.
- Commitar `.env`, connection string ou dump com dado real.
- Recriar o banco do zero a cada alteração.
- Trocar de SGBD, ORM ou provedor sem pedido.
