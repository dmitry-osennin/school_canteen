from flask import Flask
from models import db, User, Dish
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///canteen.db'
db.init_app(app)

with app.app_context():
    db.drop_all()
    db.create_all()

    # Создаем 3 аккаунта администраторов
    admin1 = User(username='admin1', email="testing1@test.com", role='admin', is_approved=True, 
        password_hash = generate_password_hash("555"))
    admin2 = User(username='admin2', email="testing2@test.com", role='admin', is_approved=True,
        password_hash = generate_password_hash("888"))
    admin3 = User(username='admin3', email="testing3@test.com", role='admin', is_approved=True,
        password_hash = generate_password_hash("999"))

    student1 = User(username='student1', email="testing4@test.com", role='student', is_approved=True, balance=0, allergens='говядина, морковь', 
        password_hash = generate_password_hash("123"))
    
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

    print('admin1 pwd is 555:', admin1.check_password('555'))
    print('admin1 pwd is 444:', admin1.check_password('444'))
    print("База создана! Доступны 3 админа: admin1(555), admin2(888), admin3(999).")