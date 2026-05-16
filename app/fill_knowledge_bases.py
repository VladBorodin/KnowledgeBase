import os
import time
import requests
from dotenv import load_dotload
from sqlalchemy.orm import Session
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Импортируем модель из вашего проекта. 
# Убедитесь, что путь импорта соответствует вашей структуре папок.
from app.db.session import Base
from app.models.knowledge_base import KnowledgeBase  # Предположим, модель в этом файле

# --- КОНФИГУРАЦИЯ ---
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", '')
# DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./test.db") # База по умолчанию для теста
TITLES_FILE = "titles.txt"
MODEL_NAME = "minimax/minimax-m2.5:free" # Или другая модель, например meta-llama/llama-3-8b-instruct

# Настройка БД
engine = create_engine(settings.DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_ai_response(title: str) -> str | None:
    """Отправляет запрос к OpenRouter и возвращает текст ответа."""
    if not OPENROUTER_API_KEY:
        print("Ошибка: Не найден OPENROUTER_API_KEY в .env файле.")
        return None

    url = "https://openrouter.ai/api/v1/chat/completions"
    
    prompt = (
        f"Напиши подробную и информативную статью для базы знаний на тему: '{title}'. "
        f"Статья должна быть структурированной, полезной и готовой к публикации."
    )

    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": "http://localhost",  # Рекомендуется OpenRouter
        "X-Title": "Knowledge Base Filler"   # Название вашего приложения
    }

    data = {
        "model": MODEL_NAME,
        "messages": [
            {"role": "user", "content": prompt}
        ]
    }

    try:
        response = requests.post(url, headers=headers, json=data, timeout=60)
        response.raise_for_status()
        
        result = response.json()
        content = result['choices'][0]['message']['content']
        return content
        
    except requests.exceptions.RequestException as e:
        print(f"Ошибка API при запросе '{title}': {e}")
        if response:
            print(f"Детали ответа: {response.text}")
        return None
    except (KeyError, IndexError):
        print(f"Неожиданный формат ответа API для '{title}': {response.text}")
        return None

def main():
    # Проверяем наличие файла
    if not os.path.exists(TITLES_FILE):
        print(f"Файл {TITLES_FILE} не найден.")
        return

    # Читаем заголовки
    with open(TITLES_FILE, "r", encoding="utf-8") as f:
        titles = [line.strip() for line in f if line.strip()]

    print(f"Найдено {len(titles)} заголовков для обработки.")

    db: Session = SessionLocal()
    try:
        for i, title in enumerate(titles):
            print(f"[{i+1}/{len(titles)}] Обработка: '{title}'...")

            # 1. Получаем контент от ИИ
            content = get_ai_response(title)

            if content:
                # 2. Создаем объект модели
                # created_at заполнится автоматически благодаря default=now_epoch в модели
                new_item = KnowledgeBase(
                    title=title,
                    content=content,
                    is_manual=False,  # Указываем, что сгенерировано ИИ
                    # category_id=1,  # Раскомментируйте и укажите нужный ID категории, если нужно
                )

                # 3. Сохраняем в БД
                db.add(new_item)
                db.commit()
                print(f"    -> Успешно сохранено.")
            else:
                print(f"    -> Пропущено из-за ошибки генерации.")

            # Небольшая пауза, чтобы не спамить API (rate limiting)
            time.sleep(1)

    except Exception as e:
        print(f"Критическая ошибка: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    main()