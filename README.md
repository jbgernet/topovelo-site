# Site Topo, stratégies vélo

Site statique de topovelo.fr. `python3 build.py` assemble `src/` dans `dist/` ; GitHub Actions publie `dist/` sur GitHub Pages à chaque push sur `main`.

- `config.json` : réglages (lien Cal.com, identifiant Umami, adresse du formulaire, chemin de base).
- `src/_partials/` : en-tête, pied de page et blocs communs.
- `src/espace/` : espaces clients, **chiffrés** par `clients.py` (StatiCrypt). Les sources en clair et les mots de passe ne sont jamais versionnés.
