import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from flask import Flask
from models import db, User, Dish, Payment, Subscription, Serving, PurchaseRequest, Review
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import date, timedelta, datetime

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

    # Создаем поваров
    cook1 = User(username='cook1', email="cook1@test.com", role='cook', is_approved=True,
        password_hash = generate_password_hash("pass"))
    cook2 = User(username='cook2', email="cook2@test.com", role='cook', is_approved=True,
        password_hash = generate_password_hash("pass"))

    # Создаем учеников
    student1 = User(username='student1', email="student1@test.com", role='student', is_approved=True,
        balance=500, allergens='говядина, морковь',
        password_hash = generate_password_hash("123"))
    student2 = User(username='student2', email="student2@test.com", role='student', is_approved=True,
        balance=1000, allergens='',
        password_hash = generate_password_hash("123"))
    student3 = User(username='student3', email="student3@test.com", role='student', is_approved=False,
        balance=0, allergens='',
        password_hash = generate_password_hash("123"))

    # Начальное меню (с указанием завтрак/обед)
    menu = [
        Dish(name='Каша овсяная', composition='овсянка, молоко, сахар', weight=200, price=60, quantity=50, at_breakfast=True, at_lunch=False),
        Dish(name='Омлет', composition='яйца, молоко, масло', weight=150, price=70, quantity=40, at_breakfast=True, at_lunch=False),
        Dish(name='Булочка с маком', composition='мука, сахар, мак', weight=80, price=55, quantity=60, at_breakfast=True, at_lunch=False),
        Dish(name='Чай', composition='чай, сахар', weight=200, price=20, quantity=100, at_breakfast=True, at_lunch=True),

        Dish(name='Борщ', composition='говядина, свекла, картофель, морковь', weight=250, price=110, quantity=5, at_breakfast=False, at_lunch=True),
        Dish(name='Плов', composition='рис, курица, морковь, лук', weight=300, price=150, quantity=30, at_breakfast=False, at_lunch=True),
        Dish(name='Салат Витаминный', composition='капуста, яблоко, морковь', weight=100, price=45, quantity=25, at_breakfast=False, at_lunch=True),
        Dish(name='Компот', composition='яблоки, сахар, вода', weight=200, price=30, quantity=100, at_breakfast=False, at_lunch=True),
    ]

    db.session.add_all([admin1, admin2, admin3, cook1, cook2, student1, student2, student3])
    db.session.add_all(menu)
    db.session.commit()

    # Тестовые платежи
    payment1 = Payment(user_id=student1.id, amount=500, payment_type='single', status='completed')
    payment2 = Payment(user_id=student2.id, amount=800, payment_type='subscription', status='completed')
    db.session.add_all([payment1, payment2])

    # Тестовый абонемент
    subscription1 = Subscription(
        user_id=student2.id,
        meal_type='lunch',
        start_date=date.today() - timedelta(days=2),
        end_date=date.today() + timedelta(days=5),
        is_active=True
    )
    db.session.add(subscription1)

    # Тестовая отметка о питании (студент отметился, но повар еще не выдал)
    serving1 = Serving(
        user_id=student1.id,
        dish_id=menu[0].id,  # Каша
        meal_type='breakfast',
        serving_date=date.today(),
        marked_by_user=datetime.utcnow(),
        marked_by_cook=None
    )
    db.session.add(serving1)

    # Тестовая заявка на закупку
    purchase_req1 = PurchaseRequest(
        dish_id=menu[4].id,  # Борщ (мало на складе)
        requested_by=cook1.id,
        quantity=50,
        reason='Заканчивается борщ, нужна закупка ингредиентов',
        status='pending'
    )
    db.session.add(purchase_req1)

    # Тестовый отзыв
    review1 = Review(
        user_id=student1.id,
        dish_id=menu[5].id,  # Плов
        rating=5,
        comment='Очень вкусный плов!'
    )
    db.session.add(review1)

    db.session.commit()

    print('=== База данных создана ===')
    print('Администраторы:')
    print('  admin1 / 555')
    print('  admin2 / 888')
    print('  admin3 / 999')
    print('Повара:')
    print('  cook1 / pass')
    print('  cook2 / pass')
    print('Ученики:')
    print('  student1 / 123 (одобрен, баланс 500р, аллергии: говядина, морковь)')
    print('  student2 / 123 (одобрен, баланс 1000р, есть абонемент на обед)')
    print('  student3 / 123 (НЕ одобрен)')
    print('')
    print('Блюд на завтрак:', len([d for d in menu if d.at_breakfast]))
    print('Блюд на обед:', len([d for d in menu if d.at_lunch]))
    print('Заявок на закупку:', PurchaseRequest.query.count())
    print('Отметок о питании:', Serving.query.count())
