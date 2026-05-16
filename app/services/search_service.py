from sqlalchemy.orm import Session
from typing import List
from sqlalchemy import func, select
from app.schemas.search import SearchResponse
from app.models.knowledge_base import KnowledgeBase
import datetime
import requests
import json

class SearchService:

    @staticmethod
    def search(db: Session, search_str: str):
        # Логика выбора данных
        stmt = select(KnowledgeBase).where(
            func.to_tsvector('russian', KnowledgeBase.title).op('@@')(
                func.plainto_tsquery('russian', search_str)
            )
        )
        results = db.execute(stmt).scalars().all()
        return results
    
    @staticmethod
    def get_system_prompt(db: Session, USER_QUESTION: str, data_context: List):
        COMPANY_NAME = 'Хелперсофт'
        TODAY_DATE = datetime.date.today()
        
        # Данные сотрудника, кто делает запрос (авторизация)
        EMPLOYEE_NAME = 'Михаил'
        DEPARTMENT = 'ИТ'
        POSITION = 'Руководитель'

        # 
        FALLBACK_CONTACT = '8 (846) 333-22-11'
        FALLBACK_DEPARTMENT = 'Отдел по работе информационной системы'
        
        # Контекст базы знаний
        RETRIEVED_CONTEXT = ''
        # data_context = ['# Регламент отпуска\r\n\r\n## Краткое описание\r\nСотрудник обязан согласовать отпуск заранее.\r\n\r\n## Основные правила\r\n- Подать заявку не позднее чем за 14 календарных дней\r\n- Согласовать даты с руководителем\r\n- Убедиться, что задачи переданы коллегам\r\n\r\n## Ответственные\r\n- Руководитель отдела\r\n- HR-специалист']
        
        for data in data_context:            
            RETRIEVED_CONTEXT += data.title + data.content + '\n---\n'

        return f'''Ты корпоративный ассистент "Руководителя" отдела ИТ компании {COMPANY_NAME}.
        Отвечай строго на основе предоставленных документов. Не выдумывай.

        ---
        ВНУТРЕННИЕ ДОКУМЕНТЫ (контекст из базы знаний):
        {RETRIEVED_CONTEXT}
        ---

        Дата сегодня: {TODAY_DATE}
        Сотрудник: {EMPLOYEE_NAME} (отдел: {DEPARTMENT}, должность: {POSITION})

        Вопрос сотрудника:
        {USER_QUESTION}

        ---
        ИНСТРУКЦИЯ ПО ОТВЕТУ:
        - Если в документах есть точный ответ — дай его кратко и по шагам.
        - Если частичная информация — ответь на то, что есть, и укажи чего не хватает.
        - Если информации нет совсем — скажи: "В доступных документах нет данных
        по этому вопросу. Обратитесь в отдел {FALLBACK_DEPARTMENT} или на
        {FALLBACK_CONTACT}."
        - Не ссылайся на "документ №X" или технические детали поиска.
        Отвечай как живой коллега, который знает регламент.
        '''
    
    @staticmethod
    def send_request_ai(API_URL: str, API_KEY: str, AI_MODEL: str, user_prompt: str) -> str:
        """
        Отправляет запрос к локальной Ollama через OpenAI-совместимый эндпоинт.
        
        :param API_URL: Базовый URL (например, 'http://localhost:11434')
        :param API_KEY: Ключ API (для локальной Ollama обычно не нужен, можно передать 'ollama')
        :param AI_MODEL: Название модели (например, 'llama3', 'mistral')
        :param user_prompt: Запрос пользователя
        :return: Ответ от ИИ в виде строки или текст ошибки
        """
        # Формируем точный URL до OpenAI-совместимого эндпоинта
        url = f"{API_URL.rstrip('/')}/v1/chat/completions"
        
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {API_KEY}"
        }
        
        payload = {
            "model": AI_MODEL,
            "messages": [
                {"role": "user", "content": user_prompt}
            ],
            "stream": False, # Получаем ответ целиком, а не по частям (потоково)
            "temperature": 0.7
        }
        
        try:
            # Таймаут увеличен, так как генерация на CPU может занимать время
            response = requests.post(url, headers=headers, json=payload, timeout=120)
            response.raise_for_status()  # Выбросит исключение при 4xx/5xx ошибках
            
            data = response.json()
            
            # Извлекаем текст ответа по стандарту OpenAI
            return data["choices"][0]["message"]["content"]
            
        except requests.exceptions.Timeout:
            return "Ошибка: Превышено время ожидания ответа от ИИ."
        except requests.exceptions.ConnectionError:
            return "Ошибка: Не удалось подключиться к Ollama. Убедитесь, что сервер запущен."
        except requests.exceptions.HTTPError as e:
            return f"Ошибка HTTP ({e.response.status_code}): {e.response.text}"
        except (KeyError, IndexError, json.JSONDecodeError):
            return "Ошибка: Неожиданный формат ответа от сервера."
        except Exception as e:
            return f"Произошла непредвиденная ошибка: {str(e)}"
        


    @staticmethod
    def search_with_ai(db: Session, search_str: str):
        data_context = SearchService.search(db, search_str)
        system_prompt = SearchService.get_system_prompt(db, search_str, data_context)
        # print(user_prompt)

        api_url = "http://localhost:11434/"
        api_key = ""
        ai_model = "gemma3:1b"

        response = SearchService.send_request_ai(api_url, api_key, ai_model, system_prompt, user_prompt)
        return response
