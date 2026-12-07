# Har kuni ertalab cron orqali ishga tushadi: eslatmalarni yuboradi.
#   0 9 * * *  cd /opt/zamon && /opt/zamon/venv/bin/python eslatma.py
import datetime
import db
from bot import bot

bugun = datetime.date.today()
ertaga = (bugun + datetime.timedelta(days=1)).isoformat()
NOM = {"moy": "🛢 Moy almashtirish vaqti keldi", "razval": "🎯 Razvalni tekshirish vaqti", "tashrif": "📅 Ertaga tashrifingiz belgilangan", "texxizmat": "🔧 Texnik xizmat vaqti"}

for e in db.bugungi_eslatmalar(ertaga):
    try:
        bot.send_message(e["chat_id"], f"{NOM.get(e['tur'], 'Eslatma')}: {e['sana']}. {e['izoh'] or ''}\nNavbatga yozilish — ilovada.")
        db.eslatma_yuborildi(e["id"])
    except Exception as x:
        print("xato", e["id"], x)

for n in db.navbatlar(sana_dan=ertaga):
    if n["sana"] == ertaga:
        try:
            bot.send_message(n["chat_id"], f"⏰ Eslatma: ertaga {n['vaqt']} da «Zamon Avtoservis»da navbatingiz bor ({n['xizmat']}).")
        except Exception as x:
            print("xato", n["id"], x)
