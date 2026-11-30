# Web de Tikitú

Web pública de Tikitú (portada, blog y preguntas frecuentes), publicada con GitHub Pages.

## Cómo se edita
Todo lo que se escribe está en `_src/`:
- `site.yml`: datos generales (dirección de la web, dominio, si la app ya está en la App Store).
- `home.html`: la portada.
- `faq.yml`: preguntas frecuentes (salen en la web y en los datos para buscadores).
- `posts/*.md`: artículos del blog. Con `draft: true` no se publican.

Después de cambiar algo: `python3 _src/build.py` y subir los cambios.

## Para buscadores e IA (AEO)
El generador crea datos estructurados de schema.org (app, organización, FAQ, artículos y migas), `llms.txt`, `sitemap.xml`, `robots.txt` y `feed.xml`.
