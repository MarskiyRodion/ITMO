# 🚀 Инструкция по развертыванию

## 📋 Быстрый старт

### 1. Локальная демонстрация (без Telegram)

```bash
# Клонирование и установка
git clone <repository-url>
cd testITMO
pip install requests beautifulsoup4 scikit-learn nltk pandas

# Запуск демо
python demo.py
```

### 2. Telegram бот (полная функциональность)

#### Получение токена бота

1. Найдите @BotFather в Telegram
2. Отправьте `/newbot`
3. Следуйте инструкциям для создания бота
4. Сохраните полученный токен

#### Настройка и запуск

```bash
# Установка всех зависимостей
pip install -r requirements.txt

# Создание файла с переменными окружения
echo "TELEGRAM_BOT_TOKEN=your_bot_token_here" > .env

# Запуск бота
python telegram_bot.py
```

## 🐳 Docker развертывание

### Dockerfile

```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

CMD ["python", "telegram_bot.py"]
```

### Docker Compose

```yaml
version: '3.8'
services:
  itmo-chatbot:
    build: .
    environment:
      - TELEGRAM_BOT_TOKEN=${TELEGRAM_BOT_TOKEN}
    restart: unless-stopped
```

### Запуск с Docker

```bash
# Сборка образа
docker build -t itmo-chatbot .

# Запуск контейнера
docker run -e TELEGRAM_BOT_TOKEN=your_token itmo-chatbot

# Или с Docker Compose
echo "TELEGRAM_BOT_TOKEN=your_token" > .env
docker-compose up -d
```

## ☁️ Облачное развертывание

### Heroku

1. **Подготовка файлов:**

```bash
# Procfile
echo "web: python telegram_bot.py" > Procfile

# runtime.txt
echo "python-3.9.7" > runtime.txt
```

2. **Развертывание:**

```bash
# Установка Heroku CLI
# Логин в Heroku
heroku login

# Создание приложения
heroku create itmo-chatbot-app

# Установка переменных окружения
heroku config:set TELEGRAM_BOT_TOKEN=your_token

# Развертывание
git add .
git commit -m "Deploy ITMO chatbot"
git push heroku main
```

### Railway

1. Подключите GitHub репозиторий к Railway
2. Установите переменную окружения `TELEGRAM_BOT_TOKEN`
3. Railway автоматически развернет приложение

### DigitalOcean App Platform

1. **Создание App Spec:**

```yaml
name: itmo-chatbot
services:
- name: bot
  source_dir: /
  github:
    repo: your-username/itmo-chatbot
    branch: main
  run_command: python telegram_bot.py
  environment_slug: python
  instance_count: 1
  instance_size_slug: basic-xxs
  envs:
  - key: TELEGRAM_BOT_TOKEN
    value: your_token_here
    type: SECRET
```

## 🔧 Настройка производственной среды

### 1. Переменные окружения

```bash
# .env файл для production
TELEGRAM_BOT_TOKEN=your_production_token
OPENAI_API_KEY=your_openai_key_optional
LOG_LEVEL=INFO
DATABASE_URL=postgresql://user:pass@host:port/db
REDIS_URL=redis://localhost:6379
```

### 2. Логирование

```python
# config.py
import logging
import os

LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')

logging.basicConfig(
    level=getattr(logging, LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('bot.log'),
        logging.StreamHandler()
    ]
)
```

### 3. База данных (опционально)

```python
# database.py
import os
import psycopg2
from urllib.parse import urlparse

DATABASE_URL = os.getenv('DATABASE_URL')

def get_db_connection():
    url = urlparse(DATABASE_URL)
    return psycopg2.connect(
        database=url.path[1:],
        user=url.username,
        password=url.password,
        host=url.hostname,
        port=url.port
    )
```

## 📊 Мониторинг и метрики

### 1. Healthcheck

```python
# health.py
from flask import Flask
app = Flask(__name__)

@app.route('/health')
def health():
    return {'status': 'healthy'}, 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080)
```

### 2. Метрики использования

```python
# metrics.py
import time
from functools import wraps

def track_usage(func):
    @wraps(func)
    async def wrapper(*args, **kwargs):
        start_time = time.time()
        try:
            result = await func(*args, **kwargs)
            # Логируем успешное выполнение
            logger.info(f"{func.__name__} completed in {time.time() - start_time:.2f}s")
            return result
        except Exception as e:
            # Логируем ошибки
            logger.error(f"{func.__name__} failed: {e}")
            raise
    return wrapper
```

## 🔒 Безопасность

### 1. Secrets management

```python
# secrets.py
import os
from cryptography.fernet import Fernet

def encrypt_token(token):
    key = Fernet.generate_key()
    f = Fernet(key)
    encrypted_token = f.encrypt(token.encode())
    return key, encrypted_token

def decrypt_token(key, encrypted_token):
    f = Fernet(key)
    return f.decrypt(encrypted_token).decode()
```

### 2. Rate limiting

```python
# rate_limit.py
from collections import defaultdict
import time

class RateLimiter:
    def __init__(self, max_requests=10, time_window=60):
        self.max_requests = max_requests
        self.time_window = time_window
        self.requests = defaultdict(list)
    
    def is_allowed(self, user_id):
        now = time.time()
        user_requests = self.requests[user_id]
        
        # Удаляем старые запросы
        user_requests[:] = [req_time for req_time in user_requests 
                           if now - req_time < self.time_window]
        
        if len(user_requests) >= self.max_requests:
            return False
        
        user_requests.append(now)
        return True
```

## 🧪 Тестирование

### 1. Unit тесты

```python
# test_knowledge_base.py
import unittest
from knowledge_base import KnowledgeBase

class TestKnowledgeBase(unittest.TestCase):
    def setUp(self):
        self.kb = KnowledgeBase()
    
    def test_search_content(self):
        results = self.kb.search_content("предметы AI")
        self.assertGreater(len(results), 0)
    
    def test_is_relevant_question(self):
        self.assertTrue(self.kb.is_relevant_question("Какие предметы в магистратуре?"))
        self.assertFalse(self.kb.is_relevant_question("Как дела?"))

if __name__ == '__main__':
    unittest.main()
```

### 2. Интеграционные тесты

```python
# test_bot.py
import pytest
from unittest.mock import AsyncMock
from telegram_bot import ITMOChatBot

@pytest.mark.asyncio
async def test_start_command():
    bot = ITMOChatBot("test_token")
    update = AsyncMock()
    context = AsyncMock()
    
    await bot.start(update, context)
    
    update.message.reply_text.assert_called_once()
```

### 3. Запуск тестов

```bash
# Установка pytest
pip install pytest pytest-asyncio

# Запуск тестов
pytest tests/ -v

# Покрытие кода
pip install pytest-cov
pytest --cov=. tests/
```

## 📈 Масштабирование

### 1. Горизонтальное масштабирование

```yaml
# kubernetes deployment
apiVersion: apps/v1
kind: Deployment
metadata:
  name: itmo-chatbot
spec:
  replicas: 3
  selector:
    matchLabels:
      app: itmo-chatbot
  template:
    metadata:
      labels:
        app: itmo-chatbot
    spec:
      containers:
      - name: bot
        image: itmo-chatbot:latest
        env:
        - name: TELEGRAM_BOT_TOKEN
          valueFrom:
            secretKeyRef:
              name: bot-secrets
              key: token
```

### 2. Кэширование

```python
# cache.py
import redis
import json
from functools import wraps

redis_client = redis.Redis(host='localhost', port=6379, db=0)

def cache_result(expiration=3600):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            cache_key = f"{func.__name__}:{hash(str(args) + str(kwargs))}"
            
            # Попытка получить из кэша
            cached_result = redis_client.get(cache_key)
            if cached_result:
                return json.loads(cached_result)
            
            # Выполнение функции и кэширование результата
            result = func(*args, **kwargs)
            redis_client.setex(cache_key, expiration, json.dumps(result))
            return result
        return wrapper
    return decorator
```

## 🔄 CI/CD Pipeline

### GitHub Actions

```yaml
# .github/workflows/deploy.yml
name: Deploy ITMO Chatbot

on:
  push:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v2
    - name: Set up Python
      uses: actions/setup-python@v2
      with:
        python-version: 3.9
    - name: Install dependencies
      run: |
        pip install -r requirements.txt
        pip install pytest
    - name: Run tests
      run: pytest

  deploy:
    needs: test
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v2
    - name: Deploy to Heroku
      uses: akhileshns/heroku-deploy@v3.12.12
      with:
        heroku_api_key: ${{secrets.HEROKU_API_KEY}}
        heroku_app_name: "itmo-chatbot-app"
        heroku_email: "your-email@example.com"
```

## 📋 Чеклист развертывания

### Перед развертыванием

- [ ] Получен токен Telegram бота
- [ ] Настроены переменные окружения
- [ ] Проведены тесты локально
- [ ] Настроено логирование
- [ ] Подготовлены файлы конфигурации

### После развертывания

- [ ] Проверена работоспособность бота
- [ ] Настроен мониторинг
- [ ] Проверены логи
- [ ] Протестированы основные сценарии
- [ ] Настроены алерты

### Обслуживание

- [ ] Регулярное обновление зависимостей
- [ ] Мониторинг производительности
- [ ] Резервное копирование данных
- [ ] Обновление контента программ

## 🆘 Устранение неполадок

### Частые проблемы

1. **Бот не отвечает:**
   - Проверьте токен бота
   - Убедитесь, что бот запущен
   - Проверьте логи на ошибки

2. **Ошибки импорта:**
   - Установите все зависимости
   - Проверьте версию Python
   - Используйте виртуальное окружение

3. **Проблемы с парсером:**
   - Проверьте доступность сайтов
   - Обновите User-Agent
   - Добавьте обработку ошибок

### Логи и отладка

```bash
# Просмотр логов
tail -f bot.log

# Отладка в Docker
docker logs container_name

# Отладка в Heroku
heroku logs --tail -a your-app-name
```

## 📞 Поддержка

При возникновении проблем:

1. Проверьте документацию
2. Изучите логи приложения
3. Создайте Issue в репозитории
4. Обратитесь к сообществу разработчиков

---

**Успешного развертывания! 🚀**
