"""Pydantic Models Module / Модуль Pydantic моделей

Определение Pydantic моделей для валидации запросов и ответов API.
Defines Pydantic models for API request and response validation.
"""
from typing import List, Optional
from datetime import datetime
from pydantic import BaseModel, Field


class DocumentUploadResponse(BaseModel):
    """Модель ответа при загрузке документа / Response model for document upload

    Возвращает статус загрузки, имя файла и количество созданных чанков.
    Returns upload status, filename, and number of chunks created.
    """
    status: str = Field(..., description="Статус операции / Operation status")
    filename: str = Field(..., description="Имя загруженного файла / Uploaded filename")
    chunks_count: int = Field(..., ge=0, description="Количество созданных чанков / Number of chunks created")
    
    class Config:
        json_schema_extra = {
            "example": {
                "status": "success",
                "filename": "document.pdf",
                "chunks_count": 42
            }
        }


class QuestionRequest(BaseModel):
    """Модель запроса с вопросом / Question request model

    Принимает вопрос пользователя и имя файла документа для поиска.
    Accepts user question and document filename for retrieval.
    """
    question: str = Field(..., min_length=1, description="Вопрос пользователя / User question")
    doc_filename: Optional[str] = Field(None, description="Имя файла документа (опционально) / Document filename (optional)")
    
    class Config:
        json_schema_extra = {
            "example": {
                "question": "Какова основная цель документа?",
                "doc_filename": "document.pdf"
            }
        }


class AnswerResponse(BaseModel):
    """Модель ответа на вопрос / Answer response model

    Возвращает сгенерированный ответ, источники и уверенность.
    Returns generated answer, sources, and confidence score.
    """
    answer: str = Field(..., description="Сгенерированный ответ / Generated answer")
    sources: List[str] = Field(..., description="Список источников (текст чанков) / List of sources (chunk text)")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Уверенность в ответе / Confidence score")
    
    class Config:
        json_schema_extra = {
            "example": {
                "answer": "Основная цель документа заключается в...",
                "sources": ["Chunk 1: Основная цель...", "Chunk 2: Дополнительная информация..."],
                "confidence": 0.85
            }
        }


class ChatHistory(BaseModel):
    """Модель истории чата / Chat history model

    Представляет запись в истории чата с вопросом, ответом и источниками.
    Represents a chat history entry with question, answer, and sources.
    """
    id: int = Field(..., description="ID записи / Record ID")
    question: str = Field(..., description="Вопрос / Question")
    answer: str = Field(..., description="Ответ / Answer")
    sources: List[str] = Field(..., description="Источники / Sources")
    created_at: datetime = Field(..., description="Дата и время создания / Creation timestamp")
    
    class Config:
        json_schema_extra = {
            "example": {
                "id": 1,
                "question": "Что такое RAG?",
                "answer": "RAG - это...",
                "sources": ["Chunk text 1", "Chunk text 2"],
                "created_at": "2024-01-20T12:00:00"
            }
        }


class HealthResponse(BaseModel):
    """Модель ответа проверки здоровья / Health check response model

    Возвращает статус здоровья приложения.
    Returns application health status.
    """
    status: str = Field(..., description="Статус приложения / Application status")
    
    class Config:
        json_schema_extra = {
            "example": {
                "status": "ok"
            }
        }


class ErrorResponse(BaseModel):
    """Модель ответа с ошибкой / Error response model

    Возвращает информацию об ошибке.
    Returns error information.
    """
    error: str = Field(..., description="Сообщение об ошибке / Error message")
    detail: Optional[str] = Field(None, description="Детали ошибки / Error details")
    
    class Config:
        json_schema_extra = {
            "example": {
                "error": "Bad Request",
                "detail": "Invalid file format"
            }
        }


# Примеры использования / Usage Examples
if __name__ == "__main__":
    """Примеры использования Pydantic моделей / Examples of using Pydantic models"""
    
    # Пример создания DocumentUploadResponse
    upload_response = DocumentUploadResponse(
        status="success",
        filename="example.pdf",
        chunks_count=100
    )
    print(f"Upload Response: {upload_response.model_dump_json(indent=2)}")
    
    # Пример создания QuestionRequest
    question_request = QuestionRequest(
        question="Как работает эта система?",
        doc_filename="document.pdf"
    )
    print(f"Question Request: {question_request.model_dump_json(indent=2)}")
    
    # Пример создания AnswerResponse
    answer_response = AnswerResponse(
        answer="Система работает следующим образом...",
        sources=["Source 1", "Source 2"],
        confidence=0.92
    )
    print(f"Answer Response: {answer_response.model_dump_json(indent=2)}")
    
    # Валидация данных / Data validation
    try:
        invalid_request = QuestionRequest(question="", doc_filename=None)  # Вызовет ошибку валидации
    except Exception as e:
        print(f"Validation Error: {e}")
