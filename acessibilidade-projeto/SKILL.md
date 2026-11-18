---
name: acessibilidade-projeto
description: "Audita e implementa Acessibilidade (A11y) em qualquer tipo de aplicação (Web, Mobile, Desktop). Garante suporte a leitores de tela, ordem de foco e diretrizes WCAG. ACIONAR sempre que o usuário disser: auditar acessibilidade, melhorar a11y, leitores de tela, voiceover, talkback, wcag, acessivel."
---

# Acessibilidade do Projeto

Faça as telas pedidas funcionarem para quem usa leitor de tela, teclado ou gesto, e para quem depende de contraste e de alvo de toque adequado. Referência: WCAG 2.1 nível AA.

## Regras

1. **Só as telas e componentes pedidos.** Auditoria do aplicativo inteiro só quando o pedido for esse. Componente compartilhado entra quando a tela pedida o usa. Problema visto em outra tela entra no relato, não no código.
2. **Leia antes de afirmar.** Todo achado tem `arquivo:linha` real.
3. **Elemento nativo antes de ARIA.** Troque `<div onClick>` por `<button>` ou `<a>`; ARIA só onde não existe elemento nativo que resolva.
4. **Propriedade certa para a plataforma.** Todo elemento interativo expõe nome, papel e estado à tecnologia assistiva da plataforma alvo.
5. **Corrija sem redesenhar.** Mantenha o visual e o estilo do projeto. Ajuste de cor por contraste usa o token de tema; se muda a identidade visual, pergunte antes.

## Critérios

Verifique estes pontos nas telas do escopo:

- **Contraste** (1.4.3, 1.4.11): 4,5:1 para texto normal, 3:1 para texto grande, ícone informativo e borda de controle. Nos temas claro e escuro, se houver.
- **Cor não é o único sinal** (1.4.1): erro, estado e link têm também texto, ícone ou sublinhado.
- **Rótulos** (1.1.1, 1.3.1, 4.1.2): campo com rótulo associado, botão de ícone com nome acessível, imagem informativa com texto alternativo e decorativa marcada como tal.
- **Teclado e foco** (2.1.1, 2.1.2, 2.4.3, 2.4.7): tudo alcançável e operável por teclado ou gesto, ordem de foco igual à ordem de leitura, indicador de foco visível, modal que prende o foco enquanto aberto, fecha com Esc e devolve o foco ao elemento de origem. Sem `tabindex` positivo.
- **Leitor de tela** (1.3.1, 4.1.2, 4.1.3): títulos em ordem, regiões da página marcadas, estado anunciado (expandido, marcado, selecionado, desabilitado), conteúdo dinâmico anunciado (toast, erro de formulário, contador).
- **Toque e escala** (2.5.5, 1.4.4): alvo de pelo menos 44 px (iOS) ou 48 dp (Android); texto que aumenta até 200% sem cortar nem sobrepor.

## Por plataforma

- **Web:** `<button>`, `<a>`, `<nav>`, `<main>`, `<header>`, títulos em ordem; `<label for>`; `alt` (`alt=""` na decorativa); `aria-label` ou `aria-labelledby`; `aria-expanded`, `aria-checked`, `aria-invalid` com `aria-describedby`; `aria-live="polite"` (ou `role="alert"` para erro); `:focus-visible` com contorno.
- **React Native e iOS:** `accessibilityLabel`, `accessibilityRole`, `accessibilityHint`, `accessibilityState`; agrupe itens relacionados em um só foco com `accessible`; traits no iOS nativo. Teste com VoiceOver.
- **Android:** `contentDescription`, `importantForAccessibility`, `labelFor`, `accessibilityLiveRegion`. Teste com TalkBack.
- **Flutter:** `Semantics` (`label`, `button`, `hint`), `ExcludeSemantics` na decoração, `MergeSemantics` para agrupar.
- **Desktop:** nome acessível do controle, ordem de tabulação coerente, atalhos de teclado e foco sempre visível.

## Fluxo

1. **Delimitar.** Liste as telas e componentes do pedido, a plataforma e o framework. Se o pedido não diz quais telas, pergunte uma vez.
2. **Auditar** só esses arquivos pelos critérios acima. Contraste: calcule a partir dos tokens de cor, não de cada uso.
3. **Classificar** cada achado:
   - **Bloqueador:** elemento mudo no leitor de tela, função sem alternativa de teclado, foco preso.
   - **Sério:** contraste reprovado, ordem de foco quebrada, estado ou erro não anunciado.
   - **Menor:** melhoria de semântica.
4. **Corrigir** na origem, se o pedido inclui implementar. Pedido só de auditoria: entregue a lista, sem alterar código.
5. **Verificar.** Rode só os testes dos componentes alterados e o linter de acessibilidade do projeto, se já existir (ex.: `eslint-plugin-jsx-a11y`, `axe`). Não instale ferramenta nova nem rode E2E sem pedido.
6. **Relatar.** Uma linha por achado: severidade, `arquivo:linha`, plataforma, critério WCAG, correção aplicada ou sugerida. Feche com o roteiro de teste manual das telas tocadas (só teclado; só VoiceOver ou TalkBack) e diga o que não foi testado com tecnologia assistiva real. Gere `A11Y.md` só se o usuário pedir relatório em arquivo.

## Não faça

- Auditar o aplicativo inteiro quando o pedido é de uma tela.
- Pôr `role="button"` em `<div>` no lugar do elemento nativo.
- Remover indicador de foco ou usar `tabindex` positivo.
- Pôr `aria-label` em tudo: rótulo redundante polui a leitura.
- Dizer que funciona com leitor de tela sem ter testado; diga que foi verificado pelo código.
- Mudar layout ou paleta além do necessário para passar no critério.
