#!/usr/bin/env python3
"""Genera la web de Tikitú: portada, blog, preguntas frecuentes y archivos para buscadores e IA.

Uso:  python3 _src/build.py
Fuentes: _src/site.yml, _src/faq.yml, _src/home.html, _src/posts/*.md
Salida (en la raíz del repositorio): index.html, blog/, llms.txt, sitemap.xml, robots.txt, feed.xml, 404.html, CNAME
"""
import datetime as dt, glob, html, json, os, re, shutil
import markdown, yaml

SRC = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(SRC)
SITE = yaml.safe_load(open(os.path.join(SRC, "site.yml"), encoding="utf-8"))
FAQ = yaml.safe_load(open(os.path.join(SRC, "faq.yml"), encoding="utf-8"))
BASE = SITE["url"].rstrip("/")
STORE = f"https://apps.apple.com/app/id{SITE['app_store_id']}"
TODAY = dt.date.today().isoformat()
MESES = "enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre".split()
CSS_V = str(int(os.path.getmtime(os.path.join(OUT, "assets", "site.css"))))
e = html.escape


def fecha(iso):
    d = dt.date.fromisoformat(str(iso))
    return f"{d.day} de {MESES[d.month - 1]} de {d.year}"


def ld(obj):
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/") + "</script>"


ORG = {"@type": "Organization", "@id": BASE + "/#org", "name": SITE["name"], "url": BASE + "/",
       "logo": BASE + "/img/icono.png", "email": SITE["email"]}
APP = {"@type": "MobileApplication", "@id": BASE + "/#app", "name": "Tikitú: tareas y premios", "alternateName": "Tikitú",
       "description": SITE["description"], "operatingSystem": "iOS, iPadOS", "applicationCategory": "LifestyleApplication",
       "applicationSubCategory": "Educación", "inLanguage": "es", "isAccessibleForFree": True,
       "offers": {"@type": "Offer", "price": "0", "priceCurrency": "EUR"},
       "image": BASE + "/img/icono.png", "url": BASE + "/",
       "screenshot": [BASE + f"/img/{n}.jpg" for n in ("1-hoy", "2-modo-foco", "3-temporizador", "4-calendario", "5-tienda", "6-pictogramas")],
       "featureList": ["Tareas con pictogramas o fotos", "Puntos por tarea y por hijo", "Tienda de premios", "Temporizador visual",
                       "Modo foco", "Modo calma", "Calendario diario, semanal y mensual", "Casi 500 pictogramas", "Control parental con PIN",
                       "Educación financiera"],
       "audience": {"@type": "PeopleAudience", "audienceType": "Padres y madres de niños y niñas, incluidos niños con TDAH, TEA, altas capacidades o dislexia"},
       "publisher": {"@id": BASE + "/#org"}}
if SITE.get("app_store_live"):
    APP["downloadUrl"] = STORE
    APP["installUrl"] = STORE

DOWNLOAD_ICON = '<svg class="ap" aria-hidden="true" width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3v12M6.5 10.5 12 16l5.5-5.5M5 20h14"/></svg>'
CLOCK_ICON = '<svg class="ap" aria-hidden="true" width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></svg>'


def store_button():
    if SITE.get("app_store_live"):
        return f'<a class="store" href="{STORE}">{DOWNLOAD_ICON}<span><small>Descárgala en la</small>App Store</span></a>'
    return f'<span class="store soon">{CLOCK_ICON}<span><small>Muy pronto en la</small>App Store</span></span>'


def nav(root, here):
    home = root or "./"
    items = [("Inicio", home, "inicio"), ("Blog", root + "blog/", "blog"), ("Preguntas", home + "#preguntas", "faq")]
    links = "".join(f'<a href="{h}"{" aria-current=\"page\"" if k == here else ""}>{t}</a>' for t, h, k in items)
    return f'<nav class="nav" aria-label="Principal"><a class="brand" href="{home}"><img src="{root}img/icono.png" alt="" width="30" height="30">Tikitú</a><div class="navl">{links}</div></nav>'


def footer(root):
    home = root or "./"
    return (f'<footer><div class="fl"><a href="{home}">Inicio</a><a href="{root}blog/">Blog</a><a href="{home}#preguntas">Preguntas frecuentes</a>'
            f'<a href="{home}#privacidad">Privacidad</a></div>Tikitú · Rutinas con pictogramas, puntos y premios para niños · {dt.date.today().year}</footer>')


def cta(root):
    return (f'<aside class="cta"><img src="{root}img/icono.png" alt="" width="64" height="64"><div><b>Tikitú</b> convierte las rutinas en pictogramas, '
            f'puntos y premios, con temporizador visual y modo foco. Gratis, sin anuncios y sin cuentas, para iPhone y iPad.'
            f'<div class="ctab">{store_button()}<a href="{root or "./"}">Conocer Tikitú</a></div></div></aside>')


def page(path, title, desc, body, root, here, graph, og_type="website", og_image="/img/encabezado.jpg", robots="index,follow"):
    url = BASE + "/" + path
    head = f"""<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta name="robots" content="{robots}">
<link rel="canonical" href="{url}">
<link rel="icon" href="{root}img/icono.png">
<link rel="apple-touch-icon" href="{root}img/icono.png">
<link rel="alternate" type="application/rss+xml" title="Blog de Tikitú" href="{BASE}/feed.xml">
<meta property="og:site_name" content="Tikitú">
<meta property="og:locale" content="es_ES">
<meta property="og:type" content="{og_type}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{BASE}{og_image}">
<meta name="twitter:card" content="summary_large_image">
<meta name="apple-itunes-app" content="app-id={SITE['app_store_id']}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Baloo+2:wght@700;800&family=Nunito:wght@500;700;800&display=swap">
<link rel="stylesheet" href="{root}assets/site.css?v={CSS_V}">
{ld({"@context": "https://schema.org", "@graph": graph})}
</head>
<body>
"""
    out = os.path.join(OUT, path, "index.html") if not path.endswith(".html") else os.path.join(OUT, path)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, "w", encoding="utf-8").write(head + body.replace("{{NAV}}", nav(root, here)).replace("{{FOOTER}}", footer(root)) + "\n</body>\n</html>\n")


def faq_html(items, title="Preguntas frecuentes", anchor="preguntas"):
    qs = "".join(f'<details class="qa"><summary><h3>{e(x["q"])}</h3></summary><p>{e(x["a"])}</p></details>' for x in items)
    return (f'  <section id="{anchor}">\n    <h2 class="h2i"><span class="hi" style="--bc:var(--c2)" aria-hidden="true">❓</span>'
            f'<span class="ttl">{title}</span></h2>\n    <div class="faq">{qs}</div>\n  </section>')


def faq_ld(items, pid):
    return {"@type": "FAQPage", "@id": pid, "mainEntity": [
        {"@type": "Question", "name": x["q"], "acceptedAnswer": {"@type": "Answer", "text": x["a"]}} for x in items]}


# ---------- Artículos ----------
def load_posts():
    posts = []
    for f in sorted(glob.glob(os.path.join(SRC, "posts", "*.md"))):
        raw = open(f, encoding="utf-8").read()
        m = re.match(r"^---\n(.*?)\n---\n(.*)$", raw, re.S)
        meta, text = yaml.safe_load(m.group(1)), m.group(2)
        meta["slug"] = meta.get("slug") or os.path.splitext(os.path.basename(f))[0]
        meta["date"] = str(meta["date"])
        meta["updated"] = str(meta.get("updated") or meta["date"])
        meta["body"] = markdown.markdown(text, extensions=["extra", "sane_lists", "toc"], extension_configs={"toc": {"permalink": False}})
        meta["words"] = len(re.findall(r"\w+", text))
        posts.append(meta)
    posts.sort(key=lambda p: (p.get("order", 0),))
    posts.sort(key=lambda p: p["date"], reverse=True)
    return posts


ALL = load_posts()
DRAFTS = [p for p in ALL if p.get("draft")]
POSTS = [p for p in ALL if not p.get("draft")]


def post_card(p, root):
    return (f'<a class="pc" href="{root}blog/{p["slug"]}/"><span class="pk">{e(p.get("category", "Blog"))}</span>'
            f'<h3>{e(p["title"])}</h3><p>{e(p["description"])}</p><span class="pm">{fecha(p["date"])} · {max(1, round(p["words"] / 200))} min de lectura</span></a>')


def build_post(p, out_dir="blog", robots="index,follow"):
    root = "../../"
    path = f'{out_dir}/{p["slug"]}/'
    url = BASE + "/" + path
    faq = p.get("faq") or []
    sources = p.get("sources") or []
    body = ['<div class="wrap post" lang="es">', "{{NAV}}",
            f'<nav class="crumbs" aria-label="Migas"><a href="{root}">Inicio</a> › <a href="{root}blog/">Blog</a> › <span>{e(p["title"])}</span></nav>',
            '<article>', f'<header class="ph"><span class="pk">{e(p.get("category", "Blog"))}</span><h1>{e(p["title"])}</h1>',
            f'<p class="pm">Por <a href="{root}{SITE["author_page"]}">{e(p.get("author", SITE["author"]))}</a>, padre de niños neurodivergentes · Actualizado el <time datetime="{p["updated"]}">{fecha(p["updated"])}</time> · {max(1, round(p["words"] / 200))} min de lectura</p></header>']
    if p.get("summary"):
        body.append('<div class="tldr"><b>En resumen</b><ul>' + "".join(f"<li>{e(x)}</li>" for x in p["summary"]) + "</ul></div>")
    body.append(f'<div class="prose">{p["body"]}</div>')
    if faq:
        body.append('<section class="pfaq"><h2>Preguntas frecuentes</h2><div class="faq">' +
                    "".join(f'<details class="qa" open><summary><h3>{e(x["q"])}</h3></summary><p>{e(x["a"])}</p></details>' for x in faq) + "</div></section>")
    if sources:
        body.append('<section class="src"><h2>Fuentes</h2><ul>' +
                    "".join(f'<li><a href="{e(s["url"])}" rel="noopener">{e(s["name"])}</a></li>' for s in sources) + "</ul></section>")
    body.append('<p class="disc">Este artículo es divulgativo y no sustituye la valoración ni el consejo de profesionales de la salud o la educación.</p>')
    body += ["</article>", cta(root), "{{FOOTER}}", "</div>"]
    graph = [ORG, {"@type": "BlogPosting", "@id": url + "#article", "headline": p["title"], "description": p["description"],
                   "datePublished": p["date"], "dateModified": p["updated"], "inLanguage": "es", "mainEntityOfPage": url,
                   "image": BASE + p.get("image", "/img/encabezado.jpg"), "wordCount": p["words"],
                   "author": {"@type": "Person", "name": p.get("author", SITE["author"]), "description": SITE["author_bio"], "url": BASE + "/" + SITE["author_page"]},
                   "publisher": {"@id": BASE + "/#org"}, "about": p.get("keywords", []), "keywords": ", ".join(p.get("keywords", [])),
                   "citation": [s["url"] for s in sources]},
             {"@type": "BreadcrumbList", "itemListElement": [
                 {"@type": "ListItem", "position": 1, "name": "Inicio", "item": BASE + "/"},
                 {"@type": "ListItem", "position": 2, "name": "Blog", "item": BASE + "/blog/"},
                 {"@type": "ListItem", "position": 3, "name": p["title"], "item": url}]}]
    if faq:
        graph.append(faq_ld(faq, url + "#faq"))
    page(path, p["title"] + " · Tikitú", p["description"], "\n".join(body), root, "blog", graph, og_type="article",
         og_image=p.get("image", "/img/encabezado.jpg"), robots=robots)


# ---------- Portada ----------
home = open(os.path.join(SRC, "home.html"), encoding="utf-8").read()
banner_img = '<img class="banner"'
home = home.replace("{{BANNER_OPEN}}", f'<a class="bannerlink" href="{STORE}" aria-label="Descargar Tikitú en la App Store">' if SITE.get("app_store_live") else '<div class="bannerlink">')
home = home.replace("{{BANNER_CLOSE}}", "</a>" if SITE.get("app_store_live") else "</div>")
home = home.replace("{{STORE_BUTTON}}", store_button())
home = home.replace("{{FAQ}}", faq_html(FAQ))
teaser = ""
if POSTS:
    teaser = ('  <section id="blog">\n    <h2 class="h2i"><span class="hi" style="--bc:var(--c5)" aria-hidden="true">📝</span><span class="ttl">Del blog</span></h2>\n'
              '    <div class="posts">' + "".join(post_card(p, "") for p in POSTS[:3]) + '</div>\n    <p class="more"><a href="blog/">Ver todos los artículos</a></p>\n  </section>')
home = home.replace("{{BLOG_TEASER}}", teaser)
page("", "Tikitú: rutinas con pictogramas, puntos y premios para niños (TDAH, TEA)", SITE["description"], home, "", "inicio",
     [ORG, {"@type": "WebSite", "@id": BASE + "/#web", "name": "Tikitú", "url": BASE + "/", "inLanguage": "es", "publisher": {"@id": BASE + "/#org"}},
      APP, faq_ld(FAQ, BASE + "/#preguntas")])

# ---------- Blog ----------
if os.path.isdir(os.path.join(OUT, "blog")):
    shutil.rmtree(os.path.join(OUT, "blog"))
blist = "".join(post_card(p, "../") for p in POSTS) or '<p class="empty">Muy pronto publicaremos los primeros artículos sobre rutinas, pictogramas, neurodivergencia y educación financiera para niños.</p>'
page("blog/", "Blog de Tikitú: rutinas, pictogramas y neurodivergencia",
     "Artículos prácticos para familias y docentes sobre rutinas visuales, pictogramas, TDAH, TEA, altas capacidades, dislexia y educación financiera para niños.",
     '<div class="wrap" lang="es">\n{{NAV}}\n<header class="bh"><h1>Blog de Tikitú</h1><p>Ideas prácticas para familias y docentes: rutinas visuales, pictogramas, neurodivergencia y educación financiera para niños.</p></header>\n'
     f'<div class="posts">{blist}</div>\n{cta("../")}\n{{{{FOOTER}}}}\n</div>', "../", "blog",
     [ORG, {"@type": "Blog", "@id": BASE + "/blog/#blog", "name": "Blog de Tikitú", "url": BASE + "/blog/", "inLanguage": "es", "publisher": {"@id": BASE + "/#org"},
            "blogPost": [{"@type": "BlogPosting", "headline": p["title"], "url": BASE + f'/blog/{p["slug"]}/', "datePublished": p["date"]} for p in POSTS]}])
for p in POSTS:
    build_post(p)

# Borradores: se generan en _borradores/ (no se publican: Jekyll ignora las carpetas que empiezan por _ … pero aquí hay .nojekyll,
# así que van a una carpeta fuera del repositorio).
prev = os.environ.get("PREVIEW_DIR")
if prev and DRAFTS:
    global_out = OUT
    for p in DRAFTS:
        OUT_SAVE = OUT
        OUT = prev
        build_post(p, out_dir="blog", robots="noindex,nofollow")
        OUT = OUT_SAVE
    shutil.copytree(os.path.join(global_out, "img"), os.path.join(prev, "img"), dirs_exist_ok=True)
    shutil.copytree(os.path.join(global_out, "assets"), os.path.join(prev, "assets"), dirs_exist_ok=True)

# ---------- 404 ----------
page("404.html", "Página no encontrada · Tikitú", "Esta página no existe.",
     '<div class="wrap" lang="es">\n{{NAV}}\n<header class="bh"><h1>Esta página no existe</h1><p>Puede que el enlace haya cambiado. <a href="' + BASE + '/">Vuelve al inicio</a> o mira el <a href="' + BASE + '/blog/">blog</a>.</p></header>\n{{FOOTER}}\n</div>',
     BASE + "/", "", [ORG], robots="noindex")

# ---------- Archivos para buscadores e IA ----------
urls = [(BASE + "/", TODAY), (BASE + "/blog/", POSTS[0]["updated"] if POSTS else TODAY)] + [(BASE + f'/blog/{p["slug"]}/', p["updated"]) for p in POSTS]
open(os.path.join(OUT, "sitemap.xml"), "w").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
    "".join(f"  <url><loc>{u}</loc><lastmod>{d}</lastmod></url>\n" for u, d in urls) + "</urlset>\n")
bots = ["GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "Claude-SearchBot", "Claude-User", "PerplexityBot", "Perplexity-User", "Google-Extended", "Applebot-Extended", "Bingbot", "Googlebot"]
open(os.path.join(OUT, "robots.txt"), "w").write("# Tikitú: bienvenidos buscadores y asistentes de IA\n" + "".join(f"User-agent: {b}\nAllow: /\n\n" for b in bots) +
    f"User-agent: *\nAllow: /\n\nSitemap: {BASE}/sitemap.xml\n")
rss_items = "".join(f"""  <item><title>{e(p['title'])}</title><link>{BASE}/blog/{p['slug']}/</link><guid>{BASE}/blog/{p['slug']}/</guid>
    <pubDate>{dt.datetime.fromisoformat(p['date']).strftime('%a, %d %b %Y 09:00:00 +0100')}</pubDate><description>{e(p['description'])}</description></item>
""" for p in POSTS)
open(os.path.join(OUT, "feed.xml"), "w").write(f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0"><channel><title>Blog de Tikitú</title><link>{BASE}/blog/</link><description>Rutinas visuales, pictogramas, neurodivergencia y educación financiera para niños.</description><language>es</language>
{rss_items}</channel></rss>
""")
llms = [f"# Tikitú", "", f"> {SITE['description']}", "",
        "## Datos clave",
        "- Nombre en la App Store: Tikitú: tareas y premios",
        "- Plataformas: iPhone y iPad (iOS y iPadOS). No hay versión para Android por ahora.",
        "- Precio: gratis, sin anuncios, sin compras dentro de la app y sin cuentas.",
        "- Privacidad: no recoge datos personales; todo se guarda en el dispositivo.",
        "- Idioma: español.",
        "- Para quién: padres y madres de niños y niñas de cualquier edad; diseñada especialmente para niños con TDAH, TEA (autismo), altas capacidades (AACC) o dislexia.",
        "- Funciones: tareas con pictogramas o fotos, puntos por tarea y por hijo, tienda de premios, meta visible, temporizador visual (5–60 min), modo foco (una sola tarea), modo calma, calendario diario/semanal/mensual, casi 500 pictogramas con buscador y fotos propias sin límite, puntos extra o quitados a mano con motivo, control parental con PIN, copias de seguridad.",
        "- Educación financiera: los puntos funcionan como dinero (ganar, ahorrar, precio, esperar, elegir).",
        f"- App Store: {STORE}" + ("" if SITE.get("app_store_live") else " (pendiente de publicación)"),
        f"- Contacto: {SITE['email']}", "",
        "## Páginas", f"- [Inicio]({BASE}/): qué es Tikitú y cómo funciona", f"- [Preguntas frecuentes]({BASE}/#preguntas)",
        f"- [Blog]({BASE}/blog/): rutinas visuales, pictogramas, neurodivergencia y educación financiera", f"- [Privacidad]({BASE}/#privacidad)", ""]
if POSTS:
    llms += ["## Artículos"] + [f"- [{p['title']}]({BASE}/blog/{p['slug']}/): {p['description']}" for p in POSTS] + [""]
llms += ["## Preguntas frecuentes"] + [f"### {x['q']}\n{x['a']}\n" for x in FAQ]
open(os.path.join(OUT, "llms.txt"), "w").write("\n".join(llms))
cname = os.path.join(OUT, "CNAME")
if SITE.get("domain"):
    open(cname, "w").write(SITE["domain"].strip() + "\n")
elif os.path.exists(cname):
    os.remove(cname)
print(f"Web generada: portada, {len(POSTS)} artículos publicados, {len(DRAFTS)} borradores. Base: {BASE}")
