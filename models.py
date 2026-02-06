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


# Таблица платежей
class Payment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    amount = db.Column(db.Integer, nullable=False)  # Сумма в рублях
    payment_type = db.Column(db.String(20), nullable=False)  # 'single' или 'subscription'
    payment_date = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(20), default='completed')  # 'pending', 'completed', 'failed'

    user = db.relationship('User', backref='payments')


# Таблица абонементов
class Subscription(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    meal_type = db.Column(db.String(20), nullable=False)  # 'breakfast', 'lunch', 'both'
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=False)
    is_active = db.Column(db.Boolean, default=True)

    user = db.relationship('User', backref='subscriptions')

    def is_valid(self):
        """Проверяет, активен ли абонемент"""
        from datetime import date
        return self.is_active and self.start_date <= date.today() <= self.end_date


# Таблица отметок о получении питания
class Serving(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    dish_id = db.Column(db.Integer, db.ForeignKey('dish.id'), nullable=False)
    meal_type = db.Column(db.String(20), nullable=False)  # 'breakfast' или 'lunch'
    serving_date = db.Column(db.Date, nullable=False)
    marked_by_user = db.Column(db.DateTime)  # Когда ученик отметился
    marked_by_cook = db.Column(db.DateTime)  # Когда повар выдал

    user = db.relationship('User', backref='servings')
    dish = db.relationship('Dish', backref='servings')


# Таблица заявок на закупку продуктов
class PurchaseRequest(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    dish_id = db.Column(db.Integer, db.ForeignKey('dish.id'), nullable=False)
    requested_by = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    reason = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(20), default='pending')  # 'pending', 'approved', 'rejected'
    created_date = db.Column(db.DateTime, default=datetime.utcnow)
    reviewed_by = db.Column(db.Integer, db.ForeignKey('user.id'))
    reviewed_date = db.Column(db.DateTime)

    dish = db.relationship('Dish', backref='purchase_requests')
    cook = db.relationship('User', foreign_keys=[requested_by], backref='my_requests')
    admin = db.relationship('User', foreign_keys=[reviewed_by])


# Таблица отзывов о блюдах
class Review(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    dish_id = db.Column(db.Integer, db.ForeignKey('dish.id'), nullable=False)
    rating = db.Column(db.Integer, nullable=False)  # Оценка 1-5
    comment = db.Column(db.Text)
    created_date = db.Column(db.DateTime, default=datetime.utcnow)

    user = db.relationship('User', backref='reviews')
    dish = db.relationship('Dish', backref='reviews')
