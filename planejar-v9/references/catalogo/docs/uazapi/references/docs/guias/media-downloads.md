<!-- source: https://docs.uazapi.com/docs/collections/media-downloads.md -->


# Download de mídias

Use [POST /message/download](/endpoint/post/message~download) para baixar imagens, vídeos, áudios, documentos e stickers recebidos em uma mensagem. Na mensagem de botão com imagem, vídeo ou documento no topo, use o id da mensagem do botão: o download traz essa mídia.

## Prefira receber a URL

Envie o `id` da mensagem. A resposta inclui `fileURL`, uma URL pública para acessar o arquivo:

```json
{
  "id": "ID_DA_MENSAGEM"
}
```

```json
{
  "fileURL": "https://seu-servidor.exemplo/files/arquivo.jpg",
  "mimetype": "image/jpeg"
}
```

Prefira consumir `fileURL` em vez de solicitar o arquivo em base64. A URL reduz o tamanho da resposta e evita transportar todo o conteúdo dentro do JSON.

## Disponibilidade por 2 dias

O arquivo fica disponível no nosso CDN por **2 dias**. Depois desse período, a URL deixa de funcionar.

Se precisar acessar a mídia novamente, chame o endpoint de download outra vez para gerar uma nova URL, enquanto a mensagem e a mídia original ainda estiverem disponíveis. A disponibilidade da mensagem também depende das regras explicadas em [Histórico de mensagens](/docs/message-history-retention).

## Guardar por mais tempo

Se a sua aplicação precisar manter o arquivo por mais de 2 dias, baixe o conteúdo pela `fileURL` e salve-o em um armazenamento próprio. Guardar somente a URL não aumenta o prazo de retenção.

## Quando usar base64

Evite `return_base64: true`. Codificar o arquivo em base64 aumenta o uso de memória e processamento no servidor, além de produzir uma resposta maior e mais lenta. Prefira baixar o conteúdo pela `fileURL`.

Use base64 somente quando a integração realmente exigir o arquivo embutido no JSON. Mesmo nesse caso, a resposta também inclui `fileURL`.

> **Compatibilidade futura:** o retorno em base64 poderá ser limitado para arquivos maiores que **5 MB** em versões futuras. Não dependa de base64 para arquivos grandes.

```json
{
  "id": "ID_DA_MENSAGEM",
  "return_base64": true
}
```

## Transcrever áudio

Para baixar e transcrever uma mensagem de áudio na mesma operação, envie `transcribe: true`:

```json
{
  "id": "ID_DA_MENSAGEM_DE_AUDIO",
  "transcribe": true
}
```

Quando a transcrição for concluída, a resposta inclui `transcription` junto com `fileURL` e `mimetype`:

```json
{
  "fileURL": "https://seu-servidor.exemplo/files/audio.mp3",
  "mimetype": "audio/mpeg",
  "transcription": "Olá, gostaria de saber mais sobre o pedido."
}
```

A transcrição requer uma credencial válida configurada para a instância ou enviada pelo campo aceito no contrato da operação. O texto transcrito passa a fazer parte da mensagem e também pode ser acompanhado pelo evento `messages_update`.

Para áudios, `generate_mp3` controla o formato retornado. Para baixar a mídia original citada por uma resposta, use `download_quoted: true`. Consulte o schema da [operação de download](/endpoint/post/message~download) para os campos completos.
