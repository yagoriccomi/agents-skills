<!-- source: https://docs.uazapi.com/docs/collections/server-url.md -->


# O que é Server URL?

A Server URL é o endereço base do servidor **da API** que hospeda suas instâncias. Cada chamada acrescenta uma rota a esse endereço.

```text
Server URL: https://seu-servidor.example
Rota:       /instance/status
Chamada:    https://seu-servidor.example/instance/status
```

O domínio acima é ilustrativo. Use o endereço fornecido na configuração do seu ambiente ou pelo administrador do servidor; não presuma que o servidor de demonstração hospeda sua instância.

## Endereços diferentes

| Endereço | Para que serve |
|---|---|
| Server URL | Seu sistema chama a API |
| Site da documentação | Você lê guias e consulta contratos |
| URL do webhook | A API chama seu sistema para entregar eventos |
| URL de proxy | A sessão usa o proxy configurado para sua conexão externa |

## Como conferir

Use o token da instância e consulte o estado:

```bash
curl "$BASE_URL/instance/status" -H "token: $INSTANCE_TOKEN"
```

`BASE_URL` deve conter protocolo e host corretos, normalmente HTTPS, sem duplicar a rota. Um token de outro servidor não deve ser tratado como válido nesse endereço. Em 401, confira a combinação servidor/credencial; em falhas de DNS ou TLS, confira primeiro o endereço e a conectividade.

Continue com [instância](/docs/instances) e [autenticação](/docs/authentication).
