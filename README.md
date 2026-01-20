# PDF RAG Assistant

**PDF RAG Assistant** — современное приложение для работы с PDF документами через RAG (Retrieval-Augmented Generation) с красивым веб-интерфейсом.

## Возможности

- 📄 **Обработка PDF** — загрузка и парсинг PDF файлов
- 🎨 **Веб-интерфейс** — удобный UI для работы с документами
- 🔍 **RAG Pipeline** — поиск релевантных чанков и генерация ответов
- 🤖 **Интеграция OpenAI** — использование OpenAI embeddings и chat models
- 🗃️ **Векторный поиск** — FAISS для быстрого поиска по документам
- 💾 **История чата** — сохранение всех вопросов и ответов
- 📝 **Подробное логирование** — отслеживание всех операций
- 🐳 **Docker поддержка** — готовые конфигурации для контейнеризации
- 📚 **Swagger UI** — интерактивная документация API

## Технологии

| Компонент | Технология |
|-----------|------------|
| API Framework | FastAPI |
| RAG Framework | LangChain |
| LLM Провайдер | OpenAI (GPT-4o-mini) |
| Векторная база данных | FAISS |
| База данных | PostgreSQL / SQLite |
| Парсер PDF | pdfplumber |
| ORM | SQLAlchemy |
| ASGI Server | Uvicorn |
| Frontend | HTML + JavaScript (Vanilla) |

## Быстрый старт

### Требования

- Python 3.10+ (для локального запуска)
- OpenAI API Key
- (Опционально) Docker и Docker Compose

### Установка

1. **Клонирование репозитория**

```bash
git clone https://github.com/vlzkot-beep/pdf-rag-assistant.git
cd pdf-rag-assistant
```

2. **Настройка переменных окружения**

```bash
cp .env.example .env
```

Отредактируйте `.env` и укажите ваш OPENAI_API_KEY:
```env
OPENAI_API_KEY=ваш_api_ключ
DATABASE_URL=sqlite:///rag.db
PDF_UPLOAD_DIR=./uploads
```

3. **Создание виртуального окружения**

```bash
# Windows
python -m venv .venv
.venv\Scripts\Activate.ps1

# Linux/Mac
python -m venv .venv
source .venv/bin/activate
```

4. **Установка зависимостей**

```bash
# Для Python 3.13+ (устанавливает более новые версии, совместимые с numpy 2.x)
pip install langchain langchain-openai langchain-community langchain-text-splitters openai fastapi uvicorn sqlalchemy python-dotenv pydantic requests pdfplumber faiss-cpu python-multipart

# Или из requirements.txt (для Python 3.10-3.12)
pip install -r requirements.txt
```

5. **Запуск приложения**

```bash
python -m uvicorn app.main:app --host localhost --port 8000
```

6. **Открытие веб-интерфейса**

Откройте в браузере:
**http://localhost:8000/static/index.html**

Или используйте Swagger UI для работы с API:
**http://localhost:8000/docs**

## Использование

### Через веб-интерфейс

1. **Загрузка PDF**
   - Откройте http://localhost:8000/static/index.html
   - Перетащите PDF файл или нажмите "Выберите файл"
   - Дождитесь сообщения об успешной загрузке

2. **Задавание вопросов**
   - Введите вопрос в текстовое поле
   - Нажмите "Задать вопрос"
   - Получите ответ с источниками и уровнем уверенности

### Через API

#### 1. Проверка здоровья

**GET** `/health`

```bash
curl http://localhost:8000/health
```

Ответ:
```json
{
  "status": "ok"
}
```

#### 2. Загрузка PDF

**POST** `/upload`

Загружает PDF файл и создаёт векторные представления.

```bash
curl -X POST -F "file=@document.pdf" http://localhost:8000/upload
```

Ответ:
```json
{
  "status": "success",
  "filename": "document.pdf",
  "chunks_count": 42
}
```

#### 3. Задать вопрос

**POST** `/ask`

Задаёт вопрос к загруженному документу.

```bash
curl -X POST \
  -H "Content-Type: application/json" \
  -d '{"question": "Что описывается в документе?"}' \
  http://localhost:8000/ask
```

Ответ:
```json
{
  "answer": "Документ описывает...",
  "sources": [
    "Chunk 1 text...",
    "Chunk 2 text..."
  ],
  "confidence": 0.85
}
```

## Конфигурация

### Переменные окружения

| Переменная | Описание | По умолчанию |
|-----------|-----------|---------------|
| `OPENAI_API_KEY` | OpenAI API ключ | Обязательно |
| `DATABASE_URL` | URL базы данных | `sqlite:///rag.db` |
| `PDF_UPLOAD_DIR` | Директория для загрузок | `./uploads` |
| `FAISS_INDEX_DIR` | Директория для индекса FAISS | `./faiss_index` |
| `CHUNK_SIZE` | Размер чанка (символы) | `1000` |
| `CHUNK_OVERLAP` | Перекрытие чанков (символы) | `200` |
| `TOP_K` | Количество релевантных чанков | `4` |
| `EMBEDDING_MODEL` | Модель для embeddings | `text-embedding-3-small` |
| `CHAT_MODEL` | Модель для генерации ответов | `gpt-4o-mini` |

## Структура проекта

```
pdf-rag-assistant/
├── app/
│   ├── __init__.py          # Инициализация пакета
│   ├── main.py               # FastAPI приложение
│   ├── models.py             # Pydantic модели
│   ├── rag.py                # Логика RAG пайплайна
│   ├── database.py           # Операции с базой данных
│   └── config.py             # Конфигурация
├── static/
│   └── index.html           # Веб-интерфейс
├── uploads/                  # Загруженные PDF файлы
├── faiss_index/             # Векторный индекс FAISS
├── requirements.txt         # Зависимости Python (Python 3.10-3.12)
├── client_example.py        # Пример клиента на Python
├── .env.example            # Шаблон переменных окружения
├── docker-compose.yml       # Конфигурация Docker Compose
├── Dockerfile              # Определение Docker образа
└── README.md              # Этот файл
```

## Архитектура

### Поток RAG пайплайна

```
Загрузка PDF
    ↓
Извлечение текста (pdfplumber)
    ↓
Разделение на чанки (LangChain)
    ↓
Создание embeddings (OpenAI)
    ↓
Сохранение в векторную базу (FAISS)
    ↓
Обработка запроса
    ↓
Векторный поиск (FAISS)
    ↓
Получение контекста
    ↓
Генерация ответа (OpenAI Chat)
    ↓
Ответ + Источники
```

## Решение проблем

### Проблемы с установкой

**Ошибка с numpy на Python 3.13+**

```bash
# Вместо requirements.txt используйте:
pip install langchain langchain-openai langchain-community langchain-text-splitters openai fastapi uvicorn sqlalchemy python-dotenv pydantic requests pdfplumber faiss-cpu python-multipart
```

**Ошибка региона OpenAI**

```
Country, region, or territory not supported
```

Решение: Используйте VPN для доступа к OpenAI API.

### Ошибки приложения

**Индекс FAISS не найден**

```bash
# Загрузите PDF файл для создания индекса
curl -X POST -F "file=@document.pdf" http://localhost:8000/upload
```

**Ошибки OpenAI API**

```bash
# Проверьте OPENAI_API_KEY в .env файле
# Убедитесь, что VPN включен (если используете)
```

## Docker деплой

### Запуск с Docker

```bash
docker-compose up -d
```

После запуска откройте:
- Веб-интерфейс: http://localhost:8000/static/index.html
- Swagger UI: http://localhost:8000/docs
- Health Check: http://localhost:8000/health

### Перезапуск контейнеров

```bash
docker-compose restart
```

### Просмотр логов

```bash
# Все контейнеры
docker-compose logs -f

# Только API
docker-compose logs -f api

# Только PostgreSQL
docker-compose logs -f postgres
```

## Деплой в продакшн

### Рекомендации по безопасности

1. **Используйте HTTPS**
   - Добавьте Nginx или другой reverse proxy
   - Настройте SSL сертификат (Let's Encrypt)

2. **Скрытие чувствительных данных**
   ```bash
   # Не коммитьте .env файл
   echo ".env" >> .gitignore
   ```

3. **Ограничение CORS**
   ```python
   # В app/main.py замените "*" на домены вашего приложения
   app.add_middleware(
       CORSMiddleware,
       allow_origins=["https://yourdomain.com"],
       allow_credentials=True,
       allow_methods=["*"],
       allow_headers=["*"],
   )
   ```

4. **Настройка логирования**
   - Отправляйте логи в централизованную систему (ELK, Loki, и т.д.)
   - Мониторируйте метрики приложения

5. **Использование переменных окружения**
   - Не храните секреты в коде
   - Используйте секреты в вашей платформе деплоя

## Разработка

### Запуск тестов

```bash
# TODO: Добавить тесты
pytest
```

### Проверка кода

```bash
# TODO: Добавить линтеры
ruff check .
black .
```

## Планируемые улучшения

- [ ] Аутентификация и авторизация пользователей
- [ ] Множественная загрузка документов
- [ ] Экспорт ответов в PDF/Word
- [ ] Кэширование ответов (Redis)
- [ ] Поддержка других LLM провайдеров
- [ ] Webhooks для асинхронной обработки
- [ ] Rate limiting
- [ ] Аналитика использования

## Лицензия

MIT License

## Участие

Contributions приветствуются! Пожалуйста, создавайте Pull Request.

## Поддержка

Для вопросов и проблем, пожалуйста, откройте issue на GitHub:
https://github.com/vlzkot-beep/pdf-rag-assistant/issues
