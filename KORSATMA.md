# «Zamon» raqamli diagnostika tizimi: qurish bo'yicha ko'rsatma

## Bugun 15:00 gacha: 30 daqiqalik namoyish

1. **Bot yarating.**
   - Telegramda **@BotFather** ga yozing.
   - `/newbot` yuboring.
   - Nom bering: `Zamon Avtoservis`.
   - Username bering: `zamon_avtoservis_bot` (band bo'lsa, oxiriga raqam qo'shing).
   - BotFather bergan **token**ni nusxalang. Tokenni hech kimga yubormang va slaydga qo'ymang.
2. **Kompyuterga Python o'rnating.** Uni python.org saytidan oling. O'rnatishda "Add to PATH" belgisini qo'ying.
3. **Bitta papka tayyorlang.**
   - `bot.py` va `bilim_bazasi.csv` fayllarini shu papkaga qo'ying.
   - Shu papkada `token.txt` fayl oching va ichiga faqat tokenni yozing.
4. **Botni ishga tushiring.** Papkada buyruq oynasini oching (manzil qatoriga `cmd` deb yozing) va ketma-ket yozing:
   ```
   pip install pyTelegramBotAPI
   python bot.py
   ```
   "Bot ishga tushdi" yozuvi chiqsa, bot ishlayapti.
5. **Telefonda sinang.**
   - Botga `/start` yuboring.
   - Keyin `P0301 P0171` yuboring. Bot o'zbekcha hisobot, xavf rangi va narxni ko'rsatadi.
   - "Navbatga yozilish" tugmasini bosing. Telefon raqam `navbat.csv` fayliga yoziladi.
6. **Namoyishni yozib oling.** 30–40 soniyalik ekran videosi yozing. Himoyada internet ishlamay qolsa, shu videoni ko'rsatasiz.

Kompyuter yoqiq va `python bot.py` oynasi ochiq turgan paytgina bot ishlaydi.

## Himoyada nima deyish kerak (3-slayd)

"Skaner kodni ko'rsatadi. Usta kodni botga kiritadi. Mijoz o'z telefonida o'zbekcha hisobot oladi: nima buzilgan, qanchalik xavfli, taxminan qancha turadi. Hozir bazada 27 ta eng ko'p uchraydigan kod bor. O'quvchilar har oy bazani to'ldirib boradi: Cobalt, Nexia, Damas, Spark va Gentra uchun."

## To'liq tizim (himoyadan keyin, Claude Project orqali)

### 1. Loyihani oching
claude.ai saytida **Projects → Create project** ni bosing va nom bering: `Zamon diagnostika tizimi`.

### 2. Bilim fayllarini yuklang (Project knowledge)
- `bot.py` — hozirgi ishlaydigan versiya
- `bilim_bazasi.csv` — kodlar bazasi
- `KORSATMA.md` — shu fayl

### 3. Loyiha ko'rsatmasini yozing (Project instructions)
Quyidagi matnni to'liq nusxalab qo'ying:

```
Sen «Zamon Avtoservis» MChJ (Paxtaobod tumani 2-son texnikumi spin-off korxonasi)
uchun Telegram-bot dasturchisisan. Men dasturchi emasman: har doim TO'LIQ faylni ber
(qisman emas), qayerga qo'yish va qanday ishga tushirishni oddiy o'zbek tilida qadamma-qadam
tushuntir. Python 3 va pyTelegramBotAPI kutubxonasidan foydalan, ma'lumotlar CSV
fayllarda (Excel'da ochiladigan, ajratuvchi ";") saqlansin. Token token.txt faylida.
Mavjud bot.py va bilim_bazasi.csv asosida ishla, ustunlar nomini o'zgartirma.
Har yangi funksiyadan keyin uni qanday sinab ko'rishni ayt.
```

### 4. Bosqichma-bosqich so'rovlar
Har birini alohida chatda yuboring. Bittasi ishlagach, keyingisiga o'ting.

1. **Usta rejimi.** "Usta rejimi qo'sh. Faqat ustalar (Telegram ID ro'yxati `ustalar.txt` da) mashina raqami, mijoz telefoni va kodlarni kiritadi. Bot hisobotni o'sha mijozga yuboradi va `hisobotlar.csv` ga saqlaydi."
2. **Mijoz ro'yxati.** "Mijoz /start bosganda telefon raqamini so'ra va `mijozlar.csv` ga saqla, shunda usta hisobotni raqam bo'yicha yubora oladi."
3. **Navbat.** "Navbatga yozilish: xizmat turi (razval, diagnostika, moy, moyka, EV), kun va soat tanlansin. Bo'sh vaqtlar 9:00–18:00, har 1 soat. Ustaga xabar borsin."
4. **Eslatmalar.** "Moy almashtirgandan 3 oy o'tgach, razvaldan 6 oy o'tgach mijozga eslatma yubor."
5. **Model bo'yicha tavsiya.** "`bilim_bazasi.csv` ga `model` ustuni qo'sh. Bir kod turli modelda turli sabab bo'lsa, mijoz mashinasi modeliga mosini ko'rsat."
6. **Hisobot.** "Oylik hisobot: nechta diagnostika, eng ko'p uchragan 10 ta kod, nechta navbat. Direktorga /hisobot buyrug'i bilan chiqsin."

### 5. Bilim bazasini to'ldirish (o'quvchilar ishi)
- `bilim_bazasi.csv` ni Excel'da oching. Ustunlar: kod, tavsif, sabab, xavf (past / o'rtacha / yuqori), tavsiya, narx_min, narx_max.
- Manbalar:
  - skaner qo'llanmasi (CRP919MAX);
  - umumiy OBD-II kodlar ro'yxati;
  - ustaning o'z tajribasi.
- Narxni ustaning o'zi belgilaydi.
- Har bir yangi kodni usta tekshirib tasdiqlaydi. Shundan keyingina u bazaga qo'shiladi.
- Saqlashda "CSV UTF-8 (ajratuvchi ;)" formatini tanlang.

### 6. Botni doim yoqiq ushlash (keyinroq)
- **Arzon yo'l:** korxonadagi kompyuter yoki planshet doim yoqiq turadi.
- **Bulutda:** PythonAnywhere (pullik tarif, ~5 $/oy) yoki kichik VPS. Bu bosqichda Claude'dan so'rang: "Botni PythonAnywhere'ga joylash uchun qadamma-qadam ko'rsatma ber".

## Xavfsizlik
- Tokenni hech qachon chatga, slaydga yoki GitHub'ga qo'ymang. Token tarqalib ketsa, @BotFather → `/revoke` orqali yangisini oling.
- Mijozlar telefon raqamlari faqat korxona kompyuterida saqlansin.
