---
name: montar-sumario-evidencias
description: Montar o Sumário e as evidências de Excel de uma versão concluída do diagnóstico, por solicitação explícita. Usa o modelo e a configuração de apresentação da pasta do cliente.
---

# Montar Sumário e evidências

Usar em conjunto com a skill irmã `diagnostico-tributario-consultas` no contrato de apresentação a partir de `d023926`. Receber a pasta exata da versão concluída e o JSON de layout. O modelo, o registro, os recortes e o layout permanecem na pasta do cliente.

```powershell
& "$env:LOCALAPPDATA\Python\pythoncore-3.14-64\python.exe" -I "<skill>\scripts\apresentar.py" "<pacote>" "<layout.json>"
```

O layout segue `references/fluxo-registro.md` da skill principal. Declarar uma linha e uma aba por ID aprovado. A chave `numero_exibido` da linha e a posição `colunas.numero` da tabela permitem exibir a numeração do cliente. Os nomes definidos `Linha_<id>` e `Achado_<id>` apontam para a linha do Sumário e a célula de resultado da evidência.

Copiar a aba da consulta, manter a dinâmica e apontá-la para a base interna recortada. Na configuração de evidência, `medidas` pode declarar `chave`, `campo`, `titulo` e `equivalentes` para medidas de soma. Usar equivalência somente após verificar a fórmula e a origem. A rotina conserva medidas existentes e acrescenta as necessárias. As fórmulas configuradas podem usar `{chave}` para referenciar a legenda efetiva da medida. O quadro explicativo, o enquadramento e o fundamento ficam no Sumário.

A saída fica em uma tentativa exclusiva em `apresentacoes/<versao>`, com o nome do destino indicado no layout. Conferir o log, os valores, as bases internas, o detalhamento e a navegação após reabrir. A aprovação visual cabe ao usuário.

Para um registro parcial legado com uma única linha aprovada e controles de origem disponíveis, acrescentar `--teste-parcial <id>`. Usar um modelo e nome de destino claramente identificados como teste. A apresentação fica em `apresentacoes_parciais/<pasta-do-registro>/<tentativa>`. Esse comando mantém o registro e sua situação de diagnóstico parcial.

## Modelo de importação do Pool Tributário

Esta regra vale exclusivamente para empresas do Pool. Confirme a grade Oportunidades e Riscos e o identificador do projeto na aba Identificação do arquivo oficial.

1. Trabalhe em uma cópia interna do arquivo oficial com o **mesmo nome completo e a mesma extensão**. Antes de atualizar o arquivo solicitado, guarde o modelo original em backup na pasta de análise.
2. Mantenha a ordem, os nomes e a visibilidade das abas originais, os cabeçalhos, a numeração, as dimensões, as fórmulas de Escopo e Base Legal e as validações. Preencha somente as colunas de entrada B, D, E, F, H, I e J da grade.
3. Registre na grade todas as frentes no escopo solicitado, preservando decisões comerciais vigentes. Informe estimativa, monitoramento e valor a apurar na Situação Identificada. Mantenha H em branco quando faltar valor defensável. Use o item exato do catálogo quando houver correspondência. Nos demais casos, use a descrição livre prevista nas Instruções do modelo e indique a necessidade de catalogação.
4. Acrescente ao final uma aba de evidência por linha, com a base, o cálculo e a fundamentação daquele ponto. Use a Situação Identificada para abrir essa aba e coloque em A1 da evidência o retorno à linha da grade. Restrinja as novas abas às evidências.
5. Execute o comando abaixo antes de concluir. Se uma montagem automática usar nome de Sumário, mudar a grade ou adicionar abas auxiliares, use suas provas já conferidas para preencher uma cópia do modelo oficial e valide essa cópia. O aceite de formato preserva os gates fiscais e comerciais aplicáveis.

```powershell
python -I -X utf8 sumario/scripts/conferir_modelo_pool.py "<modelo original ou backup>" "<planilha preenchida com o mesmo nome>"
```

### Rota histórica do montador

A documentação abaixo descreve parâmetros da montagem histórica. Para o arquivo solicitado no modelo Pool, prevalece o procedimento acima.

Use o arquivo original fornecido pelo Pool na chave `modelo`. O comando identifica a grade `Oportunidades e Riscos`, os dez cabeçalhos e o identificador interno do projeto na aba `Identificação`. Um modelo com identificação ou cabeçalho incompleto deve ser conferido antes da entrega.

Declare `linhas` na ordem de importação, com um ID por linha. Informe `item` exatamente como no Catálogo, `situacao`, `grau`, `esfera` (Administrativo ou Judicial) e `recomendacao`. O registro fornece a categoria e o valor. Em modelo já preenchido, esfera e recomendação podem ser reutilizadas se o item coincidir na mesma posição. Use nomes novos para as evidências. Se faltarem posições, solicite um modelo com capacidade suficiente.

A saída usa o nome e a extensão do modelo na pasta da tentativa. O preenchimento começa na primeira posição da grade. Os totais ficam na conferência externa. As abas originais permanecem nas posições fornecidas pelo Pool e as novas evidências são acrescentadas ao fim. O link na situação identificada conserva o texto do importador e o retorno conduz à linha do achado. Para este modelo, use exclusivamente a grade fornecida; a rotina de formatação das duas tabelas é própria dos demais modelos.

## Revisão visual do Sumário

Após preencher e dimensionar as tabelas, a montagem aplica o padrão visual a `TabOportunidades` e `TabRiscos` existentes. Para revisar somente o Sumário de um arquivo pronto, indicar uma cópia de destino com nome novo e a mesma extensão:

```powershell
pwsh -NoProfile -File "<skill>\scripts\formatar_sumario.ps1" -Entrada "<arquivo montado.xlsm>" -Saida "<revisão visual.xlsm>"
```
