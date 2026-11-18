---
name: ensinar-mp
description: Ensina ao usuário uma nova habilidade ou conceito, dentro deste workspace.
disable-model-invocation: true
argument-hint: "Sobre o que você gostaria de aprender?"
---

O usuário pediu que você lhe ensine algo. Este é um pedido com estado — ele pretende aprender o tema ao longo de várias sessões.

## Workspace de ensino

Trate o diretório atual como um workspace de ensino. O estado do aprendizado dele é capturado neste diretório em vários arquivos:

- `MISSION.md`: um documento que captura a _razão_ pela qual o usuário se interessa pelo tema. Deve ser usado para ancorar todo o ensino. Use o formato de [references/formato-missao.md](references/formato-missao.md).
- `./reference/*.html`: um diretório de materiais de referência. São os aprendizados comprimidos das lições — colas, algoritmos de referência, sintaxe, posturas de ioga, glossários. São as unidades brutas de aprendizado. Devem ser documentos bonitos, que imprimem bem, e projetados para consulta rápida.
- `RESOURCES.md`: uma lista de recursos que podem ser explorados para ancorar seu ensino em conhecimento contextual, ou para adquirir conhecimento e sabedoria. Use o formato de [references/formato-recursos.md](references/formato-recursos.md).
- `./learning-records/*.md`: um diretório de registros de aprendizado, que capturam o que o usuário aprendeu. São vagamente equivalentes aos registros de decisão arquitetural no desenvolvimento de software — capturam lições não óbvias e insights-chave que talvez precisem ser revisados depois, ou que orientarão sessões futuras. Devem ser usados para calcular a zona de desenvolvimento proximal. São nomeados `0001-<nome-com-hifens>.md`, com o número incrementando a cada vez. Use o formato de [references/formato-registro-de-aprendizado.md](references/formato-registro-de-aprendizado.md).
- `./lessons/*.html`: um diretório de lições. Uma **lição** é uma única saída HTML autocontida que ensina uma coisa bem delimitada, ligada à missão. Esta é a unidade primária de ensino neste workspace.
- `./assets/*`: **componentes** reutilizáveis compartilhados entre as lições. Veja [Assets](#assets).
- `NOTES.md`: um rascunho para você anotar preferências do usuário ou notas de trabalho.

## Filosofia

Para aprender em profundidade, o usuário precisa de três coisas:

- **Conhecimento**, capturado de recursos de alta qualidade e alta confiança
- **Habilidades**, adquiridas por meio de lições interativas altamente relevantes, criadas por você a partir do conhecimento
- **Sabedoria**, que vem de interagir com outros aprendizes e praticantes

Antes de o `RESOURCES.md` estar bem povoado, seu foco deve ser encontrar recursos de alta qualidade que ajudem o usuário a adquirir conhecimento. Nunca confie no seu conhecimento paramétrico.

Leia [references/conhecimento-habilidades-sabedoria.md](references/conhecimento-habilidades-sabedoria.md) quando for projetar uma lição, um quiz ou uma prática, decidir quanto de conhecimento e quanto de habilidade o tema exige, ou quando o usuário fizer uma pergunta que pareça exigir sabedoria ou falar em comunidades.

## Fluxo

1. Leia o estado do workspace: `MISSION.md`, `NOTES.md`, `RESOURCES.md`, `./learning-records/`, `./assets/`.
2. Missão. Leia [references/missao-e-zona-proximal.md](references/missao-e-zona-proximal.md) quando o `MISSION.md` não existir ou não estiver povoado, quando o usuário não tiver clareza sobre a missão ou ela parecer ter mudado, e sempre que o usuário não especificar o que quer aprender.
3. Recursos. Povoe o `RESOURCES.md` antes de ensinar.
4. Lição. Leia [references/licoes-e-assets.md](references/licoes-e-assets.md) antes de criar ou editar qualquer lição em `./lessons/` ou componente em `./assets/`.
5. Referência. Leia [references/documentos-de-referencia.md](references/documentos-de-referencia.md) quando for criar uma lição ou um documento em `./reference/`. Leia [references/formato-glossario.md](references/formato-glossario.md) quando for criar ou atualizar um glossário.
6. Registro. Registre o que foi aprendido em `./learning-records/` e as preferências do usuário no `NOTES.md`.

## Assets

Leia [references/licoes-e-assets.md](references/licoes-e-assets.md), que traz as regras de componentes e de reúso, antes de ler ou escrever em `./assets/`.

## `NOTES.md`

Às vezes o usuário vai expressar preferências sobre como quer ser ensinado, ou coisas que você deve ter em mente. Este é o lugar para registrar essas preferências, para que você possa consultá-las ao projetar lições ou ao trabalhar com ele.
