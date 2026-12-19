# CELL-ID AI — backend Flask (SQLite en local, Postgres recommandé en production)

Plateforme pédagogique de vérification de concordance génétique entre deux profils STR (13 loci CODIS).
Le logiciel n'analyse que des profils produits par un laboratoire : données synthétiques ou autorisées uniquement.

## Accès public (lien partageable)
Lien public actuel : voir `/tmp/cellid_public_url.txt` ou le fichier `CELL-ID-AI-LIEN.txt` sur le Bureau. Le raccourci `CELL-ID-AI-PUBLIC.webloc` s’ouvre directement dessus.

Le tunnel Cloudflare (HTTP/2) est relancé automatiquement par un LaunchAgent. Son URL change à chaque redémarrage du tunnel : après un redémarrage du Mac, double-clique `COPIER_LIEN_BUREAU.command` pour rafraîchir le raccourci du Bureau. Si le lien ne répond pas, double-clique `DEMARRER_LIEN_PUBLIC.command`.

⚠️ Ce lien dépend de ton Mac : il fonctionne tant que ton Mac est allumé/connecté. Pour une disponibilité 24h/24 avec une URL fixe, déploie sur Render (`DEPLOIEMENT_RENDER.md`).

## Parcours utilisateur
- **Mot de passe oublié** : lien à usage unique valable 30 min. Envoyé par e-mail si `SMTP_HOST` est configuré, sinon affiché à l’écran en mode démonstration (voir `.env.example`).
- **Mon compte** : chaque utilisateur change son e-mail et/ou son mot de passe lui-même (mot de passe actuel requis).
- **Import de profils** : fichiers CSV, TSV, TXT et XLSX (100 Ko max) directement dans les zones A et B, avec validation stricte des loci/allèles.
- **Rapport PDF** : téléchargement d’un rapport propre par analyse (bouton après analyse ou lien « PDF » dans l’historique). Le détail des loci est relu depuis la base, jamais depuis le navigateur.
- **Graphiques** : courbes ROC (un contre tous, AUC), barres de métriques et matrice de confusion, générés en SVG côté serveur (compatibles CSP stricte, aucun script externe).
- **PWA installable** : voir `INSTALLATION_PWA.md`.

## Installation (MacBook + VS Code)
```bash
brew install mysql && brew services start mysql
mysql -u root -p < schema.sql            # crée la base, puis créez l'utilisateur 'cellid' (voir fin de schema.sql)
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env                     # renseigner SECRET_KEY et DATABASE_URL
flask --app app init-db                  # (ou schema.sql)
flask --app app train-ml                 # entraîne forêt aléatoire, arbre de décision et régression linéaire, affiche les métriques
flask --app app create-admin vous@mail.com
flask --app app run                      # http://127.0.0.1:5000
pytest -q tests                          # 14 tests
```

## Structure
- `cellid/engine.py` : parsing validé, concordance par locus, rapport de vraisemblance (correction θ), p-valeur par simulation, indice d'anomalie
- `cellid/ml.py` : module IA — classification (RandomForest + arbre de décision) et régression linéaire (score d'anomalie). Métriques d'évaluation : accuracy, précision, rappel, F1, matrice de confusion, MAE, RMSE, R². Entraîné sur scénarios synthétiques, test indépendant plus bruité. Endpoint `GET /api/metrics` (authentifié) and `ml.evaluate()`.
- `cellid/report.py` : génération du rapport PDF à partir des analyses stockées
- `cellid/charts.py` : graphiques SVG (ROC, métriques, matrice de confusion)
- `app.py` : authentification, réinitialisation, compte, import, rapports, API, journal d’audit chaîné, CLI
- `schema.sql` : MySQL 8 (users, analyses, audit_log)

## Sécurités implémentées
bcrypt + politique de mot de passe (12+), verrouillage après 5 échecs, limitation de débit, protection CSRF,
cookies HttpOnly/SameSite=Strict (Secure si FORCE_HTTPS=1), CSP stricte avec nonce, en-têtes Talisman,
requêtes ORM paramétrées, aucune donnée saisie injectée en HTML, session de 20 min, rôles analyste/admin,
audit chaîné par SHA-256 vérifiable, **aucun profil brut stocké** (empreintes et résultats seulement), compte MySQL à moindres privilèges.

## Limites à citer dans le mémoire
Fréquences alléliques synthétiques ; 13 loci ; parenté non modélisée ; le modèle ML est entraîné et testé sur des données simulées
(circularité) : à valider sur profils réels autorisés ; résultat non probant juridiquement.
