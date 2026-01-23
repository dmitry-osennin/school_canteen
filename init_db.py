from flask import Flask
from models import db, User, Dish

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///canteen.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)

with app.app_context():
    db.create_all()
    
    # 1) Создаем 3-х Админов (у них сразу is_approved = True)
    admins = [
        User(username="admin1", password="111", role="admin", is_approved=True),
        User(username="admin2", password="222", role="admin", is_approved=True),
        User(username="admin3", password="333", role="admin", is_approved=True)
    ]
    
    for a in admins:
        if not User.query.filter_by(username=a.username).first():
            db.session.add(a)

    # 2) Создаем Меню (с ингредиентами для проверки аллергии)
    if not Dish.query.first():
        d1 = Dish(name="Омлет", price=100, ingredients="яйца, молоко, соль")
        d2 = Dish(name="Арахисовая паста", price=150, ingredients="арахис, сахар, масло")
        d3 = Dish(name="Гречка", price=50, ingredients="гречка, вода, масло")
        db.session.add_all([d1, d2, d3])
    
    db.session.commit()
    print("База canteen.db успешно создана. Админы и меню есть.")