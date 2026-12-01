# Execução de tarefas: Modelo V

Detalhe da seção "Modelo V" da `executar-projeto`. Conclua a tarefa seguindo a sequência abaixo.

**Regra de ouro:** não avance para a implementação sem definir os critérios de validação de cada camada, e não dê a tarefa como concluída sem executar a subida completa de testes.

## Peso por tamanho

O Modelo V vale sempre; o que muda é quanto se escreve.

| Tamanho | Descida | Subida | Relatório |
|---|---|---|---|
| **Simples** (um módulo, solução conhecida) | Três linhas no chat: o que entrega, o que o código toca, quais casos provam | Testes do módulo e a checagem de tipos | Na mensagem final |
| **Média** (cruza módulos, sem decisão em aberto) | Os três passos em até 12 linhas no chat | Unitário e integração da área; bateria completa uma vez | Na mensagem final |
| **Complexa** (várias frentes, migration, contrato, incerteza) | Os três passos por escrito, na spec e nos tickets | As três camadas completas, bateria completa uma vez por PR | Em arquivo |

Mudança trivial (texto, estilo, renomeação) não ganha teste novo: a subida confere que nada quebrou.

## Fase 1: Descida (especificação e planejamento de testes)

### 1. Requisitos e plano de teste de sistema

- Leia o enunciado e inspecione o contexto do repositório.
- Liste objetivamente: **o que deve ser entregue**, **regras de negócio** e **o que está fora de escopo**.
- Defina os **cenários de teste de sistema (E2E, aceite)** que provam, de ponta a ponta, que a tarefa foi concluída.
- *Gate:* ambiguidade crítica nos requisitos vira pergunta ao usuário antes de prosseguir.

### 2. Arquitetura e plano de teste de integração

- Mapeie os arquivos, módulos, rotas, bancos ou serviços externos que serão criados ou alterados.
- Defina os **contratos de entrada e saída** entre esses componentes (tipos, payloads, schemas, chamadas de API).
- Liste o que os **testes de integração** validam: comunicação entre módulos, persistência, efeitos colaterais.

### 3. Design detalhado e plano de teste unitário

- Quebre a implementação em funções, classes, hooks ou componentes menores.
- Para cada unidade, liste os **cenários de teste unitário**: caminho feliz, valores nulos ou vazios, limites e tratamento de erros.

Em tarefa planejada, os passos 1 a 3 já estão na spec e nos tickets: confira que cada ticket traz os três planos de teste e complete o que faltar antes de despachar.

## Fase 2: Base (implementação)

### 4. Implementação do código

- Escreva o código seguindo os contratos do passo 2 e a quebra do passo 3.
- Use a `tdd` do Matt nas unidades: o teste é escrito e **falha** antes de o código fazê-lo passar.
- Respeite os padrões, a nomenclatura e a arquitetura que o projeto já tem.
- Nada fora do escopo definido no passo 1.

## Fase 3: Subida (validação em camadas)

### 5. Testes unitários (espelho do passo 3)

- Execute os testes unitários planejados no passo 3.
- **Se falhar:** corrija a lógica no passo 4 e reexecute até 100 % de aprovação.

### 6. Testes de integração (espelho do passo 2)

- Execute os testes de integração, ou valide os fluxos integrados à mão quando o projeto não tem suíte automatizada: contratos, banco e comunicação entre módulos.
- **Se falhar:** revise os contratos do passo 2, ajuste a implementação e reexecute a partir do passo 5.

### 7. Testes de sistema e entrega (espelho do passo 1)

- Valide a tarefa de ponta a ponta contra todos os critérios de aceite do passo 1.
- Execute linter, typecheck e build para garantir ausência de regressão.
- **Se falhar:** identifique em qual camada ocorreu o desvio, corrija e repita a subida a partir dela.

## Regra de prova

Vale para o coordenador e vai escrita em todo despacho de subagente.

- **Código de saída medido sem pipe:** `comando; echo "saida=$?"` (no PowerShell, `comando; "saida=$LASTEXITCODE"`). Com `| tail` ou `| Select-Object`, o código que aparece é o do filtro, e uma suíte que falha passa por verde.
- **Vermelho antes do verde:** o relatório traz a saída do teste falhando antes de passar, ou diz por que não houve. Teste que nunca falhou não prova nada, e o ticket volta.
- **Não repita o que já passou:** suíte verde sobre o mesmo commit não roda de novo. Suíte que leva minutos roda em segundo plano enquanto você segue no que não depende dela.
- **Provado ou não provado:** o que não pôde ser executado no ambiente atual é dito como "não testado", nunca como aprovado.

## Formato do relatório final

1. **Validações executadas:** unitário, integração e sistema/build, cada uma com o status e o resultado real.
2. **Pendências ou limitações:** o que não pôde ser automatizado ou provado no ambiente atual.
3. **Percentual de conclusão** da tarefa original.
