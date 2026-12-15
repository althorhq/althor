#!/usr/bin/env bash
# Deploy the Althor static site to the VPS (nginx, https://althor.org).
#   ./deploy.sh        build site/index.html from the template, then upload site files
set -euo pipefail
HOST="${HOST:-root@203.194.113.116}"
REMOTE="${REMOTE:-/var/www/althor}"
cd "$(dirname "$0")"
# ./deploy.sh --studio : update the owner panel (/studio, /api/token) and restart it. Its data and keys stay on the server.
if [ "${1:-}" = "--studio" ]; then
  rsync -az --exclude node_modules --exclude data studio/ "$HOST:/opt/althor/studio/"
  ssh "$HOST" "cd /opt/althor/studio && npm ci --omit=dev --silent && systemctl restart althor-studio && systemctl is-active althor-studio"
  exit 0
fi
cd site
python3 build.py
# only what the page serves; template.html, build.py and the engine stay local
rsync -az --human-readable --exclude .DS_Store --exclude '*.tsv' index.html _cdn assets "$HOST:$REMOTE/"
echo "Deployed to https://althor.org"
