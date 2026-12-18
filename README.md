# CELL-ID AI — backend Flask + MySQL

Plateforme pédagogique de vérification de concordance génétique entre deux profils STR (13 loci CODIS).
Le logiciel n'analyse que des profils produits par un laboratoire : données synthétiques ou autorisées uniquement.

## Accès public (lien partageable)
Lien public actuel : https://cellid-ai-mamadou-final.loca.lt
Si le lien ne répond plus, double-clique sur `DEMARRER_LIEN_PUBLIC.command` (ou exécute-le dans le Terminal). Il relance l’application et le tunnel avec le même sous-domaine.

⚠️ Ce lien dépend de ton Mac : il fonctionne tant que ton Mac est allumé/connecté et que la fenêtre du tunnel reste ouverte. Pour une disponibilité 24h/24, déploie sur Render (`DEPLOIEMENT_RENDER.md`).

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
pytest -q tests                          # 9 tests
```

## Structure
- `cellid/engine.py` : parsing validé, concordance par locus, rapport de vraisemblance (correction θ), p-valeur par simulation, indice d'anomalie
- `cellid/ml.py` : module IA — classification (RandomForest + arbre de décision) et régression linéaire (score d'anomalie). Métriques d'évaluation : accuracy, précision, rappel, F1, matrice de confusion, MAE, RMSE, R². Entraîné sur scénarios synthétiques, test indépendant plus bruité. Endpoint `GET /api/metrics` (authentifié) and `ml.evaluate()`.
- `app.py` : authentification, API, journal d'audit chaîné, CLI
- `schema.sql` : MySQL 8 (users, analyses, audit_log)

## Sécurités implémentées
bcrypt + politique de mot de passe (12+), verrouillage après 5 échecs, limitation de débit, protection CSRF,
cookies HttpOnly/SameSite=Strict (Secure si FORCE_HTTPS=1), CSP stricte avec nonce, en-têtes Talisman,
requêtes ORM paramétrées, aucune donnée saisie injectée en HTML, session de 20 min, rôles analyste/admin,
audit chaîné par SHA-256 vérifiable, **aucun profil brut stocké** (empreintes et résultats seulement), compte MySQL à moindres privilèges.

## Limites à citer dans le mémoire
Fréquences alléliques synthétiques ; 13 loci ; parenté non modélisée ; le modèle ML est entraîné et testé sur des données simulées
(circularité) : à valider sur profils réels autorisés ; résultat non probant juridiquement.
