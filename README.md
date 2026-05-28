# 🤖 Xabar Bot — Call-center Telegram boti

Mijoz bot orqali yozadi → barcha adminlar xabarni ko'radi → admin **Reply** qilib javob yozadi → javob mijozga yetib boradi. Hammasi to'liq **o'zbek tilida**.

---

## ✨ Imkoniyatlar

- 📞 Yangi mijozdan telefon raqamni so'rash (bir tugma bilan)
- ✍️ Mijoz har qanday turdagi xabarni yubora oladi: matn, rasm, video, ovozli xabar, hujjat, sticker, lokatsiya
- 👥 Bir nechta administrator: barcha adminlar mijoz xabarini bir vaqtda ko'rishadi
- ↩️ **Reply** qilish orqali oddiy javob yozish (mijozga avtomatik yetkaziladi)
- 🚫 Mijozni bloklash / blokdan chiqarish (inline tugma)
- 👤 Mijoz haqida ma'lumot (ID, telefon, ro'yxatdan o'tgan vaqti)
- 📊 `/stats` — bot statistikasi
- 📢 `/broadcast` — barcha mijozlarga e'lon yuborish
- 💾 SQLite ma'lumotlar bazasi (sozlash shart emas)

---

## 📁 Loyiha tuzilmasi

```
xabar_bot/
├── bot.py              # Asosiy ishga tushirish fayli
├── config.py           # Sozlamalarni o'qish
├── database.py         # SQLite (asinxron)
├── keyboards.py        # Tugmalar
├── handlers/
│   ├── __init__.py
│   ├── user.py         # Mijoz handlerlari
│   └── admin.py        # Admin handlerlari
├── requirements.txt    # Python kutubxonalari
├── .env.example        # Sozlamalar namunasi
└── README.md           # Shu fayl
```

---

# 🚀 KALI LINUXDA 0 DAN ISHGA TUSHIRISH

## 1-qadam: BotFather'dan token olish

1. Telegramda [@BotFather](https://t.me/BotFather) ga kiring
2. `/newbot` buyrug'ini yuboring
3. Botning **nomini** yozing (masalan: `Xabar Call Center`)
4. Botning **username**ini yozing (oxiri `bot` bilan tugashi shart, masalan: `my_xabar_bot`)
5. BotFather sizga **token** beradi — bu uzun matn:
   `123456789:AAH...XYZ`
6. Tokenni saqlab qo'ying — keyin kerak bo'ladi.

## 2-qadam: O'zingizning Telegram ID ni bilish (admin uchun)

1. Telegramda [@userinfobot](https://t.me/userinfobot) ga kiring
2. `/start` bosing
3. U sizga **ID** beradi (raqam, masalan: `123456789`)
4. Bu raqamni saqlab qo'ying — admin sifatida ishlaysiz.

> Agar bir nechta admin kerak bo'lsa, har biri ham shu yo'l bilan ID sini olib bersin.

## 3-qadam: Kali Linux tizimini yangilash

Terminalni oching:

```bash
sudo apt update && sudo apt upgrade -y
```

## 4-qadam: Python va kerakli paketlarni o'rnatish

Kali Linuxda Python3 odatda allaqachon o'rnatilgan. Lekin `pip` va `venv` ham kerak:

```bash
sudo apt install -y python3 python3-pip python3-venv git
```

Tekshirish (Python 3.10 yoki undan yuqori bo'lishi kerak):

```bash
python3 --version
```

## 5-qadam: Loyihani yuklab olish

Loyihani kerakli papkaga ko'chiring (masalan, GitHub'dan klon qiling yoki shu fayllarni qo'lda yarating):

```bash
mkdir -p ~/projects && cd ~/projects
# Agar GitHub'dan klon qilsangiz:
# git clone https://github.com/USERNAME/xabar_bot.git
cd xabar_bot
```

Yoki agar fayllarni qo'lda joylashtirsangiz, `cd` orqali shu papkaga kiring:

```bash
cd ~/projects/xabar_bot
ls -la
```

`bot.py`, `config.py`, `requirements.txt` va boshqa fayllarni ko'rishingiz kerak.

## 6-qadam: Virtual muhit (venv) yaratish

Bu Python kutubxonalarini tizimga emas, faqat shu loyihaga o'rnatadi:

```bash
python3 -m venv venv
source venv/bin/activate
```

Endi terminal boshida `(venv)` yozuvi paydo bo'ladi.

## 7-qadam: Kutubxonalarni o'rnatish

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

Bu `aiogram`, `python-dotenv`, `aiosqlite` paketlarini o'rnatadi.

## 8-qadam: `.env` faylini yaratish

Namunani nusxalab oling:

```bash
cp .env.example .env
nano .env
```

Faylda quyidagilarni o'zgartiring:

```env
BOT_TOKEN=BU_YERGA_BOTFATHER_TOKENINI_QO'YING
ADMIN_IDS=SIZNING_TELEGRAM_ID
DB_NAME=xabar_bot.db
```

Misol:

```env
BOT_TOKEN=7891234567:AAHxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
ADMIN_IDS=123456789,987654321
DB_NAME=xabar_bot.db
```

Faylni saqlash uchun `nano`da: **Ctrl+O** → **Enter** → **Ctrl+X**

## 9-qadam: Botni ishga tushirish

```bash
python3 bot.py
```

Agar hammasi to'g'ri bo'lsa, terminalda quyidagiga o'xshash xabar chiqadi:

```
2026-05-28 12:00:00 | INFO     | xabar_bot | Ma'lumotlar bazasi tayyor: xabar_bot.db
2026-05-28 12:00:01 | INFO     | xabar_bot | Bot ishga tushdi: @my_xabar_bot (id=...). Adminlar: [123456789]
```

🎉 **Tabriklaymiz!** Bot ishlayapti.

## 10-qadam: Botni sinash

1. Telegramda **botingizning username**ini qidiring (`@my_xabar_bot`)
2. `/start` bosing
3. Telefon raqamingizni yuboring
4. Istalgan xabarni yozib yuboring
5. Admin (ya'ni siz) sifatida bot bilan **alohida chat**dan kirsangiz, mijoz xabari sizga yetib keladi
6. Mijoz xabariga **Reply** qilib javob yozing — javob mijozga yetib boradi

> 💡 Adminni mijozdan farqlash uchun, ikkinchi Telegram akkauntdan ham botga `/start` bosib ko'ring — adminlardan boshqa hamma mijoz hisoblanadi.

---

# ⏹️ Botni to'xtatish

Terminal oynasida **Ctrl+C** bosing.

```
^C
👋 Bot to'xtatildi.
```

# 🔄 Keyingi safar ishga tushirish

```bash
cd ~/projects/xabar_bot
source venv/bin/activate
python3 bot.py
```

---

# 🛠️ Botni doimiy ishlashga qo'yish (systemd)

Terminalni yopgandan keyin ham bot ishlab tursin desangiz, `systemd` xizmati yarating:

```bash
sudo nano /etc/systemd/system/xabar-bot.service
```

Quyidagi mazmunni yozing (`KALI_USER` ni o'z foydalanuvchi nomingizga, yo'lni esa o'z yo'lingizga almashtiring):

```ini
[Unit]
Description=Xabar Telegram Bot
After=network.target

[Service]
Type=simple
User=KALI_USER
WorkingDirectory=/home/KALI_USER/projects/xabar_bot
ExecStart=/home/KALI_USER/projects/xabar_bot/venv/bin/python bot.py
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

Saqlang va xizmatni ishga tushiring:

```bash
sudo systemctl daemon-reload
sudo systemctl enable xabar-bot
sudo systemctl start xabar-bot
sudo systemctl status xabar-bot
```

Loglarni ko'rish:

```bash
journalctl -u xabar-bot -f
```

To'xtatish:

```bash
sudo systemctl stop xabar-bot
```

---

# 🐛 Tez-tez uchraydigan xatolar

| Xato | Yechim |
|------|--------|
| `BOT_TOKEN topilmadi` | `.env` faylini tekshiring, BOT_TOKEN to'g'ri yozilganmi |
| `ADMIN_IDS topilmadi` | `.env` da admin ID raqamini qo'shing |
| `Unauthorized` | BOT_TOKEN noto'g'ri yoki bekor qilingan — BotFather'dan yangilang |
| `ModuleNotFoundError: No module named 'aiogram'` | `source venv/bin/activate` keyin `pip install -r requirements.txt` qiling |
| Bot xabarlarni qabul qilmayapti | BotFather'da `/setprivacy` → **Disable** qiling |
| Bot menga (admin) javob qilmayapti | `.env` dagi ADMIN_IDS sizning haqiqiy Telegram ID raqamingizmi? |

---

# 📋 Buyruqlar (qisqacha)

### Mijoz uchun
- `/start` — botni ishga tushirish
- "✍️ Xabar yozish" — yo'riqnoma
- "ℹ️ Biz haqimizda" — kompaniya haqida
- "📍 Kontakt" — aloqa ma'lumotlari

### Admin uchun
- `/start` — admin paneli yo'riqnomasi
- `/stats` — statistika
- `/broadcast` — barcha mijozlarga e'lon (reply qilib yuboring)
- **Reply qilish** — mijozga javob berish
- Inline tugmalar — bloklash, blokdan chiqarish, ma'lumot

---

# 🔐 Xavfsizlik bo'yicha eslatmalar

- ❌ `.env` faylini hech kim bilan baham ko'rmang
- ❌ `BOT_TOKEN`ni GitHub'ga yuklamang (.gitignore allaqachon himoya qiladi)
- ✅ Tokenni yo'qotsangiz — BotFather'da `/revoke` qiling
- ✅ Botni VPS'ga ko'chirsangiz, faqat ishonchli odamlarga admin huquqi bering

---

**Muvaffaqiyat tilaymiz! 🎉**
