# Zamon Avtoservis — diagnostika boti

«Zamon Avtoservis» MChJ (Paxtaobod tumani 2-son texnikumi huzuridagi spin-off korxona) uchun Telegram-bot.
Skaner ko'rsatgan OBD-II nosozlik kodini mijozga o'zbek tilida tushuntiradi: nima buzilgan, xavf darajasi, tavsiya va taxminiy narx. Navbatga yozilish ham bor.

## Fayllar
| Fayl | Vazifasi |
|---|---|
| `bot.py` | bot kodi |
| `bilim_bazasi.csv` | kodlar bazasi (Excel'da ochiladi, ajratuvchi `;`) |
| `requirements.txt` | kerakli kutubxona |
| `Procfile` | serverda ishga tushirish buyrug'i |
| `KORSATMA.md` | to'liq qo'llanma |
| `flask_app.py`, `SERVER.md` | serverda (webhook) ishlatish va joylash qo'llanmasi |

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
