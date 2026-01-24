from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

# Таблица пользователей (Ученики, Админы, Повара)
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(50), nullable=False)
    role = db.Column(db.String(20), default='student') # student, admin или cook
    is_approved = db.Column(db.Boolean, default=False) # Одобрен ли вход
    balance = db.Column(db.Integer, default=0)         # Баланс в рублях целый
    allergens = db.Column(db.String(255), default='')  # Список аллергенов

# Таблица меню столовой
class Dish(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    composition = db.Column(db.String(255), nullable=False) # Ингридиенты
    weight = db.Column(db.Integer, nullable=False)
    price = db.Column(db.Integer, nullable=False)
    quantity = db.Column(db.Integer, default=0) # Количество на складе