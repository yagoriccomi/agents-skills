---
name: diagnostico-tributario-consultas-fiscal
description: >-
  Diagnóstico tributário de empresas a partir das consultas processadas do Sistema MA,
  SPEDs e documentos do e-CAC: inventário, análise, proposta, registro de achados,
  evidências e Sumário, pendências e fechamento. Use para uma empresa ou Projeto NNN
  do pool, inclusive ao analisar consultas, gravar o lote aprovado ou consolidar
  decisões. Não use para classificar NCM/CST isoladamente, produzir parecer avulso,
  preencher planilha a partir de um Sumário pronto, ou alterar código da Central.
---

# Diagnóstico tributário pelas consultas do MA

Um pedido de diagnóstico termina com o pacote versionado de oportunidades, riscos, pendências e cobertura e um resumo textual. A montagem do Sumário e das evidências depende de um pedido explícito para uma versão salva. Diego decide quais achados aprovar para implementação.

Leia `references/regras-completas.md` quando for aplicar uma regra de PIS/COFINS, IPI, IRPJ/CSLL ou ICMS (é o documento de regras do projeto; só o Diego muda o que está lá). Leia `references/armadilhas.md` antes de calcular qualquer valor, `references/revisao-independente.md` se o Diego pedir a revisão "auditor da Receita" de um cliente, e `references/casos.md` para ver como casos anteriores terminaram.

## Princípios que não mudam

- **Cobertura total é o padrão (Diego, 15/11/2026).** Ao acionar a skill, todas as frentes e todos os cenários de oportunidade e risco são analisados: nada de "se autorizar" para a Central. **A Central (098, 100, 101) está autorizada permanentemente**: rode `central_analises.py` no passo 2 sempre que algum desses papéis faltar na pasta, sem perguntar. Cenário que não se aplica entra em "fechou sem achado" com a razão.
- **ISS na base do PIS/COFINS é verificação obrigatória em toda rodada (Diego, 15/11/2026).** Empresa com receita de serviço, NFS-e ou ISS sobre faturamento passa por `python scripts/iss_base.py "<pasta>"` (por competência, pelas notas A100/A170, com `VL_ISS`; DRE 082 só confere). O resultado rastreável por período (APURADO, SEM_EFEITO_JUSTIFICADO, INAPLICAVEL_FUNDAMENTADO ou PENDENTE com o dado faltante) fica em `iss_avaliacao.json`. Sem ele, `diagnosticar.py`, `apresentar.py` e `conferir_evidencia.ps1` reprovam (`validar_iss.py`) antes de qualquer "0 falha(s)", inclusive na retomada de diagnóstico antigo. Pendência pode seguir no Sumário preliminar, fora do total confirmado. Teste: `python -I scripts/_selftest_iss.py`.
- **Atividade primeiro.** Antes de ler consulta, registre o contexto da atividade (`references/atividade.md`): CNAE, tomadores, modelo da receita e cenários setoriais (alíquota zero, crédito presumido etc.). Os cenários aplicados e os não aplicados vão para o Sumário e o e-mail.

- **Nunca falso positivo no total confirmado.** Só achado aprovado tecnicamente entra no total confirmado e no Termo. Um valor errado ali destrói a confiança em todos os outros.
- **Indício concreto vai ao Sumário e ao e-mail, mesmo sem XML (Diego, 16/11/2026; todas as empresas e frentes).** Registre com `apresentacao` (`references/fluxo-registro.md`):
  - **estimada** ("Oportunidade estimada — pendente de validação"): indício rastreável e base suficiente; valor ou faixa com origem, premissa, competência, memória de cálculo e o que falta confirmar.
  - **a_apurar** ("Oportunidade identificada — valor a apurar"): indício concreto sem estimativa defensável; informe o dado que destrava o cálculo. Valor desconhecido nunca vira R$ 0,00.
  - A inclusão é automática (`decisao="pendente"`); a aprovação técnica promove a confirmado. Frentes que podem ser o mesmo crédito (fretes × DRE, IRRF × saldo negativo) levam `sobreposicao` e ficam fora de qualquer subtotal conjunto até a conciliação.
- **Consulta que retorna zero: investigar a causa antes de descartar.** Se o zero vem de campo vazio (ICMS sem XML, fator ausente), procure no acervo: SPED, registros de entrada, razão/ECD (I250, I155), controle do ativo, consultas auxiliares e papéis de trabalho. Descarte só com fundamento documentado em "fechou sem achado".
- **Propor as linhas ao Diego antes de gravar.** A conclusão é humana; apresente tabela com número, tema, valor, grau e a dúvida que ainda existe.
- **Consulta do MA que não veio, ou veio bruta (aba única "Planilha", sem as abas de análise), não é problema seu**: peça ao Diego para gerar/processar e espere. Um cruzamento próprio no lugar muda a regra e já errou (num posto, o valor caiu ~40% quando veio a consulta certa).
- **Corte de 5 anos pela competência** na data da análise (em 02/11/2026, 10/2021 sai). Vale para oportunidade e para risco.
- **Sem SELIC** nos valores. **Risco com valor positivo.** **Achado de até R$ 3.000** (sem SELIC), ou cujo custo de retificação passa do ganho, é encerrado no Pendências como "imaterial", sem linha.
- **Não somar achados que se sobrepõem** e conferir o pagamento real (DARF/DCTF), não só a declaração.
- **Sempre confrontar os ajustes do bloco M antes de propor** (`python scripts/ajustes_bloco_m.py "<pasta do cliente>"`: M110/M510 e M220/M620 da última transmissão de cada mês). Oportunidade ou risco que a empresa já considerou no ajuste não vira linha. Risco já ajustado diretamente no registro M sai sem reconciliar item a item com a base (Diego, 08/11/2026: redução linear levada como risco com M220/M620 código 11 já escriturados).
- **Na dúvida jurídica, pesquisar** (skill `search`; o Exa está sem cota, use WebSearch/Perplexity) e citar a fonte na evidência.
- **Dado de cliente nunca vai para o Git.** Tudo que a análise produz fica na pasta do cliente (`2. Diagnóstico\_Análise das consultas`).
- **A planilha vai ao cliente: prova e dimensiona, não ensina a executar.** A coluna Recomendação e as abas não trazem roteiro (cancelar a DCOMP X, retificar Y, prazos operacionais): o cliente aprova primeiro, o Diego executa depois. A aba de evidência traz só a dinâmica da consulta, sobre base oculta dentro do próprio arquivo, com link de volta ao Sumário; sem dinâmica na origem, quadro ilustrativo com o recorte oficial (`references/planilha.md`). Explicação e fundamento ficam só no Sumário.
- **Grau de risco da oportunidade = risco da operação e do fundamento.** Direito legal não exercido (retenção não deduzida, crédito não tomado, CIAP não escriturado de bem usado na atividade) é Baixo, mesmo quando falta documento; interpretação administrativa controversa é Médio; tese judicial ou bem possivelmente alheio é Alto. A documentação faltante vai em `apresentacao.documentos`, separada do grau: não atribuir Médio a toda estimativa.

## Fluxo (siga na ordem; cada etapa tem um critério de saída)

1. **Inventário.** `python scripts/inventario.py "<pasta do cliente>"` lista SPEDs (períodos, subpastas, nomes fora do padrão), documentos do e-CAC, consultas presentes/vazias/ausentes/brutas, regime (003), forma de tributação (071) e Situação Fiscal. Confira também a Central (`%LOCALAPPDATA%\CeCAC\clientes\<CNPJ> - <Nome>`, **sem ponto final no nome**) e o cadastro (`GET /api/empresas`). Entregue ao Diego o inventário e o fluxo adaptado ao perfil da empresa (veja `references/fluxo.md`). Se a pasta não tem o layout padrão (sem `ReceitaBX`, sem E-CAC, sem consultas), não invente: inventarie o que existe, indique o perfil só como indício a confirmar, liste as consultas e documentos que o Diego precisa gerar e pare antes da Central.
1b. **Contexto da atividade.** Leia o bloco "Atividade e tomadores" do inventário, complete `references/atividade.md` (passo 0) e grave `_Análise das consultas\contexto.md`. Sem isso, não siga.
2. **Central (autorizada sempre, não pergunte).** `python scripts/central_analises.py "<pasta do cliente>" <CNPJ>` copia o E-CAC, ajusta o que a Central não lê e roda `dctf_dec_exportar`, 100, 101 e 098. Não coleta nada no e-CAC.
3. **Alinhar períodos e portões.** Interseção das duas EFD, corte de 5 anos, regime por mês (e conferir o 0110 pelo ECF/DCTF), forma de tributação, Situação Fiscal (certidão, parcelamentos, inscrições, processos). O regime decide quais frentes existem: cumulativo + Lucro Presumido não tem crédito, prejuízo, JCP, PAT nem subvenção.
4. **Teses de saída.** Tema 69 **só depois do teste do desconto** (`scripts/tema69_desconto.py`); tese da 024; ICMS-ST (sem XML é prévia: gere a relação de NF-e 1403/2403 a pedir ao cliente com `scripts/xml_compras_st.py`); 011.
5. **Fase não cumulativa** (se houver): estoque de abertura (`scripts/estoque_abertura.py`), energia (012/015), insumos (017/010), frete (015), imobilizado (014).
6. **IPI** (009, 073, 081), **IRPJ/CSLL** (098, ECF×DCTF×DARF por `scripts/ecf_dctf_darf.py`), **análises 100/101**, **ICMS** (`scripts/icms_entradas_previa.py` e a skill `levantamento-credito-icms-brasil`; confira o status do módulo da UF e cite as ressalvas).
7. **Propor o lote.** Tabela de linhas + o que ficou "a conferir" + o que depende do Diego (consultas, decisões). Separe as linhas firmes (têm item no Catálogo e cálculo fechado na consulta) das **estimadas** e **a apurar** (tese sem item no Catálogo, base consolidada sem XML, valor que depende de documento ainda não visto): estas são registradas com `apresentacao` e vão automaticamente ao quadro "pendentes de validação" do Sumário e ao e-mail, fora do total confirmado. O total confirmado nunca carrega um número que o Diego ainda não validou. CIAP: siga `references/ciap.md`. Registre também, em "fechou sem achado", cada verificação que deu zero (Tema 69 pelo desconto, regra 70, imateriais): é o que vai para o Pendências.
8. **Concluir o diagnóstico.** Por padrão, executar somente `scripts/diagnosticar.py` com os recortes documentados para todas as frentes aplicáveis. Registrar consultas verificadas sem achado, limitações de cobertura e pendências técnicas. O pacote versionado e seu resumo textual encerram o pedido de diagnóstico. A execução pode concluir com achados pendentes, sem autorização de implementação.
9. **Apresentação sob pedido explícito.** Executar `scripts/apresentar.py` para a versão escolhida e o layout do cliente. O layout lista só os confirmados; estimadas e a apurar entram sozinhas no quadro abaixo das tabelas (`montar.ps1`). Para o e-mail, `email-diagnostico-tributario-fiscal/scripts/estimadas_email.py <versão>` gera os parágrafos e os pedidos de documentos. O Sumário, as evidências e a conferência ficam na tentativa de apresentação. Falhas ou mudanças de layout permitem nova tentativa da mesma versão. Ver comandos e estados em `references/fluxo-registro.md` e padrão da planilha em `references/planilha.md`. Gerar e-mail de entrega quando solicitado.

Lições genéricas do fluxo ficam em `references/armadilhas.md`, sem dados do cliente. Atualize a memória pessoal somente quando o Diego pedir explicitamente.

## Como se comunicar

Responda em português, sem rodeios: primeiro o que foi feito ou o valor, depois o porquê. Mostre números com o cálculo à vista (valor × alíquota, período, fonte) para o Diego poder contestar; ele contesta com frequência e quase sempre tem razão quando vê a tela do MA — confirme no dado antes de defender o seu número. Quando errar, diga o erro, o impacto em todas as empresas afetadas e proponha a correção, sem esperar que ele descubra.
