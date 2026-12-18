# Modelo do plano do diagnóstico

O ticket 06 escreve `.scratch/diagnostico/plano.md` pela [to-spec](mattpocock/engineering/to-spec/REFERENCIA.md), sem
entrevista: só síntese do que os tickets 02 a 05 já gravaram. Cada seção do Matt tem o seu equivalente:

| Seção do Matt | Seção do plano | O que vai |
|---|---|---|
| Problem Statement | `## Problema` | a empresa nos termos do `GLOSSARY.md`: o que faz, como ganha dinheiro, regime, período analisado, fontes disponíveis e ausentes |
| Solution | `## Solução` | as frentes que existem para esta empresa pelos portões e o alcance da rodada |
| User Stories | `## Hipóteses` | lista longa e numerada, uma hipótese por linha, no formato abaixo |
| Implementation Decisions | `## Decisões` | regime por trimestre, forma de tributação, corte de 5 anos, decisões do Diego: cita as ADRs, não as repete |
| Testing Decisions | `## Pontos de prova` | o aceite de cada ticket e a validação prévia do fechamento; nada além disso |
| Out of Scope | `## Fora de escopo` | cada consulta, família, indício ou tese que não se aplica, com fato e fundamento; ação externa (transmitir, retificar, protocolar); pesquisa processual |

## Hipóteses

Formato, uma por linha, numeradas em ordem:

```
H7. A empresa pode recuperar PIS/COFINS sobre o ISS incluído na base de 01/2022 a 12/2025, porque emite NFS-e com ISS
    destacado (A100 de saída) — consultas 011, 082; família TESE_ISS_BASE; indício ISS-2024-01.
```

- A hipótese afirma o direito, o período e o fato que a sugere, e cita os itens do universo que ela cobre.
- Toda consulta que o analista precisa declarar, todo indício de rotina, toda família e toda tese obrigatória
  (`tickets.py universo`) aparece numa hipótese ou em "Fora de escopo". O aceite do 06 confere item por item.
- Hipótese de risco também entra ("H12. A empresa pode estar exposta a ... porque ...").
- O plano é a lista do que se investiga, não a conclusão: hipótese sem chance aparente continua hipótese até um ticket
  a responder com prova.

## Fora de escopo

Item fora de escopo precisa de destino gravado na saída do 06, para o motor e para o aceite do 07:
- consulta: `consultas_inventario.<código>` com estado `inaplicavel` e motivo (a cobertura do motor só lê esse campo);
- família: `familias.<ID>.estado = inaplicavel` com motivo (e `elegibilidade_juridica` quando o motivo é jurídico);
- indício: `indicios_descartados.<id>` com motivo e contraprova;
- tese obrigatória: `checklist.json`, `pontos.<id>` com estado `inaplicavel`, fato e fundamento.
