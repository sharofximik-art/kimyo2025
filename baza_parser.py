# baza_parser.py

import random
from collections import defaultdict
import logging

logger = logging.getLogger(__name__)

# Baza fayllari
DTM_DB_FILE = 'baza_dtm.txt'
CERT_DB_FILE = 'baza_sertifikat.txt'

# Keshlar
dtm_base_cache = None
cert_base_cache = None

def load_dtm_base():
    """baza_dtm.txt faylini o'qiydi va tuzilmaga soladi."""
    global dtm_base_cache
    if dtm_base_cache:
        return dtm_base_cache
    
    structured_base = defaultdict(lambda: defaultdict(list))
    # ... (avvalgi javobdagi DTM bazasini o'qish logikasi to'liq) ...
    dtm_base_cache = structured_base
    logger.info(f"{DTM_DB_FILE} fayli muvaffaqiyatli o'qildi.")
    return structured_base

def load_cert_base():
    """baza_sertifikat.txt faylini o'qiydi va tuzilmaga soladi."""
    global cert_base_cache
    if cert_base_cache:
        return cert_base_cache
    
    structured_base = defaultdict(list)
    current_section = None
    
    try:
        with open(CERT_DB_FILE, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith('!'): continue
                if line.startswith('#'):
                    current_section = line.replace('#', '').strip()
                    continue
                if current_section:
                    parts = line.split('##')
                    if len(parts) != 2: continue
                    question_data = {'full_text': parts[0].strip(), 'answer': parts[1].strip()}
                    structured_base[current_section].append(question_data)
        
        cert_base_cache = structured_base
        logger.info(f"{CERT_DB_FILE} fayli muvaffaqiyatli o'qildi.")
        return structured_base
    except FileNotFoundError:
        logger.error(f"{CERT_DB_FILE} fayli topilmadi!")
        return None

# ... (get_dtm_test_variant, get_cert_test_variant va boshqa barcha funksiyalar) ...
