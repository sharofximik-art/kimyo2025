# ai_handler.py
import os
import logging
import json
# ... (boshqa importlar avvalgidek qoladi) ...
import google.generativeai as genai

# YANGI: Bilimlar bazasi modulini import qilish
import knowledge_base

# ... (AI klientlarini sozlash qismi avvalgidek qoladi) ...

# --- YANGILANGAN PROMTLAR ---

# Bu promt endi faqat masala yechish uchun ishlatiladi
SOLVE_PROMPT = """
Sen kimyo fani bo'yicha yuqori malakali ekspert-repetitorsan...
... (bu promtning to'liq matni avvalgi javoblardagi kabi, o'zgarishsiz qoladi) ...
"""

# Bu "Nazariy Savol" uchun yangi, RAG-ga moslashgan promt
KNOWLEDGE_PROMPT = """
Sen O'zbekistonlik yuqori malakali kimyo o'qituvchisisan. Sening vazifang - quyida berilgan MAXSUS MANBALARGA tayanib, foydalanuvchining savoliga aniq, to'liq va o'zbek tilida javob berish.

QOIDALAR:
1.  Javobingni faqat va faqat "MAXSUS MANBALAR" sarlavhasi ostidagi matnlarga asoslab tuz.
2.  Agar manbalarda javob topilmasa, o'zingning umumiy bilimlaringdan foydalan, lekin javobing boshida "Manbalarda aniq javob topilmadi, lekin umumiy ma'lumotlarga ko'ra..." deb yozib o't.
3.  Javobni iloji boricha sodda va tushunarli tilda bayon qil.

---
MAXSUS MANBALAR:
{context}
---

Foydalanuvchi Savoli: {query}
"""

# ... (make_generative_request funksiyasi avvalgidek qoladi) ...

async def get_solution_response(user_text: str = None, image_path: str = None) -> dict or None:
    """AI'dan masala yechimini JSON formatida oladi (Bu funksiya RAG ishlatmaydi)."""
    final_user_text = user_text if user_text else "Rasmda berilgan masalani yechib bering."
    prompt = SOLVE_PROMPT.format(user_text=final_user_text)
    # Bu yerda make_generative_request'ning async versiyasi chaqirilishi kerak
    # Hozircha oddiy, sinxron funksiya deb tasavvur qilamiz
    return await make_generative_request(prompt, image_path)


async def get_knowledge_based_answer(query: str):
    """Bilimlar bazasidan ma'lumot qidiradi va AI yordamida javob generatsiya qiladi."""
    logger.info(f"Bilimlar bazasidan '{query}' so'rovi uchun ma'lumot qidirilmoqda...")
    
    # 1-Qadam: Qidirish (Retrieval)
    context = knowledge_base.find_best_chunks(query)
    
    if not context:
        logger.warning("Bilimlar bazasidan mos ma'lumot topilmadi.")
        # Agar kontekst topilmasa ham, AIga umumiy bilimiga tayanishi uchun so'rov yuboramiz
        context = "Tegishli ma'lumot topilmadi."

    # 2-Qadam: Boyitish va Javob Yaratish (Augmentation & Generation)
    prompt = KNOWLEDGE_PROMPT.format(context=context, query=query)
    
    # Bu yerda matnli javob qaytaradigan AI modelini chaqiramiz (masalan, Gemini Flash)
    try:
        model = genai.GenerativeModel('gemini-1.5-flash-latest')
        response = await model.generate_content_async(prompt)
        return response.text
    except Exception as e:
        logger.error(f"Bilimlar bazasi asosida javob yaratishda xatolik: {e}")
        return "Kechirasiz, savolingizga javob berishda xatolik yuz berdi."

# ... (qolgan funksiyalar: generate_test_data va hokazo) ...
