# REGRAS DE QUALIDADE INVIOLÁVEIS — Análise PIS/COFINS

**Status:** OBRIGATÓRIO. Carregar no Passo 0 junto com os demais arquivos de referência.
**Origem:** Erros materiais corrigidos pelo Diego em diagnósticos reais. Cada regra existe porque já foi quebrada e gerou retrabalho ou risco de entrega errada.
**Aplicação:** TODAS as skills tributárias — `analista-pis-cofins-fiscal`, `expert-pis-cofins-fiscal`, `parecer-tributario`, `rt-qa-tributario-fiscal`, `analista-senior-icms-fiscal` (no que couber).

---

## Regra 1 — Hierarquia de teste em cascata (PIS/COFINS)

Toda classificação de PIS/COFINS DEVE passar pelos 3 testes nesta ordem, sem pular:

### Passo 1 — Regime concentrado/monofásico aplicável?
- **Lei 13.097/2015 art. 14** — bebidas frias (revogou e substituiu o antigo art. 58-A da Lei 10.833/03). Atacadista é tributado, varejista alíquota zero. Texto literal exclui Ex 01 e Ex 02 do 2202.99.00.
- **Lei 10.147/2000** — medicamentos (Cap 30), cosméticos, perfumaria, higiene pessoal (Caps 33 e parte do 34). Anexo lista NCMs literais.
- **Lei 9.718/1998 arts. 4º e 5º** — combustíveis, álcool (incluindo álcool não combustível pós COSIT 287/2024).
- **Lei 10.485/2002** — autopeças, máquinas, veículos.

### Passo 2 — Se NÃO entra em concentrado: alíquota zero autônoma se aplica?
- **Lei 10.925/2004 art. 1º** — cesta básica, leite e derivados, carnes, hortifrúti, bebidas e compostos lácteos, fórmulas infantis (inciso XI), queijos (XII), e demais incisos.
- **Lei 10.865/2004 art. 8º** — itens específicos na importação.
- **Decretos específicos** com vigência confirmada na data da análise (ex: Decreto 12.525/2025 etanol não combustível).

### Passo 3 — Se NÃO entra em alíquota zero: tributação normal
- Cumulativo: 0,65% PIS / 3,0% COFINS
- Não-cumulativo: 1,65% PIS / 7,6% COFINS

> **REGRA INVIOLÁVEL:** Nunca pular do Passo 1 direto pro "tributação normal" sem testar o Passo 2.
>
> **Exemplo histórico (CLIENTE_912 865):** bebida láctea em NCM 22029900 sem Ex está fora do regime de bebidas frias da Lei 13.097/15 (art. 14 § único limita a água, refrigerantes, chás, refrescos, cerveja sem álcool, repositores hidroeletrolíticos, bebidas energéticas e compostos com taurina/cafeína — bebida láctea NÃO está nessa lista). MAS continua tendo **alíquota zero pela Lei 10.925/04 art. 1º XI** ("bebidas e compostos lácteos destinados ao consumo humano"). Quem pula para "tributação normal" erra.

---

## Regra 2 — Citação literal obrigatória antes de fechar

Nenhuma classificação pode sair como "fechada/ALTA confiança" sem:

1. **Lei + artigo + inciso** citados explicitamente.
2. **Texto literal** da norma colado na justificativa — não paráfrase, não interpretação.
3. **URL da fonte primária** — `planalto.gov.br`, `normas.receita.fazenda.gov.br`, `sped.rfb.gov.br`. Sites secundários (Lefisc, Portal Tributário, Fazcomex, fóruns Contábeis) são apoio, não fonte primária.
4. **Vigência confirmada** na data de referência da auditoria.

Se não tenho o texto literal na mão → não fecho. Marco como `[PESQUISAR]` ou `confianca: MEDIA`.

---

## Regra 3 — Anti-padrão "pesquisa override"

A skill `research` (plugin mattpocock-skills) **complementa, não substitui** o conhecimento técnico do analista PIS/COFINS.

| Situação | Ação correta |
|---|---|
| Pesquisa **contradiz** conclusão técnica anterior baseada em lei conhecida | **PARAR, investigar a divergência, perguntar ao usuário se necessário.** Nunca silenciar o conhecimento técnico anterior. |
| Pesquisa **complementa** com texto literal de fonte primária que eu não tinha | Atualizar conclusão e citar a nova fonte. |
| Pesquisa traz uma **Solução de Consulta** | Ler com cuidado: é de **classificação fiscal** (qual NCM aplicar) ou de **tributação** (qual regime PIS/COFINS aplicar)? São coisas diferentes — não confundir. |
| Pesquisa retorna inferência ("portanto, fora do regime A → tributação normal") | **Validar** se a inferência testou o Passo 2 da Regra 1. Se pulou, refazer. |

> **Exemplo histórico (CLIENTE_912 865):** o `perplexity_reason` concluiu que bebida láctea em 22029900 sem Ex tinha "tributação normal" porque "está fora dos Ex 01-04". A pesquisa pulou o teste da Lei 10.925/04. Repassei sem cruzar com o que eu mesmo já tinha citado na análise técnica anterior. Diego corrigiu.

---

## Regra 4 — Calibração honesta de confiança + gating de entrega

Cada classificação carrega campo `confianca: ALTA | MEDIA | BAIXA`.

| Nível | Critério | Pode virar entrega? |
|---|---|---|
| **ALTA** | Lei + texto literal + fonte primária + vigência confirmada | Sim, direto. |
| **MEDIA** | Lei conhecida mas sem texto literal recente, OU divergência entre fontes secundárias, OU regra com exceção provável | Não. **Obrigatório passar por `research` (plugin mattpocock-skills) antes de virar entrega.** |
| **BAIXA** | Dúvida material, descrição ambígua, NCM sem amostras claras, item edge case | Não. **Obrigatório validação humana do Diego antes de fechar.** |

**Calibração honesta:** se tenho dúvida real, marcar MEDIA mesmo que pareça "lei clássica". O custo de sobrechecar é pequeno; o custo de errar uma classificação que vira entrega ao cliente é alto.

---

## Regra 5 (bônus, derivada) — Auto-revisão antes de comunicar

Antes de mandar resposta com classificação tributária, fazer pergunta interna:

> **"Qual é o ataque a essa conclusão? Que contra-exemplo ou exceção um auditor da Receita levantaria?"**

Se não consigo formular um contra-exemplo plausível, provavelmente não dominei a regra. Volto e pesquiso.

Padrões clássicos de contra-ataque:
- "E se a descrição for outra dentro do mesmo NCM?" (NCMs heterogêneos como 22029900, 33072090)
- "E se o cliente for atacadista, não varejista?" (mudança crítica em bebidas frias após Lei 13.097/15)
- "E se a vigência mudou recentemente?" (Decretos 2024-2025)
- "Existe Solução de Consulta COSIT contradizendo isso?"

---

## Aplicação operacional

Toda nova análise PIS/COFINS (qualquer cliente, qualquer NCM) **começa carregando este arquivo** junto com os demais references da skill. Se for ignorar alguma das 5 regras em uma classificação específica, **declarar explicitamente o motivo** na justificativa do item.

Histórico de erros que originaram este arquivo está documentado em projeto-específico (CLIENTE_912-865 — sessão 2026-05-04). Novos erros corrigidos pelo Diego devem ser **acrescentados** a este arquivo, não substituídos — a memória cresce com a experiência.
