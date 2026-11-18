## Erros comuns e como reagir

| Mensagem | O que aconteceu | Como reagir |
|---|---|---|
| `Nenhum arquivo das consultas [...] encontrado em <pasta>` | A pasta não tem nenhum arquivo começando com 010/011/017/038. | Confirme que você está na pasta certa (ou passe `--pasta`) e que os arquivos seguem a nomenclatura por código. |
| `[AVISO] <arquivo> (<código>): só cabeçalho, sem dados.` | Arquivo da consulta veio vazio. | Normal — o script pula e segue. Informe ao usuário quais ficaram de fora. |
| `[AVISO] <arquivo> (<código>): colunas não encontradas [...]` | Os nomes NCM/Descrição/Valor não bateram com o header daquele arquivo. | Mostre ao usuário os headers listados no aviso; pode ser arquivo fora do padrão. |
| `[Errno 13] Permission denied: '...Master_Regras_Fiscais.xlsx'` | Master aberta no Excel de alguém. | Peça para fechar a Master e rode de novo. O backup do início já está em `_backups/`. |
| `[Errno 13] Permission denied: '...000 - Processamento de NCM...xlsx'` ou falha no tabelas-dinamicas | Arquivo de saída aberto no Excel. | Peça para fechar o arquivo e rodar de novo. |
| `[ERRO] Execução falhou: ...` + `Backup da Master preservado em: ...` | Erro no meio; backup feito antes. | Cite a linha do erro e o caminho do backup. Não mexa na Master manualmente sem instrução. |

Leia sempre o `.txt` em `\\truenas.local\Tools\Script para Processar NCM\logs\` quando precisar dos detalhes (listas completas de NCMs no apêndice, arquivos ignorados, etc.).
