#!/bin/zsh
# Démarre l'application CELL-ID AI et ouvre le lien public avec un sous-domaine fixe.
# À utiliser quand le lien ne répond plus (Mac redémarré, tunnel fermé, etc.).

cd "$(dirname "$0")" || exit 1

echo "=== CELL-ID AI : lien public ==="

if ! lsof -tiTCP:5001 -sTCP:LISTEN >/dev/null 2>&1; then
  echo "Démarrage de l'application locale..."
  nohup ./venv/bin/python -m flask --app app run --host 0.0.0.0 --port 5001 > /tmp/cellid_app.log 2>&1 &
  sleep 3
else
  echo "Application locale déjà active."
fi

echo "Lien public : https://cellid-ai-mamadou-final.loca.lt"
echo "Si une page 'Click to continue' apparaît, cliquez dessus."
echo "Gardez cette fenêtre ouverte tant que vous voulez que le lien fonctionne."
echo ""

pkill -f "localtunnel --port 5001 --subdomain cellid-ai-mamadou-final" >/dev/null 2>&1 || true
npx -y localtunnel --port 5001 --subdomain cellid-ai-mamadou-final
