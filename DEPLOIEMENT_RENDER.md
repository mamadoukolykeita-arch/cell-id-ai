# Déployer CELL-ID AI sur Render (URL publique permanente)

URL obtenue (permanente) : `https://<nom-du-service>.onrender.com`

## 1) Mettre le projet sur GitHub (à faire une fois)
Dans le dossier du projet :
```bash
cd ~/Documents/cell-id-ai
git init
git add .
git commit -m "CELL-ID AI prêt pour déploiement"
```
Puis crée un dépôt sur https://github.com/new (sans README) et pousse :
```bash
git remote add origin https://github.com/<TON_COMPTE>/<TON_DEPOT>.git
git branch -M main
git push -u origin main
```

## 2) Créer le service sur Render
1. Crée un compte sur https://render.com (gratuit) et connecte ton GitHub.
2. Clique **New +** → **Blueprint**.
3. Sélectionne le dépôt GitHub du projet. Render détecte `render.yaml`.
4. Clique **Apply**. Render va :
   - installer les dépendances (`pip install -r requirements.txt`)
   - initialiser la base (`flask --app app init-db`)
   - entraîner les modèles IA (`flask --app app train-ml`)
   - démarrer l'app avec gunicorn

## 3) Accéder à ton application (permanent)
- L'URL est affichée dans le tableau de bord Render, ex. `https://cell-id-ai.onrender.com`.
- Ouvre l'URL → page **Créer un compte** → inscris-toi → connecte-toi.
- Le lien est permanent (ne change pas). Sur le plan gratuit, le service peut se mettre en veille après inactivité : le premier chargement peut prendre ~30-60 s.

## 4) (Optionnel) Créer un compte admin
Dans Render → ton service → **Shell** :
```bash
flask --app app create-admin ton@email.com
```

## Notes
- La base SQLite est stockée sur le disque persistant (`/var/data/cellid.db`) déclaré dans `render.yaml` (plan avec disque). Si tu restes sur un plan sans disque, remplace `DATABASE_URL` par une base Postgres/MySQL externe pour garder les données.
- `SECRET_KEY` et `FORCE_HTTPS=1` sont gérés par `render.yaml`.
- Ne commite jamais ton fichier `.env` (déjà ignoré par `.gitignore`).
