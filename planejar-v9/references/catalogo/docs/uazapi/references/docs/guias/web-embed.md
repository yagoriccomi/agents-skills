<!-- source: https://docs.uazapi.com/docs/collections/web-embed.md -->


# uazapi web no seu site

O uazapi web (o painel de conversas em `web.uazapi.com`) pode abrir dentro do
seu site, com o seu nome e o seu logo. Você cola um script, e as atualizações
do painel chegam sozinhas, sem mudar nada do seu lado.

O painel abre num iframe. O token da instância chega até ele por
`postMessage`, sem passar pela URL nem pelo histórico do navegador.

## Veja funcionando

Dois sites de exemplo, num domínio separado do painel, como o site de um
cliente. Entre com o servidor e o token de uma instância sua:

- **[Laboratório do embed](https://uazapi-embed-exemplo.vercel.app):** marca,
  tema, modo e as opções desta página num formulário. Mostra os eventos ao
  vivo e o código da configuração que você montou.
- **[Réplica com outra marca](https://uazapi-white-label-exemplo.vercel.app):**
  o uazapi web inteiro como "Whatsapp Web Api", feito só com o `embed.js`. O
  código está mais abaixo, em "Com a sua marca".

## Começar com uma tag

Cole no `<body>` da página:

```html
<script src="https://web.uazapi.com/embed.js" async
  data-server="minha-api" data-token="<token da instância>"
  data-name="Revenda Chat" data-theme="ocean"></script>
```

O painel ocupa a janela inteira. `data-server` é o subdomínio do seu servidor
(`minha-api` para `minha-api.uazapi.com`) ou a URL completa dele. Com
`data-server-domain="seudominio.com"`, o subdomínio completa com o seu domínio:
`minha-api.seudominio.com`.

| Atributo | Para quê |
|---|---|
| `data-server` | Servidor da instância (obrigatório). |
| `data-token` | Token da instância (obrigatório). |
| `data-name` | Nome que aparece no painel (os primeiros 40 caracteres). |
| `data-logo` | Logo ao lado do nome: endereço `https` ou `data:image` (PNG, JPEG, GIF, WebP ou SVG). O `data:image` inteiro, já em base64, cabe em 32 KB: uma imagem de até uns 24 KB. |
| `data-theme` | Cores iniciais: `whatsapp`, `petroleo`, `ocean`, `amethyst`, `graphite` ou `sunset`. |
| `data-server-domain` | Domínio que completa o subdomínio do `data-server`, no lugar de `uazapi.com`. |
| `data-target` | Seletor de um elemento da página: o painel abre dentro dele, e não na janela inteira. O elemento precisa existir quando a página termina de carregar. |
| `data-chat` | Número ou id da conversa que já abre junto com o painel. |
| `data-lazy` | Com `data-target`, `false` carrega o painel na hora, mesmo longe da tela. |

Nome, logo ou tema inválido é ignorado, e fica o padrão da uazapi. Quem usa o
painel ainda pode trocar as cores em Perfil → Cores, e essa escolha vale mais
que a `data-theme`.

## Num espaço da página, com eventos

Para pôr o painel num pedaço da página e saber o que acontece nele:

```html
<div id="chat" style="height: 640px"></div>
<script src="https://web.uazapi.com/embed.js"></script>
<script>
  const painel = UazapiWeb.mount("#chat", {
    server: "minha-api",
    token: "<token da instância>",
    brand: { name: "Revenda Chat", logoUrl: "https://exemplo.com/logo.png", theme: "ocean" },
    onReady: () => {},
    onConnect: ({ instanceName }) => {},
    onDisconnect: ({ instanceName }) => {},
    onUnread: (conversas) => { /* contador no seu menu */ },
    onNotification: ({ chatId, title, body }) => {},
    onError: (mensagem) => {},
    onLogout: () => {},
  });
</script>
```

O elemento precisa de altura. Sem ela, o painel fica com 480 px. Num espaço
da página, o painel ganha um botão de tela cheia.

`UazapiWeb.mount(opções)`, sem o seletor, abre na janela inteira, como o
script com `data-`.

### Eventos

| Evento | Quando |
|---|---|
| `onReady` | O painel carregou (antes de entrar na instância). |
| `onConnect`, `onDisconnect` | O WhatsApp da instância conectou ou desconectou. Recebe `{ instanceName }`. |
| `onUnread` | Mudou o número de conversas com mensagem não lida. Recebe esse número. |
| `onNotification` | Chegou mensagem nova. Recebe `{ chatId, title, body }`, com ou sem permissão de aviso. |
| `onError` | O acesso falhou (token inválido, servidor não encontrado). Recebe o texto do erro. |
| `onLogout` | A pessoa clicou em "Sair do painel". O botão só aparece com este evento: o painel apaga o que guardou da instância, e a sua página decide o que vem depois. Chame `painel.unmount()` ou mostre a sua tela de entrada: o painel fica em "Você saiu do painel" até um `mount` ou `update` com o acesso. |

### Opções

| Opção | Para quê |
|---|---|
| `server`, `token` | Servidor e token da instância. |
| `serverDomain` | Domínio que completa o subdomínio do `server` (`minha-api` vira `minha-api.seudominio.com`). Sem ele, `uazapi.com`. Só o domínio, sem `https://`, porta ou barra: com um valor inválido, o painel não entra e chama o `onError`. |
| `brand` | `{ name, logoUrl, theme }`, com as mesmas regras dos atributos `data-`. Sem `brand`, fica a marca uazapi. |
| `chat` | Conversa que abre junto com o painel. |
| `fullscreen` | `true` abre cobrindo a janela inteira. |
| `lazy` | Num espaço da página, um painel fora da tela só carrega quando a página chega perto dele, e até lá não manda contador nem aviso. `false` carrega na hora. |
| `notifications` | `false` desliga os avisos do navegador. |

### O que o `mount` devolve

| Método | Para quê |
|---|---|
| `painel.openChat(id)` | Abre uma conversa pelo número ou pelo id. |
| `painel.fullscreen(true)` | Num espaço da página, cobre a janela inteira. `false` devolve o painel ao lugar dele. |
| `painel.update({ token, server, serverDomain, brand })` | Troca token, servidor, domínio ou marca sem recarregar. `brand` troca a marca inteira: mande nome, logo e tema juntos. |
| `painel.unmount()` | Remove o painel. |

`UazapiWeb.unmount()` remove todos os painéis da página.

## Com a sua marca

A [réplica](https://uazapi-white-label-exemplo.vercel.app) é uma página só:
a sua tela de entrada e o painel na janela inteira. O essencial dela:

```html
<form id="entrada">
  <input id="server" placeholder="minha-api ou https://minha-api.seudominio.com">
  <input id="token" placeholder="Seu token de acesso">
  <p id="erro"></p>
  <button>Conectar</button>
</form>
<script src="https://web.uazapi.com/embed.js"></script>
<script>
  const NOME = "Whatsapp Web Api";
  const LOGO = "data:image/png;base64,..."; // ou https://seusite.com/logo.svg
  let painel = null;

  function entrada(erro) {
    painel?.unmount();
    painel = null;
    document.title = NOME;
    document.getElementById("entrada").hidden = false;
    document.getElementById("erro").textContent = erro || "";
  }

  function abrir(acesso) {
    document.getElementById("entrada").hidden = true;
    painel = UazapiWeb.mount({
      ...acesso,
      serverDomain: "seudominio.com",
      brand: { name: NOME, logoUrl: LOGO },
      onUnread: (n) => (document.title = (n ? `(${n}) ` : "") + NOME),
      onError: entrada,
      onLogout: () => {
        localStorage.removeItem("acesso");
        entrada();
      },
    });
  }

  document.getElementById("entrada").onsubmit = (e) => {
    e.preventDefault();
    const acesso = {
      server: document.getElementById("server").value.trim(),
      token: document.getElementById("token").value.trim(),
    };
    localStorage.setItem("acesso", JSON.stringify(acesso));
    abrir(acesso);
  };

  const salvo = JSON.parse(localStorage.getItem("acesso") || "null");
  if (salvo) abrir(salvo);
</script>
```

O que muda em relação ao `web.uazapi.com`:

- **Dados por site.** O navegador guarda o cache das conversas e as
  preferências (como as cores escolhidas) separados por site. No primeiro
  acesso ao seu site, a lista carrega do zero.
- **Microfone.** O pedido de permissão do navegador mostra o domínio do seu
  site, e a permissão fica com ele.
- **Avisos no celular.** Com a tela apagada ou em outro app, o navegador
  congela a página, e nenhum aviso chega até a pessoa voltar.
- **O endereço do script.** O `embed.js` e o painel continuam vindo de
  `web.uazapi.com`. Quem abre as ferramentas do navegador vê esse endereço.

Guardar o token no `localStorage`, como nesse exemplo, só serve para a pessoa
entrar com o token dela. Para um token que vem do seu sistema, veja os
cuidados no fim desta página.

## Avisos do navegador

O navegador não deixa um iframe de outro site pedir permissão de aviso. Por
isso, quem mostra o aviso é a sua página. Quando a pessoa ativa os avisos dentro
do painel, a sua página pede a permissão. Também dá para pedir num botão seu:

```js
botao.onclick = () => UazapiWeb.enableNotifications();
```

Clicar no aviso abre a conversa no painel. O aviso sai sem som (o som é do
painel). No Chrome do Android, o navegador não mostra esse aviso: use o
`onNotification` para avisar do seu jeito.

## Cuidados

- **O token fica visível no código da página.** Ele dá acesso completo à
  instância: ler as conversas e enviar mensagens. Mostre a página só depois do
  login no seu sistema, com o token da instância daquela pessoa, e nunca numa
  página pública. Use só o token da instância, nunca o `admintoken`.
- **Abra a página por `http` ou `https`.** Um arquivo aberto direto do disco
  (`file://`) não carrega o painel.
- **No celular, use a meta viewport:**
  `<meta name="viewport" content="width=device-width,initial-scale=1">`. Na
  janela inteira, o script já põe essa meta se ela faltar.
- O painel pede o microfone para gravar áudio e a área de transferência para o
  botão de copiar.
