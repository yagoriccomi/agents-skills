---
name: refatorar-codigo-projeto
description: "Refatora arquivos acoplados aplicando SOLID, Clean Code e Clean Architecture. Desmembra rotas, controllers, services e repositórios. Remove lixo e complexidade ciclomática. ACIONAR sempre que o usuário disser: refatorar código, aplicar SOLID, limpar arquitetura, reduzir acoplamento, refatorar este arquivo, melhorar legibilidade."
---

# Refatorar Código do Projeto

Reorganize o arquivo ou módulo pedido para separar responsabilidades e reduzir complexidade, sem mudar o que ele faz.

## Regras

1. **Estrutura muda, comportamento não.** Mesma entrada produz a mesma saída, os mesmos efeitos colaterais e os mesmos erros. Contrato público (assinatura exportada, rota, formato de resposta) fica igual, salvo pedido.
2. **O escopo é o arquivo ou módulo pedido.** Fora dele, altere só o necessário para o código continuar compilando: imports e pontos de chamada. Acoplamento visto em outro lugar vai para o relato.
3. **Bug encontrado é relatado, não corrigido.** Corrigir dentro da refatoração muda comportamento sem aviso. Liste à parte e deixe a decisão com o usuário.
4. **Testes do módulo antes e depois.** Rode os testes existentes do módulo antes de mexer, para ter a linha de base, e de novo ao terminar. Não rode a suíte inteira. Se o módulo não tem teste, avise antes de começar e sugira a `testes-projeto`; não escreva testes por conta própria.
5. **Siga a convenção do projeto.** Nomes de camada, pastas e estilo de injeção vêm do código vizinho e do arquivo de regras do projeto (`CLAUDE.md`, `AGENTS.md` ou `GEMINI.md`). Não imponha Controller, Service e Repository em um projeto que organiza de outro jeito.
6. **A solução mais simples que resolve.** Sem padrão de projeto, interface ou camada que nenhum problema concreto do código peça.
7. **Sem teste, compare o resultado.** Onde o módulo não tem teste, confirme a equivalência por saída: mesma entrada, mesma resposta, mesma contagem de registros ou arquivos antes e depois. Sem meio de comparar, relate que a equivalência não foi verificada.

## O que procurar

- Função que faz mais de uma coisa: valida entrada, aplica regra de negócio e acessa banco na mesma rotina.
- Dependência concreta instanciada por dentro (cliente de banco, serviço externo) em vez de recebida.
- Aninhamento profundo de `if/else` e complexidade ciclomática alta.
- Duplicação, código morto, número e texto mágicos.
- Nome que não revela intenção; função com parâmetros demais.

## Separação de camadas

Classifique cada trecho antes de mover.

| O trecho é | Vai para | Exemplos |
|---|---|---|
| Transporte (HTTP) | Controller ou handler | ler `req`, validar entrada, montar status e resposta |
| Regra de negócio | Service ou caso de uso | cálculo de desconto, validação de saldo, decisão de aprovação |
| Acesso a dados | Repository | `SELECT`, `.find()`, `.save()`, cliente de conexão |

- O controller delega e traduz o resultado em resposta. Não contém regra de negócio nem SQL.
- O service não conhece `req`, `res` nem o ORM. Recebe as dependências por injeção.
- O repository é a única camada que conhece o banco e expõe métodos com nome de domínio (`findUserById`). Crie interface para ele quando houver mais de uma implementação ou quando o teste precisar de dublê.
- Em linguagem tipada, tipe entradas e saídas de tudo que foi extraído. Sem `any` nas fronteiras novas.

## Dentro da função

- Early return para casos de erro e casos-base no início; remova `else` redundante.
- Condição complexa vira variável ou função com nome claro.
- Número e texto mágicos viram constante nomeada.
- Código morto sai. Lógica duplicada dentro do escopo é consolidada.

## Fluxo

1. **Ler o alvo** e quem o chama. Identifique os testes do módulo e rode-os (ex.: `npx vitest run caminho/do/modulo`, `pytest caminho/do/modulo`). Teste que já falha antes da mudança: registre e avise.
2. **Diagnosticar** em poucas linhas: os pontos de acoplamento, com `arquivo:linha`, e para onde cada trecho vai. Se a refatoração criar arquivos novos ou mudar contrato público, apresente o plano e espere confirmação; ajuste interno ao arquivo segue direto.
3. **Refatorar em passos pequenos**: extrair, mover, ajustar imports. Um movimento por vez, mantendo o código compilando.
4. **Verificar.** Checagem de tipos ou lint do projeto nos arquivos tocados e os mesmos testes do passo 1. Resultado diferente da linha de base significa que o comportamento mudou: corrija a refatoração, não o teste.
5. **Relatar**: arquivos criados e alterados, o que foi movido para onde, resultado dos testes antes e depois, bugs e acoplamentos encontrados e não tratados. Sem acesso a arquivos, entregue cada arquivo em um bloco de código com o caminho e os imports resolvidos.

## Não faça

- Mudar comportamento, mensagem de erro ou contrato junto com a estrutura.
- Refatorar arquivos fora do escopo porque "também estavam ruins".
- Corrigir bug em silêncio.
- Rodar a suíte inteira, ou ajustar teste para ele passar.
- Vazar camada: `req`/`res` no service, SQL ou ORM no controller.
- Criar interface, fábrica ou padrão de projeto sem necessidade concreta.
- Otimizar performance de passagem; isso é da `otimizar-performance-projeto`, com gargalo medido.
