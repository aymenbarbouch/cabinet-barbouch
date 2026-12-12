# BARBOUCH
Python 3.10+ sans dépendance pour générer les pages. Depuis un dossier propre, lancer `python build.py` puis ouvrir dist/index.html. La maquette interdit l’indexation. Les WebP restent inchangés.

Après validation des textes et du domaine, lancer `python build.py https://example.test` en remplaçant cette origine par celle retenue. Contrôler le dossier release et ne publier que son contenu, sur HTTPS. Régénérer dans un répertoire propre à chaque livraison. Aucune publication automatique. Vérifier les URL et le sitemap dans Google Search Console, Bing Webmaster Tools et Baidu après validation de propriété. Renseigner le domaine dans OpenSEO.

Tests avec Playwright Python et Chromium après les deux générations via `python test.py`. CHROME permet de préciser le chemin de Chromium.

## Actualités
Créer un JSON par évolution dans news/ nommé AAAA-MM-JJ-sujet.json, avec un slug unique ASCII, une date ISO, le lien source HTTPS du JORT vérifié, et fr, en, zh-Hans contenant chacun un tableau de chaînes (titre puis paragraphes). Utiliser approved à false jusqu’à la validation juridique et linguistique, puis true. Vérifier les dates d’application et dispositions transitoires. Ne jamais déposer de brouillon confidentiel dans ce dépôt public.
