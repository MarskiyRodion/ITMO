import os
from dotenv import load_dotenv

load_dotenv()

# Telegram Bot Token
TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')

# OpenAI API Key (optional, for enhanced responses)
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')

# URLs для парсинга
AI_PROGRAM_URL = "https://abit.itmo.ru/program/master/ai"
AI_PRODUCT_URL = "https://abit.itmo.ru/program/master/ai_product"

# Настройки парсера
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
}

# Файлы для сохранения данных
AI_DATA_FILE = "data/ai_program.json"
AI_PRODUCT_DATA_FILE = "data/ai_product_program.json"
