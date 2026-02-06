from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from werkzeug.security import generate_password_hash,  check_password_hash
from flask_login import LoginManager, UserMixin, login_manager

db = SQLAlchemy()

# Таблица пользователей (Ученики, Админы, Повара)
class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    # password = db.Column(db.String(50), nullable=False)
    email = db.Column(db.String(100), nullable=False, unique=True)
    password_hash = db.Column(db.String(100), nullable=False)
    created_on = db.Column(db.DateTime(), default=datetime.utcnow)
    updated_on = db.Column(db.DateTime(), default=datetime.utcnow,  onupdate=datetime.utcnow)
    role = db.Column(db.String(20), default='student') # student, admin или cook
    is_approved = db.Column(db.Boolean, default=False) # Одобрен ли вход
    balance = db.Column(db.Integer, default=0)         # Баланс в рублях целый
    allergens = db.Column(db.String(255), default='')  # Список аллергенов

    def check_password(self,  password):
         return check_password_hash(self.password_hash, password)
    
    def set_password(self, password):
	    self.password_hash = generate_password_hash(password)
    
     # def __repr__(self):
	#     return "<{}:{}>".format(self.id, self.username)

# dish2meal = db.Table('dish2meal',
#     db.Column('dish_id', db.Integer, db.ForeignKey('dish.id')),
#     db.Column('meal_id', db.Integer, db.ForeignKey('meal.id'))
# )

class Dish(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    composition = db.Column(db.String(255), nullable=False) # Ингридиенты
    weight = db.Column(db.Integer, nullable=False)
    price = db.Column(db.Integer, nullable=False)
    quantity = db.Column(db.Integer, default=0) # Количество на складе
    at_breakfast = db.Column(db.Boolean, default=0)
    at_lunch = db.Column(db.Boolean, default=0)

# # Таблица меню завтраков и обедов
# class Meal(db.Model):
#     id = db.Column(db.Integer, primary_key=True)
#     name = db.Column(db.String(100), nullable=False)
#     type = db.Column(db.String(50), nullable=False)
#     dishes = db.relationship('Post', secondary=dish2meal, backref='meal')

