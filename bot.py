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

        # Добавляем пользователя в базу данных
        db.add_user(
            user_id=user.id,
            username=user.username,
            first_name=user.first_name,
            last_name=user.last_name,
            language_code=user.language_code
        )

         # Приветственное сообщение
        welcome_text = f"""
🎧 <b>Добро пожаловать в {self.bot_name}!</b>

Я - ваш умный музыкальный помощник, который найдет любую информацию о песнях, исполнителях и чартах.

✨ <b>Основные возможности:</b>
• 🔍 Поиск песен и текстов
• 📊 Музыкальные чарты и статистика
• ⭐ Персональная коллекция избранного
• 📈 Анализ музыкальных предпочтений
• 🎯 Рекомендации на основе вашего вкуса

📋 <b>Быстрые команды:</b>
/search - Найти песню или исполнителя
/charts - Топ-чарты недели
/favorites - Ваше избранное
/history - История поиска
/analyze - Анализ ваших вкусов
/settings - Настройки бота
/help - Полная инструкция

💡 <b>Совет:</b> Просто напишите название песни в чат для мгновенного поиска!

<i>Версия: 1.0 | API: Genius</i>
"""
        
        # Клавиатура с основными функциями
        keyboard = [
            [
                InlineKeyboardButton("🔍 Быстрый поиск", callback_data='quick_search'),
                InlineKeyboardButton("📊 Чарты", callback_data='quick_charts')
            ],
            [
                InlineKeyboardButton("⭐ Избранное", callback_data='quick_favorites'),
                InlineKeyboardButton("📈 Анализ", callback_data='quick_analyze')
            ],
            [
                InlineKeyboardButton("⚙️ Настройки", callback_data='settings'),
                InlineKeyboardButton("❓ Помощь", callback_data='help')
            ]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        # Отправка приветственного сообщения
        await message.reply_photo(
            photo="https://img.icons8.com/color/192/000000/music-robot.png",
            caption=welcome_text,
            parse_mode=ParseMode.HTML,
            reply_markup=reply_markup
        )