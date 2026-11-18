---
name: auditar-licencas-projeto
description: "Audita o risco jurídico de bibliotecas de terceiros. Verifica compatibilidade de licenças open-source (GPL, MIT, Apache) com o modelo de negócio do projeto sob a ótica do direito digital. ACIONAR sempre que o usuário disser: auditar licenças, verificar dependências, checar open-source, risco jurídico, gpl, compliance de licença."
---

# Auditar Licenças do Projeto

Levante a licença das dependências pedidas, classifique o risco de cada uma frente ao modelo de negócio do projeto e proponha alternativa para as perigosas. O resultado é apoio à decisão, não parecer jurídico.

## Regras

1. **O escopo é o que foi pedido.** Uma dependência nova, um manifesto ou um PR: audite só isso. O inventário completo, com transitivas, é para o pedido de auditoria do projeto.
2. **O modelo de negócio decide o risco.** SaaS hospedado, software distribuído ao cliente, biblioteca pública ou uso interno. Procure a resposta no README, no arquivo de regras do projeto (`CLAUDE.md`, `AGENTS.md` ou `GEMINI.md`) e no `LICENSE`. Se não estiver escrito, pergunte uma vez; sem resposta, classifique para os dois cenários (SaaS e distribuído).
3. **Dependência transitiva conta.** Em auditoria completa, a fonte é o lockfile, não só o manifesto de topo: é onde uma GPL costuma se esconder.
4. **Sem licença não é uso livre.** Pacote sem licença declarada tem todos os direitos reservados.
5. **O inventário roda uma vez.** Uma execução da ferramenta de licenças por auditoria; trabalhe sobre a saída dela. Não instale dependências nem ferramenta global só para auditar: sem a ferramenta, leia o lockfile e os metadados do registro.
6. **Linha com evidência.** Nome, versão e licença lidos de fonte real (manifesto, `LICENSE` ou `NOTICE` do pacote, registro). Licença não confirmada é "não identificada", nunca presumida.

## Classificação

| Faixa | Licenças | Obrigação | Quando dispara |
|---|---|---|---|
| Baixo (permissiva) | MIT, Apache-2.0, BSD, ISC | Atribuição e aviso; Apache-2.0 também concede patente | Sempre, sem abrir código |
| Moderado (copyleft fraco) | LGPL, MPL-2.0 | Abrir as modificações feitas na própria biblioteca | Na distribuição |
| Alto (copyleft forte) | GPL-2.0, GPL-3.0 | Abrir todo o código derivado | Na distribuição do software |
| Crítico para SaaS (copyleft de rede) | AGPL-3.0 | Abrir o código derivado | Já no uso pela rede, sem distribuir |
| Próprio (restritiva ou não-OSI) | Licenças de IA (OpenRAIL, Llama), "non-commercial", "research-only", SSPL, BUSL, sem licença | Cláusulas de uso aceitável ou vedação comercial | Depende do texto; leia a licença |

Modelos e dados de IA entram no inventário: pesos baixados, datasets embarcados, `model card`, `LICENSE` e `NOTICE` do modelo. Não trate peso de modelo como código MIT. Restrição de uso comercial e responsabilidade civil têm leitura própria no direito brasileiro: aponte o risco e indique validação por advogado.

## Inventário

Em auditoria completa, use a ferramenta da stack, uma vez:

| Stack | Comando | Fonte de transitivas |
|---|---|---|
| Node | `npx license-checker --production --summary` (ou `--csv`) | `package-lock.json`, `yarn.lock`, `pnpm-lock.yaml` |
| Python | `pip-licenses --format=markdown` | `poetry.lock`, `Pipfile.lock`, `requirements.txt` |
| Go | `go-licenses report ./...` | `go.sum` |
| Rust | `cargo license` | `Cargo.lock` |
| Java, PHP, Ruby | plugin de licenças do build, ou leitura do manifesto | `pom.xml`, `build.gradle`, `composer.lock`, `Gemfile.lock` |

Para uma dependência só, leia o campo de licença no registro ou o `LICENSE` do pacote; não rode o inventário.

## Fluxo

1. **Delimitar** o escopo e fechar o modelo de negócio.
2. **Inventariar** nome, versão e licença do que está no escopo.
3. **Classificar** pela tabela. Liste uma a uma só as dependências de risco moderado para cima; as permissivas entram como contagem por licença.
4. **Propor saída** para cada item de risco alto ou crítico: equivalente com licença permissiva, ou isolamento (processo separado, chamada por rede) que evite o vínculo. Diga o custo de trocar frente ao de manter.
5. **Entregar** o mapa de risco. Auditoria completa: grave `LICENSE_AUDIT.md` na raiz do projeto e resuma no chat. Escopo menor: responda no chat.

## Mapa de risco

```markdown
# Mapa de Risco de Licenças

## Resumo
[Escopo, modelo de negócio considerado, risco geral e número de dependências por faixa]

## Risco crítico e alto
| Dependência | Versão | Licença | Por que é perigosa | Alternativa |
|---|---|---|---|---|

## Risco moderado
| Dependência | Versão | Licença | Obrigação | Ação |
|---|---|---|---|---|

## Licenças de IA e não-OSI
| Modelo, dataset ou biblioteca | Licença | Restrição comercial | Observação |
|---|---|---|---|

## Baixo risco
[Contagem por licença. Ex.: MIT 212, Apache-2.0 40, ISC 18]

## Plano de mitigação
1. [Substituir ou isolar a dependência de maior risco]
2. [Cumprir atribuição: NOTICE e avisos de licença]
3. [Checagem de licenças no CI, se o usuário quiser]
```

Faixa sem item recebe "Nenhuma dependência nesta faixa". Sinalize os casos que pedem validação de advogado especializado.

## Não faça

- Auditar só o manifesto de topo em auditoria completa.
- Dizer que uma AGPL ou GPL é segura sem saber se o projeto é SaaS ou distribuído.
- Trocar, remover ou atualizar dependência sem pedido; a skill propõe.
- Configurar ferramenta de auditoria no CI por conta própria; sugira, e quem configura é a `configurar-ci-cd-projeto`.
- Imprimir token de registro privado ou de API de auditoria.
- Apresentar a classificação como parecer jurídico.
