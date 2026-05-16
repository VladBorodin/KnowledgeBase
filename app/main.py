# Импорт библиотек
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles # Импорт
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.core.router import router

from app.db.session import engine, Base

from app.models.user import User
from app.models.chat import Chat
from app.models.message import Message
from app.models.users_chats import UsersChats

# Создание переменной класса FastAPI
app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION
)

Base.metadata.create_all(bind=engine)

app.include_router(router)

# Настройка CORS (должна быть до монтирования статики)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # замените на свои источники
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Тестовый маршрут
#@app.get("/")
#def root():
#    return {"message": "Привет, Мир!"}

# Подключение статики (добавьте эту строку)
app.mount("/", StaticFiles(directory="app/static", html=True), name="static")