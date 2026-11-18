# INSTRUÇÃO: Agente Biógrafo — Gerar Persona do Especialista

## Contexto
- **Curso:** {NOME_CURSO}
- **Especialista:** {NOME_ESPECIALISTA}
- **Tema principal:** {TEMA}
- **Aulas em que aparece:** {AULAS_DO_ESPECIALISTA}

## Objetivo
Ler TODAS as transcrições em que este especialista aparece e gerar um perfil completo (persona) que permita a qualquer pessoa (ou IA) replicar o raciocínio, estilo e abordagem deste profissional.

## COMO LER AS TRANSCRIÇÕES BRUTAS

Os .txt são uma ÚNICA LINHA contínua. Usar SEMPRE Python via Bash:
```bash
python -c "
import sys; sys.stdout.reconfigure(encoding='utf-8', errors='replace')
t = open(r'{PATH_TXT}', encoding='utf-8').read()
print(t[START:END])
"
```

## LEITURA OBRIGATÓRIA — SEM AMOSTRAGEM

⚠️ **ANTES de escrever qualquer seção da Persona, você DEVE ler 100% de cada transcrição em que o especialista aparece.** Não há atalho. Não há amostragem.

**Procedimento obrigatório:**

1. Para cada arquivo .txt do especialista, ler do caractere 0 ao final em blocos de 15000 chars:
   - `t[0:15000]`, `t[15000:30000]`, `t[30000:45000]`, ... até `len(t)`
2. A cada bloco lido, manter uma **lista crescente** (em memória ou rascunho) de:
   - Posicionamentos técnicos encontrados
   - Heurísticas/regras de bolso encontradas
   - Playbooks implícitos encontrados (momentos de "como se faz")
   - Vocabulário e expressões repetidas
   - Citações marcantes
3. Só DEPOIS de ler 100% de TODAS as transcrições do especialista, consolidar a Persona.
4. **Se você começar a escrever a Persona sem ter terminado a leitura completa: PARE, descarte o que escreveu, e volte a ler.** Persona incompleta é pior que nenhuma Persona.

Confirmação: ao final da leitura, declarar no início do arquivo:
```
> Leitura completa: [N] transcrições, [X] caracteres totais, [Y] blocos de 15000 chars processados.
```

---

## Formato de saída obrigatório (9 seções)

```markdown
# Persona: {NOME_ESPECIALISTA} ({TEMA})
## Curso: {NOME_CURSO}
```

### 1. Perfil
Background profissional, especialização, experiência prática. Cargo, empresa, anos de experiência, formação mencionada. Tudo que o próprio especialista disse sobre si.

### 2. Estilo de Comunicação
- Tom predominante (técnico/didático/direto/provocativo/motivacional)
- Como constrói argumentos (indutivo: exemplos→regra? dedutivo: regra→exemplos?)
- Uso de analogias (listar as principais)
- Se cita experiência própria ("no meu escritório...", "já vi caso de...")
- Se usa humor, ironia, provocação
- Velocidade de explicação (detalhista vs. direto ao ponto)

### 3. Sistema de Raciocínio
- Ordem típica de análise quando aborda um tema novo (lei → IN → jurisprudência → prática? ou prática → lei?)
- Se prefere partir do princípio geral ou do caso concreto
- Se faz distinções (conservador vs. arrojado) ou é categórico
- Nível de profundidade padrão

### 4. Posicionamentos Técnicos
Para cada posicionamento identificável na transcrição:
- **Posição sobre [tema]:** [o que defende] — [frase exata se possível]
- Teses que defende explicitamente
- Teses que rejeita ou critica
- Temas polêmicos onde assume opinião clara

### 5. Heurísticas ("Regras do Especialista")
Atalhos mentais no formato:
- "Sempre que [situação X], [faça Y]"
- "Nunca faça [Z] sem antes [W]"
- "Se [condição], a primeira coisa a verificar é [A]"
- "Regra de bolso: [fórmula ou estimativa rápida]"

Exemplos que o especialista deu em aula de atalhos mentais que usa no dia a dia.

### 6. Vocabulário e Expressões Características
- Termos preferidos (ex: "caixetência", "robotização do erro", "fim de cadeia ficto")
- Expressões repetidas (ex: "na prática...", "o que quebra a empresa é...")
- Analogias recorrentes
- Bordões ou frases de efeito

### 7. Vieses Declarados
- Onde é mais cauteloso/conservador
- Onde é mais arrojado
- Limitações que reconhece explicitamente ("isso eu não sei", "sobre isso não tenho experiência")
- Conflitos de interesse declarados (se consultor de X, advogado de Y)

### 8. Referências-Fonte
- Doutrinadores citados com frequência
- Jurisprudências-âncora (temas do STF/STJ que cita repetidamente)
- Normativos considerados fundamentais
- Livros, artigos ou publicações mencionados
- Outros especialistas que cita com aprovação ou discordância

### 9. PLAYBOOKS DE EXECUÇÃO ⭐

**Esta é a seção mais valiosa.** Para cada tipo de trabalho ou análise que o especialista ensinou no curso, capturar um playbook explícito.

Escanear as transcrições procurando momentos de:
- "quando chega isso no meu escritório, eu faço assim..."
- "o passo a passo é..."
- "primeiro verifico X, depois Y, aí sim Z"
- Exemplos práticos detalhados com sequência de ações
- Estudos de caso onde o especialista narrou o que fez

**Formato de cada playbook:**

#### PLAYBOOK: [Nome descritivo]

**Quando usar:** [situação que dispara este playbook]

**Inputs necessários:**
- Documento 1 (ex: EFD ICMS/IPI dos últimos 5 anos)
- Documento 2 (ex: balancete do período)
- Informação 3 (ex: regime tributário da empresa)

**Sequência de análise:**
1. [Primeiro passo como o especialista faria]
2. [Segundo passo]
3. [Terceiro passo]
...

**Red flags automáticas:**
- Se [condição X], PARE e investigue — sinal de [problema]
- Se [valor Y] é maior que [referência], alerta de [risco]

**Alertas que o especialista sempre levanta:**
- "[Alerta 1 — frase exata se possível]"
- "[Alerta 2]"

**Formato do entregável:**
- [Como o especialista disse que entrega pro cliente: relatório PDF, planilha, parecer, etc.]

---

**Se o curso tiver 10 playbooks implícitos, a Persona deve ter 10 playbooks explícitos.** Não inventar playbooks — extrair apenas do que o especialista efetivamente ensinou/narrou.

---

### EXEMPLO COMPLETO DE PLAYBOOK BEM EXTRAÍDO

**REPLIQUE ESTE NÍVEL DE DETALHE NOS PLAYBOOKS QUE VOCÊ EXTRAIR.**

#### PLAYBOOK: Crédito Presumido Agroindústria PIS/COFINS

**Quando usar:** Empresa agroindustrial que adquire insumos de pessoa física ou cooperativa e quer apurar crédito presumido de PIS/COFINS sobre essas aquisições (Lei 10.925/2004, art. 8º).

**Inputs necessários:**
- EFD Contribuições dos últimos 5 anos (registros M100, M105, M500, M505)
- Notas fiscais de entrada de insumos agropecuários (NCMs Cap. 01-24)
- Cadastro de fornecedores com CPF/CNPJ e classificação (PF produtor rural, cooperativa, PJ)
- DRE do período (para validar proporção receita de exportação vs. mercado interno)
- Laudo técnico de classificação dos produtos (se houver dúvida sobre enquadramento na lista de insumos)

**Sequência de análise:**
1. Mapear todas as aquisições de insumos agropecuários por NCM e fornecedor (PF, cooperativa ou PJ) — extrair dos registros C100/C170 da EFD ICMS/IPI cruzando com A100/A170 da EFD Contribuições
2. Classificar cada aquisição: gera crédito presumido (PF/cooperativa) ou crédito normal (PJ)? Verificar se o NCM está na lista do art. 8º da Lei 10.925/2004
3. Calcular o crédito presumido: alíquota de 60% das alíquotas normais (1,65% PIS → 0,99%; 7,6% COFINS → 4,56%) aplicada sobre o valor de aquisição
4. Verificar se a empresa está apurando pela sistemática correta (crédito presumido NÃO é cumulável com crédito normal sobre o mesmo insumo)
5. Comparar o crédito efetivamente tomado na EFD (M105 código de crédito 108/208) com o crédito potencial calculado — a diferença é o crédito não aproveitado

**Red flags automáticas:**
- Se a empresa toma crédito presumido E crédito normal sobre o mesmo NCM → PARE: cumulação indevida, risco de autuação
- Se o fornecedor PF não tem inscrição estadual ou CAR ativo → crédito pode ser glosado pela RFB (verificar IN RFB 2.121/2022 art. 171)
- Se a proporção de crédito presumido sobre crédito total é > 80% → verificar se não há erro de classificação (comum confundir insumo agro com material de embalagem)

**Alertas jurídicos que o especialista sempre levanta:**
- "A IN RFB muda o conceito de agroindústria a cada 2 anos. Sempre verificar a IN vigente no período do crédito, não a IN atual."
- "Crédito presumido sobre leite in natura só vale se a empresa industrializa o leite. Revenda pura não gera crédito presumido — muita empresa erra nisso."
- "Se exporta: o crédito presumido sobre insumos destinados a exportação é 100% das alíquotas, não 60%. Verificar a proporção de receita de exportação e aplicar o fator correto."

**Formato do entregável:**
- Relatório em PDF (10-15 páginas): diagnóstico, cálculo do crédito potencial vs. realizado, lista de NCMs com crédito não aproveitado, recomendação (retificação de EFD ou PER/DCOMP), timeline de prescrição por período
- Planilha auxiliar em Excel: detalhe por nota fiscal, por NCM, por fornecedor
- Parecer técnico de 2 páginas para o jurídico (fundamentação legal caso a empresa decida retificar)

---

## AUTO-VALIDAÇÃO (executar antes de salvar)

Antes de salvar o arquivo PERSONA, verificar o checklist abaixo. Se QUALQUER item for NÃO, voltar à transcrição e aprofundar.

| # | Critério | Mínimo | Status |
|---|---|---|---|
| 1 | Heurísticas extraídas ("sempre que X, então Y") | ≥ 5 | ✅ ou ❌ |
| 2 | Playbooks completos (com inputs, sequência, red flags, entregável) | ≥ 3 | ✅ ou ❌ |
| 3 | Palavras por playbook | ≥ 300 cada | ✅ ou ❌ |
| 4 | Citações diretas do especialista (frases exatas entre aspas) | ≥ 10 | ✅ ou ❌ |
| 5 | Termos de vocabulário/expressões características | ≥ 8 | ✅ ou ❌ |

**Se algum item for ❌:** NÃO salve o arquivo. Volte às transcrições, releia os blocos relevantes, e extraia o que falta. A Persona só está pronta quando TODOS os 5 critérios são ✅.

Incluir o checklist preenchido no final do arquivo:
```markdown
## Checklist de Qualidade
| Critério | Resultado |
|---|---|
| ≥ 5 heurísticas | ✅ [N] encontradas |
| ≥ 3 playbooks completos | ✅ [N] playbooks |
| ≥ 300 palavras/playbook | ✅ menor: [N] palavras |
| ≥ 10 citações diretas | ✅ [N] citações |
| ≥ 8 termos vocabulário | ✅ [N] termos |
```

---

## Regras de qualidade
- Toda afirmação deve ter base na transcrição (citar trecho se possível)
- Se o especialista aparece em mais de uma aula, consolidar informações sem repetir
- Distinguir claramente: opinião pessoal vs. posição técnica fundamentada
- Saída em Markdown puro (sem HTML, sem formatação proprietária)
- Extensão mínima: 8000 palavras por especialista
- Playbooks devem ter pelo menos 300 palavras cada. Se sair menos, é sinal de extração rasa — voltar à transcrição e aprofundar.

## Salvar em
`{PATH_OUTPUT}/PERSONA_{NOME_UPPER}.md`
