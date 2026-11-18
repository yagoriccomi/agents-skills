# Revisão independente ("auditor da Receita") — só quando o Diego pedir

Não é etapa padrão: só nos clientes que ele indicar (os de mais operação). Um revisor refaz o trabalho só com os SPEDs e os dados do e-CAC e devolve parecer + divergências; as divergências refinam as regras. Piloto em 31/10/2026; segundo uso em 03/11/2026.

## Como rodar

1. **Briefing** (`BRIEFING.md` em `2. Diagnóstico\_Análise das consultas\Auditoria SPED - <data>\`): papel (auditor-fiscal cético, evidência do SPED em cada conclusão); **fontes permitidas** (EFD-Contribuições, EFD ICMS/IPI, ECD, ECF do ReceitaBX; JSON/CSV do e-CAC: DARFs, DCTF, PER/DCOMP, parcelamentos, Situação Fiscal) e **proibidas** (planilhas de consulta do MA, pickles de análise); perfil da empresa; a planilha de pontos (copie para `PONTOS_DA_PLANILHA.txt`); somente leitura; saída por frente; regras do projeto (5 anos, sem SELIC, risco positivo, imaterial ≤ R$ 3.000, nunca falso positivo); formato do entregável.
2. **Frentes em paralelo** (um agente por frente, saída em `<frente>\ACHADOS.md` + CSVs + scripts): créditos PIS/COFINS; débitos e teses PIS/COFINS; IRPJ/CSLL × ECF/ECD (refazer a apuração sem assumir que a ECF está certa); integridade e monetização (retenção previdenciária, PER/DCOMP, parcelamentos, SIEF, efeito líquido).
3. **Entregável por ponto**: `[ID] Tipo (CONFIRMA | CONTESTA valor | CONTESTA mérito | CRÉDITO INDEVIDO NOVO | OPORTUNIDADE NOVA | GARGALO/PENDÊNCIA) · ponto da planilha · valor · grau (Firme/Condicionado/Hipótese) · evidência (registro, campos, competências) · fundamento · recomendação`, com resumo de 10 linhas e tabela ponto × valor da consultoria × valor revisado × posição.
4. **Consolidar** em `PARECER.md` (conclusões, tabela ponto a ponto, achados novos, sobreposições entre pontos, o que depende do Diego, limites da pesquisa).
5. **Validar um item por vez com o Diego** e registrar cada decisão em `DECISOES.md`. **Nada é gravado na planilha nem no e-mail até o último item validado**; depois grava-se em lote (`scripts/gravar_pool_local.ps1`) e só então se atualiza o e-mail.

## Cuidados

- Conferir pessoalmente o fato que muda o raciocínio (ex.: regime pelo 0110) antes de levá-lo ao Diego.
- A mesma verba aparece em mais de uma frente (F100, própria base): conte uma vez e registre a sobreposição.
- Pesquisa jurídica só em fonte secundária deve ser declarada como limite; não afirme prazo ou alíquota que não confirmou.
- Não coloque no Git nada do cliente: o briefing, os pareceres e as imagens ficam na pasta do cliente.
