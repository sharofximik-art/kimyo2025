#!/usr/bin/env python3
# main.py - Railway uchun asosiy kirish nuqtasi

import logging
import sys

# Logging sozlash
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO,
    handlers=[
        logging.FileHandler('bot.log', encoding='utf-8'),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)

if __name__ == '__main__':
    try:
        logger.info("🚀 Bot ishga tushirilmoqda...")
        
        # bot.py dan main funksiyasini import qilish va ishga tushirish
        from bot import main
        main()
        
    except KeyboardInterrupt:
        logger.info("⛔ Bot foydalanuvchi tomonidan to'xtatildi")
    except Exception as e:
        logger.critical(f"❌ Botni ishga tushirishda kritik xatolik: {e}", exc_info=True)
        sys.exit(1)
