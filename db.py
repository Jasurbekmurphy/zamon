# Ma'lumotlar bazasi (SQLite — bitta fayl: zamon.db)
import os, sqlite3, datetime

HERE = os.path.dirname(os.path.abspath(__file__))
DB = os.environ.get("ZAMON_DB", os.path.join(HERE, "zamon.db"))

XIZMATLAR = [  # kod, nomi, narx (so'm), davomiylik (daqiqa)
    ("diag", "Kompyuter diagnostikasi + hisobot", 60000, 30),
    ("ev", "Elektromobil / gibrid diagnostikasi", 100000, 60),
    ("razval", "Kompyuterli razval-sxojdeniye", 80000, 45),
    ("balans", "G'ildirak balansi (4 ta)", 40000, 30),
    ("shina", "Shinomontaj (4 ta)", 30000, 30),
    ("moy", "Moy almashtirish (ish haqi)", 30000, 30),
    ("osma", "Osma (podveska) diagnostikasi", 40000, 30),
    ("kuzov", "Kuzov geometriyasini tiklash (dan)", 1000000, 480),
    ("moyka", "Avtomoyka (o'zi-o'ziga xizmat, o'rtacha)", 20000, 15),
]
# Mashina holati: tur -> (nomi, har necha km, har necha kun)
HOLAT = {
    "moy": ("Dvigatel moyi va filtri", 7500, 90),
    "havo": ("Havo filtri", 15000, 365),
    "salon": ("Salon filtri", 15000, 365),
    "tormoz": ("Tormoz kolodkalari", 30000, 730),
    "sham": ("O't oldirish shamlari", 30000, 730),
    "antifriz": ("Antifriz", 40000, 730),
    "akb": ("Akkumulyator", 0, 1095),
    "razval": ("Razval va balans", 15000, 180),
    "grm": ("GRM tasmasi", 60000, 1460),
}
ESLATMA_TURLARI = {"moy": "Moy almashtirish", "razval": "Razval tekshiruvi", "tashrif": "Keyingi tashrif", "texxizmat": "Texnik xizmat"}

def con():
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    return c

def init():
    with con() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS mijozlar(chat_id INTEGER PRIMARY KEY, ism TEXT, telefon TEXT, mashina TEXT, model TEXT, yaratildi TEXT);
        CREATE TABLE IF NOT EXISTS navbatlar(id INTEGER PRIMARY KEY AUTOINCREMENT, chat_id INTEGER, xizmat TEXT, sana TEXT, vaqt TEXT, izoh TEXT, holat TEXT DEFAULT 'yangi', yaratildi TEXT);
        CREATE TABLE IF NOT EXISTS eslatmalar(id INTEGER PRIMARY KEY AUTOINCREMENT, chat_id INTEGER, tur TEXT, sana TEXT, izoh TEXT, yuborildi INTEGER DEFAULT 0, yaratildi TEXT);
        CREATE TABLE IF NOT EXISTS xizmat_tarixi(id INTEGER PRIMARY KEY AUTOINCREMENT, chat_id INTEGER, tur TEXT, sana TEXT, km INTEGER, izoh TEXT);
        CREATE TABLE IF NOT EXISTS rasmlar(id INTEGER PRIMARY KEY AUTOINCREMENT, chat_id INTEGER, fayl TEXT, izoh TEXT, yaratildi TEXT);
        CREATE TABLE IF NOT EXISTS savollar(id INTEGER PRIMARY KEY AUTOINCREMENT, admin_chat INTEGER, admin_msg INTEGER, mijoz_chat INTEGER, matn TEXT, yaratildi TEXT);
        CREATE TABLE IF NOT EXISTS hisobotlar(id INTEGER PRIMARY KEY AUTOINCREMENT, chat_id INTEGER, mashina TEXT, kodlar TEXT, usta TEXT, yaratildi TEXT);
        """)
        cols = [r[1] for r in c.execute("PRAGMA table_info(mijozlar)")]
        for col, t in (("yil", "TEXT"), ("km", "INTEGER")):
            if col not in cols:
                c.execute(f"ALTER TABLE mijozlar ADD COLUMN {col} {t}")

def now():
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M")

def mijoz_saqla(chat_id, **f):
    with con() as c:
        c.execute("INSERT OR IGNORE INTO mijozlar(chat_id, yaratildi) VALUES(?,?)", (chat_id, now()))
        for k, v in f.items():
            if k in ("ism", "telefon", "mashina", "model", "yil", "km") and v not in (None, ""):
                c.execute(f"UPDATE mijozlar SET {k}=? WHERE chat_id=?", (v, chat_id))

def mijoz(chat_id):
    with con() as c:
        r = c.execute("SELECT * FROM mijozlar WHERE chat_id=?", (chat_id,)).fetchone()
        return dict(r) if r else None

def mijoz_top(qidiruv):
    q = "".join(ch for ch in qidiruv if ch.isalnum()).upper()
    with con() as c:
        for r in c.execute("SELECT * FROM mijozlar"):
            tel = "".join(ch for ch in (r["telefon"] or "") if ch.isdigit())
            mash = "".join(ch for ch in (r["mashina"] or "") if ch.isalnum()).upper()
            if q and ((q.isdigit() and tel.endswith(q[-9:])) or q == mash):
                return dict(r)
    return None

def band_vaqtlar(sana):
    with con() as c:
        return [r["vaqt"] for r in c.execute("SELECT vaqt FROM navbatlar WHERE sana=? AND holat!='bekor'", (sana,))]

def navbat_qosh(chat_id, xizmat, sana, vaqt, izoh=""):
    with con() as c:
        cur = c.execute("INSERT INTO navbatlar(chat_id,xizmat,sana,vaqt,izoh,yaratildi) VALUES(?,?,?,?,?,?)", (chat_id, xizmat, sana, vaqt, izoh, now()))
        return cur.lastrowid

def navbatlar(chat_id=None, sana_dan=None):
    sql = "SELECT n.*, m.ism, m.telefon, m.mashina FROM navbatlar n LEFT JOIN mijozlar m USING(chat_id) WHERE holat!='bekor'"
    a = []
    if chat_id: sql += " AND n.chat_id=?"; a.append(chat_id)
    if sana_dan: sql += " AND n.sana>=?"; a.append(sana_dan)
    with con() as c:
        return [dict(r) for r in c.execute(sql + " ORDER BY sana, vaqt", a)]

def eslatma_qosh(chat_id, tur, sana, izoh=""):
    with con() as c:
        c.execute("INSERT INTO eslatmalar(chat_id,tur,sana,izoh,yaratildi) VALUES(?,?,?,?,?)", (chat_id, tur, sana, izoh, now()))

def eslatmalar(chat_id):
    with con() as c:
        return [dict(r) for r in c.execute("SELECT * FROM eslatmalar WHERE chat_id=? AND yuborildi=0 ORDER BY sana", (chat_id,))]

def bugungi_eslatmalar(sana):
    with con() as c:
        return [dict(r) for r in c.execute("SELECT * FROM eslatmalar WHERE yuborildi=0 AND sana<=?", (sana,))]

def eslatma_yuborildi(i):
    with con() as c:
        c.execute("UPDATE eslatmalar SET yuborildi=1 WHERE id=?", (i,))

def hisobot_qosh(chat_id, mashina, kodlar, usta=""):
    with con() as c:
        c.execute("INSERT INTO hisobotlar(chat_id,mashina,kodlar,usta,yaratildi) VALUES(?,?,?,?,?)", (chat_id, mashina, kodlar, usta, now()))

def hisobotlar(chat_id):
    with con() as c:
        return [dict(r) for r in c.execute("SELECT * FROM hisobotlar WHERE chat_id=? ORDER BY id DESC LIMIT 10", (chat_id,))]

def xizmat_qosh(chat_id, tur, km=None, izoh="", sana=None):
    with con() as c:
        c.execute("INSERT INTO xizmat_tarixi(chat_id,tur,sana,km,izoh) VALUES(?,?,?,?,?)", (chat_id, tur, sana or datetime.date.today().isoformat(), km, izoh))

def xizmat_tarixi(chat_id):
    with con() as c:
        return [dict(r) for r in c.execute("SELECT * FROM xizmat_tarixi WHERE chat_id=? ORDER BY sana DESC, id DESC", (chat_id,))]

def holat(chat_id):
    m = mijoz(chat_id) or {}
    km_hozir = int(m.get("km") or 0)
    oxirgi = {}
    for r in xizmat_tarixi(chat_id):
        oxirgi.setdefault(r["tur"], r)
    bugun = datetime.date.today(); out = []
    for tur, (nom, km_int, kun_int) in HOLAT.items():
        r = oxirgi.get(tur)
        if not r:
            out.append({"tur": tur, "nomi": nom, "holat": "nomalum", "foiz": 0, "matn": "ma'lumot yo'q — servisda tekshiriladi"}); continue
        kun_o = (bugun - datetime.date.fromisoformat(r["sana"])).days
        ulush = kun_o / kun_int
        qoldi = [f"{max(0, kun_int - kun_o)} kun"]
        if km_int and r["km"] and km_hozir:
            km_o = km_hozir - int(r["km"]); ulush = max(ulush, km_o / km_int)
            qoldi.insert(0, f"{max(0, km_int - km_o):,} km".replace(",", " "))
        h = "yashil" if ulush < 0.75 else ("sariq" if ulush < 1 else "qizil")
        matn = "almashtirish vaqti keldi" if h == "qizil" else "qoldi: " + " yoki ".join(qoldi)
        out.append({"tur": tur, "nomi": nom, "holat": h, "foiz": min(100, round(ulush * 100)), "matn": matn, "oxirgi": r["sana"]})
    return out

def savol_qosh(admin_chat, admin_msg, mijoz_chat, matn):
    with con() as c:
        c.execute("INSERT INTO savollar(admin_chat,admin_msg,mijoz_chat,matn,yaratildi) VALUES(?,?,?,?,?)", (admin_chat, admin_msg, mijoz_chat, matn, now()))

def savol_egasi(admin_chat, admin_msg):
    with con() as c:
        r = c.execute("SELECT mijoz_chat FROM savollar WHERE admin_chat=? AND admin_msg=?", (admin_chat, admin_msg)).fetchone()
        return r[0] if r else None

def rasm_qosh(chat_id, fayl, izoh=""):
    with con() as c:
        c.execute("INSERT INTO rasmlar(chat_id,fayl,izoh,yaratildi) VALUES(?,?,?,?)", (chat_id, fayl, izoh, now()))

def rasmlar(chat_id):
    with con() as c:
        return [dict(r) for r in c.execute("SELECT * FROM rasmlar WHERE chat_id=? ORDER BY id DESC LIMIT 12", (chat_id,))]

init()
