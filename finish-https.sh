#!/usr/bin/env bash
# Waits until althor.org resolves to the VPS, then gets the certificate and enables the HTTPS server block.
set -uo pipefail
IP=203.194.113.116; HOST=root@$IP
for i in $(seq 1 180); do
  a=$(dig +short althor.org @8.8.8.8 | tail -1); w=$(dig +short www.althor.org @8.8.8.8 | tail -1)
  [ "$a" = "$IP" ] && [ "$w" = "$IP" ] && break
  sleep 60
done
[ "$a" = "$IP" ] || { echo "DNS-NOT-READY after 3h (althor.org=$a www=$w)"; exit 1; }
echo "DNS ok $(date -u +%H:%M)"; sleep 30
ssh $HOST 'certbot certonly --webroot -w /var/www/althor -d althor.org -d www.althor.org --non-interactive --agree-tos --register-unsafely-without-email --keep-until-expiring 2>&1 | tail -2
test -f /etc/letsencrypt/live/althor.org/fullchain.pem || { echo CERT-FAILED; exit 1; }
cat > /etc/nginx/conf.d/althor.org.conf <<"CONF"
# althor.org: Althor static site from /var/www/althor, behind the SNI router like the other sites
server {
    listen 80;
    listen [::]:80;
    server_name althor.org www.althor.org;
    location /.well-known/acme-challenge/ { root /var/www/althor; }
    location / { return 301 https://althor.org$request_uri; }
}

server {
    listen 127.0.0.1:8443 ssl http2 proxy_protocol;
    server_name althor.org www.althor.org;
    ssl_certificate /etc/letsencrypt/live/althor.org/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/althor.org/privkey.pem;
    root /var/www/althor;
    index index.html;
    absolute_redirect off;

    if ($host = www.althor.org) { return 301 https://althor.org$request_uri; }

    add_header Strict-Transport-Security "max-age=31536000" always;
    add_header X-Content-Type-Options nosniff always;
    add_header X-Frame-Options DENY always;
    add_header Referrer-Policy strict-origin-when-cross-origin always;
    add_header Permissions-Policy "camera=(), microphone=(), geolocation=()" always;
    add_header Content-Security-Policy "default-src '\''self'\''; script-src '\''self'\'' '\''unsafe-inline'\''; style-src '\''self'\'' '\''unsafe-inline'\''; font-src '\''self'\'' data:; img-src '\''self'\'' data: blob:; media-src '\''self'\''; connect-src '\''self'\''; frame-ancestors '\''none'\''; base-uri '\''self'\''; form-action '\''none'\''" always;

    gzip on;
    gzip_types text/css application/javascript text/plain application/json image/svg+xml;

    location = / { add_header Cache-Control "no-cache"; try_files /index.html =404; }
    location /_cdn/ { expires 30d; add_header Cache-Control "public"; }
    location /assets/ { expires 7d; add_header Cache-Control "public"; }
    location / { try_files $uri $uri/ =404; }
}
CONF
nginx -t 2>&1 | tail -1 && systemctl reload nginx && echo NGINX-RELOADED'
sleep 3
echo "HTTPS: $(curl -s -o /dev/null -w "%{http_code}" https://althor.org/) www: $(curl -s -o /dev/null -w "%{http_code} %{redirect_url}" https://www.althor.org/)"
