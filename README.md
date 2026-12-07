# Zamon Avtoservis — diagnostika boti

«Zamon Avtoservis» MChJ (Paxtaobod tumani 2-son texnikumi huzuridagi spin-off korxona) uchun Telegram-bot.
Skaner ko'rsatgan OBD-II nosozlik kodini mijozga o'zbek tilida tushuntiradi: nima buzilgan, xavf darajasi, tavsiya va taxminiy narx. Telegram ichida ochiladigan ilova (Mini App): uyda nosozlikni tekshirish, onlayn navbat, narx kalkulyatori, eslatmalar; usta paneli: hisobot yuborish, keyingi kelish va moy eslatmasini belgilash.

## Fayllar
| Fayl | Vazifasi |
|---|---|
| `bot.py` | bot kodi |
| `bilim_bazasi.csv` | kodlar bazasi (Excel'da ochiladi, ajratuvchi `;`) |
| `requirements.txt` | kerakli kutubxona |
| `Procfile` | serverda ishga tushirish buyrug'i |
| `KORSATMA.md` | to'liq qo'llanma |
| `app.py` | server: Mini App, API, bot webhook |
| `db.py` | ma'lumotlar bazasi (SQLite) |
| `webapp/` | Telegram Mini App (ilova) |
| `eslatma.py` | har kungi eslatmalar (cron) |
| `SERVER.md` | o'z serverga joylash qo'llanmasi |

## Ishga tushirish
```
pip install -r requirements.txt
```
Tokenni **hech qachon GitHub'ga qo'ymang**. Ikki yo'l:
- kompyuterda: `token.txt` fayliga yozing (u `.gitignore` da, GitHub'ga chiqmaydi);
- serverda: `BOT_TOKEN` muhit o'zgaruvchisi (environment variable) sifatida kiriting.

```
python bot.py
```

## Bilim bazasini to'ldirish
`bilim_bazasi.csv` ga yangi qator qo'shing: `kod;tavsif;sabab;xavf;tavsiya;narx_min;narx_max`.
`xavf` — `past`, `o'rtacha` yoki `yuqori`. Har bir yangi kodni usta tasdiqlaydi.
