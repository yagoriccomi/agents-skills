# Armadilhas — erros que já aconteceram

Cada item tem a causa e o teste que o evita. Leia antes de calcular qualquer valor.

## Valor

- **Tema 69 já feito pelo desconto.** Na 909, quando "Vlr Desconto" ≈ "Vlr ICMS Rateio" mês a mês (razão ≈ 1,00), a empresa lança o ICMS como desconto na NF e a base de PIS/COFINS (operacional − desconto) já está sem ele; a coluna "Diferença Base" subtrai o ICMS de novo e é falso positivo. Duas empresas chegaram a ser gravadas com esse erro (centenas de milhares de reais de Tema 69 onde o resíduo real era de poucos milhares, imaterial). Teste: `scripts/tema69_desconto.py`. Só vira linha o período em que o desconto ficou bem abaixo do ICMS (a empresa deixou de excluir). Na 024, verificar por competência se a base já está sem ICMS; não aplicar um desconto de sobreposição indistintamente.
- **Calcular em todo o período** quando há oportunidade: sem separar competência paga em DARF da quitada em DCOMP (regra do Diego). A nuance (compensação devolve crédito, não dinheiro) vai na Recomendação.
- **Valor que o motor ou a consulta dá "bruto".** Teto de ICMS a 18% sem XML é teto, não valor. Prévia pela taxa histórica da própria empresa (ICMS creditado ÷ valor do item no 034, do mesmo item e, na falta, do mesmo fornecedor), com teto de 3,95% para fornecedor do Simples.
- **Estoque de abertura.** A H005 de 31/12 zerada e a ausência de F150 são o indício; o valor é prévia (Médio) pelo estoque contábil, que pode ser só mercadoria acabada (produção própria) — dizer isso na evidência.
- **Energia 2026 sem crédito.** Notas só na EFD ICMS-IPI; base = valor − ICMS destacado (Engie não destaca), × 9,25%. Não é "obrigação acessória" quando o crédito falta de fato.
- **ECF × DCTF.** Valor do risco = ECF − DARF pago (principal), positivo, sem multa/SELIC. DCTF a 1/5 da ECF aparece em várias empresas do mesmo contador.
- **IRRF de aplicação e possível omissão de receita.** Confronte os informes das fontes pagadoras com a ECD e a
  ECF por aplicação e período de apuração. Confira outras contas, lançamentos líquidos e diferenças entre o
  reconhecimento da receita e o resgate. Se restar divergência com efeito tributário possível, registre um achado
  próprio de **Risco**, com título de possível omissão de receita e decisão pendente. Estime o IRPJ/CSLL adicional
  mediante recálculo do período quando houver base defensável, identificando premissas, documentos e valor nominal.
  Rateio de informe anual só pode fundamentar cenário explícito, sujeito à conciliação. Sem base defensável, use
  'a_apurar', com valor desconhecido e documento que destrava a conta.
- **Vínculo com o IRRF.** Quando a divergência afeta uma oportunidade de IRRF, referencie os dois achados pela
  identificação interna na memória de cálculo. Na pendência do risco e da oportunidade, explique que a dedução
  depende de vincular o imposto retido ao rendimento oferecido à tributação no período (Súmula CARF 80).
  Mantenha o potencial de IRRF e a exposição de IRPJ/CSLL em linhas próprias, sem abatimento entre os valores.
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
- **Rateio que só troca crédito de código.** Mudar a proporção do 0111 entre receita tributada e não tributada não cria crédito quando a base de 101 + 201 já é 100% da base comum e o 201 foi descontado: some o aumento de um código com a redução do outro (M105, M200/M600) antes de chamar de "crédito a menor".
- **Combustível comprado com alíquota zero.** Antes de creditar diesel, GLP ou outro combustível de um período, confira na nota e no C170 se a compra foi com alíquota zero (reduções temporárias de 2022 e 2023 e suas reonerações): aquisição não sujeita ao pagamento não dá crédito (Leis 10.637/2002 e 10.833/2003, art. 3º, § 2º, II). "É o mesmo item que a empresa já credita" só vale para o mesmo período.
- **JCP sobre conta que a lei não lista.** A base do JCP é a lista fechada do art. 9º, § 8º, da Lei 9.249/1995 (capital, reservas de capital, reservas de lucros, ações em tesouraria, prejuízos acumulados). Lucros acumulados não entram; monte a base por conta da ECD (J100/I155) e mostre a conta usada.
- **Obra tratada como máquina.** Edificação e benfeitoria (materiais de construção, "obras em andamento") dão crédito em 24 parcelas mensais ou pela depreciação, e só depois da conclusão (Lei 11.488/2007, art. 6º): separe as parcelas que vencem após o corte, como no CIAP, e prove a conclusão.
- **Benefício já excluído pela empresa.** Antes de estimar crédito por exclusão de subvenção ou de benefício fiscal, confira se a empresa já o excluiu na apuração ou no DARF daquele ano; se já excluiu, o valor provável é zero. Tese não pacificada (exclusão após a Lei 14.789/2023) é fundamento frágil, nunca confirmado.
- **Suspensão aceita sem conferir as condições.** Saída com CST de suspensão (ex.: CST 09 na venda de leite in natura, art. 9º da Lei 10.925/2004) só vale se vendedor e comprador cumprem as condições da lei (atividade do vendedor, regime e produção do comprador). Sem a prova, a receita é tributada: registre o risco com o teto e o documento que afasta.
- **Saldo de crédito ressarcível que a revisão apontou e ninguém registrou.** Saldo de crédito vinculado a receita não tributada (código 201/301 no M100/M500) não levado ao 1100/1500 vira oportunidade de ressarcimento ou compensação (Lei 11.033/2004, art. 17; Lei 11.116/2005, art. 16): o que a revisão independente aponta tem achado ou motivo para não ter.
- **Lançamento contábil contado duas vezes.** Conta da ECD pode ter os lançamentos individuais e um lançamento-resumo do mesmo valor (ex.: "Serviços Prestados (RPA)"): some por documento ou histórico sem duplicar e feche com o saldo da conta (I155) antes de estimar.
- **Comparação anual onde a defasagem é mensal.** Crédito que a empresa toma com um mês de defasagem (pedágio, energia, frete) compara-se competência a competência com a defasagem, não pelo total do ano; a diferença anual vira falso "crédito a menor".
- **Item filtrado pelo código interno.** Produto que muda de código (diesel, insumo principal) some do filtro: selecione por NCM e descrição, e confira o volume mês a mês para achar o salto.
- **Crédito que a empresa deixa de tomar de propósito.** Antes de estimar, descubra o padrão (UF do fornecedor, tipo de documento, regime do fornecedor) e diga por que ela não toma; sem isso o valor não se sustenta.
- **Gasto que parece seguro e não é.** Rateio de cooperativa ou associação de proteção veicular não é prêmio de seguro: confira o documento antes de classificar como insumo.
- **Transferência e remessa contadas como receita.** O perfil de receita sai das vendas (CFOP 5101/5102/6101/6102/7101 e afins) sem transferência entre estabelecimentos (5151/5152/6151/6152 e afins) nem remessa (59xx/69xx). Mudança de padrão de CFOP no período (ex.: venda que passou de 5102 para 5101) também se confere: premissa de atividade errada contamina a revisão e as teses.
- **Contribuição substituída sem deduzir a substitutiva paga.** Risco de troca de regime previdenciário (CP sobre a comercialização × CP patronal sobre a folha) desconta, mês a mês, a contribuição substitutiva já paga (códigos na consulta 031) e exclui os meses em que o regime antigo ainda vigia. Com pagamento, a decadência é a do art. 150, § 4º, do CTN, não a do art. 173, I. Avalie a defesa específica do setor (ex.: agroindústria, Lei 8.212/1991, art. 22-A) e cite a norma que de fato traz a regra; concilie a folha da ECD com a base declarada no eSocial e na DCTFWeb.
- **Prazo sem objeto.** Cada prazo da agenda nomeia o item e o valor que ele protege; sem item com valor (competência sem pagamento, tributo pago exatamente pelo devido, CIAP de saída isenta, lançamento já declarado e quitado), não há prazo. A medida segue o tipo: crédito extemporâneo por escrituração/retificação da EFD; ressarcimento por PER do trimestre; saldo negativo com a ECF retificada antes da restituição; tese judicial por ação ou mandado de segurança; CIAP e ICMS na EFD ICMS. PER/DCOMP não é remédio universal.
- **Crédito imediato misturado com crédito parcelado.** Na mesma frente de ativo, separe a base de crédito imediato (máquinas e equipamentos que a lei admite) da edificação e benfeitoria (24 meses ou depreciação) e mostre as duas parcelas.
- **Compensação que depende de retificar a ECF.** Saldo negativo ou pagamento a maior de IRPJ/CSLL só se compensa no valor que a ECF transmitida sustenta; o restante exige a ECF retificada antes, e isso é pendência do item, não valor disponível.
- **Risco apresentado pelo teto teórico.** Antes de somar o risco do período inteiro, procure a regra de transição que preserva o crédito (ex.: LC 192/2022, art. 9º, parágrafo único, manteve ao adquirente final os créditos do diesel) e a noventena: o risco é só a janela realmente exposta (421: R$ 311 mil de teto contra ≈ R$ 43,9 mil expostos). Mostre o teto e a parcela exposta separados.
- **Risco sem indício positivo.** Hipótese que só existe porque falta o documento (XML ausente, nota com CST e alíquota regulares, fornecedor distribuidor) não é risco: é conferência pendente, sem valor no total de riscos, até aparecer o indício.
- **Base com ressalva do BAT tratada como comprovada.** Consulta que o manifesto do BAT marca em `valores_afetados` (ex.: desconto maior que o item, critério mantido por decisão do Diego) não prova valor sozinha: estime com o critério declarado ou refaça a base sem o efeito e demonstre em `apresentacao.ressalva_bat`.
- **Crédito de ICMS de exportação sem a prova do insumo.** Manter o crédito das entradas usadas em produto exportado exige provar o vínculo do insumo com a exportação (XML da entrada, DU-E e o produto exportado). Separe o extemporâneo do corrente; a via é a escrituração e o crédito acumulado (e-CredAc em SP), não pedido de restituição; enquanto a prova depende de documento, dê faixa.
- **Extemporâneo somado ao corrente.** Crédito de períodos passados e do período corrente têm vias e prazos diferentes: separe os dois valores. Quando a prova depende de documento ausente (XML, DU-E), dê faixa e diga o que a fecha.

Auditoria independente da CLIENTE_910 119 (27/11/2026; erros conferidos nas fontes primárias):

- **Regime de PIS/COFINS do NCM tirado de memória.** O enquadramento de cada NCM (monofásico, alíquota zero, ST, tributado) sai da coluna "Regras Fiscais" do Processamento de NCM do MA (70 monofásico, 73 alíquota zero, 75 ST…), que já cobre entradas e saídas, ou do texto legal datado — nunca de lista escrita pelo agente. Ex.: desde a Lei 12.839/2013 a posição 33.06 e o sabão 3401.11.90 Ex 01 são alíquota zero (Lei 10.925/2004, art. 1º, XXVI e XXVII), não monofásicos (Lei 10.147/2000, art. 1º, "exceto 33.06"). O regime decide fundamento e CST da retificação (06 × 04). O mesmo NCM tem um só regime em todas as frentes; o débito indevido de saída desconta o crédito já tomado nas devoluções de venda dos mesmos NCM (natureza 12).
- **Tese de débito sem a composição do pagamento.** O valor da tese (Tema 69, base de PIS/COFINS, própria base) segue a regra do período inteiro, mas a carteira separa, por competência: pago em DARF (restituição/compensação, prazo de 5 anos de cada DARF, só o PER/DCOMP interrompe), quitado em DCOMP (devolve crédito), absorvido por crédito no próprio mês (vira saldo credor: só se recupera retificando a cadeia 1100/1500 dos meses seguintes), sem débito na DCTF (retificar a DCTF antes do pedido) e em aberto (reduz a dívida, não é crédito a receber). O caixa é Σ min(tese do mês, recolhido no mês); `pago_darf` numa linha só para o período inteiro é erro de estratégia.
- **Prejuízo fiscal e base negativa pelo saldo refeito.** Antes de dar valor à compensação, feche duas cadeias: (1) a Parte B declarada ano a ano (M010/M410/M500 de cada ECF; ano sem registro = saldo zero; estorno em M410 trava o valor até a ECF retificada); (2) a origem contábil do prejuízo novo (CMV × histórico, estoque contábil × H005, troca de contador, lançamento único de custo). Saldo reconstituído pela Parte A não é saldo disponível; restabelecer um saldo estornado pode reabrir fiscalização do período que o gerou.
- **Devolução de compra sem estorno do crédito.** Devolução de mercadoria comprada com crédito (CFOP 5201/5202/6201/6202 e afins, C170 com CST de crédito) exige estorno no M110/M510 do mês; sem estorno, é risco — confira mês a mês contra os ajustes.
- **PER/DCOMP do acervo esquecido.** A consulta de processamento do e-CAC (`1. Documentos\PERDCOMP\consulta_processamento_*.xlsx`) substitui a lista 095 do MA e traz DCOMP de pagamento indevido (inclusive do eSocial) com despacho e discussão na DRJ: leia antes de concluir "sem DCOMP" ou "origem desconhecida".
- **Critério de desconto aplicado sem testar a nota.** Antes de usar "item − desconto" (critério do BAT), teste contra o total da nota se o item já vem líquido; linhas com base negativa não se somam; achado que parte desse critério cita a ressalva do BAT. Dois achados com premissas opostas sobre o mesmo desconto não convivem.
- **Indício citado não é indício tratado.** O achado que dá destino a um indício precisa conter as linhas que o geraram (mesmos itens, contas ou notas); citar o id num achado de outro assunto não fecha o indício — e a regra corrigida volta à fonte (ex.: a regra do NCM gravada no Exceções por Item).

## Memória de cálculo, recuperável e enquadramento (revisão crítica da caso de referência e cotejo da CLIENTE_910 119, 28/11/2026)

Regras gerais, cada uma com o caso que a originou. O caso ilustra; a regra vale quando o fato se repete, não por analogia
com o cliente.

- **Extração com valor digitado não é memória.** O valor tem de se reconstruir, linha a linha, a partir da fonte:
  coluna derivada só com fórmula declarada (`calculo.memoria.colunas`), parâmetro com fonte e tipo, papel de trabalho
  da frente com origem conferida linha a linha (`memoria.origem`). Na 112, 21 das 26 evidências repetiam o valor da IA
  em C6. Conta certa com premissa jurídica errada continua errada: a memória prova a conta, não o direito.
- **Crédito extemporâneo já apropriado no F100.** Antes de chamar de oportunidade um crédito de PIS/COFINS, cruze com o
  F100, o F120 e o F130 escriturados a partir da primeira competência do achado: o extemporâneo entra num mês posterior,
  com a data da operação desse mês (o F100 de 12/2024 da 112 trazia energia, locação e fretes de 2022 a 2024 com data de
  12/2024: O13E, O13EI, O23L e O13F contavam de novo). O motor acusa
  `CRUZAMENTO_EFD_PENDENTE`; o que já foi tomado entra em `memoria.aproveitamento`, com a fonte.
- **Conta contábil com outro sentido em outro exercício.** Classifique o lançamento pela descrição da conta no ano dele
  (I050 de cada ECD). Na 112, a 421020034 era pedágio até 2023 e multa de trânsito em 2024-2025 (235 linhas, R$ 122,9
  mil no O21PED). O motor acusa `CONTA_SENTIDO_DIFERENTE`.
- **Multa e despesa não elegível no crédito.** Multa, cartório, reembolso de viagem e despesa pessoal não são insumo nem
  despesa que gera crédito; saem com motivo (`CREDITO_SOBRE_MULTA`).
- **Imobilizado por bem, finalidade e entrada em operação.** Máquina de produção, veículo, móvel, informática e
  material de obra têm regras distintas: classifique bem a bem (no O13A da 112, quadriciclo, Doblò, moto, cimento,
  notebook, TV e geladeira estavam como máquina). Máquina e equipamento usados na produção ou na prestação de serviço dão
  crédito pela depreciação ou, por opção, em 48 meses ou de imediato nas hipóteses da lei (Lei 10.833/2003, art. 3º,
  VI, §1º, III, e §14; Lei 11.774/2008); confira na norma a condição de cada forma (bem novo, data de aquisição) antes
  de aplicar. Bem fora da produção (veículo de passeio, móvel de escritório, eletrodoméstico) não dá crédito.
- **Obra em andamento não é edificação em uso.** O crédito de edificação usada na produção (pela depreciação, ou em 24
  meses pela Lei 11.488/2007, art. 6º) só começa com a conclusão da obra; parcela vincenda não é crédito vencido (O13AE da 112: obra de Itatiba em andamento em
  31/12/2025). A memória separa vencidas e vincendas.
- **Folha contábil líquida de estornos.** Some débitos menos créditos/estornos da mesma conta e mês; somar só os débitos
  infla a base (R25 da 112, folha da ECD de 2022-2024). O motor acusa `CONTABIL_SEM_ESTORNO`.
- **RAT e FAP efetivos.** Use a alíquota que a empresa recolheu, por exercício e estabelecimento (GFIP/DCTFWeb), não o
  RAT mínimo do CNAE: na 112 o risco foi calculado com 1% e a empresa pagou RAT×FAP de 4,95% em 2022. Parâmetro setorial
  deixa a classe estimada.
- **Saldo negativo por fonte pagadora e por ano.** O IRRF que compõe o saldo negativo é o do ano-calendário de apuração
  do saldo (não o do ano em que se transmite o PER/DCOMP), conferido por fonte pagadora (informe/DIRF/EFD-Reinf). Na 112, o O17SN citava o IRRF de 2024 para o saldo de 2025.
- **Prejuízo fiscal e base negativa efetivamente declarados.** Só o saldo da Parte B declarado e não estornado (rotina
  `prejuizo_fiscal`); estorno na ECF trava o valor até a retificação (O19 da CLIENTE_910).
- **Enquadramento pela legislação vigente na competência.** Antes de chamar de risco uma tributação, confira a regra do
  produto no mês: café cru (NCM 09.01) tem alíquota zero de PIS/COFINS (Lei 10.925/2004, art. 1º, XXI) e o CST 06 está
  certo (R14 da 112 era falso). Regra de suspensão já revogada não sustenta risco nas competências posteriores à
  revogação: confira na norma a data em que deixou de valer.
- **Teto de caixa do indébito.** Repetição de indébito e compensação de pagamento pedem no máximo o que foi pago, por
  tributo e competência, somando todas as teses sobre o mesmo DARF (CLIENTE_910: T10, T13 e O11_SALDO pediam R$ 3,55 mi contra
  R$ 2,74 mi pagos). Teses que dividem o pagamento se declaram em sobreposição, nunca como "complementares". Crédito
  escritural e ressarcimento não dependem de pagamento e não passam por esse teto.
- **Ausência de documento se demonstra.** "A apurar" leva a busca feita (`apresentacao.busca`: documento, padrões e
  pastas); se a busca acha o arquivo, leia-o e calcule. Quando o acervo tem a informação, conclua o cálculo: não
  transfira ao operador o que dá para fazer aqui.
- **Prazo com o valor que ele ameaça.** O prazo de cada competência vem com o valor daquela competência (bloco "Valor
  por competência e prazo" da memória), não com o total do item.
- **Não confirme para passar no aceite.** Confirmada exige memória reproduzível, documento do acervo para cada premissa
  e controle com a fonte oficial; com premissa estimada, a classe é estimada e a premissa fica nomeada.
- **Compensação não tem "crédito de origem desconhecida" sem a consulta de processamento.** A consulta de PER/DCOMP do
  e-CAC (`consulta_processamento_*.xlsx`, papel `perdcomp_processamento`) traz o tipo de crédito e a situação de cada
  PER/DCOMP, inclusive dos que não têm PDF (CLIENTE_910: 108 DCOMP de pagamento indevido do eSocial, 12 PDFs). O risco de não
  homologação é o débito compensado com multa e juros de mora; a multa isolada de 50% do art. 74, § 17, da Lei
  9.430/1996 pela mera não homologação não entra (STF, Tema 736).

## Conferência independente das execuções integradas da 2.3.16 (caso de referência e caso de referência, 29/11/2026)

Erros de julgamento que revisores independentes acharam nas fontes primárias. Cada um vale quando o fato se repete.

- **Selic na 024 só sobre pagamento efetivo.** Débito extinto por crédito escritural não gera indébito com Selic; a
  recomposição do crédito é sem atualização (ADR 0001, `docs/adr/0001-selic-na-024.md`; `consulta_024.py` segrega).
  Na 453, o "Total a Recuperar" do pool punha R$ 189,4 mil de Selic sobre débito que nunca foi pago em dinheiro.
- **Risco sem exposição de caixa não soma.** PER de restituição ou ressarcimento sem DCOMP vinculada, se indeferido, não
  gera débito nem multa isolada (STF, Tema 736): não é risco de caixa. Registre `apresentacao.sem_exposicao.motivo` (o
  risco sai da soma e fica listado à parte) e ponha a medida (desistir, retificar) na pendência. Na 449, o R20_PER2024
  somou R$ 217,6 mil de risco sem desembolso possível.
- **Benefício condicionado à qualidade do destinatário.** Isenção, suspensão ou alíquota que dependem de quem compra
  exigem conferir o destinatário de cada saída: atividade (CNAE), inscrição, regime. Não aceite pelo nome. Na 449, o
  milho saiu isento de ICMS (Conv. ICMS 100/97, como internalizado no RICMS/RO, que restringe os destinatários) para
  comerciantes, cerealista e uma hidrelétrica, cerca de R$ 221 mil de risco omitido. Na mesma empresa, vendas com a
  suspensão do art. 9º da Lei 10.925/2004 para uma granja e uma cooperativa, aceitas pelo nome como agroindústria,
  somaram cerca de R$ 53 mil.
- **Mesma premissa em todos os achados que usam a mesma base.** Se um achado trata uma parcela como não receita (ex.:
  ICMS desonerado abatido do preço, desconto incondicional), os achados que calculam sobre a mesma receita aplicam a
  mesma premissa ou declaram por que não. Na 449, o T22 excluiu R$ 3,22 mi de ICMS desonerado da base, e o R11_CST09_PF
  calculou o risco sobre a base bruta, que os contém.
- **Bem de revenda segue a receita da revenda.** O crédito sobre mercadoria comprada para revenda é apropriado
  diretamente à receita dessa revenda (tributada, suspensa, isenta). O rateio do 0111 é dos custos comuns. Na 449, o
  O_T12_INSUMOS rateou DDG, torta e farelo revendidos com suspensão.
- **Frete na compra de insumo não onerado.** A Súmula CARF 188 (vinculante) permite o crédito sobre o frete tributado
  contratado de forma autônoma na aquisição de insumo não onerado. A glosa só se sustenta onde o bem tem destinação que
  veda o crédito (ex.: revenda com suspensão pela cerealista, art. 8º, §4º, II, da Lei 10.925/2004), e o fundamento
  tem de ser esse, não "jurisprudência dividida".
- **Estimativa mensal de IRPJ/CSLL não se compensa.** Débito de estimativa não pode ser compensado por DCOMP (Lei
  9.430/1996, art. 74, §3º, IX): a DCOMP é considerada não declarada. Saldo negativo e pagamento indevido quitam outros
  débitos (ex.: IRRF, contribuição previdenciária, art. 26-A da Lei 11.457/2007), nunca a estimativa, que só se quita
  por DARF. Na 449, a pendência do saldo negativo mandava compensar as estimativas de 07/2026.
- **Parâmetro de um regime de fornecimento não serve a outro.** A razão de consumo produtivo do mercado cativo de energia
  não se aplica ao contrato de mercado livre, que tem energia e uso da rede em documentos próprios. Calcule pelos
  documentos de cada contrato. Na 453, o T16_ICMS_ENERGIA estimou R$ 68,2 mil com a razão do cativo.
- **Direito que depende de fato não provado não é estimativa de valor.** Se o crédito depende de fato ainda não
  comprovado (o estabelecimento era industrial na competência; o insumo foi aplicado em produto que dá direito), o
  valor bruto não basta. Nomeie o fato na pendência e deixe a realização condicionada à prova. Na 449, o
  T15_IPI_EMBALAGEM somava o IPI da sacaria de 02/2023, quando a empresa se declarava não industrial e ensacava milho
  fora do campo do IPI.
