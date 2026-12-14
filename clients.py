"""Génère les espaces clients chiffrés : clients/<id>/contenu.html -> src/espace/<dossier>/index.html
Usage : python3 clients.py   (nécessite npx staticrypt@3)
Les sources en clair (clients/) ne doivent JAMAIS être publiées dans le dépôt."""
import json, pathlib, subprocess, tempfile, shutil
ROOT = pathlib.Path(__file__).parent
CL = ROOT / "clients"
css = (ROOT/"src/assets/tokens.css").read_text() + (ROOT/"src/assets/site.css").read_text()
logo = (ROOT/"src/assets/topo_horizontal_couleur.svg").read_text()
cfg = json.loads((CL/"clients.json").read_text())
salt = json.loads((CL/"staticrypt-salt.json").read_text())["salt"]
for cid, c in cfg.items():
    body = (CL/cid/"contenu.html").read_text()
    page = f"""<!doctype html><html lang="fr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex, nofollow">
<title>Topo — {c['nom']}</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Signika:wght@400;700&family=Fira+Sans:wght@400;500;700&family=Fira+Sans+Condensed:wght@400;500&display=swap">
<style>{css}</style></head><body>
<header class="entete"><div class="conteneur" style="padding-top:16px;padding-bottom:16px"><div style="width:220px">{logo}</div></div></header>
<main>{body}</main>
<footer class="pied" data-theme="ubac"><div class="conteneur"><p class="legende">Espace réservé. Merci de ne pas transférer ce lien ni le mot de passe.</p></div></footer>
</body></html>"""
    tmp = pathlib.Path(tempfile.mkdtemp()); src = tmp/"index.html"; src.write_text(page)
    out = ROOT/"src/espace"/c["dossier"]; out.mkdir(parents=True, exist_ok=True)
    subprocess.run(["npx","staticrypt",str(src),"-p",c["mot_de_passe"],"-d",str(tmp/"out"),"--short","--salt",salt,
        "--remember","30",
        "--template-title","Espace client Topo",
        "--template-instructions","Saisissez le mot de passe qui vous a été transmis.",
        "--template-placeholder","Mot de passe","--template-button","Accéder",
        "--template-remember","Se souvenir de moi pendant 30 jours",
        "--template-error","Mot de passe incorrect.",
        "--template-toggle-show","Afficher","--template-toggle-hide","Masquer",
        "--template-color-primary","#1B4A4A","--template-color-secondary","#F4F1EB"],
        check=True, cwd=tempfile.gettempdir())
    shutil.copy(tmp/"out"/"index.html", out/"index.html"); shutil.rmtree(tmp)
    print(cid, "->", f"/espace/{c['dossier']}/")
