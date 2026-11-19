---
name: testes-projeto
description: "Cria testes automatizados (unitários, integração e E2E) para o código do projeto, com foco em regra de negócio, caminhos de falha e mocks precisos, mantendo a suíte rápida. ACIONAR sempre que o usuário disser: criar testes, testar este arquivo, fazer mock, aumentar cobertura, testar edge cases, blindar código com testes, rodar testes."
---

# Testes do Projeto

Escreva testes que pegam bug real e rodam rápido. Uma suíte lenta deixa de ser rodada; cada teste novo precisa justificar o tempo que custa.

## Regras

1. **Use o que o projeto já usa.** Framework, convenção de nome e pasta vêm do código existente e do arquivo de regras do projeto (`CLAUDE.md`, `AGENTS.md` ou `GEMINI.md`). Só configure framework quando não houver nenhum.
2. **Teste comportamento com risco.** Regra de negócio, fronteira de entrada, tratamento de erro. Não teste getter, constante, tipo, nem o framework.
3. **Falha antes de sucesso, sem inflar.** Por função ou comportamento: 1 caso de sucesso e os casos de falha que representam riscos **diferentes**. Dois testes que quebrariam pelo mesmo defeito são um teste só.
4. **Unitário não toca rede, banco, relógio nem disco.** Substitua por dublê. Cada teste monta e limpa o próprio estado e passa em qualquer ordem.
5. **Rode só o que você mexeu.** A bateria completa é do fechamento da tarefa, não de cada teste escrito.
6. **O teste é o oráculo.** Comportamento alterado ganha uma verificação automática que falha se ele quebrar, e bug corrigido ganha o teste que o reproduz. "Rodei e pareceu funcionar" não conta como prova.

## Quanto testar

| Alvo | Teto | O que cobre |
|---|---|---|
| Função pura com regra de negócio | 3 a 6 casos | sucesso, fronteira, entrada inválida |
| Função com dependência externa | 3 a 5 casos | sucesso, erro da dependência, timeout ou resposta vazia |
| Endpoint ou handler | 3 a 5 casos | sucesso, validação recusada, sem permissão |
| Componente de tela | 2 a 4 casos | estado principal, estado de erro, interação crítica |
| Código trivial (texto, estilo, repasse) | 0 | nada |

Passar do teto pede motivo concreto (ex.: tabela de alíquotas com 8 faixas). Para muitos valores no mesmo comportamento, use teste parametrizado, não cópias.

**Só sob pedido ou exigência do projeto:**

- **Segurança** (injeção, XSS, autorização): só em código que recebe entrada externa, uma vez na fronteira, não em cada função interna.
- **Integração com banco ou serviço real**: quando a regra vive na consulta ou no contrato entre módulos.
- **E2E**: só para jornada crítica que o usuário nomeou. Um fluxo por arquivo, sem repetir o que o unitário cobre.
- **Mutation testing e meta de cobertura**: só quando pedido.

## Fluxo

1. **Ler o alvo.** Identifique o framework em uso, as funções com regra de negócio e as dependências externas.
2. **Listar antes de escrever**, em até 6 linhas: o que será mockado e quais casos entram, cada um com o defeito que ele pegaria. Caso sem defeito nomeável sai da lista.
3. **Escrever.** Nome diz condição e resultado (`deveRecusarEmailInvalido`). Um comportamento por teste. Verifique chamada e argumento do dublê só quando isso é o comportamento.
4. **Rodar só os arquivos novos ou alterados** (ex.: `npx vitest run caminho/arquivo.test.ts`, `pytest caminho/test_x.py`). Corrija até passar. Teste que falha por defeito real do código: relate, não ajuste o teste para passar.
5. **Relatar** em poucas linhas: arquivos criados, casos, comando usado, tempo da execução e o que ficou de fora de propósito.

## Velocidade

- Teste unitário que passa de ~100 ms tem dependência real escondida: ache e substitua.
- Prefira relógio falso a `sleep` e espera real.
- Monte dado mínimo por teste; fixture gigante compartilhada é lenta e frágil.
- Não rode em modo watch dentro do agente.
- Se a suíte do projeto passa de alguns minutos, diga isso no relato e aponte os 3 arquivos mais lentos; não tente consertar sem pedido.

## Não faça

- Trocar o framework existente.
- Escrever teste que repete a implementação (mock devolve X, teste espera X).
- Rodar a suíte inteira a cada teste criado.
- Gerar E2E, teste de segurança ou mutation por padrão.
- Enfraquecer asserção para o teste passar.
