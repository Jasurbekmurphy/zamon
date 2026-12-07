#!/usr/bin/env bash
# Zamon bot + Mini App: Ubuntu serverga bir buyruq bilan o'rnatish
#   sudo bash deploy.sh
set -e
[ "$(id -u)" = 0 ] || { echo "sudo bilan ishga tushiring: sudo bash deploy.sh"; exit 1; }
DIR=/opt/zamon

echo "=== Zamon Avtoservis: serverga o'rnatish ==="
if [ -f $DIR/.env ]; then
  echo "Oldingi sozlamalar topildi ($DIR/.env) — ular ishlatiladi."
  set -a; . $DIR/.env; set +a
  DOMEN=${WEBAPP_URL#https://}; DOMEN=${DOMEN%/app}
else
  IP=$(curl -s4 https://api.ipify.org || hostname -I | awk '{print $1}')
  DEF="zamon.${IP//./-}.sslip.io"
  echo "Domen bo'lmasa Enter bosing — bepul manzil ishlatiladi: $DEF"
  read -rp "Domen [$DEF]: " DOMEN; DOMEN=${DOMEN:-$DEF}
  read -rsp "Bot tokeni (BotFather'dan, ekranda ko'rinmaydi): " BOT_TOKEN; echo
  read -rp "Admin Telegram ID lari (vergul bilan, bilmasangiz bo'sh qoldiring): " ADMIN_IDS
fi
# bo'sh portni topish (boshqa loyihalarga tegmaslik uchun)
if [ -z "$ZAMON_PORT" ]; then
  ZAMON_PORT=8710
  while ss -ltn | awk '{print $4}' | grep -qE "[:.]$ZAMON_PORT$"; do ZAMON_PORT=$((ZAMON_PORT+1)); done
fi
echo "Ichki port: $ZAMON_PORT,  manzil: https://$DOMEN"
# 80-portni nginx'dan boshqa dastur egallaganmi?
if ss -ltnp | grep -E ':80 ' | grep -vq nginx; then
  echo "!!! 80-port nginx emas, boshqa dastur bilan band:"; ss -ltnp | grep -E ':80 '
  echo "Bu holatni Claude'ga ko'rsating — sozlamani moslab beradi."; exit 1
fi

echo ">>> 1/7 Kerakli dasturlar"
apt-get update -qq
apt-get install -y -qq python3-venv python3-pip certbot python3-certbot-nginx git curl >/dev/null
command -v nginx >/dev/null || apt-get install -y -qq nginx >/dev/null

echo ">>> 2/7 Dastur kodi"
if [ -d $DIR/.git ]; then git -C $DIR pull -q; else git clone -q https://github.com/Jasurbekmurphy/zamon.git $DIR; fi
cd $DIR
python3 -m venv venv
venv/bin/pip install -q -r requirements.txt
venv/bin/python webapp/build.py

echo ">>> 3/7 Sozlamalar"
cat > $DIR/.env <<ENV
BOT_TOKEN=$BOT_TOKEN
WEBAPP_URL=https://$DOMEN/app
ADMIN_IDS=$ADMIN_IDS
ZAMON_PORT=$ZAMON_PORT
ENV
chmod 600 $DIR/.env

echo ">>> 4/7 Doimiy ishlash (systemd)"
cat > /etc/systemd/system/zamon.service <<UNIT
[Unit]
Description=Zamon Avtoservis bot va ilova
After=network.target
[Service]
WorkingDirectory=$DIR
EnvironmentFile=$DIR/.env
ExecStart=$DIR/venv/bin/gunicorn -w 2 -b 127.0.0.1:${ZAMON_PORT} app:app
Restart=always
[Install]
WantedBy=multi-user.target
UNIT
systemctl daemon-reload
systemctl enable -q zamon
systemctl restart zamon

echo ">>> 5/7 Nginx va HTTPS"
if [ ! -f /etc/nginx/sites-available/zamon ]; then
cat > /etc/nginx/sites-available/zamon <<NGX
server {
    listen 80;
    server_name $DOMEN;
    client_max_body_size 12m;
    location / {
        proxy_pass http://127.0.0.1:$ZAMON_PORT;
        proxy_set_header Host \$host;
        proxy_set_header X-Forwarded-Proto \$scheme;
    }
}
NGX
ln -sf /etc/nginx/sites-available/zamon /etc/nginx/sites-enabled/zamon
nginx -t || { echo "!!! nginx sozlamasida xato — boshqa loyihalarni buzmaslik uchun to'xtatildi"; rm -f /etc/nginx/sites-enabled/zamon; exit 1; }
systemctl reload nginx
certbot --nginx -d "$DOMEN" --non-interactive --agree-tos --register-unsafely-without-email --redirect --keep-until-expiring || {
  echo "!!! HTTPS sertifikat olinmadi. Domen shu serverga yo'naltirilganini va 80/443 portlar ochiqligini tekshiring, keyin skriptni qayta ishga tushiring."; exit 1; }
else
  echo "nginx sozlamasi bor — o'zgartirilmaydi"
  grep -q client_max_body_size /etc/nginx/sites-available/zamon || sed -i "0,/server_name $DOMEN;/s//server_name $DOMEN;\n    client_max_body_size 12m;/" /etc/nginx/sites-available/zamon
  grep -q "listen 443" /etc/nginx/sites-available/zamon && grep -q client_max_body_size /etc/nginx/sites-available/zamon && sed -i "s/listen 443 ssl;/listen 443 ssl;\n    client_max_body_size 12m;/" /etc/nginx/sites-available/zamon || true
  nginx -t && systemctl reload nginx
fi

echo ">>> 6/7 Telegram bilan ulash"
SECRET=${BOT_TOKEN%%:*}
curl -s "https://api.telegram.org/bot$BOT_TOKEN/setWebhook" -d "url=https://$DOMEN/webhook/$SECRET" ; echo
curl -s "https://api.telegram.org/bot$BOT_TOKEN/setChatMenuButton" -H "Content-Type: application/json" \
  -d "{\"menu_button\":{\"type\":\"web_app\",\"text\":\"Ilova\",\"web_app\":{\"url\":\"https://$DOMEN/app\"}}}" ; echo

curl -s "https://api.telegram.org/bot$BOT_TOKEN/setMyName" --data-urlencode "name=Zamon Avtoservis" ; echo
curl -s "https://api.telegram.org/bot$BOT_TOKEN/setMyShortDescription" --data-urlencode "short_description=Avto diagnostika: kod yuboring — nosozlik, xavf va narxni o'zbek tilida bilasiz. Navbat va eslatmalar. Paxtaobod." ; echo
curl -s "https://api.telegram.org/bot$BOT_TOKEN/setMyDescription" --data-urlencode "description=«Zamon Avtoservis» — Paxtaobod tumani 2-son texnikumi huzuridagi avtoservis.

🔎 Skaner ko'rsatgan kodni yuboring (masalan P0301) — nima buzilgani, xavfi va taxminiy narxini o'zbek tilida aytamiz.
📅 Ilovada navbatga yoziling, narxni oldindan hisoblang.
🔔 Moy almashtirish va keyingi tashrif eslatmalari.

Xizmatlar: kompyuter diagnostikasi, 3D razval, balans, elektromobil diagnostikasi, avtomoyka.
📍 Shovruq MFY, Chamanzor ko'chasi, 70-uy." ; echo
curl -s "https://api.telegram.org/bot$BOT_TOKEN/setMyCommands" -H "Content-Type: application/json" -d '{"commands":[{"command":"start","description":"Boshlash"},{"command":"savollar","description":"Ko‘p beriladigan savollar"},{"command":"yordam","description":"Yordam va manzil"},{"command":"id","description":"Telegram ID ni bilish"}]}' ; echo
if [ -n "$ADMIN_IDS" ]; then for A in ${ADMIN_IDS//,/ }; do
curl -s "https://api.telegram.org/bot$BOT_TOKEN/setMyCommands" -H "Content-Type: application/json" -d "{\"scope\":{\"type\":\"chat\",\"chat_id\":$A},\"commands\":[{\"command\":\"bugun\",\"description\":\"Bugungi navbatlar\"},{\"command\":\"hisobot\",\"description\":\"Mijozga hisobot: tel P0301\"},{\"command\":\"keyingi\",\"description\":\"Keyingi kelish: tel sana izoh\"},{\"command\":\"moy\",\"description\":\"Moy eslatmasi: tel kun\"},{\"command\":\"yordam\",\"description\":\"Yordam\"}]}" >/dev/null
done; fi

echo ">>> 7/7 Har kungi eslatmalar (9:00)"
( crontab -l 2>/dev/null | grep -v 'zamon && ' ; echo "0 9 * * * cd $DIR && set -a && . ./.env && set +a && venv/bin/python eslatma.py >> $DIR/eslatma.log 2>&1" ) | crontab -

echo
systemctl is-active --quiet zamon && echo "✅ TAYYOR! Bot ishlayapti." || echo "❗ Xizmat ishlamayapti: journalctl -u zamon -n 50"
echo "   Ilova:  https://$DOMEN/app"
echo "   Tekshirish: Telegramda botga /start yuboring, pastdagi «Ilova» tugmasini bosing."
