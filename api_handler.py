import requests
import json
from typing import List, Dict, Optional
from config import Config

class APIHandler:
    def __init__(self):
        self.genius_headers = {
            'Authorization': f'Bearer {Config.GENIUS_ACCESS_TOKEN}',
            'User-Agent': f'{Config.BOT_NAME}/1.0'
        }
    
    def search_songs_genius(self, query: str, limit: int = 5) -> List[Dict]:
        """Поиск песен через Genius API с вашим токеном"""
        try:
            url = f"{Config.GENIUS_BASE_URL}/search"
            params = {
                'q': query,
                'per_page': limit
            }
            
            logger.info(f"Запрос к Genius API: {query}")
            
            response = requests.get(
                url, 
                params=params, 
                headers=self.genius_headers,
                timeout=Config.REQUEST_TIMEOUT
            )
            
            # Проверяем статус ответа
            if response.status_code == 401:
                logger.error("Ошибка авторизации Genius API. Проверьте токен!")
                return []
            elif response.status_code == 429:
                logger.error("Превышен лимит запросов Genius API")
                return []
            
            response.raise_for_status()
            
            data = response.json()
            songs = []
            
            if 'response' in data and 'hits' in data['response']:
                for hit in data['response']['hits'][:limit]:
                    if hit['type'] == 'song':
                        song = hit['result']
                        songs.append({
                            'id': str(song['id']),
                            'title': song['title'],
                            'artist': song['primary_artist']['name'],
                            'image_url': song.get('song_art_image_url', ''),
                            'url': song['url'],
                            'api_source': 'genius',
                            'stats': {
                                'pageviews': song.get('stats', {}).get('pageviews', 0),
                                'hot': song.get('stats', {}).get('hot', False)
                            }
                        })
            
            logger.info(f"Найдено песен: {len(songs)}")
            return songs
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Ошибка запроса к Genius API: {e}")
            return []
        except (KeyError, IndexError, json.JSONDecodeError) as e:
            logger.error(f"Ошибка парсинга ответа Genius: {e}")
            return []
    
    def get_song_details(self, song_id: str, source: str) -> Optional[Dict]:
        """Получение детальной информации о песне"""
        if source != 'genius':
            return None
            
        try:
            url = f"{Config.GENIUS_BASE_URL}/songs/{song_id}"
            
            response = requests.get(
                url, 
                headers=self.genius_headers,
                timeout=Config.REQUEST_TIMEOUT
            )
            response.raise_for_status()
            
            data = response.json()
            
            if 'response' not in data or 'song' not in data['response']:
                return None
                
            song = data['response']['song']
            
            return {
                'id': song_id,
                'title': song['title'],
                'artist': song['primary_artist']['name'],
                'album': song.get('album', {}).get('title', 'Неизвестный альбом'),
                'release_date': song.get('release_date', 'Неизвестно'),
                'lyrics_url': song['url'],
                'image_url': song.get('song_art_image_url', ''),
                'stats': {
                    'pageviews': song.get('stats', {}).get('pageviews', 0),
                    'hot': song.get('stats', {}).get('hot', False)
                },
                'description': song.get('description', {}).get('plain', '')
            }
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Ошибка получения деталей песни: {e}")
            return None
    
    def get_artist_info(self, artist_id: str) -> Optional[Dict]:
        """Получение информации об исполнителе"""
        try:
            url = f"{Config.GENIUS_BASE_URL}/artists/{artist_id}"
            
            response = requests.get(
                url, 
                headers=self.genius_headers,
                timeout=Config.REQUEST_TIMEOUT
            )
            response.raise_for_status()
            
            data = response.json()
            artist = data['response']['artist']
            
            return {
                'name': artist['name'],
                'image_url': artist.get('image_url', ''),
                'followers_count': artist.get('followers_count', 0),
                'description': artist.get('description', {}).get('plain', '')
            }
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Ошибка получения информации об исполнителе: {e}")
            return None

# Создаем глобальный экземпляр обработчика API
api_handler = APIHandler()