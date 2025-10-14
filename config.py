# config.py

# Asosiy sozlamalar
ADMIN_ID = 632054105  # Bu yerga o'zingizning Telegram ID raqamingizni yozing
FREE_TIER_LIMIT = 10  # Masala yechish uchun bepul so'rovlar

# Majburiy obuna o'chirildi
REQUIRED_CHANNELS = []

# Monetizatsiya sozlamalari
PDF_TEST_PRICE = 5000
CHAPTER_FREE_LIMIT = 3
CHAPTER_PRICE = 10000
CERTIFICATE_PDF_PRICE = 10000

# Onlayn sinov sozlamalari
DTM_TEST_QUESTIONS_COUNT = 30
CERTIFICATE_TEST_QUESTIONS_COUNT = 40
WRITTEN_WORK_TIME_HOURS = 2

# PDF fayllar uchun himoya belgisi
WATERMARK_TEXT = "KIMYOKALIT_BOT"

# AI xizmatlari uchun dinamik hisoblash
TEXT_REQUEST_COST = 1
IMAGE_REQUEST_COST = 3

# Obuna va paketlar
SUBSCRIPTIONS = {
    'oquvchi': {
        'name': "🎓 O'quvchi",
        'price': 25000,
        'limit': 100,
        'duration_days': 30
    },
    'ustoz_pro': {
        'name': "🚀 Ustoz Pro",
        'price': 75000,
        'limit': 400,
        'duration_days': 30
    }
}

PACKAGES = {
    'tez_yordam': {
        'name': "➕ 20 ta so'rov",
        'price': 5000,
        'limit': 20
    },
    'bilimdon': {
        'name': "➕ 50 ta so'rov",
        'price': 10000,
        'limit': 50
    }
}

# Referral tizimi uchun bonuslar
REFERRAL_BONUS_FOR_INVITER = 5  # Taklif qilgan uchun bonus (AI so'rovlarida)
REFERRAL_BONUS_FOR_NEWCOMER = 0.5  # Yangi kelgan uchun birinchi xaridga chegirma (50%)

# To'lov ma'lumotlari
PAYMENT_DETAILS = """To'lovni quyidagi karta raqamiga o'tkazing:
**9860 0000 0000 0000**
(F.I.SH)

To'lovni amalga oshirgach, ushbu botga **to'lov chekining skrinshotini** va **qaysi xizmat uchun to'lov qilganingizni yozib** yuboring. Administrator tez orada tasdiqlaydi."""

# Xatoliklarni qayta ishlash uchun konstnatlar
class ErrorMessages:
    GENERAL_ERROR = "Kutilmagan xatolik yuz berdi. Iltimos, qayta urinib ko'ring."
    AI_SERVICE_ERROR = "AI xizmati vaqtinchalik mavjud emas. Iltimos, keyinroq urinib ko'ring."
    INSUFFICIENT_BALANCE = "Hisobingizda yetarli mablag' yo'q."
    FILE_PROCESSING_ERROR = "Faylni qayta ishlashda xatolik yuz berdi."
    DATABASE_ERROR = "Ma'lumotlar bazasi bilan bog'lanishda xatolik."
    
# Jurnal sozlamalari
LOGGING_CONFIG = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'detailed': {
            'format': '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        },
        'simple': {
            'format': '%(levelname)s - %(message)s'
        }
    },
    'handlers': {
        'file': {
            'class': 'logging.handlers.RotatingFileHandler',
            'filename': 'bot.log',
            'maxBytes': 1024*1024*15,  # 15MB
            'backupCount': 5,
            'formatter': 'detailed'
        },
        'console': {
            'class': 'logging.StreamHandler',
            'formatter': 'simple'
        }
    },
    'root': {
        'level': 'INFO',
        'handlers': ['file', 'console']
    }
}