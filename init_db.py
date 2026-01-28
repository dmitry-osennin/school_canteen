from flask import Flask
from models import db, User, Dish

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///canteen.db'
db.init_app(app)

with app.app_context():
    db.drop_all()
    db.create_all()

    # Создаем 3 аккаунта администраторов
    admin1 = User(username='admin1', password='555', role='admin', is_approved=True)
    admin2 = User(username='admin2', password='888', role='admin', is_approved=True)
    admin3 = User(username='admin3', password='999', role='admin', is_approved=True)

    student1 = User(username='student1', password='123', role='student', is_approved=True, balance=0, allergens='говядина, морковь')
    
    # Начальное меню
    menu = [
        Dish(name='Борщ', composition='говядина, свекла, картофель', weight=250, price=110, quantity=40),
        Dish(name='Плов', composition='рис, курица, морковь', weight=300, price=150, quantity=30),
        Dish(name='Салат Витаминный', composition='капуста, яблоко, морковь', weight=100, price=45, quantity=25),
        Dish(name='Компот', composition='яблоки, сахар, вода', weight=200, price=30, quantity=100),
        Dish(name='Булочка с маком', composition='мука, сахар, мак', weight=80, price=55, quantity=20)
    ]
    
    db.session.add_all([admin1, admin2, admin3, student1])
    db.session.add_all(menu)
    db.session.commit()
    print("База создана! Доступны 3 админа: admin1(555), admin2(888), admin3(999).")