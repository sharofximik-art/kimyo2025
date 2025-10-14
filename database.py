# database.py

import sqlite3
import datetime
import logging
from contextlib import contextmanager
from typing import Optional, Dict, Any
import config

logger = logging.getLogger(__name__)
DB_NAME = 'kimyo_bot.db'

@contextmanager
def get_db_connection():
    """Database connection context manager"""
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

def initialize_db():
    """Ma'lumotlar bazasini yaratadi va kerakli jadvallarni sozlaydi."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        
        # Foydalanuvchilar jadvali
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            username TEXT,
            first_name TEXT,
            subscription_type TEXT DEFAULT 'free',
            requests_left INTEGER DEFAULT 0,
            subscription_expiry_date TEXT,
            join_date TEXT DEFAULT CURRENT_TIMESTAMP,
            free_pdf_test_used INTEGER DEFAULT 0,
            chapter_requests_count INTEGER DEFAULT 0,
            referred_by INTEGER,
            referral_count INTEGER DEFAULT 0
        )
        """)
        
        # Onlayn test natijalari uchun jadvallar
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS dtm_test_results (
            result_id INTEGER PRIMARY KEY AUTOINCREMENT, 
            user_id INTEGER, 
            topic TEXT,
            correct_answers INTEGER, 
            total_questions INTEGER, 
            percentage REAL,
            date TEXT DEFAULT CURRENT_TIMESTAMP, 
            FOREIGN KEY (user_id) REFERENCES users (user_id)
        )
        """)
        
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS cert_test_results (
            result_id INTEGER PRIMARY KEY AUTOINCREMENT, 
            user_id INTEGER,
            correct_answers INTEGER, 
            total_questions INTEGER, 
            percentage REAL,
            date TEXT DEFAULT CURRENT_TIMESTAMP, 
            FOREIGN KEY (user_id) REFERENCES users (user_id)
        )
        """)
        
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS written_work_submissions (
            submission_id INTEGER PRIMARY KEY AUTOINCREMENT, 
            user_id INTEGER,
            questions TEXT, 
            submission_time TEXT DEFAULT CURRENT_TIMESTAMP,
            is_checked BOOLEAN DEFAULT 0, 
            anorganik_score INTEGER, 
            organik_score INTEGER, 
            umumiy_score INTEGER,
            FOREIGN KEY (user_id) REFERENCES users (user_id)
        )
        """)

        # Eski jadvallarga yangi ustunlarni xatoliksiz qo'shish
        columns_to_add = [
            ('free_pdf_test_used', 'INTEGER DEFAULT 0'),
            ('chapter_requests_count', 'INTEGER DEFAULT 0'), 
            ('referred_by', 'INTEGER'),
            ('referral_count', 'INTEGER DEFAULT 0')
        ]
        
        for column_name, column_def in columns_to_add:
            try:
                cursor.execute(f"ALTER TABLE users ADD COLUMN {column_name} {column_def}")
                logger.info(f"Ustun qo'shildi: {column_name}")
            except sqlite3.OperationalError as e:
                if "duplicate column name" not in str(e).lower():
                    logger.warning(f"Ustun qo'shishda xatolik {column_name}: {e}")

    logger.info("Ma'lumotlar bazasi muvaffaqiyatli tayyorlandi.")

def add_user(user_id: int, username: Optional[str], first_name: str, referred_by: Optional[int] = None):
    """Yangi foydalanuvchi qo'shadi"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT user_id FROM users WHERE user_id = ?", (user_id,))
        
        if cursor.fetchone() is None:
            requests = config.FREE_TIER_LIMIT
            if user_id == config.ADMIN_ID: 
                requests = 999999
            
            cursor.execute(
                """INSERT INTO users 
                   (user_id, username, first_name, requests_left, referred_by) 
                   VALUES (?, ?, ?, ?, ?)""",
                (user_id, username, first_name, requests, referred_by)
            )
            
            # Taklif qilgan foydalanuvchiga bonus berish
            if referred_by:
                cursor.execute(
                    """UPDATE users 
                       SET referral_count = referral_count + 1, 
                           requests_left = requests_left + ? 
                       WHERE user_id = ?""", 
                    (config.REFERRAL_BONUS_FOR_INVITER, referred_by)
                )
                logger.info(f"Referral bonus berildi: {referred_by}")
            
            logger.info(f"Yangi foydalanuvchi qo'shildi: {user_id}")

def get_user_info(user_id: int) -> Optional[Dict[str, Any]]:
    """Foydalanuvchi ma'lumotlarini qaytaradi"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE user_id = ?", (user_id,))
        user_data = cursor.fetchone()
        return dict(user_data) if user_data else None

def use_ai_request(user_id: int, cost: int = 1):
    """AI so'rovni hisobdan yechadi"""
    if user_id == config.ADMIN_ID: 
        return
    
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE users SET requests_left = requests_left - ? WHERE user_id = ?", 
            (cost, user_id)
        )
        logger.info(f"AI so'rov ishlatildi: user_id={user_id}, cost={cost}")

def add_ai_requests(user_id: int, amount: int):
    """AI so'rovlar sonini oshiradi"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE users SET requests_left = requests_left + ? WHERE user_id = ?", 
            (amount, user_id)
        )
        logger.info(f"AI so'rov qo'shildi: user_id={user_id}, amount={amount}")

def check_free_pdf_test_usage(user_id: int) -> bool:
    """Bepul PDF test ishlatilganligini tekshiradi"""
    user_info = get_user_info(user_id)
    return user_info and user_info.get('free_pdf_test_used', 0) == 1

def mark_free_pdf_test_usage(user_id: int):
    """Bepul PDF test ishlatilganligini belgilaydi"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("UPDATE users SET free_pdf_test_used = 1 WHERE user_id = ?", (user_id,))
        logger.info(f"Bepul PDF test belgilandi: {user_id}")

def get_chapter_request_count(user_id: int) -> int:
    """Bob so'rovlari sonini qaytaradi"""
    user_info = get_user_info(user_id)
    return user_info.get('chapter_requests_count', 0) if user_info else 0

def increment_chapter_request_count(user_id: int):
    """Bob so'rovlari sonini oshiradi"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE users SET chapter_requests_count = chapter_requests_count + 1 WHERE user_id = ?", 
            (user_id,)
        )
        logger.info(f"Bob so'rovi oshirildi: {user_id}")

def update_subscription(user_id: int, subscription_type: str, requests_to_add: int, duration_days: int):
    """Foydalanuvchi obunasini yangilaydi"""
    expiry_date = datetime.datetime.now() + datetime.timedelta(days=duration_days)
    
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """UPDATE users 
               SET subscription_type = ?, 
                   requests_left = requests_left + ?, 
                   subscription_expiry_date = ?
               WHERE user_id = ?""",
            (subscription_type, requests_to_add, expiry_date.isoformat(), user_id)
        )
        logger.info(f"Obuna yangilandi: user_id={user_id}, type={subscription_type}")

def save_dtm_test_result(user_id: int, topic: str, correct: int, total: int, percentage: float):
    """DTM test natijasini saqlaydi"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """INSERT INTO dtm_test_results 
               (user_id, topic, correct_answers, total_questions, percentage) 
               VALUES (?, ?, ?, ?, ?)""",
            (user_id, topic, correct, total, percentage)
        )
        logger.info(f"DTM test natijasi saqlandi: user_id={user_id}")

def save_cert_test_result(user_id: int, correct: int, total: int, percentage: float):
    """Sertifikat test natijasini saqlaydi"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """INSERT INTO cert_test_results 
               (user_id, correct_answers, total_questions, percentage) 
               VALUES (?, ?, ?, ?)""",
            (user_id, correct, total, percentage)
        )
        logger.info(f"Sertifikat test natijasi saqlandi: user_id={user_id}")

def save_written_work(user_id: int, questions: str):
    """Yozma ish topshirig'ini saqlaydi"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """INSERT INTO written_work_submissions (user_id, questions) VALUES (?, ?)""",
            (user_id, questions)
        )
        logger.info(f"Yozma ish saqlandi: user_id={user_id}")

def get_user_statistics(user_id: int) -> Dict[str, Any]:
    """Foydalanuvchi statistikalarini qaytaradi"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        
        # DTM test natijalari
        cursor.execute(
            """SELECT COUNT(*) as test_count, AVG(percentage) as avg_percentage 
               FROM dtm_test_results WHERE user_id = ?""", 
            (user_id,)
        )
        dtm_stats = cursor.fetchone()
        
        # Sertifikat test natijalari  
        cursor.execute(
            """SELECT COUNT(*) as test_count, AVG(percentage) as avg_percentage 
               FROM cert_test_results WHERE user_id = ?""", 
            (user_id,)
        )
        cert_stats = cursor.fetchone()
        
        # Yozma ishlar
        cursor.execute(
            """SELECT COUNT(*) as submission_count 
               FROM written_work_submissions WHERE user_id = ?""", 
            (user_id,)
        )
        written_stats = cursor.fetchone()
        
        return {
            'dtm_tests': {
                'count': dtm_stats['test_count'] or 0,
                'avg_percentage': dtm_stats['avg_percentage'] or 0
            },
            'cert_tests': {
                'count': cert_stats['test_count'] or 0,
                'avg_percentage': cert_stats['avg_percentage'] or 0
            },
            'written_works': {
                'count': written_stats['submission_count'] or 0
            }
        }

def check_subscription_validity(user_id: int) -> bool:
    """Obuna muddatini tekshiradi"""
    user_info = get_user_info(user_id)
    if not user_info or not user_info.get('subscription_expiry_date'):
        return False
    
    try:
        expiry_date = datetime.datetime.fromisoformat(user_info['subscription_expiry_date'])
        return datetime.datetime.now() < expiry_date
    except (ValueError, TypeError):
        return False