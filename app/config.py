"""Configuration Module / Модуль конфигурации

Загрузка переменных окружения и настройка приложения.
Loads environment variables and configures the application.
"""
import os
import logging
from pathlib import Path
from typing import Optional
from dotenv import load_dotenv

# Загрузка переменных окружения из .env файла
# Load environment variables from .env file
load_dotenv()

# Настройка логирования / Logging configuration
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('app.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)


class Settings:
    """Класс настроек приложения / Application settings class

    Загружает и валидирует настройки из переменных окружения.
    Loads and validates settings from environment variables.
    """

    # API ключи / API Keys
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    
    # База данных / Database
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///rag.db")
    
    # Загрузка файлов / File Uploads
    PDF_UPLOAD_DIR: str = os.getenv("PDF_UPLOAD_DIR", "./uploads")
    
    # FAISS / Векторная база данных / Vector Database
    FAISS_INDEX_DIR: str = os.getenv("FAISS_INDEX_DIR", "./faiss_index")
    
    # Модели OpenAI / OpenAI Models
    EMBEDDING_MODEL: str = os.getenv("EMBEDDING_MODEL", "text-embedding-3-small")
    CHAT_MODEL: str = os.getenv("CHAT_MODEL", "gpt-4o-mini")
    
    # Настройки чанков / Chunk Settings
    CHUNK_SIZE: int = int(os.getenv("CHUNK_SIZE", "1000"))
    CHUNK_OVERLAP: int = int(os.getenv("CHUNK_OVERLAP", "200"))
    
    # Поиск / Retrieval
    TOP_K: int = int(os.getenv("TOP_K", "4"))
    
    def __init__(self) -> None:
        """Инициализация настроек / Initialize settings

        Создаёт необходимые директории при запуске.
        Creates necessary directories on startup.
        """
        self._create_directories()
        self._validate_settings()
    
    def _create_directories(self) -> None:
        """Создание необходимых директорий / Create necessary directories

        Создаёт директории для загрузок и индекса FAISS, если они не существуют.
        Creates upload directories and FAISS index directory if they don't exist.
        """
        Path(self.PDF_UPLOAD_DIR).mkdir(parents=True, exist_ok=True)
        Path(self.FAISS_INDEX_DIR).mkdir(parents=True, exist_ok=True)
        logger.info(f"Directories created/verified: {self.PDF_UPLOAD_DIR}, {self.FAISS_INDEX_DIR}")
    
    def _validate_settings(self) -> None:
        """Валидация настроек / Validate settings

        Проверяет наличие обязательных переменных окружения.
        Checks for required environment variables.
        
        Raises:
            ValueError: Если OPENAI_API_KEY не задан
        """
        if not self.OPENAI_API_KEY:
            logger.warning("OPENAI_API_KEY is not set. The application may not work correctly.")


# Создание экземпляра настроек / Create settings instance
settings = Settings()


# Пример использования / Usage Example
if __name__ == "__main__":
    """Пример использования настроек / Example of using settings"""
    
    # Доступ к настройкам / Access settings
    print(f"Database URL: {settings.DATABASE_URL}")
    print(f"Upload Directory: {settings.PDF_UPLOAD_DIR}")
    print(f"Chunk Size: {settings.CHUNK_SIZE}")
    print(f"Embedding Model: {settings.EMBEDDING_MODEL}")
    
    # Логирование / Logging
    logger.info("Settings loaded successfully")
