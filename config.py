import os
from dotenv import load_dotenv

load_dotenv()

class Config:
     # Основные настройки бота
    BOT_NAME = os.getenv('BOT_NAME', 'ScoreFM')
    BOT_USERNAME = os.getenv('BOT_USERNAME', 'scoreFMbot')