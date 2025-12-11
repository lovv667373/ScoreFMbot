import sys
import requests
import logging
from datetime import datetime
import json

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# === КОНФИГУРАЦИЯ ===
class Config:
    TELEGRAM_TOKEN = "8260591621:AAFax9qKq15hrmgV9cnawMsXetgXcRIpNfQ"
    
    # ТОКЕН GENIUS API
    GENIUS_TOKEN = "KhflAMI6YT_9JBVUx-lZHX2som9w81qmjeL-lH_LYvI61Ei1eNll9LxW05xfBqvS"
    
    # Настройки API
    GENIUS_BASE_URL = "https://api.genius.com"
    HEADERS = {
        'Authorization': f'Bearer {GENIUS_TOKEN}',
        'User-Agent': 'ScoreFM-Bot/1.0'
    }
    
    # Настройки бота
    BOT_NAME = "ScoreFM"
    MAX_RESULTS = 5

# === РЕАЛЬНЫЙ ПОИСК ЧЕРЕЗ GENIUS API ===
def search_genius_songs_real(query, limit=5):
    """Ищет песни через Genius API с РЕАЛЬНЫМИ запросами"""
    
    try:
        # Формируем запрос к Genius API
        url = f"{Config.GENIUS_BASE_URL}/search"
        params = {
            'q': query,
            'per_page': limit
        }
        
        logger.info(f"🔍 РЕАЛЬНЫЙ запрос к Genius API: '{query}'")
        logger.info(f"📡 Токен: {Config.GENIUS_TOKEN[:15]}...")
        
        # Отправляем ЗАПРОС
        response = requests.get(
            url, 
            headers=Config.HEADERS, 
            params=params,
            timeout=15
        )
        
        logger.info(f"📥 Ответ API: статус {response.status_code}")
        
        # Проверяем ответ
        if response.status_code == 401:
            error_msg = "❌ Ошибка авторизации Genius API. Проверьте токен!"
            logger.error(error_msg)
            return {
                'error': True,
                'message': error_msg,
                'results': []
            }
        
        if response.status_code == 429:
            error_msg = "⚠️ Превышен лимит запросов к Genius API"
            logger.warning(error_msg)
            return {
                'error': True,
                'message': error_msg,
                'results': []
            }
        
        if response.status_code != 200:
            error_msg = f"❌ Ошибка API: {response.status_code}"
            logger.error(error_msg)
            return {
                'error': True,
                'message': error_msg,
                'results': []
            }
        
        # Парсим JSON ответ
        data = response.json()
        
        # Сохраняем сырой ответ для отладки
        with open(f'debug_response_{datetime.now().strftime("%H%M%S")}.json', 'w') as f:
            json.dump(data, f, indent=2)
        
        # Извлекаем результаты
        songs = []
        if 'response' in data and 'hits' in data['response']:
            hits = data['response']['hits']
            logger.info(f"📊 Найдено хитов: {len(hits)}")
            
            for i, hit in enumerate(hits[:limit]):
                if hit['type'] == 'song':
                    song = hit['result']
                    
                    # Извлекаем данные о песне
                    song_info = {
                        'id': song.get('id', 'N/A'),
                        'title': song.get('title', 'Без названия'),
                        'artist': song.get('primary_artist', {}).get('name', 'Неизвестный исполнитель'),
                        'url': song.get('url', '#'),
                        'api_source': 'genius',
                        'result_number': i + 1
                    }
                    
                    # Добавляем дополнительные поля если есть
                    if 'song_art_image_url' in song:
                        song_info['image_url'] = song['song_art_image_url']
                    
                    if 'stats' in song and 'pageviews' in song['stats']:
                        song_info['views'] = song['stats']['pageviews']
                    
                    if 'release_date' in song:
                        song_info['release_date'] = song['release_date']
                    
                    songs.append(song_info)
                    
                    # Логируем найденную песню
                    logger.info(f"🎵 Найдена: {song_info['title']} - {song_info['artist']}")
        
        logger.info(f"✅ Успешно обработано песен: {len(songs)}")
        
        return {
            'error': False,
            'message': f"Найдено {len(songs)} песен",
            'results': songs,
            'query': query,
            'total_hits': len(data['response']['hits']) if 'response' in data and 'hits' in data['response'] else 0
        }
        
    except requests.exceptions.Timeout:
        error_msg = "⏱️ Таймаут запроса к Genius API"
        logger.error(error_msg)
        return {
            'error': True,
            'message': error_msg,
            'results': []
        }
        
    except requests.exceptions.ConnectionError:
        error_msg = "🌐 Ошибка подключения к Genius API"
        logger.error(error_msg)
        return {
            'error': True,
            'message': error_msg,
            'results': []
        }
        
    except Exception as e:
        error_msg = f"❌ Неожиданная ошибка: {str(e)}"
        logger.error(error_msg, exc_info=True)
        return {
            'error': True,
            'message': error_msg,
            'results': []
        }

# === TELEGRAM БОТ ===
try:
    from telegram import Update
    from telegram.ext import Application, CommandHandler, MessageHandler, filters, CallbackContext
    from telegram.constants import ParseMode
    from telegram.error import TelegramError
except ImportError:
    print("❌ Ошибка: python-telegram-bot не установлен!")
    print("Установите: python3 -m pip install python-telegram-bot requests")
    sys.exit(1)

async def start_command(update: Update, context: CallbackContext):
    """Команда /start"""
    user = update.effective_user
    
    welcome_text = f"""
🎵 <b>Добро пожаловать в {Config.BOT_NAME}!</b>

Я - музыкальный бот с <b>РЕАЛЬНЫМ поиском</b> через Genius API.

<b>Ваш Genius токен:</b>
<code>{Config.GENIUS_TOKEN[:30]}...</code>

<b>Что я умею:</b>
• 🔍 Искать песни через Genius API
• 🎤 Находить реальных исполнителей  
• 📊 Показывать статистику прослушиваний
• 🔗 Давать ссылки на тексты песен

<b>Просто напишите название песни или исполнителя!</b>

<i>Версия: 2.0 | API: Genius (реальные запросы)</i>
"""
    await update.message.reply_text(welcome_text, parse_mode=ParseMode.HTML)
    
    # Логируем нового пользователя
    logger.info(f"👤 Новый пользователь: {user.id} (@{user.username})")

async def help_command(update: Update, context: CallbackContext):
    """Команда /help"""
    help_text = f"""
🎧 <b>ScoreFM - Помощь (реальные запросы)</b>

<b>Ваш API статус:</b>
• Genius Token: {'✅ Активен' if Config.GENIUS_TOKEN else '❌ Не настроен'}
• Последняя проверка: {datetime.now().strftime('%H:%M:%S')}

<b>Как искать:</b>
1. Напишите название песни
2. Или имя исполнителя  
3. Или текст из песни

<b>Примеры для теста:</b>
<code>Bohemian Rhapsody</code>
<code>The Weeknd</code> 
<code>Imagine Dragons</code>
<code>Blinding Lights</code>

<b>Команды:</b>
/start - Начать
/help - Помощь  
/search - Поиск
/debug - Отладка API
/apitest - Тест API

<b>Технологии:</b>
• Python {sys.version.split()[0]}
• Telegram Bot API v22.5
• Genius Music API (реальные запросы)
• Requests для HTTP-запросов
"""
    await update.message.reply_text(help_text, parse_mode=ParseMode.HTML)

async def handle_search_message(update: Update, context: CallbackContext):
    """Обработчик поисковых запросов с РЕАЛЬНЫМИ запросами"""
    query = update.message.text.strip()
    user = update.effective_user
    
    if not query or len(query) < 2:
        await update.message.reply_text(
            "⚠️ <b>Слишком короткий запрос</b>\n"
            "Введите минимум 2 символа для поиска.",
            parse_mode=ParseMode.HTML
        )
        return
    
    # Показываем статус поиска
    status_msg = await update.message.reply_text(
        f"🔍 <b>ScoreFM ищет:</b>\n"
        f"<i>{query}</i>\n\n"
        f"📡 <b>Отправляю запрос к Genius API...</b>\n"
        f"⏳ Пожалуйста, подождите",
        parse_mode=ParseMode.HTML
    )
    
    logger.info(f"🔎 Поиск от {user.id}: '{query}'")
    
    try:
        # ВЫПОЛНЯЕМ РЕАЛЬНЫЙ ЗАПРОС К API
        result = search_genius_songs_real(query, Config.MAX_RESULTS)
        
        if result['error']:
            # Ошибка API
            await status_msg.edit_text(
                f"❌ <b>Ошибка Genius API</b>\n\n"
                f"<b>Запрос:</b> {query}\n"
                f"<b>Ошибка:</b> {result['message']}\n\n"
                f"<i>Проверьте:\n"
                f"1. Интернет-подключение\n"
                f"2. Токен Genius API\n"
                f"3. Повторите запрос позже</i>",
                parse_mode=ParseMode.HTML
            )
            return
        
        songs = result['results']
        
        if not songs:
            # Ничего не найдено
            await status_msg.edit_text(
                f"🔍 <b>Результаты поиска</b>\n\n"
                f"<b>Запрос:</b> <i>{query}</i>\n"
                f"<b>Найдено:</b> 0 песен\n\n"
                f"<i>Попробуйте:</i>\n"
                f"• Изменить запрос\n"
                f"• Использовать английский\n"
                f"• Искать по исполнителю\n\n"
                f"<code>Всего хитов в API: {result.get('total_hits', 0)}</code>",
                parse_mode=ParseMode.HTML
            )
            return
        
        # Формируем красивый ответ с РЕАЛЬНЫМИ данными
        response = f"""
🎵 <b>ScoreFM нашел:</b> <i>{query}</i>

📊 <b>Результаты из Genius API:</b>
<b>Найдено песен:</b> {len(songs)} из {result.get('total_hits', 0)}
<b>Токен API:</b> <code>{Config.GENIUS_TOKEN[:20]}...</code>
────────────────────
"""
        
        for song in songs:
            response += f"\n<b>{song['result_number']}. {song['title']}</b>"
            response += f"\n   👤 <i>{song['artist']}</i>"
            
            if 'views' in song:
                views = f"{song['views']:,}".replace(',', ' ')
                response += f"\n   👁️ {views} просмотров"
            
            if 'release_date' in song:
                response += f"\n   📅 {song['release_date']}"
            
            response += f"\n   🔗 <a href='{song['url']}'>Текст песни</a>\n"
        
        response += f"""
────────────────────
<i>Источник: Genius API | Время: {datetime.now().strftime('%H:%M:%S')}</i>

💡 <b>Совет:</b> Нажмите на ссылку, чтобы увидеть полный текст песни!
"""
        
        await status_msg.edit_text(
            response, 
            parse_mode=ParseMode.HTML,
            disable_web_page_preview=False
        )
        
        # Логируем успешный поиск
        logger.info(f"✅ Успешный поиск: '{query}' -> {len(songs)} песен")
        
    except Exception as e:
        logger.error(f"❌ Ошибка обработки запроса: {e}", exc_info=True)
        
        try:
            await status_msg.edit_text(
                f"❌ <b>Внутренняя ошибка бота</b>\n\n"
                f"Не удалось обработать запрос.\n"
                f"<code>Ошибка: {str(e)[:100]}</code>\n\n"
                f"<i>Попробуйте еще раз или сообщите об ошибке</i>",
                parse_mode=ParseMode.HTML
            )
        except:
            pass

async def debug_command(update: Update, context: CallbackContext):
    """Команда /debug - отладка API"""
    test_query = "test"
    
    await update.message.reply_text(
        f"🔧 <b>Отладка ScoreFM API</b>\n\n"
        f"<b>Текущая конфигурация:</b>\n"
        f"• Python: {sys.version.split()[0]}\n"
        f"• Genius Token: {Config.GENIUS_TOKEN[:25]}...\n"
        f"• Длина токена: {len(Config.GENIUS_TOKEN)} символов\n"
        f"• Время: {datetime.now().strftime('%H:%M:%S')}\n\n"
        f"<b>Проверяю подключение к API...</b>",
        parse_mode=ParseMode.HTML
    )
    
    # Тестовый запрос
    result = search_genius_songs_real(test_query, 1)
    
    if result['error']:
        debug_info = f"""
❌ <b>Проблема с API:</b>
{result['message']}

<b>Рекомендации:</b>
1. Проверьте токен Genius API
2. Проверьте интернет-подключение
3. Убедитесь что токен активен
4. Попробуйте позже
"""
    else:
        debug_info = f"""
✅ <b>API работает нормально!</b>

<b>Тестовый запрос:</b> "{test_query}"
<b>Найдено песен:</b> {len(result['results'])}
<b>Всего хитов в API:</b> {result.get('total_hits', 0)}

<b>Пример найденной песни:</b>
"""
        if result['results']:
            song = result['results'][0]
            debug_info += f"\n🎵 <b>{song['title']}</b>"
            debug_info += f"\n👤 <i>{song['artist']}</i>"
            debug_info += f"\n🔗 {song['url']}"
    
    await update.message.reply_text(debug_info, parse_mode=ParseMode.HTML)

async def apitest_command(update: Update, context: CallbackContext):
    """Команда /apitest - тест API с разными запросами"""
    test_queries = ["love", "rock", "pop", "hello", "test"]
    
    status_msg = await update.message.reply_text(
        "🧪 <b>Тестирование Genius API...</b>\n"
        "Проверяю различные запросы...",
        parse_mode=ParseMode.HTML
    )
    
    results_text = "🧪 <b>Результаты теста Genius API</b>\n\n"
    
    for query in test_queries:
        result = search_genius_songs_real(query, 1)
        
        if result['error']:
            results_text += f"❌ <b>{query}:</b> {result['message']}\n"
        else:
            songs = result['results']
            if songs:
                results_text += f"✅ <b>{query}:</b> {len(songs)} песен (всего хитов: {result.get('total_hits', 0)})\n"
            else:
                results_text += f"⚠️ <b>{query}:</b> 0 песен (всего хитов: {result.get('total_hits', 0)})\n"
    
    results_text += f"""
    
📋 <b>Итог теста:</b>
• Запросов отправлено: {len(test_queries)}
• Время: {datetime.now().strftime('%H:%M:%S')}
• Токен: {Config.GENIUS_TOKEN[:15]}...

<i>API работает {'' if '❌' not in results_text else 'с ошибками'}</i>
"""
    
    await status_msg.edit_text(results_text, parse_mode=ParseMode.HTML)

async def search_command(update: Update, context: CallbackContext):
    """Команда /search"""
    query = " ".join(context.args) if context.args else ""
    
    if query:
        await handle_search_message(update, context)
    else:
        await update.message.reply_text(
            "🔍 <b>Поиск песен (реальные запросы)</b>\n\n"
            "Использование: /search <запрос>\n"
            "<i>Примеры:</i>\n"
            "<code>/search Bohemian Rhapsody</code>\n"
            "<code>/search The Weeknd</code>\n"
            "<code>/search Imagine Dragons</code>\n\n"
            "<b>Или просто напишите в чат!</b>",
            parse_mode=ParseMode.HTML
        )

def main():
    """Основная функция запуска"""
    print("=" * 70)
    print("🎵 SCOREFM BOT v2.0 - РЕАЛЬНЫЕ ЗАПРОСЫ К GENIUS API")
    print("=" * 70)
    print(f"Python: {sys.version}")
    print(f"Genius Token: {Config.GENIUS_TOKEN}")
    print(f"Токен действителен: {'ДА' if Config.GENIUS_TOKEN else 'НЕТ'}")
    print("=" * 70)
    
    # Проверяем конфигурацию
    if Config.TELEGRAM_TOKEN == "ВАШ_TELEGRAM_ТОКЕН_ЗДЕСЬ":
        print("\n❌ ОШИБКА: Вставьте ваш Telegram токен!")
        print("Получите у @BotFather и вставьте в Config.TELEGRAM_TOKEN")
        print("=" * 70)
        return
    
    if not Config.GENIUS_TOKEN or Config.GENIUS_TOKEN.startswith("KhflAMI6YT_"):
        print("\n⚠️  ВНИМАНИЕ: Используется ваш реальный Genius токен")
        print("API запросы будут реальными!")
    
    # Тестовый запрос к API при запуске
    print("\n🧪 Тестирую подключение к Genius API...")
    test_result = search_genius_songs_real("test", 1)
    
    if test_result['error']:
        print(f"❌ Ошибка API: {test_result['message']}")
        print("\n⚠️  Рекомендации:")
        print("1. Проверьте интернет-подключение")
        print("2. Убедитесь что токен Genius активен")
        print("3. Проверьте на сайте genius.com/api-clients")
    else:
        print(f"✅ API подключение: ОК")
        print(f"   Найдено песен: {len(test_result['results'])}")
        print(f"   Всего хитов: {test_result.get('total_hits', 0)}")
    
    print("=" * 70)
    
    try:
        # Создаем бота
        application = Application.builder().token(Config.TELEGRAM_TOKEN).build()
        
        # Регистрируем обработчики
        application.add_handler(CommandHandler("start", start_command))
        application.add_handler(CommandHandler("help", help_command))
        application.add_handler(CommandHandler("search", search_command))
        application.add_handler(CommandHandler("debug", debug_command))
        application.add_handler(CommandHandler("apitest", apitest_command))
        application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_search_message))
        
        print("\n✅ Бот настроен и готов к работе!")
        print(f"🤖 Имя: {Config.BOT_NAME}")
        print(f"🔑 Telegram токен: {Config.TELEGRAM_TOKEN[:15]}...")
        print("📱 Ищите в Telegram: @scoreFMbot")
        print("=" * 70)
        print("🔄 Запускаю polling... (Ctrl+C для остановки)\n")
        
        # Запускаем бота
        application.run_polling()
        
    except Exception as e:
        print(f"❌ Ошибка запуска: {e}")
        print("\n🔧 Проверьте:")
        print("1. Правильность Telegram токена")
        print("2. Установлен ли python-telegram-bot: pip install python-telegram-bot")
        print("3. Установлен ли requests: pip install requests")
        print("4. Доступ в интернет")

if __name__ == "__main__":
    main()