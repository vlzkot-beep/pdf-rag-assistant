FROM python:3.11-slim

WORKDIR /app

# Установка системных зависимостей / Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

# Копирование зависимостей / Copy dependencies
COPY requirements.txt .

# Установка Python зависимостей / Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Копирование кода приложения / Copy application code
COPY app/ ./app/

# Создание необходимых директорий / Create necessary directories
RUN mkdir -p uploads faiss_index

# Открываем порт / Expose port
EXPOSE 8000

# Команда запуска / Run command
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
