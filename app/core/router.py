from fastapi import APIRouter
from app.controllers import auth, user, message, chat, search, department, category, knowledge_base, position, files

router = APIRouter()

router.include_router(auth.router,           prefix="/auth",         tags=["auth"])
router.include_router(user.router,           prefix="/users",        tags=["users"])
router.include_router(message.router,        prefix="/messages",     tags=["messages"])
router.include_router(chat.router,           prefix="/chats",        tags=["chats"])
router.include_router(search.router,         prefix="/search",       tags=["search"])
router.include_router(department.router,     prefix="/departments",  tags=["departments"])
router.include_router(category.router,       prefix="/categories",   tags=["categories"])
router.include_router(position.router,       prefix="/positions",    tags=["positions"])
router.include_router(knowledge_base.router, prefix="/knowledge",    tags=["knowledge_base"])
router.include_router(files.router,          prefix="/files",        tags=["files"])