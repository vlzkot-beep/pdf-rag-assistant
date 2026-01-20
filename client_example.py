"""Client Example / Пример клиента

Пример использования PDF RAG API.
Example of using PDF RAG API.
"""
import requests
import json
from typing import Dict, Any


class PDFRAGClient:
    """Клиент для PDF RAG API / Client for PDF RAG API"""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        """Инициализация клиента / Initialize client"""
        self.base_url = base_url
    
    def health_check(self) -> bool:
        """Проверка здоровья API / API health check"""
        try:
            response = requests.get(f"{self.base_url}/health")
            data = response.json()
            print(f"Health Status: {data.get('status')}")
            return response.status_code == 200
        except Exception as e:
            print(f"Health check failed: {e}")
            return False
    
    def upload_pdf(self, file_path: str) -> Dict[str, Any]:
        """Загрузка PDF файла / Upload PDF file"""
        try:
            with open(file_path, 'rb') as f:
                files = {'file': f}
                response = requests.post(f"{self.base_url}/upload", files=files)
            
            if response.status_code == 201:
                data = response.json()
                print(f"\n✅ PDF Uploaded successfully!")
                print(f"Filename: {data['filename']}")
                print(f"Chunks created: {data['chunks_count']}")
                return data
            else:
                print(f"\n❌ Upload failed: {response.text}")
                return {}
                
        except Exception as e:
            print(f"\n❌ Error uploading PDF: {e}")
            return {}
    
    def ask_question(self, question: str, doc_filename: str = None) -> Dict[str, Any]:
        """Задать вопрос / Ask question"""
        try:
            payload = {
                "question": question
            }
            if doc_filename:
                payload["doc_filename"] = doc_filename
            
            response = requests.post(
                f"{self.base_url}/ask",
                json=payload,
                headers={"Content-Type": "application/json"}
            )
            
            if response.status_code == 200:
                data = response.json()
                print(f"\n✅ Question answered!")
                print(f"Question: {question}")
                print(f"\nAnswer: {data['answer']}")
                print(f"\nConfidence: {data['confidence']:.2%}")
                print(f"\nSources ({len(data['sources'])}):")
                for i, source in enumerate(data['sources'], 1):
                    print(f"\n{i}. {source[:150]}...")
                return data
            else:
                print(f"\n❌ Question failed: {response.text}")
                return {}
                
        except Exception as e:
            print(f"\n❌ Error asking question: {e}")
            return {}


def main():
    """Главная функция / Main function"""
    
    client = PDFRAGClient(base_url="http://localhost:8000")
    
    print("=" * 60)
    print("PDF RAG API Client / Клиент PDF RAG API")
    print("=" * 60)
    
    # 1. Проверка здоровья / Health check
    print("\n1. Checking API health...")
    if not client.health_check():
        print("❌ API is not available. Please start the server.")
        return
    
    # 2. Загрузка PDF / Upload PDF
    print("\n2. Uploading PDF document...")
    pdf_path = input("Enter path to PDF file (or press Enter to skip): ").strip()
    
    if pdf_path:
        upload_result = client.upload_pdf(pdf_path)
        if not upload_result:
            print("❌ Failed to upload PDF. Continuing anyway...")
    else:
        print("Skipping PDF upload...")
    
    # 3. Задать вопросы / Ask questions
    print("\n3. Asking questions...")
    while True:
        question = input("\nEnter your question (or 'quit' to exit): ").strip()
        
        if question.lower() in ['quit', 'exit', 'q']:
            print("\n👋 Goodbye!")
            break
        
        if not question:
            continue
        
        client.ask_question(question)


if __name__ == "__main__":
    main()
