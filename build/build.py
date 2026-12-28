"""Génère le site statique « Démarches sans erreur » dans ../docs (GitHub Pages).
Usage : python3 build.py [URL_DE_BASE]"""
import re, subprocess, sys, html, json
from pathlib import Path
B = Path(__file__).resolve().parent
ROOT = B.parent
OUT = ROOT / "docs"
BASE = (sys.argv[1] if len(sys.argv) > 1 else "https://antoinefonk.github.io/demarches-sans-erreur").rstrip("/")
G = "https://antoinemelody.gumroad.com/l/"
THEMES = {
 "emploi":    dict(nom="Rupture conventionnelle", fiche=G+"10-erreurs-rupture-conventionnelle", fiche_t="Les 10 erreurs qui vous font perdre de l'argent", guide=G+"rupture-conventionnelle", guide_t="Rupture conventionnelle : partez avec le maximum", prix="19 €", plus="simulateur Excel, 7 modèles de courriers, checklist"),
 "naissance": dict(nom="Naissance et jeunes parents", fiche=G+"10-erreurs-bebe", fiche_t="Les 10 erreurs qui coûtent cher aux jeunes parents", guide=G+"bebe-sans-erreur", guide_t="Bébé arrive sans erreur", prix="29 €", plus="simulateur Excel, 6 modèles de lettres, checklist"),
 "mdph":      dict(nom="Handicap de l'enfant et MDPH", fiche=G+"10-erreurs-mdph", fiche_t="Les 10 erreurs qui font refuser le dossier MDPH", guide=G+"dossier-mdph-enfant", guide_t="Dossier MDPH de mon enfant, sans erreur", prix="29 €", plus="simulateur du complément AEEH, 9 modèles de courriers"),
 "retraite":  dict(nom="Retraite", fiche=G+"10-erreurs-retraite", fiche_t="Les 10 erreurs qui font baisser votre retraite", guide=G+"ma-retraite-sans-erreur", guide_t="Ma retraite sans erreur", prix="29 €", plus="tableur d'estimation, 3 modèles de courriers, checklist"),
 "logement":  dict(nom="Propriétaires bailleurs", fiche=G+"10-erreurs-bailleurs", fiche_t="Les 10 erreurs qui coûtent cher aux propriétaires", guide=G+"louer-sans-erreur", guide_t="Louer sans erreur", prix="39 €", plus="simulateur Excel, 8 lettres prêtes à l'emploi"),
 "reversion": dict(nom="Pension de réversion", fiche=G+"10-erreurs-reversion?utm_source=site", fiche_t="Pension de réversion : les 10 erreurs à éviter", guide=G+"reversion-sans-erreur?utm_source=site", guide_t="Pension de réversion sans erreur", prix="29 €", plus="un simulateur Excel, 4 modèles de courriers et une checklist"),
 "succession":dict(nom="Succession et donations", fiche=None, fiche_t="", guide=G+"succession-sans-erreur?utm_source=site", guide_t="Succession sans erreur", prix="29 €", plus="un simulateur Excel des droits de succession"),
 "parent-age":dict(nom="Parent âgé et dépendance", fiche=G+"10-erreurs-parent-age", fiche_t="Aider un parent âgé : les 10 erreurs qui coûtent cher", guide=G+"aider-ses-parents", guide_t="Aider ses parents sans se ruiner", prix="34 €", plus="simulateur Excel, 6 modèles de courriers"),
}
CSS = (B / "style.css").read_text()

def md(t):
    return subprocess.run(["pandoc", "-f", "markdown-auto_identifiers", "-t", "html5", "--wrap=none"],
                          input=t, capture_output=True, text=True, check=True).stdout

def parse(p):
    t = p.read_text()
    m = re.match(r"---\n(.*?)\n---\n(.*)", t, re.S)
    meta = {}
    for line in m[1].splitlines():
        k, v = line.split(":", 1); meta[k.strip()] = v.strip().strip('"')
    meta["slug"] = p.stem; meta["body"] = m[2]
    return meta

def cta(th, where):
    c = THEMES[th]
    if not c["fiche"]:
        return f'''<aside class="cta {where}"><div class="k">Guide complet</div>
<p><b>« {html.escape(c["guide_t"])} »</b> ({c["prix"]}) : toutes les étapes, les délais et les pièges, avec {c["plus"]}.</p>
<a class="btn" href="{c["guide"]}">Voir le guide</a></aside>'''
    return f'''<aside class="cta {where}"><div class="k">Fiche gratuite</div>
<p><b>{html.escape(c["fiche_t"])}</b> : l'essentiel en quelques pages, à télécharger gratuitement.</p>
<a class="btn" href="{c["fiche"]}">Recevoir la fiche gratuite</a>
<p class="small">Pour tout faire sans erreur : le guide complet <a href="{c["guide"]}">« {html.escape(c["guide_t"])} »</a> ({c["prix"]}), avec {c["plus"]}.</p></aside>'''

def page(title, desc, body, canon, extra=""):
    return f'''<!doctype html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title><meta name="description" content="{html.escape(desc)}"><link rel="canonical" href="{canon}">
<meta property="og:title" content="{html.escape(title)}"><meta property="og:description" content="{html.escape(desc)}"><meta property="og:type" content="article"><meta property="og:url" content="{canon}">
<style>{CSS}</style>{extra}</head><body><header><a class="brand" href="{BASE}/">Démarches <span>sans erreur</span></a></header><main>{body}</main>
<footer><p>Démarches sans erreur · guides pratiques écrits par Antoine Melody, à partir des sources officielles (service-public.fr, caf.fr, ameli.fr, code.travail.gouv.fr…). Articles d'information générale, qui ne remplacent pas un conseil personnalisé.</p><p><a href="https://antoinemelody.gumroad.com">Tous les guides</a></p></footer></body></html>'''

def main():
    OUT.mkdir(exist_ok=True)
    arts = sorted((parse(p) for p in (ROOT / "articles").glob("*.md")), key=lambda a: a["slug"])
    arts = [a for a in arts if a.get("publish", "oui") != "non"]  # publish: non = brouillon (produit pas encore en ligne)
    for a in arts:
        th = a["theme"]; canon = f'{BASE}/{a["slug"]}.html'
        ld = json.dumps({"@context": "https://schema.org", "@type": "Article", "headline": a["title"], "description": a["description"],
                         "datePublished": a["date"], "author": {"@type": "Person", "name": "Antoine Melody"}, "mainEntityOfPage": canon}, ensure_ascii=False)
        body = f'''<article><div class="crumb"><a href="{BASE}/">Accueil</a> › {html.escape(THEMES[th]["nom"])}</div><h1>{html.escape(a["title"])}</h1>
<p class="meta">Par Antoine Melody · mis à jour le {a["date"][8:10]}/{a["date"][5:7]}/{a["date"][:4]}</p>
{md(a["body"])}{cta(th, "end")}</article>'''
        (OUT / f'{a["slug"]}.html').write_text(page(a["title"], a["description"], body, canon, f'<script type="application/ld+json">{ld}</script>'))
    # accueil
    parts = ['<section class="hero"><h1>Les démarches qui comptent, sans erreur</h1><p>Retraite, réversion, naissance, rupture conventionnelle, MDPH, location, parent âgé, succession : les règles 2026-2027 expliquées simplement, avec les chiffres officiels et ce qu\'il faut faire.</p></section>']
    for th, c in THEMES.items():
        items = "".join(f'<li><a href="{a["slug"]}.html">{html.escape(a["title"])}</a><p>{html.escape(a["description"])}</p></li>' for a in arts if a["theme"] == th)
        foot = f'<p class="small">Fiche gratuite : <a href="{c["fiche"]}">{html.escape(c["fiche_t"])}</a></p>' if c["fiche"] else f'<p class="small">Guide complet : <a href="{c["guide"]}">{html.escape(c["guide_t"])}</a></p>'
        if items:
            parts.append(f'<section class="theme"><h2>{html.escape(c["nom"])}</h2><ul>{items}</ul>{foot}</section>')
    (OUT / "index.html").write_text(page("Démarches sans erreur : retraite, naissance, emploi, MDPH, logement", "Guides pratiques et articles à jour 2026 pour réussir vos démarches : retraite, congé de naissance, rupture conventionnelle, AEEH et MDPH, location, aide à un parent âgé.", "".join(parts), BASE + "/"))
    last = max(a["date"] for a in arts)
    urls = [(BASE + "/", last)] + [(f'{BASE}/{a["slug"]}.html', a["date"]) for a in arts]
    (OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(f"<url><loc>{u}</loc><lastmod>{d}</lastmod></url>" for u, d in urls) + "</urlset>\n")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n")
    (OUT / ".nojekyll").write_text("")
    (OUT / "googlef7544cc784834127.html").write_text("google-site-verification: googlef7544cc784834127.html")  # Search Console
    print(len(arts), "articles ->", OUT)

main()
