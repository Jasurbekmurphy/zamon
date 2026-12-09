# O'z serverga joylash (Ubuntu) — bot + Mini App

Telegram Mini App faqat **HTTPS** manzilda ochiladi. Domen bo'lmasa, `deploy.sh` bepul manzil beradi: `zamon.<IP-chiziqcha bilan>.sslip.io` (masalan `zamon.13-140-188-11.sslip.io`).
Skript boshqa loyihalarga tegmaydi: bo'sh ichki portni o'zi topadi (8710 dan), nginx'ga faqat o'z manzili uchun alohida sozlama qo'shadi.

> ⚠️ Serverda boshqa loyihalar ham bor. nginx sozlamasini qo'lda o'zgartirsangiz, **har doim** avval `sudo nginx -t`, keyin `sudo systemctl reload nginx`. Bitta saytdagi xato hamma saytni to'xtatadi. Batafsil: `CLAUDE.md`.

**Eng oson yo'l:**
```
curl -O https://raw.githubusercontent.com/Jasurbekmurphy/zamon/main/deploy.sh
sudo bash deploy.sh
```
Quyida — qo'lda bajarish uchun batafsil qadamlar.

## 1. O'rnatish
```bash
sudo apt update && sudo apt install -y python3-venv nginx certbot python3-certbot-nginx git
sudo git clone https://github.com/Jasurbekmurphy/zamon.git /opt/zamon
cd /opt/zamon && sudo python3 -m venv venv && sudo venv/bin/pip install -r requirements.txt
sudo venv/bin/python webapp/build.py
```

## 2. Sozlamalar fayli `/opt/zamon/.env`
```
BOT_TOKEN=BotFather bergan token
WEBAPP_URL=https://DOMEN/app
ADMIN_IDS=123456789,987654321
```
`ADMIN_IDS` — usta va direktorning Telegram ID raqamlari. Ularni bilish uchun botga `/id` yuboring.

## 3. Doimiy ishlash (systemd) `/etc/systemd/system/zamon.service`
```
[Unit]
Description=Zamon bot
After=network.target
[Service]
WorkingDirectory=/opt/zamon
EnvironmentFile=/opt/zamon/.env
ExecStart=/opt/zamon/venv/bin/gunicorn -w 2 -b 127.0.0.1:8000 app:app
Restart=always
[Install]
WantedBy=multi-user.target
```
```bash
sudo systemctl daemon-reload && sudo systemctl enable --now zamon
```

## 4. Nginx va HTTPS `/etc/nginx/sites-available/zamon`
```
server {
    server_name DOMEN;
    location / { proxy_pass http://127.0.0.1:8000; proxy_set_header Host $host; proxy_set_header X-Forwarded-Proto $scheme; }
}
```
```bash
sudo ln -s /etc/nginx/sites-available/zamon /etc/nginx/sites-enabled/ && sudo nginx -t && sudo systemctl reload nginx
sudo certbot --nginx -d DOMEN
```

## 5. Botni ulash
- Brauzerda bir marta oching: `https://DOMEN/sozlash/<tokenning ikki nuqtagacha qismi>` → "Webhook o'rnatildi".
- @BotFather → `/mybots` → bot → **Bot Settings → Menu Button** → URL: `https://DOMEN/app`, nom: `Ilova`.
  Shunda chatning pastida «Ilova» tugmasi chiqadi va Mini App ochiladi.

## 6. Eslatmalar (har kuni 9:00)
```bash
sudo crontab -e
0 9 * * * cd /opt/zamon && set -a && . ./.env && set +a && venv/bin/python eslatma.py
```

## Yangilash
```bash
cd /opt/zamon && sudo git pull && sudo venv/bin/python webapp/build.py && sudo systemctl restart zamon
```

## Server ishlamasa — kompyuterda sinash
`token.txt` ga token yozing va `python bot.py` (bot ishlaydi, Mini App esa faqat HTTPS serverda).
Ilova dizaynini ko'rish: `webapp/index.html?demo=1` faylini brauzerda oching.
