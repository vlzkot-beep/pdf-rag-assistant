"""FastAPI Application / FastAPI Приложение

Основное приложение для PDF RAG API.
Main application for PDF RAG API.
"""
import logging
from typing import List
from pathlib import Path
from datetime import datetime

from fastapi import FastAPI, UploadFile, File, HTTPException, status
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager

from app.config import settings, logger
from app.models import (
    DocumentUploadResponse,
    QuestionRequest,
    AnswerResponse,
    HealthResponse
)
from app.database import create_tables, save_chat
from app.rag import RAGPipeline


# Глобальный экземпляр RAG пайплайна / Global RAG pipeline instance
rag_pipeline: RAGPipeline = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Управление жизненным циклом приложения / Application lifespan management

    Инициализация при запуске и очистка при завершении.
    Initialization on startup and cleanup on shutdown.
    """
    global rag_pipeline
    
    logger.info("=" * 50)
    logger.info("Starting PDF RAG Application")
    logger.info("=" * 50)
    
    try:
        # Создание таблиц в базе данных / Create database tables
        logger.info("Creating database tables...")
        create_tables()
        logger.info("Database tables created successfully")
        
        # Инициализация RAG пайплайна / Initialize RAG pipeline
        logger.info("Initializing RAG pipeline...")
        rag_pipeline = RAGPipeline()
        logger.info("RAG pipeline initialized successfully")
        
        # Проверка существования загруженного индекса / Check for existing index
        index_path = Path(settings.FAISS_INDEX_DIR)
        if index_path.exists():
            logger.info("Found existing FAISS index")
        else:
            logger.warning("No FAISS index found - upload a PDF first")
        
        logger.info("=" * 50)
        logger.info("Application startup completed successfully")
        logger.info("=" * 50)
        
    except Exception as e:
        logger.error(f"Error during startup: {e}", exc_info=True)
        raise
    
    yield
    
    # Очистка при завершении / Cleanup on shutdown
    logger.info("Application shutdown")
    logger.info("=" * 50)


# Создание FastAPI приложения / Create FastAPI application
app = FastAPI(
    title="PDF RAG API",
    description="API для работы с PDF документами через RAG (Retrieval-Augmented Generation)",
    version="1.0.0",
    lifespan=lifespan
)


# Настройка CORS / CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Статические файлы / Static files
static_dir = Path(__file__).parent.parent / "static"
static_dir.mkdir(exist_ok=True)
app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")


# Endpoints


@app.get("/", response_model=dict)
async def root():
    """Корневой endpoint / Root endpoint

    Returns:
        dict: Приветственное сообщение / Welcome message
    
    Example:
        curl http://localhost:8000/
    """
    return {
        "message": "PDF RAG API is running",
        "version": "1.0.0",
        "endpoints": {
            "health": "/health",
            "upload": "/upload",
            "ask": "/ask"
        }
    }


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Проверка здоровья приложения / Health check endpoint

    Returns:
        HealthResponse: Статус здоровья / Health status
        
    Example:
        curl http://localhost:8000/health
    """
    logger.info("Health check requested")
    
    if rag_pipeline is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="RAG pipeline not initialized"
        )
    
    return HealthResponse(status="ok")


@app.post("/upload", response_model=DocumentUploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_pdf(file: UploadFile = File(...)):
    """Загрузка PDF файла / Upload PDF file endpoint

    Загружает PDF файл, создаёт embeddings и сохраняет в векторную базу данных.
    Uploads PDF file, creates embeddings, and saves to vector database.
    
    Args:
        file: PDF файл для загрузки / PDF file to upload
    
    Returns:
        DocumentUploadResponse: Результат загрузки / Upload result
        
    Raises:
        HTTPException: Если файл не является PDF или произошла ошибка
    
    Example:
        curl -X POST -F "file=@document.pdf" http://localhost:8000/upload
    """
    logger.info(f"Received file upload request: {file.filename}")
    
    if not file.filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No filename provided"
        )
    
    if not file.filename.lower().endswith('.pdf'):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only PDF files are allowed"
        )
    
    try:
        # Создание директории uploads / Create uploads directory
        upload_dir = Path(settings.PDF_UPLOAD_DIR)
        upload_dir.mkdir(parents=True, exist_ok=True)
        
        # Сохранение файла на диск / Save file to disk
        file_path = upload_dir / file.filename
        with open(file_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)
        
        file_size = len(content)
        logger.info(f"File saved: {file_path} ({file_size} bytes)")
        
        # Обработка PDF через RAG пайплайн / Process PDF through RAG pipeline
        logger.info("Processing PDF...")
        chunks_count = rag_pipeline.process_pdf(str(file_path))
        logger.info(f"PDF processed: {chunks_count} chunks created")
        
        return DocumentUploadResponse(
            status="success",
            filename=file.filename,
            chunks_count=chunks_count
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing PDF: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error processing PDF: {str(e)}"
        )


@app.post("/ask", response_model=AnswerResponse)
async def ask_question(request: QuestionRequest):
    """Задать вопрос к документу / Ask question about document endpoint

    Использует RAG для поиска релевантных чанков и генерации ответа.
    Uses RAG to find relevant chunks and generate answer.
    
    Args:
        request: Запрос с вопросом / Request with question
    
    Returns:
        AnswerResponse: Сгенерированный ответ / Generated answer
        
    Raises:
        HTTPException: Если RAG пайплайн не инициализирован или произошла ошибка
    
    Example:
        curl -X POST -H "Content-Type: application/json" \
             -d '{"question": "Что описывается в документе?"}' \
             http://localhost:8000/ask
    """
    logger.info(f"Received question: {request.question}")
    
    if not request.question.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Question cannot be empty"
        )
    
    if rag_pipeline is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="RAG pipeline not initialized"
        )
    
    try:
        # Получение ответа через RAG пайплайн / Get answer through RAG pipeline
        logger.info("Retrieving and generating answer...")
        answer, sources, confidence = rag_pipeline.retrieve_and_generate(
            question=request.question,
            k=settings.TOP_K
        )
        logger.info(f"Answer generated (confidence: {confidence:.2f})")
        
        # Сохранение в базу данных / Save to database
        try:
            chat_id = save_chat(request.question, answer, sources)
            logger.info(f"Chat saved with ID: {chat_id}")
        except Exception as e:
            logger.warning(f"Failed to save chat to database: {e}")
        
        # Обрезка источников для ответа / Truncate sources for response
        truncated_sources = [s[:500] + "..." if len(s) > 500 else s for s in sources]
        
        return AnswerResponse(
            answer=answer,
            sources=truncated_sources,
            confidence=confidence
        )
        
    except ValueError as e:
        logger.error(f"RAG pipeline error: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Error generating answer: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error generating answer: {str(e)}"
        )


@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    """Обработчик HTTP исключений / HTTP exception handler"""
    logger.warning(f"HTTP Exception: {exc.status_code} - {exc.detail}")
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": exc.detail}
    )


@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    """Обработчик общих исключений / General exception handler"""
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"error": "Internal server error"}
    )


# Примеры использования / Usage Examples
if __name__ == "__main__":
    """Запуск приложения локально / Run application locally"""
    
    import uvicorn
    
    logger.info("Starting development server...")
    
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
