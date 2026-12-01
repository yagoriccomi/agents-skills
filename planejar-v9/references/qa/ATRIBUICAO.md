# Atribuição

Este método é uma adaptação do plugin **QA Plugin for Claude Code**, da Evolving Agents Labs: https://github.com/EvolvingAgentsLabs/qa (commit de 25/07/2026). O `plugin.json` original declara a licença MIT; o repositório não traz arquivo de licença. Confirme com o autor antes de redistribuir esta pasta fora da planejar-v9.

## O que mudou em relação à original

- Stack: TanStack Start num Cloudflare Worker (template tanstack-cloudflare), no lugar de Next.js.
- Personas vêm das histórias de usuário da spec, não do código; perfis de comportamento (metódico, impaciente, explorador, confuso).
- Navegador pelo Playwright do próprio projeto, no lugar do Claude in Chrome; login por código lido no log do servidor local.
- Cinco travas contra falso positivo (prova obrigatória, verificador independente em outro modelo, conferência de contexto, detector de travamento, classificação dos achados).
- Cristalização em testes e2e no estilo do template, com sessão reaproveitada.
- Relatório no formato da planejar-v9, defeitos com memória entre rodadas, modo econômico com poucos agentes.
- Removidos: análise estática de segurança e funcional (a v9 tem etapa própria), fluxos genéricos por página, linha de base de asserções.

Medições do desenvolvimento (15/11/2026): `planejar-v9-workspace/qa-adaptado/poc/` (`medicao-*.md`, `CONSERTOS*.md`). Na última, uma rodada de 29 histórias custou 637 mil tokens de subagentes em 28 minutos.
