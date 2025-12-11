import os
from dotenv import load_dotenv

load_dotenv()

class Config:
     # Основные настройки бота
    BOT_NAME = os.getenv('BOT_NAME', 'ScoreFM')
    BOT_USERNAME = os.getenv('BOT_USERNAME', 'scoreFMbot')

     # Telegram Bot Token
    TELEGRAM_TOKEN = os.getenv('TELEGRAM_TOKEN')
    if not TELEGRAM_TOKEN:
        raise ValueError("TELEGRAM_TOKEN не найден в .env файле!")
    
     # Genius API - ваши данные
    GENIUS_CLIENT_ID = os.getenv('GENIUS_CLIENT_ID')
    GENIUS_CLIENT_SECRET = os.getenv('GENIUS_CLIENT_SECRET')
    GENIUS_ACCESS_TOKEN = os.getenv('GENIUS_ACCESS_TOKEN')
    
    GENIUS_BASE_URL = "https://api.genius.com"
    GENIUS_AUTH_URL = "https://api.genius.com/oauth/authorize"
    GENIUS_TOKEN_URL = "https://api.genius.com/oauth/token"