# Carteira de oportunidades e riscos e painel final de revisão

## Seleção comercial

O filtro superior abrange as duas abas e mostra a quantidade de cartões ativos.
Escolha tipo, tributo, valor mínimo ou uma lista personalizada. Incluir, excluir
e inverter afetam apenas o recorte indicado. Confira a prévia líquida antes de
confirmar. Para apresentar exclusivamente um grupo, exclua os demais grupos
ou exclua todos e inclua o grupo desejado. Restaurar recupera o último lote,
com proteção contra alterações posteriores nos mesmos cartões.

A seleção fica em `apresentacao` no arquivo de decisões, separada dos aceites
e do descarte técnico fundamentado. Ela controla Sumário, evidências comerciais
e e-mail. Os requisitos de aceite, as sobreposições e as restrições de uso
continuam valendo. Aguarde a confirmação da fila antes de gerar. Uma falha
permite repetir a mesma operação. Em conflito, confira o estado persistido.
Somente **Gerar entrega** atualiza os documentos.

O Painel Final usa `_Análise das consultas/carteira.json`. O botão **Gerar entrega**
chama `scripts/gerar_entrega.py`. Com índice WGM validado, o gerador reutiliza
a evidência persistida e aplica as decisões comerciais. Nada é enviado.

A revisão do painel é editorial e comercial: **manter** preserva a classe técnica da parcela
(confirmada, estimada, a apurar) e o Termo continua saindo com "Autorizado? = Não". Só a aprovação
técnica no recorte promove um valor a confirmado.

## No fluxo normal: carteira automática e entrega sem preparação por cliente

Nesta skill, `carteira.py` é a carteira econômica do pacote; o contrato do painel é `carteira_painel.py`. Ao concluir,
`diagnosticar.py` grava `<cliente>/2. Diagnóstico/_Análise das consultas/carteira.json` com `carteira_automatica.py`: um cartão por achado não
cancelado, uma parcela por competência (fechando no valor do motor), cadeia preenchida pela apresentação do achado, pela
carteira econômica e pela triagem de monetização; frente sem uso demonstrado em monitoramento, com a condição de
retomada; primeira tela padrão (confirmado, monetização comprovada, estimado, monitoramento, a apurar) e faixa
PRELIMINAR enquanto a cobertura estiver incompleta. Carteira feita à mão nunca é apagada (a automática vai para
`carteira_automatica.json`).

No caminho legado sem índice WGM, `gerar_entrega.py` congela carteira e decisões, roda o motor com `spec['revisao']` (`ctx.registrar` tira as
competências descartadas e cancela o achado descartado), confere motor × painel, monta o layout com `layout_auto.py`
(layout manual do cliente quando existe; senão, linha para o achado aprovado ou estimado com evidência registrada e,
no Pool, item do Catálogo; o resto em "Frentes fora da grade") e chama o montador do modelo detectado em
`2. Diagnóstico`: Pool (`montar-sumario-evidencias/scripts/apresentar.py`, também com zero confirmado) ou SK
(`scripts/apresentar.py`). Depois o e-mail, com a conferência da skill de e-mail, a lista de documentos e o registro.
Achado aprovado sem evidência registrada nem linha manual interrompe a geração com a instrução de registrar a evidência.

## Consultas durante a revisão

Abra **Tirar dúvida sobre este ponto** no cartão de oportunidade ou risco. O assistente usa o texto, os valores e
as evidências do cartão e busca no pacote indicado pela carteira apenas as memórias dos achados vinculados. O link
de cada evidência abre o arquivo original. Respostas factuais vêm da carteira e dispensam o executor.

Perguntas de interpretação e julgamento usam o fornecedor identificado ao iniciar o processo do painel na sessão
nativa. Uma abertura pelo Explorador, sem origem identificável, oferece consultas factuais. Para usar um fornecedor
diferente, encerre primeiro a instância local anterior. A assinatura e o saldo registrado pelo supervisor são
conferidos antes de cada despacho. Consultas entram no mesmo orçamento da empresa, na etapa `assistencia`.
Para carteira antiga sem limites registrados, a sessão nativa pode abrir o painel com `--orcamento-assistente TOKENS
CHAMADAS SEGUNDOS`, usando limites já autorizados. O registro mantém os despachos anteriores e dispensa reexecução
do diagnóstico. Ao atingir um limite, o painel preserva
o saldo e informa o bloqueio. As respostas de IA são reaproveitadas quando pergunta, cartão, evidências e fornecedor
coincidem. Em perguntas complementares, segue no máximo um trecho da última troca do cartão.

**Solicitar correção deste ponto** registra uma pendência de revisão em `_Análise das consultas/_controle_fluxo/assistente/solicitacoes`,
identificada pelo cartão e pelos achados vinculados. O usuário confirma o motivo antes de registrar. A solicitação
aguarda revisão e mantém os valores, as decisões comerciais e os tickets existentes.

## Antes de levar ao painel: investigação pronta

Cada cartão precisa responder, sem o Diego abrir outro arquivo:

1. o que aconteceu, em quais competências e quanto;
2. quanto está comprovado, quanto é estimado e quanto já foi aproveitado;
3. por qual caminho cada parcela vira benefício econômico **para esta empresa**;
4. qual evidência sustenta, o que falta, quem detém o documento e qual valor ele destrava.

Esgote o acervo antes (SPED, e-CAC, razão, PER/DCOMP, ZIPs de XML) e pesquise fonte oficial na
dúvida jurídica ou operacional. Só vai ao Diego o que é anomalia, escolha comercial ou decisão
entre alternativas com consequências diferentes para o cliente: registre em `decisao_diego`.

## Seguir o dinheiro, por competência, até o destino

Para cada competência: apuração original e recalculada; escrituração, declaração, guias pagas,
retenções, PER/DCOMP, conta corrente fiscal e parcelamentos. Cada parcela registra
**origem → forma de quitação → providência cabível → efeito econômico → evidência**.

| Quitação (`quitacao`) | O que demonstrar | Campos exigidos |
|---|---|---|
| `pagamento` | Guias vinculadas ao débito recalculado, pedidos/restituições/compensações anteriores, quanto ficou indevido e livre. Valor nominal da guia não comprova indébito. | `guias` (`numero`, `valor`, `vinculado`, `ja_utilizado`) |
| `compensacao` | Cada DCOMP: crédito de origem, débito atingido, valor, estado atual; se cabe retificar, cancelar ou outro procedimento pela regra aplicável; efeito líquido, inclusive débito que volte a ficar aberto. "Em análise" não autoriza presumir cancelamento. Saldo recomposto não é dinheiro recebido. | `dcomp` (`numero`, `credito_origem`, `debito`, `estado`, `procedimento`, `fundamento`) |
| `parcelamento` | O que entrou na consolidação, separado do conta corrente; possibilidade e efeito de revisar a consolidação. | `parcelamento` (`numero`, `situacao`, `revisao`) |
| `aberto` | Débito em aberto no conta corrente: redução de dívida, contada uma única vez. | `debito_ref` (único na carteira) |
| `retencao`, `saldo`, `nao_quitado` | Origem do saldo ou da retenção e por que via é aproveitado. | — |

Efeito econômico (`efeito`): `caixa` (entra dinheiro), `reduz_divida`, `recompoe_saldo`,
`uso_futuro`, `monitoramento`, `sem_efeito` (parcela do potencial que não vira benefício; explique
em `observacao`) e `ja_aproveitado`.

Regras que o validador aplica (`python -I scripts/carteira_painel.py validar <carteira.json>`):

- **Potencial fechado.** Com `potencial` no cartão, a soma das parcelas (inclusive `sem_efeito` e
  `ja_aproveitado`) tem de fechar com ele ao centavo: potencial de R$ 258 mil com R$ 180 mil
  restituíveis exige as parcelas que explicam os outros R$ 78 mil.
- **Etapas sucessivas contam uma vez.** A etapa seguinte da mesma parcela (crédito recomposto que
  depois compensa um débito) leva `etapa_de` e fica fora de todos os totais.
- **Dívida aberta uma única vez.** Duas parcelas não podem reduzir o mesmo `debito_ref`.
- **Prazo só com capacidade demonstrada.** `prazo` exige `demonstrado: true`, uma `via` que conste
  em `capacidade` e capacidade líquida dos **últimos seis meses completos** que comporte o valor,
  descontadas retenções, deduções, DCOMPs já transmitidas e créditos próprios que disputam os
  mesmos débitos. Saldo negativo de IRPJ/CSLL só compensa PIS/COFINS, IRRF e CSRF; crédito
  previdenciário só com previdência (`natureza` × `aceita` da via).
- **Monitoramento.** Crédito que só aumentaria saldo sem uso previsível vai com `efeito:
  monitoramento` e `monitoramento.condicao_retomada` objetiva; o aprofundamento para aí.
- **Confirmado nunca carrega valor não validado.** Parcela `confirmada` precisa de achado aprovado
  no recorte; estimadas e a apurar ficam separadas e não se somam ao confirmado. Frentes com
  `sobreposicao` ficam fora do subtotal estimado.
- **Pendência utilizável.** Documento faltante vira linha em `pendencias`, sem duplicidade, com
  detentor e valor que destrava; para XML, chave de acesso (ou número, série e emitente),
  competência, item/bem e valor. Só entra o que foi procurado no acervo (inclusive ZIPs) e muda a
  decisão. O painel exporta a lista pronta para o cliente. Quando o documento chega, refaça só a
  parcela afetada (`parcelas` da pendência).

## Contrato do `carteira.json`

```json
{
  "versao": 1,
  "cliente": {"nome": "EMPRESA LTDA", "cnpj": "00.000.000/0001-00", "modelo": "SK"},
  "data_analise": "2026-11-18",
  "pipeline": {
    "especificacao": "2. Diagnóstico/_Análise das consultas/especificacao.json",
    "layout": "2. Diagnóstico/_Análise das consultas/layout.json",
    "saida": "2. Diagnóstico/_Análise das consultas/Entregas",
    "pos_montagem": []
  },
  "capacidade": [
    {"via": "PIS/COFINS, IRRF e CSRF", "aceita": ["saldo_negativo", "pis_cofins"],
     "meses": [{"competencia": "2026-04", "debito": 0, "retencoes": 0, "deducoes": 0,
                "dcomps": 0, "creditos_concorrentes": 0}]}
  ],
  "itens": [
    {"id": "O1", "tipo": "Oportunidade", "titulo": "…", "tributo": "PIS/COFINS",
     "natureza": "pis_cofins", "grau": "Baixo", "achados": ["O1"],
     "o_que_aconteceu": "…", "caminho": "…", "falta": "…",
     "potencial": 258000.00,
     "evidencias": [{"rotulo": "Papel de trabalho", "arquivo": "caminho relativo à pasta do cliente"}],
     "layout": {"situacao": "Texto da linha do Sumário com {n} competências ({periodo})."},
     "parcelas": [
       {"id": "O1-2024-03", "competencia": "2024-03", "valor": 1000.00, "classe": "confirmada",
        "origem": "…", "quitacao": "pagamento", "providencia": "restituição",
        "efeito": "caixa", "via": "PER/DCOMP – restituição", "demonstrado": true,
        "guias": [{"numero": "…", "valor": 1000.00, "vinculado": 0, "ja_utilizado": 0}],
        "evidencia": {"arquivo": "…", "aba": "…"}}
     ],
     "pendencias": [
       {"documento": "XML da NF-e", "detentor": "cliente", "destrava_valor": 500.00,
        "parcelas": ["O1-2024-04"], "chave": "…", "numero": "…", "serie": "…",
        "emitente": "…", "competencia": "2024-04", "item": "…", "valor": 500.00,
        "procurado_em": "acervo e ZIPs de XML"}
     ]}
  ],
  "email": {"arquivo": "E-mail Diagnostico - EMPRESA.md", "blocos": [
    {"texto": "**Assunto:** …"},
    {"item": "O1", "texto": "- **{titulo:O1} — {valor:O1}.** {n:O1} competências ({periodo:O1})."}
  ]}
}
```

`cliente.modelo` é `SK` (Sumário .xlsm com Termo) ou `Pool` (grade de importação do Pool, sem
Termo); sem o campo, vale `SK` para pasta em `1. Diagnostico Tributário SK` e `Pool` para
`Projeto NNN`. A parcela liga-se às linhas do papel por `competencia` (`AAAA-MM`) ou por
`linhas_competencias`; `achado` indica o ID do recorte quando o cartão tem mais de um.

Marcadores do e-mail e de `layout.situacao`: `{total_confirmado}`, `{total_estimado}`,
`{riscos_confirmados}`, `{valor:ID}`, `{n:ID}`, `{periodo:ID}`, `{titulo:ID}` e
`{capacidade:VIA}`. `{se:ID|frase}` mantém a frase só enquanto o cartão ou a parcela `ID` estiver
ativo (frase no meio de um parágrafo que cita uma competência). Bloco com `item` só entra se o cartão continuar ativo; com `parcela`, só se a
parcela continuar ativa. `"cola": true` junta o bloco ao anterior sem linha em branco (linha de
tabela ou de lista); `"se": "tem_confirmado"` ou `"tem_estimado"` condiciona o bloco ao total.

Texto fixo do modelo do Sumário que cita número de um cartão (quadro de considerações, por exemplo)
vai em `layout.textos` do cartão: `[{"aba": "Sumário Executivo", "celula": "C28", "contem": "trecho
que identifica a célula", "texto": "… {n:O5} competências …"}]`. A geração regrava a célula; se o
trecho de `contem` não estiver lá, falha em vez de escrever no lugar errado. Procure essas menções
no modelo antes de fechar a carteira.

Comece pelo esqueleto: `python -I scripts/carteira_painel.py esqueleto "<pacote da versão>" "<carteira.json>"`
cria um cartão por achado e uma parcela por competência com os valores do registro; a análise
completa a cadeia de cada parcela, as pendências, a capacidade e os blocos do e-mail.

## Recorte ciente da revisão

O motor tira do achado as linhas das competências descartadas e cancela o achado descartado por
inteiro (`ctx.registrar`). Evidência documental com fórmula própria precisa ignorar as mesmas
linhas: use `ctx.descartadas("<ID>")` (conjunto de `AAAA-MM`) ao montar a fórmula. Evidência de
dinâmica sobre a base recortada já sai coerente.

## Decisões e histórico

Cada operação confirmada grava `_Análise das consultas/_controle_fluxo/decisoes_carteira.json` (backup em `BAK_decisoes`), com o
histórico de quem mudou o quê e quando. Fechar e reabrir o BAT preserva tudo. A geração congela a
carteira e as decisões usadas (hashes no certificado interno da entrega).


## Estratégia consolidada por tributo (21/11/2026)

“Via e prazo” pertence ao tributo: PIS/COFINS, IRPJ/CSLL, Previdenciário, ICMS e IPI. Grupos de despesa mostram prova, competência, valor, uso anterior, impedimento e documento que destrava cada parcela. A estratégia não se repete por nota ou cartão.

Registrar `painel.estrategia_tributos`: composição sem dupla contagem, pagamentos individualizados, pedidos e decisões datadas, débitos livres, ressarcimento por trimestre de origem e capacidade líquida dos seis meses completos. Separar crédito novo, saldo já pedido, pagamento e destino. Soma de referências condicionadas não é crédito confirmado. A seleção editorial não muda a classe técnica.

Cada rota informa conclusão documental, prova, valor alocado e condição/prazo. Dado não demonstrado fica nulo. Não alocar estimativa; não reutilizar o mesmo recurso em dois tributos; não contar DCOMP já vinculada como débito livre. “Em análise” não prova cancelabilidade, e “análise concluída” não prova homologação ou pagamento. Conferir intimação, decisão, consumo e restituição de cada pedido. Cancelamento pode reabrir o débito; não equivale automaticamente a restituição.

Crédito extemporâneo mantém período de origem. Ausência de pedido em trimestre recente não autoriza deslocar crédito antigo. Receita não tributada não equivale a alíquota zero: conferir CST, hipótese legal, rateio e pedidos por trimestre. Não estimar prazo de caixa sem capacidade líquida ou andamento documental.

O módulo `estrategia_tributos.py` alimenta o painel e o e-mail a partir da seleção do respectivo canal. As composições recalculam por parcela. Antes de entregar, conferir rotas visíveis, prova individual, persistência e geração real. Não preencher lacunas com conclusão favorável. Identificar o documento exato e a parcela dependente.
