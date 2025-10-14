# 🎉 SIZNING BOTINGIZNI RAILWAY'GA DEPLOY QILISH

## ✅ TAYYOR! Barcha fayllar to'g'ri sozlangan!

---

## 📋 NIMALAR BOR:

```
SIZNING_BOTINGIZ/
├── main.py              ✅ Asosiy fayl (Railway ishga tushiradi)
├── bot.py               ✅ Bot logikasi
├── ai_handler.py        ✅ AI xizmatlari
├── database.py          ✅ Ma'lumotlar bazasi
├── config.py            ✅ Sozlamalar
├── knowledge_base.py    ✅ Bilimlar bazasi
├── renderer.py          ✅ PDF va rasmlar
├── baza_parser.py       ✅ Test bazasi
├── image_searcher.py    ✅ Rasm qidiruv
│
├── requirements.txt     ✅ Python paketlari
├── railway.json         ✅ Railway sozlamalari
├── Procfile             ✅ Ishga tushirish
├── .env                 ✅ Tokenlar (mahalliy uchun)
├── .gitignore           ✅ Git uchun
│
├── DejaVuSans.ttf       ✅ Font fayllar
├── DejaVuSans-Bold.ttf  ✅
│
├── baza.txt             ✅ Test bazalari
├── sertifikat_baza.txt  ✅
│
└── knowledge/           ✅ Bilimlar bazasi papkasi
    └── README.md
```

---

## 🚀 RAILWAY'GA DEPLOY QILISH - 3 TA YO'L:

### ⭐ 1-YO'L: SUPER AVTOMATIK (Tavsiya!)

```bash
cd /path/to/downloads
python super_auto_deploy.py
```

**So'raydi:**
1. GitHub Token (1 marta)
2. Railway Token (1 marta)
3. Bot papkasi → `SIZNING_BOTINGIZ` ni tanlang
4. Repo nomi → `kimyo-telegram-bot` (yoki o'zingizcha)

**Hammasi avtomatik bajariladi!** ✅

---

### 🎨 2-YO'L: GUI (Eng oson!)

```bash
python gui_deploy.py
```

**Oyna ochiladi:**
1. Sozlamalar tab → Tokenlarni kiriting
2. Deploy tab → Papka tanlang (SIZNING_BOTINGIZ)
3. Deploy tugmasini bosing!

---

### 🔧 3-YO'L: QÕLDA (Step-by-step)

#### A) GitHub'ga yuklash:

```bash
cd SIZNING_BOTINGIZ

# Git sozlash
git init
git config user.name "Ismingiz"
git config user.email "emailingiz@mail.com"

# Fayllarni qo'shish
git add .
git commit -m "Kimyo bot - birinchi commit"

# GitHub'ga yuklash
git remote add origin https://github.com/username/kimyo-bot.git
git branch -M main
git push -u origin main
```

#### B) Railway'da loyiha yaratish:

```
1. railway.app/dashboard
2. "New Project" tugmasini bosing
3. "Deploy from GitHub repo" ni tanlang
4. Repository'ni tanlang (kimyo-bot)
5. Deploy boshlandi! ⏳
```

---

## ⚙️ RAILWAY'DA SOZLASH (MUHIM!)

### 1️⃣ Variables'ga tokenlarni qo'shish:

```
railway.app → Loyihangiz → Variables → + New Variable
```

**QO'SHISH KERAK BO'LGAN TOKENLAR:**

```
TELEGRAM_BOT_TOKEN=8112367589:AAGwAKU3i5k5eNExP9-Og960RKqZv_AFOUU

GOOGLE_API_KEY=AIzaSyDvU5TbOmPw75SXtLPousoxs4HcsowqoTs

OPENAI_API_KEY=sk-proj-STF2EvbvVls5cTWQPSbb...

ANTHROPIC_API_KEY=sk-ant-api03-rFFdRgxcf2gk1Ww6n...

GROQ_API_KEY=xai-y309PBmDLbJUsuqoYuMhiskkHhrY...

SEARCH_ENGINE_ID=1771743cb19944758
```

**Har birini alohida qo'shing!**

### 2️⃣ Deploy'ni tekshirish:

```
Deployments → Oxirgi deploy → Logs
```

**Qidirilsin:**
```
✅ "Bot tayyor!"
✅ "Bilimlar bazasi holati: Faol"
```

---

## 🔍 TELEGRAM'DA TEKSHIRISH

### 1. Botni toping:

```
@SIZNING_BOT_USERNAME
```

### 2. START bosing

### 3. Tugmalarni tekshiring:

```
- ✏️ Masala Yechish
- 🧠 Nazariy Savolga Javob
- 🔍 Qidirish
- 📊 Mening Ma'lumotlarim
```

### 4. Test qiling:

**Nazariy savol:**
```
"Oksidlar nima?"
```

**Masala yechish:**
```
"H2SO4 ning molekulyar massasini toping"
```

---

## ❓ MUAMMOLARNI HAL QILISH

### ❌ Xato: "No module named 'telegram'"

**Sabab:** requirements.txt noto'g'ri

**Yechim:**
```
railway.app → Settings → Redeploy
```

---

### ❌ Xato: "TELEGRAM_BOT_TOKEN not found"

**Sabab:** Railway variables'da token yo'q

**Yechim:**
```
1. railway.app → Variables
2. + New Variable
3. TELEGRAM_BOT_TOKEN qo'shing
```

---

### ❌ Bot javob bermayapti

**Tekshirish:**
```
1. railway.app → Deployments → Success?
2. railway.app → Logs → Xatolar bormi?
3. Telegram'da bot username to'g'rimi?
4. Bot @BotFather'da faolmi?
```

**Yechim:**
```
railway.app → Logs → Qizil xatolarni o'qing
```

---

### ❌ Deploy Failed

**Keng tarqalgan sabablar:**

1. **requirements.txt'da xato:**
   ```
   railway.app → Logs → "ERROR: No matching distribution"
   ```
   Yechim: requirements.txt ni tekshiring

2. **main.py topilmadi:**
   ```
   railway.app → Logs → "No such file or directory: main.py"
   ```
   Yechim: main.py fayli borligini tekshiring

3. **Git xatosi:**
   ```
   railway.app → Logs → "fatal: not a git repository"
   ```
   Yechim: `git init` va qayta push qiling

---

## 📊 BOTINGIZ HAQIDA

### Xususiyatlar:
- ✅ AI xizmatlari (4 ta provider: Google, OpenAI, Anthropic, Groq)
- ✅ Masala yechish (matn va rasm)
- ✅ Nazariy savollar
- ✅ Bilimlar bazasi (RAG)
- ✅ Test tizimi (DTM, Sertifikat)
- ✅ PDF yaratish
- ✅ Obuna tizimi
- ✅ Referral tizimi

### Database:
- SQLite (kimyo_bot.db)
- Avtomatik backup kerak

### Logs:
- bot.log faylida
- Railway logs'da ham ko'rinadi

---

## 🎯 KEYINGI QADAMLAR

### 1. Bilimlar bazasini to'ldirish:

```
knowledge/ papkasiga fayllar qo'shing:
- kimyo_asoslari.txt
- oksidlar.md
- kislotalar.txt
```

### 2. Test bazalarini yangilash:

```
- baza.txt
- sertifikat_baza.txt
```

### 3. Database backup:

```bash
# Mahalliy kompyuterda
scp your_server:kimyo_bot.db ./backup/

# Yoki Railway CLI orqali
railway run python -c "import shutil; shutil.copy('kimyo_bot.db', '/tmp/backup.db')"
```

### 4. Monitoring sozlash:

```
railway.app → Loyihangiz → Metrics
- CPU usage
- Memory usage
- Logs
```

---

## 💡 PRO MASLAHATLAR

### 1. Environment Variables:

Railway'da tokenlarni o'zgartirish:
```
Variables → Edit → Yangi qiymat → Deploy qayta boshlanadi
```

### 2. Restart Policy:

```json
// railway.json da
"restartPolicyType": "ON_FAILURE",
"restartPolicyMaxRetries": 10
```

Bu botni avtomatik qayta ishga tushiradi!

### 3. Logs'ni kuzatish:

```
railway.app → Logs → Auto-refresh yoqing
```

### 4. Cost optimization:

```
railway.app → Settings → Sleep when inactive
```

Free plan'da 500 soat/oy bor - yetadi!

---

## 📞 YORDAM

### Agar muammo bo'lsa:

1. **Loglarni tekshiring:**
   ```
   railway.app → Deployments → View Logs
   ```

2. **GitHub'dagi kodlarni ko'ring:**
   ```
   github.com/username/repo → Code
   ```

3. **Railway community:**
   ```
   discord.gg/railway
   ```

4. **Men bilan:**
   ```
   Bu chatda savol bering!
   ```

---

## ✅ TAYYOR EKANLIGINI TEKSHIRISH

- [ ] GitHub'da repository bor
- [ ] Railway'da loyiha yaratilgan
- [ ] Variables'ga barcha tokenlar qo'shilgan
- [ ] Deploy SUCCESS ko'rsatyapti
- [ ] Logs'da "Bot tayyor!" yozuvi bor
- [ ] Telegram'da bot javob beryapti
- [ ] Barcha tugmalar ishlayapti

**Agar hammasi ✅ bo'lsa - TABRIKLAYMIZ! Bot tayyor! 🎉**

---

## 🚀 OMAD!

Botingiz endi Railway'da ishlayapti!
Har qanday savol bo'lsa - so'rang! 😊
