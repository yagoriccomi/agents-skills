<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/?locale=es_LA -->
Plataforma de WhatsApp Business

El contenido de esta página se tradujo de inglés a otro idioma con IA. El contenido traducido con IA puede contener errores, omisiones o significados no deseados. Como el idioma traducido con IA puede ser impreciso o poco claro, puedes consultar el
contenido original en inglés
de esta página para revisarlo.

¿Te resultó útil?

# Precios en la plataforma de WhatsApp Business

Updated: 30 sep 2026

Copiar para LLM

[Ver como Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing.md)

Esta página incluye los precios de la API de la nube y la API de mensajes de marketing para WhatsApp, para las siguientes categorías de mensajes: marketing, utilidad, autenticación, servicio y Meta Business Agent.

Esta página refleja las actualizaciones de precios que entraron en vigencia el 1 de octubre de 2026 según la zona horaria de la cuenta de mensajes. Los detalles completos de estas actualizaciones se encuentran [a continuación](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/?locale=es_LA#effective-october-1-2026).

## Cómo se cobran los mensajes de Meta

A partir del 1 de julio de 2025, Meta cobra por cada mensaje , de conformidad con las normas del sector. Meta cobra por categoría y mercado, y solo por mensajes de empresas a usuarios. Meta **no** cobra por los mensajes de los usuarios a las empresas.

- A las empresas solo se les cobra cuando el mensaje se _entrega_. Meta _no_ cobra por los mensajes enviados.
- Las tarifas de los mensajes varían en función de dos factores: a. la [categoría](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/?locale=es_LA#message-categories) ("categoría") del mensaje y b. el [código de llamada del país](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/?locale=es_LA#pricing-regions-on-the-rate-card-country-calling-codes) ("mercado") del número de teléfono de WhatsApp del destinatario.

### Categorías de mensajes

Meta tiene 5 categorías de mensajes diferentes en la plataforma de WhatsApp Business, con la introducción de Meta Business Agent a partir del 1 de julio de 2026. Un mensaje de una empresa a un usuario solo tiene 1 de las 5 categorías y, por lo tanto, solo puede generar 1 cargo, según la categoría del mensaje.

#### Mensajes de plantilla

_Las empresas pueden usar mensajes de plantilla para comunicarse con los usuarios_ – **Los mensajes de plantilla** (`"type":"template"`) se pueden entregar en cualquier momento. Los mensajes de plantilla se categorizan en 3 categorías, como se explica a continuación. Consulta [categorización de plantillas](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/template-categorization) para obtener información sobre cómo funciona la categorización de mensajes de plantilla.

1. **Marketing**: mensajes de plantilla para objetivos promocionales
2. **Utilidad**: mensajes de plantilla con fines informativos o de transacciones
3. **Autenticación**: mensajes de plantilla para objetivos de verificación de identidad

#### Mensajes sin plantillas

_Las empresas pueden usar mensajes sin plantilla solo para responder a los usuarios_. **Los mensajes sin plantilla** (`"type":"text"`, `"type":"image"`, y otros) solo se pueden enviar en un [intervalo de servicio de atención al cliente](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/?locale=es_LA#customer-service-window-csw) de 24 horas abierto, que se abre y se restablece con cada mensaje del usuario. Ten en cuenta que las empresas también pueden optar por usar mensajes de plantilla para responder a los usuarios. Sin embargo, los mensajes que no son de plantilla _no se pueden_ usar para contactar a los usuarios.

1. **Servicio**: cualquier mensaje que no sea de plantilla _no_ se basa en la tecnología de la plataforma de Meta Business Agent. Estos pueden ser impulsados por una solución de IA de terceros o por personas (como representantes de atención al cliente). Los tipos de mensajes (descritos en [Enviar mensajes](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/send-messages#message-types)) incluyen mensajes de dirección, mensajes de audio, mensajes de solicitud de ubicación interactivos y más.
2. **Meta Business Agent**: cualquier mensaje que no sea de plantilla y que funcione con la tecnología de la plataforma de Meta Business Agent.

### Cargos por categoría de mensaje

#### Cargos por mensajes de marketing, utilidad, autenticación y servicio

- _Cobro por_: Mensaje entregado.
- _Medidor_: por mensaje.
- _Tarifa_: varía según el mercado, se alinea con las normas de la industria. Las tarifas por categoría también varían, por lo tanto, las tarifas varían según la categoría del mercado.
- _Costo por mensaje_:

  - Utilidad, autenticación y servicio: fijas, según las tarifas publicadas.
  - Marketing: en el caso de la API de la nube, se establecen tarifas fijas. En el caso de la API de mensajes de marketing para WhatsApp, puede variar por mensaje si las empresas deciden usar la [función de precio máximo](https://developers.facebook.com/documentation/business-messaging/whatsapp/marketing-messages/pricing).
- _Niveles de volumen_: solo para mensajes de utilidad y autenticación. Obtén más información sobre los [niveles de volumen](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/?locale=es_LA#volume-tiers-for-utility-and-authentication-messages).
- _Frecuencia de actualizaciones_: por calendario de precios publicado.
- _Mensajes gratuitos_: dos instancias (todos los mensajes en el intervalo del punto de entrada gratuito; nivel gratuito de los mensajes de servicio mensuales). Obtén más información sobre [cuándo Meta no cobra](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/?locale=es_LA#when-meta-does-not-charge).

#### Cargos por mensajes de Meta Business Agent

- _Cobro por_: Mensaje entregado.
- _Medir_: por mensaje, en función de un cargo por token que abarca el procesamiento de agentes de IA (consumo de tokens) y la entrega de mensajes. Meta solo cobra por los tokens de entrada y salida, pero _no_ cobra por los tokens de caché.
- _Tarifa_: una tarifa global de 2,00 USD por 1 millón (M) de tokens. Un mensaje suele consumir entre 20.000 y 25.000 tokens, lo que equivale a aproximadamente 4 y 5 centavos (USD) por mensaje.
- _Costo por mensaje_: varía según la complejidad. Las respuestas simples consumen menos tokens y cuestan menos, mientras que las respuestas complejas consumen más tokens y cuestan más.
- _Niveles de volumen_: no se aplica.
- _Mensajes gratuitos_: no se aplica.

### Ejemplo de precios

A continuación, se proporciona un ejemplo de una interacción entre una empresa y un usuario. Comienza cuando la empresa se comunica con una plantilla de marketing, usa Meta Business Agent para responder las preguntas del usuario, activa una derivación a un representante de servicio al cliente y, finalmente, envía una confirmación del pedido, todo en el plazo de una hora. Aspectos a tener en cuenta:

- Meta cobra por cada mensaje que la empresa envía al usuario. Como se entregaron 5 mensajes, se realizaron 5 cobros.
- Cada mensaje tiene un solo cargo, según la categoría de ese mensaje. Las columnas de "categoría de mensaje" y "cargos incurridos" siempre están alineadas.
- Si todo hubiera comenzado con un usuario enviándole un mensaje a la empresa desde un anuncio de clic a WhatsApp (es decir, si el mensaje se envió durante un [punto de entrada gratuito](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/?locale=es_LA#free-entry-point-window-fep)), _no_ se cobrarían 3 de los 5 mensajes. El Meta Business Agent sigue cobrado.

|     |     |     |     |     |
| --- | --- | --- | --- | --- |
| **Contenido del mensaje** | **Remitente** | **Tipo de mensaje** | **Categoría de mensaje** | **Cargos incurridos** |
| Recordatorio de abandono del carrito | Comerciales | Código de idioma y configuración regional | Analista de | Analista de |
| "¿Tienes este producto en tamaño pequeño?" | Usuario | – | – | – |
| Respuesta con tecnología de Meta a la pregunta del usuario | Comerciales | Sin plantilla | Meta Business Agent | Meta Business Agent |
| "¿Tienes esto en blanco?" | Usuario | – | – | – |
| Respuesta con tecnología de Meta a la pregunta del usuario | Comerciales | Sin plantilla | Meta Business Agent | Meta Business Agent |
| "Quiero finalizar la compra, pero mi tarjeta caducó" | Usuario | – | – | – |
| _Meta Business Agent le pasa la conversación a un representante de atención al cliente_ | – |
| El representante del servicio de atención al cliente responde la pregunta del usuario | Comerciales | Sin plantilla | Servicio | Servicio |
| Confirmación de pedido | Comerciales | Código de idioma y configuración regional | Utilidad | Utilidad |
|  |  |  | **Cargos totales** | **5 cargos** |

### Mercados

A partir del 1 de octubre de 2026, Meta tendrá 47 mercados en su hoja de tarifas. 39 de estos representan países designados (como Brasil, México, India) y 8 representan regiones (como el resto de Latinoamérica). A continuación, se muestra [una asignación de estos códigos con los códigos de llamada de país](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/?locale=es_LA#pricing-regions-on-the-rate-card-country-calling-codes). Si una empresa entrega un mensaje a un usuario de un país que es...

- Figura nombrada en la hoja de tarifas → Meta cobra la tarifa de ese mercado
- En una región "Resto del mundo" → Meta cobra la tarifa de esa región, en todos los mercados dentro de esa región

## Qué cobra Meta por los mensajes

Meta publica las tarifas para promover la transparencia, en las 5 categorías x 47 mercados. Consulta nuestras [hojas de tarifas y niveles de volumen](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/?locale=es_LA#rate-cards-and-volume-tiers).

### Tarifas y niveles por volumen

Las hojas de tarifas a continuación reflejan nuestras tarifas y niveles de volumen actuales, a partir del 1 de octubre de 2026, según la zona horaria de tu cuenta de mensajes. Las tarifas también están disponibles de forma interactiva en nuestro [sitio web de WhatsApp Business⁠](https://l.facebook.com/l.php?u=https%3A%2F%2Fbusiness.whatsapp.com%2Fproducts%2Fplatform-pricing%23rates&h=AUBabAkSCbGHx605wsac_852SZ_4zY44_iuz6xKl5pdjwAeC0PiGmnznGKwQ6l4ODNbcb0sn6IJQalolaC0OctXG5-mGp9y24ucphs81AREFvh7GbdIREFbn9mQR4JfuImq2itE_LPCoIQ).

| Divisa | ¿Se lanzó en 2026? | **Tarifas de lista** (CSV) | **Niveles de volumen para utilidad y autenticación** (CSV) | **Lista de tarifas y niveles de volumen** (PDF) |
| --- | --- | --- | --- | --- |
| USD | Ya disponible | [Tarifas en USD](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F829311379_1537421421402610_366484812346475911_n.csv%3F_nc_cat%3D111%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3Dco38A6m2bGgQ7kNvwFatJto%26_nc_oc%3DAdrmRkgvLZzjFOlhKIhboyihDKdMtBbuzBysHfdCliv55uAGjcqeD1QwRxt2i4-xDdg%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DjSEW4jxT5knInHusq6teAg%26_nc_ss%3D7b289%26oh%3D00_AQQj4uaZmmpXelnUuAmFQyAavVmciWu6T1it5LLyYqfMFA%26oe%3D6B039882&h=AUBabAkSCbGHx605wsac_852SZ_4zY44_iuz6xKl5pdjwAeC0PiGmnznGKwQ6l4ODNbcb0sn6IJQalolaC0OctXG5-mGp9y24ucphs81AREFvh7GbdIREFbn9mQR4JfuImq2itE_LPCoIQ) | [Niveles de volumen en USD](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-2.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F830197941_1665057081977768_2267409043178611359_n.csv%3F_nc_cat%3D108%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DxjGGRP21QFQQ7kNvwHjQe6C%26_nc_oc%3DAdrgYO6yYUP3d5TWwzLZ2F9s9eTBfZfKSTZSkudTLY1Mv_aFX4FmAKkpVj7qTEwuuVk%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-2.xx%26_nc_gid%3DjSEW4jxT5knInHusq6teAg%26_nc_ss%3D7b289%26oh%3D00_AQQ5TfAkSPl-aIKM_yn-Ug7CHTgBTSE6KkBHdXpSCeZS0g%26oe%3D6B037A17&h=AUBabAkSCbGHx605wsac_852SZ_4zY44_iuz6xKl5pdjwAeC0PiGmnznGKwQ6l4ODNbcb0sn6IJQalolaC0OctXG5-mGp9y24ucphs81AREFvh7GbdIREFbn9mQR4JfuImq2itE_LPCoIQ) | [Tarifas y niveles de volumen en USD](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-2.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F830454456_1096335989550117_8713722417447655185_n.pdf%3F_nc_cat%3D101%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3Dot0FRKTGrJUQ7kNvwEoAErh%26_nc_oc%3DAdqIPLDPwfaHcJAVeo4xG2mSWRHqIYa6FTqb5t77AWisdoRm_2nA2ODU3APm3TF-zQ8%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-2.xx%26_nc_gid%3DjSEW4jxT5knInHusq6teAg%26_nc_ss%3D7b289%26oh%3D00_AQTcQwEzX5j4ApihdIeZfP4tnhB0WdzdZrI1PFLHJ_xY5A%26oe%3D6B03AEEA&h=AUBabAkSCbGHx605wsac_852SZ_4zY44_iuz6xKl5pdjwAeC0PiGmnznGKwQ6l4ODNbcb0sn6IJQalolaC0OctXG5-mGp9y24ucphs81AREFvh7GbdIREFbn9mQR4JfuImq2itE_LPCoIQ) |
| AED | 1 de abril de 2026 | [Tarifas en AED](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-2.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F829263173_1596473021329937_3163308178380957778_n.csv%3F_nc_cat%3D105%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DY5w8pU2zt4MQ7kNvwFI860s%26_nc_oc%3DAdqQX1dVaACBpTc77omQFTizbpoX8L2oGwuYStHgScwntvP_et4SZn0a6smtqW7P53Y%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-2.xx%26_nc_gid%3DjSEW4jxT5knInHusq6teAg%26_nc_ss%3D7b289%26oh%3D00_AQQHC5jL0Z1uGxWFTS-W6zNxYxr7AKl31q0jLWnmH8ipUw%26oe%3D6B038E55&h=AUBabAkSCbGHx605wsac_852SZ_4zY44_iuz6xKl5pdjwAeC0PiGmnznGKwQ6l4ODNbcb0sn6IJQalolaC0OctXG5-mGp9y24ucphs81AREFvh7GbdIREFbn9mQR4JfuImq2itE_LPCoIQ) | [Niveles de volumen en AED](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-2.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F828552120_1496052882350873_5752346429778386477_n.csv%3F_nc_cat%3D103%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DB25HwlbQTIQQ7kNvwGfHmw-%26_nc_oc%3DAdrV9hbWD40qaYqTeILhZaI26Rc-SEQ1ovCd3cJZX4DdOy9TKpt8qKze23liVfxCMxA%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-2.xx%26_nc_gid%3DjSEW4jxT5knInHusq6teAg%26_nc_ss%3D7b289%26oh%3D00_AQT7h2SZEnTA52vJX_GTs52UQTseEN4zt4w_-1MEL4H7NA%26oe%3D6B039853&h=AUBabAkSCbGHx605wsac_852SZ_4zY44_iuz6xKl5pdjwAeC0PiGmnznGKwQ6l4ODNbcb0sn6IJQalolaC0OctXG5-mGp9y24ucphs81AREFvh7GbdIREFbn9mQR4JfuImq2itE_LPCoIQ) | [Tarifas y niveles de volumen en AED](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F830729421_2725714994597834_8393010439741345135_n.pdf%3F_nc_cat%3D103%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DahH-QgmSPmsQ7kNvwEBW3AR%26_nc_oc%3DAdoNLj6Pk39GrpCF28wJUzv-1nVRjj6G-8_22vcZH5oSmqInZoWFxzHxRu4bTo_X5G8%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DjSEW4jxT5knInHusq6teAg%26_nc_ss%3D7b289%26oh%3D00_AQQd91upPCnYnHqmYH1JwtASI7KFyeUrdNi-G_Pm1Vc5zg%26oe%3D6B03786F&h=AUBabAkSCbGHx605wsac_852SZ_4zY44_iuz6xKl5pdjwAeC0PiGmnznGKwQ6l4ODNbcb0sn6IJQalolaC0OctXG5-mGp9y24ucphs81AREFvh7GbdIREFbn9mQR4JfuImq2itE_LPCoIQ) |
| ARS | 1 de abril de 2026 | [Tarifas en ARS](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F830160573_2006910680021339_978234198250865501_n.csv%3F_nc_cat%3D101%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3Dzl6JKzGWbdMQ7kNvwHeRd2r%26_nc_oc%3DAdoMcFPOGPp7WMNApLnz2YD29zdOgKpKd8YRYoCmPQN2DvmTAEIadIUwZ4p_AcLJlBQ%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DjSEW4jxT5knInHusq6teAg%26_nc_ss%3D7b289%26oh%3D00_AQRbulDNDOa598liXUmoAByYzAj8CRXNIwDnpssCgChhdA%26oe%3D6B03ABEE&h=AUBabAkSCbGHx605wsac_852SZ_4zY44_iuz6xKl5pdjwAeC0PiGmnznGKwQ6l4ODNbcb0sn6IJQalolaC0OctXG5-mGp9y24ucphs81AREFvh7GbdIREFbn9mQR4JfuImq2itE_LPCoIQ) | [Niveles de volumen en ARS](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F829518156_1119622100720912_3458855226505096153_n.csv%3F_nc_cat%3D103%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DZfSAjfqOUPsQ7kNvwGtUnX5%26_nc_oc%3DAdoOqwGhCKdowVzslXpkz-8lbaKA_ankmv2nCRme2z5Y5JnbYo0rG38TE7pOTH-jm14%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DjSEW4jxT5knInHusq6teAg%26_nc_ss%3D7b289%26oh%3D00_AQQbiMn74xgkEPGzG0T7tZAKXHch1Za7X6aOYYvAFKN4ew%26oe%3D6B03A01D&h=AUBabAkSCbGHx605wsac_852SZ_4zY44_iuz6xKl5pdjwAeC0PiGmnznGKwQ6l4ODNbcb0sn6IJQalolaC0OctXG5-mGp9y24ucphs81AREFvh7GbdIREFbn9mQR4JfuImq2itE_LPCoIQ) | [Tarifas y niveles de volumen en ARS](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-2.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F830454442_1450385510485805_7287215990627270236_n.pdf%3F_nc_cat%3D109%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DGCdKYPOUt3UQ7kNvwFWkUwd%26_nc_oc%3DAdqI89EzKxAfbJTyu9r8QtUSFkeskW6x7fBUGqF4iKy-v6v0D44NxBATvDgpCz_AWYM%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-2.xx%26_nc_gid%3DjSEW4jxT5knInHusq6teAg%26_nc_ss%3D7b289%26oh%3D00_AQTCIlWq6ksbpcs7MU4Ap0Rbg1c3Nhl4gxey370s6B6OvA%26oe%3D6B03A74D&h=AUBabAkSCbGHx605wsac_852SZ_4zY44_iuz6xKl5pdjwAeC0PiGmnznGKwQ6l4ODNbcb0sn6IJQalolaC0OctXG5-mGp9y24ucphs81AREFvh7GbdIREFbn9mQR4JfuImq2itE_LPCoIQ) |
| AUD | Ya disponible | [Tarifas en AUD](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F829508093_1384896203813034_858505145095330958_n.csv%3F_nc_cat%3D109%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3D7TOef0La4iMQ7kNvwGGjcFl%26_nc_oc%3DAdq8K2SltkeJ3vbM9ZGXegTtLuU2bhTCwPRP8L68H55Do-1Tjb6YMLVCuSj98zHEt9Q%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DjSEW4jxT5knInHusq6teAg%26_nc_ss%3D7b289%26oh%3D00_AQTXDywd3jTOyujUXUaUUc2KAW80gPbeYmpds8TKFKE3fA%26oe%3D6B03A560&h=AUBabAkSCbGHx605wsac_852SZ_4zY44_iuz6xKl5pdjwAeC0PiGmnznGKwQ6l4ODNbcb0sn6IJQalolaC0OctXG5-mGp9y24ucphs81AREFvh7GbdIREFbn9mQR4JfuImq2itE_LPCoIQ) | [Niveles de volumen en AUD](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F830650578_1419245610340245_212332511268909660_n.csv%3F_nc_cat%3D105%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DG0jCWHVTcgIQ7kNvwFGu3fp%26_nc_oc%3DAdrtsMgLgpCHBowbfMnYVLPgatkUx0mO-d3cV7VNitDKzAiKF6doQY7HsrGs42WaBFs%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DjSEW4jxT5knInHusq6teAg%26_nc_ss%3D7b289%26oh%3D00_AQSskLPfscw1TnCt85VvMgi40eUI8q9Ne8uYPIMY7oFAyQ%26oe%3D6B039F2A&h=AUBabAkSCbGHx605wsac_852SZ_4zY44_iuz6xKl5pdjwAeC0PiGmnznGKwQ6l4ODNbcb0sn6IJQalolaC0OctXG5-mGp9y24ucphs81AREFvh7GbdIREFbn9mQR4JfuImq2itE_LPCoIQ) | [Tarifas y niveles de volumen en AUD](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F828712260_2025281694839995_1390899051075602251_n.pdf%3F_nc_cat%3D102%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DJnCOA9jDsgQQ7kNvwHQ1fGX%26_nc_oc%3DAdqD77-7D6ZrCbETIN_v0D3BH556SycfOsR9WQMCuyzxa3JL5CL0TzUNdJVk93ciEwg%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DjSEW4jxT5knInHusq6teAg%26_nc_ss%3D7b289%26oh%3D00_AQRwHcNQNlQCg-O1AdLdZinFi8dTnQFGvVUFvbsgG0BpRg%26oe%3D6B037C0D&h=AUBabAkSCbGHx605wsac_852SZ_4zY44_iuz6xKl5pdjwAeC0PiGmnznGKwQ6l4ODNbcb0sn6IJQalolaC0OctXG5-mGp9y24ucphs81AREFvh7GbdIREFbn9mQR4JfuImq2itE_LPCoIQ) |
| BRL | 1 de julio de 2026 | [Tarifas en BRL](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F829788045_1617107983472492_8786695655875075995_n.csv%3F_nc_cat%3D110%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DY6_-QbE7wwkQ7kNvwF5LPwV%26_nc_oc%3DAdq-UHw3AA16RmoP2hG1Q1Hhp-ZsOyhj0PFY7WOhquGYZuW2QGuyxPPuvfAvnKCebP8%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DjSEW4jxT5knInHusq6teAg%26_nc_ss%3D7b289%26oh%3D00_AQRtgyvNOEbQFiLzvsumuLGqHLb_Sx1hRmi4f8J5t3lLtw%26oe%3D6B0378C0&h=AUBabAkSCbGHx605wsac_852SZ_4zY44_iuz6xKl5pdjwAeC0PiGmnznGKwQ6l4ODNbcb0sn6IJQalolaC0OctXG5-mGp9y24ucphs81AREFvh7GbdIREFbn9mQR4JfuImq2itE_LPCoIQ) | [Niveles de volumen en BRL](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax7-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F829269450_2510706652768127_6060894304695032806_n.csv%3F_nc_cat%3D107%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3D_Y-b0nvCQ0oQ7kNvwEpd7Qk%26_nc_oc%3DAdrXdOjOFZme3ym6Ja1ospsPt0Ksqx8UqSENx7TKCq4FWyfIY-4JzH82PXqggR9H9Qs%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax7-1.xx%26_nc_gid%3DjSEW4jxT5knInHusq6teAg%26_nc_ss%3D7b289%26oh%3D00_AQRf6GjCeCMMHR1Fc2Sr313ZXHM-X0iNhczoDpOp1aCj8w%26oe%3D6B039411&h=AUBabAkSCbGHx605wsac_852SZ_4zY44_iuz6xKl5pdjwAeC0PiGmnznGKwQ6l4ODNbcb0sn6IJQalolaC0OctXG5-mGp9y24ucphs81AREFvh7GbdIREFbn9mQR4JfuImq2itE_LPCoIQ) | [Tarifas y niveles de volumen en BRL](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax7-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F830934598_2178334613028774_8273312350236532463_n.pdf%3F_nc_cat%3D109%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3D44zS21-XU9IQ7kNvwG2MlKb%26_nc_oc%3DAdqNb2lt9eMENmKgrJp5NIagY_wzXNFTLOoT8w8XMY3w8dwAqo9NEKDV4kqzz7H4b1U%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax7-1.xx%26_nc_gid%3DjSEW4jxT5knInHusq6teAg%26_nc_ss%3D7b289%26oh%3D00_AQSTGhi55M9aUCXuRyfuxre7nZptAX5a5QxGy8t6JEnudg%26oe%3D6B0390DF&h=AUBabAkSCbGHx605wsac_852SZ_4zY44_iuz6xKl5pdjwAeC0PiGmnznGKwQ6l4ODNbcb0sn6IJQalolaC0OctXG5-mGp9y24ucphs81AREFvh7GbdIREFbn9mQR4JfuImq2itE_LPCoIQ) |
| CLP | 1 de abril de 2026 | [Tarifas en CLP](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax7-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F829356757_4742038149410784_6145538776563438810_n.csv%3F_nc_cat%3D101%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DXTdJ9LTpBUQQ7kNvwFMuu2a%26_nc_oc%3DAdoY_BpTCsHwDimjs3K6lC6JUyZYFdQr4ybLD925pzKMPJP7mfqXW8OUmDK1VuAvMYQ%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax7-1.xx%26_nc_gid%3DjSEW4jxT5knInHusq6teAg%26_nc_ss%3D7b289%26oh%3D00_AQSzQCaWmZeVAfaaD7-eYOv0QrskZDiEukxyMB_fDRP4qA%26oe%3D6B03A2B8&h=AUBabAkSCbGHx605wsac_852SZ_4zY44_iuz6xKl5pdjwAeC0PiGmnznGKwQ6l4ODNbcb0sn6IJQalolaC0OctXG5-mGp9y24ucphs81AREFvh7GbdIREFbn9mQR4JfuImq2itE_LPCoIQ) | [Niveles de volumen en CLP](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F829726017_937708729003310_4155270629725058776_n.csv%3F_nc_cat%3D100%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DQkCpZpnTP4UQ7kNvwEdwJYM%26_nc_oc%3DAdpkAw3A-fIAydDnssdGyLaNg51wo1cOsCAPzfMdLApxNmK04VaEkcI9omSO75Q2KXM%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DjSEW4jxT5knInHusq6teAg%26_nc_ss%3D7b289%26oh%3D00_AQQok_pIbqQXfgGmiiOzqzBL_cJ7Bx8GzTfYZsjsjNNqQg%26oe%3D6B038578&h=AUBabAkSCbGHx605wsac_852SZ_4zY44_iuz6xKl5pdjwAeC0PiGmnznGKwQ6l4ODNbcb0sn6IJQalolaC0OctXG5-mGp9y24ucphs81AREFvh7GbdIREFbn9mQR4JfuImq2itE_LPCoIQ) | [Tarifas y niveles por volumen en CLP](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F830272133_1569591571040099_5849596946570095457_n.pdf%3F_nc_cat%3D108%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DYo_Wj3b_l50Q7kNvwFd5vXB%26_nc_oc%3DAdqgSHc64wVhoUtM83Y9yIeUq9jP-ITweWmOtF89LGxz3kYWnbSySODflMOz9E_fzAw%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DjSEW4jxT5knInHusq6teAg%26_nc_ss%3D7b289%26oh%3D00_AQRBUrvmE60ITCshE6HcC9ZVT-f38BXuSDvtBf_ssNn8xg%26oe%3D6B0381C2&h=AUBabAkSCbGHx605wsac_852SZ_4zY44_iuz6xKl5pdjwAeC0PiGmnznGKwQ6l4ODNbcb0sn6IJQalolaC0OctXG5-mGp9y24ucphs81AREFvh7GbdIREFbn9mQR4JfuImq2itE_LPCoIQ) |
| COP | 1 de abril de 2026 | [Tarifas en COP](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F829332287_1125232363219907_4843152321873857108_n.csv%3F_nc_cat%3D102%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DwrJX69yiUz0Q7kNvwHHuGJg%26_nc_oc%3DAdqZ98MdWCq3ONsemTtw6_9I2rrZmzRnXyGoo3slo8V-XZQ30-WU2AU27zADU19Xo5o%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DjSEW4jxT5knInHusq6teAg%26_nc_ss%3D7b289%26oh%3D00_AQSYj26DuHJ4X_Gq9FjFoTKZJIXLwaKwjVsERZAw9OkmEw%26oe%3D6B038AE1&h=AUBabAkSCbGHx605wsac_852SZ_4zY44_iuz6xKl5pdjwAeC0PiGmnznGKwQ6l4ODNbcb0sn6IJQalolaC0OctXG5-mGp9y24ucphs81AREFvh7GbdIREFbn9mQR4JfuImq2itE_LPCoIQ) | [Niveles de volumen en COP](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax7-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F829868149_1127672356467742_6035968734792085419_n.csv%3F_nc_cat%3D106%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DIrz2uj7JcBoQ7kNvwHfWlRO%26_nc_oc%3DAdp-Gd0kucMyT33aq3fp089nbl9T3kARg-fc-LEooEGE0AvaStDTlIHil0uwN4l0ZDw%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax7-1.xx%26_nc_gid%3DjSEW4jxT5knInHusq6teAg%26_nc_ss%3D7b289%26oh%3D00_AQQkP2zmK_mHivgImTNQMGLZioWMy6WLN8slVRd5RI4kEw%26oe%3D6B039665&h=AUBabAkSCbGHx605wsac_852SZ_4zY44_iuz6xKl5pdjwAeC0PiGmnznGKwQ6l4ODNbcb0sn6IJQalolaC0OctXG5-mGp9y24ucphs81AREFvh7GbdIREFbn9mQR4JfuImq2itE_LPCoIQ) | [Tarifas y niveles por volumen en COP](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F830068295_2141009673116766_8956279878477999705_n.pdf%3F_nc_cat%3D103%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3Dk4epFo7W2vkQ7kNvwFa0e4J%26_nc_oc%3DAdqeMDZoOXa6EeeWEIbUMx3TG0DVHO47TE1M0RG8q2pVo2wWljYeRVVUHuJ8vitOb8I%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DjSEW4jxT5knInHusq6teAg%26_nc_ss%3D7b289%26oh%3D00_AQTbAKKESW2nuuNzbAPcKbXdMnbijo4rc77PB2QVSK0OXA%26oe%3D6B038ADA&h=AUBabAkSCbGHx605wsac_852SZ_4zY44_iuz6xKl5pdjwAeC0PiGmnznGKwQ6l4ODNbcb0sn6IJQalolaC0OctXG5-mGp9y24ucphs81AREFvh7GbdIREFbn9mQR4JfuImq2itE_LPCoIQ) |
| EUR | Ya disponible | [Tarifas en EUR](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax7-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F829226214_4450806648474572_6038241657831048401_n.csv%3F_nc_cat%3D108%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DUk9OtZXO5EMQ7kNvwG9ygZt%26_nc_oc%3DAdpoeiNR6j_yDJRIf3KGHuFzOIyS-qH5dor8mqj543pN_ipoYsyv-1nl_LpXRm7tpv4%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax7-1.xx%26_nc_gid%3DjSEW4jxT5knInHusq6teAg%26_nc_ss%3D7b289%26oh%3D00_AQRzUdEY8FHpnftV8f5tIaNPZXZ3ltS4dO3PAMl_xLK5UQ%26oe%3D6B03A953&h=AUBabAkSCbGHx605wsac_852SZ_4zY44_iuz6xKl5pdjwAeC0PiGmnznGKwQ6l4ODNbcb0sn6IJQalolaC0OctXG5-mGp9y24ucphs81AREFvh7GbdIREFbn9mQR4JfuImq2itE_LPCoIQ) | [Niveles de volumen en EUR](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-2.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F829726000_1675503303940933_3335297419383211155_n.csv%3F_nc_cat%3D100%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DYR5jpZ6ywb0Q7kNvwHSMvfU%26_nc_oc%3DAdqk8hEmWourN8yoPaLy8GZZ7-gW2WzRvhytC_8D-X5HYqxFkYin6i9eyS5H2umVhhM%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-2.xx%26_nc_gid%3DjSEW4jxT5knInHusq6teAg%26_nc_ss%3D7b289%26oh%3D00_AQQVkllgoyJpgCyv6P1x_QzIEFLOtzkLQumqkMGGewZtOA%26oe%3D6B037D09&h=AUBabAkSCbGHx605wsac_852SZ_4zY44_iuz6xKl5pdjwAeC0PiGmnznGKwQ6l4ODNbcb0sn6IJQalolaC0OctXG5-mGp9y24ucphs81AREFvh7GbdIREFbn9mQR4JfuImq2itE_LPCoIQ) | [Tarifas y niveles de volumen en EUR](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F831376814_28528769823455562_6254748753759899754_n.pdf%3F_nc_cat%3D109%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DaVK6qr4JM2UQ7kNvwHjG5Lf%26_nc_oc%3DAdrH7Nn03HxR_I99DM4bC-HsUEhtIbrqAQyxjbRAFbPwZPNLSsgdO4lTYETv3NsG9Rc%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DjSEW4jxT5knInHusq6teAg%26_nc_ss%3D7b289%26oh%3D00_AQTbdF6RD9bqgsudPFLtWYLI3nDmGbZjvcxIC1We9bq15w%26oe%3D6B03814A&h=AUBabAkSCbGHx605wsac_852SZ_4zY44_iuz6xKl5pdjwAeC0PiGmnznGKwQ6l4ODNbcb0sn6IJQalolaC0OctXG5-mGp9y24ucphs81AREFvh7GbdIREFbn9mQR4JfuImq2itE_LPCoIQ) |
| GBP | Ya disponible | [Tarifas en GBP](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F829647835_1516228170522486_6413456748670319811_n.csv%3F_nc_cat%3D105%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DDRrGewC7WpUQ7kNvwEbkVUU%26_nc_oc%3DAdot5ol6_ZA2hR-j35jyUkXbGAyJQ7n88b62G1zvrSqza3e1rhcPWILVB3f-SQdbaJk%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DjSEW4jxT5knInHusq6teAg%26_nc_ss%3D7b289%26oh%3D00_AQRsA-eFWVTUT6zH-NfisOLaBhxHJ2d4uM4c8L-WAbluuA%26oe%3D6B039E71&h=AUBabAkSCbGHx605wsac_852SZ_4zY44_iuz6xKl5pdjwAeC0PiGmnznGKwQ6l4ODNbcb0sn6IJQalolaC0OctXG5-mGp9y24ucphs81AREFvh7GbdIREFbn9mQR4JfuImq2itE_LPCoIQ) | [Niveles de volumen en GBP](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F829836927_2651395451986632_8887149557831194226_n.csv%3F_nc_cat%3D100%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3D4YUIhBxYg-AQ7kNvwFOMBUE%26_nc_oc%3DAdouPdEeKvEUsboWHXG1DF05i17ZtXjaGcMaFSs0b9YKTSao4g-VgOBcYWzNSwU8TIQ%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DjSEW4jxT5knInHusq6teAg%26_nc_ss%3D7b289%26oh%3D00_AQQaZNEYousCJDk0EE12q-b4inVbidox-efyWkJtEsBGUw%26oe%3D6B039609&h=AUBabAkSCbGHx605wsac_852SZ_4zY44_iuz6xKl5pdjwAeC0PiGmnznGKwQ6l4ODNbcb0sn6IJQalolaC0OctXG5-mGp9y24ucphs81AREFvh7GbdIREFbn9mQR4JfuImq2itE_LPCoIQ) | [Tarifas y niveles de volumen en GBP](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-2.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F831208731_1702138875253343_7919864343817330378_n.pdf%3F_nc_cat%3D104%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DTTazJhJPFkQQ7kNvwGrpidT%26_nc_oc%3DAdqmcS1kFHwsuUhqyK84jXMDsgvfhuvBOHQRob2oN0U8KKXjucfiA9ld1EZY2iDuhT0%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-2.xx%26_nc_gid%3DjSEW4jxT5knInHusq6teAg%26_nc_ss%3D7b289%26oh%3D00_AQSGzky7wiBIS3zBDUrycsNxW5zYlhwnbHRz1YUY6ljlxg%26oe%3D6B039C0C&h=AUBabAkSCbGHx605wsac_852SZ_4zY44_iuz6xKl5pdjwAeC0PiGmnznGKwQ6l4ODNbcb0sn6IJQalolaC0OctXG5-mGp9y24ucphs81AREFvh7GbdIREFbn9mQR4JfuImq2itE_LPCoIQ) |
| IDR | Ya disponible | [Tarifas en IDR](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-2.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F829332314_1480654523937471_8585335429658168484_n.csv%3F_nc_cat%3D107%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DJHnnYL64J84Q7kNvwHPGzZy%26_nc_oc%3DAdpF_AvH35YZAYjDRchi6eSENF06KNYMuOt8Nfawf42FwMCiuR26l2ZiBWwRdshRmBU%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-2.xx%26_nc_gid%3DjSEW4jxT5knInHusq6teAg%26_nc_ss%3D7b289%26oh%3D00_AQS9o1qxyAj_YCrn-dAGhb5hrApYJJuJKF1XUPymfLxDgg%26oe%3D6B03979E&h=AUBabAkSCbGHx605wsac_852SZ_4zY44_iuz6xKl5pdjwAeC0PiGmnznGKwQ6l4ODNbcb0sn6IJQalolaC0OctXG5-mGp9y24ucphs81AREFvh7GbdIREFbn9mQR4JfuImq2itE_LPCoIQ) | [Niveles de volumen en IDR](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-2.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F833198634_1822773442048161_6238224828055212818_n.csv%3F_nc_cat%3D105%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DF8zD12oyWyYQ7kNvwG0Hbv9%26_nc_oc%3DAdq4HiaBampNNmV5XbiTVi0crr4XylAEbu4XZyREw9b6Almi972QU3WCZuizYOhVpOA%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-2.xx%26_nc_gid%3DjSEW4jxT5knInHusq6teAg%26_nc_ss%3D7b289%26oh%3D00_AQS0H0kyucIPdXDGJFoCBRfdxk60EQI3tRfZmRYpEwRyFg%26oe%3D6B03A06B&h=AUBabAkSCbGHx605wsac_852SZ_4zY44_iuz6xKl5pdjwAeC0PiGmnznGKwQ6l4ODNbcb0sn6IJQalolaC0OctXG5-mGp9y24ucphs81AREFvh7GbdIREFbn9mQR4JfuImq2itE_LPCoIQ) | [Tarifas y niveles por volumen en IDR](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F829433127_1638274981279467_5226767467328989996_n.pdf%3F_nc_cat%3D104%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DtREe7MNMzLwQ7kNvwFLrCpY%26_nc_oc%3DAdpMsM5dCKFFMSWPz0yvIzTVEvUvmLIGXEhhrdRmXgaXYjS7ruP6mGy2TIpZkEEWv3U%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DjSEW4jxT5knInHusq6teAg%26_nc_ss%3D7b289%26oh%3D00_AQTJBTJo7xCmOOeUH4WruJF0LBmPqbiu2C0iYTN6-Wrd-Q%26oe%3D6B037EF9&h=AUBabAkSCbGHx605wsac_852SZ_4zY44_iuz6xKl5pdjwAeC0PiGmnznGKwQ6l4ODNbcb0sn6IJQalolaC0OctXG5-mGp9y24ucphs81AREFvh7GbdIREFbn9mQR4JfuImq2itE_LPCoIQ) |
| INR | Ya disponible | [Tarifas en INR](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F830985615_1819783359150737_3237041219299440415_n.csv%3F_nc_cat%3D110%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DvQXr9uwj4r4Q7kNvwG-lS5d%26_nc_oc%3DAdrAILzTsgUR1XdkoLx4dg0t6PeHSC9LXhO5wIJlm9iJ1gz5DxfIxySUwIy4k369lvY%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DjSEW4jxT5knInHusq6teAg%26_nc_ss%3D7b289%26oh%3D00_AQREKg8x92hCr8DZZhiVHNZQDze4KBEJPwqS6yqutdmB7w%26oe%3D6B037880&h=AUBabAkSCbGHx605wsac_852SZ_4zY44_iuz6xKl5pdjwAeC0PiGmnznGKwQ6l4ODNbcb0sn6IJQalolaC0OctXG5-mGp9y24ucphs81AREFvh7GbdIREFbn9mQR4JfuImq2itE_LPCoIQ) | [Niveles de volumen en INR](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-2.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F828939221_1081733358177980_6811734651913870898_n.csv%3F_nc_cat%3D104%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3D1gK9oqaUan0Q7kNvwEuZPVF%26_nc_oc%3DAdrXHdX2qeIA5VwXOTJVB-OlYCKYMRuj7XgGtyBa2W8jWcnLu67vi0ncUStd8Q1WEXI%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-2.xx%26_nc_gid%3DjSEW4jxT5knInHusq6teAg%26_nc_ss%3D7b289%26oh%3D00_AQQxYPZqEEu04Y-CH28G_hHjGaHaPvWFL-pKzxR2XpPtlA%26oe%3D6B039BE8&h=AUBabAkSCbGHx605wsac_852SZ_4zY44_iuz6xKl5pdjwAeC0PiGmnznGKwQ6l4ODNbcb0sn6IJQalolaC0OctXG5-mGp9y24ucphs81AREFvh7GbdIREFbn9mQR4JfuImq2itE_LPCoIQ) | [Tarifas y niveles de volumen en INR](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F830160569_4364654643849500_5602395147012590112_n.pdf%3F_nc_cat%3D100%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DXUn1LK4bnqcQ7kNvwEseW9y%26_nc_oc%3DAdoh5nDyJxXQuMYsBfjxGu8Lz2gvsC9HsioRHNKiagH0hYyh4jVkyhY6c2UniYnrtYI%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DjSEW4jxT5knInHusq6teAg%26_nc_ss%3D7b289%26oh%3D00_AQRvoW-s0ZB2Y3YZKEz9L0ZJpkmUeHk6s47QQzkJq_Gxzg%26oe%3D6B03A63C&h=AUBabAkSCbGHx605wsac_852SZ_4zY44_iuz6xKl5pdjwAeC0PiGmnznGKwQ6l4ODNbcb0sn6IJQalolaC0OctXG5-mGp9y24ucphs81AREFvh7GbdIREFbn9mQR4JfuImq2itE_LPCoIQ) |
| MXN | 1 de enero de 2026 | [Tarifas en MXN](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax7-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F830967389_4540205186195913_4590434858195177253_n.csv%3F_nc_cat%3D111%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3Dbp2zN4wdpnIQ7kNvwH-IH5S%26_nc_oc%3DAdo8gBAO8fHl1TPaLiDTTPyKNpQNjxe93Y_-JKGXvm3HfAr9F1ECwHW6wz3XmgS7wMA%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax7-1.xx%26_nc_gid%3DjSEW4jxT5knInHusq6teAg%26_nc_ss%3D7b289%26oh%3D00_AQSA_o3jyU-KMy-2hTmxU9Nerx0IgHMa0EZSyQAVyB8hog%26oe%3D6B039FC3&h=AUBabAkSCbGHx605wsac_852SZ_4zY44_iuz6xKl5pdjwAeC0PiGmnznGKwQ6l4ODNbcb0sn6IJQalolaC0OctXG5-mGp9y24ucphs81AREFvh7GbdIREFbn9mQR4JfuImq2itE_LPCoIQ) | [Niveles por volumen en MXN](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F830612861_1083956194236636_9141273041878337366_n.csv%3F_nc_cat%3D106%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DWHyGpJhsNnsQ7kNvwHZzetA%26_nc_oc%3DAdqCP1-P6GyNZgg7uysUuuBwR2WITMmrrDCHGIKfulEDQdSedAhd2TdvoEQNwKkvoBU%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DjSEW4jxT5knInHusq6teAg%26_nc_ss%3D7b289%26oh%3D00_AQTlkb0dTE_hLS6BJYLJQpqsC1j8as6pz4BgHZ4oji3cFA%26oe%3D6B037CB9&h=AUBabAkSCbGHx605wsac_852SZ_4zY44_iuz6xKl5pdjwAeC0PiGmnznGKwQ6l4ODNbcb0sn6IJQalolaC0OctXG5-mGp9y24ucphs81AREFvh7GbdIREFbn9mQR4JfuImq2itE_LPCoIQ) | [Tarifas y niveles por volumen en MXN](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F832818264_1081835024637449_8937940046145017581_n.pdf%3F_nc_cat%3D111%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DWNTMcoye5akQ7kNvwGJdGV0%26_nc_oc%3DAdpOHZa1f1OjecFmCyUDa8cQA2ph28irqqZqUpmt9_xjjiT9g1QF4k8cryLMP7PYiSI%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DjSEW4jxT5knInHusq6teAg%26_nc_ss%3D7b289%26oh%3D00_AQR-iKQpt0wqgYQS5SLSqx4qFPoMIeQkVBFgJ4icytwd4Q%26oe%3D6B038409&h=AUBabAkSCbGHx605wsac_852SZ_4zY44_iuz6xKl5pdjwAeC0PiGmnznGKwQ6l4ODNbcb0sn6IJQalolaC0OctXG5-mGp9y24ucphs81AREFvh7GbdIREFbn9mQR4JfuImq2itE_LPCoIQ) |
| MYR | 1 de abril de 2026 | [Tarifas en MYR](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F829459472_4312562915554138_5347302863598306308_n.csv%3F_nc_cat%3D106%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DQIV9mmNe19oQ7kNvwGQp304%26_nc_oc%3DAdrmwOdcyAELmEQX9K7kQqedlHPlmsAZlhjMh4SRQ7QXl5PLvxJ_aRB1m4vvky14Jvc%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DjSEW4jxT5knInHusq6teAg%26_nc_ss%3D7b289%26oh%3D00_AQTdeJkLJmU5m4VxH5oOZFRZLhMgQU55PIG7Yd1DYPU-zQ%26oe%3D6B03A1F5&h=AUBabAkSCbGHx605wsac_852SZ_4zY44_iuz6xKl5pdjwAeC0PiGmnznGKwQ6l4ODNbcb0sn6IJQalolaC0OctXG5-mGp9y24ucphs81AREFvh7GbdIREFbn9mQR4JfuImq2itE_LPCoIQ) | [Niveles por volumen en MYR](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax7-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F829340310_1088117980276431_2241806724073920111_n.csv%3F_nc_cat%3D102%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3Duu1ciEkWNbAQ7kNvwGjh4r8%26_nc_oc%3DAdrm4ce5lDUracGbPdOiPWTptJhL2Z_IcJIEn-uWt8glfTfIYdKhJroiKlN0O0qYe34%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax7-1.xx%26_nc_gid%3DjSEW4jxT5knInHusq6teAg%26_nc_ss%3D7b289%26oh%3D00_AQSoCsaIW1ESeBxRbFeW7N8KGvPZ7HpnZmE7c49ucEv0vw%26oe%3D6B037AC6&h=AUBabAkSCbGHx605wsac_852SZ_4zY44_iuz6xKl5pdjwAeC0PiGmnznGKwQ6l4ODNbcb0sn6IJQalolaC0OctXG5-mGp9y24ucphs81AREFvh7GbdIREFbn9mQR4JfuImq2itE_LPCoIQ) | [Tarifas y niveles de volumen en MYR](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F830695435_2936733966659954_20913827016043950_n.pdf%3F_nc_cat%3D109%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3D2Ur46qQwBQkQ7kNvwHbThbC%26_nc_oc%3DAdr9R0esJ-n4Pm5sYlNisYtWxTy48Y6B8H5iQONpfqdITKaL04HxEYBGK6AsWhIU0gE%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DjSEW4jxT5knInHusq6teAg%26_nc_ss%3D7b289%26oh%3D00_AQSx97Qa6IzE0ZFYZxc4UwzAm14k4noDLD-DZqFHKjCYCA%26oe%3D6B038CE1&h=AUBabAkSCbGHx605wsac_852SZ_4zY44_iuz6xKl5pdjwAeC0PiGmnznGKwQ6l4ODNbcb0sn6IJQalolaC0OctXG5-mGp9y24ucphs81AREFvh7GbdIREFbn9mQR4JfuImq2itE_LPCoIQ) |
| PEN | 1 de abril de 2026 | [Tarifas en PEN](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F831118726_1563455772189292_3875474049549378352_n.csv%3F_nc_cat%3D100%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DYWzQhyNpW0kQ7kNvwEg4p62%26_nc_oc%3DAdoCI-ATVGCUGe0nfi5X-QO-O9KiHhdVp-M2gWupCucZkaeKJerWHGh-KkF52UO9Vrw%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DjSEW4jxT5knInHusq6teAg%26_nc_ss%3D7b289%26oh%3D00_AQSndnRczwFsG_9vfbb5X_oam_F5tVG3n_ohGANFU6Afag%26oe%3D6B038963&h=AUBabAkSCbGHx605wsac_852SZ_4zY44_iuz6xKl5pdjwAeC0PiGmnznGKwQ6l4ODNbcb0sn6IJQalolaC0OctXG5-mGp9y24ucphs81AREFvh7GbdIREFbn9mQR4JfuImq2itE_LPCoIQ) | [Niveles por volumen en PEN](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax7-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F830160569_1639433087814083_8972753349680790804_n.csv%3F_nc_cat%3D105%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DQe9BmXrDfS0Q7kNvwH72J5t%26_nc_oc%3DAdowK8fWrZ7AJUErErmcZq4weZ5nZxG9fNBV6KTeAGIKkAaXuQaCcXh3fmKE4TyHe1U%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax7-1.xx%26_nc_gid%3DjSEW4jxT5knInHusq6teAg%26_nc_ss%3D7b289%26oh%3D00_AQRTqrSazZadlwG1h0h-xO6xVASj_1TyoiYuQPyjmB9r9Q%26oe%3D6B038603&h=AUBabAkSCbGHx605wsac_852SZ_4zY44_iuz6xKl5pdjwAeC0PiGmnznGKwQ6l4ODNbcb0sn6IJQalolaC0OctXG5-mGp9y24ucphs81AREFvh7GbdIREFbn9mQR4JfuImq2itE_LPCoIQ) | [Tarifas y niveles por volumen en PEN](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F829672204_1002965762820395_8354597356625525706_n.pdf%3F_nc_cat%3D106%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3D0csgat3k_dAQ7kNvwGLdyWa%26_nc_oc%3DAdrLrJHxWbd-MbBcu-zdIoJDjxfLseT1KzMoxQpRAiyo6PqL6wItvYH5_Vzkm9uncDs%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DjSEW4jxT5knInHusq6teAg%26_nc_ss%3D7b289%26oh%3D00_AQSz0DzWpJk4BiDnDQCPg13Dhuq75piEV8pDE8Rxgx0vcQ%26oe%3D6B038772&h=AUBabAkSCbGHx605wsac_852SZ_4zY44_iuz6xKl5pdjwAeC0PiGmnznGKwQ6l4ODNbcb0sn6IJQalolaC0OctXG5-mGp9y24ucphs81AREFvh7GbdIREFbn9mQR4JfuImq2itE_LPCoIQ) |
| SAR | 1 de abril de 2026 | [Tarifas en SAR](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F828598234_840337999135829_8964643964056011274_n.csv%3F_nc_cat%3D102%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3D9hzcDde7jQUQ7kNvwHjnqSC%26_nc_oc%3DAdpJl469ob7gqQXIzrNrynmE4O8TjBH0ONWLm6qaG8O49_B5XwtCtga-Rhkxl4oKUCk%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DjSEW4jxT5knInHusq6teAg%26_nc_ss%3D7b289%26oh%3D00_AQTMtJtTtuwmkMjqVq1jHPYxn85hrY44DSYxTDilALSu0Q%26oe%3D6B03AB7A&h=AUBabAkSCbGHx605wsac_852SZ_4zY44_iuz6xKl5pdjwAeC0PiGmnznGKwQ6l4ODNbcb0sn6IJQalolaC0OctXG5-mGp9y24ucphs81AREFvh7GbdIREFbn9mQR4JfuImq2itE_LPCoIQ) | [Niveles de volumen en SAR](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F829658471_1101547609037868_7830325607858264015_n.csv%3F_nc_cat%3D108%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DxuwZAoWTIGAQ7kNvwFj92Kx%26_nc_oc%3DAdrqNtGi4TqZx2SZXWihemtfO2zbZ4aSs5q3e6K9V5gKgxnp4z8H3LayvMGrlAsy8Oc%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DjSEW4jxT5knInHusq6teAg%26_nc_ss%3D7b289%26oh%3D00_AQQlFMwzDSylYVX-eWzeva_fPeKo6PkRjQntRezg-2pIVQ%26oe%3D6B03AB45&h=AUBabAkSCbGHx605wsac_852SZ_4zY44_iuz6xKl5pdjwAeC0PiGmnznGKwQ6l4ODNbcb0sn6IJQalolaC0OctXG5-mGp9y24ucphs81AREFvh7GbdIREFbn9mQR4JfuImq2itE_LPCoIQ) | [Tarifas y niveles por volumen en SAR](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-2.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F828895980_2323618741809185_6433162604758980479_n.pdf%3F_nc_cat%3D110%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3D9zo5NdQlJ_IQ7kNvwEv6siw%26_nc_oc%3DAdp9UDICA7gTNaCLYvLFJb-3D1b1QjZkp9gsZuQFjoOx_OAs3Bckib0EsSxbvWiyCVk%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-2.xx%26_nc_gid%3DjSEW4jxT5knInHusq6teAg%26_nc_ss%3D7b289%26oh%3D00_AQQCmr16crB-mdlt0oOmBU0Of8fwUHZD32mWpXYN_ImyoQ%26oe%3D6B03984B&h=AUBabAkSCbGHx605wsac_852SZ_4zY44_iuz6xKl5pdjwAeC0PiGmnznGKwQ6l4ODNbcb0sn6IJQalolaC0OctXG5-mGp9y24ucphs81AREFvh7GbdIREFbn9mQR4JfuImq2itE_LPCoIQ) |
| SGD | 1 de abril de 2026 | [Tarifas en SGD](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-2.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F828895985_4476907829250752_8363911455886907179_n.csv%3F_nc_cat%3D109%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3D3eHyFAIB-c8Q7kNvwHkrYb8%26_nc_oc%3DAdpox3MT_RdQRaBjw8qVByid7Xzt6wkhfmRHHTpLVd3gl8ceOCR5F7xbZVBGchdJw4o%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-2.xx%26_nc_gid%3DjSEW4jxT5knInHusq6teAg%26_nc_ss%3D7b289%26oh%3D00_AQRkqUE-EJL9fRnjS0qvNr2J4BwKZQN5UHP1qyW0BmAfEQ%26oe%3D6B0379EA&h=AUBabAkSCbGHx605wsac_852SZ_4zY44_iuz6xKl5pdjwAeC0PiGmnznGKwQ6l4ODNbcb0sn6IJQalolaC0OctXG5-mGp9y24ucphs81AREFvh7GbdIREFbn9mQR4JfuImq2itE_LPCoIQ) | [Niveles de volumen en SGD](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-2.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F829973266_3144291539235468_700898932936568124_n.csv%3F_nc_cat%3D107%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DpGU7paL38JgQ7kNvwGaBef0%26_nc_oc%3DAdoLHEtuGTz_lSJM9NDyuStu93Q15maU8ZP1UZeQmHm-7PjCkWigZwVyIOfxxeje7UE%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-2.xx%26_nc_gid%3DjSEW4jxT5knInHusq6teAg%26_nc_ss%3D7b289%26oh%3D00_AQSHgR4kbXHQH8G07mR325VcMPTioEXx4819o1dICxGSGA%26oe%3D6B039FAA&h=AUBabAkSCbGHx605wsac_852SZ_4zY44_iuz6xKl5pdjwAeC0PiGmnznGKwQ6l4ODNbcb0sn6IJQalolaC0OctXG5-mGp9y24ucphs81AREFvh7GbdIREFbn9mQR4JfuImq2itE_LPCoIQ) | [Tarifas y niveles de volumen en SGD](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F829874382_1675077471012271_2126054047823455600_n.pdf%3F_nc_cat%3D101%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3Dq6yk7HJLaTUQ7kNvwGPJfKd%26_nc_oc%3DAdpvTMGEShdgQjMv4OsrN7xcK4_TTIA2CrY7ucaP0a7Aw5mKSOoIDuQzCK9fUDNjG90%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DjSEW4jxT5knInHusq6teAg%26_nc_ss%3D7b289%26oh%3D00_AQSTHksg6QNmXU-tw0HDxxvOAp6ne9lRThJubi2IemzfBA%26oe%3D6B038988&h=AUBabAkSCbGHx605wsac_852SZ_4zY44_iuz6xKl5pdjwAeC0PiGmnznGKwQ6l4ODNbcb0sn6IJQalolaC0OctXG5-mGp9y24ucphs81AREFvh7GbdIREFbn9mQR4JfuImq2itE_LPCoIQ) |

### Divisas

A partir del 1 de julio de 2026: Meta tiene 16 divisas activadas en la plataforma de WhatsApp Business, después de haber incorporado 10 divisas más en 2026, como se indica en la tabla anterior. La selección de la divisa es parte del proceso de creación de la cuenta de mensajes. Una vez seleccionada, no se puede cambiar. Las empresas pueden aprovechar nuestras [API de migración de divisas](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/change-billing-currency) para elegir con mayor facilidad una divisa diferente.

### Comparación entre Meta Business Agent y los mensajes de servicio

A continuación, se muestra una comparación en paralelo del costo esperado para enviar 10.000 mensajes impulsados por IA en respuesta a usuarios de Brasil a través de modelos de IA de alta complejidad frente a Meta Business Agent. Las estimaciones de soluciones de IA de terceros se basan en información y puntos de referencia de acceso público.

| Categoría de mensaje | Servicio | Meta Business Agent |
| --- | --- | --- |
| **Rendimiento del agente de IA** | Mayor complejidad | Mayor complejidad |
| **Costo de agente de IA** | **~9 ¢** por mensaje<br>(estimación del costo de terceros) | **~4-5 ¢** por mensaje<br>2,00 USD/1M tokens<br>x ~25.000 tokens<br>(estimación) |
| **Entrega de mensajes** 1 | **0,68 ¢** por mensaje1 |
| **Total** | **~9-10 ¢** por mensaje | **~4-5 ¢** por mensaje |
| **Total para 10.000 mensajes** | **~ $968** | **~ $400 - $500** |
| 1 Con base en la [tarifa actual](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/?locale=es_LA#rate-cards-and-volume-tiers) de Meta para mensajes de utilidad y autenticación para usuarios de Brasil. |

Además, el precio por mensaje de Meta Business Agent puede variar según la complejidad, en línea con las normas del sector. En la siguiente tabla, se muestran ejemplos de interacciones impulsadas por Meta Business Agent y su costo estimado.

|     |     |     |     |     |
| --- | --- | --- | --- | --- |
| **Tipo de interacción** | **Ejemplo de mensaje de usuario** | **\# mensajes al usuario en la interacción** | **Tokens consumidos** | **Est. Costo del Meta Business Agent** |
| _Consulta simple_ | "¿A qué hora abren?" | 4 | ~80.000 → ~20.000/mssg | ~ 16-20 ¢ |
| _Interacción compleja_ | "No puedo pasar del paso 3 de este montaje. ¿Me ayudas?" | 10 | ~250.000 → ~25.000/mssg | ~ 40 - 50 ¢ |

## Cuándo Meta puede actualizar los precios

### Calendario de precios

En septiembre de 2025, Meta publicó un calendario de precios para proporcionar una guía clara y futura que permita a las empresas planificar y prepararse mejor para las actualizaciones de precios:

- Meta puede actualizar los precios solo el primer día de cada trimestre, es decir, hasta cuatro veces al año: el 1 de enero, el 1 de abril, el 1 de julio y/o el 1 de octubre.
- Meta proporcionará un aviso con anticipación que se adapte mejor al esfuerzo que requiere la implementación de los diferentes tipos de actualizaciones, como se muestra debajo:

|     |     |     |
| --- | --- | --- |
| **Tipo de actualización de precios** | **Ejemplos** | **Aviso anticipado mínimo** |
| **Actualización de la hoja de tarifas** | Actualizar la tarifa de una categoría para un mercado determinado<br>Actualización de los niveles de volumen de una categoría para un mercado determinado (solo mensajes de utilidad y autenticación)<br>Se traslada un mercado de una [región de precios](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/?locale=es_LA#pricing-regions-on-the-rate-card-country-calling-codes) (por ejemplo, "Otro") a otro O a ser independiente en la hoja de tarifas | 1 mes |
| **Complemento del modelo de precios** | El 1 de julio de 2025, se introdujeron nuevos [niveles de volumen](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/?locale=es_LA#volume-tiers-for-utility-and-authentication-messages) para mensajes de utilidad y autenticación | 3 meses |
| **Cambio de modelo de precios** | El 1 de julio de 2025, se actualizó nuestro modelo de precios de un precio basado en conversaciones a un precio por mensaje | 6 meses |

## Cuándo Meta _no_ cobra

En dos instancias, Meta _no_ cobra por el mensaje que una empresa entrega a un usuario de WhatsApp:

- _En el_ [intervalo de punto de entrada gratuito](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/?locale=es_LA#free-entry-point-window-fep): en este intervalo, Meta _no_ cobra por mensajes de marketing, utilidad, autenticación o servicio. Los mensajes de Meta Business Agent siguen cobrándose.
- _En los_ [primeros 1.000 mensajes de servicio de cada mes](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/?locale=es_LA#free-tier-of-monthly-service-messages): por cada número de teléfono de empresa, Meta ofrece 1.000 mensajes de servicio gratuitos al mes, que no se acumulan, sino que se reinician todos los meses. Por lo tanto, Meta solo cobra a partir del mensaje de servicio 1.001 para cada número de teléfono del negocio.

Además, como se mencionó anteriormente, Meta no cobra por los mensajes de un usuario de WhatsApp a una empresa.

## Formas en las que Meta proporciona valor a través de los precios

### Intervalo gratuito desde punto de entrada (FEP)

Si un usuario de WhatsApp te envía un mensaje a través de un anuncio de clic a WhatsApp (CTWA) usando un dispositivo que ejecuta nuestra app para Android o iOS (dado que nuestras apps web y de escritorio no son compatibles):

1. Se abre un [intervalo de servicio de atención al cliente](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/send-messages#customer-service-windows).
2. Si respondes dentro del [intervalo de servicio de atención al cliente](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/?locale=es_LA#customer-service-window-csw) con un mensaje de marketing, utilidad, autenticación o servicio:

   - Ese mensaje _no_ se cobra y abre un intervalo gratuito desde punto de acceso (FEP), a partir del momento en que respondes.
   - El intervalo FEP puede permanecer abierto hasta 7 días.
   - Mientras está abierto, Meta _no_ cobra por mensajes de marketing, utilidad, autenticación o servicio. Meta sigue cobrando por los mensajes de Meta Business Agent dentro del intervalo FEP.

En el siguiente ejemplo, todos los mensajes de la empresa al usuario se cobran _no_, porque se inició el intervalo FEP o los mensajes se enviaron durante su vigencia.

|     |     |     |     |     |
| --- | --- | --- | --- | --- |
| **Contenido del mensaje** | **Remitente** | **Tipo de mensaje** | **Categoría de mensaje** | **Cargos incurridos** |
| Mensajes de usuario de un anuncio de clic a WhatsApp:<br>"¿Tienes esto en blanco?" | Usuario | – | – | – |
| [Mensaje con secuencia de contenido multimedia interactivo](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/interactive-media-carousel-messages/) para mostrar los colores disponibles de ese producto | Comerciales | Código de idioma y configuración regional | Analista de | _Sin cargo_<br>_Abre la ventana FEP_ |
| "¿Tienes este producto en tamaño pequeño?" | Usuario | – | – | – |
| El representante del servicio de atención al cliente responde la pregunta del usuario | Comerciales | Sin plantilla | Servicio | _No se cobra_ en el intervalo FEP abierto |
| Confirmación de pedido | Comerciales | Código de idioma y configuración regional | Utilidad | _No se cobra durante el intervalo FEP abierto_ |
|  |  |  | **Cargos totales** | **0 cargos** |

#### Intervalos de puntos de entrada gratuitos con varias cuentas de mensajes

Al igual que con los intervalos del servicio de atención al cliente, se realiza un seguimiento del intervalo de los puntos de acceso gratuitos del par de usuarios de WhatsApp y la empresa, no de una cuenta de mensajes individual. Cuando varias cuentas de mensajes envían mensajes con el mismo número de teléfono del negocio, todas comparten el mismo intervalo FEP:

- Cualquier cuenta de mensajería que envíe mensajes con ese número de teléfono puede enviar mensajes gratuitos mientras el intervalo FEP esté abierto.
- La cuenta de mensajes que financió el anuncio de clic a WhatsApp no obtiene el uso exclusivo del intervalo.
- Si una cuenta de mensajes diferente responde al usuario de WhatsApp que la cuenta que financió el anuncio, los mensajes siguen siendo gratuitos mientras el intervalo está abierto.

### Nivel gratuito de mensajes de servicio mensuales

Esto solo se aplica a los mensajes de servicio a partir de las 00:00 de la zona horaria de la cuenta de mensajes del 1 de octubre de 2026.

Como Meta volvió a cobrar por los mensajes de servicio, proporciona a cada número de teléfono del negocio un nivel gratuito de 1.000 mensajes de servicio por mes.

- Cada número de teléfono del negocio tiene un nivel gratuito de 1.000 mensajes de servicio entregados por mes. Meta cobra a partir del mensaje de servicio 1.001 por mes, después de haber usado el nivel gratuito.
- Los mensajes de servicio que no se usan en el nivel gratuito no se transfieren al siguiente mes. El nivel gratuito se restablece todos los meses para cada número de teléfono del negocio (por ejemplo, 1.000 mensajes en octubre sin acumulación; 1.000 en noviembre sin acumulación). Este restablecimiento se realiza a las 00:00 h según la zona horaria de la cuenta de mensajes.
- Si las empresas no tienen un método de pago para sus cuentas de mensajes, Meta entregará mensajes de servicio dentro del nivel gratuito, pero _no_ los entregará después de que se haya usado el nivel gratuito. Para garantizar la continuidad de los mensajes de servicio a partir del 1 de octubre de 2026, asegúrate de tener un método de pago en [Centro de facturación⁠](https://business.facebook.com/latest/billing_hub/).

Cuando Meta comience a cobrar, a partir del mensaje de servicio 1.001 cada mes, el tipo de precio (`<PRICING_TYPE>`) en el objeto de precios de los webhooks de estado [de los mensajes](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/messages/status) con una categoría de precio (`<PRICING_CATEGORY>`) del servicio cambiará de `free_customer_service` a `regular`, como se detalla a continuación:

| Qué mensajes de servicio | Hasta el 30, 2026 | A partir del 1 de octubre de 2026 |
| --- | --- | --- |
| `type` | Carga completa. | `type` | Carga completa. |
| --- | --- | --- | --- |
| Mensajes de servicio en el nivel gratuito, por número de teléfono del negocio | `free_customer_service` | **No** | `free_customer_service` | **No** |
| Mensajes de servicio después de haber usado el cupo de mensajes gratuitos por número de teléfono del negocio | `free_customer_service` | **No** | `regular` | **Sí** |

**Mensajes de servicio en el nivel mensual gratuito**: por un mensaje de servicio entregado mientras el número de teléfono del negocio se encuentra en el nivel gratuito:

```
"pricing": {
  "billable": false,
  "pricing_model": "PMP",
  "type": "free_customer_service",
  "category": "service"
}
```

**Mensaje de servicio que se cobra**: por un mensaje de servicio entregado _después_ de que se haya usado el nivel gratuito del número de teléfono del negocio:

```
"pricing": {
  "billable": true,
  "pricing_model": "PMP",
  "type": "regular",
  "category": "service"
}
```

### Niveles de volumen para mensajes de utilidad y autenticación

Los niveles de volumen solo se aplican a los mensajes de utilidad y autenticación.

Las empresas pueden acceder a tarifas de utilidad y autenticación más bajas en función del número de mensajes que envían en un mes, según la categoría de mercado.

#### Acumulación por nivel

- Los mensajes se agregan en el nivel del portfolio comercial, en todas las cuentas de mensajes que posee el portfolio. Para determinar las tarifas de nivel que se pueden aplicar en un mes dado para un par categoría-mercado dado, Meta agrega los mensajes de todas las cuentas de mensajes de un portfolio comercial de cada par de mercado y categoría (p. ej., Brasil-autenticación, Brasil-utilidad, India-autenticación, etc.).
- Solo los mensajes que se cobran se tienen en cuenta para determinar el nivel. Por lo tanto, los mensajes de utilidad o autenticación que se envían en un intervalo gratuito desde punto de acceso _no_ se tienen en cuenta para los niveles de volumen.
- Únicamente Meta determinará los niveles de volumen. Todos los datos estadísticos son aproximados debido a leves variaciones en el procesamiento de datos. No se debe depender de manera indebida de los datos estadísticos.

#### Cómo funcionan los niveles de volumen

- Los niveles son específicos del par de mercado y categoría: los niveles de volumen se alinean con nuestras hojas de tarifas y difieren según el mercado (por ejemplo, Brasil o el resto de Latinoamérica) y la categoría (utilidad, autenticación).
- Las tarifas son específicas del nivel: cuando una empresa envía suficientes mensajes en un par de mercado y categoría dado para alcanzar el siguiente nivel, desbloquea la tarifa del siguiente nivel, específicamente para los mensajes en ese nivel. Esta tarifa se aplica a todas sus cuentas de mensajes.
- Los niveles se restablecen cada mes: cuando comienza el siguiente mes (00:00, zona horaria de la cuenta de mensajes), el conteo de mensajes se restablece a 0 y las empresas comienzan a acumular mensajes correspondientes a ese mes.

#### Ejemplos de niveles de volumen

La siguiente tabla es ilustrativa y solo destaca la dinámica de los niveles de volumen. Consulta nuestras [hojas de tarifas](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/?locale=es_LA#rate-cards-and-volume-tiers) para obtener información sobre las tarifas cobradas.

|     |     |     |     |     |
| --- | --- | --- | --- | --- |
| **India x mensajes de autenticación** (mercado específico x categoría de mensaje) |
| **Mensajes por mes** | **Qué cobra Meta** (ejemplo) | **Cómo funciona** |
| **De** | **A** | **Porcentaje** | **vs. Tarifa de lista** |
| 0 | A | Tarifa de lista | 0% | Los primeros A mensajes se cobran con la tarifa de la lista |
| A + 1 | B | Tarifa de nivel 1 | – 5% | Solo los mensajes A+1 a B se cobran con la tarifa del nivel 1. |
| B + 1 | C | Tarifa de nivel 2 | – 10% | Solo los mensajes B+1 a C se cobran con la tarifa del nivel 2. |
| C + 1 | ∞ | Tarifa del nivel 3 | – 15% | Solo los mensajes C+1 en adelante se cobran con la tarifa de nivel 3. |

A continuación, te mostramos varios ejemplos para destacar cómo funcionan los niveles y qué se cobra en un mes determinado, para un mercado y una categoría determinados. Estos ejemplos remiten al cuadro ilustrativo presentado previamente:

- _Ejemplo 1: a una empresa que envía un total de B mensajes de autenticación en un mes a la India se le cobra:_
  - La tarifa de lista por los primeros A mensajes.
  - La tarifa de nivel 1 por los mensajes A+1 a B.
  - Cobro total del mes = tarifa por nivel 𝗑 mensajes en cada nivel.
- _Ejemplo 2: una empresa a la que se empiezan a cobrar nuestras tarifas de autenticación internacional el 15 de cada mes:_
  - Del día 1 al 14 de ese mes: se aplican los niveles de volumen en la tarifa de autenticación.
  - Del día 15 en adelante: se aplican niveles de volumen en la tarifa internacional de autenticación y los mensajes siguen acumulándose en ese mes. Por ejemplo, si un negocio ya alcanzó el nivel 2, se le cobrará la tarifa internacional de autenticación del nivel 2.

- _Ejemplo 3: Una empresa tiene 3 cuentas de mensajes que envían mensajes de autenticación a la India. Para la cuenta de mensajes A, todavía es 31 de julio según su zona horaria. Para las cuentas de mensajes B y C, ya es 1 de agosto según su zona horaria. En julio, a la empresa ya se le cobra el nivel de tarifas 1._
  - El portfolio comercial acumulará cargos por los niveles de julio (mediante la cuenta de mensajes A) y agosto (mediante las cuentas de mensajes B y C) durante un período de tiempo.
  - La empresa puede alcanzar el siguiente nivel para julio mediante la cuenta de mensajes A. Si eso sucede, los mensajes del resto de julio de la cuenta de mensajes A se cobrarán con la tarifa de nivel 2.
- _Ejemplo 4: una empresa tiene 3 cuentas de mensajes, integradas entre 2 socios. El proveedor 1 envía los primeros B mensajes en un mes dado y el proveedor 2 comienza a enviar mensajes a partir de cuando la empresa está en el tercer nivel. La empresa no envía suficientes mensajes ese mes para alcanzar el siguiente nivel. Qué cobra Meta a cada proveedor:_
  - Proveedor 1: tarifa de la lista para A mensajes, luego, tarifa del nivel 1 de A+1 a B y tarifa del nivel 2 de B+1 a C.
  - Proveedor 2: tarifa de nivel 2 en todos sus mensajes.

#### Webhooks por nivel

A partir del 1 de octubre de 2025, se activará un webhook [`account_update`](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/account_update) con `event` configurado en `VOLUME_BASED_PRICING_TIER_UPDATE` cuando tu cuenta de mensajes alcance un nuevo nivel de volumen en cualquier mercado en un mes determinado. Esto complementa nuestro punto de conexión [`pricing_analytics`](https://developers.facebook.com/documentation/business-messaging/whatsapp/analytics#pricing-analytics), que continuará proporcionando el progreso de nivel mensual e información de nivel sobre los mensajes entregados.

Ejemplo de webhook:

```
{
  "object": "whatsapp_business_account",
  "entry": [\
    {\
      "id": "102290129340398",\
      "time": 1743451903,\
      "changes": [\
        {\
          "value": {\
            "volume_tier_info": {\
              "tier_update_time": 1743451903,\
              "pricing_category": "UTILITY",\
              "tier": "25000001:50000000",\
              "effective_month": "2025-11",\
              "region": "India"\
            },\
            "event": "VOLUME_BASED_PRICING_TIER_UPDATE"\
          },\
          "field": "account_update"\
        }\
      ]\
    }\
  ]
}
```

- `tier_update_time` indica cuando tu cuenta de mensajes alcanzó un nivel de volumen más alto (marca de tiempo de Unix).
- `pricing_category` indica la categoría de plantilla (`UTILITY` o `AUTHENTICATION`) a la que aplica la tarifa del nuevo nivel de volumen.
- `tier` indica los límites inferiores y superiores del nuevo nivel de volumen.
- `effective_month` indica el mes a partir del cual está vigente la tarifa del nuevo nivel de volumen.
- `region` indica el país/región del usuario de WhatsApp al que se aplica la tarifa del nuevo nivel de volumen.

Ten en cuenta que es posible que se activen varios webhooks [`account_update`](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/account_update) que describan el mismo evento de cambio de nivel. En estos casos, usa el webhook con la marca de tiempo Unix `tier_update_time` más pequeña como el webhook oficial.

#### Análisis por nivel

Puedes obtener [información por nivel de volumen](https://developers.facebook.com/documentation/business-messaging/whatsapp/analytics#volume-tier-information) mediante el [análisis de precios](https://developers.facebook.com/documentation/business-messaging/whatsapp/analytics#pricing-analytics).

## Otras mecánicas de precios

### Intervalo de servicio de atención al cliente (CSW)

Cuando un usuario de WhatsApp te envía mensajes o [te llama](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/pricing#how-calling-changes-the-24-hour-customer-service-window), se inicia un temporizador de 24 horas denominado _intervalo de servicio de atención al cliente_. Si el usuario vuelve a enviarte un mensaje o llamarte antes de que finalice el temporizador, este se restablece a 24 horas. Las empresas solo pueden enviar mensajes sin plantilla a los usuarios cuando este intervalo está abierto. Si no está abierto, las empresas solo pueden enviar mensajes de plantilla para comunicarse con los usuarios.

Recuerda que solo puedes enviar mensajes a los usuarios de WhatsApp que aceptaron recibir tus mensajes. Obtén más información sobre [intervalos de servicio de atención al cliente](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/send-messages#customer-service-windows).

### Tarifas de autenticación internacional

Algunos mercados tienen tarifas internacionales de autenticación. Nuestras [hojas de tarifas](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/?locale=es_LA#rate-cards-and-volume-tiers) reflejan esas tarifas en los mercados en los que se aplican. Consulta [Tarifas internacionales de autenticación](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/authentication-international-rates) para obtener información acerca de estas tarifas y cómo pueden afectar a tu negocio.

### Regiones de precios en la hoja de tarifas (códigos de llamadas de países)

Los cargos por categoría de mensaje varían según el código de llamada del país del número de teléfono de WhatsApp del destinatario ("mercado"). La siguiente tabla muestra cómo Meta asigna códigos de llamadas de países y códigos de país ISO 3166 Alpha-2 a países o regiones. Si un país no figura a continuación, se asigna a "Otros".

- **Independiente en las hojas de tarifas**: 39 mercados

  - Argentina (AR): 54
  - Bangladesh (BD): 880
  - Brasil (BR) - 55
  - Chile (CL): 56
  - Colombia (CO): 57
  - Egipto (EG): 20
  - Francia (FR): 33
  - Alemania (DE): 49
  - Hong Kong (HK): 852
  - Hungría (HU): 36
  - India (IN): 91
  - Indonesia (ID): 62
  - Israel (IL): 972
  - Irak (IQ): 964
  - Italia (IT): 39
  - Kazajistán (KZ): 7
  - Kuwait (KW): 965
  - Malasia (MY): 60
  - México (MX): 52
  - Marruecos (MA): 212
  - Nepal (NP): 977
  - Países Bajos (NL): 31
  - Nigeria (NG): 234
  - Omán (OM) - 968
  - Pakistán (PK): 92
  - Perú (PE): 51
  - Polonia (PL): 48
  - Qatar (QA): 974
  - Rumania (RO): 40
  - Rusia (RU) - 7
  - Arabia Saudita (SA): 966
  - Singapur (SG): 65
  - Sri Lanka (LK): 94
  - Sudáfrica (ZA): 27
  - España (ES): 34
  - Turquía (TR): 90
  - Ucrania (UA): 380
  - Emiratos Árabes Unidos (AE): 971
  - Reino Unido (GB): 44
- **Cobro basado en tarifas regionales**: 8 regiones de precios

  - **América del Norte: 2 mercados**
    - Canadá (CA): 1
    - Estados Unidos (EE. UU.): 1
  - **Resto de África: 40 mercados**
    - Argelia (DZ): 213
    - Angola (AO): 244
    - Benín (BJ): 229
    - Botsuana (BW): 267
    - Burkina Faso (BF): 226
    - Burundi (BI): 257
    - Camerún (CM): 237
    - Chad (TD): 235
    - República del Congo (CG): 242
    - Eritrea (ER): 291
    - Etiopía (ET): 251
    - Gabón (GA): 241
    - Gambia (GM): 220
    - Ghana (GH): 233
    - Guinea-Bisáu (GW): 245
    - Costa de Marfil (CI) - 225
    - Kenia (KE): 254
    - Lesoto (LS): 266
    - Liberia (LR): 231
    - Libia (LY): 218
    - Madagascar (MG): 261
    - Malaui (MW): 265
    - Mali (ML) - 223
    - Mauritania (MR): 222
    - Mozambique (MZ) - 258
    - Namibia (NA): 264
    - Níger (NE): 227
    - Ruanda (RW): 250
    - Senegal (SN): 221
    - Sierra Leona (SL): 232
    - Somalia (SO): 252
    - Sudán del Sur (SS): 211
    - Sudán (SD): 249
    - Suazilandia (SZ): 268
    - Tanzania (TZ): 255
    - Togo (TG): 228
    - Túnez (TN): 216
    - Uganda (UG): 256
    - Zambia (ZM): 260
    - Zimbabue (ZW): 263
  - **Resto de Asia-Pacífico: 16 mercados**
    - Afganistán (AF) - 93
    - Australia (AU): 61
    - Camboya (KH): 855
    - China (CN): 86
    - Japón (JP): 81
    - Laos (LA): 856
    - Mongolia (MN): 976
    - Nueva Zelanda (NZ): 64
    - Papúa Nueva Guinea (PG): 675
    - Filipinas (PH): 63
    - Taiwán (TW): 886
    - Tayikistán (TJ): 992
    - Tailandia (TH): 66
    - Turkmenistán (TM): 993
    - Uzbekistán (UZ): 998
    - Vietnam (VN): 84
  - **Resto de Europa Central y Oriental: 16 mercados**
    - Albania (AL): 355
    - Armenia (AM): 374
    - Azerbaiyán (AZ): 994
    - Bielorrusia (BY): 375
    - Bulgaria (BG): 359
    - Croacia (HR): 385
    - República Checa (CZ): 420
    - Georgia (GE): 995
    - Grecia (GR): 30
    - Letonia (LV) - 371
    - Lituania (LT) - 370
    - Moldavia (MD) - 373
    - Macedonia del Norte (MK): 389
    - Serbia (RS): 381
    - Eslovaquia (SK): 421
    - Eslovenia (SI): 386
  - **Resto de Europa Occidental: 9 mercados**
    - Austria (AT) - 43
    - Bélgica (BE): 32
    - Dinamarca (DK): 45
    - Finlandia (FI): 358
    - Irlanda (IE): 353
    - Noruega (NO): 47
    - Portugal (PT): 351
    - Suecia (SE): 46
    - Suiza (CH): 41
  - **Resto de Latinoamérica: 15 mercados**
    - Bolivia (BO): 591
    - Costa Rica (CR): 506
    - República Dominicana (DO): 1 (809, 829, 849)
    - Ecuador (EC): 593
    - El Salvador (SV): 503
    - Guatemala (GT): 502
    - Haití (HT) - 509
    - Honduras (HN): 504
    - Jamaica (JM): 1 (658, 876)
    - Nicaragua (NI): 505
    - Panamá (PA): 507
    - Paraguay (PY): 595
    - Puerto Rico (PR): 1 (787, 939)
    - Uruguay (UY): 598
    - Venezuela (VE): 58
  - **Resto de Medio Oriente: 4 mercados**
    - Baréin (BH): 973
    - Jordania (JO): 962
    - Líbano (LB): 961
    - Yemen (YE): 967
  - **Otros: todos los demás mercados**

## Actualizaciones anteriores de precios y tarifas

### Continuas

En esta sección, se describen las actualizaciones de precios o facturación de la plataforma de WhatsApp Business.

#### Localización de facturación para Brasil

En Brasil, la implementación gradual comenzó según lo previsto el 1 de julio de 2026. A partir del 16 de julio de 2026, todos los proveedores de soluciones y las empresas directamente integradas que cumplan los requisitos podrán crear nuevas cuentas de mensajes en BRL.

- A partir del 1 de julio de 2026 a las 9:00 PT, solo los proveedores de soluciones y las empresas directamente integradas cuyo país de venta sea Brasil en el [centro de facturación⁠](https://business.facebook.com/billing_hub/legal_entities) (clientes que cumplan los requisitos) podrán crear nuevas cuentas de mensajes en BRL (reales brasileños). Obtén más información sobre [la localización de la facturación para Brasil⁠](https://www.facebook.com/business/help/4344414845795884).
- Las tarifas por mensaje en BRL se publican en nuestras [hojas de tarifas y niveles de volumen](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/?locale=es_LA#rate-cards-and-volume-tiers). Los cargos de cualquier cuenta de mensajes en BRL serán facturados en BRL por la entidad local de Meta en Brasil, Facebook Brasil.
- Como recordatorio, los clientes que cumplan los requisitos deben asegurarse de que todas las cuentas de mensajes de su portfolio comercial se migren a BRL **antes del 30 de junio de 2027** para evitar interrupciones, ya que, a partir del 1 de julio de 2027, Meta dejará de entregar los mensajes de las cuentas de mensajes que no sean de BRL de los clientes que cumplan los requisitos. Para que este proceso de migración sea más fácil y rápido, usa la [API de migración de divisas](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/change-billing-currency), que estará disponible a partir del 1 de junio de 2026.

#### Localización de facturación para la India

- La localización de la facturación se lanzó el 1 de enero de 2026 para proveedores de soluciones y empresas directamente integradas cuyo país de venta es la India en [Centro de facturación⁠](https://business.facebook.com/billing_hub/legal_entities) (clientes elegibles). Obtén más información sobre [la localización de la facturación en la India⁠](https://www.facebook.com/business/help/2301408543603167).
- Los clientes que cumplan los requisitos deben asegurarse de que todas las cuentas de mensajes de su portfolio comercial se migren a la divisa INR **antes del 31 de diciembre de 2026** para evitar interrupciones, ya que, a partir del 1 de enero de 2027, Meta dejará de entregar los mensajes de las cuentas de mensajes de clientes que cumplan los requisitos que no tengan la divisa INR. Para que este proceso de migración sea más fácil y rápido, usa la [API de migración de divisas](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/change-billing-currency), que estará disponible a partir del 1 de junio de 2026.

### Actualizaciones anteriores

En esta sección, se describen las actualizaciones de precios o facturación de la plataforma de WhatsApp Business de los últimos 12 meses.

#### Fecha de entrada en vigencia: 1 de octubre de 2026

##### 1\. Cobrar por mensajes que antes eran gratuitos

En el caso de los proveedores de soluciones o las empresas directamente integradas que no tengan un método de pago registrado antes del 30 de septiembre de 2026, Meta dejará de entregar mensajes de servicio a partir del 1 de octubre de 2026, cuando comiencen a aplicarse cargos. Para evitar interrupciones en tus mensajes de servicio, [agrega un método de pago⁠](https://business.facebook.com/latest/billing_hub/payment_methods/) en tus cuentas de mensajes antes del 30 de septiembre de 2026.

Meta volvió a cobrar por cada mensaje, los mensajes que antes eran gratuitos:

- Los mensajes de servicio, que pasaron a ser gratuitos a partir del 1 de noviembre de 2024. La forma en que Meta cobra por estos mensajes se detalla [arriba](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/?locale=es_LA#charges-by-message-category). Además, Meta introdujo un [nivel mensual gratuito](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/?locale=es_LA#free-tier-of-monthly-service-messages) de mensajes de servicio por número de teléfono de empresa.
- Los mensajes de utilidad que se envían como respuesta a los usuarios (por lo tanto, en un [intervalo de servicio de atención al cliente](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/?locale=es_LA#customer-service-window-csw) abierto) pasaron a ser gratuitos a partir del 1 de julio de 2025. La forma en que Meta cobra por estos mensajes se detalla [arriba](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/?locale=es_LA#charges-by-message-category). En el caso de los mensajes con una categoría de precio (`<PRICING_CATEGORY>`) de utilidad que se envían en un [intervalo de servicio de atención al cliente](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/?locale=es_LA#customer-service-window-csw) abierto, el tipo de precio (`<PRICING_TYPE>`) en el objeto de precio de los webhooks de mensajes de estado  cambió de `free_customer_service` a `regular` a partir del 1 de octubre de 2026.

##### 2\. 9 de octubre de 2023 Actualizaciones de las hojas de tarifas 2026

Meta actualizó 40 tarifas, que se resumen en la tabla que figura a continuación:

- _Se trasladaron mercados fuera de su respectiva región "Resto de" para que aparezcan en la hoja de tarifas_: 9 mercados.

  - En todas las categorías de mensajes: hasta el 30 de septiembre de 2026, los mensajes a los usuarios de estos mercados se cobraban según las tarifas regionales correspondientes (por ejemplo, "Resto de Medio Oriente" para Kuwait). Estos mercados se quitaron de la lista de precios de las tarifas regionales para que aparezcan en las hojas de tarifas con los precios específicos de cada mercado.
  - En el caso de los mensajes de utilidad y autenticación, los niveles de volumen pasaron a ser específicos de cada mercado. Por ejemplo, los mensajes que las empresas envían a los usuarios en Kuwait a/ ya no se contarán en los niveles de volumen de "Resto de Medio Oriente" y, en cambio, b/ se contarán en los niveles de volumen de Kuwait.

| Elemento de precios | Hasta el 30, 2026 | A partir del 1 de octubre de 2026 |
| --- | --- | --- |
| Tasa cobrada | Tarifa de la región de precios "Resto de" correspondiente | Tasa de mercado independiente recientemente |
| Acumulación de niveles de volumen | Hacia los niveles de volumen de la región de precios "Resto de". | Hacia los niveles de volumen específicos del mercado independiente nuevo |
| Ejemplo | A Marruecos se le cobraba la tarifa de "Resto de África".<br>Los mensajes a usuarios en Marruecos se contabilizaron en los niveles de volumen de "Resto de África". | Se le cobra a Marruecos su tarifa.<br>Los mensajes a los usuarios de Marruecos se contabilizan para los niveles de volumen de Marruecos. |

- _Marketing_: 7 mercados, con 7 aumentos y 0 disminuciones.
- _Utilidad, autenticación_: 12 mercados, con 8 aumentos y 4 disminuciones.
- _Autenticación internacional_: 9 mercados con nuevas tarifas (consulta la sección 3 a continuación).

| Fecha de entrada en vigencia | Mercado | Categoría | Cambio en la tasa | Nota |
| --- | --- | --- | --- | --- |
| 1 de octubre de 2026 | Bangladesh | Utilidad<br>Autenticación | Disminución | Se eliminó de la región "Resto de Asia-Pacífico" |
| Autenticación internacional | Se aplican nuevos |
| 1 de octubre de 2026 | Irak | Utilidad<br>Autenticación | Disminución | Se eliminó de la región "Otro Oriente Medio" |
| Autenticación internacional | Se aplican nuevos |
| 1 de octubre de 2026 | Kazajistán | Utilidad<br>Autenticación | Aumentar | Se movió de la región "Otra" |
| Autenticación internacional | Se aplican nuevos |
| 1 de octubre de 2026 | Kuwait | Analista de | Aumentar | Se eliminó de la región "Otro Oriente Medio" |
| Utilidad<br>Autenticación | Aumentar |
| Autenticación internacional | Se aplican nuevos |
| 1 de octubre de 2026 | México | Analista de | Aumentar | – |
| 1 de octubre de 2026 | Marruecos | Analista de<br>Utilidad<br>Autenticación | Aumentar | Se movió de la región "Resto de África" |
| Autenticación internacional | Se aplican nuevos |
| 1 de octubre de 2026 | Nepal | Utilidad<br>Autenticación | Disminución | Se eliminó de la región "Resto de Asia-Pacífico" |
| Autenticación internacional | Se aplican nuevos |
| 1 de octubre de 2026 | Omán | Utilidad<br>Autenticación | Aumentar | Se eliminó de la región "Otro Oriente Medio" |
| Autenticación internacional | Se aplican nuevos |
| 1 de octubre de 2026 | Pakistán | Utilidad<br>Autenticación | Aumentar | – |
| 1 de octubre de 2026 | Perú | Utilidad<br>Autenticación | Aumentar | – |
| 1 de octubre de 2026 | Resto de Asia-Pacífico | Analista de | Aumentar | – |
| 1 de octubre de 2026 | Resto de Medio Oriente | Analista de | Aumentar | – |
| 1 de octubre de 2026 | Arabia Saudita | Analista de | Aumentar | – |
| 1 de octubre de 2026 | Sudáfrica | Utilidad<br>Autenticación | Aumentar | – |
| 1 de octubre de 2026 | Sri Lanka | Utilidad<br>Autenticación | Disminución | Se eliminó de la región "Resto de Asia-Pacífico" |
| Autenticación internacional | Se aplican nuevos |
| 1 de octubre de 2026 | Ucrania | Utilidad<br>Autenticación | Aumentar | Se movió de la región "Resto de Europa Central y Oriental" |
| Autenticación internacional | Se aplican nuevos |
| 1 de octubre de 2026 | Emiratos Árabes Unidos | Analista de | Aumentar | – |

##### 3\. Nuevas tarifas internacionales de autenticación en 9 mercados

Estas tarifas son más altas que las tarifas de utilidad y autenticación en estos mercados y se ajustan a las normas del sector. Esto significa lo siguiente:

- No hay ningún cambio en la forma en que Meta determina la elegibilidad para las tarifas de autenticación internacional. Obtén más información sobre los [casos en que se aplica el cargo internacional de autenticación](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/authentication-international-rates#eligibility).

  - _A partir del 1 de septiembre de 2026_: Meta determina la elegibilidad en función de los mensajes de autenticación entregados en 18 mercados con tarifas internacionales de autenticación, incluidos los 9 mercados adicionales con una nueva tarifa internacional de autenticación a partir del 1 de octubre de 2026.
  - _A partir del 1 de octubre de 2026_: es posible que se cobren tarifas internacionales de autenticación a las empresas en hasta 9 mercados o que se comience a cobrar este tipo de tarifas a las empresas, según la tabla que figura a continuación.

| A partir del 30 de agosto de 2026 | A partir del 16 de septiembre de 2022, 1, 2026 | A partir del 1 de octubre de 2026 |
| --- | --- | --- |
| **Cumple con los requisitos para las tarifas de autenticación internacional.**<br>Por lo tanto, se cobran tarifas internacionales de autenticación en hasta 9 mercados1 | Sin cambios; los requisitos actuales se aplican a los nuevos mercados con tarifas de autenticación internacional | Se cobraron tarifas internacionales de autenticación en hasta 9 mercados adicionales, es decir, hasta 18 mercados |
| **Aún no cumple los requisitos para las tarifas de autenticación internacional.**<br>Por lo tanto, no se cobran tarifas de autenticación internacional en ningún mercado. | Podría acceder a las tarifas internacionales de autenticación, por mensajes en 18 mercados2 | Se cobraron tarifas internacionales de autenticación en hasta 18 mercados |

1 Según la [ubicación principal del negocio](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/authentication-international-rates#primary-business-location), es posible que se continúe cobrando la tarifa de autenticación a los negocios en uno de estos 18 mercados:

2 Meta sigue proporcionando un [aviso de elegibilidad](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/authentication-international-rates#eligibility-email) de 30 días a todos los administradores de cuentas de mensajes que pasaron a ser elegibles antes de que se apliquen los cargos de autenticación internacional. De esta manera, las empresas tienen tiempo para establecer la ubicación principal del negocio.

#### Fecha de entrada en vigencia: 1 de julio de 2026

Meta actualizó las 16 tarifas, tal como se resume en la tabla a continuación:

- _Se trasladaron mercados fuera de su respectiva región "Resto de" para que aparezcan en la hoja de tarifas_: 6 mercados.

  - En todas las categorías de mensajes: hasta el 30 de junio de 2026, los mensajes a los usuarios de estos mercados se cobraban según las tarifas regionales correspondientes (por ejemplo, el resto de Europa Central y Oriental en el caso de Polonia). Estos mercados se quitaron de la lista de precios de las tarifas regionales para que aparezcan en las hojas de tarifas con los precios específicos de cada mercado.
  - En el caso de los mensajes de utilidad y autenticación, los niveles de volumen pasaron a ser específicos de cada mercado. Por ejemplo, los mensajes que las empresas envían a los usuarios en Polonia a/ ya no se contarán en los niveles de volumen de "Resto de Europa Central y Oriental" y, en cambio, b/ se contarán en los niveles de volumen de Polonia.

| Elemento de precios | Hasta el 30, 2026 | A partir del 1, 2026 |
| --- | --- | --- |
| Tasa cobrada | Tarifa de la región de precios "Resto de" correspondiente | Tasa de mercado independiente recientemente |
| Acumulación de niveles de volumen | Hacia los niveles de volumen de la región de precios "Resto de". | Hacia los niveles de volumen específicos del mercado independiente nuevo |
| Ejemplo | A Singapur se le cobraba la tarifa de "Resto de Asia-Pacífico"<br>Los mensajes a usuarios en Singapur se contabilizaron en los niveles de volumen de "Resto de Asia-Pacífico". | Se cobra su tarifa a Singapur<br>Los mensajes a los usuarios de Singapur se contabilizan para los niveles de volumen de este país. |

- _Marketing_: 4 mercados, con 3 aumentos y 1 disminución.
- _Utilidad, autenticación_: 6 mercados, con 5 aumentos y 1 disminución.
- _Autenticación internacional_: sin cambios.

| Fecha de entrada en vigencia | Mercado | Categoría | Cambio en la tasa | Nota |
| --- | --- | --- | --- | --- |
| 1 de julio de 2026 | Hong Kong | Utilidad<br>Autenticación | Más alto | Se eliminó de la región "Resto de Asia-Pacífico" |
| 1 de julio de 2026 | Hungría | Utilidad<br>Autenticación | Más alto | Se movió de la región "Resto de Europa Central y Oriental" |
| 1 de julio de 2026 | Italia | Analista de | Más alto | – |
| 1 de julio de 2026 | Polonia | Analista de<br>Utilidad<br>Autenticación | Más bajo | Se eliminó de la región "Resto de Europa Central y Oriental" |
| 1 de julio de 2026 | Qatar | Utilidad<br>Autenticación | Más alto | Se eliminó de la región "Otro Oriente Medio" |
| 1 de julio de 2026 | Rumania | Utilidad<br>Autenticación | Más alto | Se movió de la región "Resto de Europa Central y Oriental" |
| 1 de julio de 2026 | Singapur | Utilidad<br>Autenticación | Más alto | Se eliminó de la región "Resto de Asia-Pacífico" |
| 1 de julio de 2026 | España | Analista de | Más alto | – |
| 1 de julio de 2026 | Reino Unido | Analista de | Más alto | – |

#### Fecha de entrada en vigencia: 1 de abril de 2026

Meta actualizó las seis tarifas, como se resume y en la tabla a continuación:

- _Marketing_: 1 mercado, con 1 aumento.
- _Utilidad, autenticación_: 2 mercados, con 1 aumento y 1 disminución.
- _Autenticación internacional_: 1 mercado, con 1 aumento.

| Fecha de entrada en vigencia | Mercado | Categoría | Cambio en la tasa |
| --- | --- | --- | --- |
| 1 de abril de 2026 | India | Autenticación internacional | Más alto |
| 1 de abril de 2026 | Pakistán | Utilidad<br>Autenticación | Más alto |
| 1 de abril de 2026 | Arabia Saudita | Analista de | Más alto |
| 1 de abril de 2026 | Turquía | Utilidad<br>Autenticación | Más bajo |

#### A partir del 1 de enero de 2026

Meta actualizó las cinco tarifas, como se resume y en la tabla a continuación:

- _Marketing_: 3 mercados, con 1 aumento y 2 disminuciones.
- _Utilidad, autenticación_: 1 mercado, con 0 aumentos y 1 disminución.
- _Autenticación internacional_: sin cambios.

| Fecha de entrada en vigencia | Mercado | Categoría | Cambio en la tasa |
| --- | --- | --- | --- |
| 1 de enero de 2026 | Egipto | Analista de | Más bajo |
| 1 de enero de 2026 | Francia | Analista de | Más bajo |
| 1 de enero de 2026 | India | Analista de | Más alto |
| 1 de enero de 2026 | Norteamérica | Utilidad<br>Autenticación | Más bajo |

#### Fecha de entrada en vigencia: 1 de octubre de 2025

En septiembre de 2025, junto con el anuncio de las actualizaciones de la hoja de tarifas del 1 de octubre de 2025, Meta publicó su [calendario de precios](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/?locale=es_LA#pricing-calendar), que se aplica a partir de ahora.

Meta actualizó las 13 tarifas, tal como se resume en la tabla a continuación:

- _Marketing_: 2 mercados, con 1 aumento y 1 disminución.
- _Utilidad, autenticación_: 4 mercados, con 1 aumento y 3 disminuciones.
- _Autenticación internacional_: sin cambios.
- _Se trasladaron mercados a un "Resto de" diferente_: 1 mercado

| Fecha de entrada en vigencia | Mercado | Categoría | Cambio en la tasa | Nota |
| --- | --- | --- | --- | --- |
| 1 de octubre de 2025 | Argentina | Utilidad<br>Autenticación | Más bajo | – |
| 1 de octubre de 2025 | Colombia | Utilidad<br>Autenticación | Más alto | – |
| 1 de octubre de 2025 | Egipto | Utilidad<br>Autenticación | Más bajo | – |
| 1 de octubre de 2025 | México | Analista de | Más bajo | – |
| 1 de octubre de 2025 | Arabia Saudita | Utilidad<br>Autenticación | Más bajo | – |
| 1 de octubre de 2025 | Emiratos Árabes Unidos | Analista de | Más alto | – |
| 1 de octubre de 2025 | Zimbabue | Todos | – | Se movió de "Otro" a la región "Resto de África" 1 |

1 Por lo tanto, a los mensajes entregados a los usuarios de WhatsApp con un código de llamada de país +263 (Zimbabue) les corresponderá la tarifa de "Resto de África".

#### A partir del 1 de julio de 2025 o antes

- A partir del 1 de julio de 2025: se reducirán los precios de los mensajes de utilidad y autenticación en varios mercados para garantizar que los precios sean similares a los canales alternativos de estos casos de uso. Las tarifas por conversación de marketing se convirtieron en tarifas por mensaje de marketing.
- A partir del 1 de abril de 2025: se redujo la [tarifa internacional de autenticación por conversación](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/authentication-international-rates) en Egipto, Nigeria, Pakistán y Sudáfrica.
- A partir del 1 de febrero de 2025: se redujo la [tarifa de conversación de autenticación](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/?locale=es_LA#what-meta-charges-for-messages) en Egipto, Malasia, Nigeria, Pakistán, Arabia Saudita, Sudáfrica y los Emiratos Árabes Unidos.
- A partir del 1 de noviembre de 2024: las [conversaciones de servicio](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/conversation-based-pricing#service-conversations) ahora son gratuitas para todos los negocios.
- A partir del 1 de octubre de 2024: se actualizó la [tarifa de conversación de marketing](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/?locale=es_LA#what-meta-charges-for-messages) en la India, Arabia Saudita, los Emiratos Árabes Unidos y el Reino Unido.
- A partir del 1 de agosto de 2024: se redujo la [tarifa de conversación de utilidad](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/?locale=es_LA#what-meta-charges-for-messages).

## Otros temas relacionados con los precios

### Marketing: función de precio máximo para la API de mensajes de marketing para WhatsApp

A partir de 2026, las empresas integradas en la API de mensajes de marketing para WhatsApp pueden configurar un [precio máximo](https://developers.facebook.com/documentation/business-messaging/whatsapp/marketing-messages/pricing) por entrega de mensaje de marketing. Cuando se configura un precio máximo, Meta cobra ese precio máximo o uno inferior por la entrega.

### Servicio: Política de precios para proveedores de IA que aprovechan la plataforma de WhatsApp Business

Consulta la [política de precios de proveedores de IA](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/ai-providers), que entrará en vigor el 16 de febrero de 2026 y se actualizará a partir del 12 de mayo de 2026. Las actualizaciones de precios para los mensajes de servicio que se lanzarán el 1 de octubre de 2026 no se aplican a los proveedores de IA. Consulta la [política de precios para proveedores de IA](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/ai-providers) para obtener información sobre cómo Meta les cobra por los mensajes de servicio.

### Servicio: política de precios para gobiernos y organizaciones sin fines de lucro que reúnen los requisitos y usan la plataforma de WhatsApp Business

A partir del 1 de octubre de 2026: los mensajes de servicio permanecen gratuitos después de alcanzar el límite gratuito mensual solo para organizaciones gubernamentales y sin fines de lucro elegibles que usan la plataforma de WhatsApp Business. Esta política de precios estará vigente hasta el 31 de diciembre de 2027.

Meta sigue apoyando a organizaciones gubernamentales y sin fines de lucro, y esta política le permite a Meta permitir que organizaciones gubernamentales y sin fines de lucro cumplan con los requisitos para mantener una presencia siempre activa en WhatsApp, responder a los usuarios de WhatsApp e interactuar con ellos.

Las organizaciones aptas incluyen:

- Departamentos y agencias gubernamentales; organizaciones intergubernamentales
- Organizaciones sin fines de lucro, incluidas las que se dedican a la salud pública, respuesta ante emergencias, ayuda en situaciones de catástrofe e interacción cívica no partidaria

En el caso de las organizaciones que Meta identifique como aptas, esta política se aplicará a partir del 1 de octubre de 2026 a las 00:00 h según la zona horaria de la cuenta de mensajes.

#### Comprueba si cumples con los requisitos

Existen dos maneras para que los proveedores de soluciones y las empresas comprendan los requisitos de esta política:

- A partir del 12 de octubre de 2026, mediante webhooks. Inserta el nuevo campo `subtype` para crear una vista de las cuentas de mensajes que cumplen los requisitos.
- A partir del 23 de octubre de 2026, mediante el campo `service_pricing_policy`. Esta opción es más eficaz: te permite consultar cualquiera de las cuentas de mensajes que administras, y Meta confirma cuáles son elegibles.

**Nuevo `subtype` campo en webhooks**

Los webhooks de estado [de mensajes](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/messages/status) incluyen un nuevo campo `subtype` en el objeto de precios. Los mensajes de servicio que son gratuitos porque la organización cumple los requisitos de esta política tienen `subtype` configurado en `paid_exempt`.

Ejemplo de objeto de precios en un [webhook de mensaje de estado](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/messages/status), para un mensaje de servicio de una organización gubernamental o sin fines de lucro que cumple con los requisitos:

```
{
  "pricing": {
    "billable": false,
    "pricing_model": "PMP",
    "category": "service",
    "type": "free_customer_service",
    "subtype": "paid_exempt"
  }
}
```

- `type` es `free_customer_service` o `free_group_customer_service` para los mensajes de grupo.
- `subtype` es `paid_exempt` cuando el mensaje de servicio es gratis porque la organización cumple los requisitos de esta política.

**Nuevo `service_pricing_policy` campo en cuentas**

Para comprobar si una cuenta de mensajes cumple con los requisitos, debes hacer lo siguiente:

```
GET /<WHATSAPP_BUSINESS_ACCOUNT_ID>?fields=id,name,service_pricing_policy
```

Obtén el valor de las cuentas de mensajes que pertenecen a tu portfolio comercial o que este administra en nombre de tus clientes:

```
GET /<BUSINESS_PORTFOLIO_ID>/owned_whatsapp_business_accounts?fields=id,name,service_pricing_policy
GET /<BUSINESS_PORTFOLIO_ID>/client_whatsapp_business_accounts?fields=id,name,service_pricing_policy
```

En función de los resultados, puedes entender cuáles son las cuentas de mensajes que cumplen los requisitos:

- **Cumple con los requisitos** si `service_pricing_policy` es `PAID_EXEMPT`. Los mensajes de servicio de esta cuenta de mensajes son gratuitos según esta política.
- **No cumple con los requisitos** si `service_pricing_policy` es `REGULAR`. A estas cuentas de mensajes se les cobrará el [precio publicado](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing#what-meta-charges-for-messages) por los mensajes de servicio a partir del 1 de octubre de 2026, y seguirán beneficiándose del [nivel mensual gratuito de mensajes de servicio](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing#free-tier-of-monthly-service-messages).

#### Solicitar una revisión de elegibilidad

Meta también está desarrollando una forma para que los proveedores de soluciones y las empresas soliciten una revisión de su elegibilidad para esta política, y proporcionará una actualización una vez que esté disponible.

### Llamadas: Precios de la API de llamadas de WhatsApp Business

La API de llamadas de WhatsApp Business tiene diferentes precios. Consulta nuestro documento [Precios de la API de llamadas](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/pricing) para obtener más información.

### Precios basados en conversaciones

Los [precios basados en conversaciones](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/conversation-based-pricing) quedaron obsoletos. Los reemplazaron con los precios por mensaje el 1 de julio de 2025.

## Análisis

Usa el campo [`pricing_analytics`](https://developers.facebook.com/documentation/business-messaging/whatsapp/analytics#pricing-analytics) para obtener información detallada de los precios por mensaje y los niveles de los mensajes entregados.

## Webhooks de precios

En los mensajes facturables, `type` se configura en `regular` en el objeto de precios de los webhooks de [mensajes](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/messages/status) de estado:

```
"pricing": {
  "billable": true,
  "pricing_model": "PMP",
  "type": "regular",
  "category": "<PRICING_CATEGORY>"
}
```

`<PRICING_CATEGORY>` indica la tarifa que se aplicó (por ejemplo, marketing). Consulta la referencia sobre webhooks de mensajes de estado para obtener una lista de los posibles valores.

Ten en cuenta que, actualmente, no se incluye información de nivel en ningún webhook. Usa el campo [`pricing_analytics`](https://developers.facebook.com/documentation/business-messaging/whatsapp/analytics#pricing-analytics) para obtener información sobre los niveles de los mensajes entregados.

## Facturación

La facturación y las acciones relacionadas se gestionan a través de Meta Business Suite. Consulta [Información sobre la facturación de tu cuenta de WhatsApp Business⁠](https://www.facebook.com/business/help/2225184664363779) para obtener más información.

### Atribución de facturación con varias cuentas de mensajes

Cuando varias cuentas de mensajes envían mensajes con el mismo número de teléfono del negocio, los cargos se atribuyen a la cuenta de mensajes específica que envió cada mensaje. El `messaging_account_id`, que se pasa en la llamada a la API de envío de mensajes o se resuelve desde el token de tu app, determina qué cuenta de mensajes se factura por la entrega de un mensaje de plantilla determinado.

- Cada cuenta de mensajes mantiene su propia relación de facturación, método de pago y límites de gasto, independientemente de cuántas otras cuentas de mensajes envíen desde el mismo número de teléfono.
- Los niveles de volumen se calculan en el nivel del portfolio comercial en todas las cuentas de mensajes que posee el portfolio, no por número de teléfono.
- A los proveedores de soluciones se les cobra solo por los mensajes enviados a través de su propia cuenta de mensajes. Los mensajes enviados por otros socios con el mismo número de teléfono no aparecen en su factura.

¿Te resultó útil esta página?

![Ícono de pulgar hacia arriba](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Ícono de pulgar hacia abajo](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *