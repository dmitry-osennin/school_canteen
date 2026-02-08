from flask import Flask, render_template, request, redirect, url_for, flash
from flask_login import LoginManager, UserMixin, login_required, login_user, current_user, logout_user
from datetime import date, datetime, timedelta

from forms import LoginForm, RegistrationForm, UpdateAllergensForm, SinglePaymentForm, SubscriptionPaymentForm, CheckInForm, ReviewForm, MarkServingForm, PurchaseRequestForm, ReportForm
from models import db, User, Dish, Payment, Subscription, Serving, Review, PurchaseRequest
from decorators import role_required

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///canteen.db'
app.debug = True
app.config['SECRET_KEY'] = 'a really really really really long secret key xyz'
db.init_app(app)

login_manager = LoginManager(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    return db.session.query(User).get(user_id)

#

@app.route('/login/', methods=['post',  'get'])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        user = db.session.query(User).filter(User.username == form.username.data).first()
        if user and user.check_password(form.password.data):
            # Проверка одобрения пользователя
            if not user.is_approved:
                flash("Ваш аккаунт ожидает одобрения администратором", 'warning')
                return redirect(url_for('pending'))

            login_user(user, remember=form.remember.data)
            return redirect(url_for('profile'))

        flash("Invalid username/password", 'error')
        return redirect(url_for('login'))

    return render_template('login.html', form=form)

@app.route('/logout/')
@login_required
def logout():
    logout_user()
    flash("You have been logged out.")
    return redirect(url_for('login'))

#

@app.route("/")
def index():
    """Главная страница с редиректом по ролям"""
    if current_user.is_authenticated and current_user.is_approved:
        if current_user.role == 'student':
            return redirect(url_for('student_menu'))
        elif current_user.role == 'cook':
            return redirect(url_for('cook_dashboard'))
        elif current_user.role == 'admin':
            return redirect(url_for('admin_dashboard'))
    return render_template('index.html')

@app.route('/hello/<name>')
@login_required
def hello(name=None):
    print("hello/<name>")
    stmt = db.select(User).filter_by(username=name)
    user = db.session.execute(stmt).scalar_one()
    print("user:", user)
    return render_template('hello.html', user=user)

@app.route('/user/')
@login_required
def user_list():
    stmt = db.select(User)
    users = db.session.execute(stmt).scalars().all()
    print("users:", users)
    return render_template('user-list.html', users=users)

@app.route('/dish/')
@login_required
def dish_list():
    stmt = db.select(Dish)
    dishes = db.session.execute(stmt).scalars().all()
    # print("users:", dishes)
    return render_template('dish-list.html', dishes=dishes)

@app.route('/profile/')
@login_required
def profile():
    user = current_user
    print("user:", user)
    return render_template('user-profile.html', user=user)

@app.route('/user/<name>')
@login_required
def user_profile(name=None):
    stmt = db.select(User).filter_by(username=name)
    user = db.session.execute(stmt).scalar_one()
    print("user:", user)
    return render_template('user-profile.html', user=user)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    form = RegistrationForm()
    if form.validate_on_submit():
        user = User(username=form.username.data, email=form.email.data)
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()
        flash('Congratulations, you are now a registered user!')
        return redirect(url_for('login'))
    return render_template('register.html', title='Register', form=form)


# === Страница для неодобренных пользователей ===
@app.route('/pending')
def pending():
    return render_template('pending.html')


# === Функционал для учеников ===

@app.route('/student/menu')
@role_required('student')
def student_menu():
    """Просмотр меню с аллергенами"""
    breakfast_dishes = Dish.query.filter_by(at_breakfast=True).all()
    lunch_dishes = Dish.query.filter_by(at_lunch=True).all()

    # Парсинг аллергенов пользователя
    allergens = []
    if current_user.allergens:
        allergens = [a.strip().lower() for a in current_user.allergens.split(',')]

    # Проверка блюд на аллергены
    def has_allergen(dish):
        if not dish.composition or not allergens:
            return False
        composition_lower = dish.composition.lower()
        return any(allergen in composition_lower for allergen in allergens)

    # Получение среднего рейтинга для каждого блюда
    def get_avg_rating(dish):
        reviews = Review.query.filter_by(dish_id=dish.id).all()
        if not reviews:
            return None
        return sum(r.rating for r in reviews) / len(reviews)

    return render_template('student/menu.html',
                         breakfast=breakfast_dishes,
                         lunch=lunch_dishes,
                         has_allergen=has_allergen,
                         get_avg_rating=get_avg_rating)


@app.route('/student/allergens', methods=['GET', 'POST'])
@role_required('student')
def student_allergens():
    """Управление аллергенами"""
    form = UpdateAllergensForm()
    if form.validate_on_submit():
        current_user.allergens = form.allergens.data
        db.session.commit()
        flash('Аллергены обновлены', 'success')
        return redirect(url_for('student_menu'))

    form.allergens.data = current_user.allergens or ''
    return render_template('student/allergens.html', form=form)


@app.route('/student/payment', methods=['GET', 'POST'])
@role_required('student')
def student_payment():
    """Оплата питания"""
    single_form = SinglePaymentForm()
    sub_form = SubscriptionPaymentForm()

    # Разовое пополнение
    if single_form.validate_on_submit() and single_form.submit_single.data:
        payment = Payment(
            user_id=current_user.id,
            amount=single_form.amount.data,
            payment_type='single',
            status='completed'
        )
        current_user.balance += single_form.amount.data
        db.session.add(payment)
        db.session.commit()
        flash(f'Баланс пополнен на {single_form.amount.data} рублей', 'success')
        return redirect(url_for('student_payment'))

    # Оформление абонемента
    if sub_form.validate_on_submit() and sub_form.submit_sub.data:
        days = sub_form.duration.data
        meal_type = sub_form.meal_type.data

        # Рассчитать среднюю цену блюд
        if meal_type == 'breakfast':
            avg_price = db.session.query(db.func.avg(Dish.price)).filter_by(at_breakfast=True).scalar() or 50
        elif meal_type == 'lunch':
            avg_price = db.session.query(db.func.avg(Dish.price)).filter_by(at_lunch=True).scalar() or 100
        else:  # both
            avg_b = db.session.query(db.func.avg(Dish.price)).filter_by(at_breakfast=True).scalar() or 50
            avg_l = db.session.query(db.func.avg(Dish.price)).filter_by(at_lunch=True).scalar() or 100
            avg_price = avg_b + avg_l

        total_cost = int(avg_price * days)

        if current_user.balance < total_cost:
            flash(f'Недостаточно средств. Требуется {total_cost}р, у вас {current_user.balance}р', 'error')
            return redirect(url_for('student_payment'))

        subscription = Subscription(
            user_id=current_user.id,
            meal_type=meal_type,
            start_date=date.today(),
            end_date=date.today() + timedelta(days=days),
            is_active=True
        )
        payment = Payment(
            user_id=current_user.id,
            amount=total_cost,
            payment_type='subscription',
            status='completed'
        )
        current_user.balance -= total_cost
        db.session.add_all([subscription, payment])
        db.session.commit()
        flash(f'Абонемент оформлен на {days} дней. Списано {total_cost}р', 'success')
        return redirect(url_for('student_payment'))

    return render_template('student/payment.html',
                         single_form=single_form,
                         sub_form=sub_form,
                         balance=current_user.balance)


@app.route('/student/check_in', methods=['GET', 'POST'])
@role_required('student')
def student_check_in():
    """Отметка о получении питания"""
    form = CheckInForm()

    if form.validate_on_submit():
        today = date.today()
        meal_type = form.meal_type.data

        # Проверка дубликата
        existing = Serving.query.filter_by(
            user_id=current_user.id,
            meal_type=meal_type,
            serving_date=today
        ).first()

        if existing:
            flash(f'Вы уже отмечались на {meal_type} сегодня', 'error')
            return redirect(url_for('student_check_in'))

        # Проверка абонемента или баланса
        active_sub = Subscription.query.filter_by(
            user_id=current_user.id,
            is_active=True
        ).filter(
            Subscription.start_date <= today,
            Subscription.end_date >= today
        ).filter(
            (Subscription.meal_type == meal_type) | (Subscription.meal_type == 'both')
        ).first()

        if not active_sub:
            # Разовая оплата - списать с баланса
            avg_price = 60 if meal_type == 'breakfast' else 120
            if current_user.balance < avg_price:
                flash(f'Недостаточно средств на балансе. Требуется {avg_price}р', 'error')
                return redirect(url_for('student_check_in'))
            current_user.balance -= avg_price

        # Создать отметки для всех блюд этого приема
        dishes = Dish.query.filter_by(**{f'at_{meal_type}': True}).all()
        for dish in dishes:
            serving = Serving(
                user_id=current_user.id,
                dish_id=dish.id,
                meal_type=meal_type,
                serving_date=today,
                marked_by_user=datetime.utcnow()
            )
            db.session.add(serving)

        db.session.commit()
        flash('Отметка сохранена', 'success')
        return redirect(url_for('student_check_in'))

    # Показать отметки за сегодня
    today_servings = Serving.query.filter_by(
        user_id=current_user.id,
        serving_date=date.today()
    ).all()

    return render_template('student/check_in.html', form=form, today_servings=today_servings)


@app.route('/student/review/<int:dish_id>', methods=['GET', 'POST'])
@role_required('student')
def student_review(dish_id):
    """Оставить отзыв о блюде"""
    dish = Dish.query.get_or_404(dish_id)
    form = ReviewForm()

    if form.validate_on_submit():
        review = Review(
            user_id=current_user.id,
            dish_id=dish_id,
            rating=form.rating.data,
            comment=form.comment.data
        )
        db.session.add(review)
        db.session.commit()
        flash('Спасибо за отзыв!', 'success')
        return redirect(url_for('student_menu'))

    return render_template('student/review.html', dish=dish, form=form)


@app.route('/student/dish/<int:dish_id>')
@role_required('student')
def student_dish_detail(dish_id):
    """Страница блюда с информацией и отзывами"""
    dish = Dish.query.get_or_404(dish_id)
    reviews = Review.query.filter_by(dish_id=dish_id).order_by(Review.created_date.desc()).all()
    avg_rating = None
    if reviews:
        avg_rating = sum(r.rating for r in reviews) / len(reviews)
    return render_template('student/dish_detail.html', dish=dish, reviews=reviews, avg_rating=avg_rating)


# === Функционал для поваров ===

@app.route('/cook/dashboard')
@role_required('cook')
def cook_dashboard():
    """Панель повара"""
    today = date.today()

    # Статистика выданных блюд за сегодня
    breakfast_count = Serving.query.filter_by(
        meal_type='breakfast',
        serving_date=today
    ).filter(Serving.marked_by_cook.isnot(None)).count()

    lunch_count = Serving.query.filter_by(
        meal_type='lunch',
        serving_date=today
    ).filter(Serving.marked_by_cook.isnot(None)).count()

    # Блюда с низким остатком
    low_stock = Dish.query.filter(Dish.quantity < 10).all()

    # Мои заявки в ожидании
    my_requests = PurchaseRequest.query.filter_by(
        requested_by=current_user.id,
        status='pending'
    ).count()

    return render_template('cook/dashboard.html',
                         breakfast_count=breakfast_count,
                         lunch_count=lunch_count,
                         low_stock=low_stock,
                         pending_requests=my_requests)


@app.route('/cook/mark_serving', methods=['GET', 'POST'])
@role_required('cook')
def cook_mark_serving():
    """Учет выданных блюд"""
    form = MarkServingForm()

    if form.validate_on_submit():
        today = date.today()
        username = form.student_username.data
        meal_type = form.meal_type.data

        user = User.query.filter_by(username=username).first()
        if not user:
            flash('Ученик не найден', 'error')
            return redirect(url_for('cook_mark_serving'))

        # Найти отметки ученика на этот прием
        servings = Serving.query.filter_by(
            user_id=user.id,
            meal_type=meal_type,
            serving_date=today
        ).filter(Serving.marked_by_user.isnot(None), Serving.marked_by_cook.is_(None)).all()

        if not servings:
            flash('Ученик не отмечался на этот прием или уже получил питание', 'error')
            return redirect(url_for('cook_mark_serving'))

        # Проверить наличие продуктов и выдать
        for serving in servings:
            dish = serving.dish
            if dish.quantity <= 0:
                flash(f'Недостаточно продуктов: {dish.name}', 'error')
                return redirect(url_for('cook_mark_serving'))

            dish.quantity -= 1
            serving.marked_by_cook = datetime.utcnow()

        db.session.commit()
        flash(f'Питание выдано для {username}', 'success')
        return redirect(url_for('cook_mark_serving'))

    # Список ожидающих
    waiting = db.session.query(User, Serving.meal_type).join(Serving).filter(
        Serving.serving_date == date.today(),
        Serving.marked_by_user.isnot(None),
        Serving.marked_by_cook.is_(None)
    ).distinct().all()

    return render_template('cook/mark_serving.html', form=form, waiting=waiting)


@app.route('/cook/stock')
@role_required('cook')
def cook_stock():
    """Контроль остатков"""
    dishes = Dish.query.order_by(Dish.quantity).all()
    return render_template('cook/stock.html', dishes=dishes)


@app.route('/cook/purchase_requests', methods=['GET', 'POST'])
@role_required('cook')
def cook_purchase_requests():
    """Заявки на закупку"""
    form = PurchaseRequestForm()

    if form.validate_on_submit():
        request = PurchaseRequest(
            dish_id=form.dish_id.data,
            requested_by=current_user.id,
            quantity=form.quantity.data,
            reason=form.reason.data,
            status='pending'
        )
        db.session.add(request)
        db.session.commit()
        flash('Заявка создана', 'success')
        return redirect(url_for('cook_purchase_requests'))

    my_requests = PurchaseRequest.query.filter_by(requested_by=current_user.id).all()
    return render_template('cook/purchase_requests.html', form=form, requests=my_requests)


# === Функционал для администраторов ===

@app.route('/admin/dashboard')
@role_required('admin')
def admin_dashboard():
    """Панель администратора"""
    # Общий баланс всех студентов
    total_balance = db.session.query(db.func.sum(User.balance)).filter_by(role='student').scalar() or 0

    # Статистика за последнюю неделю
    week_ago = date.today() - timedelta(days=7)
    payments_week = Payment.query.filter(Payment.payment_date >= week_ago).count()
    servings_today = Serving.query.filter_by(serving_date=date.today()).filter(Serving.marked_by_cook.isnot(None)).count()

    # Популярные блюда (по отзывам)
    popular_dishes = db.session.query(
        Dish.name,
        db.func.count(Review.id).label('review_count'),
        db.func.avg(Review.rating).label('avg_rating')
    ).join(Review).group_by(Dish.id).order_by(db.desc('avg_rating')).limit(5).all()

    return render_template('admin/dashboard.html',
                         total_balance=total_balance,
                         payments_week=payments_week,
                         servings_today=servings_today,
                         popular_dishes=popular_dishes)


@app.route('/admin/approve_users', methods=['GET', 'POST'])
@role_required('admin')
def admin_approve_users():
    """Одобрение пользователей"""
    if request.method == 'POST':
        user_ids = request.form.getlist('user_ids')
        for user_id in user_ids:
            user = User.query.get(int(user_id))
            if user:
                user.is_approved = True
        db.session.commit()
        flash(f'{len(user_ids)} пользователей одобрено', 'success')
        return redirect(url_for('admin_approve_users'))

    pending_users = User.query.filter_by(is_approved=False).all()
    return render_template('admin/approve_users.html', users=pending_users)


@app.route('/admin/approve_requests', methods=['GET', 'POST'])
@role_required('admin')
def admin_approve_requests():
    """Согласование заявок на закупку"""
    if request.method == 'POST':
        for key, value in request.form.items():
            if key.startswith('request_'):
                request_id = int(key.split('_')[1])
                pr = PurchaseRequest.query.get(request_id)
                if pr and value in ['approved', 'rejected']:
                    pr.status = value
                    pr.reviewed_by = current_user.id
                    pr.reviewed_date = datetime.utcnow()

                    if value == 'approved':
                        pr.dish.quantity += pr.quantity

        db.session.commit()
        flash('Заявки обработаны', 'success')
        return redirect(url_for('admin_approve_requests'))

    pending = PurchaseRequest.query.filter_by(status='pending').all()
    return render_template('admin/approve_requests.html', requests=pending)


@app.route('/admin/reports', methods=['GET', 'POST'])
@role_required('admin')
def admin_reports():
    """Формирование отчетов"""
    form = ReportForm()
    report_data = None

    if form.validate_on_submit():
        date_from = form.date_from.data
        date_to = form.date_to.data

        # Питание: количество выданных порций
        servings = db.session.query(
            Dish.name,
            db.func.count(Serving.id).label('count')
        ).join(Serving).filter(
            Serving.serving_date >= date_from,
            Serving.serving_date <= date_to,
            Serving.marked_by_cook.isnot(None)
        ).group_by(Dish.id).all()

        # Затраты: сумма оплат
        total_payments = db.session.query(
            db.func.sum(Payment.amount)
        ).filter(
            Payment.payment_date >= date_from,
            Payment.payment_date <= date_to
        ).scalar() or 0

        # Посещаемость
        attendance = db.session.query(
            User.username,
            db.func.count(Serving.id).label('count')
        ).join(Serving).filter(
            Serving.serving_date >= date_from,
            Serving.serving_date <= date_to,
            Serving.marked_by_cook.isnot(None)
        ).group_by(User.id).all()

        report_data = {
            'servings': servings,
            'total_payments': total_payments,
            'attendance': attendance
        }

    return render_template('admin/reports.html', form=form, report=report_data)


# === Обработчики ошибок ===
@app.errorhandler(403)
def forbidden(e):
    return render_template('errors/403.html'), 403


@app.errorhandler(404)
def not_found(e):
    return render_template('errors/404.html'), 404
