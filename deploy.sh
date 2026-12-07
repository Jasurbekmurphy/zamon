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
  read -rp "Domen (masalan bot.zamon.uz): " DOMEN
  read -rsp "Bot tokeni (BotFather'dan, ekranda ko'rinmaydi): " BOT_TOKEN; echo
  read -rp "Admin Telegram ID lari (vergul bilan, bilmasangiz bo'sh qoldiring): " ADMIN_IDS
fi

echo ">>> 1/7 Kerakli dasturlar"
apt-get update -qq
apt-get install -y -qq python3-venv python3-pip nginx certbot python3-certbot-nginx git curl >/dev/null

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
ExecStart=$DIR/venv/bin/gunicorn -w 2 -b 127.0.0.1:8000 app:app
Restart=always
[Install]
WantedBy=multi-user.target
UNIT
systemctl daemon-reload
systemctl enable -q zamon
systemctl restart zamon

echo ">>> 5/7 Nginx va HTTPS"
cat > /etc/nginx/sites-available/zamon <<NGX
server {
    listen 80;
    server_name $DOMEN;
    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host \$host;
        proxy_set_header X-Forwarded-Proto \$scheme;
    }
}
NGX
ln -sf /etc/nginx/sites-available/zamon /etc/nginx/sites-enabled/zamon
nginx -t && systemctl reload nginx
certbot --nginx -d "$DOMEN" --non-interactive --agree-tos --register-unsafely-without-email --redirect || {
  echo "!!! HTTPS sertifikat olinmadi. Domen shu serverga yo'naltirilganini (DNS A yozuvi) va 80/443 portlar ochiqligini tekshiring, keyin skriptni qayta ishga tushiring."; exit 1; }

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
curl -s "https://api.telegram.org/bot$BOT_TOKEN/setMyCommands" -H "Content-Type: application/json" -d '{"commands":[{"command":"start","description":"Boshlash"},{"command":"yordam","description":"Yordam va manzil"},{"command":"id","description":"Telegram ID ni bilish"}]}' ; echo
if [ -n "$ADMIN_IDS" ]; then for A in ${ADMIN_IDS//,/ }; do
curl -s "https://api.telegram.org/bot$BOT_TOKEN/setMyCommands" -H "Content-Type: application/json" -d "{\"scope\":{\"type\":\"chat\",\"chat_id\":$A},\"commands\":[{\"command\":\"bugun\",\"description\":\"Bugungi navbatlar\"},{\"command\":\"hisobot\",\"description\":\"Mijozga hisobot: tel P0301\"},{\"command\":\"keyingi\",\"description\":\"Keyingi kelish: tel sana izoh\"},{\"command\":\"moy\",\"description\":\"Moy eslatmasi: tel kun\"},{\"command\":\"yordam\",\"description\":\"Yordam\"}]}" >/dev/null
done; fi

echo ">>> 7/7 Har kungi eslatmalar (9:00)"
( crontab -l 2>/dev/null | grep -v 'zamon && ' ; echo "0 9 * * * cd $DIR && set -a && . ./.env && set +a && venv/bin/python eslatma.py >> $DIR/eslatma.log 2>&1" ) | crontab -

echo
systemctl is-active --quiet zamon && echo "✅ TAYYOR! Bot ishlayapti." || echo "❗ Xizmat ishlamayapti: journalctl -u zamon -n 50"
echo "   Ilova:  https://$DOMEN/app"
echo "   Tekshirish: Telegramda botga /start yuboring, pastdagi «Ilova» tugmasini bosing."
