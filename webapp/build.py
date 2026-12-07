# bilim_bazasi.csv va xizmatlar ro'yxatini ilovaga joylaydi: python webapp/build.py
import csv, json, os, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, R)
from db import XIZMATLAR, HOLAT
import re
src = open(os.path.join(R, 'bot.py'), encoding='utf-8').read()
ns = {}; exec(src[src.index('SAVOLLAR = ['):src.index(']\n', src.index('SAVOLLAR = ['))+1], ns)
baza = {r["kod"].upper(): {k: r[k] for k in ("tavsif", "sabab", "xavf", "tavsiya", "narx_min", "narx_max")}
        for r in csv.DictReader(open(os.path.join(R, "bilim_bazasi.csv"), encoding="utf-8"), delimiter=";")}
xiz = [{"kod": k, "nomi": n, "narx": p} for k, n, p, _ in XIZMATLAR]
t = open(os.path.join(R, "webapp", "index.tpl.html"), encoding="utf-8").read()
t = t.replace("__BAZA__", json.dumps(baza, ensure_ascii=False)).replace("__XIZ__", json.dumps(xiz, ensure_ascii=False)).replace("__HOLAT__", json.dumps(HOLAT, ensure_ascii=False)).replace("__FAQ__", json.dumps(ns["SAVOLLAR"], ensure_ascii=False))
open(os.path.join(R, "webapp", "index.html"), "w", encoding="utf-8").write(t)
print("index.html tayyor:", len(baza), "kod")
