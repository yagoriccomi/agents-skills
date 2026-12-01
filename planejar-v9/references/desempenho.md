# Desempenho: telas que trocam sem travar

O k6 da [publicação](publicacao.md) mede o servidor sob carga. Ele não vê o que a pessoa sente: a tela que "trava" antes de aparecer porque o painel fez cinco pedidos em fila, ou porque cada pedido fez quatro consultas ao banco uma depois da outra. Este documento cobre isso em dois momentos: **na construção**, para a tela já nascer rápida, e **no fim**, medindo no endereço publicado. Veio de um projeto real em que cada item abaixo rendeu ganho medido.

Nesta arquitetura a demora quase nunca está onde parece, e no computador local tudo responde em 1 ms e esconde o problema. Por isso a regra que vale nos dois momentos: **meça antes de mexer, e meça no ar.**

## O que o template já faz

Confira antes de refazer: a região do Worker fixa perto do banco (`placement.region`; o template tem banco, então a região vem fixa, banco e Worker são criados juntos no mesmo lugar, e produto sem banco tira a região; o cabeçalho de resposta `cf-placement` mostra onde rodou, `remote-IAD` com o banco em ENAM), o pré-carregamento da rota ao passar o mouse (`defaultPreload: 'intent'`), o TanStack Query instalado, e a sessão de login em cache de cookie assinado por 60 segundos (decisão do template; escrita e rotas sensíveis continuam lendo do banco). O que o template não traz pronto (os registros de desempenho, a resposta a arquivo antigo depois de um deploy, o teste de consultas em fila) é pendência dele, não do produto: quem achar a falta registra como achado do template.

## Na construção

Todo ticket que liga uma tela ao banco segue estas regras; o despacho manda o implementador lê-las ([implementação](implementacao.md)).

**No servidor, por rota de leitura:**
- Consultas independentes saem juntas (`Promise.all` ou o lote do D1, `db.batch`) e custam o tempo de uma. Meta: no máximo 2 consultas em fila por rota de leitura.
- Sem N+1: nunca uma consulta por item de lista; junte numa consulta só (`IN`, junção).
- Sem leitura repetida do mesmo dado no mesmo pedido (o cadastro do usuário, por exemplo): leia uma vez e passe adiante.
- A meta vira teste: um teste de integração conta as consultas em fila da rota, com um atraso artificial no banco, para a regressão aparecer como falha e não como lentidão percebida meses depois.
- **Rota que chama serviço de fora** responde com o que já está gravado e não espera a chamada externa para mostrar a tela; chamadas externas independentes saem juntas. O servidor falso dos testes responde na hora e esconde essa espera: a medição local usa o falso com atraso de algumas centenas de ms por chamada. Numa prova, abrir uma conversa passou em todos os testes locais e levou de 1,9 a 3,3 s no ar (meta 1 s), com chamadas externas no caminho da resposta (marcar como lida e detalhes esperavam junto com a leitura das mensagens); só a leitura ficou no caminho, o resto saiu depois da resposta, e a mediana no ar caiu para 832 ms.

**No painel, por tela:**
- O dado de cada tela vem pelo TanStack Query, que guarda o último dado bom e revalida em segundo plano: a tela não começa vazia toda vez que se volta a ela.
- **Chave explícita**, única por chamada, com tudo o que muda o resultado (a conta, os filtros, a página). Nunca derivada do texto da função: depois da minificação, dois lugares diferentes ficam com o mesmo texto e uma tela mostra o dado da outra (aconteceu).
- **Toda escrita descarta o cache do que ela muda**, num lugar só, antes de a tela recarregar. Prove com contraprova: desligue o descarte e veja o teste falhar.
- O mesmo pedido não sai duas vezes: dois componentes que precisam do mesmo dado usam a mesma chave; telas com abas carregam só a aba aberta; nada de um pedido por item de lista.
- O pré-carregamento ao passar o mouse busca com a mesma chave que a tela usa, ou carrega duas vezes. Não pré-carregue rota cuja leitura chama serviço externo (efeito colateral, custo) nem o que o papel do usuário não pode ler; e não mude a ordem em que as checagens de autorização barram o pedido.
- Formulário que copia o dado para estado local só acompanha a revalidação enquanto o usuário não digitou nada; senão apaga o que ele escreveu.
- Segredo (chave de API, token, URL com segredo) nunca vai para o cache do painel.

## No fim: a medição no ar

É o ticket P3, logo depois do k6 (P2) e com o mesmo "sim" (a sequência mostrada inclui os três: P2, P3 e P4), no Worker publicado, com uma conta de teste. Dois instrumentos:

1. **No servidor:** um registro por pedido com o caminho, o status, o tempo total e, para cada consulta, a tabela, a duração e quantas rodaram em fila; ligado por uma variável de ambiente só durante a medição e desligado ao fim. Os registros saem pelo `wrangler tail` do Worker de teste. Confira neles onde o Worker rodou de fato: a colocação automática pode não ter movido nada, e um servidor perto do usuário com o banco em outro continente atravessa o oceano a cada consulta.
2. **No navegador:** um script que embrulha o `fetch`, visita cada tela principal pela navegação do próprio app (não recarregando a página) e lista os pedidos que cada uma faz e o tempo até ela mostrar o dado. Em desenvolvimento o React StrictMode dobra os efeitos; no ar, não.

O relatório da publicação ganha duas tabelas: por rota, consultas em fila e tempo; por tela, pedidos ao abrir e tempo de troca. A meta da tela é a da seção "Jornadas" da spec; sem ela, troca de tela abaixo de 1 segundo no endereço publicado.

**Estourou a meta:** vira um ticket de correção, como todo defeito do fim ([fechamento](fechamento.md)), com este método:
- uma frente por vez, nesta ordem, medindo antes e depois: o JavaScript da primeira tela (separado por rota, arquivos com hash em cache imutável, e a aba aberta que pede um arquivo antigo depois de um deploy recebe 404 de verdade e recarrega uma vez, não o HTML do app); a distância entre o Worker e o banco (confira primeiro se o banco e a região estão no mesmo lugar: `wrangler d1 info` e `cf-placement`); a sessão (todo pedido indo ao banco, ou o login gravando algo a cada leitura; e, se o cache em cookie existe, se o cookie chega de fato ao navegador); as consultas em fila (costuma ser a maior); os pedidos repetidos do painel; a memória entre telas; o pré-carregamento;
- sem mudar formato de resposta, permissão, texto nem layout;
- a suíte inteira depois de cada frente, não só os testes do diff (mexer no transporte afeta tudo); uma falha "do ambiente" só conta como tal depois de reproduzida sem a mudança;
- a medição no ar de novo ao fim, com o comando de voltar a versão à mão; o registro de desempenho desligado.

Entrega: as duas tabelas, antes e depois, o que ficou de fora e por quê, e o resultado de cada comando de verificação. Não diga que passou sem ter rodado.

## No protótipo

O protótipo funcional não mede (não roda P2 a P4), mas as regras da construção valem: são de graça quando a tela nasce, e caras de pôr depois.
