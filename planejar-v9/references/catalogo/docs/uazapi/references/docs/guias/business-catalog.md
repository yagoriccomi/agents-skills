<!-- source: https://docs.uazapi.com/docs/collections/business-catalog.md -->


# Catálogo comercial

Use estas operações com uma instância WhatsApp Business conectada.

## Produtos

1. [Liste os produtos](/endpoint/post/business~catalog~list) para obter os IDs e o cursor da próxima página.
2. [Crie ou edite um produto](/endpoint/post/business~catalog~save). Omita o ID para criar; informe-o para editar.
3. Para retirar um item da vitrine sem apagá-lo, use [ocultar](/endpoint/post/business~catalog~hide). Para apagar de vez, use [excluir](/endpoint/post/business~catalog~delete).

O preço é uma string em milésimos da moeda: 19990 representa R$ 19,99.
Envie uma imagem nova em image_data (base64 ou Data URL) ou image_url
(HTTPS público). Para preservar imagens cadastradas, use as URLs devolvidas
pelo catálogo em image_urls.

```json
{
  "name": "Camiseta básica",
  "currency": "BRL",
  "price": "19990",
  "image_url": "https://exemplo.com/camiseta.jpg"
}
```

## Coleções

[Liste as coleções](/endpoint/get/business~catalog~collection~list) sem corpo.
Para a próxima página, copie response.next para o parâmetro de consulta after. Use os IDs
dos produtos para [criar](/endpoint/post/business~catalog~collection~create)
uma coleção. Você pode [editar nome e produtos](/endpoint/patch/business~catalog~collection~:id)
ou [apagar a coleção](/endpoint/delete/business~catalog~collection~:id);
apagar a coleção não apaga seus produtos.
