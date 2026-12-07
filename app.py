# Zamon server: Telegram Mini App (ilova) + API + bot webhook
# Ishga tushirish (server): gunicorn -w 2 -b 127.0.0.1:8000 app:app
import os, json, hmac, hashlib, datetime, uuid
from urllib.parse import parse_qsl
import telebot
from flask import Flask, request, abort, jsonify, send_from_directory
import db
from bot import bot, TOKEN, BASE, ADMINS, hisobot, jami_narx, ilova_tugmasi, admin_xabar, som, ustaga_savol

HERE = os.path.dirname(os.path.abspath(__file__))
app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 12 * 1024 * 1024
RASM_DIR = os.path.join(HERE, "rasmlar"); os.makedirs(RASM_DIR, exist_ok=True)
SECRET = TOKEN.split(":")[0]
DEV = os.environ.get("DEV") == "1"   # faqat sinov uchun
VAQTLAR = [f"{h:02d}:00" for h in range(9, 18)]

# ---------- Telegram foydalanuvchisini tekshirish ----------
def foydalanuvchi():
    init = request.headers.get("X-Init-Data", "")
    if DEV and request.headers.get("X-Dev-User"):
        return {"id": int(request.headers["X-Dev-User"]), "first_name": "Sinov"}
    pairs = dict(parse_qsl(init, keep_blank_values=True))
    h = pairs.pop("hash", None)
    if not h:
        abort(401)
    dcs = "\n".join(f"{k}={v}" for k, v in sorted(pairs.items()))
    key = hmac.new(b"WebAppData", TOKEN.encode(), hashlib.sha256).digest()
    if not hmac.compare_digest(hmac.new(key, dcs.encode(), hashlib.sha256).hexdigest(), h):
        abort(401)
    return json.loads(pairs.get("user", "{}"))

def is_admin(u):
    return u.get("id") in ADMINS

# ---------- sahifalar ----------
@app.route("/")
def index():
    return "Zamon Avtoservis serveri ishlayapti"

@app.route("/app")
@app.route("/app/")
def webapp():
    return send_from_directory(os.path.join(HERE, "webapp"), "index.html")

# ---------- ochiq API ----------
@app.route("/api/xizmatlar")
def xizmatlar():
    return jsonify([{"kod": k, "nomi": n, "narx": p, "daqiqa": d} for k, n, p, d in db.XIZMATLAR])

@app.route("/api/kod")
def kod():
    out = []
    for k in request.args.get("q", "").upper().replace(",", " ").split():
        r = BASE.get(k)
        out.append({"kod": k, "topildi": bool(r), **({kk: r[kk] for kk in ("tavsif", "sabab", "xavf", "tavsiya", "narx_min", "narx_max")} if r else {})})
    return jsonify(out)

@app.route("/api/bandlik")
def bandlik():
    sana = request.args.get("sana", "")
    band = db.band_vaqtlar(sana)
    return jsonify([{"vaqt": v, "band": v in band} for v in VAQTLAR])

# ---------- mijoz API ----------
@app.route("/api/men")
def men():
    u = foydalanuvchi()
    db.mijoz_saqla(u["id"], ism=u.get("first_name"))
    bugun = datetime.date.today().isoformat()
    return jsonify({"mijoz": db.mijoz(u["id"]), "admin": is_admin(u),
                    "navbatlar": db.navbatlar(u["id"], bugun), "eslatmalar": db.eslatmalar(u["id"]),
                    "hisobotlar": db.hisobotlar(u["id"]), "holat": db.holat(u["id"]),
                    "tarix": db.xizmat_tarixi(u["id"])[:20], "rasmlar": db.rasmlar(u["id"])})

@app.route("/api/profil", methods=["POST"])
def profil():
    u = foydalanuvchi(); d = request.json or {}
    km = "".join(ch for ch in str(d.get("km") or "") if ch.isdigit())
    db.mijoz_saqla(u["id"], mashina=d.get("mashina"), model=d.get("model"), telefon=d.get("telefon"), yil=d.get("yil"), km=int(km) if km else None)
    return jsonify(ok=True)

@app.route("/api/savol", methods=["POST"])
def savol():
    u = foydalanuvchi(); d = request.json or {}
    matn = (d.get("matn") or "").strip()
    if not matn:
        return jsonify(ok=False, xato="Savolni yozing"), 400
    if not ustaga_savol(u["id"], u.get("first_name"), matn):
        return jsonify(ok=False, xato="Hozircha usta ulanmagan"), 503
    return jsonify(ok=True)

@app.route("/api/rasm", methods=["POST"])
def rasm():
    u = foydalanuvchi(); f = request.files.get("rasm")
    if not f:
        return jsonify(ok=False, xato="Rasm tanlanmadi"), 400
    ext = os.path.splitext(f.filename or "")[1].lower()
    if ext not in (".jpg", ".jpeg", ".png", ".webp", ".heic"):
        ext = ".jpg"
    nom = uuid.uuid4().hex + ext; yol = os.path.join(RASM_DIR, nom); f.save(yol)
    izoh = request.form.get("izoh", "")
    db.rasm_qosh(u["id"], nom, izoh)
    m = db.mijoz(u["id"]) or {}
    for a in ADMINS:
        try:
            with open(yol, "rb") as fh:
                bot.send_photo(a, fh, caption=f"📷 Mijoz rasmi: {m.get('ism') or ''} {m.get('telefon') or ''}\n{m.get('model') or ''} {m.get('mashina') or ''}\n{izoh}")
        except Exception:
            pass
    return jsonify(ok=True)

@app.route("/rasmlar/<nom>")
def rasm_fayl(nom):
    return send_from_directory(RASM_DIR, os.path.basename(nom))

@app.route("/api/navbat", methods=["POST"])
def navbat():
    u = foydalanuvchi(); d = request.json or {}
    xiz = {k: n for k, n, _, _ in db.XIZMATLAR}
    nomlar = [xiz[x] for x in d.get("xizmatlar", []) if x in xiz]
    sana, vaqt = d.get("sana", ""), d.get("vaqt", "")
    if not nomlar or vaqt not in VAQTLAR or sana < datetime.date.today().isoformat():
        return jsonify(ok=False, xato="Xizmat, sana va vaqtni tanlang"), 400
    if vaqt in db.band_vaqtlar(sana):
        return jsonify(ok=False, xato="Bu vaqt band, boshqasini tanlang"), 409
    db.mijoz_saqla(u["id"], ism=u.get("first_name"), mashina=d.get("mashina"), model=d.get("model"), telefon=d.get("telefon"))
    db.navbat_qosh(u["id"], ", ".join(nomlar), sana, vaqt, d.get("izoh", ""))
    m = db.mijoz(u["id"]) or {}
    try:
        bot.send_message(u["id"], f"✅ Navbatga yozildingiz: {sana}, {vaqt}\nXizmat: {', '.join(nomlar)}\nBir kun oldin eslatamiz.")
    except Exception:
        pass
    admin_xabar(f"🆕 Yangi navbat: {sana} {vaqt}\n{', '.join(nomlar)}\n{m.get('ism') or ''} {m.get('telefon') or ''} {m.get('mashina') or ''}")
    return jsonify(ok=True)

# ---------- admin API ----------
@app.route("/api/admin/navbatlar")
def a_navbatlar():
    u = foydalanuvchi()
    if not is_admin(u): abort(403)
    return jsonify(db.navbatlar(sana_dan=datetime.date.today().isoformat()))

@app.route("/api/admin/eslatma", methods=["POST"])
def a_eslatma():
    u = foydalanuvchi()
    if not is_admin(u): abort(403)
    d = request.json or {}
    m = db.mijoz_top(d.get("qidiruv", ""))
    if not m:
        return jsonify(ok=False, xato="Mijoz topilmadi"), 404
    tur = d.get("tur", "tashrif"); sana = d.get("sana", ""); izoh = d.get("izoh", "")
    db.eslatma_qosh(m["chat_id"], tur, sana, izoh)
    nom = db.ESLATMA_TURLARI.get(tur, tur)
    bot.send_message(m["chat_id"], f"📅 Usta belgiladi: {nom} — {sana}. {izoh}\nO'z vaqtida eslatamiz.")
    return jsonify(ok=True, mijoz=m.get("ism"))

@app.route("/api/admin/hisobot", methods=["POST"])
def a_hisobot():
    u = foydalanuvchi()
    if not is_admin(u): abort(403)
    d = request.json or {}
    m = db.mijoz_top(d.get("qidiruv", ""))
    kodlar = [k for k in d.get("kodlar", "").upper().replace(",", " ").split() if k]
    if not m or not kodlar:
        return jsonify(ok=False, xato="Mijoz yoki kod topilmadi"), 404
    matn = "📋 «Zamon Avtoservis» diagnostika hisoboti\n" + f"Sana: {db.now()}\n\n" + "\n\n".join(hisobot(k) for k in kodlar) + jami_narx(kodlar)
    bot.send_message(m["chat_id"], matn, reply_markup=ilova_tugmasi())
    db.hisobot_qosh(m["chat_id"], m.get("mashina") or "", " ".join(kodlar), u.get("first_name", ""))
    return jsonify(ok=True, mijoz=m.get("ism"))

@app.route("/api/admin/xizmat", methods=["POST"])
def a_xizmat():
    u = foydalanuvchi()
    if not is_admin(u): abort(403)
    d = request.json or {}
    m = db.mijoz_top(d.get("qidiruv", ""))
    turlar = [t for t in d.get("turlar", []) if t in db.HOLAT]
    if not m or not turlar:
        return jsonify(ok=False, xato="Mijoz yoki xizmat tanlanmadi"), 404
    km = "".join(ch for ch in str(d.get("km") or "") if ch.isdigit()); km = int(km) if km else None
    if km: db.mijoz_saqla(m["chat_id"], km=km)
    for t in turlar:
        db.xizmat_qosh(m["chat_id"], t, km, d.get("izoh", ""))
        nom, km_int, kun_int = db.HOLAT[t]
        if t in ("moy", "razval"):
            db.eslatma_qosh(m["chat_id"], t, (datetime.date.today() + datetime.timedelta(days=kun_int)).isoformat(), f"{nom}" + (f", {km + km_int:,} km da".replace(",", " ") if km and km_int else ""))
    nomlar = ", ".join(db.HOLAT[t][0] for t in turlar)
    bot.send_message(m["chat_id"], f"🔧 Bajarildi: {nomlar}" + (f"\nProbeg: {km:,} km".replace(",", " ") if km else "") + "\nMashinangiz holati ilovada yangilandi, keyingi almashtirishni eslatamiz.", reply_markup=ilova_tugmasi())
    return jsonify(ok=True, mijoz=m.get("ism"))

# ---------- Telegram webhook ----------
@app.route(f"/webhook/{SECRET}", methods=["POST"])
def webhook():
    update = telebot.types.Update.de_json(request.get_data().decode("utf-8"))
    bot.process_new_updates([update])
    return "ok"

@app.route(f"/sozlash/{SECRET}")
def sozlash():
    url = request.url_root.replace("http://", "https://") + f"webhook/{SECRET}"
    bot.remove_webhook(); bot.set_webhook(url=url)
    return f"Webhook o'rnatildi: {url}"
