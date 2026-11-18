# Armadilhas — erros que já aconteceram

Cada item tem a causa e o teste que o evita. Leia antes de calcular qualquer valor.

## Valor

- **Tema 69 já feito pelo desconto.** Na 909, quando "Vlr Desconto" ≈ "Vlr ICMS Rateio" mês a mês (razão ≈ 1,00), a empresa lança o ICMS como desconto na NF e a base de PIS/COFINS (operacional − desconto) já está sem ele; a coluna "Diferença Base" subtrai o ICMS de novo e é falso positivo. Duas empresas chegaram a ser gravadas com esse erro (centenas de milhares de reais de Tema 69 onde o resíduo real era de poucos milhares, imaterial). Teste: `scripts/tema69_desconto.py`. Só vira linha o período em que o desconto ficou bem abaixo do ICMS (a empresa deixou de excluir). Na 024, verificar por competência se a base já está sem ICMS; não aplicar um desconto de sobreposição indistintamente.
- **Calcular em todo o período** quando há oportunidade: sem separar competência paga em DARF da quitada em DCOMP (regra do Diego). A nuance (compensação devolve crédito, não dinheiro) vai na Recomendação.
- **Valor que o motor ou a consulta dá "bruto".** Teto de ICMS a 18% sem XML é teto, não valor. Prévia pela taxa histórica da própria empresa (ICMS creditado ÷ valor do item no 034, do mesmo item e, na falta, do mesmo fornecedor), com teto de 3,95% para fornecedor do Simples.
- **Estoque de abertura.** A H005 de 31/12 zerada e a ausência de F150 são o indício; o valor é prévia (Médio) pelo estoque contábil, que pode ser só mercadoria acabada (produção própria) — dizer isso na evidência.
- **Energia 2026 sem crédito.** Notas só na EFD ICMS-IPI; base = valor − ICMS destacado (Engie não destaca), × 9,25%. Não é "obrigação acessória" quando o crédito falta de fato.
- **ECF × DCTF.** Valor do risco = ECF − DARF pago (principal), positivo, sem multa/SELIC. DCTF a 1/5 da ECF aparece em várias empresas do mesmo contador.
- **IRRF de aplicação.** Receita financeira da ECF incompatível com o IRRF do informe → a conferir (deduzir sem incluir a receita é omissão, Súmula CARF 80).
- **Débito exigível no SIEF (101)** só vale contra a Situação Fiscal. Parcelamento sem composição coletada e DCOMP de 2021–2022 sem origem lida explicam a maior parte.
- **DARF "pago a maior" em 12** costuma ser o 13º (DCTFWeb Anual).

## Lições da revisão independente (CLIENTE_040 420 e CLIENTE_007)

- **Regime por mês: registro 0110.** `COD_INC_TRIB` 1 = não cumulativo, 2 = cumulativo, 3 = os dois; EFD zerada deixa o campo vazio. Confira antes de tratar um período como não cumulativo (a ECF e as contas do DARF fecham ou não com 3,65%).
- **A escrituração pode já ter usado a tese.** F100 de "exclusão das próprias bases", M220/M620 zerando o PIS/COFINS e F100 sem documento são **risco**, não oportunidade; some o que já foi apropriado antes de propor a tese.
- **Achado que a empresa já ajustou no bloco M.** Confronte M110/M510 e M220/M620 com cada oportunidade e risco antes de propor (`scripts/ajustes_bloco_m.py`). Num atacadista, a redução linear foi proposta como risco por comparar a base das vendas com o ajuste, embora a empresa já escriturasse o M220/M620 código 11 todo mês: com o ajuste feito, não é risco e não se reconcilia item a item.
- **DCOMP:** "Crédito Original na Data da Entrega" igual em duas DCOMPs = o mesmo saldo foi usado duas vezes. PER cancelado não cancela as DCOMPs que o citam. Valor do e-CAC que inclui SELIC não entra (regra: sem SELIC).
- **Restituição em dinheiro** com débito exigível no SIEF é capturada pela compensação de ofício; o líquido em caixa é zero. Só parcelado escapa.
- **Crédito CST 50 de mercado interno** não dá ressarcimento em espécie: PER de ressarcimento com esse crédito (código 101) é hipótese de risco a conferir com o despacho decisório.
- **Lucro real trimestral:** retenção do 4T só abate o imposto do próprio trimestre; só T1–T3 geram saldo negativo. Retenção sem informe do pagador próprio fica Condicionada à prova.
- **Excesso de imposto no trimestre** (ECF acima da lei) quitado por parcelamento é abatimento do parcelamento, não restituição em caixa.

## Dados e ferramentas

- **ReceitaBX em subpastas** faz o localizador de SPEDs da Central falhar (3 níveis). Monte pasta temporária.
- **Informe de Rendimentos em UTF-8** faz a 098 falhar; a Central lê em latin-1.
- **EFD com `(1)` no nome** não é reconhecida.
- **Planilha do pool: o gravador não apaga linha.** Para renumerar ou tirar uma linha, restaure o modelo vazio (o backup mais antigo em `BAK\`) e grave o lote inteiro de novo, na ordem final. O gravador casa a linha por item do Catálogo + aba de evidência do hiperlink; se o nome da aba muda, cria linha nova.
- **`tabprefixo`** com letra na frente (`Ev_O1`); "R1"/"O1" sozinhos viram referência R1C1 e o Excel recusa abrir.
- **Caminho em string de Python:** `"\t"` vira tabulação. Use `r"..."` ou `\\`. Heredoc do bash com texto longo e aspas/apóstrofos quebra; use a ferramenta de gravar arquivo.
- **Consulta bruta** (aba única "Planilha") não tem as colunas/abas que o Processar NCM acrescenta (073 "Análise IPI Atacadista", 024 "Base"/"680"). Não reproduza a análise por conta própria: a regra do MA tem filtros que o cruzamento simples não tem (a reprodução da 073 deu menos de um terço do valor da consulta processada).
- **Planilha aberta no Excel** (`~$...`) trava a gravação: feche antes.
- **API da Central** altera dados só com a sessão da página (Origin + token). PATCH direto recusa.

## Julgamento

- **O Diego costuma ter razão quando olha a tela do MA.** Antes de defender um número, confirme no dado (foi assim que o Tema 69 do desconto apareceu).
- **Não repita a hipótese.** Se uma regra já foi corrigida (consulta ausente, Tema 69, valor imaterial, risco positivo), aplique em todas as empresas em andamento e avise onde já gravou errado.
- **Regra de uma UF não vale em outra** (ICMS): identifique a UF e o status do módulo antes de citar norma; SP está "em validação avançada".

## Montagem pelo registro — lições de 09/11/2026

- **Coluna com nome de campo calculado corrompe o arquivo.** Uma coluna da base chamada
  `BC PIS e COFINS`, igual ao campo calculado da consulta, produziu .xlsm que não reabria.
  Validar a interseção dos nomes antes de trocar o cache; não salvar/publicar na colisão.
- **Copy depois da última aba não identifica a cópia.** Se houver aba veryHidden, a
  cópia pode aparecer antes dela. Capturar ActiveSheet/nome imediatamente após Copy.
- **PivotCaches().Create usa a pasta ativa.** Ativar a pasta de destino antes da
  criação; não deixar ativa a consulta nem o .xlsx temporário da base.
- **Cópia traz vínculos e nomes definidos.** Redirecionar ChangeLink para o destino,
  quebrar vínculos remanescentes com BreakLink, remover nomes que contêm `[` e
  provar a abertura fora da pasta, sem depender da consulta original.
- **M220/M620 não é desconto universal da 024.** Deduzir o efeito somente nas
  competências em que a base da consulta ainda contém o ICMS. Se já está sem ICMS,
  descontar novamente subestima o achado. Registrar competências, fonte e condição.
- **A lentidão era repetição.** A 011 com cerca de 175 mil linhas levou 17 s na
  leitura; cache, menos de 1 s. Evitar script por achado, load_workbook completo
  repetido e reabrir Excel. Ler uma vez por versão, abrir cada consulta uma vez e
  usar uma instância de Excel em B/C. Layout novo não reinicia a análise.
- **Agrupamento soma centavos dos componentes.** Arredondar cada evidência antes
  da soma; somar bases com mais casas pode diferir um centavo do lote aprovado.
  Preservar evidências separadas, base legal dos componentes e links na renumeração.
