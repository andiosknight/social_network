import os
from datetime import date
from fastapi import FastAPI, HTTPException, Depends, status
from pydantic import BaseModel
import psycopg2
from psycopg2.extras import RealDictCursor
import bcrypt

app = FastAPI(title="Otus Social Network API")

# Настройки подключения к PostgreSQL (измени под свои данные)
DB_CONFIG = "dbname=postgres user=postgres password=secret host=127.0.0.1 port=5432"


def get_db():
    conn = psycopg2.connect(DB_CONFIG, cursor_factory=RealDictCursor)
    try:
        yield conn
    finally:
        conn.close()

# Схемы валидации данных (Pydantic)
class UserRegister(BaseModel):
    username: str
    password: str
    first_name: str
    last_name: str
    birthdate: date
    gender: str
    interests: str
    city: str

class LoginSchema(BaseModel):
    username: str
    password: str

# 1. Регистрация пользователя (/user/register)
@app.post("/user/register", status_code=status.HTTP_201_CREATED)
def register(user: UserRegister, db=Depends(get_db)):
    cursor = db.cursor()
    
    # Безопасное хэширование пароля
    hashed_password = bcrypt.hashpw(user.password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    
    # Строго параметризованный запрос (Защита от SQL-инъекций)
    query = """
        INSERT INTO users (username, password_hash, first_name, last_name, birthdate, gender, interests, city)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s) RETURNING id;
    """
    try:
        cursor.execute(query, (
            user.username, hashed_password, user.first_name, 
            user.last_name, user.birthdate, user.gender, 
            user.interests, user.city
        ))
        user_id = cursor.fetchone()['id']
        db.commit()
        return {"user_id": str(user_id)}
    except psycopg2.errors.UniqueViolation:
        db.rollback()
        raise HTTPException(status_code=400, detail="Username already exists")
    finally:
        cursor.close()

# 2. Простейшая авторизация (/login)
@app.post("/login")
def login(data: LoginSchema, db=Depends(get_db)):
    cursor = db.cursor()
    cursor.execute("SELECT password_hash FROM users WHERE username = %s;", (data.username,))
    user = cursor.fetchone()
    cursor.close()
    
    if not user or not bcrypt.checkpw(data.password.encode('utf-8'), user['password_hash'].encode('utf-8')):
        raise HTTPException(status_code=400, detail="Неверное имя пользователя или пароль")
    
    return {"token": "mock-binary-token-for-homework"}

# 3. Получение анкеты по ID (/user/get/{id})
@app.get("/user/get/{user_id}")
def get_user(user_id: int, db=Depends(get_db)):
    cursor = db.cursor()
    # Безопасный параметризованный запрос
    cursor.execute("SELECT id, first_name, last_name, birthdate, gender, interests, city FROM users WHERE id = %s;", (user_id,))
    user = cursor.fetchone()
    cursor.close()
    
    if not user:
        raise HTTPException(status_code=404, detail="Анкета не найдена")
    
    return user
