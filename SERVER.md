# Botni serverga joylash (PythonAnywhere, bepul)

Bot internetda doim ishlaydi, kompyuter yoqiq turishi shart emas.

1. **pythonanywhere.com** da ro'yxatdan o'ting: "Beginner" — bepul.
2. **Consoles → Bash** ni oching va yozing:
   ```
   git clone https://github.com/Jasurbekmurphy/zamon.git
   pip install --user pyTelegramBotAPI flask
   ```
3. **Web → Add a new web app → Manual configuration → Python 3.10**.
4. Shu sahifadagi **WSGI configuration file** havolasini oching, ichidagi hamma narsani o'chirib, quyidagini yozing (TOKEN o'rniga BotFather bergan tokenni qo'ying) va **Save** bosing:
   ```python
   import os, sys
   os.environ["BOT_TOKEN"] = "TOKEN"
   path = "/home/FOYDALANUVCHI_NOMI/zamon"
   if path not in sys.path:
       sys.path.insert(0, path)
   from flask_app import app as application
   ```
   `FOYDALANUVCHI_NOMI` — PythonAnywhere'dagi loginingiz.
5. **Web** sahifasida yashil **Reload** tugmasini bosing.
6. Brauzerda bir marta oching (raqam — tokenning ikki nuqtagacha bo'lgan qismi):
   `https://FOYDALANUVCHI_NOMI.pythonanywhere.com/sozlash/123456789`
   "Webhook o'rnatildi" yozuvi chiqadi.
7. Telegramda botga `P0301` yuboring — javob kelsa, tayyor.

**Muhim:**
- Kompyuterdagi `python bot.py` ni bu vaqtda ishlatmang: u webhookni o'chirib qo'yadi. Unday bo'lsa, 6-qadamni qayta bajaring.
- Bilim bazasini yangilash: GitHub'da `bilim_bazasi.csv` ni tahrirlang, keyin PythonAnywhere Bash'da `cd zamon && git pull` va Web → **Reload**.
- Bepul akkaunt 3 oyda bir marta Web sahifasida "Run until 3 months from today" tugmasini bosishni so'raydi.
