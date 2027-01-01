"""Assemble le site Topo : src/ -> dist/. Usage : python3 build.py"""
import html, json, re, shutil, pathlib, sys
PREVIEW = "--preview" in sys.argv
ROOT = pathlib.Path(__file__).parent
SRC = ROOT / "src"
DIST = ROOT / ("preview" if PREVIEW else "dist")
cfg = json.loads((ROOT / "config.json").read_text())
parts = {p.stem.upper(): p.read_text() for p in (SRC / "_partials").glob("*.html")}
def typo(page):
    """Espaces insécables de la typographie française, hors balises, scripts et styles."""
    out, skip = [], False
    for part in re.split(r"(<[^>]+>)", page):
        if part.startswith("<"):
            low = part.lower()
            if low.startswith(("<script", "<style", "<title")): skip = True
            elif low.startswith(("</script", "</style", "</title")): skip = False
            out.append(part); continue
        if not skip:
            part = re.sub(r" ([?!:;»])", "\u00a0\\1", part)
            part = part.replace("« ", "«\u00a0").replace("&nbsp;", "\u00a0").replace(" →", "\u00a0→")
            part = part.replace("Jean-Baptiste", "Jean-\u2060Baptiste")
            part = re.sub(r"(?<=\w)'(?=\w)", "\u2019", part)
            part = re.sub(r"(?<=\d) (?=[\w€%])", "\u00a0", part).replace("€ HT", "€\u00a0HT")
        out.append(part)
    return "".join(out)
def deux_lignes(t):
    """Largeur maximale (en ch) pour couper t en deux lignes équilibrées : la plus longue des deux moitiés, plus une marge."""
    mots = t.split()
    n = min(max(len(" ".join(mots[:i])), len(" ".join(mots[i:]))) for i in range(1, len(mots))) if len(mots) > 1 else len(t)
    return round(n * 0.9 + 1, 1)
def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")
def md(s):
    """Markdown minimal : paragraphes (ligne vide), **gras**, [lien](adresse)."""
    out = []
    for para in re.split(r"\n\s*\n", str(s).strip()):
        h = esc(para.strip()).replace("\n", "<br>")
        h = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", h)
        h = re.sub(r"\[(.+?)\]\((.+?)\)", r'<a href="\2">\1</a>', h)
        out.append(f"<p>{h}</p>")
    return "\n".join(out)
def get(data, path):
    for k in path.split("."):
        data = data[k]
    return data
def valeur(v, filtre):
    return md(v) if filtre == "md" else esc(v)
def contenu(txt, data):
    """Remplit {{= a.b}}, {{= a.b|md}} et {{#each a.b}}…{{.cle}}…{{/each}} depuis content/<page>.json."""
    def boucle(m):
        return "".join(re.sub(r"\{\{\.(\w+)(?:\|(\w+))?\}\}", lambda n: valeur(item[n.group(1)], n.group(2)), m.group(2))
                       for item in get(data, m.group(1)))
    txt = re.sub(r"\{\{#each ([\w.]+)\}\}(.*?)\{\{/each\}\}", boucle, txt, flags=re.S)
    return re.sub(r"\{\{= ([\w.]+)(?:\|(\w+))?\}\}", lambda m: valeur(get(data, m.group(1)), m.group(2)), txt)
def a_fournir(txt, nom):
    """[[...]] = information que seul l'éditeur peut donner : surlignée en aperçu, bloquante pour la mise en ligne."""
    if not PREVIEW and "[[" in re.sub(r"<(script|style).*?</\1>", "", txt, flags=re.S):
        manque = re.findall(r"\[\[(.+?)\]\]", txt)
        if manque: sys.exit(f"Mise en ligne bloquée, à compléter dans {nom} : " + " ; ".join(manque))
    return re.sub(r"\[\[(.+?)\]\]", r'<mark class="a-fournir">À fournir : \1</mark>', txt)
def brut(h):
    return html.unescape(re.sub(r"<[^>]+>", "", h)).strip()
def referencement(txt, url):
    """Balises de partage et données structurées, ajoutées aux pages publiques."""
    site = cfg["SITE_URL"]
    titre = brut(re.search(r"<title>(.*?)</title>", txt, re.S).group(1))
    desc = re.search(r'<meta name="description" content="([^"]*)"', txt)
    ajout = []
    if 'property="og:title"' not in txt:
        ajout += [f'<meta property="og:title" content="{esc(titre)}">', f'<meta property="og:url" content="{site}{url}">', '<meta property="og:type" content="website">']
        if desc: ajout.append(f'<meta property="og:description" content="{desc.group(1)}">')
    ajout += ['<meta property="og:site_name" content="Topo, stratégies vélo">', '<meta property="og:locale" content="fr_FR">',
              f'<meta property="og:image" content="{site}/assets/partage.png">', '<meta property="og:image:width" content="1200">',
              '<meta property="og:image:height" content="630">', '<meta property="og:image:alt" content="Topo, stratégies vélo">',
              '<meta name="twitter:card" content="summary_large_image">']
    if url == "/":
        data = {"@context": "https://schema.org", "@graph": [
            {"@type": "WebSite", "@id": site + "/#site", "url": site + "/", "name": "Topo, stratégies vélo", "inLanguage": "fr", "publisher": {"@id": site + "/#topo"}},
            {"@type": "Organization", "@id": site + "/#topo", "name": "Topo", "url": site + "/", "logo": site + "/assets/partage.png", "email": cfg["EMAIL"],
             "description": html.unescape(desc.group(1)), "founder": {"@type": "Person", "name": "Jean-Baptiste Gernet"}}]}
    else:
        ariane = re.search(r'<p class="ariane">(.*?)</p>', txt, re.S).group(1)
        etapes = [(brut(n), h) for h, n in re.findall(r'<a href="([^"]+)">(.*?)</a>', ariane)] + [(brut(ariane.split("</span>")[-1]), url)]
        data = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": i, "name": n, "item": site + h} for i, (n, h) in enumerate(etapes, 1)]}
    ajout.append('<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False).replace("<", "\\u003c") + "</script>")
    return txt.replace("</head>", "\n".join(ajout) + "\n</head>", 1)
plan = []
if DIST.exists(): shutil.rmtree(DIST)
for f in SRC.rglob("*"):
    rel = f.relative_to(SRC)
    if rel.parts[0].startswith("_") or f.is_dir(): continue
    out = DIST / rel
    out.parent.mkdir(parents=True, exist_ok=True)
    if f.suffix == ".html":
        txt = f.read_text()
        for _ in range(3):
            txt = re.sub(r"\{\{> (\w+)\}\}", lambda m: parts[m.group(1).upper()], txt)
        page = re.search(r"\{\{@ ([\w-]+)\}\}\n?", txt)
        if page:
            txt = txt.replace(page.group(0), "")
            txt = contenu(txt, json.loads((ROOT / "content" / f"{page.group(1)}.json").read_text()))
        txt = re.sub(r"\{\{(\w+)\}\}", lambda m: cfg.get(m.group(1), m.group(0)), txt)
        # Sous-textes « deux lignes » : largeur maximale calculée pour une coupe en deux lignes équilibrées
        txt = re.sub(r'<span class="deux-lignes">(.*?)</span>', lambda m: f'<span class="deux-lignes" style="--ml:{deux_lignes(m.group(1))}ch">{m.group(1)}</span>', txt)
        url = "/" + "".join(q + "/" for q in rel.parts[:-1])
        txt = re.sub(r"<nav>.*?</nav>", lambda m: m.group(0).replace(f'href="{url}"', f'href="{url}" aria-current="page"', 1) if url != "/" else m.group(0), txt, count=1, flags=re.S)
        if rel.parts[0] == "espace" and 'name="robots"' not in txt:
            txt = re.sub(r"<head>", '<head><meta name="robots" content="noindex, nofollow">', txt, count=1)
        if rel.parts[0] not in ("espace", "admin"):
            if 'content="noindex' not in txt:
                txt = referencement(txt, url)
                plan.append(url)
            txt = a_fournir(txt, rel)
        txt = typo(txt)
        if PREVIEW:
            up = "../" * (len(rel.parts) - 1)
            def fix(m):
                attr, path = m.group(1), m.group(2)
                path, _, frag = path.partition("#")
                if path.endswith("/") or path == "": path += "index.html"
                return f'{attr}="{up}{path.lstrip("/")}' + (f"#{frag}" if frag else "") + '"'
            txt = re.sub(r'(href|src)="/(?!/)([^"]*)"', fix, txt)
        elif cfg.get("BASE_PATH"):
            txt = re.sub(r'(href|src|action)="/(?!/)', lambda m: f'{m.group(1)}="{cfg["BASE_PATH"]}/', txt)
        out.write_text(txt)
    else:
        shutil.copy2(f, out)
if not PREVIEW:
    (DIST / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"  <url><loc>{cfg['SITE_URL']}{u}</loc></url>\n" for u in sorted(plan)) + "</urlset>\n")
    # Les pages privées sont exclues par leur balise noindex, que les moteurs ne liraient pas si elles étaient bloquées ici.
    (DIST / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {cfg['SITE_URL']}/sitemap.xml\n")
print("ok", sum(1 for _ in DIST.rglob("*.html")), "pages")
