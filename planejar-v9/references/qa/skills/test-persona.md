---
name: test-persona
description: Uma persona, um perfil: o agente vive o objetivo de todas as histórias dele, num lote só, sem passos, e entrega resultado com prova
category: persona
---

# Skill: A persona vive as histórias

Uma persona em um perfil, **todas as histórias dele num processo node só** (`historia()` da lib por história). Econômico (padrão): perfil padrão (metódico) por jornada, impaciente só onde há formulário, envio ou navegação que pode quebrar; `--completo`: os dois em tudo.

## Como a história é dada

Em forma de **objetivo**, na voz da persona ("Você quer **ver a lista dos seus clientes**. Você está logada e na tela inicial."). Sem passos, sem nome de botão, sem URL; você descobre o caminho olhando a tela. Dado para digitar: invente com `[QA]` na frente. **Dado com data** que a tela não cria ("Ontem", data antiga): siga a dica do pacote (relógio do navegador) ou marque `nao_testavel_por_desenho` com o motivo; não force.

## Como o perfil muda a conduta

- **metodico:** espera hidratar, lê, preenche tudo, confere o resultado.
- **impaciente:** age assim que o botão aparece (`agir(..., { espera: 50 })`), não lê ajuda, **clica de novo de verdade**: `f.cliqueDuplo(botao)` (dblclick real) e `f.cliquesEmSequencia(botao, 3)` (cliques reais, um logo após o outro) dentro de `agir()`; depois conta quantos registros nasceram. **Não use `cliquesNoMesmoTick`**: `el.click()` repetido no mesmo tick de JavaScript não é o que uma pessoa faz e já gerou falso positivo ("três cliques criam três registros" que com clique real dava um). Ele só existe como sonda explícita (`agir(..., { sondaSintetica: true })`, rotulada como sintética na trilha). **Achado de envio duplicado só vale se reproduzir com clique real**; só a sonda sintética mostrando duplicidade é, no máximo, `a_verificar` com a nota "só sintético". Envia incompleto. Login: `entrar(..., { impaciente: true })`.
- **explorador:** texto longo, aspas, emoji, voltar do navegador, URL digitada, outro `id` na URL.
- **confuso:** entra primeiro na seção errada, lê o rótulo ao pé da letra, usa o "voltar", desiste fácil.

## Para cada história

1. **Ponto de partida.** O estado inicial que o pacote lista já está pronto (dados iniciais do orquestrador: não os apague). Abra a página inicial logada e **confira o contexto** (`conferirContexto`). Errado: `bloqueado`, passe à próxima.
2. **Viva o objetivo.** Olhe (`snapshot`, captura), aja com `agir()`, olhe de novo. `Travou` na 3ª repetição sem mudança: mude de abordagem ou pare (`nao_conseguiu`, dizendo o que travou). Anote em uma linha o que confundiu, onde hesitou, quantas tentativas: isso decide "com dificuldade".
3. **Prova** (sem os itens 1, 2 e, havendo dado, 3, o resultado vira "a verificar"): (1) `capturar`; (2) o texto lido na tela, copiado; (3) se mexe em dado, `recarregarEConferir` e o que leu depois; (4) `asserir(condicao, descricao, { esperado, obtido })` no DOM, nunca "parece certo". Nota que não é conferência: `observar()`.
4. **Resultado**: um valor do esquema 2 (`conseguiu`, `conseguiu_com_dificuldade` com a dificuldade, `cumprida_assercao_falhou`, `nao_conseguiu`, `bloqueado`, `nao_testavel_por_desenho`, `defeito_do_plugin`; os três últimos pedem `motivo`). **Só esses valores.** Para achado, **só as classes do esquema**: `corrigivel`, `trade_off`, `falso_positivo`, `a_verificar`, `limite_da_conferencia`, `defeito_do_plugin`, `cobertura_ausente`. "acabamento" e "usabilidade" não são classes: acabamento vai em `achados_de_acabamento`, o resto é `a_verificar`. `trade_off` só com `decisao_do_projeto` preenchido com a linha do AGENTS.md ou da spec que o registra; sem ela, `a_verificar`. Divergência entre a automação e o app não é `defeito_do_plugin`: se a asserção ficou errada, `cumprida_assercao_falhou` e o verificador decide.
5. **Sair é a última**, em sessão descartável.

**Conferência visual e histórias de tela:** a persona olha em desktop e celular (`abrir(..., { celular: true })`; iPhone 13 = 390x664), roda `conferirLarguras` nas larguras do protocolo da v9 (320, 390, 768, 1024, 1280, 1440) para corte e sobreposição, e captura sempre. Alvo de toque: `alvoDeToque` (área clicável real, com `::after` e padding); é **acabamento**: vai em `achados_de_acabamento` com a medida, não derruba a história. Esse resultado não vira teste e vai sempre ao verificador.

## Saída

`DIR/resultados-<persona>-<perfil>.json` exatamente como o exemplo do pacote (esquema 2), sem campo fora dele; copie os objetos de `asserir()`/`asserirAcabamento()`; achados com id `<persona>-<perfil><n>` (`dono-M1`, `cliente-I1`); `conferencia_final` item a item quando o pacote traz a tarefa de conferência final.

## Erros

| Situação | Ação |
|---|---|
| Sessão morta | Uma tentativa de `entrar()` (respeitando o espaço); senão `bloqueado` |
| Página não carrega / 500 | Capture, `observar()` o console; servidor caiu = `bloqueado` |
| Elemento que o objetivo exige não existe | É o achado: `nao_conseguiu`, com o que havia na tela |
| A lib ou o esquema não deixam registrar | `defeito_do_plugin`, com o motivo; não invente campo |
