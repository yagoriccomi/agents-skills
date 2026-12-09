# CIAP — projeção sem XML (caso de verificação: CLIENTE_016, 16/11/2026)

A consulta 040 (187) lista as notas de ativo fora do G130. Sem o XML importado no MA, o
ICMS vem vazio e o crédito sai zero: **esse zero não é descarte**. Projete pelo bem.

## 1. Bens

Parta das notas e itens da 040. Para cada bem: data de entrada, valor, descrição, UF de
origem/destino, CFOP, CST, NCM. Confira no razão (ECD I250/I155) se o bem está no ativo
e se houve baixa ou venda (CFOP 5551 na 035). Procure notas relacionadas fora da 040
(ex.: faturamento antecipado CFOP 1922 e remessa posterior).

## 2. ICMS da operação, bem a bem

Consulte as tabelas internas e confira em fonte oficial vigente na data da operação a
alíquota, a carga efetiva, redução de base ou tratamento específico. Justifique a
premissa de cada operação no `recortes.py` do cliente. Dois enquadramentos plausíveis →
dois cenários e qual campo do XML decide (pICMS, vICMS, orig, NCM, vICMSST). Não usar
12% como piso nem 18% como teto por padrão.

Exemplos validados (SP): caminhão NCM 8704.22.10 em operação interna, 12% (RICMS/SP,
art. 54, XI; RC 24718/2021), alternativa 13,3% com o complemento do § 7º; interestadual
com origem 2/3/8 a 4% (Res. Senado 13/2012); carroceria NCM 8707, 18% (art. 52, I).

## 3. Parcelas e fator

Segregar previamente por CNPJ completo, inscrição estadual e UF do estabelecimento.
Nunca aplicar UF, alíquota ou média de fatores de outra filial. Troca de inscrição
exige prova de continuidade e subtotal condicionado próprio. Consulta 040 produzida
com UF global ou fator médio global deve ser recalculada antes de alimentar o painel.
Meses com fator ausente ficam no subtotal condicionado; não se tornam comprovados.


`scripts/ciap_projecao.py`: ICMS ÷ 48 por mês desde a entrada × fator CIAP da competência
(consulta 058). Confira que a coluna lida é o índice da competência certa (o índice cai
abaixo de 1 nos meses com saída não tributada). Corte = mês solicitado ou o corrente.
Apresente separado:

- **Até o corte, fator disponível** — soma das parcelas com o índice de cada mês.
- **Até o corte, fator pendente** — meses sem índice; fator projetado com a origem
  (padrão: média dos últimos 12) e subtotal próprio.
- **Após o corte** — potencial bruto pelas parcelas restantes de cada bem. Nunca por
  diferença ICMS total − acumulado (carregaria as reduções passadas).

Venda antes de 48 meses interrompe as parcelas (LC 87/96, art. 20, § 5º, V): sem a
identificação do bem vendido, use a hipótese de venda como piso da faixa.

## 4. Apropriação anterior

G125/G130 vazios não provam ausência de crédito. Confronte o E111 (códigos de outros
créditos/extemporâneo) e o C197 por período e composição.

## 5. Sumário e e-mail

`apresentacao.classe="estimada"`, `faixa`, `subtotais` (fator pendente e após o corte),
`documentos` por nota (XML: base e destaque; controle do ativo: destinação e baixa;
escrituração/E111: apropriação anterior) e `efeito` (redução do ICMS a recolher ou saldo
credor escritural). Bem possivelmente alheio (veículo de passageiros) em linha própria,
grau Alto (LC 87/96, art. 20, § 1º). ICMS-ST sem base conhecida: `a_apurar`.
