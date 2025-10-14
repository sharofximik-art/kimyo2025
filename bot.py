# bot.py

import logging
import os
import asyncio
import tempfile
import uuid
from typing import Optional
from datetime import timedelta
from dotenv import load_dotenv
from telegram import Update, ReplyKeyboardMarkup, ReplyKeyboardRemove, InlineKeyboardButton, InlineKeyboardMarkup, InputMediaPhoto
from telegram.ext import (
    ApplicationBuilder, CommandHandler, ContextTypes, MessageHandler, 
    filters, ConversationHandler, CallbackQueryHandler
)
from telegram.constants import ParseMode
from telegram.error import Forbidden, TelegramError

# Barcha modullarimiz
import config
import database
import ai_handler
import renderer
import baza_parser

# .env faylini yuklash
load_dotenv()
TELEGRAM_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')

# Logger sozlamalari
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', 
    level=logging.INFO,
    handlers=[
        logging.FileHandler('bot.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# --- KNOWLEDGE BASE (RASMLAR BILAN ISHLAYDI) ---
try:
    from pathlib import Path
    import re
    
    KNOWLEDGE_BASE_PATH = Path("knowledge")
    if not KNOWLEDGE_BASE_PATH.exists():
        KNOWLEDGE_BASE_PATH.mkdir(parents=True, exist_ok=True)
        logger.info(f"Knowledge base papkasi yaratildi: {KNOWLEDGE_BASE_PATH}")
    
    knowledge_docs = {}
    
    for file_path in KNOWLEDGE_BASE_PATH.rglob('*'):
        if file_path.is_file() and file_path.suffix.lower() in ['.txt', '.md']:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                relative_path = file_path.relative_to(KNOWLEDGE_BASE_PATH)
                knowledge_docs[str(relative_path)] = {
                    'content': content,
                    'path': file_path.parent
                }
                logger.info(f"Bilimlar bazasidan yuklandi: {relative_path}")
            except Exception as e:
                logger.error(f"Fayl yuklashda xatolik ({file_path}): {e}")
    
    logger.info(f"Knowledge base: {len(knowledge_docs)} ta fayl yuklandi")
    
    def extract_images_from_markdown(content: str, base_path: Path) -> list:
        """Markdown dan rasm havolalarini topadi"""
        pattern = r'!\[.*?\]\((.*?)\)'
        matches = re.findall(pattern, content)
        
        valid_images = []
        for img_path in matches:
            full_path = base_path / img_path
            if full_path.exists():
                valid_images.append(str(full_path))
        
        return valid_images
    
    async def search_knowledge(query: str, limit: int = 3) -> dict:
        """Knowledge base'dan qidirish - matn va rasmlar"""
        if not query or not knowledge_docs:
            return {'text': '', 'images': []}
        
        results = []
        query_lower = query.lower()
        
        for doc_name, doc_data in knowledge_docs.items():
            content = doc_data['content']
            if query_lower in content.lower():
                index = content.lower().find(query_lower)
                start = max(0, index - 150)
                end = min(len(content), index + 150)
                snippet = content[start:end].strip()
                
                images = extract_images_from_markdown(content, doc_data['path'])
                
                results.append({
                    'file': doc_name,
                    'snippet': snippet,
                    'images': images
                })
                
                if len(results) >= limit:
                    break
        
        if not results:
            return {'text': '', 'images': []}
        
        output = "📚 **Baza ma'lumotlaridan topilgan eng o'xshash joylar:**\n\n"
        all_images = []
        
        for i, r in enumerate(results, 1):
            output += f"{i}. Fayl: `{r['file']}`\n_...{r['snippet'][:200]}..._\n\n"
            all_images.extend(r['images'])
        
        return {'text': output, 'images': all_images[:5]}
    
    def get_kb_context(query: str) -> str:
        """AI uchun bilimlar bazasidan kontekst topib beradi"""
        if not query or not knowledge_docs:
            return ""
        
        query_lower = query.lower()
        # Sodda qidiruv: kalit so'z bo'yicha birinchi topilgan qismni qaytaradi
        for doc_name, doc_data in knowledge_docs.items():
            content = doc_data['content']
            if query_lower in content.lower():
                index = content.lower().find(query_lower)
                start = max(0, index - 500) # Kontekst uchun ko'proq matn olamiz
                end = min(len(content), index + 500)
                return f"\n\nQo'shimcha ma'lumot (Bilimlar bazasidan, '{doc_name}' fayli):\n---\n{content[start:end]}\n---\n"
        return ""
    
    KNOWLEDGE_BASE_ENABLED = True
    
except Exception as e:
    logger.error(f"Knowledge base'ni sozlashda kutilmagan xatolik: {e}")
    KNOWLEDGE_BASE_ENABLED = False
    # Xatolik yuz bersa, bu funksiyalar xavfsiz bo'sh qiymat qaytaradi
    async def search_knowledge(query: str, limit: int = 3) -> dict:
        return {'text': '', 'images': []}
    def get_kb_context(query: str) -> str:
        return ""

# --- Suhbat holatlari ---
# XATO TUZATILDI: range(4) -> range(3)
(
    AWAIT_PROBLEM, 
    AWAIT_THEORY_QUESTION,
    AWAIT_KB_SEARCH,
) = range(3)

# --- Tugmalar ---
MAIN_KEYBOARD = ReplyKeyboardMarkup([
    ["📝 Onlayn Sinov", "📄 PDF Test Sotib Olish"], 
    ["❓ Darsliklar", "✍️ Masala Yechish"],
    ["🧠 Nazariy Savolga Javob", "🎓 Milliy Sertifikat"],
    ["🏆 Musobaqalar", "📊 Mening Ma'lumotlarim"],
    ["⭐ Obuna", "👥 Do'stni Taklif Qilish"],
    ["🔍 Qidirish", "👨‍🏫 Repetitorlar Uchun"]
], resize_keyboard=True)

BACK_KEYBOARD = ReplyKeyboardMarkup([["🏠 Bosh Menyu"]], resize_keyboard=True)

# =============================================================================
# YORDAMCHI FUNKSIYALAR
# =============================================================================

def create_safe_temp_file(extension: str = "jpg") -> str:
    temp_dir = tempfile.gettempdir()
    safe_filename = f"{uuid.uuid4()}.{extension}"
    return os.path.join(temp_dir, safe_filename)

async def safe_delete_file(file_path: Optional[str]):
    try:
        if file_path and os.path.exists(file_path):
            os.remove(file_path)
            logger.info(f"Vaqtinchalik fayl o'chirildi: {file_path}")
    except Exception as e:
        logger.warning(f"Faylni o'chirishda xatolik: {e}")

async def send_error_message(update: Update, message: str):
    try:
        await update.effective_message.reply_text(f"❌ {message}", reply_markup=MAIN_KEYBOARD)
    except Exception as e:
        logger.error(f"Xato xabarini yuborishda muammo: {e}")

async def send_loading_message(update: Update, message: str = "⏳ So'rovingiz qayta ishlanmoqda..."):
    try:
        return await update.effective_message.reply_text(message)
    except Exception as e:
        logger.error(f"Yuklanish xabarini yuborishda xatolik: {e}")
        return None

# =============================================================================
# ASOSIY FUNKSIYALAR (START, CANCEL)
# =============================================================================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    user = update.effective_user
    referred_by = None
    
    if context.args and len(context.args) > 0 and context.args[0].startswith('ref'):
        try:
            referred_by_id = int(context.args[0][3:])
            if referred_by_id != user.id:
                referred_by = referred_by_id
                database.add_ai_requests(referred_by, config.REFERRAL_BONUS_FOR_INVITER)
                try:
                    await context.bot.send_message(
                        chat_id=referred_by,
                        text=f"🎉 Tabriklaymiz! Do'stingiz **{user.first_name}** sizning taklifingiz orqali botga qo'shildi.\n\nHisobingizga bonus sifatida **+{config.REFERRAL_BONUS_FOR_INVITER} ta** AI so'rovi qo'shildi!",
                        parse_mode=ParseMode.MARKDOWN
                    )
                except (Forbidden, TelegramError) as e:
                    logger.warning(f"Referral bonusi haqida xabar yuborilmadi ({referred_by_id}): {e}")
        except (ValueError, IndexError) as e:
            logger.warning(f"Referral kodini o'qishda xatolik: {e}")

    try:
        database.add_user(user_id=user.id, username=user.username, first_name=user.first_name, referred_by=referred_by)
    except Exception as e:
        logger.error(f"Foydalanuvchini bazaga qo'shishda xatolik: {e}")

    await update.message.reply_text(f"Assalomu alaykum, {user.first_name}! Kerakli bo'limni tanlang:", reply_markup=MAIN_KEYBOARD)
    return ConversationHandler.END

async def cancel_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    try:
        await update.effective_message.reply_text("Jarayon bekor qilindi. Bosh menyudasiz.", reply_markup=MAIN_KEYBOARD)
        context.user_data.clear()
    except Exception as e:
        logger.error(f"cancel_handlerda xatolik: {e}")
    return ConversationHandler.END

# =============================================================================
# BILIMLAR BAZASIDAN QIDIRUV BO'LIMI
# =============================================================================

async def kb_search_entry(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    if not KNOWLEDGE_BASE_ENABLED:
        await update.message.reply_text("❌ Kechirasiz, qidiruv tizimi vaqtincha ishlamayapti.", reply_markup=MAIN_KEYBOARD)
        return ConversationHandler.END
    
    await update.message.reply_text(
        f"🔍 Bilimlar bazasidan ma'lumot qidirish.\n\nKalit so'zni yozing (masalan, 'oksid' yoki 'valentlik'):",
        reply_markup=BACK_KEYBOARD
    )
    return AWAIT_KB_SEARCH

async def kb_search_process(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    query = update.message.text.strip()
    loading = await send_loading_message(update, "🔍 Qidirilmoqda...")
    
    try:
        results = await search_knowledge(query, limit=3)
        
        if loading: await loading.delete()
        
        if results['text']:
            await update.message.reply_text(results['text'], reply_markup=BACK_KEYBOARD, parse_mode=ParseMode.MARKDOWN)
            
            if results['images']:
                media_group = [InputMediaPhoto(open(img_path, 'rb'), caption=f"📷 {Path(img_path).name}" if i == 0 else "") for i, img_path in enumerate(results['images'])]
                if media_group:
                    await update.message.reply_media_group(media=media_group)
        else:
            await update.message.reply_text(f"❌ Kechirasiz, '{query}' bo'yicha aniq ma'lumot topilmadi.", reply_markup=BACK_KEYBOARD)
            
    except Exception as e:
        logger.error(f"Qidiruv jarayonida xatolik: {e}", exc_info=True)
        if loading: await loading.delete()
        await send_error_message(update, "Qidiruvda kutilmagan xatolik yuz berdi.")
    
    return AWAIT_KB_SEARCH

# =============================================================================
# AI XIZMATLARI (MASALA YECHISH, NAZARIY SAVOL)
# =============================================================================

async def problem_solving_entry(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    await update.message.reply_text("Marhamat, masala matnini yoki rasmini yuboring:", reply_markup=BACK_KEYBOARD)
    return AWAIT_PROBLEM

async def theoretical_question_entry(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    await update.message.reply_text("Marhamat, nazariy savolingizni matn ko'rinishida yuboring:", reply_markup=BACK_KEYBOARD)
    return AWAIT_THEORY_QUESTION

async def process_ai_request(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    user = update.effective_user
    user_info = database.get_user_info(user.id)
    
    if not user_info:
        await send_error_message(update, "Foydalanuvchi ma'lumotlarini olishda xatolik. /start tugmasini bosing.")
        return ConversationHandler.END

    requests_left = user_info.get('ai_requests_left', 0)
    user_text: Optional[str] = None
    image_path: Optional[str] = None
    cost: int

    if update.message.photo:
        cost = config.IMAGE_REQUEST_COST
        user_text = update.message.caption
        try:
            image_path = create_safe_temp_file("jpg")
            photo_file = await update.message.photo[-1].get_file()
            await photo_file.download_to_drive(image_path)
        except Exception as e:
            logger.error(f"Rasmni yuklashda xatolik: {e}")
            await send_error_message(update, "Rasmni yuklashda xatolik yuz berdi.")
            return ConversationHandler.END
    else:
        cost = config.TEXT_REQUEST_COST
        user_text = update.message.text

    if requests_left < cost:
        await update.message.reply_text(
            f"😔 Kechirasiz, ushbu so'rov uchun **{cost} birlik** kerak, sizda esa **{requests_left} birlik** qolgan.\n\nIltimos, '⭐ Obuna' bo'limidan hisobingizni to'ldiring.",
            reply_markup=MAIN_KEYBOARD, parse_mode=ParseMode.MARKDOWN)
        await safe_delete_file(image_path)
        return ConversationHandler.END

    waiting_message = await send_loading_message(update, "⏳ AI javobini kutmoqdamiz...")
    
    try:
        # Har qanday nazariy savol uchun bilimlar bazasidan kontekst qidiramiz
        kb_context = get_kb_context(user_text) if user_text and KNOWLEDGE_BASE_ENABLED else ""
        
        solution_data = await ai_handler.get_solution_response(user_text=(user_text or "") + kb_context, image_path=image_path)
        
        if waiting_message: await waiting_message.delete()

        if not solution_data or ('content' not in solution_data and 'type' not in solution_data):
            await send_error_message(update, "Sun'iy intellektdan javob olinmadi yoki javob formati noto'g'ri.")
            return ConversationHandler.END

        # Bu yerda renderer orqali rasm chizish logikasi qo'shiladi (kelajakda)
        # Masalan: if solution_data.get('type') == 'structure': ...
        
        final_content = solution_data.get('content', "Noma'lum javob formati.")
        
        try:
            await update.message.reply_text(final_content, parse_mode=ParseMode.MARKDOWN)
        except TelegramError: # Agar Markdown'da xatolik bo'lsa, oddiy matn sifatida yuborish
            await update.message.reply_text(final_content)
        
        database.use_ai_request(user.id, cost)
        new_balance = requests_left - cost
        
        await update.message.reply_text(
            f"✅ So'rov bajarildi.\nHisobingizdan **{cost} birlik** yechildi.\nQolgan limit: **{new_balance} birlik**.",
            reply_markup=MAIN_KEYBOARD, parse_mode=ParseMode.MARKDOWN)

    except Exception as e:
        logger.error(f"AI so'rovini qayta ishlashda xatolik: {e}", exc_info=True)
        if waiting_message: await waiting_message.delete()
        await send_error_message(update, "Javob berishda kutilmagan xatolik yuz berdi.")
    finally:
        await safe_delete_file(image_path)
            
    return ConversationHandler.END

# =============================================================================
# BOSHQA MUSTAQIL BO'LIMLAR
# =============================================================================

async def show_subscription_info(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Barcha pullik xizmatlar va obunalar haqida to'liq ma'lumot beradi."""
    user_info = database.get_user_info(update.effective_user.id)
    requests_left = user_info.get('ai_requests_left', 0) if user_info else 0
    
    subscription_text = f"""⭐ **OBUNA VA XIZMATLAR**

Hozirgi hisobingiz: **{requests_left}** AI so'rov birligi

---
**ALOHIDA XIZMATLAR**

📄 **PDF Test Sotib Olish**
_O'zingiz bilan olib ketish uchun tayyor variantlar._
- Birinchi marta: **Bepul**
- Keyingilari: **{config.PDF_TEST_PRICE} so'm**

📚 **Darsliklar Bo'yicha Materiallar**
_Har bir bob uchun test, mashq va savol-javoblar._
- Dastlabki 3 ta so'rov: **Bepul**
- Keyingilari: **{config.CHAPTER_PRICE} so'm** (har bir fayl uchun)

🎓 **Milliy Sertifikat (PDF)**
_To'liq 43 talik variant (test, yozma ish, kalitlar)._
- Har bir variant: **{config.CERTIFICATE_PRICE} so'm**

---
**AI XIZMATLARI (Hisobdagi birliklardan sarflanadi)**

✍️ **Masala Yechish / 🧠 Nazariy Savol**
_Istalgan savolingizga AI yordamida javob oling._
- Matnli so'rov: **{config.TEXT_REQUEST_COST} birlik**
- Rasmli so'rov: **{config.IMAGE_REQUEST_COST} birlik**

---
**OYLIK OBUNALAR**
_Barcha AI xizmatlaridan foydalanish uchun._

🎓 **"O'quvchi" Tarifi**
- Limit: **{config.SUBSCRIPTIONS['oquvchi']['limit']} birlik**
- Narxi: **{config.SUBSCRIPTIONS['oquvchi']['price']} so'm / oy**

🚀 **"Ustoz Pro" Tarifi**
_Repetitorlar uchun qo'shimcha imkoniyatlar bilan._
- Limit: **{config.SUBSCRIPTIONS['ustoz']['limit']} birlik**
- Narxi: **{config.SUBSCRIPTIONS['ustoz']['price']} so'm / oy**

---
**QO'SHIMCHA PAKETLAR**
_Obunadan tashqari, AI so'rov birliklarini sotib olish._

➕ **"Tez Yordam" Paketi**
- Limit: **{config.PACKAGES['tez_yordam']['limit']} birlik**
- Narxi: **{config.PACKAGES['tez_yordam']['price']} so'm**

➕ **"Marafon" Paketi**
- Limit: **{config.PACKAGES['marafon']['limit']} birlik**
- Narxi: **{config.PACKAGES['marafon']['price']} so'm**

---
💳 **To'lov Ma'lumotlari:**
{config.PAYMENT_DETAILS}
"""
    await update.message.reply_text(subscription_text, reply_markup=MAIN_KEYBOARD, parse_mode=ParseMode.MARKDOWN)

async def referral_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    try:
        bot_username = (await context.bot.get_me()).username
        referral_link = f"https://t.me/{bot_username}?start=ref{user_id}"
        user_info = database.get_user_info(user_id)
        referral_count = user_info.get('referral_count', 0) if user_info else 0
        
        referral_text = f"""👥 **DO'STLARNI TAKLIF QILING**

Do'stlaringizni botga taklif qiling va har bir qo'shilgan do'stingiz uchun **+{config.REFERRAL_BONUS_FOR_INVITER} ta** AI so'rov birligiga ega bo'ling!

🔗 **Sizning shaxsiy taklifnomangiz:**
`{referral_link}`
_(Ushbu havolani nusxalab, do'stlaringizga yuboring)_

📊 **Sizning statistikangiz:**
- Taklif qilgan do'stlar soni: **{referral_count} ta**
"""
        await update.message.reply_text(referral_text, reply_markup=MAIN_KEYBOARD, parse_mode=ParseMode.MARKDOWN)
    except Exception as e:
        logger.error(f"Referral handler xatoligi: {e}")
        await send_error_message(update, "Taklifnoma yaratishda xatolik yuz berdi.")

async def show_user_stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("📊 'Mening Ma'lumotlarim' bo'limi reja asosida ishlab chiqilmoqda.", reply_markup=MAIN_KEYBOARD)

async def temp_disabled_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Bu bo'lim hozirda ishlab chiqilmoqda. Tez orada ishga tushadi!", reply_markup=MAIN_KEYBOARD)

# =============================================================================
# BOTNI ISHGA TUSHIRISH
# =============================================================================

def setup_handlers(application):
    # Suhbat zanjirlari (murakkab, ko'p qadamli bo'limlar)
    solve_conv = ConversationHandler(
        entry_points=[MessageHandler(filters.Regex(r"^✍️ Masala Yechish$"), problem_solving_entry)],
        states={AWAIT_PROBLEM: [MessageHandler(filters.TEXT | filters.PHOTO, process_ai_request)]},
        fallbacks=[CommandHandler('start', start), MessageHandler(filters.Regex(r"^🏠 Bosh Menyu$"), cancel_handler)]
    )

    theory_conv = ConversationHandler(
        entry_points=[MessageHandler(filters.Regex(r"^🧠 Nazariy Savolga Javob$"), theoretical_question_entry)],
        states={AWAIT_THEORY_QUESTION: [MessageHandler(filters.TEXT & ~filters.COMMAND, process_ai_request)]},
        fallbacks=[CommandHandler('start', start), MessageHandler(filters.Regex(r"^🏠 Bosh Menyu$"), cancel_handler)]
    )
    
    kb_conv = ConversationHandler(
        entry_points=[MessageHandler(filters.Regex(r"^🔍 Qidirish$"), kb_search_entry)],
        states={AWAIT_KB_SEARCH: [MessageHandler(filters.TEXT & ~filters.COMMAND, kb_search_process)]},
        fallbacks=[CommandHandler('start', start), MessageHandler(filters.Regex(r"^🏠 Bosh Menyu$"), cancel_handler)]
    )
    
    application.add_handler(solve_conv)
    application.add_handler(theory_conv)
    application.add_handler(kb_conv)
    
    # Mustaqil ishlaydigan (bir qadamli) tugmalar
    application.add_handler(CommandHandler('start', start))
    application.add_handler(MessageHandler(filters.Regex(r"^⭐ Obuna$"), show_subscription_info))
    application.add_handler(MessageHandler(filters.Regex(r"^👥 Do'stni Taklif Qilish$"), referral_handler))
    application.add_handler(MessageHandler(filters.Regex(r"^📊 Mening Ma'lumotlarim$"), show_user_stats))
    application.add_handler(MessageHandler(filters.Regex(r"^🏠 Bosh Menyu$"), start))
    
    # Hozircha vaqtinchalik o'chirib qo'yilgan bo'limlar
    temp_disabled_buttons = r"^(📝 Onlayn Sinov|📄 PDF Test Sotib Olish|❓ Darsliklar|🎓 Milliy Sertifikat|🏆 Musobaqalar|👨‍🏫 Repetitorlar Uchun)$"
    application.add_handler(MessageHandler(filters.Regex(temp_disabled_buttons), temp_disabled_handler))
    
    logger.info("Barcha handlerlar muvaffaqiyatli sozlandi.")

def main():
    if not TELEGRAM_TOKEN:
        logger.critical("KRITIK XATO: TELEGRAM_BOT_TOKEN topilmadi! .env faylini tekshiring.")
        return

    try:
        database.initialize_db()
        logger.info("Ma'lumotlar bazasi muvaffaqiyatli ishga tushirildi.")
        
        # Bilimlar bazasini ishga tushirish (agar Google kaliti bo'lsa)
        if os.getenv("GOOGLE_API_KEY") and KNOWLEDGE_BASE_ENABLED:
            # asyncio.run(ai_handler.setup_knowledge_base_async()) # Bu qismni alohida yurg'izish kerak bo'lishi mumkin
            pass
        elif not KNOWLEDGE_BASE_ENABLED:
             logger.warning("Bilimlar bazasi ishga tushmadi (xatolik).")
        else:
            logger.warning("GOOGLE_API_KEY topilmadi, bilimlar bazasi ishga tushmadi.")

        application = ApplicationBuilder().token(TELEGRAM_TOKEN).build()
        setup_handlers(application)
        
        logger.info("Bot ishga tushmoqda...")
        print(f"Bot tayyor! Bilimlar bazasi holati: {'Faol' if KNOWLEDGE_BASE_ENABLED and len(knowledge_docs)>0 else 'Faol emas'}")
        
        application.run_polling(drop_pending_updates=True)
        
    except KeyboardInterrupt:
        logger.info("Bot foydalanuvchi tomonidan to'xtatildi.")
    except Exception as e:
        logger.critical(f"Botni ishga tushirishda kritik xatolik: {e}", exc_info=True)

if __name__ == '__main__':
    main()

