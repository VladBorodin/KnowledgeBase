from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.schemas.user import UserLogin, UserCreate, UserResponse
from app.services.user_service import UserService


from app.core.deps import get_current_user
from app.core.security import create_access_token
from app.schemas.token import TokenResponse

router = APIRouter()

@router.get("/")
def auth_page():
    return {"message":"страница авторизации"}

@router.post("/login")
def login_user(*, db: Session = Depends(get_db), user_login: UserLogin):
    # Проверить авторизован или нет
    user = UserService.authenticate(db, user_login)
    if user:
        # Создать JWT токен и отдать пользователю
        token = create_access_token(subject=str(user.id))
        return TokenResponse(access_token=token)
    else:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Неверный логин или пароль"
        )

@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register_user(*, db: Session = Depends(get_db), user_create: UserCreate):
	try:
		user = UserService.create_user(db, user_create)
		return user
	except ValueError as exc:
		if str(exc) == "email_exists":
			raise HTTPException(status_code=400, detail="Email уже занят")
		if str(exc) == "username_exists":
			raise HTTPException(status_code=400, detail="Username уже занят")
		raise HTTPException(status_code=400, detail="Ошибка регистрации")

@router.options("/register")
def options_handler():
    return Response(
        headers={
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
            "Access-Control-Allow-Headers": "Content-Type",
        }
    )