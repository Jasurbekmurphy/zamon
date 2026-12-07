# Server (webhook) versiyasi: PythonAnywhere yoki boshqa hosting uchun.
# Telegram xabarni shu manzilga yuboradi, kompyuter yoqiq turishi shart emas.
import os
import telebot
from flask import Flask, request, abort
from bot import bot, TOKEN

app = Flask(__name__)
SECRET = TOKEN.split(":")[0]  # manzil oxiri — boshqalar topa olmasligi uchun

@app.route("/")
def index():
    return "Zamon diagnostika boti ishlayapti"

@app.route(f"/webhook/{SECRET}", methods=["POST"])
def webhook():
    if request.headers.get("content-type") != "application/json":
        abort(403)
    update = telebot.types.Update.de_json(request.get_data().decode("utf-8"))
    bot.process_new_updates([update])
    return "ok"

@app.route(f"/sozlash/{SECRET}")
def sozlash():
    # Brauzerda bir marta ochiladi: https://SAYT/sozlash/<raqam> — webhookni o'rnatadi
    url = request.url_root.replace("http://", "https://") + f"webhook/{SECRET}"
    bot.remove_webhook()
    bot.set_webhook(url=url)
    return f"Webhook o'rnatildi: {url}"
