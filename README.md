# PDF RAG System

**PDF RAG Assistant** — современное приложение для работы с PDF документами через RAG (Retrieval-Augmented Generation) с веб-интерфейсом.

Built with FastAPI, LangChain, OpenAI, FAISS, and PostgreSQL.

## Features / Возможности

- 📄 **PDF Processing** — загрузка и обработка PDF файлов
- 🎨 **Web Interface** — красивый UI для загрузки документов и задавания вопросов
- 🔍 **RAG Pipeline** — поиск релевантных чанков и генерация ответов
- 🤖 **OpenAI Integration** — использование OpenAI embeddings и chat models
- 🗃️ **Vector Search** — FAISS для быстрого векторного поиска
- 💾 **Chat History** — сохранение истории в PostgreSQL/SQLite
- 📝 **Comprehensive Logging** — подробное логирование всех операций
- 🐳 **Docker Support** — готовые Docker и docker-compose конфигурации
- 📚 **Swagger UI** — интерактивная документация API

## Tech Stack / Стек технологий

| Component | Technology |
|-----------|------------|
| API Framework | FastAPI |
| RAG Framework | LangChain |
| LLM Provider | OpenAI (GPT-4o-mini) |
| Vector Database | FAISS |
| Database | PostgreSQL / SQLite |
| PDF Parser | pdfplumber |
| ORM | SQLAlchemy |
| ASGI Server | Uvicorn |
| Frontend | HTML + JavaScript (Vanilla) |

## Quick Start / Быстрый старт

### Prerequisites / Требования

- Python 3.10+ (для локального запуска)
- OpenAI API Key
- (Опционально) Docker и Docker Compose

### Installation / Установка

1. **Клонирование репозитория / Clone repository**

```bash
git clone <repository-url>
cd RAG_BOT
```

2. **Настройка переменных окружения / Configure environment variables**

```bash
cp .env.example .env
```

Отредактируйте `.env` и укажите ваш OPENAI_API_KEY:
```env
OPENAI_API_KEY=your_actual_api_key_here
DATABASE_URL=sqlite:///rag.db
PDF_UPLOAD_DIR=./uploads
```

3. **Создание виртуального окружения / Create virtual environment**

```bash
# Windows
python -m venv .venv
.venv\Scripts\Activate.ps1

# Linux/Mac
python -m venv .venv
source .venv/bin/activate
```

4. **Установка зависимостей / Install dependencies**

```bash
# Для Python 3.13+ (устанавливает более новые версии совместимые с numpy 2.x)
pip install langchain langchain-openai langchain-community langchain-text-splitters openai fastapi uvicorn sqlalchemy python-dotenv pydantic requests pdfplumber faiss-cpu python-multipart

# Или из requirements.txt (для Python 3.10-3.12)
pip install -r requirements.txt
```

5. **Запуск приложения / Run application**

```bash
python -m uvicorn app.main:app --host localhost --port 8000
```

6. **Открытие веб-интерфейса / Open web interface**

Откройте в браузере:
**http://localhost:8000/static/index.html**

Или используйте Swagger UI для API:
**http://localhost:8000/docs**

## Usage / Использование

### Через веб-интерфейс / Via Web Interface

1. **Загрузка PDF**
   - Откройте http://localhost:8000/static/index.html
   - Перетащите PDF файл или нажмите "Выберите файл"
   - Дождитесь сообщения об успешной загрузке

2. **Задавание вопросов**
   - Введите вопрос в текстовое поле
   - Нажмите "Задать вопрос"
   - Получите ответ с источниками и уровнем уверенности

### Через API / Via API

#### 1. Health Check / Проверка здоровья

**GET** `/health`

```bash
curl http://localhost:8000/health
```

Response:
```json
{
  "status": "ok"
}
```

#### 2. Upload PDF / Загрузка PDF

**POST** `/upload`

Загружает PDF файл и создаёт векторные представления.

```bash
curl -X POST -F "file=@document.pdf" http://localhost:8000/upload
```

Response:
```json
{
  "status": "success",
  "filename": "document.pdf",
  "chunks_count": 42
}
```

#### 3. Ask Question / Задать вопрос

**POST** `/ask`

Задаёт вопрос к загруженному документу.

```bash
curl -X POST \
  -H "Content-Type: application/json" \
  -d '{"question": "Что описывается в документе?"}' \
  http://localhost:8000/ask
```

Response:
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

## Configuration / Конфигурация

### Environment Variables / Переменные окружения

| Variable | Description | Default |
|----------|-------------|---------|
| `OPENAI_API_KEY` | OpenAI API ключ | Required |
| `DATABASE_URL` | URL базы данных | `sqlite:///rag.db` |
| `PDF_UPLOAD_DIR` | Директория для загрузок | `./uploads` |
| `FAISS_INDEX_DIR` | Директория для индекса FAISS | `./faiss_index` |
| `CHUNK_SIZE` | Размер чанка (символы) | `1000` |
| `CHUNK_OVERLAP` | Перекрытие чанков (символы) | `200` |
| `TOP_K` | Количество релевантных чанков | `4` |
| `EMBEDDING_MODEL` | Модель для embeddings | `text-embedding-3-small` |
| `CHAT_MODEL` | Модель для генерации ответов | `gpt-4o-mini` |

## Project Structure / Структура проекта

```
RAG_BOT/
├── app/
│   ├── __init__.py          # Package initialization
│   ├── main.py               # FastAPI application
│   ├── models.py             # Pydantic models
│   ├── rag.py                # RAG pipeline logic
│   ├── database.py           # Database operations
│   └── config.py             # Configuration
├── static/
│   └── index.html           # Web interface
├── uploads/                  # Uploaded PDFs
├── faiss_index/             # FAISS vector index
├── requirements.txt         # Python dependencies (Python 3.10-3.12)
├── client_example.py        # Example Python client
├── .env.example            # Environment variables template
├── docker-compose.yml       # Docker Compose configuration
├── Dockerfile              # Docker image definition
└── README.md              # This file
```

## Architecture / Архитектура

### RAG Pipeline Flow / Поток RAG пайплайна

```
PDF Upload
    ↓
Text Extraction (pdfplumber)
    ↓
Text Splitting (LangChain)
    ↓
Embeddings Creation (OpenAI)
    ↓
Vector Storage (FAISS)
    ↓
Query Processing
    ↓
Vector Search (FAISS)
    ↓
Context Retrieval
    ↓
Answer Generation (OpenAI Chat)
    ↓
Response + Sources
```

## Troubleshooting / Решение проблем

### Installation Issues / Проблемы с установкой

**Ошибка с numpy на Python 3.13+**

```bash
# Вместо requirements.txt используйте:
pip install langchain langchain-openai langchain-community langchain-text-splitters openai fastapi uvicorn sqlalchemy python-dotenv pydantic requests pdfplumber faiss-cpu python-multipart
```

**OpenAI API Region Error / Ошибка региона OpenAI**

```
Country, region, or territory not supported
```

Решение: Используйте VPN для доступа к OpenAI API.

### Application Errors / Ошибки приложения

**FAISS Index Not Found / Индекс FAISS не найден**

```bash
# Загрузите PDF файл для создания индекса
curl -X POST -F "file=@document.pdf" http://localhost:8000/upload
```

**OpenAI API Errors / Ошибки OpenAI API**

```bash
# Проверьте OPENAI_API_KEY в .env файле
# Убедитесь, что VPN включен (если используете)
```

## Docker Deployment / Docker деплой

### Запуск с Docker / Run with Docker

```bash
docker-compose up -d
```

После запуска откройте:
- Web Interface: http://localhost:8000/static/index.html
- Swagger UI: http://localhost:8000/docs
- Health Check: http://localhost:8000/health

### Перезапуск контейнеров / Restart containers

```bash
docker-compose restart
```

### Просмотр логов / View logs

```bash
# Все контейнеры
docker-compose logs -f

# Только API
docker-compose logs -f api

# Только PostgreSQL
docker-compose logs -f postgres
```

## Production Deployment / Продакшн деплой

### Security Recommendations / Рекомендации по безопасности

1. **Используйте HTTPS / Use HTTPS**
   - Добавьте Nginx или другой reverse proxy
   - Настройте SSL сертификат (Let's Encrypt)

2. **Скройте чувствительные данные / Hide sensitive data**
   ```bash
   # Не коммитьте .env файл / Don't commit .env file
   echo ".env" >> .gitignore
   ```

3. **Ограничьте CORS / Restrict CORS**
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

4. **Настройте логирование / Configure logging**
   - Отправляйте логи в централизованную систему (ELK, Loki, etc.)
   - Мониторируйте метрики приложения

5. **Используйте переменные окружения / Use environment variables**
   - Не храните секреты в коде
   - Используйте секреты в вашей платформе деплоя

## Development / Разработка

### Running Tests / Запуск тестов

```bash
# TODO: Добавить тесты
pytest
```

### Linting / Проверка кода

```bash
# TODO: Добавить линтеры
ruff check .
black .
```

## Future Enhancements / Планируемые улучшения

- [ ] Аутентификация и авторизация пользователей
- [ ] Множественная загрузка документов
- [ ] Экспорт ответов в PDF/Word
- [ ] Кэширование ответов (Redis)
- [ ] Поддержка других LLM провайдеров
- [ ] Webhooks для асинхронной обработки
- [ ] Rate limiting
- [ ] Аналитика использования

## License / Лицензия

MIT License

## Contributing / Участие

Contributions are welcome! Please feel free to submit a Pull Request.

Contributions приветствуются! Пожалуйста, создавайте Pull Request.

## Support / Поддержка

For issues and questions, please open an issue on GitHub.

Для вопросов и проблем, пожалуйста, откройте issue на GitHub.
