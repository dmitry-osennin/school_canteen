from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

# Таблица пользователей
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(100), nullable=False)
    role = db.Column(db.String(20), default='student') # student, cook, admin
    
    # Премодерация. False - значит ждет подтверждения.
    is_approved = db.Column(db.Boolean, default=False)
    
    # Личные данные для меню
    allergens = db.Column(db.String(200), default="") # Например: "орехи, молоко"
    favorites = db.Column(db.String(200), default="") # ID любимых блюд: "1,5"

# Таблица Блюд
class Dish(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    price = db.Column(db.Integer, nullable=False)
    ingredients = db.Column(db.String(500), default="") # Состав для проверки аллергии