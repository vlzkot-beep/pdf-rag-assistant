"""RAG Pipeline Module / Модуль RAG пайплайна

Реализация RAG (Retrieval-Augmented Generation) с использованием LangChain, OpenAI и FAISS.
Implements RAG (Retrieval-Augmented Generation) using LangChain, OpenAI and FAISS.
"""
import os
from typing import List, Tuple, Optional
from pathlib import Path
import logging
import pickle

import pdfplumber
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain_community.vectorstores import FAISS
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.documents import Document
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser

from app.config import settings

logger = logging.getLogger(__name__)


class RAGPipeline:
    """Класс RAG пайплайна / RAG pipeline class

    Управляет загрузкой PDF, созданием embeddings, векторным поиском и генерацией ответов.
    Manages PDF loading, embeddings creation, vector search, and answer generation.
    """
    
    def __init__(self):
        """Инициализация RAG пайплайна / Initialize RAG pipeline

        Инициализирует модели OpenAI для embeddings и чата.
        Initializes OpenAI models for embeddings and chat.
        
        Raises:
            ValueError: Если OPENAI_API_KEY не задан
        """
        if not settings.OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY is required")
        
        # Инициализация embeddings / Initialize embeddings
        self.embeddings = OpenAIEmbeddings(
            model=settings.EMBEDDING_MODEL,
            api_key=settings.OPENAI_API_KEY
        )
        logger.info(f"Embeddings model initialized: {settings.EMBEDDING_MODEL}")

        # Инициализация чат-модели / Initialize chat model
        self.chat_model = ChatOpenAI(
            model=settings.CHAT_MODEL,
            temperature=0.7,
            api_key=settings.OPENAI_API_KEY
        )
        logger.info(f"Chat model initialized: {settings.CHAT_MODEL}")
        
        # Инициализация сплиттера текста / Initialize text splitter
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=settings.CHUNK_SIZE,
            chunk_overlap=settings.CHUNK_OVERLAP,
            separators=["\n\n", "\n", ". ", " ", ""]
        )
        logger.info(f"Text splitter initialized: chunk_size={settings.CHUNK_SIZE}, overlap={settings.CHUNK_OVERLAP}")
        
        # Векторная база данных / Vector database
        self.vectorstore: Optional[FAISS] = None
        
        # Попытка загрузить существующий индекс / Try to load existing index
        self._load_existing_index()
        
        # Prompt шаблон / Prompt template
        self.prompt = ChatPromptTemplate.from_template(
            """Используй следующие фрагменты контекста, чтобы ответить на вопрос. 
            Если не знаешь ответа, просто скажи, что не знаешь, не пытайся придумать ответ.
            
            Контекст:
            {context}
            
            Вопрос: {question}
            
            Ответ:"""
        )
    
    def load_pdf(self, file_path: str) -> str:
        """Загрузка и парсинг PDF файла / Load and parse PDF file

        Args:
            file_path: Путь к PDF файлу / Path to PDF file
        
        Returns:
            str: Извлечённый текст из PDF / Extracted text from PDF
        
        Raises:
            FileNotFoundError: Если файл не существует
            ValueError: Если файл не является PDF
        
        Example:
            pipeline = RAGPipeline()
            text = pipeline.load_pdf("document.pdf")
        """
        file_path = Path(file_path)
        
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        if file_path.suffix.lower() != '.pdf':
            raise ValueError("Only PDF files are supported")
        
        text_content = []
        
        try:
            with pdfplumber.open(file_path) as pdf:
                total_pages = len(pdf.pages)
                logger.info(f"Loading PDF: {file_path.name} ({total_pages} pages)")
                
                for page_num, page in enumerate(pdf.pages, 1):
                    text = page.extract_text()
                    if text:
                        text_content.append(text)
                    logger.debug(f"Processed page {page_num}/{total_pages}")
        
        except Exception as e:
            logger.error(f"Error loading PDF: {e}")
            raise
        
        full_text = "\n\n".join(text_content)
        logger.info(f"Extracted {len(full_text)} characters from PDF")
        
        return full_text
    
    def split_into_chunks(self, documents: str) -> List[str]:
        """Разделение текста на чанки / Split text into chunks

        Args:
            documents: Текст документа / Document text
        
        Returns:
            List[str]: Список чанков / List of chunks
            
        Example:
            chunks = pipeline.split_into_chunks("long text...")
            print(f"Created {len(chunks)} chunks")
        """
        chunks = self.text_splitter.split_text(documents)
        logger.info(f"Split text into {len(chunks)} chunks")
        return chunks
    
    def create_embeddings(self, chunks: List[str]) -> FAISS:
        """Создание векторных представлений / Create vector embeddings

        Args:
            chunks: Список текстовых чанков / List of text chunks
        
        Returns:
            FAISS: Векторная база данных FAISS / FAISS vector database
        
        Example:
            chunks = ["chunk1", "chunk2", "chunk3"]
            vectorstore = pipeline.create_embeddings(chunks)
        """
        try:
            # Создание Document объектов / Create Document objects
            documents = [Document(page_content=chunk) for chunk in chunks]
            
            # Создание векторной базы данных / Create vector database
            self.vectorstore = FAISS.from_documents(
                documents=documents,
                embedding=self.embeddings
            )
            
            logger.info(f"Created embeddings for {len(chunks)} chunks")
            
            # Сохранение индекса на диск / Save index to disk
            self._save_index()
            
            return self.vectorstore
            
        except Exception as e:
            logger.error(f"Error creating embeddings: {e}")
            raise
    
    def _save_index(self) -> None:
        """Сохранение индекса FAISS на диск / Save FAISS index to disk"""
        try:
            index_path = Path(settings.FAISS_INDEX_DIR)
            self.vectorstore.save_local(str(index_path))
            logger.info(f"Index saved to: {index_path}")
        except Exception as e:
            logger.error(f"Error saving index: {e}")
    
    def _load_existing_index(self) -> None:
        """Загрузка существующего индекса FAISS / Load existing FAISS index"""
        try:
            index_path = Path(settings.FAISS_INDEX_DIR)
            if index_path.exists():
                self.vectorstore = FAISS.load_local(
                    str(index_path),
                    embeddings=self.embeddings,
                    allow_dangerous_deserialization=True
                )
                logger.info(f"Loaded existing index from: {index_path}")
        except Exception as e:
            logger.warning(f"No existing index found or error loading: {e}")
    
    def retrieve_and_generate(self, question: str, k: int = 4) -> Tuple[str, List[str], float]:
        """Поиск релевантных чанков и генерация ответа / Retrieve relevant chunks and generate answer

        Args:
            question: Вопрос пользователя / User question
            k: Количество релевантных чанков / Number of relevant chunks to retrieve
        
        Returns:
            Tuple[str, List[str], float]: (ответ, источники, уверенность)
                                             (answer, sources, confidence)
        
        Raises:
            ValueError: Если векторная база данных не инициализирована
        
        Example:
            answer, sources, confidence = pipeline.retrieve_and_generate("Что такое RAG?")
            print(f"Answer: {answer}")
            print(f"Confidence: {confidence}")
        """
        if self.vectorstore is None:
            raise ValueError("Vector database not initialized. Upload a PDF first.")
        
        try:
            # Поиск релевантных документов / Search for relevant documents
            retriever = self.vectorstore.as_retriever(
                search_kwargs={"k": k}
            )
            
            retrieved_docs = retriever.invoke(question)
            logger.info(f"Retrieved {len(retrieved_docs)} documents for question")
            
            # Формирование контекста / Build context
            context = "\n\n".join([doc.page_content for doc in retrieved_docs])
            sources = [doc.page_content for doc in retrieved_docs]
            
            # Генерация ответа / Generate answer
            chain = (
                {"context": retriever, "question": RunnablePassthrough()}
                | self.prompt
                | self.chat_model
                | StrOutputParser()
            )
            
            answer = chain.invoke(question)
            
            # Оценка уверенности (упрощённая) / Confidence estimation (simplified)
            confidence = min(1.0, len(answer) / 100 + 0.5)
            confidence = max(0.0, min(1.0, confidence))
            
            logger.info(f"Generated answer (confidence: {confidence:.2f})")
            
            return answer, sources, confidence
            
        except Exception as e:
            logger.error(f"Error in retrieve and generate: {e}")
            raise
    
    def get_sources(self, question: str, k: int = 4) -> List[str]:
        """Получение источников для вопроса / Get sources for question

        Args:
            question: Вопрос пользователя / User question
            k: Количество релевантных чанков / Number of relevant chunks to retrieve
        
        Returns:
            List[str]: Список исходных текстов чанков / List of source chunk texts
        
        Example:
            sources = pipeline.get_sources("Что такое RAG?")
            for i, source in enumerate(sources):
                print(f"Source {i+1}: {source[:100]}...")
        """
        if self.vectorstore is None:
            raise ValueError("Vector database not initialized. Upload a PDF first.")
        
        try:
            retriever = self.vectorstore.as_retriever(
                search_kwargs={"k": k}
            )
            
            retrieved_docs = retriever.invoke(question)
            sources = [doc.page_content for doc in retrieved_docs]
            
            logger.info(f"Retrieved {len(sources)} sources")
            return sources
            
        except Exception as e:
            logger.error(f"Error retrieving sources: {e}")
            raise
    
    def process_pdf(self, file_path: str) -> int:
        """Полная обработка PDF файла / Complete PDF file processing

        Загружает PDF, разбивает на чанки и создаёт embeddings.
        Loads PDF, splits into chunks, and creates embeddings.
        
        Args:
            file_path: Путь к PDF файлу / Path to PDF file
        
        Returns:
            int: Количество созданных чанков / Number of chunks created
        
        Example:
            pipeline = RAGPipeline()
            chunks_count = pipeline.process_pdf("document.pdf")
            print(f"Processed {chunks_count} chunks")
        """
        # Загрузка PDF / Load PDF
        text = self.load_pdf(file_path)
        
        # Разделение на чанки / Split into chunks
        chunks = self.split_into_chunks(text)
        
        # Создание embeddings / Create embeddings
        self.create_embeddings(chunks)
        
        return len(chunks)


# Примеры использования / Usage Examples
if __name__ == "__main__":
    """Примеры использования RAG пайплайна / Examples of using the RAG pipeline"""
    
    # Инициализация / Initialization
    pipeline = RAGPipeline()
    
    # Полная обработка PDF / Complete PDF processing
    chunks_count = pipeline.process_pdf("example.pdf")
    print(f"Processed {chunks_count} chunks from PDF")
    
    # Получение ответа / Get answer
    question = "Что описывается в этом документе?"
    answer, sources, confidence = pipeline.retrieve_and_generate(question, k=4)
    
    print(f"\nQuestion: {question}")
    print(f"Answer: {answer}")
    print(f"Confidence: {confidence:.2f}")
    print(f"\nSources ({len(sources)}):")
    for i, source in enumerate(sources, 1):
        print(f"\n--- Source {i} ---")
        print(source[:200] + "...")
    
    # Только источники / Sources only
    print("\n\nRetrieving sources only:")
    sources_only = pipeline.get_sources(question, k=2)
    for i, source in enumerate(sources_only, 1):
        print(f"\nSource {i}: {source[:150]}...")
