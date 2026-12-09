# Zamon loyihasi — ishlovchilar uchun qoidalar

Bu fayl loyiha ustida ishlaydigan har bir dasturchi va Claude sessiyasi uchun.

## Server (umumiy, bir nechta loyiha bor)

Server (13.140.188.11) da Zamon'dan tashqari 5–6 ta boshqa loyiha ishlaydi. Ular bitta nginx'dan foydalanadi.

1. **nginx sozlamasini o'zgartirgach, qayta yuklashdan oldin HAR DOIM tekshiring:**
   ```
   sudo nginx -t && sudo systemctl reload nginx
   ```
   `nginx -t` xato bersa — reload qilmang, avval xatoni tuzating. Bitta saytdagi xato serverdagi HAMMA saytni to'xtatadi.
2. Faqat o'z fayllarimizga tegining: `/opt/zamon`, `/etc/nginx/sites-available/zamon`, `zamon.service`. Boshqa loyihalarning sozlamalari, konteynerlari va portlariga tegmang.
3. Ichki port `.env` dagi `ZAMON_PORT` da (8710 dan boshlab bo'sh port tanlangan). Uni boshqa loyiha bilan to'qnashtirmang.
4. Yangilash: `sudo bash /opt/zamon/deploy.sh` — u `.env` ni saqlaydi va nginx'ni o'zgartirishdan oldin `nginx -t` qiladi.

## Ma'lum holatlar (2026-12-09)

- `careerlab` loyihasining `careerlab-api-1` va `careerlab-worker-1` konteynerlari to'xtovsiz qayta ishga tushib turibdi. Bu Zamon'ga ta'sir qilmaydi; u loyiha egasiga xabar berilgan bo'lishi kerak. Ularga tegmang.

## Xavfsizlik

- Bot tokeni faqat serverdagi `/opt/zamon/.env` da (yoki kompyuterda `token.txt`). GitHub'ga, chatga, skrinshotga qo'ymang.
