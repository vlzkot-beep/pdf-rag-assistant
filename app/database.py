"""Database Module / Модуль базы данных

SQLAlchemy ORM для работы с PostgreSQL хранилищем истории чата.
SQLAlchemy ORM for working with PostgreSQL chat history storage.
"""
from datetime import datetime
from typing import List
from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker
from sqlalchemy.exc import SQLAlchemyError
import logging

from app.config import settings

logger = logging.getLogger(__name__)


class Base(DeclarativeBase):
    """Базовый класс для ORM моделей / Base class for ORM models"""
    pass


class ChatHistory(Base):
    """Модель истории чата / Chat history model

    ORM модель для хранения истории вопросов и ответов.
    ORM model for storing question and answer history.
    """
    __tablename__ = "chat_history"
    
    id: int = Column(Integer, primary_key=True, autoincrement=True, index=True)
    question: str = Column(String, nullable=False, comment="Вопрос пользователя / User question")
    answer: str = Column(Text, nullable=False, comment="Сгенерированный ответ / Generated answer")
    sources: str = Column(Text, nullable=True, comment="Источники в формате JSON / Sources in JSON format")
    created_at: datetime = Column(DateTime, default=datetime.utcnow, comment="Дата создания / Creation date")


class DatabaseManager:
    """Менеджер базы данных / Database manager

    Управляет подключением к базе данных и операциями CRUD.
    Manages database connection and CRUD operations.
    """
    
    def __init__(self, database_url: str):
        """Инициализация менеджера базы данных / Initialize database manager

        Args:
            database_url: URL подключения к базе данных / Database connection URL
        
        Example:
            db_manager = DatabaseManager("postgresql://user:pass@localhost/db")
        """
        self.database_url = database_url
        self.engine = None
        self.SessionLocal = None
        
        try:
            self.engine = create_engine(self.database_url, echo=False)
            self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
            logger.info(f"Database engine created: {database_url}")
        except Exception as e:
            logger.error(f"Failed to create database engine: {e}")
            raise
    
    def create_tables(self) -> None:
        """Создание таблиц в базе данных / Create tables in database

        Создаёт все таблицы, определённые в моделях Base.
        Creates all tables defined in Base models.
        
        Example:
            db_manager = DatabaseManager(settings.DATABASE_URL)
            db_manager.create_tables()
        """
        try:
            Base.metadata.create_all(bind=self.engine)
            logger.info("Database tables created successfully")
        except SQLAlchemyError as e:
            logger.error(f"Failed to create tables: {e}")
            raise
    
    def get_session(self) -> Session:
        """Получение сессии базы данных / Get database session

        Returns:
            Session: Сессия SQLAlchemy / SQLAlchemy session
            
        Example:
            with db_manager.get_session() as session:
                # операции с базой данных / database operations
                pass
        """
        return self.SessionLocal()
    
    def save_chat(self, question: str, answer: str, sources: List[str]) -> int:
        """Сохранение записи чата в базу данных / Save chat record to database

        Args:
            question: Вопрос пользователя / User question
            answer: Сгенерированный ответ / Generated answer
            sources: Список источников / List of sources
        
        Returns:
            int: ID созданной записи / ID of created record
            
        Example:
            chat_id = db_manager.save_chat(
                question="Что такое RAG?",
                answer="RAG - это...",
                sources=["Chunk 1", "Chunk 2"]
            )
            print(f"Chat saved with ID: {chat_id}")
        """
        session = self.get_session()
        try:
            # Преобразуем список источников в строку JSON / Convert sources list to JSON string
            import json
            sources_json = json.dumps(sources, ensure_ascii=False)
            
            chat_record = ChatHistory(
                question=question,
                answer=answer,
                sources=sources_json
            )
            
            session.add(chat_record)
            session.commit()
            session.refresh(chat_record)
            
            logger.info(f"Chat record saved with ID: {chat_record.id}")
            return chat_record.id
            
        except SQLAlchemyError as e:
            session.rollback()
            logger.error(f"Failed to save chat record: {e}")
            raise
        finally:
            session.close()
    
    def get_chat_history(self, limit: int = 10) -> List[ChatHistory]:
        """Получение истории чата / Get chat history

        Args:
            limit: Максимальное количество записей / Maximum number of records
        
        Returns:
            List[ChatHistory]: Список записей истории чата / List of chat history records
            
        Example:
            history = db_manager.get_chat_history(limit=5)
            for record in history:
                print(f"{record.question}: {record.answer}")
        """
        session = self.get_session()
        try:
            records = session.query(ChatHistory).order_by(
                ChatHistory.created_at.desc()
            ).limit(limit).all()
            
            logger.info(f"Retrieved {len(records)} chat records")
            return records
            
        except SQLAlchemyError as e:
            logger.error(f"Failed to retrieve chat history: {e}")
            raise
        finally:
            session.close()
    
    def delete_chat_record(self, record_id: int) -> bool:
        """Удаление записи чата по ID / Delete chat record by ID

        Args:
            record_id: ID записи для удаления / ID of record to delete
        
        Returns:
            bool: True если удаление успешно / True if deletion successful
            
        Example:
            success = db_manager.delete_chat_record(1)
            print(f"Deletion {'succeeded' if success else 'failed'}")
        """
        session = self.get_session()
        try:
            record = session.query(ChatHistory).filter(ChatHistory.id == record_id).first()
            
            if record:
                session.delete(record)
                session.commit()
                logger.info(f"Chat record {record_id} deleted successfully")
                return True
            else:
                logger.warning(f"Chat record {record_id} not found")
                return False
                
        except SQLAlchemyError as e:
            session.rollback()
            logger.error(f"Failed to delete chat record: {e}")
            raise
        finally:
            session.close()


# Глобальный экземпляр менеджера базы данных / Global database manager instance
db_manager = DatabaseManager(settings.DATABASE_URL)


def create_tables() -> None:
    """Функция для создания таблиц / Function to create tables

    Обёртка над методом create_tables менеджера базы данных.
    Wrapper around database manager's create_tables method.
    
    Example:
        from app.database import create_tables
        create_tables()
    """
    db_manager.create_tables()


def save_chat(question: str, answer: str, sources: List[str]) -> int:
    """Функция для сохранения чата / Function to save chat

    Обёртка над методом save_chat менеджера базы данных.
    Wrapper around database manager's save_chat method.
    
    Args:
        question: Вопрос пользователя / User question
        answer: Сгенерированный ответ / Generated answer
        sources: Список источников / List of sources
    
    Returns:
        int: ID созданной записи / ID of created record
        
    Example:
        from app.database import save_chat
        chat_id = save_chat("Вопрос", "Ответ", ["Источник"])
    """
    return db_manager.save_chat(question, answer, sources)


# Примеры использования / Usage Examples
if __name__ == "__main__":
    """Примеры использования базы данных / Examples of using the database"""
    
    # Инициализация / Initialization
    db_manager = DatabaseManager(settings.DATABASE_URL)
    
    # Создание таблиц / Create tables
    db_manager.create_tables()
    
    # Сохранение записи чата / Save chat record
    chat_id = db_manager.save_chat(
        question="Как работает RAG?",
        answer="RAG объединяет поиск информации и генерацию ответов...",
        sources=["RAG Retrieval", "RAG Generation"]
    )
    print(f"Chat saved with ID: {chat_id}")
    
    # Получение истории / Get history
    history = db_manager.get_chat_history(limit=5)
    for record in history:
        print(f"\nID: {record.id}")
        print(f"Question: {record.question}")
        print(f"Answer: {record.answer[:50]}...")
        print(f"Created: {record.created_at}")
