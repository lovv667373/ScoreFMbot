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

    # Настройки базы данных
    DATABASE_NAME = "scorefm_bot.db"

    # Настройки бота
    MAX_SEARCH_RESULTS = 8  # Увеличил для лучшего отображения
    CACHE_TIME = 300  # 5 минут кэширования
    REQUEST_TIMEOUT = 15  # Таймаут запросов

     # Настройки OAuth (если понадобится для расширения)
    REDIRECT_URI = "http://localhost:5000/callback"
    OAUTH_SCOPES = "me"  # Базовые разрешения Genius API
    
    # URL для лабораторной работы
    BOT_ICON_URL = "https://img.icons8.com/color/96/000000/music-robot.png"
    GITHUB_REPO_URL = "https://github.com/ваш-логин/ScoreFMbot"
    PROJECT_WEBSITE = f"https://t.me//scoreFMbot"