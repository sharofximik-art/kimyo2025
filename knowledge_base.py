# knowledge_base.py
import os
import logging
import google.generativeai as genai
import pandas as pd
import numpy as np

# Bu yerda siz ishlatmoqchi bo'lgan embedding modelini tanlaysiz.
# "text-embedding-004" Google'ning kuchli va samarali modellaridan biri.
EMBEDDING_MODEL = 'text-embedding-004'
KNOWLEDGE_DIR = 'knowledge'

logger = logging.getLogger(__name__)
df = None  # Ma'lumotlarni saqlash uchun global DataFrame

def get_text_from_file(file_path):
    """Turli formatdagi fayllardan matnni ajratib oladi."""
    try:
        if file_path.endswith('.txt'):
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        # Kelajakda .pdf va .docx uchun ham funksiyalar qo'shish mumkin
        # Masalan, PyPDF2 yoki python-docx kutubxonalari yordamida
        else:
            return None
    except Exception as e:
        logger.error(f"'{file_path}' faylini o'qishda xatolik: {e}")
        return None

def setup_knowledge_base():
    """'knowledge' papkasini skanerlaydi, matnlarni o'qiydi va embedding'larini yaratadi."""
    global df
    logger.info("'knowledge' papkasini o'qish va bilimlar bazasini yaratish boshlandi...")
    
    all_texts = []
    # Papka ichidagi barcha fayllarni aylanib chiqish
    for filename in os.listdir(KNOWLEDGE_DIR):
        if filename.startswith('.'): continue # Yashirin fayllarni o'tkazib yuborish
        
        file_path = os.path.join(KNOWLEDGE_DIR, filename)
        if os.path.isfile(file_path):
            text = get_text_from_file(file_path)
            if text:
                # Matnni mantiqiy qismlarga bo'lish (masalan, har 1000 belgidan)
                chunks = [text[i:i+1000] for i in range(0, len(text), 1000)]
                for chunk in chunks:
                    all_texts.append(chunk)

    if not all_texts:
        logger.warning("'knowledge' papkasida o'qish uchun matnli fayllar topilmadi.")
        df = pd.DataFrame(columns=['Text', 'Embeddings'])
        return

    # Matnlardan embedding'lar yaratish
    try:
        logger.info(f"{len(all_texts)} ta matn qismidan embedding'lar yaratilmoqda...")
        result = genai.embed_content(model=EMBEDDING_MODEL,
                                     content=all_texts,
                                     task_type="retrieval_document")
        
        # Natijalarni DataFrame'ga saqlash
        df = pd.DataFrame(all_texts, columns=['Text'])
        df['Embeddings'] = result['embedding']
        logger.info("✅ Bilimlar bazasi muvaffaqiyatli yaratildi va xotiraga yuklandi.")
    except Exception as e:
        logger.error(f"Embedding yaratishda xatolik: {e}. Google API kalitini tekshiring.")
        df = pd.DataFrame(columns=['Text', 'Embeddings'])


def find_best_chunks(query, count=3):
    """Foydalanuvchi so'roviga eng mos keladigan matn qismlarini topadi."""
    if df is None or df.empty:
        return ""
        
    try:
        query_embedding = genai.embed_content(model=EMBEDDING_MODEL,
                                              content=query,
                                              task_type="retrieval_query")
        
        # Vektorli o'xshashlikni hisoblash (dot product)
        dot_products = np.dot(np.stack(df['Embeddings']), query_embedding['embedding'])
        
        # Eng yuqori o'xshashlikka ega bo'lgan 'count' ta indeksni topish
        indices = np.argsort(dot_products)[-count:]
        
        # Eng o'xshash matn qismlarini birlashtirib qaytarish
        relevant_texts = "\n---\n".join(df.iloc[indices]['Text'].tolist())
        return relevant_texts
    except Exception as e:
        logger.error(f"O'xshash matnlarni qidirishda xatolik: {e}")
        return ""

# Agar fayl to'g'ridan-to'g'ri ishga tushirilsa, bazani test uchun sozlash
if __name__ == '__main__':
    # .env faylini yuklash uchun
    from dotenv import load_dotenv
    load_dotenv()
    
    # Google API kalitini sozlash
    api_key = os.getenv("GOOGLE_API_KEY")
    if api_key:
        genai.configure(api_key=api_key)
        setup_knowledge_base()
        if df is not None and not df.empty:
            test_query = "Oksidlar nima?"
            best_chunks = find_best_chunks(test_query)
            print(f"'{test_query}' so'rovi uchun topilgan eng yaxshi matn qismlari:\n{best_chunks}")
    else:
        print("Iltimos, .env fayliga GOOGLE_API_KEY'ni kiriting.")
