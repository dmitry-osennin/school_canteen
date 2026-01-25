from flask import Flask, render_template, request, redirect, session
from models import db, User, Dish  # Импортируем твои классы

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///instance/canteen.db'
app.config['SECRET_KEY'] = 'super-secret-key' # Нужно для работы сессий (входа)
db.init_app(app)