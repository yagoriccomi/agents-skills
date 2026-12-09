# Organização do suporte do diagnóstico

Regra do Diego, 21/11/2026: mover e organizar somente os suportes criados pela skill. Consultas e outputs não devem ser movidos.

Todo novo suporte de investigação deve nascer em `<cliente>/2. Diagnóstico/_Análise das consultas`, agrupado por função:

- `Papeis PF`: bases, recortes tabulares e memórias que alimentam os cartões.
- `Central`: cópias de dados da Central com identificação de CNPJ, data e fonte.
- `Monetização por tributo`: conciliação por pagamento, pedido e grupo tributário; documento exato e parcela destravada.
- `Conferência do acervo`: inventário por conteúdo e validação documental.
- `Execucoes PF`: pacotes versionados do motor.
- `QA PF`: validações e evidências de funcionamento.
- `Rotinas da retomada`: auxiliares específicos da análise.
- `Histórico/Backups`, `Histórico/Ativações`, `Histórico/Logs`: suporte substituído ou encerrado, sem uso como versão corrente.

Manter um índice de leitura na raiz de `_Análise das consultas`. Preservar os pontos de entrada consumidos pelo motor: especificação, recortes e arquivos citados por caminho. Nas novas rotinas, gravar logs encerrados em `Histórico/Logs` e backups em `Histórico/Backups`, sem criar novas pastas soltas em `2. Diagnóstico`.

Não mover consultas MA numeradas, planilhas de saída, Sumário, e-mail, listas de documentos, lançadores, entregas revisadas, pastas de saída de outros módulos ou arquivos de funcionamento compartilhados (`carteira.json`, `_controle_fluxo`). A carteira é consumida pela Central e o controle contém decisões do painel e estado do BAT.

Antes de qualquer mudança de caminho, identificar o produtor, os consumidores e os links de evidência. Movimentos devem ser reversíveis, com mapa origem/destino; validar caminhos absolutos dentro da pasta do cliente. Não renomear ou mover arquivos abertos no Excel. Reorganização não muda valores, escolhas editoriais ou entregáveis.

Na retomada, não consultar novamente um status já obtido. Distinguir a consulta de situação do inteiro teor do ato, do extrato de uso e do saldo operacional. A pendência deve indicar somente a informação ausente, sua fonte e o valor ou fórmula que ela destrava. Pagamentos posteriores à transmissão de um pedido não são sua origem; vínculos indiretos comprovados devem ser aproveitados.
