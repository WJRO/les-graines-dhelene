#!/usr/bin/env python3
"""Génère dist/ : template.html + content.json -> HTML complet (lisible par Google sans JavaScript).
Cloudflare Pages : commande de build `python3 build.py`, dossier de sortie `dist`. Aucune dépendance (bibliothèque standard)."""
import json, re, shutil, datetime
from html import escape as e
from pathlib import Path

SITE_URL = "http://helene.wjro.fr"  # domaine de test ; à remplacer par le vrai domaine (https) à la mise en ligne. Sert au canonical, sitemap, aperçus
ROOT, DIST = Path(__file__).parent, Path(__file__).parent / "dist"
SPROUT = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1" stroke-linecap="round">'
          '<path d="M12 22V10"/><path d="M12 10C12 5 15.5 2 21 2c0 5-3.5 8-9 8z"/><path d="M12 14c0-3.5-3-6.5-9-6.5 0 3.5 3 6.5 9 6.5z"/></svg>')

c = json.loads((ROOT / "content.json").read_text(encoding="utf-8"))
g = lambda k: c.get(k) or ""
safe = lambda u: u if re.match(r"(https?://|/)", u or "") else ""  # le CMS ne peut pas injecter javascript:
booking = safe(g("bookingUrl"))
phone_href = e(re.sub(r"\s", "", g("phone")))
abs_url = lambda p: p if p.startswith("http") else SITE_URL + "/" + p.lstrip("/")


def btn(label, cls="btn"):
    return f'<a class="{cls}" href="{e(booking)}">{label}</a>' if booking else ""


def portrait():
    return f'<img src="{e(safe(g("aboutImage")))}" alt="{e(g("name"))}">' if safe(g("aboutImage")) else SPROUT


def services():
    groups = {}
    for s in c.get("services", []):
        groups.setdefault(s.get("category") or "Autres", []).append(s)
    out = []
    for cat, items in groups.items():
        cards = []
        for s in items:
            url = safe(s.get("bookingUrl")) or booking  # lien du soin d'abord, sinon le lien général
            tag = "a" if url else "article"
            attrs = (f' href="{e(url)}" target="_blank" rel="noopener" aria-label="{e("Réserver : %s, %s" % (s["title"], s["price"]))}"') if url else ""
            book = f'<span class="book"><span>Réserver ce soin · {e(s["price"])}</span><span class="arrow">→</span></span>' if url else ""
            img = f'<img src="{e(safe(s["image"]))}" alt="{e(s["title"])}" loading="lazy">' if safe(s.get("image")) else ""
            cards.append(f'<{tag} class="service"{attrs}>{book}{img}<div><h4>{e(s["title"])}</h4><p>{e(s["description"])}</p>'
                         f'<div class="meta"><span>{e(s["duration"])}</span><span class="price">{e(s["price"])}</span></div></div></{tag}>')
        out.append(f'<div class="group"><h3>{e(cat)}</h3><div class="services">{"".join(cards)}</div></div>')
    return "".join(out)


def json_ld():
    offers = []
    for s in c.get("services", []):
        m = re.search(r"(\d+(?:[.,]\d+)?)\s*€", s.get("price", ""))
        offer = {"@type": "Offer", "priceCurrency": "EUR", "itemOffered": {"@type": "Service", "name": s["title"], "description": s["description"]}}
        if m:
            offer["price"] = m.group(1).replace(",", ".")  # « Sur demande » : pas de prix
        offers.append(offer)
    d = {"@context": "https://schema.org", "@type": "HealthAndBeautyBusiness", "name": g("brand"), "url": SITE_URL + "/",
         "description": g("description"), "telephone": g("phone"), "email": g("email"),
         "areaServed": {"@type": "AdministrativeArea", "name": "La Réunion"},
         "founder": {"@type": "Person", "name": g("name"), "jobTitle": g("title")},
         "hasOfferCatalog": {"@type": "OfferCatalog", "name": "Soins et tarifs", "itemListElement": offers}}
    if safe(g("aboutImage")):
        d["image"] = abs_url(g("aboutImage"))
    return json.dumps(d, ensure_ascii=False, indent=1).replace("</", "<\\/")  # jamais de </script> dans le JSON


def head():
    title, desc = e(g("seoTitle") or g("brand")), e(g("description"))
    img = f'<meta property="og:image" content="{e(abs_url(g("aboutImage")))}">\n<meta name="twitter:card" content="summary_large_image">' if safe(g("aboutImage")) \
        else '<meta name="twitter:card" content="summary">'
    return f'''<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{SITE_URL}/">
<meta property="og:type" content="website">
<meta property="og:locale" content="fr_FR">
<meta property="og:site_name" content="{e(g("brand"))}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{SITE_URL}/">
{img}
<script type="application/ld+json">
{json_ld()}
</script>'''


parts = {
    "head": head(),
    "announcement": f'<div class="announce">{e(g("announcement"))}</div>' if g("announcement") else "",
    "brand": e(g("brand")), "title": e(g("title")), "heroTitle": e(g("heroTitle")), "intro": e(g("intro")),
    "location": e(g("location")), "aboutTitle": e(g("aboutTitle")), "credentials": e(g("credentials")),
    "disclaimer": e(g("disclaimer")), "year": str(datetime.date.today().year),
    "booking_hero": btn("Prendre rendez-vous"), "booking_services": btn("Réserver en ligne"),
    "booking_contact": btn("Prendre rendez-vous en ligne"),
    "portrait": portrait(),
    "values": "".join(f'<div><h3>{e(v["title"])}</h3><p>{e(v["text"])}</p></div>' for v in c.get("values", [])),
    "steps": "".join(f'<li><h3>{e(s["title"])}</h3><p>{e(s["text"])}</p></li>' for s in c.get("steps", [])),
    "specialties": "".join(f'<div class="specialty"><h3>{e(s["title"])}</h3><p>{e(s["text"])}</p></div>' for s in c.get("specialties", [])),
    "about": "".join(f"<p>{e(p)}</p>" for p in re.split(r"\n\s*\n", g("about")) if p.strip()),
    "services": services(),
    "testimonials": "".join(f'<figure><blockquote>{e(t["text"])}</blockquote><figcaption>— {e(t["name"])}</figcaption></figure>' for t in c.get("testimonials", [])),
    "contact_links": f'<a href="tel:{phone_href}">{e(g("phone"))}</a>\n      <a href="mailto:{e(g("email"))}">{e(g("email"))}</a>',
}

html = (ROOT / "template.html").read_text(encoding="utf-8")
for k, v in parts.items():
    html = html.replace(f"<!--@{k}-->", v)
assert "<!--@" not in html, "marqueur de template non remplacé : " + re.search(r"<!--@\w+-->", html).group(0)

shutil.rmtree(DIST, ignore_errors=True)
DIST.mkdir()
(DIST / "index.html").write_text(html, encoding="utf-8")
(DIST / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE_URL}/sitemap.xml\n", encoding="utf-8")
(DIST / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                                  f'  <url><loc>{SITE_URL}/</loc><lastmod>{datetime.date.today()}</lastmod></url>\n</urlset>\n', encoding="utf-8")
if (ROOT / "_redirects").is_file():  # redirections des anciennes pages Wix
    shutil.copy(ROOT / "_redirects", DIST / "_redirects")
if (ROOT / "images").is_dir():  # photos téléversées par Hélène via Pages CMS
    shutil.copytree(ROOT / "images", DIST / "images")
print(f"dist/ prêt : {len(html) // 1024} Ko, {len(c.get('services', []))} soins, {len(c.get('testimonials', []))} témoignages")
