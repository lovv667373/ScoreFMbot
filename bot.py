import logging
import asyncio
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, MessageHandler, 
    CallbackQueryHandler, ContextTypes, filters,
    ConversationHandler
)
from telegram.constants import ParseMode

from config import Config
from database import db
from api_handler import api_handler
from data_analysis import DataAnalyzer

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Состояния для ConversationHandler
SEARCH, SETTINGS, FEEDBACK = range(3)

class ScoreFMBot:
    def __init__(self):
        self.app = None
        self.data_analyzer = DataAnalyzer()
        self.bot_name = Config.BOT_NAME
        
    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик команды /start с брендированием ScoreFM"""
        user = update.effective_user
        message = update.message