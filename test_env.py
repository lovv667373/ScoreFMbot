import os
from dotenv import load_dotenv

load_dotenv()

print("TELEGRAM_TOKEN:", os.getenv('TELEGRAM_TOKEN'))
print("GENIUS_ACCESS_TOKEN:", os.getenv('GENIUS_ACCESS_TOKEN')[:10] + "...")