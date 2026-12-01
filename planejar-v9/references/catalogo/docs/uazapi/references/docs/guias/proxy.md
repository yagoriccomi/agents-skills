<!-- source: https://docs.uazapi.com/docs/collections/proxy.md -->


# Proxy da instância

Um proxy é um intermediário na conexão de rede. Na configuração da instância, ele controla como a sessão acessa o serviço externo. Ele não é a Server URL usada pelo seu sistema para chamar a API.

## Preciso configurar?

Configure um proxy quando seu ambiente ou sua operação exigir uma saída de rede específica. Confirme as opções disponíveis no servidor; não preencha um proxy aleatório para tentar resolver um erro de autenticação da API.

## Diferentes usos da palavra proxy

- **Proxy da sessão:** configurado na instância para sua conexão externa.
- **Reverse proxy:** infraestrutura na frente do servidor da API, por exemplo para HTTPS.
- **Backend intermediário do seu SaaS:** valida o usuário e chama a API sem expor credenciais administrativas.

## Consultar e alterar

Use a referência de `GET /instance/proxy` e `POST /instance/proxy` em [API](/api). Confira os campos e opções do contrato da API antes de alterar; disponibilidade de proxy interno depende da configuração do servidor.

Para escolher uma região já na [criação da instância](/endpoint/post/instance~create),
consulte [países](/endpoint/get/proxy-managed~countries) e
[cidades](/endpoint/get/proxy-managed~cities). Envie os valores retornados em
`proxy_managed_country`, `proxy_managed_state` (quando houver) e
`proxy_managed_city`.

Alterar a configuração pode afetar a conexão. Confira o estado antes e depois. Proteja usuário, senha e endereço do proxy; não os inclua em exemplos compartilhados ou logs públicos.

## Diagnóstico

Confira endereço, porta, credenciais e disponibilidade do proxy. Diferencie falha de conexão da sessão de uma resposta 401 ao chamar a API. Um proxy não garante entrega de mensagens nem elimina limites aplicados pelo provedor.
