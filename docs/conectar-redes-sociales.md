# Conectar las últimas publicaciones de Facebook e Instagram

La página puede mostrar el álbum más reciente de **La Plata Antigüedades** en Facebook y la publicación más reciente de Instagram. El canal de WhatsApp y la página **Ferias Online** ya quedan como enlaces directos.

La actualización se ejecuta cada seis horas desde GitHub Actions. Si Meta todavía no está conectado, el flujo se omite sin generar errores y el sitio sigue funcionando con los enlaces a las redes.

## Antes de empezar

Necesitás acceso de administradora a la página de Facebook **La Plata Antigüedades** y al Instagram profesional de LPA. Los álbumes propios de una página se consultan con permisos de lectura de la página; Instagram usa el permiso `instagram_business_basic` en la API de Instagram con Instagram Login. Referencias: [Facebook Page API](https://developers.facebook.com/docs/graph-api/reference/page/) y [cambios de la API de Instagram](https://developers.facebook.com/docs/instagram/platform/instagram-api/changelog/).

## 1. Preparar Meta

1. En [Meta for Developers](https://developers.facebook.com/), creá una aplicación para el negocio o abrí la que ya usan.
2. Agregá el acceso de Facebook Login/Graph API para la página y el producto **Instagram API with Instagram Login** para Instagram.
3. Autorizá las páginas y la cuenta profesional de Instagram con tu usuario administrador. Para la lectura de la página, habilitá `pages_show_list`, `pages_read_engagement` y `pages_read_user_content`; para Instagram, `instagram_business_basic`.
4. Obtené el ID numérico de la página de Facebook, su **Page Access Token**, el **Instagram User ID** y el token de acceso de Instagram.

Meta puede invalidar tokens antes de lo esperado; si una actualización futura informa un error de autorización, renová el token correspondiente y reemplazá su secreto en GitHub.

## 2. Guardar los datos en GitHub

En el repositorio, abrí **Settings → Secrets and variables → Actions → New repository secret** y guardá estos cuatro secretos:

| Nombre del secreto | Contenido |
| --- | --- |
| `META_FB_PAGE_ID` | ID numérico de la página principal de Facebook |
| `META_FB_PAGE_ACCESS_TOKEN` | Page Access Token de esa página |
| `META_IG_USER_ID` | ID de la cuenta profesional de Instagram |
| `META_IG_ACCESS_TOKEN` | Token de acceso de Instagram |

Pegá los tokens únicamente en GitHub Secrets; no los publiques en el sitio ni en mensajes.

## 3. Probar la actualización

En **Actions → Refresh latest social posts → Run workflow**, ejecutá el flujo manualmente. Si la autorización está correcta, el sitio mostrará las dos tarjetas nuevas; después se actualizarán cada seis horas. Si no hay cambios, GitHub no crea un commit nuevo.

El sitio guarda solamente título, fecha, enlace e imagen pública de cada publicación. Los tokens se mantienen en GitHub Secrets y no se escriben en los archivos del sitio.

## Si falla

Abrí el último flujo en la pestaña **Actions**. Los errores de permiso o token suelen requerir volver a autorizar la página o reemplazar el secreto vencido. Nunca compartas un token en el historial público del repositorio.
