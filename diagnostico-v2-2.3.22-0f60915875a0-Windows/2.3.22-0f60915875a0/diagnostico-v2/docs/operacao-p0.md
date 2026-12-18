# Operação da skill diagnostico-v2

## Engenharia e qualidade da P0

Use este protocolo para corrigir defeitos que impedem uma entrega ou comprometem sua integridade. A mesma coordenação responde pelo recorte, pela integração e pela publicação canônica. Confira primeiro o hash ativo no Codex e no Claude, o commit da candidata, a carteira oficial e as autorizações. Preserve tickets, memórias, decisões, descartes, fontes e a última entrega válida. Trabalhe nas cópias isoladas já disponíveis sempre que servirem ao recorte.

Quando houver trabalho independente, distribua até três frentes. Declare para cada uma o defeito, as fontes, os arquivos sob sua responsabilidade e a prova esperada. Trabalhe em sequência quando duas frentes dependerem dos mesmos dados em gravação.

| Frente | Responsabilidade | Prova para a integração |
| --- | --- | --- |
| Dados e quantificação | Conferir identidade e versão das fontes, competências, cálculos, natureza dos valores, seleção, decisões e sobreposições. | Conciliação por ID de origem, com destino, valor anterior e revisado, diferença, fonte, motivo e decisão aplicável. |
| Implementação | Reproduzir o defeito, localizar sua causa e corrigir o componente responsável. Reutilizar os mecanismos e contratos existentes. | Regressão que demonstra a falha anterior e passa após a correção. Indicar consumidores e comportamento que merece revalidação. |
| Revisão independente | Reconciliar as fontes e a seleção com os arquivos efetivamente produzidos pela rota oficial. | Conferência independente de IDs, valores, vínculos, classificação, cobertura, avisos e decisões em cada canal. |

Use o [método de diagnóstico de defeitos](../references/mattpocock/engineering/diagnosing-bugs/REFERENCIA.md), a [revisão independente](../references/mattpocock/engineering/code-review/REFERENCIA.md), a [conciliação de evidências](../references/conciliacao-evidencias.md) e o [controle comercial WGM](../references/qualidade-comercial.md) conforme o recorte. Uma verificação determinística deve servir de referência para o que puder ser demonstrado por dados. Se houver julgamento, avalie separadamente falsos positivos, omissões e divergências materiais. Mantenha o executor nativo e os limites da execução. Consumo sem medição permanece desconhecido e a reserva segue o controle do supervisor.

### Conferência para concluir a correção

1. Parta do universo original e identifique o destino de cada ID. Vincule consolidações às origens. Registre exclusões e descartes. Identifique a parcela comum e o item preservado quando houver sobreposição. Justifique cada diferença financeira entre versões.
2. Preserve estimativas tecnicamente sustentadas e mostre os documentos e as premissas de implementação. Distinga o valor identificado, a segurança jurídica, a disponibilidade financeira e o aceite. Concilie recuperação, economia futura, saldo escritural, exposição e desembolso. Confira que os títulos e os textos descrevem as medidas somadas.
3. Use a mesma seleção aplicável no Painel, Sumário, evidências, e-mail e Termo. Quando o modelo incluir Termo, confira no Excel os itens elegíveis, vínculos, fórmulas e totais. Preserve a exigência de decisão expressa para autorização. Informe o universo técnico, as quantidades e as exclusões por canal para que uma seleção parcial tenha sua cobertura identificada.
4. Confira atividade, regime, fonte, período e quantidade efetiva de competências no cabeçalho. Exiba lacunas na janela, mesmo quando for possível entregar os meses comprovados. Consulte o acervo antes de solicitar documentos. Consolide pedidos repetidos com período, finalidade e apontamentos atendidos.
5. Reproduza a operação pela entrada oficial em cópia isolada. Altere apenas uma seleção reversível quando isso fizer parte do defeito. Confira numeração, links, totais e reabertura dos arquivos no Excel. Verifique zero despachos fiscais na geração comercial. Se houver falha, confira o estado registrado e a preservação da última entrega válida. Repita a tentativa quando houver mudança relevante ou nova evidência.
6. Registre numa única conclusão a causa, a regressão verificada, os arquivos e a cobertura conferidos, os valores e decisões preservados, as pendências e o hash com a possibilidade de reversão. Separe o que foi provado do que ficou bloqueado. Promova somente após a validação isolada e a autorização aplicável.

Aplique o recorte aos defeitos da entrega corrente. Deixe melhorias laterais registradas para outra intervenção. As suspensões por empresa continuam válidas. A escala de produção depende de homologações progressivas e dos indicadores permanentes. A meta de empresas não libera processamento coletivo.

## Certificação comercial incremental na 2.3.22

Conferir o universo de origens, o pacote, os hashes, as revisões e as decisões antes de projetar a seleção.
Reutilizar o livro técnico íntegro. Uma fonte adulterada, erro do gerador ou conciliação financeira inválida interrompe a certificação.
Conferir por origem o valor anterior, a medida revisada e a justificativa. Incluir estimativas sustentadas nos totais nominais
por tributo e classificação (Pacificado ou Não Pacificado), mesmo sem caixa ou documentos de implementação. Informar premissas
e documentos na recomendação. Aplicar as sobreposições somente entre itens selecionados, preservando a parcela independente.
Nunca transformar potencial em disponibilidade, desembolso, aprovação ou autorização de importação. Reaproveitar o aceite em
alterações de apresentação. Distinguir primeira análise de revisão de valor, competência ou conclusão. Quando a carteira permitir
prévia antes do aceite, identificar as revisões e manter os canais originais. Respeitar a opção de detalhamento no e-mail.
Volume escriturado, débito de cenário e campo vazio não demonstram diferença financeira. Reter o item sem prova suficiente
e suas dependências, preservando o histórico. Expor a revisão material para novo aceite apenas do ponto afetado.
Antes de certificar, conferir também a cobertura da seleção original. Identificar cada exclusão, comparar os indicadores do painel
com a grade, a célula da evidência e os subtotais do HTML pelo canal correspondente. A seleção comercial nunca refaz a investigação.

A versão integrada usa o mesmo tracker e preserva os aceites das versões 2.3.18, 2.3.19 e 2.3.20-p0.
Mantenha as guardas dos lançadores anteriores e os snapshots históricos vinculados aos pacotes já emitidos.

## Execução e limites

- Codex exige login ChatGPT no binário nativo. Claude exige `authMethod=claude.ai` no `claude auth status`. Origem ausente ou ambígua, incompatibilidade, configuração de API ou executor ausente bloqueiam a entrada. Não há transição automática entre executores. [Referência da CLI do Claude](https://code.claude.com/docs/en/cli-reference)
- A fila e o supervisor usam uma empresa por vez e até dois workers. A trava do sistema operacional e o registro de PID com horário de criação protegem contra concorrência e retomada com worker sobrevivente. O diretório padrão é `%LOCALAPPDATA%\diagnostico-v2-execucao`. Use o mesmo `DIAG_V2_COORDENACAO` em todos os lançadores que integram a mesma fila no mesmo host.
- Os limites padrão da empresa são 400.000 tokens contabilizados, dez despachos, duas tentativas por ticket/papel, 30 minutos e cinco minutos por worker. O piso de reserva por despacho é `ceil(tokens/chamadas)`. Antes de enviar o pedido, o supervisor considera o texto delimitado, o ambiente local, o histórico medido da mesma tarefa, as reservas em aberto e a saída. No Codex, projeta quatro entradas com cache integral, com 8.192 tokens de folga por entrada para ferramentas, reserva 8.192 de saída e acrescenta 20% sobre o maior entre a projeção e o consumo anterior. A estimativa em bytes UTF-8 do texto e da sonda local é conservadora. Novas leituras e repetições internas podem ultrapassá-la. A CLI não garante teto de tokens no turno. O cache já integra `input_tokens` do Codex. A soma do consumo registrado, das reservas ativas e da nova reserva deve caber no limite da empresa e da etapa. O Codex pode informar o total somente ao fim do turno. A reserva é local. Consulte `supervisor/orcamento.json` para distinguir reserva, uso medido e uso provisionado.
- Ajuste por `--tokens`, `--chamadas`, `--tentativas`, `--segundos`, `--segundos-worker` e `--paralelo`. Limites adicionais podem ser registrados em `supervisor/limites-por-etapa.json` com `preparo`, `frentes`, `auditoria`, `fechamento` e `entrega`. Exemplo de configuração adicional: `{"auditoria":{"chamadas":4,"tokens":240000,"segundos":600},"entrega":{"chamadas":2}}`.
- `fila.py pausar` impede novos despachos e deixa que os que já rodavam sejam recolhidos. `fila.py liberar` pode liberar a pausa operacional. Erro de cota bloqueia novos despachos e interrompe workers daquele supervisor. `--liberar-cota` é uma decisão explícita após a disponibilidade voltar. Se o supervisor cair no intervalo de lançamento, o registro de reserva fica pendente. Confira a transcrição e a identidade do worker antes de regularizar o registro. Ele não deve ser removido por rotina automática.

O Codex verifica os acessos com o sandbox nativo antes de lançar o processo. No Windows, o CLI autônomo autenticado evita a dependência do serviço do aplicativo. Para 04/05, o supervisor prepara apenas o recorte de fontes, decisões e saídas pertinentes em diretório local temporário. Perfil e glossário preexistentes entram como fontes. Na primeira elaboração são produtos obrigatórios do 04. A importação confere leituras registradas, resultados e integridade dos insumos. O aceite formal continua obrigatório. Bloqueio de política, sonda inconclusiva ou saída ausente exige correção antes de novo despacho.

No ticket 02, confira as limitações por competência de `rateio_0111`. O aceite da preparação comprova a execução operacional. A ausência de confronto válido mantém a pendência fiscal. Concilie o C181 com o item do C180 e com o C185 antes de comparar as frações. Mantenha descontos e receitas não classificadas explícitos.

## Abertura do Painel Final

Use `ABRIR PAINEL FINAL.cmd` em `2. Diagnóstico`. O D2 e o Explorador abrem a mesma publicação local, sem executor de IA. Codex e Claude usam a mesma entrada Python com o fornecedor da sessão. Na retomada, confira as duas junções, a carteira oficial e o atalho. Nunca selecione uma carteira pelo horário. Se outra instância estiver gravando, aguarde. Preserve os bloqueios fiscais e de qualidade. O atalho não executa o BAT nem atualiza o diagnóstico.

## Devolução do 91 por mudança de endereço dos papéis

1. Exija o hash corrigido autorizado. Sem supervisor ou worker vivo, preserve uma cópia do checkpoint, do orçamento e dos logs. Compare os eventos do 91, a assinatura da devolução, a validação prévia e a última transição de cada frente. Só considere quem passou de `done` a `ready-for-agent` pela consulta legada sem correspondência. Uma devolução mista exige separar a pendência real.
2. Sob as travas de entrada e empresa, confira PID, criação e transcrição do despacho interrompido. Reconcilie apenas o identificador ainda reservado, do mesmo fornecedor, com os limites originais. Use `Orcamento.contabilizar` com o uso final e a duração comprovados. Se o término e a duração estiverem comprovados mas faltar uso final, passe `{}` e `uso_indisponivel` para provisionar a reserva inteira. Preserve chamada, tentativa e tempo. Sem identificação ou término seguros, mantenha o bloqueio. Confira `verificar_recuperacao()` antes de retomar.
3. Na cópia, rode `validar_especificacao.py --sem-recortes` sobre a especificação preservada. Verifique cada arquivo, aba e hash contra o acervo anterior, inclusive julgamento, recortes e papéis do despacho interrompido. O prefixo antigo e o novo apontam ao único tracker existente. Use `arquivos_producao.fonte` para leituras da empresa e `contrato.origens_consulta` para padrões. Preserve o endereço gravado, a frente e o caminho relativo. Confira os hashes declarados. Só admita mudança de pasta do BAT entre pastas de consulta com origem única e SHA-256 idêntico. Pare se houver ambiguidade ou divergência. A localização não substitui a conciliação tributária. Nunca duplique o tracker, ajuste a especificação assinada ou busque por nome em outra frente.
4. Após validar a cópia, a coordenação da empresa registra a migração explícita do hash autorizado. Com exclusão e travas do supervisor, use `Supervisor.claim` para as frentes devolvidas e `Supervisor.fechar` sem resultado prévio. Para `claimed` órfão verificado, preserve o claim e aplique o mesmo aceite. Pare em qualquer divergência ou reprovação. O aceite real grava o evento e consolida a reconferência dos dependentes. Não edite status, recibos ou contadores manualmente.
5. Confira a fronteira, as reconferências e os bloqueios antes de continuar. Com a junção válida e apenas o 91 pronto, use o supervisor da publicação autorizada com `--apenas 91 --sem-ia --paralelo 1`, mantendo os limites anteriores. Use `--migrar-versao` uma única vez na troca de hash. Confirme o estado do 91 e o log de fechamento. Preserve qualquer pendência tributária e pare antes do 92.

## Provas, auditoria e aceite

- O ticket 92 grava recorte e recibo por eixo. Os recibos vinculam regras, carteira no escopo, cobertura, fontes primárias e resultado do eixo. O recorte reúne requisitos verificáveis e uma amostra estável de negativos. A auditoria tributária continua independente, inclusive para falso positivo, omissão, aproveitamento anterior e premissas jurídicas. Recibos só existem a partir da versão P0 e eixos legados sem hash contemporâneo não são promovidos automaticamente.
- O 93 envia ao corretor os RVs pendentes. O verificador recebe o mesmo conjunto com os resultados e as fontes declaradas. Seu recibo vincula as dependências, aceita manutenção do achado com prova e separa documento faltante de erro material. Uma segunda correção exige erro material corrigível. Divergências remanescentes bloqueiam a aprovação definitiva e ficam visíveis no PF.
- Nas frentes, o recorte sugere níveis de triagem. A opção de menor esforço exige prova ou análise simples. Valores desconhecidos e lacunas não viram exclusão. Compliances sem impacto calculado podem ser críticos. O inventário retrospectivo preserva o estado observado dos arquivos antigos enquanto o manifesto nativo continua sendo a prova da etapa BAT. Recortes derivados devem citar o arquivo e a fonte primária.
- O cache do aceite de frente usa hashes de regras, entradas, dependências e saídas. Reaproveita apenas resultados positivos. A checagem de escrita fora do ticket continua atual. Quando a assinatura completa excede o limite de leitura ou os insumos variam durante a conferência, roda o gate original. Arquivos compartilhados podem invalidar mais de um recibo.

## Retomada segura

1. No repositório canônico, confira `python ferramentas/manifesto_candidata.py --conferir`. Vincule os dois ambientes à mesma cópia publicada e verificada. A publicação contém Sumário, e-mail e Painel. Guarde as instalações antigas fora dos caminhos de descoberta e mantenha os lançadores legados protegidos.
2. Da árvore `diagnostico-v2`, rode `python -I -X utf8 scripts/versoes.py publicar`. Registre o commit canônico em publicacao.json e confira o manifesto e o hash nos dois ambientes. Siga [liberação da produção](../references/atualizacao-pf.md#liberação-da-produção).
3. Na sessão nativa escolhida, consulte o estado do cliente existente. Confira as reservas ainda pendentes antes da migração e mantenha o mesmo diretório global de coordenação nos dois ambientes. Use o orçamento aprovado para a empresa e alcance `pf`. Para um cliente fixado em uma versão anterior, informe `--migrar-versao` somente na primeira retomada. O supervisor reconcilia `claimed` pelo aceite e continua pela fronteira.
4. Ao atingir o limite, confira `estado` e `supervisor/orcamento.json`. Retome da mesma pasta após decisão explícita sobre o saldo. Use `--sem-ia` quando a rodada autorizar somente trabalho determinístico. O botão de geração do Painel continua sujeito aos aceites e à aprovação do usuário.

```powershell
python -I -X utf8 scripts/supervisor.py estado "<pasta existente>"
python -I -X utf8 scripts/supervisor.py rodar "<pasta existente>" --alcance pf --abrir-pf --executor codex --paralelo 1 --tokens 120000 --chamadas 3 --tentativas 1 --segundos 900 --segundos-worker 120 --migrar-versao "Retomada pela versão canônica 2.3.20"
```

O comando usa um orçamento de exemplo. Na sessão Claude, use `--executor claude`. A mesma instalação fornece os dois executores.
