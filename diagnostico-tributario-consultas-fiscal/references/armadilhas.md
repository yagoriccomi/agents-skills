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

## Retenções e IRPJ/CSLL: conferir o 098/101 antes de propor (CLIENTE_913, 15/11/2026)
- **Informe duplicado.** O mesmo rendimento e o mesmo IR da mesma fonte podem vir em dois códigos (1708 e 6256). Por fonte, calcule `IR ÷ rendimento`: uma retenção só tem taxa de tabela (ex.: 2,4% órgão público, igual à do Y570). Se o segundo código repete valor e data, é duplicata: a Central soma as duas e a "retenção não aproveitada" sai inflada (R$ 262 mil nesta empresa).
- **"Saldo negativo" com base do Presumido zerada na ECF.** P300 com base 0,00 e IRRF deduzido gera "IMPOSTO A PAGAR" negativo que parece saldo negativo. Antes de aceitar, recalcule o presumido do trimestre (15% da base + 10% do excedente de R$ 60.000) e compare com a DCTFWeb: se `apurado − IRRF` = declarado no centavo, o IRRF já foi usado e o saldo negativo é erro da ECF, não crédito.
- **Forma de tributação irretratável no ano.** ECF 0010 = "3 – Lucro Presumido/Real" (PPRR) não é mudança normal: a opção vale o ano inteiro (1ª quota paga). Sem obrigatoriedade documentada (limite, benefício fiscal, lucros no exterior), trate como inconsistência de enquadramento e calcule IRPJ/CSLL das duas formas antes de declarar risco.
- **DCTFWeb está na pasta** (`1. Documentos\E-CAC\DCTF Web`, PDFs "DeclaracaoCompleta"). Os `.dec` da DCTF terminam em 12/2024: de 2025 em diante leia os PDFs (código de receita, período, débito) antes de dizer que um tributo "não foi declarado".
- **096 não é oportunidade em mês cumulativo.** A síntese da 096 (DRE × créditos) soma "gap" de combustível, manutenção etc. como crédito mesmo no regime cumulativo; só vale nos meses não cumulativos da 003.

## Camada 2, valor que conta e entrega (lições de 18/11/2026)

- **Contar como pago o que não foi quitado.** Débito "quitado" por compensação não homologada continua devido; não entra em pagamento indevido, duplicidade nem base indevida. Confira a situação de cada compensação antes de somar.
- **Contar crédito que não volta.** Compensação já homologada consumiu o crédito: o que se recupera é o DARF pago em duplicidade, não o crédito usado. Só a compensação em análise pode ser retificada ou cancelada.
- **Acessório sem principal.** Selic e atualização só valem sobre crédito de origem reconhecido ou ainda em análise. Liste os pedidos de origem um a um e tire os não reconhecidos.
- **Efeito em IRPJ/CSLL sem via.** Exclusão ou dedução que aumenta saldo negativo só se aproveita se o pedido daquele ano ainda está em análise ou não foi feito. Ano com decisão não aceita complemento: não é oportunidade, ainda que a conta esteja certa.
- **Tese de base em mês sem tributo.** Exclusão de base (ISS, própria base, ICMS) calcula-se só nos meses e receitas em que houve contribuição devida. Mês de alíquota zero, suspensão ou benefício não tem o que excluir.
- **Já pedido que parece saldo.** Retenção, pagamento ou crédito que consta de pedido antigo, mesmo negado e em discussão, sai do saldo novo: é exposição, não oportunidade. Controle de saldo em branco na escrituração não prova que nada foi pedido.
- **Fonte externa incompleta usada como prova.** Informe, DIRF ou planilha de terceiro só confirma o que cobre. Antes de comparar totais, saiba se a fonte está completa; se não está, compare só as fontes pagadoras que ela traz.
- **Leitura parcial apresentada como total.** Ao extrair valores de dezenas de documentos, conte linhas lidas × linhas existentes. Extração que pegou parte não fecha valor comprovado.
- **Duas escriturações da mesma coisa que não batem.** Retenção na nota (A100) muito maior que a informada (F600) não é "sem retenção": é a pista. Cruze por fonte pagadora, pelo razão e pela data de recebimento.
- **Precedente que não alcança o caso.** Solução de consulta ou tese sobre um tipo de retenção ou de receita não vale automaticamente para outro. Leia a ementa e diga o que ela cobre.
- **"Falta comprovante" sem dono.** Se a nota, o razão e o recebimento líquido provam o fato, a empresa cumpriu o ônus dela; declarar e recolher é dever de quem reteve. Diga qual documento falta, de quem e para quê, ou não diga que falta.
- **Promover estimada para caber na tabela.** Não marque como confirmada a oportunidade cuja realização depende de terceiro: registre a composição com a parcela condicional e a condição.
- **Editar o Sumário à mão.** Tira o arquivo do padrão e do registro. Toda mudança passa pela especificação e pelo motor.
- **Aba de evidência emprestada.** Linha que aponta para a aba de outra, ou aba que só mostra o resíduo, não tem evidência própria.
- **Total com rótulo errado.** "Total confirmado" que soma item estimado ou não pacificado engana. Termo que diz "via administrativa" e lista item que depende de ação judicial também.
- **Capacidade de monetização pelo débito bruto.** O que absorve crédito é o débito depois das deduções do próprio mês (retenções, compensações recorrentes), por grupo de tributo.
- **Abrir intimação para "só ler".** No e-CAC a abertura conta como ciência e inicia o prazo. É decisão do cliente.
- **Saldo contábil tratado como crédito.** Conta de tributo a recuperar com saldo é ponto de partida: sem origem fiscal identificada, não é crédito disponível.
- **Base calculada que não fecha com a apuração.** Valor tirado de consulta ou de itens de nota reconcilia-se com o que a apuração mostra (contribuição do mês, ajustes de base e de contribuição). A empresa pode ter feito a exclusão por ajuste (M215/M615 na base, M220/M620 na contribuição) e não no item; coluna "atualizada" de consulta não é valor nominal.
- **Controle em branco lido como "sem saldo".** Controle de retenções (1300/1700) zerado ou não preenchido não prova que não há retenção livre: compare o retido nas notas com o deduzido, mês a mês.
- **Casar terceiro por raiz de CNPJ.** DIRF, informe e despacho casam por CNPJ de 14 dígitos; pela raiz, a retenção de uma filial vira prova de outra.
- **Situação inferida pela ausência.** Compensação "cancelada" porque não apareceu numa consulta, ou crédito "livre" porque não se achou pedido: a situação vem do documento (despacho, consulta de processamento), com o valor amortizado quando houve homologação parcial.
- **Cobertura anual aplicada ao mês errado.** Documento que confirma um ano-calendário não cobre o mês cuja retenção ou pagamento caiu no ano seguinte: teste caixa × competência.
- **Nomear errado quem declara.** Diga de quem é cada declaração (a retenção na Reinf é informada pelo prestador ou pelo tomador, conforme o evento) antes de chamá-la de prova de terceiro.
- **Valor sem origem.** Todo valor que vai ao cliente cita o arquivo e o cálculo de onde saiu, e a lista detalhada fecha com o total (soma de controle). Número que não se reproduz não entra.
- **Alerta automático lido como achado.** Divergência apontada por papel automático (retificadora que substitui a original, 13º, período não equivalente) confere-se no documento antes de virar oportunidade ou risco.
- **Prescrição mal contada.** O prazo conta do pagamento ou do fato que gerou o crédito, não do fim do ano nem da competência; informe o dia. Número de tema, tribunal e relator confere-se na fonte antes de citar.
- **Incentivo com conta linear.** Dedução ou benefício com limite, trava ou condição (quem recebe, quanto do lucro, opção no ano) recompõe-se por componente; alíquota cheia sobre a base inteira superestima.
- **Economia que custa mais do que rende.** Mudança de regime ou de procedimento só se recomenda depois de simular o efeito completo, com o que piora.
