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

            keyboard = []
            for i, song in enumerate(songs, 1):
                response_text += f"\n{i}. <b>{song['title']}</b>\n"
                response_text += f"   👤 {song['artist']}\n"
                
                # Кнопка для каждой песни
                keyboard.append([
                    InlineKeyboardButton(
                        f"🎵 {i}. {song['title'][:25]}",
                        callback_data=f"details_{song['id']}_genius"
                    )
                ])
            
            # Добавляем дополнительные кнопки
            keyboard.extend([
                [
                    InlineKeyboardButton(
                        "📊 Показать график", 
                        callback_data=f"chart_{query}"
                    ),
                    InlineKeyboardButton(
                        "💾 Сохранить поиск", 
                        callback_data=f"save_{query}"
                    )
                ],
                [
                    InlineKeyboardButton(
                        "🔄 Новый поиск", 
                        callback_data='new_search'
                    ),
                    InlineKeyboardButton(
                        "⭐ В избранное", 
                        callback_data=f"fav_all_{query}"
                    )
                ]
            ])
            
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await status_message.edit_text(
                response_text,
                parse_mode=ParseMode.HTML,
                reply_markup=reply_markup
            )
            
        except Exception as e:
            logger.error(f"Ошибка поиска: {e}")
            await status_message.edit_text(
                "❌ <b>Ошибка поиска</b>\n\n"
                "Произошла техническая ошибка при поиске.\n"
                "Попробуйте позже или используйте другой запрос.\n\n"
                f"<i>Ошибка: {str(e)[:50]}</i>",
                parse_mode=ParseMode.HTML
            )
    
    async def show_charts(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Улучшенный показ чартов с брендированием"""
        user_id = update.effective_user.id
        
        # Определяем сообщение для редактирования
        if update.callback_query:
            message = update.callback_query.message
            await update.callback_query.answer("Загружаем чарты...")
        else:
            message = update.message
        
        status_text = f"""
📊 <b>{self.bot_name} Чарты</b>

Загрузка актуальных чартов...
⏳ Подключаемся к музыкальным базам...
        """
        
        if update.callback_query:
            await message.edit_text(status_text, parse_mode=ParseMode.HTML)
        else:
            message = await message.reply_text(status_text, parse_mode=ParseMode.HTML)
        
        try:
            # Получаем чарты (в этом примере - популярные треки из Genius)
            # Для реальной работы нужно интегрировать чарты Billboard или Spotify
            
            # Временный пример данных
            charts_data = [
                {"rank": 1, "title": "Blinding Lights", "artist": "The Weeknd", "change": "→"},
                {"rank": 2, "title": "Shape of You", "artist": "Ed Sheeran", "change": "↑"},
                {"rank": 3, "title": "Dance Monkey", "artist": "Tones and I", "change": "↓"},
                {"rank": 4, "title": "Someone You Loved", "artist": "Lewis Capaldi", "change": "→"},
                {"rank": 5, "title": "bad guy", "artist": "Billie Eilish", "change": "↑"},
            ]
            
            response_text = f"""
🏆 <b>{self.bot_name} Топ-Чарты</b>
📅 {datetime.now().strftime('%d.%m.%Y')}

<b>Мировые хиты недели:</b>
            """
            
            keyboard = []
            for track in charts_data:
                response_text += f"\n{track['rank']}. {track['change']} <b>{track['title']}</b>"
                response_text += f"\n   👤 {track['artist']}\n"
                
                keyboard.append([
                    InlineKeyboardButton(
                        f"🎵 {track['rank']}. {track['title'][:20]}",
                        callback_data=f"chart_track_{track['title']}"
                    )
                ])
            
            response_text += "\n────────────────"
            response_text += f"\n📈 <b>{self.bot_name} Charts v1.0</b>"
            response_text += "\n<i>Обновляется ежедневно</i>"
            
            # Кнопки выбора региона
            keyboard.extend([
                [
                    InlineKeyboardButton("🇺🇸 USA", callback_data='charts_US'),
                    InlineKeyboardButton("🇬🇧 UK", callback_data='charts_UK'),
                    InlineKeyboardButton("🇷🇺 Russia", callback_data='charts_RU')
                ],
                [
                    InlineKeyboardButton("🔄 Обновить", callback_data='refresh_charts'),
                    InlineKeyboardButton("📥 Экспорт", callback_data='export_charts'),
                    InlineKeyboardButton("📈 График", callback_data='charts_graph')
                ]
            ])
            
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await message.edit_text(
                response_text,
                parse_mode=ParseMode.HTML,
                reply_markup=reply_markup
            )
            
        except Exception as e:
            logger.error(f"Ошибка загрузки чартов: {e}")
            await message.edit_text(
                "❌ <b>Ошибка загрузки чартов</b>\n\n"
                "Не удалось загрузить актуальные чарты.\n"
                "Попробуйте позже или проверьте подключение.\n\n"
                f"<i>Ошибка: {str(e)[:50]}</i>",
                parse_mode=ParseMode.HTML
            )

    async def status_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Команда /status для проверки работы бота и API"""
        try:
            # Проверяем подключение к Genius API
            test_search = api_handler.search_songs_genius("test", 1)
            genius_status = "✅ Работает" if test_search is not None else "❌ Ошибка"
            
            # Проверяем базу данных
            user_count = db.get_user_count()
            db_status = "✅ Работает" if user_count >= 0 else "❌ Ошибка"
            
            # Статистика бота
            total_searches = db.get_total_searches()
            total_favorites = db.get_total_favorites()
            
            status_text = f"""
🔧 <b>{self.bot_name} Status Report</b>

<b>Основные сервисы:</b>
• Telegram Bot API: ✅ Работает
• Genius API: {genius_status}
• База данных: {db_status}

<b>Статистика бота:</b>
• Пользователей: {user_count}
• Всего поисков: {total_searches}
• Избранных треков: {total_favorites}
• Время работы: {datetime.now().strftime('%H:%M:%S')}

<b>Техническая информация:</b>
• Версия: 1.0
• Бот: @{Config.BOT_USERNAME}
• API: Genius
• База: SQLite ({Config.DATABASE_NAME})

<b>Последняя проверка:</b>
{datetime.now().strftime('%d.%m.%Y %H:%M:%S')}

<i>Все системы работают нормально</i>
            """
            
            keyboard = [
                [InlineKeyboardButton("🔄 Проверить снова", callback_data='refresh_status')],
                [InlineKeyboardButton("📊 Подробная статистика", callback_data='detailed_stats')]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await update.message.reply_text(
                status_text,
                parse_mode=ParseMode.HTML,
                reply_markup=reply_markup
            )
            
        except Exception as e:
            logger.error(f"Ошибка статуса: {e}")
            await update.message.reply_text(
                f"❌ <b>Ошибка получения статуса</b>\n\n"
                f"Не удалось проверить состояние систем.\n"
                f"Ошибка: {str(e)}",
                parse_mode=ParseMode.HTML
            )