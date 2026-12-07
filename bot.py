# Zamon Avtoservis — Telegram-bot (mijoz + usta/admin)
# Kompyuterda sinash: python bot.py  (serverda app.py ishlatiladi)
import csv, os, re, datetime
import telebot
from telebot import types
import db

HERE = os.path.dirname(os.path.abspath(__file__))
TOKEN = os.environ.get("BOT_TOKEN") or open(os.path.join(HERE, "token.txt"), encoding="utf-8").read().strip()
WEBAPP_URL = os.environ.get("WEBAPP_URL", "")          # masalan: https://zamon.uz/app
ADMINS = {int(x) for x in os.environ.get("ADMIN_IDS", "").replace(" ", "").split(",") if x}
bot = telebot.TeleBot(TOKEN, threaded=False)

def load_base():
    with open(os.path.join(HERE, "bilim_bazasi.csv"), encoding="utf-8") as f:
        return {r["kod"].upper(): r for r in csv.DictReader(f, delimiter=";")}

BASE = load_base()

def _csv(nom):
    with open(os.path.join(HERE, nom), encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter=";"))

TABLO = {r["kod"]: r for r in _csv("tablo_kodlari.csv")}
BELGILAR = _csv("belgilar.csv")
BELGI = {"past": "🟢 PAST", "o'rtacha": "🟡 O'RTACHA", "yuqori": "🔴 YUQORI"}
KOD_RE = r"\b[PBCU][0-9A-F]{4}\b"

def som(x):
    return f"{int(x):,}".replace(",", " ")

def hisobot(kod):
    r = BASE.get(kod)
    if not r:
        return f"❔ {kod} — bu kod hozircha bazada yo'q. Ustamiz tekshirib, javob beradi."
    return (f"🔧 {kod} — {r['tavsif']}\n"
            f"Xavf darajasi: {BELGI.get(r['xavf'], r['xavf'])}\n"
            f"Ehtimoliy sabab: {r['sabab']}\n"
            f"Tavsiya: {r['tavsiya']}\n"
            f"Taxminiy narx: {som(r['narx_min'])}–{som(r['narx_max'])} so'm")

def tablo(kod):
    r = TABLO.get(kod)
    if not r:
        return f"❔ Tablo kodi {kod} — bazada yo'q. Mashina modelini yozib, ustaga yuboring."
    return (f"📟 Tablo kodi {kod}: {r['tavsif']}\n"
            f"Xavf darajasi: {BELGI.get(r['xavf'], r['xavf'])}\n"
            f"Nima qilish kerak: {r['tavsiya']}")

def jami_narx(kodlar):
    rr = [BASE[k] for k in kodlar if k in BASE]
    if not rr:
        return ""
    lo = sum(int(r["narx_min"]) for r in rr); hi = sum(int(r["narx_max"]) for r in rr)
    return f"\n💰 Jami taxminiy ta'mir: {som(lo)}–{som(hi)} so'm"

def ilova_tugmasi():
    m = types.InlineKeyboardMarkup()
    if WEBAPP_URL:
        m.add(types.InlineKeyboardButton("📱 Ilovani ochish", web_app=types.WebAppInfo(WEBAPP_URL)))
    return m

def menyu(chat_id=None):
    """Raqam hali yo'q bo'lsa — raqam tugmasi; bor bo'lsa — klaviatura olib tashlanadi."""
    m = db.mijoz(chat_id) if chat_id else None
    if m and m.get("telefon"):
        return ilova_tugmasi() if WEBAPP_URL else types.ReplyKeyboardRemove()
    k = types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
    k.add(types.KeyboardButton("📞 Raqamni yuborish", request_contact=True))
    return k

def tugma(chat_id):
    return ilova_tugmasi() if WEBAPP_URL else types.ReplyKeyboardRemove()

def admin(msg):
    return msg.from_user.id in ADMINS

@bot.message_handler(commands=["start"])
def start(msg):
    db.mijoz_saqla(msg.chat.id, ism=msg.from_user.first_name)
    bot.send_message(msg.chat.id,
        "Assalomu alaykum! «Zamon Avtoservis» botiga xush kelibsiz.\n\n"
        "📟 Tablodagi raqamni (masalan: 79) yoki skaner kodini (P0301) yuboring — nima buzilgani, xavfi va nima qilish kerakligini aytamiz.\n"
        "✍️ Yoki muammoni o'z so'zingiz bilan yozing — ustaga boradi, javob shu yerga keladi.\n"
        "📱 Ilovada: navbatga yozilish, narx kalkulyatori, eslatmalar va diagnostika tarixi.\n"
        + ("" if (db.mijoz(msg.chat.id) or {}).get("telefon") else "\n📞 Pastdagi tugma orqali raqamingizni yuboring — usta hisobot va eslatmalarni sizga yuboradi."),
        reply_markup=types.ReplyKeyboardRemove() if (db.mijoz(msg.chat.id) or {}).get("telefon") else menyu(msg.chat.id))
    if WEBAPP_URL:
        bot.send_message(msg.chat.id, "Ilovani ochish uchun tugmani bosing:", reply_markup=ilova_tugmasi())

@bot.message_handler(func=lambda m: m.text == "ℹ️ Yordam")
def eski_tugma(msg):
    # eski klaviaturani olib tashlash
    bot.send_message(msg.chat.id, "Menyu yangilandi. Tablodagi raqamni, skaner kodini yoki savolingizni yozing.", reply_markup=types.ReplyKeyboardRemove())
    if WEBAPP_URL:
        bot.send_message(msg.chat.id, "Ilova:", reply_markup=ilova_tugmasi())

@bot.message_handler(commands=["id"])
def myid(msg):
    bot.send_message(msg.chat.id, f"Sizning Telegram ID: {msg.from_user.id}")

@bot.message_handler(commands=["yordam"])
def yordam(msg):
    t = (f"Bazada {len(BASE)} ta kod bor. Kodni yuboring: P0420\n"
         "Manzil: Paxtaobod tumani, Shovruq MFY, Chamanzor ko'chasi, 70-uy.")
    if admin(msg):
        t += ("\n\n👨‍🔧 Usta buyruqlari:\n"
              "/hisobot <telefon yoki mashina raqami> P0301 P0171 — mijozga hisobot\n"
              "/keyingi <telefon> <2027-03-15> [izoh] — keyingi tashrif\n"
              "/moy <telefon> [kun, standart 90] — moy eslatmasi\n"
              "/bugun — bugungi navbatlar")
    bot.send_message(msg.chat.id, t, reply_markup=menyu(msg.chat.id))

@bot.message_handler(content_types=["contact"])
def kontakt(msg):
    db.mijoz_saqla(msg.chat.id, ism=msg.contact.first_name, telefon=msg.contact.phone_number)
    bot.send_message(msg.chat.id, "✅ Raqamingiz saqlandi. Endi usta hisobot va eslatmalarni sizga yubora oladi.", reply_markup=types.ReplyKeyboardRemove())
    if WEBAPP_URL:
        bot.send_message(msg.chat.id, "Nosozlikni tekshirish, navbat va eslatmalar — ilovada:", reply_markup=ilova_tugmasi())

SAVOLLAR = [
    ("Ish vaqti qanday?", "Servis: har kuni 9:00–18:00. Avtomoyka (o'zi-o'ziga xizmat): 24/7."),
    ("Manzil qayerda?", "Paxtaobod tumani, Shovruq MFY, Chamanzor ko'chasi, 70-uy (2-son texnikum hududi)."),
    ("Qanday to'lash mumkin?", "Naqd, Click, Payme va bank kartasi. Moyka postlari — Click/Payme yoki NFC karta."),
    ("Navbatsiz kelsam bo'ladimi?", "Bo'ladi, lekin ilovada navbatga yozilsangiz kutmaysiz."),
    ("Diagnostika qancha turadi va qancha vaqt oladi?", "Kompyuter diagnostikasi — 60 000 so'm, 20–30 daqiqa. Hisobot Telegramga o'zbek tilida keladi."),
    ("Elektromobil va gibridga xizmat qilasizmi?", "Ha: maxsus izolyatsiyalangan asbob va o'qitilgan usta bilan diagnostika — 100 000 so'm."),
    ("Moyni qachon almashtirish kerak?", "Odatda har 7 500–10 000 km yoki 3–6 oyda (moy turiga qarab). Ilova va bot eslatib turadi."),
    ("O'quvchilar ishlaydimi, sifat kafolati bormi?", "O'quvchilar faqat usta nazoratida, xavfsiz ishlarda yordam beradi. Har bir ishga usta javob beradi va kafolat beriladi."),
    ("Ehtiyot qismni o'zim olib kelsam bo'ladimi?", "Bo'ladi — faqat ish haqi olinadi. Xohlasangiz, usta mos qismni tavsiya qiladi."),
    ("Kod bazada chiqmasa-chi?", "Kodni botga yuboring — usta tekshirib, javob beradi va kod bazaga qo'shiladi."),
]

@bot.message_handler(commands=["savollar"])
def savollar(msg):
    bot.send_message(msg.chat.id, "❓ Ko'p beriladigan savollar\n\n" + "\n\n".join(f"• {q}\n{a}" for q, a in SAVOLLAR), reply_markup=menyu(msg.chat.id))

@bot.message_handler(content_types=["photo"])
def rasm(msg):
    m = db.mijoz(msg.chat.id) or {}
    for a in ADMINS:
        try:
            bot.send_photo(a, msg.photo[-1].file_id, caption=f"📷 Mijoz rasmi: {m.get('ism') or msg.from_user.first_name} {m.get('telefon') or ''}\n{m.get('model') or ''} {m.get('mashina') or ''}\n{msg.caption or ''}")
        except Exception:
            pass
    bot.send_message(msg.chat.id, "📷 Rasm ustaga yuborildi. Tez orada javob beramiz.")

# ---------- usta / admin ----------
def _mijoz_yoki_xato(msg, q):
    m = db.mijoz_top(q)
    if not m:
        bot.send_message(msg.chat.id, f"❗ «{q}» bo'yicha mijoz topilmadi. Mijoz botga /start bosib, raqamini yuborgan bo'lishi kerak.")
    return m

@bot.message_handler(commands=["hisobot"], func=admin)
def admin_hisobot(msg):
    p = msg.text.split(maxsplit=1)
    if len(p) < 2:
        return bot.send_message(msg.chat.id, "Namuna: /hisobot 901234567 P0301 P0171")
    kodlar = re.findall(KOD_RE, p[1].upper())
    q = re.sub(KOD_RE, "", p[1].upper()).strip()
    m = _mijoz_yoki_xato(msg, q)
    if not m or not kodlar:
        return
    matn = "📋 «Zamon Avtoservis» diagnostika hisoboti\n" + f"Sana: {db.now()}\n\n" + "\n\n".join(hisobot(k) for k in kodlar) + jami_narx(kodlar)
    bot.send_message(m["chat_id"], matn, reply_markup=ilova_tugmasi())
    db.hisobot_qosh(m["chat_id"], m.get("mashina") or "", " ".join(kodlar), msg.from_user.first_name)
    bot.send_message(msg.chat.id, f"✅ Hisobot {m.get('ism') or ''} ga yuborildi.")

@bot.message_handler(commands=["keyingi"], func=admin)
def admin_keyingi(msg):
    p = msg.text.split(maxsplit=3)
    if len(p) < 3:
        return bot.send_message(msg.chat.id, "Namuna: /keyingi 901234567 2027-03-15 razvalni qayta tekshirish")
    m = _mijoz_yoki_xato(msg, p[1])
    if not m:
        return
    izoh = p[3] if len(p) > 3 else "keyingi tashrif"
    db.eslatma_qosh(m["chat_id"], "tashrif", p[2], izoh)
    bot.send_message(m["chat_id"], f"📅 Usta keyingi tashrifingizni belgiladi: {p[2]} — {izoh}. Bir kun oldin eslatamiz.")
    bot.send_message(msg.chat.id, "✅ Belgilandi.")

@bot.message_handler(commands=["moy"], func=admin)
def admin_moy(msg):
    p = msg.text.split()
    if len(p) < 2:
        return bot.send_message(msg.chat.id, "Namuna: /moy 901234567 90")
    m = _mijoz_yoki_xato(msg, p[1])
    if not m:
        return
    kun = int(p[2]) if len(p) > 2 and p[2].isdigit() else 90
    sana = (datetime.date.today() + datetime.timedelta(days=kun)).isoformat()
    db.eslatma_qosh(m["chat_id"], "moy", sana, "moy almashtirish vaqti")
    bot.send_message(m["chat_id"], f"🛢 Moy almashtirildi. Keyingi almashtirish: {sana}. O'sha kuni eslatamiz.")
    bot.send_message(msg.chat.id, f"✅ Moy eslatmasi: {sana}")

@bot.message_handler(commands=["bugun"], func=admin)
def admin_bugun(msg):
    bugun = datetime.date.today().isoformat()
    nn = [n for n in db.navbatlar(sana_dan=bugun) if n["sana"] == bugun]
    if not nn:
        return bot.send_message(msg.chat.id, "Bugun navbat yo'q.")
    bot.send_message(msg.chat.id, "📅 Bugungi navbatlar:\n" + "\n".join(f"{n['vaqt']} — {n['xizmat']} — {n.get('ism') or ''} {n.get('telefon') or ''}" for n in nn))

# ---------- mijoz: kod, tablo raqami yoki savol ----------
def ustaga_savol(chat_id, ism, matn):
    m = db.mijoz(chat_id) or {}
    sarlavha = f"❓ Mijoz savoli: {m.get('ism') or ism or ''} {m.get('telefon') or ''}\n{m.get('model') or ''} {m.get('mashina') or ''}\n\n{matn}\n\n↩️ Javob berish uchun shu xabarga «Reply» qiling."
    yuborildi = False
    for a in ADMINS:
        try:
            x = bot.send_message(a, sarlavha)
            db.savol_qosh(a, x.message_id, chat_id, matn); yuborildi = True
        except Exception:
            pass
    return yuborildi

@bot.message_handler(func=lambda m: m.from_user.id in ADMINS and m.reply_to_message is not None)
def admin_javob(msg):
    egasi = db.savol_egasi(msg.chat.id, msg.reply_to_message.message_id)
    if not egasi:
        return bot.send_message(msg.chat.id, "Bu xabar mijoz savoliga tegishli emas.")
    bot.send_message(egasi, f"👨‍🔧 Usta javobi:\n{msg.text}", reply_markup=menyu(egasi))
    bot.send_message(msg.chat.id, "✅ Javob mijozga yuborildi.")

@bot.message_handler(func=lambda m: True)
def kodlar(msg):
    t = (msg.text or "").strip()
    kk = re.findall(KOD_RE, t.upper())
    if kk:
        return bot.send_message(msg.chat.id, "\n\n".join(hisobot(k) for k in kk) + jami_narx(kk) +
                         "\n\nAniq tashxis uchun diagnostikaga yoziling (ilovada «Navbat»).", reply_markup=menyu(msg.chat.id))
    raqamlar = re.findall(r"\b\d{1,3}\b", t)
    if raqamlar and len(re.sub(r"[\d\s,;.]", "", t)) == 0:
        return bot.send_message(msg.chat.id, "\n\n".join(tablo(k) for k in raqamlar) +
                         "\n\nℹ️ Bu raqamlar Chevrolet (Cobalt, Onix, Tracker, Spin) tablosida chiqadi.", reply_markup=menyu(msg.chat.id))
    if ustaga_savol(msg.chat.id, msg.from_user.first_name, t):
        bot.send_message(msg.chat.id, "📨 Savolingiz ustaga yuborildi, javob shu yerga keladi.\n\nMaslahat: tablodagi raqamni (masalan 79) yoki skaner kodini (P0301) yuborsangiz, darhol javob olasiz.")
    else:
        bot.send_message(msg.chat.id, "Tablodagi raqamni (masalan 79) yoki skaner kodini (P0301) yuboring yoki ilovani oching.", reply_markup=menyu(msg.chat.id))

def admin_xabar(matn):
    for a in ADMINS:
        try:
            bot.send_message(a, matn)
        except Exception:
            pass

if __name__ == "__main__":
    bot.remove_webhook()
    print("Bot ishga tushdi. To'xtatish: Ctrl+C")
    bot.infinity_polling()
