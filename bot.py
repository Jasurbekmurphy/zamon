# Zamon Avtoservis — diagnostika Telegram-boti (namoyish versiyasi)
# Ishga tushirish: pip install pyTelegramBotAPI  ->  python bot.py
import csv, os, re, datetime
import telebot
from telebot import types

HERE = os.path.dirname(os.path.abspath(__file__))
TOKEN = os.environ.get("BOT_TOKEN") or open(os.path.join(HERE, "token.txt"), encoding="utf-8").read().strip()
bot = telebot.TeleBot(TOKEN, threaded=False)

def load_base():
    with open(os.path.join(HERE, "bilim_bazasi.csv"), encoding="utf-8") as f:
        return {r["kod"].upper(): r for r in csv.DictReader(f, delimiter=";")}

BASE = load_base()
BELGI = {"past": "🟢 PAST", "o'rtacha": "🟡 O'RTACHA", "yuqori": "🔴 YUQORI"}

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

def menyu():
    m = types.ReplyKeyboardMarkup(resize_keyboard=True)
    m.add("📅 Navbatga yozilish", "ℹ️ Yordam")
    return m

@bot.message_handler(commands=["start"])
def start(msg):
    bot.send_message(msg.chat.id,
        "Assalomu alaykum! «Zamon Avtoservis» diagnostika botiga xush kelibsiz.\n\n"
        "Skaner ko'rsatgan nosozlik kodini yuboring, masalan: P0301\n"
        "Bir nechta kodni bo'sh joy bilan yuborish mumkin: P0301 P0171", reply_markup=menyu())

@bot.message_handler(func=lambda m: m.text == "ℹ️ Yordam")
def yordam(msg):
    bot.send_message(msg.chat.id, f"Bazada {len(BASE)} ta kod bor. Kodni yuboring: P0420\n"
                     "Manzil: Paxtaobod tumani, Shovruq MFY, Chamanzor ko'chasi, 70-uy.")

@bot.message_handler(func=lambda m: m.text == "📅 Navbatga yozilish")
def navbat(msg):
    m = types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
    m.add(types.KeyboardButton("📞 Telefon raqamni yuborish", request_contact=True))
    bot.send_message(msg.chat.id, "Telefon raqamingizni yuboring, usta siz bilan bog'lanadi.", reply_markup=m)

@bot.message_handler(content_types=["contact"])
def kontakt(msg):
    with open(os.path.join(HERE, "navbat.csv"), "a", encoding="utf-8") as f:
        f.write(f"{datetime.datetime.now():%Y-%m-%d %H:%M};{msg.contact.first_name};{msg.contact.phone_number}\n")
    bot.send_message(msg.chat.id, "✅ Navbatga yozildingiz. Usta tez orada qo'ng'iroq qiladi.", reply_markup=menyu())

@bot.message_handler(func=lambda m: True)
def kodlar(msg):
    kodlar = re.findall(r"\b[PBCU][0-9A-F]{4}\b", (msg.text or "").upper())
    if not kodlar:
        bot.send_message(msg.chat.id, "Kodni P0301 ko'rinishida yuboring.", reply_markup=menyu())
        return
    for k in kodlar:
        bot.send_message(msg.chat.id, hisobot(k), reply_markup=menyu())

if __name__ == "__main__":
    bot.remove_webhook()
    print("Bot ishga tushdi. To'xtatish: Ctrl+C")
    bot.infinity_polling()
