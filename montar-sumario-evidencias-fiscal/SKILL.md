---
name: montar-sumario-evidencias-fiscal
description: Montar o Sumário e as evidências de Excel de uma versão concluída do diagnóstico, por solicitação explícita. Usa o modelo e a configuração de apresentação da pasta do cliente.
---

# Montar Sumário e evidências

Usar em conjunto com a skill irmã `diagnostico-tributario-consultas-fiscal` no contrato de apresentação a partir de `d023926`. Receber a pasta exata da versão concluída e o JSON de layout. O modelo, o registro, os recortes e o layout permanecem na pasta do cliente.

```powershell
& "$env:LOCALAPPDATA\Python\pythoncore-3.14-64\python.exe" -I "<skill>\scripts\apresentar.py" "<pacote>" "<layout.json>"
```

O layout segue `../diagnostico-tributario-consultas-fiscal/references/fluxo-registro.md` (skill principal). Declarar uma linha e uma aba por ID aprovado. A chave `numero_exibido` da linha e a posição `colunas.numero` da tabela permitem exibir a numeração do cliente. Os nomes definidos `Linha_<id>` e `Achado_<id>` apontam para a linha do Sumário e a célula de resultado da evidência.

Copiar a aba da consulta, manter a dinâmica e apontá-la para a base interna recortada. Na configuração de evidência, `medidas` pode declarar `chave`, `campo`, `titulo` e `equivalentes` para medidas de soma. Usar equivalência somente após verificar a fórmula e a origem. A rotina conserva medidas existentes e acrescenta as necessárias. As fórmulas configuradas podem usar `{chave}` para referenciar a legenda efetiva da medida. O quadro explicativo, o enquadramento e o fundamento ficam no Sumário.

A saída fica em uma tentativa exclusiva em `apresentacoes/<versao>`, com o nome do destino indicado no layout. Conferir o log, os valores, as bases internas, o detalhamento e a navegação após reabrir. A aprovação visual cabe ao usuário.

Para um registro parcial legado com uma única linha aprovada e controles de origem disponíveis, acrescentar `--teste-parcial <id>`. Usar um modelo e nome de destino claramente identificados como teste. A apresentação fica em `apresentacoes_parciais/<pasta-do-registro>/<tentativa>`. Esse comando mantém o registro e sua situação de diagnóstico parcial.

## Modelo de importação do Pool Tributário

Use o arquivo original fornecido pelo Pool na chave `modelo`. O comando identifica a grade `Oportunidades e Riscos`, os dez cabeçalhos e o identificador interno do projeto na aba `Identificação`. Um modelo com identificação ou cabeçalho incompleto deve ser conferido antes da entrega.

Declare `linhas` na ordem de importação, com um ID por linha. Informe `item` exatamente como no Catálogo, `situacao`, `grau`, `esfera` (Administrativo ou Judicial) e `recomendacao`. O registro fornece a categoria e o valor. Em modelo já preenchido, esfera e recomendação podem ser reutilizadas se o item coincidir na mesma posição. Use nomes novos para as evidências. Se faltarem posições, solicite um modelo com capacidade suficiente.

A saída usa o nome e a extensão do modelo na pasta da tentativa. O preenchimento começa na primeira posição da grade. Os totais ficam na conferência externa. As abas originais permanecem nas posições fornecidas pelo Pool e as novas evidências são acrescentadas ao fim. O link na situação identificada conserva o texto do importador e o retorno conduz à linha do achado. Para este modelo, use exclusivamente a grade fornecida; a rotina de formatação das duas tabelas é própria dos demais modelos.

## Revisão visual do Sumário

Após preencher e dimensionar as tabelas, a montagem aplica o padrão visual a `TabOportunidades` e `TabRiscos` existentes. Para revisar somente o Sumário de um arquivo pronto, indicar uma cópia de destino com nome novo e a mesma extensão:

```powershell
pwsh -NoProfile -File "<skill>\scripts\formatar_sumario.ps1" -Entrada "<arquivo montado.xlsm>" -Saida "<revisão visual.xlsm>"
```
