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

        # Логирование нового пользователя
        logger.info(f"Новый пользователь: {user.id} - {user.username}")
        
    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Расширенная команда /help для ScoreFM"""
        help_text = f"""
📚 <b>Помощь по использованию {self.bot_name}</b>

🎵 <b>Поиск музыки:</b>
• Введите любое название песни или исполнителя
• Используйте /search для расширенного поиска
• Формат: <code>Название Исполнитель</code> или просто <code>Название</code>

📊 <b>Чарты и статистика:</b>
• /charts - мировые чарты
• /top [страна] - чарты по странам (US, UK, RU и т.д.)
• /trending - трендовые треки

⭐ <b>Избранное:</b>
• Нажмите ❤️ под любой найденной песней
• /favorites - просмотр коллекции
• /export_favorites - экспорт в CSV

📈 <b>Анализ данных:</b>
• /analyze - анализ ваших музыкальных предпочтений
• /stats - ваша статистика прослушиваний
• /compare - сравнение с другими пользователями

⚙️ <b>Настройки:</b>
• /settings - настройки поиска и уведомлений
• /language - смена языка
• /notifications - управление уведомлениями

🔧 <b>Технические команды:</b>
• /status - статус бота и API
• /report - сообщить о проблеме
• /feedback - оставить отзыв

📱 <b>Примеры запросов:</b>
<code>Bohemian Rhapsody</code>
<code>Billie Eilish bad guy</code>
<code>The Weeknd Blinding Lights</code>

💎 <b>ScoreFM Features:</b>
• Работает на Genius API
• База данных SQLite для сохранения настроек
• Умный анализ музыкальных данных
• Регулярные обновления чартов

<i>Для связи: @scoreFMbot | GitHub: ScoreFMbot</i>
"""
        
        keyboard = [
            [InlineKeyboardButton("🔄 Обновить справку", callback_data='refresh_help')],
            [InlineKeyboardButton("📱 Наш канал", url='https://t.me/scorefm_updates')],
            [InlineKeyboardButton("🐛 Сообщить об ошибке", callback_data='report_bug')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(
            help_text,
            parse_mode=ParseMode.HTML,
            reply_markup=reply_markup,
            disable_web_page_preview=True
        )
    
    async def search_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Команда /search с улучшенным интерфейсом"""
        await update.message.reply_text(
            f"🔍 <b>{self.bot_name} Поиск</b>\n\n"
            "Введите название песни, альбома или исполнителя:\n\n"
            "<i>Примеры:</i>\n"
            "• <code>Imagine Dragons Believer</code>\n"
            "• <code>Taylor Swift 1989</code>\n"
            "• <code>Queen</code>\n\n"
            "Или выберите категорию поиска:",
            parse_mode=ParseMode.HTML,
            reply_markup=InlineKeyboardMarkup([
                [
                    InlineKeyboardButton("🎵 По названию", callback_data='search_by_title'),
                    InlineKeyboardButton("👤 По исполнителю", callback_data='search_by_artist')
                ],
                [
                    InlineKeyboardButton("💿 По альбому", callback_data='search_by_album'),
                    InlineKeyboardButton("📅 По году", callback_data='search_by_year')
                ],
                [InlineKeyboardButton("❌ Отмена", callback_data='cancel')]
            ])
        )
        return SEARCH
    
    async def handle_search(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Улучшенный обработчик поиска с брендированием"""
        query = update.message.text.strip()
        
        if not query or len(query) < 2:
            await update.message.reply_text(
                "⚠️ Запрос слишком короткий. Введите минимум 2 символа."
            )
            return
        
        # Показываем красивый статус поиска
        status_message = await update.message.reply_text(
            f"🔎 <b>{self.bot_name} ищет:</b>\n"
            f"<i>{query}</i>\n\n"
            "⏳ Обработка запроса через Genius API...",
            parse_mode=ParseMode.HTML
        )
        
        try:
            # Получаем настройки пользователя
            user_id = update.effective_user.id
            settings = db.get_user_settings(user_id)
            limit = settings['max_results'] if settings else Config.MAX_SEARCH_RESULTS
            
            # Выполняем поиск через Genius API
            songs = api_handler.search_songs_genius(query, limit)
            
            if not songs:
                await status_message.edit_text(
                    f"❌ <b>Результаты поиска</b>\n\n"
                    f"По запросу '<i>{query}</i>' ничего не найдено.\n\n"
                    "<b>Рекомендации:</b>\n"
                    "• Проверьте правильность написания\n"
                    "• Попробуйте английское название\n"
                    "• Используйте только ключевые слова\n"
                    "• Или попробуйте другого исполнителя",
                    parse_mode=ParseMode.HTML
                )
                return
            
            # Сохраняем историю поиска
            db.add_search_history(user_id, query, len(songs))
            
            # Формируем ответ с брендированием
            response_text = f"""
🎵 <b>{self.bot_name} нашел:</b> <i>{query}</i>

📊 <b>Найдено песен:</b> {len(songs)}
🔗 <b>Источник:</b> Genius API
            """