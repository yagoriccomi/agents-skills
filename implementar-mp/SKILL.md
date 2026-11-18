---
name: implementar-mp
description: "Implementa um trabalho a partir de uma spec ou de um conjunto de tickets, direto na janela atual ou com subagentes em paralelo."
disable-model-invocation: true
---

Escolha o modo pelo tamanho do trabalho:

- **Direto**: um ticket, poucos tickets sem bloqueio entre si, ou trabalho sem spec. Siga "Modo direto".
- **Spec com grafo de tickets**: uma spec com vários tickets que se bloqueiam. Siga "Modo spec".

## Modo direto

Implemente o trabalho descrito pelo usuário na spec ou nos tickets.

Use /tdd-mp sempre que possível, nas costuras (seams) acordadas previamente.

Rode a verificação de tipos regularmente, arquivos de teste isolados regularmente, e a suíte de testes completa uma vez ao final.

Quando terminar, use /revisar-codigo-mp para revisar o trabalho.

Faça o commit do seu trabalho na branch atual.

## Modo spec

Você recebeu uma spec. Essa spec deve ter tickets associados a ela, descrevendo como implementá-la.

O objetivo é um PR que implemente a spec inteira em uma única branch.

Os tickets não são uma lista de passos. Eles são um **grafo de tarefas** com relações de bloqueio entre si. Isso significa que sempre existe uma **fronteira** de tickets prontos para serem pegos.

A comunicação de e para os subagentes deve ser econômica. Comunique-se principalmente por **ponteiros de contexto**: para a spec, os tickets, as notas de pesquisa e os commits anteriores. Não duplique informação já acessível por ponteiro.

**Subagentes implementadores** devem rodar em segundo plano sempre que possível, para **concorrência máxima**.

### Passos

1. Leia a spec e os tickets. Leia o suficiente para entender o grafo de tarefas.

2. (opcional) Use um **subagente de exploração** para conduzir qualquer exploração exigida pelos tickets — arquivos relevantes da base de código ou documentação externa. Garanta que o subagente de exploração consiga salvar arquivos: ele deve gravar as notas em markdown em um diretório fora do repositório, acessível por todos os subagentes futuros. Isso permite que os **subagentes implementadores** foquem em implementação em vez de exploração.

3. Crie uma branch e um PR em rascunho. O PR deve estar marcado como "fechando" a issue da spec e os tickets.

4. Use **subagentes implementadores** para implementar cada ticket. Cada subagente implementador deve trabalhar no próprio worktree, na própria branch.

5. Assim que um **subagente implementador** terminar, funda o trabalho dele na branch do PR com um **subagente de merge**.

6. Se isso mudar a **fronteira** de tickets disponíveis, dispare mais **subagentes implementadores** para trabalhar nos novos tickets. Isso permite concorrência máxima.

7. Quando todos os tickets estiverem concluídos, rode /revisar-codigo-mp na branch do PR. Corrija todos os problemas levantados pela revisão em um único **subagente implementador**.

8. Marque o PR como pronto para revisão.

9. Limpe todos os worktrees dos **subagentes implementadores**.
