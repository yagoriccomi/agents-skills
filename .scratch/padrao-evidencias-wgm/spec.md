# Spec: abas de evidência no padrão WGM

**Status:** ready-for-agent

Decisões: `answers/2026_12_09 padrao-evidencias-wgm 001.md` e `002.md`.
Pasta de trabalho: o pacote `diagnostico-v2-2.3.22-0f60915875a0-Windows/2.3.22-0f60915875a0/diagnostico-v2`. A skill atual `diagnostico-v2` só é substituída depois da validação.
Modelo: a planilha do WGM feita à mão pelo contador (`P:\4. Compensando - pool\COMERCIAL WGM INDUSTRIA DE RACAO ANIMAL LTDA - 204\...16_02_2026.xlsx`). Para leitura, copiar para local, porque ler em `P:` estoura o tempo.

## Problem Statement

As planilhas finais de evidências geradas pela skill (MILHOGOLD 449, MUSTANG 410, MADEIREIRA 451) saem fora do padrão obrigatório, que é a planilha do WGM. Os nomes das abas variam, há células mescladas, blocos de texto misturados com os números, e achados sem tabela dinâmica viram uma cópia crua da base. O contador precisa corrigir cada entrega à mão. Hoje nada avisa quando uma aba foge do padrão.

## Solution

Toda aba de evidência sai num de dois layouts fixos, iguais ao WGM. Achado com tabela dinâmica usa o mini resumo (dinâmica resumida e cálculo abaixo) à esquerda e a dinâmica de detalhe à direita. Achado sem dinâmica usa uma tabela mensal em colunas, como `01. Saldo Credor`. As abas se chamam `NN. Tema` para oportunidade e `RNN. Tema` para risco, numeradas sem salto. Nenhuma célula é mesclada. Os textos de Fonte, Cálculo e Verificação vão para a aba `Notas das evidências`. Um conferidor roda ao fim da montagem. Ele dá o placar `PADRÃO WGM: x de y`, pinta de laranja cada aba fora do padrão e a lista na aba `Fora do padrão`, sem travar a entrega.

## User Stories

1. Como contador, quero que as abas de evidência tenham o layout do WGM, para não reformatar cada entrega à mão.
2. Como contador, quero abas chamadas `01. Tema`, para achar a evidência pelo número da grade.
3. Como contador, quero riscos chamados `R01. Tema`, para separar risco de oportunidade pelo nome.
4. Como contador, quero numeração sem salto depois de retirar uma oportunidade que o cliente não tem, para a planilha não parecer incompleta.
5. Como contador, quero abas sem células mescladas, para filtrar e copiar sem erro.
6. Como contador, quero que achado com dinâmica mostre o mini resumo à esquerda e o detalhe à direita, como no WGM.
7. Como contador, quero que achado sem dinâmica (CIAP, saldo negativo, IRRF) mostre o valor mês a mês em colunas, como `01. Saldo Credor`.
8. Como contador, quero que, se a base não tiver o mês, o quadro mostre uma coluna única "Período" com o total, para a aba seguir no padrão.
9. Como contador, quero que o valor do quadro venha de fórmula sobre a base, para conferir clicando na célula.
10. Como contador, quero os textos de Fonte, Cálculo e Verificação numa aba de notas, para a aba de evidência ter só números.
11. Como contador, quero o placar `PADRÃO WGM: x de y` no relatório da montagem, para saber de cara se a entrega está no padrão.
12. Como contador, quero a aba fora do padrão em laranja e listada em `Fora do padrão`, para corrigir só ela.
13. Como contador, quero que uma aba fora do padrão não trave a entrega, para não perder o prazo por um detalhe.
14. Como responsável pela skill, quero as planilhas de MADEIREIRA 451, MUSTANG 410 e MILHOGOLD 449 refeitas ao lado das atuais, para comparar sem perder nada.
15. Como responsável pela skill, quero um teste que monte uma planilha de exemplo no Excel e passe só com N de N no conferidor, para pegar regressão no layout.
16. Como responsável pela skill, quero que o termo, o painel e o e-mail continuem lendo a mesma grade, para a mudança ficar restrita às abas de evidência.

## Implementation Decisions

- A grade do pool (`Oportunidades e Riscos`, com Catálogo) continua sendo a primeira aba. Só as abas de evidência mudam.
- **Conferidor do padrão:** um módulo próprio lê o xlsx pelo zip, sem abrir o Excel, e checa cada aba de evidência:
  - nome `NN.` / `RNN.` sem salto;
  - nenhuma célula mesclada;
  - dinâmica presente ou tabela mensal com competências no cabeçalho;
  - valor do achado em célula com fórmula, apontada pela grade.

  Abas de apoio ficam fora da checagem. Com a opção de marcar, ele abre o Excel, guarda backup, pinta a aba de laranja e escreve a aba `Fora do padrão`.
- **Nome das abas:** quem gera o nome é o layout automático (`01. Tema`, `R01. Tema`), renumerando depois de retirar oportunidades.
- **Notas:** a montagem move os blocos Fonte, Cálculo e Verificação para a aba `Notas das evidências`.
- **Quadro mensal:** a especificação da evidência documental, a mesma que hoje copia a base do achado e calcula o valor, também gera o quadro mensal à direita da base:
  - linha 6 com as competências, como fórmula de data;
  - linha 7 com o valor do mês, por `SUMPRODUCT` sobre as colunas da base, na mesma conta do motor.

  A coluna de competência é achada pelo nome (`periodo`, `competência`, `mês`, `dt_ini`, `data`) e aceita data, `MM/AAAA`, `AAAA-MM` e `AAAAMM`. A montagem formata o cabeçalho como `mmm-yy`, os valores como número e põe bordas.
- **Sem competência:** em vez de não gerar quadro, gera um quadro de coluna única "Período" com o período do achado (da apresentação) e o total.
- **Ligação na montagem:** o conferidor roda com a opção de marcar logo depois da conferência da evidência. Ele usa o mesmo Python, grava log próprio e registra o campo `padrao_wgm` no relatório.
- O quadro mostra o valor bruto do mês. O aproveitamento da memória fica fora do quadro, e o total do achado continua na célula de valor.

## Testing Decisions

- Um bom teste olha o comportamento externo: a planilha montada passa ou não no conferidor. Fórmula exata e posição de célula só importam onde o padrão as exige.
- **Seam principal:** montar uma planilha de exemplo pequena no Excel, pelo fluxo de montagem, e rodar o conferidor. O teste passa só com N de N.
- **Seam auxiliar, rápido e sem Excel:** a especificação da evidência documental, que devolve as fórmulas a gravar.
- Prior art: os testes em `evals/` (unittest com base xlsx temporária via openpyxl, por exemplo o de evidência com aproveitamento) e o fluxo sintético do Excel em `evals/`.
- Validação final: WGM continua 9 de 9. MADEIREIRA, MUSTANG e MILHOGOLD remontadas dão N de N ou têm as abas laranja explicadas.

## Out of Scope

- Mudar a grade, o termo, o painel ou o e-mail.
- Trocar a skill atual `diagnostico-v2` pela versão empacotada. Isso só acontece depois da validação, em outro passo.
- O pré-processamento do `Processar NCM - Cliente.bat`.
- Gravar a competência em toda base de achado no motor.

## Further Notes

- O conferidor já passa no WGM (9 de 9) e acusa as planilhas atuais: MILHOGOLD 0 de 40, MUSTANG 0 de 18.
- Antes do `/implement-spec`, commitar a pasta do pacote na main.
